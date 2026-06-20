"""
J.A.R.V.I.S. MARK XL Voice System
=================================
Streaming TTS (EdgeTTS) + Real-time STT (SpeechRecognition/Whisper)
Same architecture as Mark XL: Microphone -> STT -> Process -> TTS -> Speaker

Features:
- Streaming TTS: starts speaking immediately, no waiting for full response
- Multiple TTS engines: EdgeTTS (free, high quality), pyttsx3 (offline)
- Multiple STT engines: Google (online), Whisper (offline, if available)
- Push-to-talk with F4 mute toggle
- Auto-listen continuous conversation mode
- Voice configuration (change voice/engine on the fly)
"""

import asyncio
import io
import json
import os
import queue
import re
import sys
import tempfile
import threading
import time
import wave
from pathlib import Path
from typing import Callable, Optional

try:
    import soundfile as sf
except ImportError:
    sf = None

# Qt main-thread dispatch helper
_qt_timer = None
_qt_app_class = None
try:
    from PyQt6.QtCore import QTimer
    from PyQt6.QtWidgets import QApplication
    _qt_timer = QTimer
    _qt_app_class = QApplication
except ImportError:
    try:
        from PyQt5.QtCore import QTimer
        from PyQt5.QtWidgets import QApplication
        _qt_timer = QTimer
        _qt_app_class = QApplication
    except ImportError:
        pass


def _dispatch_main(callback):
    """Dispatch callback to Qt main thread if a Qt app is running, else call directly."""
    if callback is None:
        return
    # Only use QTimer if there's an active Qt application with an event loop
    if _qt_timer is not None and _qt_app_class is not None:
        try:
            app = _qt_app_class.instance()
            if app is not None:
                _qt_timer.singleShot(0, callback)
                return
        except Exception:
            pass
    # No Qt event loop — call directly
    callback()

# ── TTS Engines ──
try:
    import edge_tts
    HAS_EDGE_TTS = True
except ImportError:
    HAS_EDGE_TTS = False

try:
    import pyttsx3
    HAS_PYTTSX3 = True
except ImportError:
    HAS_PYTTSX3 = False

# ── STT Engines ──
try:
    import speech_recognition as sr
    HAS_SR = True
except ImportError:
    HAS_SR = False

try:
    from faster_whisper import WhisperModel
    HAS_WHISPER = True
except Exception:
    HAS_WHISPER = False

# ── Audio playback ──
try:
    import pygame.mixer
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False

try:
    import sounddevice as sd
    HAS_SOUNDDEVICE = True
except ImportError:
    HAS_SOUNDDEVICE = False

# ═══════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════
VOICE_CONFIG_PATH = Path(__file__).parent / "data" / "voice_config.json"

DEFAULT_CONFIG = {
    "stt_engine": "google",       # google / whisper
    "stt_language": "auto",
    "tts_engine": "edgetts",      # edgetts / pyttsx3
    "tts_voice": "en-US-GuyNeural",
    "tts_rate": "+0%",            # +20% faster, -10% slower
    "tts_volume": "+0%",
    "auto_listen": True,
    "mute": False,
    "energy_threshold": 1000,
    "pause_threshold": 1.0,
    "listen_timeout": 10,
    "phrase_time_limit": 20,
}


def load_voice_config():
    """Load voice configuration from file."""
    config = dict(DEFAULT_CONFIG)
    try:
        if VOICE_CONFIG_PATH.exists():
            with open(VOICE_CONFIG_PATH, 'r', encoding='utf-8') as f:
                saved = json.load(f)
                config.update(saved)
    except Exception:
        pass
    return config


def save_voice_config(config):
    """Save voice configuration to file."""
    try:
        VOICE_CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(VOICE_CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Failed to save voice config: {e}")


# ═══════════════════════════════════════════════════════════════
# STREAMING TTS ENGINE (EdgeTTS)
# ═══════════════════════════════════════════════════════════════
class StreamingTTS:
    """
    EdgeTTS streaming text-to-speech.
    Generates speech as MP3 bytes, plays via pygame or sounddevice.
    Streams sentence by sentence for low-latency first response.
    """

    def __init__(self, voice="en-US-GuyNeural", rate="+0%", volume="+0%"):
        self.voice = voice
        self.rate = rate
        self.volume = volume
        self._play_queue = queue.Queue()
        self._playing = False
        self._stop_flag = False
        self._on_done = None
        self._lock = threading.Lock()
        self._init_playback()

    def _init_playback(self):
        """Initialize audio playback system."""
        if HAS_PYGAME:
            try:
                pygame.mixer.init(frequency=24000, size=-16, channels=1)
                self._playback = "pygame"
                return
            except Exception:
                pass
        if HAS_SOUNDDEVICE:
            self._playback = "sounddevice"
            return
        self._playback = "tempfile"

    def speak(self, text: str, on_done: Callable = None):
        """Speak text with streaming TTS. Calls on_done when finished."""
        self._stop_flag = False
        self._on_done = on_done

        if not text or not text.strip():
            if on_done:
                on_done()
            return

        thread = threading.Thread(target=self._speak_thread, args=(text,), daemon=True)
        thread.start()

    def _speak_thread(self, text: str):
        """Generate and play speech in background thread."""
        try:
            # Split text into sentences for streaming
            sentences = self._split_sentences(text)

            for sentence in sentences:
                if self._stop_flag:
                    break
                sentence = sentence.strip()
                if not sentence:
                    continue

                # Generate audio for this sentence
                audio_data = asyncio.run(self._generate_audio(sentence))
                if audio_data and not self._stop_flag:
                    self._play_audio(audio_data)

        except Exception as e:
            print(f"TTS error: {e}")

        finally:
            if self._on_done and not self._stop_flag:
                _dispatch_main(self._on_done)

    async def _generate_audio(self, text: str) -> Optional[bytes]:
        """Generate MP3 audio bytes using EdgeTTS."""
        try:
            communicate = edge_tts.Communicate(
                text, self.voice, rate=self.rate, volume=self.volume
            )
            audio_chunks = []
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_chunks.append(chunk["data"])
            return b"".join(audio_chunks) if audio_chunks else None
        except Exception as e:
            print(f"EdgeTTS generate error: {e}")
            return None

    def _play_audio(self, mp3_data: bytes):
        """Play MP3 audio data."""
        try:
            if self._playback == "pygame":
                self._play_pygame(mp3_data)
            elif self._playback == "sounddevice":
                self._play_sounddevice(mp3_data)
            else:
                self._play_tempfile(mp3_data)
        except Exception as e:
            print(f"Playback error: {e}")

    def _play_pygame(self, mp3_data: bytes):
        """Play audio via pygame mixer."""
        try:
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                f.write(mp3_data)
                temp_path = f.name
            try:
                pygame.mixer.music.load(temp_path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy() and not self._stop_flag:
                    time.sleep(0.05)
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
        except Exception as e:
            print(f"Pygame playback error: {e}")

    def _play_sounddevice(self, mp3_data: bytes):
        """Play audio via sounddevice (convert MP3 to PCM first)."""
        try:
            # Write MP3 to temp, read back with soundfile
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                f.write(mp3_data)
                temp_path = f.name
            try:
                import soundfile as sf
                data, samplerate = sf.read(temp_path)
                sd.play(data, samplerate)
                sd.wait()
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
        except Exception as e:
            print(f"Sounddevice playback error: {e}")

    def _play_tempfile(self, mp3_data: bytes):
        """Fallback: play via OS media player."""
        try:
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                f.write(mp3_data)
                temp_path = f.name
            try:
                if sys.platform == 'win32':
                    os.startfile(temp_path)
                    time.sleep(2)  # rough estimate
                else:
                    os.system(f'aplay "{temp_path}" 2>/dev/null')
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
        except Exception as e:
            print(f"Tempfile playback error: {e}")

    def stop(self):
        """Stop current speech."""
        self._stop_flag = True
        try:
            if HAS_PYGAME and pygame.mixer.get_init():
                pygame.mixer.music.stop()
            if HAS_SOUNDDEVICE:
                sd.stop()
        except Exception:
            pass

    @staticmethod
    def _split_sentences(text: str) -> list:
        """Split text into sentences for streaming."""
        # Split on sentence-ending punctuation followed by space
        parts = re.split(r'(?<=[.!?])\s+', text)
        # Filter empty parts
        return [p.strip() for p in parts if p.strip()]

    @staticmethod
    def list_voices(language: str = "en") -> list:
        """List available EdgeTTS voices."""
        try:
            voices = asyncio.run(edge_tts.list_voices())
            return [v for v in voices if v["Locale"].startswith(language)]
        except Exception:
            return []


# ═══════════════════════════════════════════════════════════════
# PYTTSX3 TTS ENGINE (Offline fallback)
# ═══════════════════════════════════════════════════════════════
class OfflineTTS:
    """pyttsx3 offline TTS engine."""

    def __init__(self):
        self._engine = None
        self._lock = threading.Lock()

    def speak(self, text: str, on_done: Callable = None):
        """Speak text using pyttsx3."""
        if not text or not text.strip():
            if on_done:
                on_done()
            return

        thread = threading.Thread(target=self._speak_thread, args=(text, on_done), daemon=True)
        thread.start()

    def _speak_thread(self, text: str, on_done: Callable = None):
        """Speak in background thread."""
        engine = None
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'male' in voice.name.lower() or 'david' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            engine.setProperty('rate', 175)
            engine.setProperty('volume', 0.9)
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"pyttsx3 error: {e}")
        finally:
            try:
                if engine:
                    engine.stop()
            except Exception:
                pass
            if on_done:
                _dispatch_main(on_done)

    def stop(self):
        """Stop speech (limited with pyttsx3)."""
        pass


# ═══════════════════════════════════════════════════════════════
# STT ENGINE (Speech Recognition)
# ═══════════════════════════════════════════════════════════════
class VoiceListener:
    """
    Real-time voice listener using SpeechRecognition.
    Supports Google (online) and Whisper (offline) engines.
    """

    def __init__(self, engine="google", language="auto",
                 energy_threshold=1000, pause_threshold=1.0,
                 listen_timeout=10, phrase_time_limit=20):
        self.engine_type = engine
        self.language = language
        self.energy_threshold = energy_threshold
        self.pause_threshold = pause_threshold
        self.listen_timeout = listen_timeout
        self.phrase_time_limit = phrase_time_limit
        self._listening = False
        self._muted = False
        self._recognizer = None
        self._whisper_model = None
        self._mic = None

        if HAS_SR:
            self._recognizer = sr.Recognizer()
            self._recognizer.energy_threshold = energy_threshold
            self._recognizer.dynamic_energy_threshold = True
            self._recognizer.pause_threshold = pause_threshold

    @property
    def muted(self):
        return self._muted

    @muted.setter
    def muted(self, value):
        self._muted = value

    def listen_once(self, callback: Callable = None) -> Optional[str]:
        """
        Listen for one phrase. Returns recognized text or None.
        If callback provided, calls callback(text) in current thread.
        """
        if self._muted or not HAS_SR:
            if callback:
                callback(None)
            return None

        text = None
        error = None
        try:
            with sr.Microphone() as source:
                self._recognizer.adjust_for_ambient_noise(source, duration=0.3)
                audio = self._recognizer.listen(
                    source,
                    timeout=self.listen_timeout,
                    phrase_time_limit=self.phrase_time_limit
                )

            if self.engine_type == "whisper" and HAS_WHISPER:
                text = self._transcribe_whisper(audio)
            else:
                text = self._transcribe_google(audio)

        except sr.WaitTimeoutError:
            error = "timeout"
        except sr.UnknownValueError:
            error = "unknown"
        except sr.RequestError as e:
            error = f"net:{e}"
        except Exception as e:
            error = f"err:{e}"

        if callback:
            callback(text, error)
        return text

    def _transcribe_google(self, audio) -> Optional[str]:
        """Transcribe using Google Web Speech API."""
        lang = self.language if self.language != "auto" else "en-US"
        return self._recognizer.recognize_google(audio, language=lang)

    def _transcribe_whisper(self, audio) -> Optional[str]:
        """Transcribe using faster-whisper (offline)."""
        if not self._whisper_model:
            try:
                self._whisper_model = WhisperModel("base", device="cpu", compute_type="int8")
            except Exception:
                return self._transcribe_google(audio)

        try:
            # Get WAV data from audio
            wav_data = audio.get_wav_data()
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
                f.write(wav_data)
                temp_path = f.name

            try:
                segments, info = self._whisper_model.transcribe(
                    temp_path, beam_size=5
                )
                text = " ".join([seg.text for seg in segments]).strip()
                return text if text else None
            finally:
                try:
                    os.unlink(temp_path)
                except Exception:
                    pass
        except Exception:
            return self._transcribe_google(audio)


# ═══════════════════════════════════════════════════════════════
# MARK XL VOICE SYSTEM - Main Controller
# ═══════════════════════════════════════════════════════════════
class MarkXLVoice:
    """
    Main voice controller matching Mark XL architecture:
    Microphone -> STT -> Process -> Streaming TTS -> Speaker
    
    Features:
    - Streaming TTS (starts speaking on first sentence)
    - Auto-listen continuous conversation
    - Push-to-talk mute toggle (F4)
    - Live configuration changes
    """

    def __init__(self, config: dict = None):
        self.config = config or load_voice_config()
        self._tts = None
        self._listener = None
        self._auto_active = False
        self._processing = False
        self._on_text_callback = None  # Called when speech is recognized
        self._on_response_callback = None  # Called when TTS response done
        self._on_status_callback = None  # Status updates
        self._log_callback = None  # Log messages

        self._init_engines()

    def _init_engines(self):
        """Initialize TTS and STT engines based on config."""
        # TTS
        if self.config["tts_engine"] == "edgetts" and HAS_EDGE_TTS:
            self._tts = StreamingTTS(
                voice=self.config["tts_voice"],
                rate=self.config["tts_rate"],
                volume=self.config["tts_volume"],
            )
        elif HAS_PYTTSX3:
            self._tts = OfflineTTS()
        else:
            self._tts = None

        # STT
        if HAS_SR:
            self._listener = VoiceListener(
                engine=self.config["stt_engine"],
                language=self.config["stt_language"],
                energy_threshold=self.config["energy_threshold"],
                pause_threshold=self.config["pause_threshold"],
                listen_timeout=self.config["listen_timeout"],
                phrase_time_limit=self.config["phrase_time_limit"],
            )

    @property
    def has_tts(self):
        return self._tts is not None

    @property
    def has_stt(self):
        return self._listener is not None

    @property
    def muted(self):
        return self._listener.muted if self._listener else False

    @muted.setter
    def muted(self, value):
        if self._listener:
            self._listener.muted = value

    def set_on_text(self, callback):
        """Set callback(text) when voice is recognized."""
        self._on_text_callback = callback

    def set_on_response(self, callback):
        """Set callback() when TTS response finishes."""
        self._on_response_callback = callback

    def set_on_status(self, callback):
        """Set callback(status_str) for status updates."""
        self._on_status_callback = callback

    def set_log(self, callback):
        """Set callback(msg) for log messages."""
        self._log_callback = callback

    def _log(self, msg):
        if self._log_callback:
            self._log_callback(msg)

    def _status(self, status):
        if self._on_status_callback:
            self._on_status_callback(status)

    def speak(self, text: str, on_done: Callable = None):
        """Speak text using configured TTS engine."""
        if not self._tts:
            self._log("SYS: TTS engine not available")
            if on_done:
                on_done()
            return
        self._tts.speak(text, on_done=on_done)

    def stop_speaking(self):
        """Stop current speech."""
        if self._tts:
            self._tts.stop()

    def listen_once(self) -> Optional[str]:
        """Listen for one phrase (blocking)."""
        if not self._listener:
            return None
        return self._listener.listen_once()

    def start_auto_listen(self, process_callback: Callable):
        """
        Start continuous auto-listening.
        process_callback(text) is called when speech is recognized.
        The callback should return a response string to speak.
        """
        self._auto_active = True
        self._process_callback = process_callback
        self._log("SYS: MARK XL voice system activated!")
        self._log("SYS: Streaming TTS + Real-time STT online")
        self._auto_cycle()

    def stop_auto_listen(self):
        """Stop continuous listening."""
        self._auto_active = False
        self._log("SYS: Voice system deactivated")

    def _auto_cycle(self):
        """One cycle of auto-listen."""
        if not self._auto_active:
            return
        if self._processing:
            # Retry later
            import time
            threading.Timer(1.0, self._auto_cycle).start()
            return

        self._status("LISTENING")
        self._log("SYS: Listening... speak your command")

        def _listen_thread():
            text = None
            error = None
            try:
                if self._listener:
                    text, error = None, None
                    with sr.Microphone() as source:
                        self._listener._recognizer.adjust_for_ambient_noise(source, duration=0.3)
                        audio = self._listener._recognizer.listen(
                            source,
                            timeout=self.config["listen_timeout"],
                            phrase_time_limit=self.config["phrase_time_limit"]
                        )
                    if self.config["stt_engine"] == "whisper" and HAS_WHISPER:
                        text = self._listener._transcribe_whisper(audio)
                    else:
                        text = self._listener._transcribe_google(audio)
            except sr.WaitTimeoutError:
                error = "timeout"
            except sr.UnknownValueError:
                error = "unknown"
            except sr.RequestError as e:
                error = f"net:{e}"
            except Exception as e:
                error = f"err:{e}"

            self._handle_result(text, error)

        self._processing = True
        threading.Thread(target=_listen_thread, daemon=True).start()

    def _handle_result(self, text, error):
        """Handle STT result."""
        self._status("IDLE")

        if not text:
            if error and error.startswith("net:"):
                self._log(f"SYS: Network error: {error}")
            else:
                self._log("SYS: No voice detected. Listening again...")
            self._processing = False
            if self._auto_active:
                threading.Timer(1.0, self._auto_cycle).start()
            return

        self._log(f"You (voice): {text}")
        self._status("THINKING")

        # Call the process callback
        if self._on_text_callback:
            self._on_text_callback(text)

        if self._process_callback:
            def _process_thread():
                try:
                    response = self._process_callback(text)
                    if response:
                        self._status("SPEAKING")
                        self._log(f"J.A.R.V.I.S.: {response}")

                        def _after_response():
                            self._status("DONE")
                            self.speak("Done, sir.", on_done=self._after_done)

                        self.speak(response, on_done=_after_response)
                    else:
                        self._processing = False
                        if self._auto_active:
                            threading.Timer(1.0, self._auto_cycle).start()
                except Exception as e:
                    self._log(f"SYS: Error: {e}")
                    self._processing = False
                    if self._auto_active:
                        threading.Timer(2.0, self._auto_cycle).start()

            threading.Thread(target=_process_thread, daemon=True).start()
        else:
            self._processing = False
            if self._auto_active:
                threading.Timer(1.0, self._auto_cycle).start()

    def _after_done(self):
        """After 'Done sir' - restart listening."""
        self._status("IDLE")
        self._processing = False
        self._log("SYS: Done sir. Listening for next command...")
        if self._auto_active:
            threading.Timer(1.0, self._auto_cycle).start()

    def speak_with_main_thread_callbacks(self, text: str, on_done: Callable = None):
        """Speak with callbacks guaranteed to run on Qt main thread."""
        if not self._tts:
            self._log("SYS: TTS engine not available")
            if on_done:
                _dispatch_main(on_done)
            return
        # Wrap on_done to ensure main-thread dispatch
        wrapped = on_done
        self._tts.speak(text, on_done=wrapped)

    def update_config(self, key: str, value):
        """Update a config value and reinitialize engines if needed."""
        self.config[key] = value
        save_voice_config(self.config)

        # Reinitialize if engine changed
        if key in ("tts_engine", "tts_voice", "tts_rate", "tts_volume"):
            self._init_engines()
        elif key in ("stt_engine", "stt_language", "energy_threshold",
                      "pause_threshold", "listen_timeout", "phrase_time_limit"):
            self._init_engines()

    def get_status(self) -> dict:
        """Get current system status."""
        return {
            "tts_engine": self.config["tts_engine"],
            "tts_voice": self.config["tts_voice"],
            "stt_engine": self.config["stt_engine"],
            "has_tts": self.has_tts,
            "has_stt": self.has_stt,
            "has_edge_tts": HAS_EDGE_TTS,
            "has_pyttsx3": HAS_PYTTSX3,
            "has_whisper": HAS_WHISPER,
            "has_sr": HAS_SR,
            "auto_active": self._auto_active,
            "muted": self.muted,
        }
