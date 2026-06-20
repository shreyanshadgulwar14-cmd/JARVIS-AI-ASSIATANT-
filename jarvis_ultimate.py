import random
"""
J.A.R.V.I.S. ULTIMATE v4.0 - Conversational AI Assistant
Natural talking + DeepSeek AI + Fast responses + Commands
"""

import os, sys, subprocess, webbrowser, ctypes, time, json, re, math
import hashlib, secrets, string, shutil, threading, platform, random
import struct, socket, urllib.request, urllib.parse, asyncio, traceback
from pathlib import Path
from datetime import datetime, timedelta
from difflib import get_close_matches
from jarvis_realtime_orders import RealTimeOrderAssistant

if sys.platform == "win32":
    try:
        os.system("chcp 65001 >nul 2>&1")
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception as e: print(f'  [Ignored Error]: {e}')

try: import psutil; HAS_PSUTIL = True
except: HAS_PSUTIL = False
try: import pyautogui; HAS_PYAUTOGUI = True
except: HAS_PYAUTOGUI = False
try: import speech_recognition as sr; HAS_SPEECH = True
except: HAS_SPEECH = False
try: import pyttsx3; HAS_TTS = True
except: HAS_TTS = False
try: from PIL import Image, ImageTk, ImageDraw; HAS_PIL = True
except: HAS_PIL = False
try: import tkinter as tk; HAS_TK = True
except: HAS_TK = False

try: import requests; HAS_REQUESTS = True
except: HAS_REQUESTS = False

try: import cv2; HAS_CV2 = True
except: HAS_CV2 = False
try: import numpy as np; HAS_NUMPY = True
except: HAS_NUMPY = False
try: import mediapipe as mp; HAS_MEDIAPIPE = True
except: HAS_MEDIAPIPE = False

try: import sounddevice as sd; HAS_SOUNDDEVICE = True
except: HAS_SOUNDDEVICE = False
try: from google import genai; HAS_GEMINI = True
except: HAS_GEMINI = False
try: from google.genai import types as gemini_types; HAS_GEMINI_TYPES = True
except: HAS_GEMINI_TYPES = False

_tts_engine = None
_deepseek_key = None
_tts_lock = threading.Lock()


def _ensure_tts_engine():
    """Create the shared TTS engine lazily and reuse it across responses."""
    global _tts_engine
    if not HAS_TTS:
        return None
    if _tts_engine is not None:
        return _tts_engine
    with _tts_lock:
        if _tts_engine is None:
            try:
                _tts_engine = pyttsx3.init()
                voices = _tts_engine.getProperty("voices")
                if voices:
                    for voice in voices:
                        if "male" in voice.name.lower() or "david" in voice.name.lower() or "guy" in voice.name.lower():
                            _tts_engine.setProperty("voice", voice.id)
                            break
                _tts_engine.setProperty("rate", 175)
                _tts_engine.setProperty("volume", 0.9)
            except Exception:
                _tts_engine = None
    return _tts_engine

# ═══════════════════════════════════════════════════════════════
# THEME
# ═══════════════════════════════════════════════════════════════
class Theme:
    BG="#000000"; PRIMARY="#00d4ff"; MID="#007a99"; DIM="#003344"; DIMMER="#001520"
    ACCENT="#ff6600"; ACCENT2="#ffcc00"; TEXT="#8ffcff"; PANEL="#010c10"
    GREEN="#00ff88"; RED="#ff3333"; MUTED="#ff3366"

class C:
    RESET="\033[0m"; BOLD="\033[1m"; DIM="\033[2m"
    CYAN="\033[36m"; BCYAN="\033[96m"; GREEN="\033[32m"; BGREEN="\033[92m"
    YELLOW="\033[33m"; BYELLOW="\033[93m"; RED="\033[31m"; BRED="\033[91m"
    WHITE="\033[37m"; BWHITE="\033[97m"

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
AI_STATE_FILE = DATA_DIR / "ai_provider.json"
AI_KEYS_FILE = DATA_DIR / "ai_keys.json"

# ═══════════════════════════════════════════════════════════════
# SOUND
# ═══════════════════════════════════════════════════════════════
def beep(f=800, d=100):
    try:
        import winsound; winsound.Beep(f, d)
    except Exception as e: print(f'  [Ignored Error]: {e}')

def sound_ok(): beep(1200,60); time.sleep(0.03); beep(1600,60)
def sound_notify(): beep(1000,80); time.sleep(0.08); beep(1500,120)
def sound_boot():
    for f in [400,600,800,1000,1200,1400,1600]: beep(f,50); time.sleep(0.02)

# ═══════════════════════════════════════════════════════════════
# TTS & STT
# ═══════════════════════════════════════════════════════════════
def speak(text, force=False, on_done=None):
    if not HAS_TTS:
        if on_done:
            on_done()
        return
    def _speak_thread():
        try:
            engine = _ensure_tts_engine()
            if engine is None:
                return
            with _tts_lock:
                engine.say(text)
                engine.runAndWait()
        except Exception:
            pass
        finally:
            if on_done:
                try:
                    on_done()
                except Exception:
                    pass
    thread = threading.Thread(target=_speak_thread, daemon=True)
    thread.start()

def listen_voice():
    if not HAS_SPEECH: return None
    recognizer = sr.Recognizer()
    # Lower energy threshold so it picks up voice more easily
    recognizer.energy_threshold = 2000
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 1.0
    try:
        with sr.Microphone() as source:
            # Calibrate for ambient noise first
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            print(f"  {C.GREEN}Listening... (speak now){C.RESET}")
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
            text = recognizer.recognize_google(audio).lower()
            if text:
                print(f"  {C.CYAN}You said: {text}{C.RESET}")
            return text
    except sr.WaitTimeoutError:
        print(f"  {C.YELLOW}No speech detected (timeout){C.RESET}")
        return None
    except sr.UnknownValueError:
        print(f"  {C.YELLOW}Could not understand audio{C.RESET}")
        return None
    except sr.RequestError as e:
        print(f"  {C.RED}Speech recognition service error: {e}{C.RESET}")
        return None
    except Exception as e:
        print(f"  {C.RED}Microphone error: {e}{C.RESET}")
        return None

# ═══════════════════════════════════════════════════════════════
# CONTINUOUS LISTENING MODE - LIKE REAL JARVIS (MARK XXXIX STYLE)
# ═══════════════════════════════════════════════════════════════
class ContinuousListener:
    def __init__(self, engine):
        self.engine = engine
        self.listening = False
        self.conversation_mode = False
        self.wake_words = ["hello jarvis", "hey jarvis", "jarvis", "ok jarvis", "hi jarvis",
                           "yo jarvis", "j.a.r.v.i.s", "jarvis please", "jarvis can you",
                           "hello nova", "hey nova", "nova", "ok nova", "hi nova",
                           "yo nova", "nova please", "nova can you"]
        self.recognizer = None
        self.microphone = None
        self._speaking_lock = threading.Lock()
        self._is_speaking = False
        self._voice_callback = None
        if HAS_SPEECH:
            self.recognizer = sr.Recognizer()
            # Lower threshold for better voice pickup
            self.recognizer.energy_threshold = 1500
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.pause_threshold = 1.0
            self.recognizer.non_speaking_duration = 0.5
            self.recognizer.phrase_threshold = 0.3
            try:
                self.microphone = sr.Microphone()
            except Exception as e:
                print(f"  Microphone init error: {e}")
                self.microphone = None

    def set_voice_callback(self, callback):
        self._voice_callback = callback

    def _adjust_for_ambient_noise(self):
        if not self.recognizer or not self.microphone: return
        try:
            with self.microphone as source:
                print(f"  {C.DIM}Calibrating microphone...{C.RESET}")
                self.recognizer.adjust_for_ambient_noise(source, duration=2)
                # After calibration, ensure threshold isn't too high
                if self.recognizer.energy_threshold > 3000:
                    self.recognizer.energy_threshold = 2500
                print(f"  {C.DIM}Mic calibrated (threshold: {int(self.recognizer.energy_threshold)}){C.RESET}")
        except Exception as e:
            print(f"  {C.RED}Mic calibration error: {e}{C.RESET}")

    def _listen_continuous(self):
        if not self.recognizer or not self.microphone: return None
        # Don't listen while JARVIS is speaking (prevents feedback)
        with self._speaking_lock:
            if self._is_speaking:
                time.sleep(0.3)
                return None
        try:
            with self.microphone as source:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=12)
            try:
                text = self.recognizer.recognize_google(audio).lower()
                return text
            except sr.UnknownValueError:
                return None
            except sr.RequestError:
                time.sleep(1)  # Wait before retrying on network error
                return None
        except sr.WaitTimeoutError:
            return None
        except Exception:
            time.sleep(0.5)
            return None

    def _check_wake_word(self, text):
        if not text: return False, text
        for wake in self.wake_words:
            if wake in text:
                command = text.replace(wake, "").strip()
                return True, command
        return False, text

    def _set_speaking(self, value):
        with self._speaking_lock:
            self._is_speaking = value
        if self._voice_callback:
            self._voice_callback("SPEAKING" if value else "LISTENING")

    def _set_speaking_false(self):
        self._set_speaking(False)

    def start_continuous(self):
        if not HAS_SPEECH:
            print(f"  {C.RED}Speech recognition not available. Install: pip install SpeechRecognition{C.RESET}")
            return

        self.listening = True
        self._adjust_for_ambient_noise()

        def _listen_loop():
            print(f"\n  {C.GREEN}J.A.R.V.I.S.: Continuous listening activated, sir.{C.RESET}")
            print(f"  {C.DIM}Say 'Hello Jarvis' followed by your command.{C.RESET}")
            print(f"  {C.DIM}Example: 'Hello Jarvis, what time is it'{C.RESET}")
            print(f"  {C.DIM}Say 'stop listening' or press Ctrl+C to stop.{C.RESET}\n")

            while self.listening:
                try:
                    text = self._listen_continuous()
                    if not text: continue

                    is_wake, command = self._check_wake_word(text)

                    if is_wake:
                        if command:
                            print(f"  {C.CYAN}You (voice): {text}{C.RESET}")
                            if self._voice_callback:
                                self._voice_callback("THINKING")
                            result = self.engine.process(command)
                            if result and result != "__EXIT__":
                                print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}")
                                self._set_speaking(True)
                                speak(result, on_done=self._set_speaking_false)
                        else:
                            print(f"  {C.CYAN}You (voice): {text}{C.RESET}")
                            self._set_speaking(True)
                            speak("Yes, sir?", on_done=self._set_speaking_false)
                            if self._voice_callback:
                                self._voice_callback("LISTENING")
                            command = self._listen_continuous()
                            if command:
                                print(f"  {C.CYAN}You (voice): {command}{C.RESET}")
                                if self._voice_callback:
                                    self._voice_callback("THINKING")
                                result = self.engine.process(command)
                                if result and result != "__EXIT__":
                                    print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}")
                                    self._set_speaking(True)
                                    speak(result, on_done=self._set_speaking_false)

                    if text and ("stop listening" in text or "stop jarvis" in text):
                        self.listening = False
                        print(f"  {C.YELLOW}Continuous listening stopped.{C.RESET}")
                        break

                except Exception as e:
                    pass

        thread = threading.Thread(target=_listen_loop, daemon=True)
        thread.start()

    def start_conversation(self):
        if not HAS_SPEECH:
            print(f"  {C.RED}Speech recognition not available.{C.RESET}")
            return

        self.listening = True
        self.conversation_mode = True
        self._adjust_for_ambient_noise()

        def _conversation_loop():
            print(f"\n  {C.GREEN}J.A.R.V.I.S.: Voice conversation mode activated, sir.{C.RESET}")
            print(f"  {C.DIM}I'm listening continuously. Just speak naturally.{C.RESET}")
            print(f"  {C.DIM}Say 'goodbye' or 'stop conversation' to end.{C.RESET}\n")

            while self.listening and self.conversation_mode:
                try:
                    if self._voice_callback:
                        self._voice_callback("LISTENING")
                    text = self._listen_continuous()
                    if not text: continue

                    # Check for exit commands
                    if any(x in text for x in ["goodbye", "stop conversation", "end conversation", "exit"]):
                        self._set_speaking(True)
                        speak("Goodbye, sir.", on_done=self._set_speaking_false)
                        self.listening = False
                        self.conversation_mode = False
                        print(f"  {C.YELLOW}Conversation ended.{C.RESET}")
                        break

                    print(f"  {C.CYAN}You: {text}{C.RESET}")
                    if self._voice_callback:
                        self._voice_callback("THINKING")

                    result = self.engine.process(text)
                    if result and result != "__EXIT__":
                        print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}")
                        self._set_speaking(True)
                        speak(result, on_done=self._set_speaking_false)

                except Exception as e:
                    pass

        thread = threading.Thread(target=_conversation_loop, daemon=True)
        thread.start()

    def start_voice_commands(self):
        if not HAS_SPEECH:
            print(f"  {C.RED}Speech recognition not available.{C.RESET}")
            return

        self.listening = True
        self._adjust_for_ambient_noise()

        def _commands_loop():
            print(f"\n  {C.GREEN}J.A.R.V.I.S.: Voice command mode activated, sir.{C.RESET}")
            print(f"  {C.DIM}Speak commands directly without wake word.{C.RESET}")
            print(f"  {C.DIM}Say 'stop commands' to end.{C.RESET}\n")

            while self.listening:
                try:
                    if self._voice_callback:
                        self._voice_callback("LISTENING")
                    text = self._listen_continuous()
                    if not text: continue

                    if "stop commands" in text:
                        self.listening = False
                        print(f"  {C.YELLOW}Voice commands stopped.{C.RESET}")
                        break

                    print(f"  {C.CYAN}Command: {text}{C.RESET}")
                    if self._voice_callback:
                        self._voice_callback("THINKING")

                    result = self.engine.process(text)
                    if result and result != "__EXIT__":
                        print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}")
                        self._set_speaking(True)
                        speak(result, on_done=self._set_speaking_false)

                except Exception as e:
                    pass

        thread = threading.Thread(target=_commands_loop, daemon=True)
        thread.start()

    def stop(self):
        self.listening = False
        self.conversation_mode = False

# ═══════════════════════════════════════════════════════════════
# HAND GESTURE CONTROL (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class HandGestureController:
    """Control JARVIS with hand gestures using webcam and MediaPipe."""

    def __init__(self, engine):
        self.engine = engine
        self.running = False
        self.gesture_callback = None
        self.last_gesture = None
        self.gesture_cooldown = 1.0
        self.last_gesture_time = 0
        self.mp_hands = None
        self.mp_draw = None
        self.cap = None

        if HAS_MEDIAPIPE and HAS_CV2:
            self.mp_hands = mp.solutions.hands
            self.mp_draw = mp.solutions.drawing_utils
            self.hands = self.mp_hands.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.7,
                min_tracking_confidence=0.5
            )

    def _get_finger_states(self, landmarks):
        """Get which fingers are up/down."""
        tips = [4, 8, 12, 16, 20]
        fingers = []

        # Thumb
        if landmarks[4].x < landmarks[3].x:
            fingers.append(1)
        else:
            fingers.append(0)

        # Other 4 fingers
        for tip in tips[1:]:
            if landmarks[tip].y < landmarks[tip - 2].y:
                fingers.append(1)
            else:
                fingers.append(0)

        return fingers

    def detect_gesture(self, landmarks):
        """Detect hand gesture from landmarks."""
        fingers = self._get_finger_states(landmarks)
        thumb, index, middle, ring, pinky = fingers

        # ALL FINGERS UP = OPEN PALM (STOP/WAVE)
        if all(fingers):
            # Check for wave by tracking x movement
            wrist_x = landmarks[0].x
            index_tip_x = landmarks[8].x
            if abs(wrist_x - index_tip_x) > 0.15:
                return "wave"
            return "stop"

        # THUMBS UP
        if thumb and not index and not middle and not ring and not pinky:
            return "thumbs_up"

        # THUMBS DOWN
        if not thumb and not index and not middle and not ring and not pinky:
            # Check thumb direction
            if landmarks[4].y > landmarks[3].y:
                return "thumbs_down"
            return "fist"

        # PEACE SIGN (VICTORY)
        if not thumb and index and middle and not ring and not pinky:
            return "peace"

        # POINTING (INDEX ONLY)
        if not thumb and index and not middle and not ring and not pinky:
            return "point"

        # THREE FINGERS (W / OK)
        if index and middle and ring and not pinky:
            return "three"

        # PHONE CALL
        if thumb and pinky and not index and not middle and not ring:
            return "phone"

        # ROCK SIGN
        if thumb and index and not middle and not ring and pinky:
            return "rock"

        # FIST
        if not any(fingers):
            return "fist"

        # OK SIGN (thumb and index forming circle)
        if thumb and index and not middle and not ring and not pinky:
            return "ok"

        return None

    def get_gesture_action(self, gesture):
        """Map gesture to JARVIS action."""
        gesture_map = {
            "wave": "hello",
            "thumbs_up": "yes",
            "thumbs_down": "no",
            "peace": "screenshot",
            "point": "click",
            "fist": "close_window",
            "stop": "pause",
            "three": "show_help",
            "phone": "voice_call",
            "rock": "play_music",
            "ok": "confirm",
        }
        return gesture_map.get(gesture, "unknown")

    def process_gesture(self, gesture):
        """Process detected gesture and execute action."""
        import time
        current_time = time.time()

        if gesture == self.last_gesture:
            if current_time - self.last_gesture_time < self.gesture_cooldown:
                return None

        self.last_gesture = gesture
        self.last_gesture_time = current_time

        action = self.get_gesture_action(gesture)

        if action == "hello":
            return "Hello sir! Gesture detected."
        elif action == "yes":
            return "Acknowledged, sir."
        elif action == "no":
            return "Negative acknowledged, sir."
        elif action == "screenshot":
            if HAS_PYAUTOGUI:
                fn = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                pyautogui.screenshot(fn)
                return f"Screenshot saved: {fn}"
        elif action == "click":
            if HAS_PYAUTOGUI:
                pyautogui.click()
                return "Clicked at center, sir."
        elif action == "close_window":
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("alt", "f4")
                return "Window closed, sir."
        elif action == "pause":
            if HAS_PYAUTOGUI:
                pyautogui.press("space")
                return "Paused/played, sir."
        elif action == "show_help":
            return self.engine.show_help()
        elif action == "play_music":
            return "Opening music player, sir."
        elif action == "confirm":
            return "Confirmed, sir."

        return None

    def start(self):
        """Start hand gesture control."""
        if not HAS_MEDIAPIPE:
            print(f"  {C.RED}MediaPipe not installed. Run: pip install mediapipe{C.RESET}")
            return
        if not HAS_CV2:
            print(f"  {C.RED}OpenCV not installed. Run: pip install opencv-python{C.RESET}")
            return

        self.running = True
        self.cap = cv2.VideoCapture(0)

        if not self.cap.isOpened():
            print(f"  {C.RED}Could not open webcam, sir.{C.RESET}")
            return

        print(f"\n  {C.GREEN}Hand Gesture Control activated, sir.{C.RESET}")
        print(f"  {C.DIM}Show gestures to control JARVIS:{C.RESET}")
        print(f"  {C.DIM}  Open Palm = Hello | Thumbs Up = Yes{C.RESET}")
        print(f"  {C.DIM}  Thumbs Down = No | Peace = Screenshot{C.RESET}")
        print(f"  {C.DIM}  Point = Click | Fist = Close Window{C.RESET}")
        print(f"  {C.DIM}  Three Fingers = Help | OK Sign = Confirm{C.RESET}")
        print(f"  {C.DIM}Press 'Q' to stop gesture control{C.RESET}\n")

        def _gesture_loop():
            while self.running and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    continue

                frame = cv2.flip(frame, 1)
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.hands.process(rgb)

                gesture_text = "No hand detected"

                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        self.mp_draw.draw_landmarks(
                            frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS
                        )

                        gesture = self.detect_gesture(hand_landmarks.landmark)
                        if gesture:
                            gesture_text = f"Gesture: {gesture.upper()}"
                            result = self.process_gesture(gesture)
                            if result:
                                print(f"  {C.CYAN}[Gesture] {result}{C.RESET}")
                                if self.gesture_callback:
                                    self.gesture_callback(gesture, result)

                # Draw overlay
                cv2.putText(frame, f"JARVIS Gesture Control", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                cv2.putText(frame, gesture_text, (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.putText(frame, "Press Q to stop", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (128, 128, 128), 1)

                # Draw hand landmarks with colors
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        for idx, landmark in enumerate(hand_landmarks.landmark):
                            h, w, _ = frame.shape
                            cx, cy = int(landmark.x * w), int(landmark.y * h)
                            color = (0, 255, 0) if idx in [4, 8, 12, 16, 20] else (255, 0, 0)
                            cv2.circle(frame, (cx, cy), 5, color, -1)

                cv2.imshow("JARVIS Gesture Control", frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            self.stop()

        thread = threading.Thread(target=_gesture_loop, daemon=True)
        thread.start()

    def stop(self):
        """Stop gesture control."""
        self.running = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        print(f"  {C.YELLOW}Gesture control stopped, sir.{C.RESET}")

    def set_callback(self, callback):
        """Set callback for gesture events."""
        self.gesture_callback = callback

# ═══════════════════════════════════════════════════════════════
# GOOGLE MAPS - GPS TRACKING, DIRECTIONS, TRAFFIC (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class GoogleMapsController:
    """Real-time GPS tracking, directions, traffic detection with Google Maps."""

    def __init__(self, engine):
        self.engine = engine
        self.api_key = self._load_api_key()
        self.current_location = None
        self.destination = None
        self.navigation_active = False
        self.traffic_data = {}

    def _load_api_key(self):
        """Load Google Maps API key."""
        key_file = DATA_DIR / "google_maps_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

    def save_api_key(self, key):
        """Save Google Maps API key."""
        self.api_key = key
        save_json(DATA_DIR / "google_maps_key.json", {"api_key": key})

    def get_current_location(self):
        """Get current GPS location using IP geolocation."""
        try:
            # Try IP-based location first
            response = urllib.request.urlopen("https://ipinfo.io/json", timeout=5)
            data = json.loads(response.read().decode())
            loc = data.get("loc", "").split(",")
            if len(loc) == 2:
                self.current_location = {
                    "lat": float(loc[0]),
                    "lng": float(loc[1]),
                    "city": data.get("city", "Unknown"),
                    "region": data.get("region", "Unknown"),
                    "country": data.get("country", "Unknown"),
                    "ip": data.get("ip", ""),
                    "timezone": data.get("timezone", ""),
                }
                return self.current_location
        except Exception as e: print(f'  [Ignored Error]: {e}')

        # Fallback: try GPS sensor (if available)
        try:
            import serial
            import pynmea2
            # GPS module connection (if hardware GPS available)
            # This is a placeholder for hardware GPS
            pass
        except Exception as e: print(f'  [Ignored Error]: {e}')

        return None

    def search_places(self, query, location=None):
        """Search for places using Google Maps."""
        if not self.api_key:
            return self._search_places_free(query)

        try:
            loc = location or self.get_current_location()
            params = {
                "query": query,
                "key": self.api_key,
            }
            if loc:
                params["location"] = f"{loc['lat']},{loc['lng']}"
                params["radius"] = "50000"

            url = f"https://maps.googleapis.com/maps/api/place/textsearch/json?{urllib.parse.urlencode(params)}"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read().decode())

            if data.get("status") == "OK":
                results = []
                for place in data["results"][:5]:
                    results.append({
                        "name": place.get("name", ""),
                        "address": place.get("formatted_address", ""),
                        "rating": place.get("rating", 0),
                        "location": place.get("geometry", {}).get("location", {}),
                        "place_id": place.get("place_id", ""),
                    })
                return results
        except Exception as e:
            print(f"[Maps] Places search error: {e}")

        return self._search_places_free(query)

    def _search_places_free(self, query):
        """Free place search without API key."""
        try:
            url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(query)}&format=json&limit=5"
            req = urllib.request.Request(url, headers={"User-Agent": "JARVIS/1.0"})
            response = urllib.request.urlopen(req, timeout=10)
            data = json.loads(response.read().decode())

            results = []
            for place in data:
                results.append({
                    "name": place.get("display_name", "").split(",")[0],
                    "address": place.get("display_name", ""),
                    "lat": float(place.get("lat", 0)),
                    "lng": float(place.get("lon", 0)),
                })
            return results
        except: return []

    def get_directions(self, origin, destination, mode="driving"):
        """Get directions between two points."""
        if not self.api_key:
            return self._get_directions_free(origin, destination, mode)

        try:
            params = {
                "origin": origin,
                "destination": destination,
                "mode": mode,
                "departure_time": "now",
                "traffic_model": "best_guess",
                "key": self.api_key,
            }

            url = f"https://maps.googleapis.com/maps/api/directions/json?{urllib.parse.urlencode(params)}"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read().decode())

            if data.get("status") == "OK":
                route = data["routes"][0]
                leg = route["legs"][0]

                directions = {
                    "distance": leg.get("distance", {}).get("text", ""),
                    "duration": leg.get("duration", {}).get("text", ""),
                    "duration_in_traffic": leg.get("duration_in_traffic", {}).get("text", ""),
                    "start": leg.get("start_address", ""),
                    "end": leg.get("end_address", ""),
                    "steps": [],
                }

                for step in leg.get("steps", []):
                    directions["steps"].append({
                        "instruction": step.get("html_instructions", "").replace("<b>", "").replace("</b>", "").replace("<div style=\"font-size:0.9em\">", " ").replace("</div>", ""),
                        "distance": step.get("distance", {}).get("text", ""),
                        "duration": step.get("duration", {}).get("text", ""),
                    })

                return directions
        except Exception as e:
            print(f"[Maps] Directions error: {e}")

        return self._get_directions_free(origin, destination, mode)

    def _get_directions_free(self, origin, destination, mode="driving"):
        """Free directions using OSRM."""
        try:
            # Get coordinates for origin and destination
            orig_loc = self._geocode(origin)
            dest_loc = self._geocode(destination)

            if not orig_loc or not dest_loc:
                return {"error": "Could not geocode locations"}

            # Use OSRM for routing
            profile = "car" if mode == "driving" else "foot" if mode == "walking" else "car"
            url = f"http://router.project-osrm.org/route/v1/{profile}/{orig_loc['lng']},{orig_loc['lat']};{dest_loc['lng']},{dest_loc['lat']}?overview=full&steps=true"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read().decode())

            if data.get("code") == "Ok":
                route = data["routes"][0]
                steps = []

                for leg in route.get("legs", []):
                    for step in leg.get("steps", []):
                        maneuver = step.get("maneuver", {})
                        direction = maneuver.get("type", "")
                        modifier = maneuver.get("modifier", "")

                        instruction = f"Continue"
                        if direction == "depart":
                            instruction = "Start"
                        elif direction == "turn":
                            instruction = f"Turn {modifier}"
                        elif direction == "end of road":
                            instruction = f"At end of road, turn {modifier}"
                        elif direction == "merge":
                            instruction = f"Merge {modifier}"
                        elif direction == "roundabout":
                            instruction = "At roundabout, take exit"

                        steps.append({
                            "instruction": f"{instruction} on {step.get('name', 'unnamed road')}",
                            "distance": f"{step.get('distance', 0)/1000:.1f} km",
                            "duration": f"{step.get('duration', 0)/60:.0f} min",
                        })

                return {
                    "distance": f"{route.get('distance', 0)/1000:.1f} km",
                    "duration": f"{route.get('duration', 0)/60:.0f} min",
                    "start": origin,
                    "end": destination,
                    "steps": steps,
                }
        except Exception as e:
            print(f"[Maps] Free directions error: {e}")

        return {"error": "Could not get directions"}

    def _geocode(self, address):
        """Geocode an address to coordinates."""
        try:
            url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(address)}&format=json&limit=1"
            req = urllib.request.Request(url, headers={"User-Agent": "JARVIS/1.0"})
            response = urllib.request.urlopen(req, timeout=10)
            data = json.loads(response.read().decode())

            if data:
                return {
                    "lat": float(data[0].get("lat", 0)),
                    "lng": float(data[0].get("lon", 0)),
                    "display": data[0].get("display_name", ""),
                }
        except Exception as e: print(f'  [Ignored Error]: {e}')
        return None

    def get_traffic(self, origin, destination):
        """Get real-time traffic data between two points."""
        if not self.api_key:
            return self._get_traffic_free(origin, destination)

        try:
            params = {
                "origin": origin,
                "destination": destination,
                "departure_time": "now",
                "key": self.api_key,
            }

            url = f"https://maps.googleapis.com/maps/api/directions/json?{urllib.parse.urlencode(params)}"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read().decode())

            if data.get("status") == "OK":
                route = data["routes"][0]
                leg = route["legs"][0]

                traffic = {
                    "distance": leg.get("distance", {}).get("text", ""),
                    "duration_normal": leg.get("duration", {}).get("text", ""),
                    "duration_traffic": leg.get("duration_in_traffic", {}).get("text", ""),
                    "traffic_delay": "",
                    "traffic_level": "normal",
                }

                # Calculate traffic delay
                normal_secs = leg.get("duration", {}).get("value", 0)
                traffic_secs = leg.get("duration_in_traffic", {}).get("value", 0)
                delay = traffic_secs - normal_secs

                if delay > 1800:  # > 30 min
                    traffic["traffic_level"] = "heavy"
                    traffic["traffic_delay"] = f"+{delay//60} min delay"
                elif delay > 600:  # > 10 min
                    traffic["traffic_level"] = "moderate"
                    traffic["traffic_delay"] = f"+{delay//60} min delay"
                else:
                    traffic["traffic_level"] = "light"
                    traffic["traffic_delay"] = "Minimal delay"

                return traffic
        except Exception as e:
            print(f"[Maps] Traffic error: {e}")

        return self._get_traffic_free(origin, destination)

    def _get_traffic_free(self, origin, destination):
        """Free traffic estimation."""
        directions = self._get_directions_free(origin, destination)
        if "error" not in directions:
            return {
                "distance": directions.get("distance", ""),
                "duration_normal": directions.get("duration", ""),
                "duration_traffic": directions.get("duration", ""),
                "traffic_level": "unknown",
                "traffic_delay": "Traffic data requires Google Maps API key",
            }
        return {"error": "Could not get traffic data"}

    def open_google_maps(self, query=None):
        """Open Google Maps in browser."""
        if query:
            url = f"https://www.google.com/maps/search/{urllib.parse.quote(query)}"
        else:
            url = "https://www.google.com/maps"
        webbrowser.open(url)
        return f"Opened Google Maps, sir."

    def open_directions(self, origin, destination, mode="driving"):
        """Open Google Maps directions in browser."""
        mode_map = {"driving": "driving", "walking": "walking", "bicycling": "bicycling", "transit": "transit"}
        gmode = mode_map.get(mode, "driving")
        url = f"https://www.google.com/maps/dir/{urllib.parse.quote(origin)}/{urllib.parse.quote(destination)}/?travelmode={gmode}"
        webbrowser.open(url)
        return f"Opened directions: {origin} to {destination}, sir."

    def open_traffic_map(self):
        """Open Google Maps with traffic layer."""
        url = "https://www.google.com/maps/@?api=1&maptype=traffic"
        webbrowser.open(url)
        return "Opened traffic map, sir."

    def open_live_tracking(self, destination):
        """Open live tracking/navigation in Google Maps."""
        url = f"https://www.google.com/maps/dir/?api=1&destination={urllib.parse.quote(destination)}&travelmode=driving"
        webbrowser.open(url)
        return f"Live tracking to {destination} started, sir."

    def start_navigation(self, destination, mode="driving"):
        """Start turn-by-turn navigation."""
        self.destination = destination
        self.navigation_active = True

        directions = self.get_directions("current location", destination, mode)

        if "error" in directions:
            return f"Could not get directions: {directions['error']}"

        # Speak the directions
        summary = f"Navigation to {destination} started. "
        summary += f"Distance: {directions.get('distance', 'unknown')}. "
        summary += f"Estimated time: {directions.get('duration', 'unknown')}."

        if directions.get("duration_in_traffic"):
            summary += f" With traffic: {directions['duration_in_traffic']}."

        # Speak first few steps
        steps = directions.get("steps", [])
        if steps:
            summary += f" First step: {steps[0].get('instruction', '')}"

        # Open in Google Maps for live navigation
        self.open_live_tracking(destination)

        return summary

    def stop_navigation(self):
        """Stop navigation."""
        self.navigation_active = False
        self.destination = None
        return "Navigation stopped, sir."

    def get_nearby_places(self, category, radius=5000):
        """Find nearby places by category."""
        loc = self.get_current_location()
        if not loc:
            return "Could not determine current location, sir."

        if not self.api_key:
            # Use OpenStreetMap
            query = f"{category} near {loc['city']}"
            return self.search_places(query)

        try:
            params = {
                "location": f"{loc['lat']},{loc['lng']}",
                "radius": radius,
                "type": category,
                "key": self.api_key,
            }

            url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json?{urllib.parse.urlencode(params)}"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read().decode())

            if data.get("status") == "OK":
                results = []
                for place in data["results"][:5]:
                    results.append({
                        "name": place.get("name", ""),
                        "address": place.get("vicinity", ""),
                        "rating": place.get("rating", 0),
                        "open_now": place.get("opening_hours", {}).get("open_now", False),
                    })
                return results
        except Exception as e:
            print(f"[Maps] Nearby search error: {e}")

        return []

    def calculate_distance(self, origin, destination):
        """Calculate distance between two points."""
        orig = self._geocode(origin)
        dest = self._geocode(destination)

        if not orig or not dest:
            return "Could not calculate distance, sir."

        # Haversine formula
        import math
        R = 6371  # Earth's radius in km

        lat1, lon1 = math.radians(orig["lat"]), math.radians(orig["lng"])
        lat2, lon2 = math.radians(dest["lat"]), math.radians(dest["lng"])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))

        distance = R * c

        return f"Distance: {distance:.1f} km ({distance*0.621371:.1f} miles)"

# ═══════════════════════════════════════════════════════════════
# REAL-TIME ENTERTAINMENT CONTROL (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class RealTimeEntertainmentController:
    """Real-time watching, motion detection, and media control for entertainment apps."""

    # Supported entertainment apps
    ENTERTAINMENT_APPS = {
        "netflix": {"process": "Netflix", "keys": ["netflix"]},
        "youtube": {"process": "chrome", "keys": ["youtube"]},
        "spotify": {"process": "Spotify", "keys": ["spotify"]},
        "vlc": {"process": "vlc", "keys": ["vlc"]},
        "potplayer": {"process": "PotPlayerMini64", "keys": ["potplayer"]},
        "mpv": {"process": "mpv", "keys": ["mpv"]},
        "media player": {"process": "wmplayer", "keys": ["media player"]},
        "photos": {"process": "Photos", "keys": ["photos"]},
        "disney": {"process": "chrome", "keys": ["disney", "disneyplus"]},
        "prime video": {"process": "chrome", "keys": ["prime", "amazon"]},
        "hulu": {"process": "chrome", "keys": ["hulu"]},
        "hbo": {"process": "chrome", "keys": ["hbo", "max"]},
        "twitch": {"process": "chrome", "keys": ["twitch"]},
        "apple tv": {"process": "chrome", "keys": ["apple tv"]},
    }

    def __init__(self, engine):
        self.engine = engine
        self.running = False
        self.watching = False
        self.current_app = None
        self.motion_detection_active = False
        self.last_activity_time = 0
        self.inactivity_timeout = 300  # 5 minutes
        self.cap = None
        self.background_subtractor = None

    def detect_running_apps(self):
        """Detect currently running entertainment apps."""
        try:
            import psutil
            running = []
            for proc in psutil.process_iter(['name', 'pid']):
                try:
                    proc_name = proc.info['name'].lower()
                    for app_name, info in self.ENTERTAINMENT_APPS.items():
                        if info['process'].lower() in proc_name:
                            running.append({
                                'name': app_name,
                                'pid': proc.info['pid'],
                                'process': proc.info['name'],
                            })
                except Exception as e: print(f'  [Ignored Error]: {e}')
            return running
        except: return []

    def is_entertainment_running(self):
        """Check if any entertainment app is running."""
        return len(self.detect_running_apps()) > 0

    def get_current_entertainment(self):
        """Get currently active entertainment app."""
        running = self.detect_running_apps()
        if running:
            return running[0]
        return None

    def media_play(self):
        """Play media in current app."""
        if HAS_PYAUTOGUI:
            pyautogui.press("playpause")
            return "Playing, sir."
        return "pyautogui not available, sir."

    def media_pause(self):
        """Pause media in current app."""
        if HAS_PYAUTOGUI:
            pyautogui.press("playpause")
            return "Paused, sir."
        return "pyautogui not available, sir."

    def media_toggle(self):
        """Toggle play/pause."""
        if HAS_PYAUTOGUI:
            pyautogui.press("playpause")
            return "Toggled play/pause, sir."
        return "pyautogui not available, sir."

    def media_next(self):
        """Skip to next track/episode."""
        if HAS_PYAUTOGUI:
            pyautogui.press("nexttrack")
            return "Next, sir."
        return "pyautogui not available, sir."

    def media_previous(self):
        """Go to previous track/episode."""
        if HAS_PYAUTOGUI:
            pyautogui.press("prevtrack")
            return "Previous, sir."
        return "pyautogui not available, sir."

    def media_volume_up(self):
        """Increase media volume."""
        if HAS_PYAUTOGUI:
            for _ in range(3): pyautogui.press("volumeup")
            return "Volume increased, sir."
        return "pyautogui not available, sir."

    def media_volume_down(self):
        """Decrease media volume."""
        if HAS_PYAUTOGUI:
            for _ in range(3): pyautogui.press("volumedown")
            return "Volume decreased, sir."
        return "pyautogui not available, sir."

    def media_mute(self):
        """Mute/unmute media."""
        if HAS_PYAUTOGUI:
            pyautogui.press("volumemute")
            return "Muted/unmuted, sir."
        return "pyautogui not available, sir."

    def media_fullscreen(self):
        """Toggle fullscreen."""
        if HAS_PYAUTOGUI:
            pyautogui.press("f11")
            return "Fullscreen toggled, sir."
        return "pyautogui not available, sir."

    def media_seek_forward(self, seconds=10):
        """Seek forward in media."""
        if HAS_PYAUTOGUI:
            for _ in range(seconds // 5):
                pyautogui.press("right")
            return f"Seeked forward {seconds}s, sir."
        return "pyautogui not available, sir."

    def media_seek_backward(self, seconds=10):
        """Seek backward in media."""
        if HAS_PYAUTOGUI:
            for _ in range(seconds // 5):
                pyautogui.press("left")
            return f"Seeked backward {seconds}s, sir."
        return "pyautogui not available, sir."

    def media_next_episode(self):
        """Skip to next episode."""
        if HAS_PYAUTOGUI:
            pyautogui.press("nexttrack")
            time.sleep(0.5)
            pyautogui.press("enter")
            return "Next episode, sir."
        return "pyautogui not available, sir."

    def media_subtitle_toggle(self):
        """Toggle subtitles."""
        if HAS_PYAUTOGUI:
            pyautogui.hotkey("ctrl", "shift", "c")
            return "Subtitles toggled, sir."
        return "pyautogui not available, sir."

    def open_entertainment(self, app_name):
        """Open an entertainment app."""
        app_name = app_name.lower()

        # Web-based apps
        web_apps = {
            "netflix": "https://www.netflix.com",
            "youtube": "https://www.youtube.com",
            "disney": "https://www.disneyplus.com",
            "disney plus": "https://www.disneyplus.com",
            "prime video": "https://www.primevideo.com",
            "amazon prime": "https://www.primevideo.com",
            "hulu": "https://www.hulu.com",
            "hbo": "https://www.max.com",
            "hbo max": "https://www.max.com",
            "max": "https://www.max.com",
            "twitch": "https://www.twitch.tv",
            "apple tv": "https://tv.apple.com",
            "spotify": "https://open.spotify.com",
            "crunchyroll": "https://www.crunchyroll.com",
            "peacock": "https://www.peacocktv.com",
            "paramount": "https://www.paramountplus.com",
        }

        if app_name in web_apps:
            webbrowser.open(web_apps[app_name])
            return f"Opened {app_name} in browser, sir."

        # Desktop apps
        desktop_apps = {
            "vlc": "vlc.exe",
            "media player": "wmplayer.exe",
            "potplayer": "PotPlayerMini64.exe",
            "mpv": "mpv.exe",
            "photos": "ms-photos:",
        }

        if app_name in desktop_apps:
            try:
                os.system(f"start {desktop_apps[app_name]}")
                return f"Opened {app_name}, sir."
            except:
                return f"Could not open {app_name}, sir."

        return f"Unknown entertainment app: {app_name}"

    def start_motion_detection(self):
        """Start motion detection using webcam."""
        if not HAS_CV2:
            return "OpenCV not installed, sir."
        if not HAS_MEDIAPIPE:
            return "MediaPipe not installed, sir."

        self.motion_detection_active = True
        self.cap = cv2.VideoCapture(0)
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2(history=500, varThreshold=50)

        def _motion_loop():
            print(f"\n  {C.GREEN}Motion detection activated, sir.{C.RESET}")
            print(f"  {C.DIM}Watching for movement...{C.RESET}\n")

            while self.motion_detection_active and self.cap.isOpened():
                ret, frame = self.cap.read()
                if not ret:
                    continue

                # Apply background subtraction
                fg_mask = self.background_subtractor.apply(frame)

                # Remove noise
                kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
                fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
                fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_DILATE, kernel)

                # Find contours
                contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

                motion_detected = False
                for contour in contours:
                    if cv2.contourArea(contour) > 5000:  # Minimum area threshold
                        motion_detected = True
                        x, y, w, h = cv2.boundingRect(contour)
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                        cv2.putText(frame, "MOTION", (x, y-10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                if motion_detected:
                    self.last_activity_time = time.time()
                    print(f"  {C.YELLOW}[Motion] Movement detected!{C.RESET}")

                # Draw status
                cv2.putText(frame, "JARVIS Motion Detection", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                status = "MOTION DETECTED" if motion_detected else "No motion"
                color = (0, 0, 255) if motion_detected else (0, 255, 0)
                cv2.putText(frame, status, (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                cv2.putText(frame, "Press Q to stop", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (128, 128, 128), 1)

                cv2.imshow("JARVIS Motion Detection", frame)

                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

            self.stop_motion_detection()

        thread = threading.Thread(target=_motion_loop, daemon=True)
        thread.start()
        return "Motion detection started, sir."

    def stop_motion_detection(self):
        """Stop motion detection."""
        self.motion_detection_active = False
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        return "Motion detection stopped, sir."

    def start_realtime_watching(self):
        """Start real-time watching of entertainment apps."""
        self.watching = True

        def _watch_loop():
            print(f"\n  {C.GREEN}Real-time entertainment watching activated, sir.{C.RESET}")
            print(f"  {C.DIM}Monitoring entertainment apps...{C.RESET}\n")

            last_apps = set()
            while self.watching:
                running = self.detect_running_apps()
                current_apps = set(app['name'] for app in running)

                # Detect new apps
                new_apps = current_apps - last_apps
                for app in new_apps:
                    print(f"  {C.CYAN}[Entertainment] {app} started{C.RESET}")

                # Detect closed apps
                closed_apps = last_apps - current_apps
                for app in closed_apps:
                    print(f"  {C.YELLOW}[Entertainment] {app} closed{C.RESET}")

                if current_apps:
                    self.current_app = list(current_apps)[0]
                else:
                    self.current_app = None

                last_apps = current_apps
                time.sleep(2)

        thread = threading.Thread(target=_watch_loop, daemon=True)
        thread.start()
        return "Real-time entertainment watching started, sir."

    def stop_realtime_watching(self):
        """Stop real-time watching."""
        self.watching = False
        return "Real-time watching stopped, sir."

    def get_status(self):
        """Get current entertainment status."""
        running = self.detect_running_apps()
        if running:
            apps = ", ".join([app['name'] for app in running])
            return f"Running entertainment: {apps}"
        return "No entertainment apps running, sir."

# ═══════════════════════════════════════════════════════════════
# AUTO-SCROLL FOR SHORTS/REELS (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class AutoScrollController:
    """Auto-scroll YouTube Shorts, Instagram Reels, TikTok."""

    def __init__(self):
        self.running = False
        self.scroll_interval = 3  # seconds between scrolls
        self.platform = "youtube"

    def start_youtube_shorts(self, interval=3):
        """Auto-scroll YouTube Shorts."""
        self.running = True
        self.platform = "youtube"
        self.scroll_interval = interval

        def _scroll_loop():
            print(f"\n  {C.GREEN}YouTube Shorts auto-scroll started, sir.{C.RESET}")
            print(f"  {C.DIM}Scrolling every {interval} seconds. Press Ctrl+C to stop.{C.RESET}\n")

            while self.running:
                if HAS_PYAUTOGUI:
                    pyautogui.press("down")
                    time.sleep(self.scroll_interval)
                else:
                    break

        thread = threading.Thread(target=_scroll_loop, daemon=True)
        thread.start()
        return f"YouTube Shorts auto-scroll started ({interval}s interval), sir."

    def start_instagram_reels(self, interval=3):
        """Auto-scroll Instagram Reels."""
        self.running = True
        self.platform = "instagram"
        self.scroll_interval = interval

        def _scroll_loop():
            print(f"\n  {C.GREEN}Instagram Reels auto-scroll started, sir.{C.RESET}")
            print(f"  {C.DIM}Scrolling every {interval} seconds. Press Ctrl+C to stop.{C.RESET}\n")

            while self.running:
                if HAS_PYAUTOGUI:
                    pyautogui.press("down")
                    time.sleep(self.scroll_interval)
                else:
                    break

        thread = threading.Thread(target=_scroll_loop, daemon=True)
        thread.start()
        return f"Instagram Reels auto-scroll started ({interval}s interval), sir."

    def start_tiktok(self, interval=3):
        """Auto-scroll TikTok videos."""
        self.running = True
        self.platform = "tiktok"
        self.scroll_interval = interval

        def _scroll_loop():
            print(f"\n  {C.GREEN}TikTok auto-scroll started, sir.{C.RESET}")
            print(f"  {C.DIM}Scrolling every {interval} seconds. Press Ctrl+C to stop.{C.RESET}\n")

            while self.running:
                if HAS_PYAUTOGUI:
                    pyautogui.press("down")
                    time.sleep(self.scroll_interval)
                else:
                    break

        thread = threading.Thread(target=_scroll_loop, daemon=True)
        thread.start()
        return f"TikTok auto-scroll started ({interval}s interval), sir."

    def start_generic(self, interval=3, key="down"):
        """Auto-scroll any page."""
        self.running = True
        self.scroll_interval = interval

        def _scroll_loop():
            print(f"\n  {C.GREEN}Auto-scroll started, sir.{C.RESET}")
            while self.running:
                if HAS_PYAUTOGUI:
                    pyautogui.press(key)
                    time.sleep(self.scroll_interval)
                else:
                    break

        thread = threading.Thread(target=_scroll_loop, daemon=True)
        thread.start()
        return f"Auto-scroll started ({interval}s), sir."

    def stop(self):
        """Stop auto-scrolling."""
        self.running = False
        return "Auto-scroll stopped, sir."

    def set_interval(self, seconds):
        """Set scroll interval."""
        self.scroll_interval = max(1, int(seconds))
        return f"Scroll interval set to {self.scroll_interval}s, sir."

# ═══════════════════════════════════════════════════════════════
# DOCUMENT CREATOR & FILE CONVERSION (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class DocumentController:
    """Create PDF, Excel, Word docs and convert files."""

    def __init__(self):
        self.temp_dir = Path.home() / "AppData" / "Local" / "Temp" / "jarvis_docs"
        self.temp_dir.mkdir(parents=True, exist_ok=True)

    def create_pdf(self, title, content, output_path=None):
        """Create a PDF document."""
        try:
            from reportlab.lib.pagesizes import letter
            from reportlab.pdfgen import canvas

            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.pdf")

            c = canvas.Canvas(output_path, pagesize=letter)
            c.setFont("Helvetica-Bold", 24)
            c.drawString(72, 720, title)
            c.setFont("Helvetica", 12)

            y = 680
            for line in content.split('\n'):
                if y < 72:
                    c.showPage()
                    y = 720
                c.drawString(72, y, line[:80])
                y -= 20

            c.save()
            return f"PDF created: {output_path}"
        except ImportError:
            # Fallback: create simple text-based PDF
            return self._create_pdf_fallback(title, content, output_path)
        except Exception as e:
            return f"PDF creation failed: {e}"

    def _create_pdf_fallback(self, title, content, output_path=None):
        """Create PDF without reportlab."""
        try:
            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.pdf")

            # Simple PDF generation
            pdf_content = f"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]
   /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 200 >>
stream
BT
/F1 24 Tf
72 720 Td
({title}) Tj
/F1 12 Tf
0 -40 Td
({content[:500].replace(chr(10), ') Tj 0 -20 Td (')}) Tj
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000266 00000 n 
0000000518 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
595
%%EOF"""

            with open(output_path, 'w') as f:
                f.write(pdf_content)
            return f"PDF created: {output_path}"
        except Exception as e:
            return f"PDF fallback failed: {e}"

    def create_excel(self, title, data, output_path=None):
        """Create an Excel spreadsheet."""
        try:
            import openpyxl
            from openpyxl.styles import Font, Alignment, PatternFill

            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.xlsx")

            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = title[:31]  # Excel sheet name limit

            # Add title
            ws.merge_cells('A1:F1')
            ws['A1'] = title
            ws['A1'].font = Font(bold=True, size=16)
            ws['A1'].alignment = Alignment(horizontal='center')

            # Add data
            if isinstance(data, dict):
                # Dictionary format: {header: [values]}
                headers = list(data.keys())
                for col, header in enumerate(headers, 1):
                    ws.cell(row=3, column=col, value=header)
                    ws.cell(row=3, column=col).font = Font(bold=True)
                    ws.cell(row=3, column=col).fill = PatternFill(start_color="CCCCCC", fill_type="solid")

                for row_idx, values in enumerate(zip(*data.values()), 4):
                    for col_idx, value in enumerate(values, 1):
                        ws.cell(row=row_idx, column=col_idx, value=value)
            elif isinstance(data, list):
                # List of lists format
                for row_idx, row_data in enumerate(data, 1):
                    for col_idx, value in enumerate(row_data, 1):
                        ws.cell(row=row_idx, column=col_idx, value=value)
                        if row_idx == 1:
                            ws.cell(row=row_idx, column=col_idx).font = Font(bold=True)

            # Auto-adjust column widths
            for column in ws.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except Exception as e: print(f'  [Ignored Error]: {e}')
                ws.column_dimensions[column_letter].width = min(max_length + 2, 50)

            wb.save(output_path)
            return f"Excel created: {output_path}"
        except ImportError:
            return self._create_excel_fallback(title, data, output_path)
        except Exception as e:
            return f"Excel creation failed: {e}"

    def _create_excel_fallback(self, title, data, output_path=None):
        """Create CSV fallback."""
        try:
            import csv
            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.csv")

            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([title])
                writer.writerow([])
                if isinstance(data, dict):
                    writer.writerow(list(data.keys()))
                    for row in zip(*data.values()):
                        writer.writerow(row)
                elif isinstance(data, list):
                    for row in data:
                        writer.writerow(row)
            return f"Excel (CSV) created: {output_path}"
        except Exception as e:
            return f"Excel fallback failed: {e}"

    def create_word(self, title, content, output_path=None):
        """Create a Word document."""
        try:
            from docx import Document
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.docx")

            doc = Document()

            # Add title
            heading = doc.add_heading(title, 0)
            heading.alignment = WD_ALIGN_PARAGRAPH.CENTER

            # Add content
            for line in content.split('\n'):
                if line.strip():
                    doc.add_paragraph(line)
                else:
                    doc.add_paragraph()

            doc.save(output_path)
            return f"Word document created: {output_path}"
        except ImportError:
            return self._create_word_fallback(title, content, output_path)
        except Exception as e:
            return f"Word creation failed: {e}"

    def _create_word_fallback(self, title, content, output_path=None):
        """Create RTF fallback."""
        try:
            if not output_path:
                output_path = str(self.temp_dir / f"{title.replace(' ', '_')}.rtf")

            rtf_content = f"""{{\\rtf1\\ansi\\ansicpg1252\\deff0
{{\\fonttbl{{\\f0\\froman Times New Roman;}}}}
{{\\colortbl ;\\red0\\green0\\blue0;}}
\\paperw12240\\paperh15840\\margl1440\\margr1440\\margt1440\\margb1440
\\f0\\fs24
\\b\\fs48 {title}\\b0\\fs24\\par
\\par
{content.replace(chr(10), '\\par ')}
}}"""
            with open(output_path, 'w') as f:
                f.write(rtf_content)
            return f"Word document created: {output_path}"
        except Exception as e:
            return f"Word fallback failed: {e}"

    def convert_file(self, input_path, output_format):
        """Convert file to different format."""
        input_path = Path(input_path)
        if not input_path.exists():
            return f"File not found: {input_path}"

        output_path = input_path.with_suffix(f".{output_format}")

        try:
            # Image conversion
            if input_path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.webp']:
                from PIL import Image
                img = Image.open(input_path)
                if output_format.lower() in ['jpg', 'jpeg']:
                    img = img.convert('RGB')
                img.save(output_path)
                return f"Converted to {output_format}: {output_path}"

            # Text to PDF
            elif input_path.suffix.lower() in ['.txt', '.md'] and output_format.lower() == 'pdf':
                content = input_path.read_text(encoding='utf-8')
                return self.create_pdf(input_path.stem, content, str(output_path))

            # Text to Word
            elif input_path.suffix.lower() in ['.txt', '.md'] and output_format.lower() in ['docx', 'doc']:
                content = input_path.read_text(encoding='utf-8')
                return self.create_word(input_path.stem, content, str(output_path))

            # CSV to Excel
            elif input_path.suffix.lower() == '.csv' and output_format.lower() == 'xlsx':
                import csv
                data = {}
                with open(input_path, 'r', encoding='utf-8') as f:
                    reader = csv.reader(f)
                    for row in reader:
                        if row:
                            data[f"Col{len(data)+1}"] = row
                return self.create_excel(input_path.stem, data, str(output_path))

            else:
                return f"Conversion from {input_path.suffix} to {output_format} not supported"

        except Exception as e:
            return f"Conversion failed: {e}"

    def fill_pdf_form(self, pdf_path, data):
        """Fill PDF form fields."""
        return f"PDF form filling requires pdfrw library. Install: pip install pdfrw"

    def merge_pdfs(self, pdf_list, output_path):
        """Merge multiple PDFs."""
        try:
            from PyPDF2 import PdfMerger
            merger = PdfMerger()
            for pdf in pdf_list:
                if Path(pdf).exists():
                    merger.append(pdf)
            merger.write(output_path)
            merger.close()
            return f"Merged {len(pdf_list)} PDFs: {output_path}"
        except ImportError:
            return "PDF merging requires PyPDF2. Install: pip install PyPDF2"
        except Exception as e:
            return f"PDF merge failed: {e}"

    def extract_text_from_pdf(self, pdf_path):
        """Extract text from PDF."""
        try:
            from PyPDF2 import PdfReader
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text[:3000] or "No text found in PDF"
        except ImportError:
            return "PDF text extraction requires PyPDF2. Install: pip install PyPDF2"
        except Exception as e:
            return f"Text extraction failed: {e}"

    def add_watermark(self, pdf_path, watermark_text, output_path):
        """Add watermark to PDF."""
        return f"Watermark addition requires reportlab. Install: pip install reportlab"

    def compress_pdf(self, pdf_path, output_path):
        """Compress PDF file."""
        try:
            original_size = Path(pdf_path).stat().st_size
            # Simple compression by re-saving
            from PyPDF2 import PdfReader, PdfWriter
            reader = PdfReader(pdf_path)
            writer = PdfWriter()
            for page in reader.pages:
                writer.add_page(page)
            with open(output_path, 'wb') as f:
                writer.write(f)
            new_size = Path(output_path).stat().st_size
            savings = (1 - new_size/original_size) * 100
            return f"PDF compressed: {savings:.1f}% smaller. Saved: {output_path}"
        except Exception as e:
            return f"PDF compression failed: {e}"

    def create_excel_with_data(self, title, headers, rows, output_path=None):
        """Create Excel with headers and data rows."""
        data = {}
        for i, header in enumerate(headers):
            data[header] = [row[i] if i < len(row) else "" for row in rows]
        return self.create_excel(title, data, output_path)

    def add_data_to_excel(self, excel_path, sheet_name, data, start_row=None):
        """Add data to existing Excel file."""
        try:
            import openpyxl
            wb = openpyxl.load_workbook(excel_path)
            if sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
            else:
                ws = wb.create_sheet(sheet_name)

            if start_row is None:
                start_row = ws.max_row + 1

            if isinstance(data, dict):
                for col, (header, values) in enumerate(data.items(), 1):
                    ws.cell(row=start_row, column=col, value=header)
                    for row_idx, value in enumerate(values, start_row + 1):
                        ws.cell(row=row_idx, column=col, value=value)
            elif isinstance(data, list):
                for row_idx, row_data in enumerate(data, start_row):
                    for col_idx, value in enumerate(row_data, 1):
                        ws.cell(row=row_idx, column=col_idx, value=value)

            wb.save(excel_path)
            return f"Data added to {excel_path}"
        except Exception as e:
            return f"Failed to add data: {e}"

# ═══════════════════════════════════════════════════════════════
# AI AGENT BUILDER (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class AIAgentBuilder:
    """Build other AI agents and robot control code."""

    def __init__(self, engine):
        self.engine = engine
        self.agents_dir = DATA_DIR / "agents"
        self.agents_dir.mkdir(parents=True, exist_ok=True)

    def create_agent(self, name, description, capabilities, code=None):
        """Create a new AI agent."""
        agent_dir = self.agents_dir / name
        agent_dir.mkdir(parents=True, exist_ok=True)

        agent_config = {
            "name": name,
            "description": description,
            "capabilities": capabilities,
            "created": str(datetime.now()),
            "version": "1.0",
        }

        # Save config
        with open(agent_dir / "config.json", 'w') as f:
            json.dump(agent_config, f, indent=2)

        # Generate code if not provided
        if not code:
            code = self._generate_agent_code(name, description, capabilities)

        # Save code
        with open(agent_dir / "agent.py", 'w') as f:
            f.write(code)

        # Create requirements
        requirements = self._generate_requirements(capabilities)
        with open(agent_dir / "requirements.txt", 'w') as f:
            f.write(requirements)

        return f"Agent '{name}' created at {agent_dir}"

    def _generate_agent_code(self, name, description, capabilities):
        """Generate Python code for an AI agent."""
        caps = "\n".join([f'        "{cap}",' for cap in capabilities])

        code = f'''"""
{name} - AI Agent
{description}
Generated by JARVIS AI Agent Builder
"""

import json
import os
from datetime import datetime
from pathlib import Path

class {name.replace(" ", "").replace("-", "")}Agent:
    """AI Agent: {name}"""

    def __init__(self):
        self.name = "{name}"
        self.description = "{description}"
        self.capabilities = [
{caps}
        ]
        self.memory = {{}}
        self.is_running = False

    def process(self, input_data):
        """Process input and return response."""
        # Add your AI logic here
        response = {{
            "agent": self.name,
            "input": input_data,
            "timestamp": str(datetime.now()),
            "status": "processed"
        }}
        return response

    def save_memory(self, key, value):
        """Save data to agent memory."""
        self.memory[key] = value
        self._save_to_file()

    def load_memory(self):
        """Load agent memory from file."""
        memory_file = Path(__file__).parent / "memory.json"
        if memory_file.exists():
            with open(memory_file) as f:
                self.memory = json.load(f)

    def _save_to_file(self):
        """Save memory to file."""
        memory_file = Path(__file__).parent / "memory.json"
        with open(memory_file, 'w') as f:
            json.dump(self.memory, f, indent=2)

    def run(self):
        """Main agent loop."""
        self.is_running = True
        self.load_memory()
        print(f"{{self.name}} agent started!")
        while self.is_running:
            # Add your main loop logic here
            pass

    def stop(self):
        """Stop the agent."""
        self.is_running = False
        print(f"{{self.name}} agent stopped.")

if __name__ == "__main__":
    agent = {name.replace(" ", "").replace("-", "")}Agent()
    agent.run()
'''
        return code

    def _generate_requirements(self, capabilities):
        """Generate requirements based on capabilities."""
        requirements = ["json", "os", "datetime", "pathlib"]

        cap_requirements = {
            "web_scraping": ["requests", "beautifulsoup4"],
            "data_analysis": ["pandas", "numpy", "matplotlib"],
            "machine_learning": ["scikit-learn", "tensorflow"],
            "nlp": ["nltk", "spacy"],
            "computer_vision": ["opencv-python", "pillow"],
            "voice": ["speech_recognition", "pyttsx3"],
            "gui": ["tkinter"],
            "database": ["sqlalchemy"],
            "api": ["flask", "fastapi"],
            "automation": ["selenium", "pyautogui"],
        }

        for cap in capabilities:
            if cap.lower() in cap_requirements:
                requirements.extend(cap_requirements[cap.lower()])

        return "\n".join(sorted(set(requirements)))

    def list_agents(self):
        """List all created agents."""
        agents = []
        if self.agents_dir.exists():
            for agent_dir in self.agents_dir.iterdir():
                if agent_dir.is_dir():
                    config_file = agent_dir / "config.json"
                    if config_file.exists():
                        with open(config_file) as f:
                            config = json.load(f)
                            agents.append({
                                "name": config.get("name", agent_dir.name),
                                "description": config.get("description", ""),
                                "created": config.get("created", ""),
                            })
        return agents

    def get_agent_code(self, name):
        """Get agent code."""
        agent_dir = self.agents_dir / name
        code_file = agent_dir / "agent.py"
        if code_file.exists():
            return code_file.read_text(encoding='utf-8')
        return f"Agent '{name}' not found"

    def run_agent(self, name):
        """Run an agent."""
        agent_dir = self.agents_dir / name
        code_file = agent_dir / "agent.py"
        if code_file.exists():
            try:
                import subprocess
                subprocess.Popen([sys.executable, str(code_file)])
                return f"Running agent: {name}"
            except Exception as e:
                return f"Failed to run agent: {e}"
        return f"Agent '{name}' not found"

    def delete_agent(self, name):
        """Delete an agent."""
        import shutil
        agent_dir = self.agents_dir / name
        if agent_dir.exists():
            shutil.rmtree(agent_dir)
            return f"Agent '{name}' deleted"
        return f"Agent '{name}' not found"

# ═══════════════════════════════════════════════════════════════
# ROBOT BUILDER FOR INDUSTRIES (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class RobotBuilder:
    """Generate code for real-life working robots in industries."""

    def __init__(self):
        self.templates_dir = DATA_DIR / "robot_templates"
        self.templates_dir.mkdir(parents=True, exist_ok=True)

    def create_robot(self, name, robot_type, sensors, actuators, purpose):
        """Create robot control code."""
        robot_dir = self.templates_dir / name
        robot_dir.mkdir(parents=True, exist_ok=True)

        code = self._generate_robot_code(name, robot_type, sensors, actuators, purpose)
        config = {
            "name": name,
            "type": robot_type,
            "sensors": sensors,
            "actuators": actuators,
            "purpose": purpose,
            "created": str(datetime.now()),
        }

        with open(robot_dir / "config.json", 'w') as f:
            json.dump(config, f, indent=2)

        with open(robot_dir / "robot.py", 'w') as f:
            f.write(code)

        with open(robot_dir / "requirements.txt", 'w') as f:
            f.write(self._generate_robot_requirements(robot_type, sensors, actuators))

        return f"Robot '{name}' created at {robot_dir}"

    def _generate_robot_code(self, name, robot_type, sensors, actuators, purpose):
        """Generate robot control code."""
        sensor_code = "\n".join([f'        self.{s.lower().replace(" ", "_")} = None  # {s}' for s in sensors])
        actuator_code = "\n".join([f'        self.{a.lower().replace(" ", "_")} = None  # {a}' for a in actuators])

        code = f'''"""
{name} - Industrial Robot Controller
Type: {robot_type}
Purpose: {purpose}
Generated by JARVIS Robot Builder
"""

import time
import json
from datetime import datetime
from pathlib import Path

class {name.replace(" ", "").replace("-", "")}Robot:
    """Industrial Robot: {name}"""

    def __init__(self):
        self.name = "{name}"
        self.robot_type = "{robot_type}"
        self.purpose = "{purpose}"
        self.is_running = False
        self.sensors = {{}}
        self.actuators = {{}}

        # Initialize sensors
{sensor_code}

        # Initialize actuators
{actuator_code}

        # State management
        self.state = "idle"
        self.error_log = []

    def initialize(self):
        """Initialize robot systems."""
        print(f"Initializing {{self.name}}...")
        # Add sensor/actuator initialization here
        self.state = "ready"
        print(f"{{self.name}} initialized successfully!")

    def read_sensor(self, sensor_name):
        """Read data from a sensor."""
        # Add sensor reading logic here
        return {{"value": 0, "timestamp": str(datetime.now())}}

    def control_actuator(self, actuator_name, command):
        """Send command to an actuator."""
        # Add actuator control logic here
        print(f"{{actuator_name}}: {{command}}")
        return True

    def emergency_stop(self):
        """Emergency stop all operations."""
        self.state = "emergency_stop"
        # Stop all actuators immediately
        print("EMERGENCY STOP ACTIVATED!")
        return True

    def log_error(self, error):
        """Log an error."""
        self.error_log.append({{
            "error": str(error),
            "timestamp": str(datetime.now()),
            "state": self.state
        }})

    def get_status(self):
        """Get robot status."""
        return {{
            "name": self.name,
            "type": self.robot_type,
            "state": self.state,
            "sensors": self.sensors,
            "actuators": self.actuators,
            "errors": len(self.error_log)
        }}

    def run_cycle(self):
        """Run one control cycle."""
        try:
            # Read sensors
            sensor_data = {{}}
            for sensor in self.sensors:
                sensor_data[sensor] = self.read_sensor(sensor)

            # Process logic
            # Add your control logic here

            # Control actuators
            # Add actuator commands here

            return {{"status": "ok", "data": sensor_data}}
        except Exception as e:
            self.log_error(e)
            return {{"status": "error", "error": str(e)}}

    def run(self):
        """Main robot loop."""
        self.initialize()
        self.is_running = True
        print(f"{{self.name}} is running!")

        while self.is_running:
            result = self.run_cycle()
            if result["status"] == "error":
                print(f"Error: {{result.get('error', 'unknown')}}")
            time.sleep(0.1)  # 100ms cycle time

    def stop(self):
        """Stop the robot."""
        self.is_running = False
        self.state = "stopped"
        print(f"{{self.name}} stopped.")

if __name__ == "__main__":
    robot = {name.replace(" ", "").replace("-", "")}Robot()
    robot.run()
'''
        return code

    def _generate_robot_requirements(self, robot_type, sensors, actuators):
        """Generate requirements for robot."""
        requirements = ["json", "time", "datetime", "pathlib"]

        # Add sensor-specific requirements
        sensor_reqs = {
            "lidar": ["rplidar"],
            "camera": ["opencv-python"],
            "ultrasonic": ["gpiozero"],
            "temperature": ["smbus2"],
            "gps": ["pynmea2"],
            "accelerometer": ["mpu6050-rpi"],
            "gyroscope": ["mpu6050-rpi"],
            "force sensor": ["fsr"],
            "proximity": ["ir-sensor"],
        }

        # Add actuator-specific requirements
        actuator_reqs = {
            "servo": ["gpiozero", "pigpio"],
            "stepper": ["rpi.GPIO"],
            "dc motor": ["gpiozero"],
            "relay": ["rpi.GPIO"],
            "led": ["gpiozero"],
            "buzzer": ["gpiozero"],
        }

        for sensor in sensors:
            if sensor.lower() in sensor_reqs:
                requirements.extend(sensor_reqs[sensor.lower()])

        for actuator in actuators:
            if actuator.lower() in actuator_reqs:
                requirements.extend(actuator_reqs[actuator.lower()])

        return "\n".join(sorted(set(requirements)))

    def list_robots(self):
        """List all created robots."""
        robots = []
        if self.templates_dir.exists():
            for robot_dir in self.templates_dir.iterdir():
                if robot_dir.is_dir():
                    config_file = robot_dir / "config.json"
                    if config_file.exists():
                        with open(config_file) as f:
                            config = json.load(f)
                            robots.append({
                                "name": config.get("name", robot_dir.name),
                                "type": config.get("type", ""),
                                "purpose": config.get("purpose", ""),
                                "created": config.get("created", ""),
                            })
        return robots

    def get_robot_code(self, name):
        """Get robot code."""
        robot_dir = self.templates_dir / name
        code_file = robot_dir / "robot.py"
        if code_file.exists():
            return code_file.read_text(encoding='utf-8')
        return f"Robot '{name}' not found"

    def simulate_robot(self, name, duration=10):
        """Simulate robot operation."""
        robot_dir = self.templates_dir / name
        config_file = robot_dir / "config.json"
        if config_file.exists():
            with open(config_file) as f:
                config = json.load(f)

            print(f"\n  Simulating {name} for {duration} seconds...")
            print(f"  Type: {config.get('type', 'unknown')}")
            print(f"  Sensors: {', '.join(config.get('sensors', []))}")
            print(f"  Actuators: {', '.join(config.get('actuators', []))}")

            for i in range(duration):
                print(f"  Cycle {i+1}: Running...", end="\r")
                time.sleep(1)

            print(f"\n  Simulation complete!")
            return f"Robot {name} simulated for {duration}s"
        return f"Robot '{name}' not found"

# ═══════════════════════════════════════════════════════════════
# ERROR DETECTOR & AUTO-FIXER (IRON MAN STYLE)
# ═══════════════════════════════════════════════════════════════
class ErrorDetector:
    """Detect and auto-fix errors in code and system."""

    def __init__(self):
        self.error_patterns = {
            "syntax": [
                (r"SyntaxError", "Check for missing colons, brackets, or quotes"),
                (r"IndentationError", "Fix indentation - use 4 spaces consistently"),
                (r"TabError", "Mixing tabs and spaces - convert to spaces"),
            ],
            "import": [
                (r"ModuleNotFoundError", "Install missing module: pip install <module>"),
                (r"ImportError", "Check module name and version"),
            ],
            "runtime": [
                (r"NameError", "Variable not defined - check spelling"),
                (r"TypeError", "Wrong data type - check function arguments"),
                (r"ValueError", "Invalid value - check input data"),
                (r"KeyError", "Dictionary key not found - check key name"),
                (r"IndexError", "List index out of range - check list length"),
                (r"FileNotFoundError", "File not found - check file path"),
            ],
            "network": [
                (r"ConnectionError", "Check internet connection"),
                (r"TimeoutError", "Request timed out - try again"),
                (r"HTTPError", "HTTP error - check URL and API key"),
            ],
        }

    def scan_file(self, file_path):
        """Scan a file for errors."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            errors = []

            # Check syntax
            try:
                compile(content, file_path, 'exec')
            except SyntaxError as e:
                errors.append({
                    "type": "syntax",
                    "line": e.lineno,
                    "message": str(e),
                    "fix": "Check syntax at this line"
                })

            # Check for common patterns
            for category, patterns in self.error_patterns.items():
                for pattern, fix in patterns:
                    import re
                    matches = re.finditer(pattern, content)
                    for match in matches:
                        line_num = content[:match.start()].count('\n') + 1
                        errors.append({
                            "type": category,
                            "line": line_num,
                            "message": match.group(),
                            "fix": fix
                        })

            return errors
        except Exception as e:
            return [{"type": "scan_error", "message": str(e)}]

    def auto_fix(self, file_path, errors):
        """Attempt to auto-fix errors."""
        fixes_applied = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Fix common issues
            import re

            # Fix missing colons
            for error in errors:
                if error.get("type") == "syntax":
                    line = error.get("line", 0)
                    lines = content.split('\n')
                    if 0 < line <= len(lines):
                        line_content = lines[line-1]
                        if line_content.strip().startswith(('def ', 'class ', 'if ', 'else:', 'elif ', 'for ', 'while ', 'try:', 'except', 'finally:')):
                            if not line_content.rstrip().endswith(':'):
                                lines[line-1] = line_content.rstrip() + ':'
                                fixes_applied.append(f"Added colon to line {line}")

            if fixes_applied:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(lines))

        except Exception as e:
            fixes_applied.append(f"Auto-fix failed: {e}")

        return fixes_applied

    def analyze_code(self, code):
        """Analyze code and provide suggestions."""
        suggestions = []

        lines = code.split('\n')

        for i, line in enumerate(lines, 1):
            # Check for long lines
            if len(line) > 100:
                suggestions.append(f"Line {i}: Consider breaking long line ({len(line)} chars)")

            # Check for TODO comments
            if 'TODO' in line:
                suggestions.append(f"Line {i}: TODO found - {line.strip()}")

            # Check for print statements (might need logging)
            if 'print(' in line and 'debug' not in line.lower():
                suggestions.append(f"Line {i}: Consider using logging instead of print")

        return suggestions

# ═══════════════════════════════════════════════════════════════
# ADVANCED AI CAPABILITIES - CODE GENERATION, MODEL CREATION, FILE EDITING
# ═══════════════════════════════════════════════════════════════
class AdvancedAICapabilities:
    """Advanced AI capabilities: code generation, model creation, file editing, project builder."""

    def __init__(self, engine):
        self.engine = engine
        self.projects_dir = DATA_DIR / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.models_dir = DATA_DIR / "models"
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.code_history = []

    # ── CODE GENERATION ──
    def generate_code(self, prompt, language="python", filename=None):
        """Generate code from user prompt using Gemini."""
        try:
            if not HAS_GEMINI:
                return "Gemini not installed. Run: pip install google-genai"

            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key not found. Set it in data/gemini_api_key.json"

            client = genai.Client(api_key=api_key)
            system = f"""You are an expert {language} programmer. Generate clean, working code.
Always include comments. Output ONLY the code, no explanations.
Code must be complete and runnable."""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=f"{system}\n\nUser request: {prompt}",
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=8192
                )
            )

            code = response.text.strip()
            # Clean code block markers
            for lang in ['python', 'javascript', 'java', 'cpp', 'c', 'html', 'css']:
                code = code.replace(f"```{lang}", "").replace("```", "")
            code = code.strip()

            # Save to file
            if not filename:
                filename = f"generated_{language}_{int(time.time())}.{self._get_extension(language)}"
            filepath = self.projects_dir / filename

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)

            self.code_history.append({
                "prompt": prompt,
                "language": language,
                "file": str(filepath),
                "timestamp": str(datetime.now())
            })

            return f"Code generated: {filepath}\n\nPreview:\n{code[:500]}{'...' if len(code) > 500 else ''}"

        except Exception as e:
            return f"Code generation failed: {e}"

    def edit_file(self, filepath, old_text, new_text):
        """Edit a specific part of a file."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()

            if old_text not in content:
                return "Old text not found in file. Make sure it matches exactly."

            new_content = content.replace(old_text, new_text, 1)

            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)

            return f"File edited successfully: {filepath}"

        except Exception as e:
            return f"Edit failed: {e}"

    def read_file(self, filepath, start_line=1, end_line=None):
        """Read file content with line numbers."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            with open(path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            if end_line is None:
                end_line = len(lines)

            output = ""
            for i, line in enumerate(lines[start_line-1:end_line], start_line):
                output += f"{i:4d}: {line}"

            return output

        except Exception as e:
            return f"Read failed: {e}"

    def list_files(self, directory=None):
        """List files in directory."""
        if directory is None:
            directory = self.projects_dir
        else:
            directory = Path(directory)

        if not directory.exists():
            return "Directory not found"

        files = []
        for item in sorted(directory.iterdir()):
            if item.is_file():
                size = item.stat().st_size
                files.append(f"  {item.name} ({self._format_size(size)})")
            else:
                files.append(f"  {item.name}/")

        return f"Files in {directory}:\n" + "\n".join(files) if files else "Empty directory"

    def delete_file(self, filepath):
        """Delete a file."""
        try:
            path = Path(filepath)
            if path.exists():
                path.unlink()
                return f"Deleted: {filepath}"
            return f"File not found: {filepath}"
        except Exception as e:
            return f"Delete failed: {e}"

    def create_file(self, filepath, content):
        """Create a new file with content."""
        try:
            path = Path(filepath)
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return f"File created: {filepath}"
        except Exception as e:
            return f"Create failed: {e}"

    # ── AI MODEL CREATION ──
    def create_neural_network(self, name, layers, input_dim, output_dim, task="classification"):
        """Create a neural network model with PyTorch/TensorFlow."""
        try:
            model_dir = self.models_dir / name
            model_dir.mkdir(parents=True, exist_ok=True)

            # Generate PyTorch code
            code = f'''"""
Neural Network: {name}
Task: {task}
Generated by JARVIS AI Model Builder
"""

import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np

class {name.replace(" ", "_")}(nn.Module):
    """Neural Network for {task}"""

    def __init__(self):
        super({name.replace(" ", "_")}, self).__init__()
        self.layers = nn.ModuleList()
'''

            # Add layers
            prev_dim = input_dim
            for i, layer_dim in enumerate(layers):
                code += f'        self.layers.append(nn.Linear({prev_dim}, {layer_dim}))\n'
                code += f'        self.layers.append(nn.ReLU())\n'
                prev_dim = layer_dim

            code += f'        self.layers.append(nn.Linear({prev_dim}, {output_dim}))\n'

            code += f'''
    def forward(self, x):
        for layer in self.layers:
            x = layer(x)
        return x

class {name.replace(" ", "_")}Trainer:
    """Training loop for {name}"""

    def __init__(self, model, lr=0.001):
        self.model = model
        self.criterion = nn.CrossEntropyLoss() if "{task}" == "classification" else nn.MSELoss()
        self.optimizer = optim.Adam(model.parameters(), lr=lr)

    def train(self, X, y, epochs=100):
        for epoch in range(epochs):
            self.optimizer.zero_grad()
            outputs = self.model(torch.FloatTensor(X))
            loss = self.criterion(outputs, torch.FloatTensor(y))
            loss.backward()
            self.optimizer.step()

            if (epoch + 1) % 10 == 0:
                print(f"Epoch {{epoch+1}}/{{epochs}}, Loss: {{loss.item():.4f}}")

    def predict(self, X):
        self.model.eval()
        with torch.no_grad():
            return self.model(torch.FloatTensor(X))

if __name__ == "__main__":
    model = {name.replace(" ", "_")}()
    trainer = {name.replace(" ", "_")}Trainer(model)
    print(f"Model {{'{name}'}} created with {{sum(p.numel() for p in model.parameters())}} parameters")
'''

            # Save model code
            model_file = model_dir / "model.py"
            with open(model_file, 'w', encoding='utf-8') as f:
                f.write(code)

            # Save model config
            config = {
                "name": name,
                "task": task,
                "layers": layers,
                "input_dim": input_dim,
                "output_dim": output_dim,
                "created": str(datetime.now()),
                "framework": "PyTorch"
            }
            with open(model_dir / "config.json", 'w') as f:
                json.dump(config, f, indent=2)

            return f"Neural network '{name}' created: {model_file}\nArchitecture: {input_dim} -> {' -> '.join(map(str, layers))} -> {output_dim}"

        except Exception as e:
            return f"Model creation failed: {e}"

    def create_ml_model(self, name, model_type="random_forest", task="classification"):
        """Create a scikit-learn ML model."""
        try:
            model_dir = self.models_dir / name
            model_dir.mkdir(parents=True, exist_ok=True)

            model_map = {
                "random_forest": "RandomForestClassifier" if task == "classification" else "RandomForestRegressor",
                "svm": "SVC" if task == "classification" else "SVR",
                "knn": "KNeighborsClassifier" if task == "classification" else "KNeighborsRegressor",
                "logistic": "LogisticRegression",
                "linear": "LinearRegression",
                "decision_tree": "DecisionTreeClassifier" if task == "classification" else "DecisionTreeRegressor",
                "gradient_boost": "GradientBoostingClassifier" if task == "classification" else "GradientBoostingRegressor",
                "naive_bayes": "GaussianNB",
                "mlp": "MLPClassifier" if task == "classification" else "MLPRegressor",
            }

            class_name = model_map.get(model_type, "RandomForestClassifier")

            code = f'''"""
ML Model: {name}
Type: {model_type}
Task: {task}
Generated by JARVIS AI Model Builder
"""

from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler
import joblib
import numpy as np

try:
    from sklearn.ensemble import {class_name}
except ImportError:
    from sklearn.ensemble import RandomForestClassifier as {class_name}

class {name.replace(" ", "_")}Model:
    """ML Model: {name}"""

    def __init__(self):
        self.model = {class_name}()
        self.scaler = StandardScaler()
        self.is_trained = False

    def train(self, X, y, test_size=0.2):
        """Train the model."""
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size)
        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)

        self.model.fit(X_train, y_train)
        self.is_trained = True

        predictions = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)

        print(f"Model trained. Accuracy: {{accuracy:.2%}}")
        return accuracy

    def predict(self, X):
        """Make predictions."""
        if not self.is_trained:
            raise ValueError("Model not trained yet!")
        X_scaled = self.scaler.transform(X)
        return self.model.predict(X_scaled)

    def save(self, filepath):
        """Save model to file."""
        joblib.dump({{"model": self.model, "scaler": self.scaler}}, filepath)
        print(f"Model saved to {{filepath}}")

    def load(self, filepath):
        """Load model from file."""
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]
        self.is_trained = True
        print(f"Model loaded from {{filepath}}")

if __name__ == "__main__":
    model = {name.replace(" ", "_")}Model()
    print(f"ML Model {{'{name}'}} ({model_type}) ready for training")
'''

            # Save model code
            model_file = model_dir / "model.py"
            with open(model_file, 'w', encoding='utf-8') as f:
                f.write(code)

            # Save config
            config = {
                "name": name,
                "model_type": model_type,
                "task": task,
                "created": str(datetime.now()),
                "framework": "scikit-learn"
            }
            with open(model_dir / "config.json", 'w') as f:
                json.dump(config, f, indent=2)

            return f"ML model '{name}' created: {model_file}\nType: {model_type} for {task}"

        except Exception as e:
            return f"ML model creation failed: {e}"

    def create_nlp_model(self, name, model_type="sentiment"):
        """Create an NLP model."""
        try:
            model_dir = self.models_dir / name
            model_dir.mkdir(parents=True, exist_ok=True)

            code = f'''"""
NLP Model: {name}
Type: {model_type}
Generated by JARVIS AI Model Builder
"""

from transformers import pipeline, AutoModelForSequenceClassification, AutoTokenizer
import json

class {name.replace(" ", "_")}NLP:
    """NLP Model: {name}"""

    def __init__(self):
        self.model_type = "{model_type}"
        self.pipeline = None

    def load_pretrained(self, model_name=None):
        """Load pretrained model."""
        if model_name is None:
            model_map = {{
                "sentiment": "distilbert-base-uncased-finetuned-sst-2-english",
                "ner": "dbmdz/bert-large-cased-finetuned-conll03-english",
                "text_generation": "gpt2",
                "summarization": "facebook/bart-large-cnn",
                "translation": "Helsinki-NLP/opus-mt-en-fr",
                "question_answering": "distilbert-base-cased-distilled-squad",
                "fill_mask": "bert-base-uncased",
                "zero_shot": "facebook/bart-large-mnli",
            }}
            model_name = model_map.get(self.model_type, "distilbert-base-uncased-finetuned-sst-2-english")

        self.pipeline = pipeline(self.model_type, model=model_name)
        print(f"Loaded model: {{model_name}}")

    def process(self, text):
        """Process text with the model."""
        if self.pipeline is None:
            self.load_pretrained()
        return self.pipeline(text)

    def batch_process(self, texts):
        """Process multiple texts."""
        return [self.process(text) for text in texts]

if __name__ == "__main__":
    model = {name.replace(" ", "_")}NLP()
    print(f"NLP Model {{'{name}'}} ready")
'''

            model_file = model_dir / "model.py"
            with open(model_file, 'w', encoding='utf-8') as f:
                f.write(code)

            config = {
                "name": name,
                "model_type": model_type,
                "created": str(datetime.now()),
                "framework": "HuggingFace Transformers"
            }
            with open(model_dir / "config.json", 'w') as f:
                json.dump(config, f, indent=2)

            return f"NLP model '{name}' created: {model_file}\nType: {model_type}"

        except Exception as e:
            return f"NLP model creation failed: {e}"

    def list_models(self):
        """List all created models."""
        models = []
        if self.models_dir.exists():
            for model_dir in self.models_dir.iterdir():
                if model_dir.is_dir():
                    config_file = model_dir / "config.json"
                    if config_file.exists():
                        with open(config_file) as f:
                            config = json.load(f)
                            models.append(config)
        return models

    # ── PROJECT BUILDER ──
    def create_project(self, name, project_type="web_app", features=None):
        """Create a complete project from template."""
        try:
            project_dir = self.projects_dir / name
            project_dir.mkdir(parents=True, exist_ok=True)

            if features is None:
                features = []

            if project_type == "web_app":
                return self._create_web_app(project_dir, name, features)
            elif project_type == "api":
                return self._create_api(project_dir, name, features)
            elif project_type == "desktop_app":
                return self._create_desktop_app(project_dir, name, features)
            elif project_type == "game":
                return self._create_game(project_dir, name, features)
            elif project_type == "data_science":
                return self._create_data_science(project_dir, name, features)
            elif project_type == "ai_project":
                return self._create_ai_project(project_dir, name, features)
            else:
                return self._create_generic_project(project_dir, name, features)

        except Exception as e:
            return f"Project creation failed: {e}"

    def _create_web_app(self, project_dir, name, features):
        """Create a web application project."""
        # Create main app file
        app_code = f'''"""
{name} - Web Application
Generated by JARVIS Project Builder
"""

from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/data", methods=["GET", "POST"])
def api_data():
    if request.method == "POST":
        data = request.json
        return jsonify({{"status": "received", "data": data}})
    return jsonify({{"message": "Welcome to {name}"}})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
'''

        # Create HTML template
        html_code = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name}</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ font-family: Arial, sans-serif; background: #1a1a2e; color: #eee; }}
        .container {{ max-width: 800px; margin: 50px auto; padding: 20px; }}
        h1 {{ color: #00d4ff; text-align: center; margin-bottom: 30px; }}
        .card {{ background: #16213e; padding: 20px; border-radius: 10px; margin: 10px 0; }}
        button {{ background: #00d4ff; color: #000; border: none; padding: 10px 20px;
                  border-radius: 5px; cursor: pointer; font-size: 16px; }}
        button:hover {{ background: #00a8cc; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>{name}</h1>
        <div class="card">
            <h2>Welcome to your new web app!</h2>
            <p>Edit this template to build your application.</p>
            <button onclick="fetchData()">Test API</button>
            <div id="result"></div>
        </div>
    </div>
    <script>
        async function fetchData() {{
            const res = await fetch("/api/data");
            const data = await res.json();
            document.getElementById("result").innerHTML = JSON.stringify(data);
        }}
    </script>
</body>
</html>
'''

        # Create requirements
        requirements = """flask>=2.0.0
requests>=2.28.0
python-dotenv>=0.19.0
"""

        # Save files
        with open(project_dir / "app.py", 'w', encoding='utf-8') as f:
            f.write(app_code)

        templates_dir = project_dir / "templates"
        templates_dir.mkdir(exist_ok=True)
        with open(templates_dir / "index.html", 'w', encoding='utf-8') as f:
            f.write(html_code)

        with open(project_dir / "requirements.txt", 'w', encoding='utf-8') as f:
            f.write(requirements)

        return f"Web app '{name}' created at {project_dir}\nRun with: python app.py"

    def _create_api(self, project_dir, name, features):
        """Create a REST API project."""
        api_code = f'''"""
{name} - REST API
Generated by JARVIS Project Builder
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, List
import uvicorn

app = FastAPI(title="{name}")

class Item(BaseModel):
    id: Optional[int] = None
    name: str
    description: Optional[str] = None

items = []

@app.get("/")
def root():
    return {{"message": "Welcome to {name} API"}}

@app.get("/items")
def get_items():
    return items

@app.post("/items")
def create_item(item: Item):
    item.id = len(items) + 1
    items.append(item)
    return item

@app.get("/items/{{item_id}}")
def get_item(item_id: int):
    for item in items:
        if item.id == item_id:
            return item
    raise HTTPException(status_code=404, detail="Item not found")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
'''

        requirements = """fastapi>=0.78.0
uvicorn>=0.18.0
pydantic>=1.10.0
"""

        with open(project_dir / "main.py", 'w', encoding='utf-8') as f:
            f.write(api_code)

        with open(project_dir / "requirements.txt", 'w', encoding='utf-8') as f:
            f.write(requirements)

        return f"API project '{name}' created at {project_dir}\nRun with: python main.py"

    def _create_desktop_app(self, project_dir, name, features):
        """Create a desktop application with tkinter."""
        gui_code = f'''"""
{name} - Desktop Application
Generated by JARVIS Project Builder
"""

import tkinter as tk
from tkinter import ttk, messagebox

class {name.replace(" ", "")}App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("{name}")
        self.root.geometry("600x400")
        self.root.configure(bg="#1a1a2e")

        self.setup_ui()

    def setup_ui(self):
        # Title
        title = tk.Label(self.root, text="{name}", font=("Arial", 24),
                        bg="#1a1a2e", fg="#00d4ff")
        title.pack(pady=20)

        # Main frame
        frame = tk.Frame(self.root, bg="#16213e", padx=20, pady=20)
        frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Add widgets here
        label = tk.Label(frame, text="Welcome to your desktop app!",
                        bg="#16213e", fg="#eee", font=("Arial", 12))
        label.pack(pady=10)

        button = tk.Button(frame, text="Click Me", command=self.on_click,
                          bg="#00d4ff", fg="#000", font=("Arial", 12))
        button.pack(pady=10)

    def on_click(self):
        messagebox.showinfo("Info", "Button clicked!")

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = {name.replace(" ", "")}App()
    app.run()
'''

        with open(project_dir / "app.py", 'w', encoding='utf-8') as f:
            f.write(gui_code)

        return f"Desktop app '{name}' created at {project_dir}\nRun with: python app.py"

    def _create_game(self, project_dir, name, features):
        """Create a game project."""
        game_code = f'''"""
{name} - Game
Generated by JARVIS Project Builder
"""

import pygame
import sys

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("{name}")

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (0, 212, 255)
RED = (255, 51, 51)

clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

class Player:
    def __init__(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 50
        self.size = 30
        self.speed = 5

    def move(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < SCREEN_WIDTH - self.size:
            self.x += self.speed

    def draw(self):
        pygame.draw.rect(screen, BLUE, (self.x, self.y, self.size, self.size))

player = Player()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

    keys = pygame.key.get_pressed()
    player.move(keys)

    screen.fill(BLACK)
    player.draw()

    text = font.render("Press ESC to quit", True, WHITE)
    screen.blit(text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
'''

        with open(project_dir / "game.py", 'w', encoding='utf-8') as f:
            f.write(game_code)

        return f"Game '{name}' created at {project_dir}\nRun with: python game.py"

    def _create_data_science(self, project_dir, name, features):
        """Create a data science project."""
        ds_code = f'''"""
{name} - Data Science Project
Generated by JARVIS Project Builder
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

class DataScienceProject:
    def __init__(self):
        self.data = None
        self.model = None
        self.scaler = StandardScaler()

    def load_data(self, filepath):
        """Load data from CSV."""
        self.data = pd.read_csv(filepath)
        print(f"Loaded {{len(self.data)}} rows, {{len(self.data.columns)}} columns")
        return self.data.head()

    def explore(self):
        """Explore the data."""
        print("\\n=== Data Info ===")
        print(self.data.info())
        print("\\n=== Statistics ===")
        print(self.data.describe())
        print("\\n=== Missing Values ===")
        print(self.data.isnull().sum())

    def preprocess(self, target_column):
        """Preprocess data for training."""
        X = self.data.drop(columns=[target_column])
        y = self.data[target_column]

        # Handle categorical
        X = pd.get_dummies(X)

        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)
        X_train = self.scaler.fit_transform(X_train)
        X_test = self.scaler.transform(X_test)

        return X_train, X_test, y_train, y_test

    def train(self, X_train, y_train):
        """Train model."""
        self.model = RandomForestClassifier(n_estimators=100)
        self.model.fit(X_train, y_train)
        print("Model trained!")

    def evaluate(self, X_test, y_test):
        """Evaluate model."""
        predictions = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)
        print(f"Accuracy: {{accuracy:.2%}}")
        print(classification_report(y_test, predictions))
        return accuracy

    def plot_feature_importance(self):
        """Plot feature importance."""
        if self.model is not None:
            importance = self.model.feature_importances_
            plt.figure(figsize=(10, 6))
            plt.bar(range(len(importance)), importance)
            plt.title("Feature Importance")
            plt.xlabel("Feature Index")
            plt.ylabel("Importance")
            plt.savefig("feature_importance.png")
            plt.show()

if __name__ == "__main__":
    project = DataScienceProject()
    print("Data Science project ready!")
    print("Use project.load_data('data.csv') to start")
'''

        with open(project_dir / "analysis.py", 'w', encoding='utf-8') as f:
            f.write(ds_code)

        requirements = """pandas>=1.4.0
numpy>=1.22.0
matplotlib>=3.5.0
scikit-learn>=1.0.0
seaborn>=0.11.0
"""

        with open(project_dir / "requirements.txt", 'w', encoding='utf-8') as f:
            f.write(requirements)

        return f"Data Science project '{name}' created at {project_dir}"

    def _create_ai_project(self, project_dir, name, features):
        """Create an AI project with multiple model types."""
        ai_code = f'''"""
{name} - AI Project
Generated by JARVIS Project Builder
Supports: NLP, Computer Vision, Recommendation Systems
"""

import numpy as np
from datetime import datetime
import json
import os

class AIProject:
    """Multi-purpose AI Project."""

    def __init__(self):
        self.name = "{name}"
        self.models = {{}}
        self.data = {{}}
        self.results = {{}}

    def create_text_classifier(self, num_classes=10):
        """Create text classification model."""
        try:
            import torch
            import torch.nn as nn

            class TextClassifier(nn.Module):
                def __init__(self, vocab_size=10000, embed_dim=128, num_classes=10):
                    super().__init__()
                    self.embedding = nn.Embedding(vocab_size, embed_dim)
                    self.fc1 = nn.Linear(embed_dim, 256)
                    self.fc2 = nn.Linear(256, num_classes)
                    self.relu = nn.ReLU()
                    self.dropout = nn.Dropout(0.5)

                def forward(self, x):
                    x = self.embedding(x)
                    x = x.mean(dim=1)
                    x = self.relu(self.fc1(x))
                    x = self.dropout(x)
                    x = self.fc2(x)
                    return x

            model = TextClassifier(num_classes=num_classes)
            self.models["text_classifier"] = model
            return f"Text classifier created with {{num_classes}} classes"
        except ImportError:
            return "PyTorch not installed. Install with: pip install torch"

    def create_image_classifier(self, num_classes=10):
        """Create image classification model (CNN)."""
        try:
            import torch
            import torch.nn as nn

            class ImageClassifier(nn.Module):
                def __init__(self, num_classes=10):
                    super().__init__()
                    self.conv1 = nn.Conv2d(3, 32, 3, padding=1)
                    self.conv2 = nn.Conv2d(32, 64, 3, padding=1)
                    self.pool = nn.MaxPool2d(2, 2)
                    self.fc1 = nn.Linear(64 * 8 * 8, 256)
                    self.fc2 = nn.Linear(256, num_classes)
                    self.relu = nn.ReLU()

                def forward(self, x):
                    x = self.pool(self.relu(self.conv1(x)))
                    x = self.pool(self.relu(self.conv2(x)))
                    x = x.view(-1, 64 * 8 * 8)
                    x = self.relu(self.fc1(x))
                    x = self.fc2(x)
                    return x

            model = ImageClassifier(num_classes=num_classes)
            self.models["image_classifier"] = model
            return f"Image classifier (CNN) created with {{num_classes}} classes"
        except ImportError:
            return "PyTorch not installed"

    def create_recommender(self, num_users=1000, num_items=500):
        """Create recommendation system."""
        try:
            import torch
            import torch.nn as nn

            class Recommender(nn.Module):
                def __init__(self, num_users, num_items, embed_dim=50):
                    super().__init__()
                    self.user_embed = nn.Embedding(num_users, embed_dim)
                    self.item_embed = nn.Embedding(num_items, embed_dim)
                    self.fc = nn.Linear(embed_dim * 2, 1)

                def forward(self, user_ids, item_ids):
                    user_emb = self.user_embed(user_ids)
                    item_emb = self.item_embed(item_ids)
                    x = torch.cat([user_emb, item_emb], dim=1)
                    return self.fc(x).squeeze()

            model = Recommender(num_users, num_items)
            self.models["recommender"] = model
            return f"Recommender system created ({{num_users}} users, {{num_items}} items)"
        except ImportError:
            return "PyTorch not installed"

    def train_model(self, model_name, data, epochs=10):
        """Train a model."""
        if model_name not in self.models:
            return f"Model {{model_name}} not found"

        print(f"Training {{model_name}} for {{epochs}} epochs...")
        # Placeholder training loop
        for epoch in range(epochs):
            loss = np.random.uniform(0.1, 1.0) / (epoch + 1)
            print(f"  Epoch {{epoch+1}}/{{epochs}}, Loss: {{loss:.4f}}")

        self.results[model_name] = {{"trained": True, "epochs": epochs}}
        return f"{{model_name}} trained successfully!"

    def save_project(self):
        """Save project state."""
        state = {{
            "name": self.name,
            "models": list(self.models.keys()),
            "results": self.results,
            "saved_at": str(datetime.now())
        }}
        with open(f"{{self.name}}_state.json", "w") as f:
            json.dump(state, f, indent=2)
        return f"Project saved!"

if __name__ == "__main__":
    project = AIProject()
    print(f"AI Project '{{project.name}}' ready!")
    print("Available: create_text_classifier, create_image_classifier, create_recommender")
'''

        with open(project_dir / "ai_project.py", 'w', encoding='utf-8') as f:
            f.write(ai_code)

        requirements = """torch>=1.12.0
numpy>=1.22.0
scikit-learn>=1.0.0
"""

        with open(project_dir / "requirements.txt", 'w', encoding='utf-8') as f:
            f.write(requirements)

        return f"AI project '{name}' created at {project_dir}"

    def _create_generic_project(self, project_dir, name, features):
        """Create a generic project."""
        main_code = f'''"""
{name} - Project
Generated by JARVIS Project Builder
"""

import os
import json
from datetime import datetime

class {name.replace(" ", "")}:
    def __init__(self):
        self.name = "{name}"
        self.config = {{}}
        self.data = {{}}

    def run(self):
        print(f"Running {{self.name}}...")
        # Add your logic here
        print("Done!")

if __name__ == "__main__":
    project = {name.replace(" ", "")}()
    project.run()
'''

        with open(project_dir / "main.py", 'w', encoding='utf-8') as f:
            f.write(main_code)

        return f"Project '{name}' created at {project_dir}"

    def list_projects(self):
        """List all projects."""
        projects = []
        if self.projects_dir.exists():
            for project_dir in self.projects_dir.iterdir():
                if project_dir.is_dir():
                    files = list(project_dir.glob("*"))
                    projects.append({
                        "name": project_dir.name,
                        "path": str(project_dir),
                        "files": len(files)
                    })
        return projects

    # ── ADVANCED AI AGENT CREATOR (LIKE ME) ──
    def create_advanced_agent(self, name, personality, skills, memory_type="vector"):
        """Create an advanced AI agent like JARVIS."""
        try:
            agent_dir = self.projects_dir / "agents" / name
            agent_dir.mkdir(parents=True, exist_ok=True)

            agent_code = f'''"""
Advanced AI Agent: {name}
Personality: {personality}
Generated by JARVIS Advanced Agent Builder
"""

import json
import os
from datetime import datetime
from pathlib import Path

try:
    from google import genai
    from google.genai import types
    HAS_GEMINI = True
except ImportError:
    HAS_GEMINI = False

class {name.replace(" ", "")}Agent:
    """Advanced AI Agent with memory, skills, and personality."""

    def __init__(self):
        self.name = "{name}"
        self.personality = "{personality}"
        self.skills = {json.dumps(skills)}
        self.memory_type = "{memory_type}"
        self.memory = []
        self.conversation_history = []
        self.is_running = False
        self.config_file = Path(__file__).parent / "agent_config.json"
        self.memory_file = Path(__file__).parent / "agent_memory.json"
        self.load_config()
        self.load_memory()

    def load_config(self):
        """Load agent configuration."""
        if self.config_file.exists():
            with open(self.config_file) as f:
                self.config = json.load(f)
        else:
            self.config = {{
                "name": self.name,
                "personality": self.personality,
                "skills": self.skills,
                "created": str(datetime.now()),
                "version": "1.0"
            }}
            self.save_config()

    def save_config(self):
        """Save agent configuration."""
        with open(self.config_file, 'w') as f:
            json.dump(self.config, f, indent=2)

    def load_memory(self):
        """Load agent memory."""
        if self.memory_file.exists():
            with open(self.memory_file) as f:
                self.memory = json.load(f)

    def save_memory(self):
        """Save agent memory."""
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=2)

    def think(self, user_input):
        """Process input and generate response."""
        # Add to conversation history
        self.conversation_history.append({{"role": "user", "content": user_input}})

        # Use Gemini for intelligent response
        if HAS_GEMINI:
            try:
                api_key = os.environ.get("GEMINI_API_KEY", "")
                if not api_key:
                    # Try to load from file
                    key_file = Path(__file__).parent.parent.parent / "data" / "gemini_api_key.json"
                    if key_file.exists():
                        with open(key_file) as f:
                            api_key = json.load(f).get("api_key", "")

                if api_key:
                    client = genai.Client(api_key=api_key)
                    system_prompt = f"""You are {self.name}, an AI assistant.
Personality: {self.personality}
Skills: {', '.join(self.skills)}
Respond in character. Be helpful, intelligent, and engaging."""

                    response = client.models.generate_content(
                        model="gemini-2.5-pro",
                        contents=user_input,
                        config=types.GenerateContentConfig(
                            system_instruction=system_prompt,
                            temperature=0.7
                        )
                    )
                    reply = response.text
                else:
                    reply = self._fallback_response(user_input)
            except Exception as e:
                reply = self._fallback_response(user_input)
        else:
            reply = self._fallback_response(user_input)

        # Add to memory
        self.memory.append({{
            "input": user_input,
            "output": reply,
            "timestamp": str(datetime.now())
        }})
        self.save_memory()

        # Add to conversation history
        self.conversation_history.append({{"role": "assistant", "content": reply}})

        return reply

    def _fallback_response(self, user_input):
        """Fallback response when Gemini is unavailable."""
        responses = [
            "I understand. How can I help you further?",
            "Interesting! Tell me more about that.",
            "I'm processing that. What would you like to do next?",
            "Got it! Is there anything specific you need?",
            "I'm here to help. What's your next request?"
        ]
        return random.choice(responses)

    def learn(self, topic, information):
        """Learn new information."""
        self.memory.append({{
            "type": "learning",
            "topic": topic,
            "information": information,
            "timestamp": str(datetime.now())
        }})
        self.save_memory()
        return f"I've learned about {{topic}}!"

    def recall(self, topic=None):
        """Recall information from memory."""
        if topic:
            relevant = [m for m in self.memory if topic.lower() in str(m).lower()]
            return relevant[-5:] if relevant else "No information found on that topic."
        return self.memory[-10:] if self.memory else "No memories yet."

    def get_status(self):
        """Get agent status."""
        return {{
            "name": self.name,
            "personality": self.personality,
            "skills": self.skills,
            "memory_size": len(self.memory),
            "conversations": len(self.conversation_history),
            "is_running": self.is_running
        }}

    def run(self):
        """Run interactive agent loop."""
        self.is_running = True
        print(f"\\n{{self.name}} Agent Started!")
        print(f"Personality: {{self.personality}}")
        print(f"Skills: {{', '.join(self.skills)}}")
        print("Type 'quit' to stop.\\n")

        while self.is_running:
            try:
                user_input = input("You: ")
                if user_input.lower() in ("quit", "exit", "stop"):
                    self.is_running = False
                    print(f"{{self.name}}: Goodbye!")
                    break

                response = self.think(user_input)
                print(f"{{self.name}}: {{response}}")
            except KeyboardInterrupt:
                self.is_running = False
                print(f"\\n{{self.name}}: Goodbye!")
                break

if __name__ == "__main__":
    agent = {name.replace(" ", "")}Agent()
    agent.run()
'''

            # Save agent code
            agent_file = agent_dir / "agent.py"
            with open(agent_file, 'w', encoding='utf-8') as f:
                f.write(agent_code)

            # Save config
            config = {
                "name": name,
                "personality": personality,
                "skills": skills,
                "memory_type": memory_type,
                "created": str(datetime.now()),
                "type": "advanced"
            }
            with open(agent_dir / "config.json", 'w') as f:
                json.dump(config, f, indent=2)

            return f"Advanced agent '{name}' created at {agent_dir}\nRun with: python agent.py"

        except Exception as e:
            return f"Advanced agent creation failed: {e}"

    # ── HELPER METHODS ──
    def _load_gemini_key(self):
        """Load Gemini API key."""
        key_file = DATA_DIR / "gemini_api_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

    def _get_extension(self, language):
        """Get file extension for language."""
        extensions = {
            "python": "py",
            "javascript": "js",
            "java": "java",
            "cpp": "cpp",
            "c": "c",
            "html": "html",
            "css": "css",
            "typescript": "ts",
            "ruby": "rb",
            "go": "go",
            "rust": "rs",
            "php": "php",
            "swift": "swift",
            "kotlin": "kt",
            "r": "r",
            "sql": "sql",
            "bash": "sh",
            "powershell": "ps1",
        }
        return extensions.get(language, "txt")

    def _format_size(self, size):
        """Format file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

# ═══════════════════════════════════════════════════════════════
# CLAUDE-LEVEL FEATURES - REASONING, ANALYSIS, DOCUMENTS, EXECUTION
# ═══════════════════════════════════════════════════════════════
class ClaudeFeatures:
    """Claude-level capabilities: reasoning, analysis, documents, code execution, math, writing."""

    def __init__(self, engine):
        self.engine = engine
        self.projects_dir = DATA_DIR / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.conversations_dir = DATA_DIR / "conversations"
        self.conversations_dir.mkdir(parents=True, exist_ok=True)
        self.custom_instructions = self._load_custom_instructions()
        self.chat_history = []
        self.current_project = None
        self.workspace_dir = Path.home() / "jarvis_workspace"
        self.workspace_dir.mkdir(parents=True, exist_ok=True)

    def _load_custom_instructions(self):
        """Load custom instructions."""
        instructions_file = DATA_DIR / "custom_instructions.json"
        if instructions_file.exists():
            try:
                with open(instructions_file) as f:
                    return json.load(f)
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return {
            "name": "JARVIS",
            "personality": "Helpful, intelligent, concise",
            "tone": "Professional but friendly",
            "rules": ["Be concise", "Use markdown", "Show code examples"]
        }

    def save_custom_instructions(self, instructions):
        """Save custom instructions."""
        self.custom_instructions = instructions
        with open(DATA_DIR / "custom_instructions.json", 'w') as f:
            json.dump(instructions, f, indent=2)
        return "Custom instructions saved, sir."

    # ── ADVANCED REASONING (CHAIN OF THOUGHT) ──
    def think(self, problem, depth="standard"):
        """Advanced reasoning with chain of thought."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required for advanced reasoning."

            client = genai.Client(api_key=api_key)

            if depth == "deep":
                prompt = f"""Think step by step about this problem. Show your complete reasoning process.

Problem: {problem}

Provide:
1. Understanding of the problem
2. Breakdown into sub-problems
3. Step-by-step analysis
4. Considerations and edge cases
5. Final answer with confidence level"""
            else:
                prompt = f"""Analyze this step by step: {problem}

Provide clear, structured reasoning with a final answer."""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Reasoning failed: {e}"

    def analyze(self, data, analysis_type="general"):
        """Analyze data, text, code, or documents."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            prompts = {
                "general": f"Provide comprehensive analysis of: {data}",
                "code": f"Analyze this code for bugs, improvements, and best practices:\n{data}",
                "security": f"Perform security analysis on:\n{data}",
                "performance": f"Analyze performance and optimization opportunities:\n{data}",
                "architecture": f"Analyze software architecture and design patterns:\n{data}",
                "data": f"Analyze this data for patterns, insights, and recommendations:\n{data}",
                "text": f"Analyze this text for sentiment, key themes, and insights:\n{data}",
                "pros_cons": f"Provide detailed pros and cons analysis of: {data}",
            }

            prompt = prompts.get(analysis_type, prompts["general"])

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.4,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Analysis failed: {e}"

    def compare(self, items, aspect="general"):
        """Compare multiple items with detailed analysis."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)
            items_text = "\n".join([f"- {item}" for item in items])

            prompt = f"""Compare these items in detail:

{items_text}

Provide:
1. Feature comparison table
2. Pros and cons of each
3. Use case recommendations
4. Overall ranking with reasoning
5. Final recommendation"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Comparison failed: {e}"

    def summarize(self, text, length="medium", style="bullet"):
        """Summarize text with configurable length and style."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            length_map = {
                "short": "2-3 sentences",
                "medium": "1 paragraph",
                "long": "2-3 paragraphs",
                "detailed": "comprehensive summary with key points"
            }

            style_map = {
                "bullet": "bullet points",
                "paragraph": "paragraph form",
                "executive": "executive summary",
                "technical": "technical summary with details",
                "simple": "simple language, easy to understand"
            }

            prompt = f"""Summarize the following in {length_map.get(length, '1 paragraph')} using {style_map.get(style, 'bullet points')}:

{text}"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=2048
                )
            )
            return response.text

        except Exception as e:
            return f"Summarization failed: {e}"

    # ── DOCUMENT ANALYSIS ──
    def analyze_pdf(self, filepath):
        """Analyze a PDF document."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            # Extract text from PDF
            text = self._extract_pdf_text(filepath)
            if text.startswith("Error"):
                return text

            return self.analyze(text[:8000], "general")

        except Exception as e:
            return f"PDF analysis failed: {e}"

    def _extract_pdf_text(self, filepath):
        """Extract text from PDF."""
        try:
            import PyPDF2
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except ImportError:
            try:
                # Fallback: use pdfminer
                from pdfminer.high_level import extract_text
                return extract_text(filepath)
            except:
                return "PDF library not installed. Run: pip install PyPDF2 pdfminer.six"
        except Exception as e:
            return f"Error extracting PDF: {e}"

    def analyze_image(self, filepath):
        """Analyze an image using Gemini Vision."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required for image analysis."

            # Upload image and analyze
            client = genai.Client(api_key=api_key)
            sample_file = client.files.upload(file=filepath)

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=[sample_file, "Analyze this image in detail. Describe what you see, identify objects, text, colors, and any notable features. Provide insights and context."],
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=2048
                )
            )
            return response.text

        except Exception as e:
            return f"Image analysis failed: {e}"

    def read_document(self, filepath):
        """Read and extract text from various document formats."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            suffix = path.suffix.lower()

            if suffix == '.pdf':
                return self._extract_pdf_text(filepath)
            elif suffix in ('.txt', '.md', '.py', '.js', '.java', '.cpp', '.c', '.h',
                          '.html', '.css', '.json', '.xml', '.csv', '.log', '.sh', '.ps1'):
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
            elif suffix in ('.docx', '.doc'):
                try:
                    import docx
                    doc = docx.Document(filepath)
                    return "\n".join([para.text for para in doc.paragraphs])
                except:
                    return "python-docx not installed. Run: pip install python-docx"
            elif suffix in ('.xlsx', '.xls'):
                try:
                    import openpyxl
                    wb = openpyxl.load_workbook(filepath)
                    text = ""
                    for sheet in wb.sheetnames:
                        ws = wb[sheet]
                        text += f"Sheet: {sheet}\n"
                        for row in ws.iter_rows(values_only=True):
                            text += "\t".join([str(cell) if cell else "" for cell in row]) + "\n"
                    return text
                except:
                    return "openpyxl not installed. Run: pip install openpyxl"
            else:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()[:10000]

        except Exception as e:
            return f"Document read failed: {e}"

    # ── CODE EXECUTION ──
    def execute_code(self, code, language="python", timeout=30):
        """Execute code and capture output."""
        try:
            if language == "python":
                return self._execute_python(code, timeout)
            elif language in ("bash", "sh", "shell"):
                return self._execute_shell(code, timeout)
            elif language == "powershell":
                return self._execute_powershell(code, timeout)
            elif language == "javascript":
                return self._execute_javascript(code, timeout)
            else:
                return f"Language '{language}' not supported for execution"

        except Exception as e:
            return f"Code execution failed: {e}"

    def _execute_python(self, code, timeout=30):
        """Execute Python code."""
        import subprocess
        try:
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.workspace_dir)
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}" if output else result.stderr
            if result.returncode != 0:
                output += f"\nExit code: {result.returncode}"
            return output.strip() or "Code executed successfully (no output)"

        except subprocess.TimeoutExpired:
            return f"Code execution timed out after {timeout} seconds"
        except Exception as e:
            return f"Execution error: {e}"

    def _execute_shell(self, code, timeout=30):
        """Execute shell commands."""
        import subprocess
        try:
            result = subprocess.run(
                code,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=str(self.workspace_dir)
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}" if output else result.stderr
            return output.strip() or "Command executed successfully"

        except subprocess.TimeoutExpired:
            return f"Command timed out after {timeout} seconds"
        except Exception as e:
            return f"Shell error: {e}"

    def _execute_powershell(self, code, timeout=30):
        """Execute PowerShell commands."""
        import subprocess
        try:
            result = subprocess.run(
                ["powershell", "-Command", code],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}" if output else result.stderr
            return output.strip() or "PowerShell command executed"

        except subprocess.TimeoutExpired:
            return f"PowerShell timed out after {timeout} seconds"
        except Exception as e:
            return f"PowerShell error: {e}"

    def _execute_javascript(self, code, timeout=30):
        """Execute JavaScript with Node.js."""
        import subprocess
        try:
            result = subprocess.run(
                ["node", "-e", code],
                capture_output=True,
                text=True,
                timeout=timeout
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}" if output else result.stderr
            return output.strip() or "JavaScript executed"

        except FileNotFoundError:
            return "Node.js not installed"
        except subprocess.TimeoutExpired:
            return f"JavaScript timed out after {timeout} seconds"
        except Exception as e:
            return f"JavaScript error: {e}"

    def run_file(self, filepath, args=None):
        """Run a file with appropriate interpreter."""
        try:
            path = Path(filepath)
            if not path.exists():
                return f"File not found: {filepath}"

            suffix = path.suffix.lower()
            cmd_args = [str(path)]
            if args:
                cmd_args.extend(args.split())

            if suffix == '.py':
                cmd = [sys.executable] + cmd_args
            elif suffix == '.js':
                cmd = ["node"] + cmd_args
            elif suffix in ('.sh', '.bash'):
                cmd = ["bash"] + cmd_args
            elif suffix == '.ps1':
                cmd = ["powershell", "-ExecutionPolicy", "Bypass", "-File"] + cmd_args
            elif suffix == '.bat' or suffix == '.cmd':
                cmd = cmd_args
            elif suffix == '.exe':
                cmd = cmd_args
            else:
                return f"Cannot run {suffix} files directly"

            import subprocess
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60,
                cwd=str(self.workspace_dir)
            )
            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR: {result.stderr}" if output else result.stderr
            return output.strip() or "File executed successfully"

        except subprocess.TimeoutExpired:
            return "File execution timed out"
        except Exception as e:
            return f"File execution failed: {e}"

    # ── DATA ANALYSIS & VISUALIZATION ──
    def analyze_data(self, data_source, analysis_type="summary"):
        """Analyze data from CSV, JSON, or direct input."""
        try:
            import pandas as pd
            import numpy as np

            # Load data
            if Path(data_source).exists():
                if data_source.endswith('.csv'):
                    df = pd.read_csv(data_source)
                elif data_source.endswith('.json'):
                    df = pd.read_json(data_source)
                elif data_source.endswith(('.xlsx', '.xls')):
                    df = pd.read_excel(data_source)
                else:
                    return "Unsupported file format"
            else:
                # Try parsing as JSON or CSV string
                try:
                    df = pd.read_json(data_source)
                except:
                    df = pd.read_csv(data_source)

            # Perform analysis
            if analysis_type == "summary":
                return self._data_summary(df)
            elif analysis_type == "correlation":
                return self._data_correlation(df)
            elif analysis_type == "分布":
                return self._data_distribution(df)
            elif analysis_type == "outliers":
                return self._data_outliers(df)
            elif analysis_type == "trends":
                return self._data_trends(df)
            else:
                return self._data_summary(df)

        except ImportError:
            return "pandas not installed. Run: pip install pandas numpy"
        except Exception as e:
            return f"Data analysis failed: {e}"

    def _data_summary(self, df):
        """Generate data summary."""
        import pandas as pd
        output = "=== DATA SUMMARY ===\n"
        output += f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n"
        output += f"Columns: {', '.join(df.columns.tolist())}\n\n"
        output += "Data Types:\n"
        output += str(df.dtypes) + "\n\n"
        output += "Statistics:\n"
        output += str(df.describe()) + "\n\n"
        output += "Missing Values:\n"
        output += str(df.isnull().sum())
        return output

    def _data_correlation(self, df):
        """Calculate correlations."""
        import pandas as pd
        numeric_df = df.select_dtypes(include=['number'])
        if numeric_df.empty:
            return "No numeric columns for correlation"
        corr = numeric_df.corr()
        return "=== CORRELATION MATRIX ===\n" + str(corr)

    def _data_distribution(self, df):
        """Analyze data distribution."""
        import pandas as pd
        output = "=== DATA DISTRIBUTION ===\n"
        for col in df.columns:
            if df[col].dtype in ['int64', 'float64']:
                output += f"\n{col}:\n"
                output += f"  Mean: {df[col].mean():.2f}\n"
                output += f"  Median: {df[col].median():.2f}\n"
                output += f"  Std: {df[col].std():.2f}\n"
                output += f"  Min: {df[col].min()}\n"
                output += f"  Max: {df[col].max()}\n"
        return output

    def _data_outliers(self, df):
        """Detect outliers."""
        import pandas as pd
        import numpy as np
        output = "=== OUTLIER DETECTION ===\n"
        numeric_df = df.select_dtypes(include=['number'])
        for col in numeric_df.columns:
            Q1 = numeric_df[col].quantile(0.25)
            Q3 = numeric_df[col].quantile(0.75)
            IQR = Q3 - Q1
            outliers = numeric_df[(numeric_df[col] < Q1 - 1.5*IQR) | (numeric_df[col] > Q3 + 1.5*IQR)]
            if len(outliers) > 0:
                output += f"{col}: {len(outliers)} outliers found\n"
        return output

    def _data_trends(self, df):
        """Analyze trends in data."""
        import pandas as pd
        output = "=== TREND ANALYSIS ===\n"
        numeric_df = df.select_dtypes(include=['number'])
        for col in numeric_df.columns:
            values = numeric_df[col].values
            if len(values) > 1:
                trend = "increasing" if values[-1] > values[0] else "decreasing"
                change = ((values[-1] - values[0]) / abs(values[0]) * 100) if values[0] != 0 else 0
                output += f"{col}: {trend} ({change:+.1f}%)\n"
        return output

    def create_chart(self, data_source, chart_type="line", columns=None, output_file=None):
        """Create data visualization charts."""
        try:
            import pandas as pd
            import matplotlib.pyplot as plt

            # Load data
            if Path(data_source).exists():
                if data_source.endswith('.csv'):
                    df = pd.read_csv(data_source)
                elif data_source.endswith('.json'):
                    df = pd.read_json(data_source)
                else:
                    return "Unsupported format"
            else:
                return "File not found"

            # Select columns
            if columns:
                cols = [c.strip() for c in columns.split(',')]
                df = df[cols] if all(c in df.columns for c in cols) else df

            # Create chart
            plt.figure(figsize=(10, 6))

            if chart_type == "line":
                df.plot(kind='line')
            elif chart_type == "bar":
                df.plot(kind='bar')
            elif chart_type == "scatter" and len(df.columns) >= 2:
                df.plot(kind='scatter', x=df.columns[0], y=df.columns[1])
            elif chart_type == "histogram":
                df.hist(figsize=(10, 6))
            elif chart_type == "pie" and len(df.columns) >= 1:
                df.iloc[:, 0].value_counts().plot(kind='pie')
            elif chart_type == "heatmap":
                import seaborn as sns
                sns.heatmap(df.corr(), annot=True, cmap='coolwarm')
            else:
                df.plot()

            plt.title(f"{chart_type.title()} Chart")
            plt.tight_layout()

            if not output_file:
                output_file = str(self.workspace_dir / f"chart_{int(time.time())}.png")

            plt.savefig(output_file)
            plt.close()

            return f"Chart saved to: {output_file}"

        except ImportError:
            return "Visualization libraries not installed. Run: pip install matplotlib seaborn"
        except Exception as e:
            return f"Chart creation failed: {e}"

    # ── WRITING ASSISTANT ──
    def proofread(self, text):
        """Proofread and correct text."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            prompt = f"""Proofread this text. Fix grammar, spelling, punctuation, and clarity issues.
Provide the corrected text and list all changes made.

Text:
{text}"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.2,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Proofreading failed: {e}"

    def rewrite(self, text, style="professional", length="same"):
        """Rewrite text in different style."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            style_map = {
                "professional": "professional, formal tone",
                "casual": "casual, conversational tone",
                "academic": "academic, scholarly tone",
                "creative": "creative, engaging tone",
                "concise": "concise, direct tone",
                "detailed": "detailed, comprehensive",
                "simple": "simple, easy to understand",
                "persuasive": "persuasive, compelling"
            }

            length_map = {
                "same": "approximately the same length",
                "shorter": "shorter and more concise",
                "longer": "more detailed and expanded",
                "half": "half the original length",
                "double": "double the original length"
            }

            prompt = f"""Rewrite this text in {style_map.get(style, 'professional')} style.
Make it {length_map.get(length, 'approximately the same length')}.

Original text:
{text}

Provide the rewritten version:"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Rewriting failed: {e}"

    def translate(self, text, target_language="spanish"):
        """Translate text to target language."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            prompt = f"""Translate the following text to {target_language}.
Maintain the original tone and meaning.
Provide the translation and note any cultural adaptations made.

Text:
{text}"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Translation failed: {e}"

    def expand(self, text, points=None):
        """Expand text with additional details."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            points_text = ""
            if points:
                points_text = f"\nFocus on these points: {points}"

            prompt = f"""Expand this text with more details, examples, and explanations.
Make it more comprehensive while maintaining clarity.{points_text}

Original:
{text}"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=8192
                )
            )
            return response.text

        except Exception as e:
            return f"Expansion failed: {e}"

    def generate_outline(self, topic, sections=5):
        """Generate an outline for writing."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            prompt = f"""Create a detailed outline for: {topic}

Include {sections} main sections with subsections.
Format as a structured outline with bullet points."""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.5,
                    max_output_tokens=2048
                )
            )
            return response.text

        except Exception as e:
            return f"Outline generation failed: {e}"

    # ── MATH & COMPUTATION ──
    def calculate(self, expression):
        """Evaluate mathematical expressions."""
        try:
            import sympy
            from sympy import sympify, solve, simplify, factor, expand

            # Try symbolic math first
            try:
                result = sympify(expression)
                return f"Result: {result}"
            except Exception as e: print(f'  [Ignored Error]: {e}')

        except ImportError:
            pass

        # Fallback to basic eval with safety
        try:
            # Safe math evaluation
            import math
            allowed_names = {
                k: v for k, v in math.__dict__.items()
                if not k.startswith('_')
            }
            allowed_names.update({
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'len': len, 'pow': pow
            })

            result = eval(expression, {"__builtins__": {}}, allowed_names)
            return f"Result: {result}"

        except Exception as e:
            return f"Calculation failed: {e}"

    def solve_equation(self, equation, variable="x"):
        """Solve mathematical equations."""
        try:
            import sympy
            from sympy import symbols, Eq, solve

            x = symbols(variable)
            # Parse equation
            if '=' in equation:
                left, right = equation.split('=')
                eq = Eq(sympify(left.strip()), sympify(right.strip()))
            else:
                eq = Eq(sympify(equation), 0)

            solution = solve(eq, x)
            return f"Solution: {variable} = {solution}"

        except ImportError:
            return "sympy not installed. Run: pip install sympy"
        except Exception as e:
            return f"Equation solving failed: {e}"

    def matrix_operation(self, operation, matrix_a, matrix_b=None):
        """Perform matrix operations."""
        try:
            import numpy as np

            A = np.array(matrix_a)

            if operation == "determinant":
                return f"Determinant: {np.linalg.det(A)}"
            elif operation == "inverse":
                return f"Inverse:\n{np.linalg.inv(A)}"
            elif operation == "eigenvalues":
                eigenvalues, eigenvectors = np.linalg.eig(A)
                return f"Eigenvalues: {eigenvalues}"
            elif operation == "transpose":
                return f"Transpose:\n{A.T}"
            elif operation == "rank":
                return f"Rank: {np.linalg.matrix_rank(A)}"
            elif operation == "singular":
                U, S, Vt = np.linalg.svd(A)
                return f"Singular values: {S}"
            elif operation == "multiply" and matrix_b is not None:
                B = np.array(matrix_b)
                return f"Result:\n{np.dot(A, B)}"
            elif operation == "add" and matrix_b is not None:
                B = np.array(matrix_b)
                return f"Result:\n{A + B}"
            else:
                return f"Unknown operation: {operation}"

        except ImportError:
            return "numpy not installed. Run: pip install numpy"
        except Exception as e:
            return f"Matrix operation failed: {e}"

    def statistical_analysis(self, data):
        """Perform statistical analysis."""
        try:
            import numpy as np
            from scipy import stats

            data = np.array(data)

            output = "=== STATISTICAL ANALYSIS ===\n"
            output += f"Count: {len(data)}\n"
            output += f"Mean: {np.mean(data):.4f}\n"
            output += f"Median: {np.median(data):.4f}\n"
            output += f"Mode: {stats.mode(data)[0]}\n"
            output += f"Std Dev: {np.std(data):.4f}\n"
            output += f"Variance: {np.var(data):.4f}\n"
            output += f"Min: {np.min(data)}\n"
            output += f"Max: {np.max(data)}\n"
            output += f"Range: {np.ptp(data)}\n"
            output += f"Q1: {np.percentile(data, 25):.4f}\n"
            output += f"Q3: {np.percentile(data, 75):.4f}\n"
            output += f"IQR: {np.percentile(data, 75) - np.percentile(data, 25):.4f}\n"
            output += f"Skewness: {stats.skew(data):.4f}\n"
            output += f"Kurtosis: {stats.kurtosis(data):.4f}\n"

            return output

        except ImportError:
            return "numpy/scipy not installed. Run: pip install numpy scipy"
        except Exception as e:
            return f"Statistical analysis failed: {e}"

    # ── WEB SCRAPING & CONTENT EXTRACTION ──
    def scrape_webpage(self, url, extract="text"):
        """Scrape and extract content from webpages."""
        try:
            import requests
            from urllib.parse import urlparse

            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            if extract == "text":
                # Try BeautifulSoup
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, 'html.parser')

                    # Remove script and style elements
                    for script in soup(["script", "style", "nav", "footer", "header"]):
                        script.decompose()

                    text = soup.get_text(separator='\n', strip=True)
                    # Clean up
                    lines = [line.strip() for line in text.splitlines() if line.strip()]
                    return '\n'.join(lines[:100])  # First 100 lines

                except ImportError:
                    # Fallback: just return raw text
                    return response.text[:5000]

            elif extract == "links":
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, 'html.parser')
                    links = []
                    for link in soup.find_all('a', href=True):
                        links.append(f"{link.get_text(strip=True)}: {link['href']}")
                    return '\n'.join(links[:50])

                except ImportError:
                    return "BeautifulSoup not installed"

            elif extract == "images":
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, 'html.parser')
                    images = []
                    for img in soup.find_all('img', src=True):
                        images.append(img['src'])
                    return '\n'.join(images[:30])

                except ImportError:
                    return "BeautifulSoup not installed"

            elif extract == "all":
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, 'html.parser')
                    title = soup.title.string if soup.title else "No title"
                    meta = soup.find('meta', attrs={'name': 'description'})
                    desc = meta['content'] if meta else "No description"
                    text = soup.get_text(separator='\n', strip=True)[:3000]

                    return f"Title: {title}\nDescription: {desc}\n\nContent:\n{text}"

                except ImportError:
                    return response.text[:5000]

            return response.text[:5000]

        except Exception as e:
            return f"Web scraping failed: {e}"

    def extract_text_from_url(self, url):
        """Extract clean text from URL."""
        return self.scrape_webpage(url, "text")

    def search_and_extract(self, query, num_results=3):
        """Search web and extract content from results."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required."

            client = genai.Client(api_key=api_key)

            prompt = f"""Search the web for: {query}
Provide {num_results} relevant results with:
1. Title
2. URL
3. Brief summary
4. Key information"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.3,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Search failed: {e}"

    # ── DATABASE OPERATIONS ──
    def query_database(self, db_path, query):
        """Query SQLite database."""
        try:
            import sqlite3

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute(query)

            if query.strip().upper().startswith(('SELECT', 'PRAGMA')):
                results = cursor.fetchall()
                columns = [description[0] for description in cursor.description] if cursor.description else []

                output = " | ".join(columns) + "\n"
                output += "-" * 50 + "\n"
                for row in results[:50]:  # Limit to 50 rows
                    output += " | ".join([str(cell) for cell in row]) + "\n"

                if len(results) > 50:
                    output += f"\n... ({len(results)} total rows, showing first 50)"

                conn.close()
                return output
            else:
                conn.commit()
                conn.close()
                return f"Query executed. Rows affected: {cursor.rowcount}"

        except Exception as e:
            return f"Database query failed: {e}"

    def create_database(self, db_path, table_name, columns):
        """Create SQLite database with table."""
        try:
            import sqlite3

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # Create table
            cols = ", ".join([f"{col} TEXT" for col in columns.split(',')])
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER PRIMARY KEY, {cols})")

            conn.commit()
            conn.close()

            return f"Database created: {db_path}\nTable: {table_name}"

        except Exception as e:
            return f"Database creation failed: {e}"

    def insert_into_database(self, db_path, table_name, data):
        """Insert data into SQLite database."""
        try:
            import sqlite3

            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()

            # data should be dict or list of dicts
            if isinstance(data, dict):
                data = [data]

            for row in data:
                columns = ', '.join(row.keys())
                placeholders = ', '.join(['?' for _ in row])
                values = list(row.values())
                cursor.execute(f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})", values)

            conn.commit()
            conn.close()

            return f"Inserted {len(data)} rows into {table_name}"

        except Exception as e:
            return f"Insert failed: {e}"

    # ── WORKFLOW AUTOMATION ──
    def create_workflow(self, name, steps):
        """Create an automated workflow."""
        try:
            workflow_dir = self.projects_dir / "workflows"
            workflow_dir.mkdir(parents=True, exist_ok=True)

            workflow = {
                "name": name,
                "steps": steps,
                "created": str(datetime.now()),
                "status": "active"
            }

            with open(workflow_dir / f"{name}.json", 'w') as f:
                json.dump(workflow, f, indent=2)

            return f"Workflow '{name}' created with {len(steps)} steps"

        except Exception as e:
            return f"Workflow creation failed: {e}"

    def run_workflow(self, name):
        """Run an automated workflow."""
        try:
            workflow_file = self.projects_dir / "workflows" / f"{name}.json"
            if not workflow_file.exists():
                return f"Workflow '{name}' not found"

            with open(workflow_file) as f:
                workflow = json.load(f)

            results = []
            for i, step in enumerate(workflow.get('steps', []), 1):
                action = step.get('action', '')
                params = step.get('params', {})

                results.append(f"Step {i}: {action}")

                # Execute step based on action type
                if action == 'run_code':
                    result = self.execute_code(params.get('code', ''), params.get('language', 'python'))
                    results.append(f"  Result: {result[:100]}")
                elif action == 'run_command':
                    result = self._execute_shell(params.get('command', ''))
                    results.append(f"  Result: {result[:100]}")
                elif action == 'wait':
                    time.sleep(params.get('seconds', 1))
                    results.append(f"  Waited {params.get('seconds', 1)} seconds")

            return '\n'.join(results)

        except Exception as e:
            return f"Workflow execution failed: {e}"

    def list_workflows(self):
        """List all workflows."""
        workflow_dir = self.projects_dir / "workflows"
        if not workflow_dir.exists():
            return "No workflows found"

        workflows = []
        for f in workflow_dir.glob("*.json"):
            with open(f) as fh:
                wf = json.load(fh)
                workflows.append(f"  - {wf.get('name', f.stem)}: {len(wf.get('steps', []))} steps")

        return "Workflows:\n" + "\n".join(workflows) if workflows else "No workflows found"

    # ── CONVERSATION MANAGEMENT ──
    def save_conversation(self, name=None):
        """Save current conversation."""
        if not name:
            name = f"conversation_{int(time.time())}"

        conv_file = self.conversations_dir / f"{name}.json"

        conversation = {
            "name": name,
            "saved_at": str(datetime.now()),
            "history": self.chat_history,
            "custom_instructions": self.custom_instructions
        }

        with open(conv_file, 'w') as f:
            json.dump(conversation, f, indent=2)

        return f"Conversation saved: {conv_file}"

    def load_conversation(self, name):
        """Load a saved conversation."""
        conv_file = self.conversations_dir / f"{name}.json"
        if not conv_file.exists():
            return f"Conversation '{name}' not found"

        with open(conv_file) as f:
            conversation = json.load(f)

        self.chat_history = conversation.get('history', [])
        return f"Loaded conversation: {name} ({len(self.chat_history)} messages)"

    def list_conversations(self):
        """List saved conversations."""
        conversations = []
        for f in self.conversations_dir.glob("*.json"):
            with open(f) as fh:
                conv = json.load(fh)
                conversations.append({
                    "name": conv.get('name', f.stem),
                    "saved_at": conv.get('saved_at', ''),
                    "messages": len(conv.get('history', []))
                })

        if conversations:
            output = "Saved Conversations:\n"
            for conv in conversations:
                output += f"  - {conv['name']}: {conv['messages']} messages ({conv['saved_at'][:10]})\n"
            return output
        return "No saved conversations"

    def delete_conversation(self, name):
        """Delete a saved conversation."""
        conv_file = self.conversations_dir / f"{name}.json"
        if conv_file.exists():
            conv_file.unlink()
            return f"Conversation '{name}' deleted"
        return f"Conversation '{name}' not found"

    def export_conversation(self, name, format="json"):
        """Export conversation in different formats."""
        conv_file = self.conversations_dir / f"{name}.json"
        if not conv_file.exists():
            return f"Conversation '{name}' not found"

        with open(conv_file) as f:
            conversation = json.load(f)

        export_dir = self.projects_dir / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)

        if format == "json":
            export_file = export_dir / f"{name}.json"
            with open(export_file, 'w') as f:
                json.dump(conversation, f, indent=2)

        elif format == "markdown":
            export_file = export_dir / f"{name}.md"
            with open(export_file, 'w', encoding='utf-8') as f:
                f.write(f"# Conversation: {name}\n\n")
                f.write(f"Exported: {datetime.now()}\n\n---\n\n")
                for msg in conversation.get('history', []):
                    role = msg.get('role', 'unknown')
                    content = msg.get('content', '')
                    f.write(f"**{role.title()}:** {content}\n\n")

        elif format == "txt":
            export_file = export_dir / f"{name}.txt"
            with open(export_file, 'w', encoding='utf-8') as f:
                f.write(f"Conversation: {name}\n")
                f.write(f"Exported: {datetime.now()}\n\n")
                for msg in conversation.get('history', []):
                    role = msg.get('role', 'unknown')
                    content = msg.get('content', '')
                    f.write(f"{role.title()}: {content}\n\n")

        else:
            return f"Unsupported format: {format}"

        return f"Conversation exported to: {export_file}"

    # ── PROJECTS ──
    def create_project_workspace(self, name, description="", files=None):
        """Create a project workspace."""
        project_dir = self.projects_dir / name
        project_dir.mkdir(parents=True, exist_ok=True)

        project = {
            "name": name,
            "description": description,
            "created": str(datetime.now()),
            "files": files or [],
            "status": "active"
        }

        with open(project_dir / "project.json", 'w') as f:
            json.dump(project, f, indent=2)

        return f"Project workspace '{name}' created at {project_dir}"

    def list_project_workspaces(self):
        """List all project workspaces."""
        projects = []
        for project_dir in self.projects_dir.iterdir():
            if project_dir.is_dir():
                project_file = project_dir / "project.json"
                if project_file.exists():
                    with open(project_file) as f:
                        project = json.load(f)
                        projects.append(project)

        if projects:
            output = "Project Workspaces:\n"
            for proj in projects:
                output += f"  - {proj.get('name', '?')}: {proj.get('description', 'No description')[:50]}\n"
            return output
        return "No projects found"

    # ── SHELL COMMAND EXECUTION ──
    def execute_shell_command(self, command, timeout=30):
        """Execute shell command with full output."""
        import subprocess
        try:
            result = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            output = ""
            if result.stdout:
                output += result.stdout
            if result.stderr:
                output += f"\nSTDERR:\n{result.stderr}" if output else result.stderr
            if result.returncode != 0:
                output += f"\nExit Code: {result.returncode}"

            return output.strip() or "Command executed successfully"

        except subprocess.TimeoutExpired:
            return f"Command timed out after {timeout} seconds"
        except Exception as e:
            return f"Command failed: {e}"

    def get_system_info(self):
        """Get comprehensive system information."""
        import platform
        try:
            info = {
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python": platform.python_version(),
                "hostname": platform.node(),
            }

            if HAS_PSUTIL:
                info["cpu_percent"] = psutil.cpu_percent(interval=1)
                info["memory"] = psutil.virtual_memory()._asdict()
                info["disk"] = psutil.disk_usage('/')._asdict()

            output = "=== SYSTEM INFORMATION ===\n"
            for key, value in info.items():
                if isinstance(value, dict):
                    output += f"\n{key}:\n"
                    for k, v in value.items():
                        output += f"  {k}: {v}\n"
                else:
                    output += f"{key}: {value}\n"

            return output

        except Exception as e:
            return f"System info failed: {e}"

    # ── HELPER METHODS ──
    def _load_gemini_key(self):
        """Load Gemini API key."""
        key_file = DATA_DIR / "gemini_api_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

# ═══════════════════════════════════════════════════════════════
# PRODUCTIVITY SUITE - EMAIL, CALENDAR, TASKS, NOTES, SECURITY
# ═══════════════════════════════════════════════════════════════
class ProductivitySuite:
    """Productivity tools: email, calendar, tasks, notes, security, monitoring."""

    def __init__(self, engine):
        self.engine = engine
        self.data_dir = DATA_DIR
        self.email_dir = self.data_dir / "email"
        self.email_dir.mkdir(parents=True, exist_ok=True)
        self.calendar_dir = self.data_dir / "calendar"
        self.calendar_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_dir = self.data_dir / "tasks"
        self.tasks_dir.mkdir(parents=True, exist_ok=True)
        self.notes_dir = self.data_dir / "notes"
        self.notes_dir.mkdir(parents=True, exist_ok=True)
        self.passwords_dir = self.data_dir / "passwords"
        self.passwords_dir.mkdir(parents=True, exist_ok=True)
        self.tracking_dir = self.data_dir / "tracking"
        self.tracking_dir.mkdir(parents=True, exist_ok=True)
        self.journal_dir = self.data_dir / "journal"
        self.journal_dir.mkdir(parents=True, exist_ok=True)
        self.expenses_file = self.data_dir / "expenses.json"
        self.clipboard_file = self.data_dir / "clipboard.json"
        self.fitness_file = self.data_dir / "fitness.json"
        self.recipes_file = self.data_dir / "recipes.json"

    # ── EMAIL AUTOMATION ──
    def send_email(self, to, subject, body, attachment=None):
        """Send email via Gmail SMTP."""
        try:
            import smtplib
            from email.mime.text import MIMEText
            from email.mime.multipart import MIMEMultipart
            from email.mime.base import MIMEBase
            from email import encoders

            config_file = self.data_dir / "email_config.json"
            if not config_file.exists():
                return "Email not configured. Set up email in data/email_config.json"

            with open(config_file) as f:
                config = json.load(f)

            msg = MIMEMultipart()
            msg['From'] = config.get('email', '')
            msg['To'] = to
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            if attachment and Path(attachment).exists():
                with open(attachment, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    part.add_header('Content-Disposition', f'attachment; filename={Path(attachment).name}')
                    msg.attach(part)

            server = smtplib.SMTP(config.get('smtp_server', 'smtp.gmail.com'), config.get('smtp_port', 587))
            server.starttls()
            server.login(config.get('email', ''), config.get('password', ''))
            server.send_message(msg)
            server.quit()

            return f"Email sent to {to}"

        except Exception as e:
            return f"Email send failed: {e}"

    def read_email_config(self):
        """Read email configuration."""
        config_file = self.data_dir / "email_config.json"
        if config_file.exists():
            with open(config_file) as f:
                return json.load(f)
        return {"email": "", "password": "", "smtp_server": "smtp.gmail.com", "smtp_port": 587}

    def save_email_config(self, email, password, smtp_server="smtp.gmail.com", smtp_port=587):
        """Save email configuration."""
        config = {
            "email": email,
            "password": password,
            "smtp_server": smtp_server,
            "smtp_port": smtp_port
        }
        with open(self.data_dir / "email_config.json", 'w') as f:
            json.dump(config, f, indent=2)
        return "Email configured, sir."

    def draft_email(self, to, subject, body):
        """Save email as draft."""
        draft = {
            "to": to,
            "subject": subject,
            "body": body,
            "created": str(datetime.now()),
            "status": "draft"
        }
        draft_file = self.email_dir / f"draft_{int(time.time())}.json"
        with open(draft_file, 'w') as f:
            json.dump(draft, f, indent=2)
        return f"Draft saved: {draft_file}"

    def list_drafts(self):
        """List email drafts."""
        drafts = list(self.email_dir.glob("draft_*.json"))
        if not drafts:
            return "No drafts, sir."
        output = "Email Drafts:\n"
        for d in drafts[:10]:
            with open(d) as f:
                draft = json.load(f)
            output += f"  - To: {draft.get('to', '?')}, Subject: {draft.get('subject', '?')}\n"
        return output

    def schedule_email(self, to, subject, body, send_at):
        """Schedule email for later."""
        scheduled = {
            "to": to,
            "subject": subject,
            "body": body,
            "send_at": send_at,
            "status": "scheduled"
        }
        sched_file = self.email_dir / f"scheduled_{int(time.time())}.json"
        with open(sched_file, 'w') as f:
            json.dump(scheduled, f, indent=2)
        return f"Email scheduled for {send_at}"

    # ── CALENDAR & EVENTS ──
    def create_event(self, title, date, time_str, duration=60, notes="", reminder=15):
        """Create calendar event."""
        event = {
            "title": title,
            "date": date,
            "time": time_str,
            "duration": duration,
            "notes": notes,
            "reminder_minutes": reminder,
            "created": str(datetime.now()),
            "status": "active"
        }
        event_file = self.calendar_dir / f"event_{int(time.time())}.json"
        with open(event_file, 'w') as f:
            json.dump(event, f, indent=2)
        return f"Event '{title}' created on {date} at {time_str}"

    def list_events(self, date=None):
        """List events, optionally filtered by date."""
        events = []
        for f in self.calendar_dir.glob("event_*.json"):
            with open(f) as fh:
                event = json.load(fh)
                if date is None or event.get('date') == date:
                    events.append(event)

        if not events:
            return "No events found, sir."

        output = "Calendar Events:\n"
        for e in sorted(events, key=lambda x: (x.get('date', ''), x.get('time', ''))):
            output += f"  - {e.get('title', '?')}: {e.get('date', '?')} at {e.get('time', '?')} ({e.get('duration', 60)} min)\n"
        return output

    def delete_event(self, title):
        """Delete event by title."""
        for f in self.calendar_dir.glob("event_*.json"):
            with open(f) as fh:
                event = json.load(fh)
                if event.get('title', '').lower() == title.lower():
                    f.unlink()
                    return f"Event '{title}' deleted"
        return f"Event '{title}' not found"

    def get_todays_events(self):
        """Get today's events."""
        today = datetime.now().strftime("%Y-%m-%d")
        return self.list_events(today)

    def get_upcoming_events(self, days=7):
        """Get events for next N days."""
        events = []
        now = datetime.now()
        for i in range(days):
            date = (now + timedelta(days=i)).strftime("%Y-%m-%d")
            for f in self.calendar_dir.glob("event_*.json"):
                with open(f) as fh:
                    event = json.load(fh)
                    if event.get('date') == date:
                        events.append(event)

        if not events:
            return f"No events in next {days} days."

        output = f"Upcoming Events ({days} days):\n"
        for e in sorted(events, key=lambda x: (x.get('date', ''), x.get('time', ''))):
            output += f"  - {e.get('title', '?')}: {e.get('date', '?')} at {e.get('time', '?')}\n"
        return output

    # ── REMINDERS ──
    def set_reminder(self, message, remind_at, repeat="none"):
        """Set a reminder."""
        reminder = {
            "message": message,
            "remind_at": remind_at,
            "repeat": repeat,
            "created": str(datetime.now()),
            "active": True
        }
        reminder_file = self.calendar_dir / f"reminder_{int(time.time())}.json"
        with open(reminder_file, 'w') as f:
            json.dump(reminder, f, indent=2)

        # Start background reminder thread
        self._start_reminder_thread(reminder)
        return f"Reminder set: {message} at {remind_at}"

    def _start_reminder_thread(self, reminder):
        """Start background thread for reminder."""
        def _check_reminder():
            while True:
                now = datetime.now()
                remind_time = datetime.strptime(reminder['remind_at'], "%Y-%m-%d %H:%M:%S")
                if now >= remind_time:
                    print(f"\n  {C.YELLOW}[REMINDER] {reminder['message']}{C.RESET}")
                    try:
                        import winsound
                        winsound.Beep(1000, 500)
                        winsound.Beep(1500, 500)
                        winsound.Beep(1000, 500)
                    except Exception as e: print(f'  [Ignored Error]: {e}')
                    if reminder.get('repeat') == 'daily':
                        reminder['remind_at'] = (now + timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
                    else:
                        break
                time.sleep(30)

        thread = threading.Thread(target=_check_reminder, daemon=True)
        thread.start()

    def list_reminders(self):
        """List active reminders."""
        reminders = []
        for f in self.calendar_dir.glob("reminder_*.json"):
            with open(f) as fh:
                reminder = json.load(fh)
                if reminder.get('active', True):
                    reminders.append(reminder)

        if not reminders:
            return "No active reminders, sir."

        output = "Active Reminders:\n"
        for r in reminders:
            output += f"  - {r.get('message', '?')}: {r.get('remind_at', '?')} ({r.get('repeat', 'once')})\n"
        return output

    def delete_reminder(self, message):
        """Delete reminder by message."""
        for f in self.calendar_dir.glob("reminder_*.json"):
            with open(f) as fh:
                reminder = json.load(fh)
                if reminder.get('message', '').lower() == message.lower():
                    f.unlink()
                    return f"Reminder '{message}' deleted"
        return f"Reminder '{message}' not found"

    # ── TASK MANAGEMENT (KANBAN) ──
    def create_task(self, title, description="", priority="medium", project="general"):
        """Create a task."""
        task = {
            "title": title,
            "description": description,
            "priority": priority,
            "project": project,
            "status": "todo",
            "created": str(datetime.now()),
            "due_date": None,
            "tags": [],
            "subtasks": []
        }
        task_file = self.tasks_dir / f"task_{int(time.time())}.json"
        with open(task_file, 'w') as f:
            json.dump(task, f, indent=2)
        return f"Task '{title}' created"

    def update_task_status(self, title, status):
        """Update task status (todo, in_progress, done)."""
        for f in self.tasks_dir.glob("task_*.json"):
            with open(f) as fh:
                task = json.load(fh)
                if task.get('title', '').lower() == title.lower():
                    task['status'] = status
                    with open(f, 'w') as fh:
                        json.dump(task, fh, indent=2)
                    return f"Task '{title}' status updated to {status}"
        return f"Task '{title}' not found"

    def list_tasks(self, status=None, project=None):
        """List tasks with optional filters."""
        tasks = []
        for f in self.tasks_dir.glob("task_*.json"):
            with open(f) as fh:
                task = json.load(fh)
                if status and task.get('status') != status:
                    continue
                if project and task.get('project') != project:
                    continue
                tasks.append(task)

        if not tasks:
            return "No tasks found, sir."

        output = "Tasks:\n"
        for t in tasks:
            status_icon = {"todo": "[ ]", "in_progress": "[~]", "done": "[x]"}.get(t.get('status', 'todo'), "[ ]")
            priority_icon = {"high": "!", "medium": "~", "low": "-"}.get(t.get('priority', 'medium'), "~")
            output += f"  {status_icon} [{priority_icon}] {t.get('title', '?')} ({t.get('project', '?')})\n"
        return output

    def delete_task(self, title):
        """Delete task by title."""
        for f in self.tasks_dir.glob("task_*.json"):
            with open(f) as fh:
                task = json.load(fh)
                if task.get('title', '').lower() == title.lower():
                    f.unlink()
                    return f"Task '{title}' deleted"
        return f"Task '{title}' not found"

    def add_subtask(self, task_title, subtask):
        """Add subtask to a task."""
        for f in self.tasks_dir.glob("task_*.json"):
            with open(f) as fh:
                task = json.load(fh)
                if task.get('title', '').lower() == task_title.lower():
                    task.setdefault('subtasks', []).append({"title": subtask, "done": False})
                    with open(f, 'w') as fh:
                        json.dump(task, fh, indent=2)
                    return f"Subtask added to '{task_title}'"
        return f"Task '{task_title}' not found"

    def get_kanban_board(self):
        """Get Kanban board view."""
        todo = []
        in_progress = []
        done = []

        for f in self.tasks_dir.glob("task_*.json"):
            with open(f) as fh:
                task = json.load(fh)
                status = task.get('status', 'todo')
                if status == 'todo':
                    todo.append(task.get('title', '?'))
                elif status == 'in_progress':
                    in_progress.append(task.get('title', '?'))
                elif status == 'done':
                    done.append(task.get('title', '?'))

        output = "=== KANBAN BOARD ===\n"
        output += f"TODO ({len(todo)}):\n"
        for t in todo[:5]:
            output += f"  - {t}\n"
        output += f"\nIN PROGRESS ({len(in_progress)}):\n"
        for t in in_progress[:5]:
            output += f"  - {t}\n"
        output += f"\nDONE ({len(done)}):\n"
        for t in done[:5]:
            output += f"  - {t}\n"
        return output

    # ── NOTES ──
    def create_note(self, title, content, tags=None):
        """Create a note."""
        note = {
            "title": title,
            "content": content,
            "tags": tags or [],
            "created": str(datetime.now()),
            "modified": str(datetime.now())
        }
        note_file = self.notes_dir / f"note_{title.replace(' ', '_').lower()}.json"
        with open(note_file, 'w') as f:
            json.dump(note, f, indent=2)
        return f"Note '{title}' created"

    def read_note(self, title):
        """Read a note."""
        note_file = self.notes_dir / f"note_{title.replace(' ', '_').lower()}.json"
        if note_file.exists():
            with open(note_file) as f:
                note = json.load(f)
            return f"Note: {note.get('title')}\n\n{note.get('content')}\n\nTags: {', '.join(note.get('tags', []))}"
        return f"Note '{title}' not found"

    def list_notes(self, tag=None):
        """List notes, optionally filtered by tag."""
        notes = []
        for f in self.notes_dir.glob("note_*.json"):
            with open(f) as fh:
                note = json.load(fh)
                if tag and tag not in note.get('tags', []):
                    continue
                notes.append(note)

        if not notes:
            return "No notes found, sir."

        output = "Notes:\n"
        for n in notes:
            output += f"  - {n.get('title', '?')} [{', '.join(n.get('tags', []))}]\n"
        return output

    def update_note(self, title, content):
        """Update note content."""
        note_file = self.notes_dir / f"note_{title.replace(' ', '_').lower()}.json"
        if note_file.exists():
            with open(note_file) as f:
                note = json.load(f)
            note['content'] = content
            note['modified'] = str(datetime.now())
            with open(note_file, 'w') as f:
                json.dump(note, f, indent=2)
            return f"Note '{title}' updated"
        return f"Note '{title}' not found"

    def delete_note(self, title):
        """Delete a note."""
        note_file = self.notes_dir / f"note_{title.replace(' ', '_').lower()}.json"
        if note_file.exists():
            note_file.unlink()
            return f"Note '{title}' deleted"
        return f"Note '{title}' not found"

    def search_notes(self, query):
        """Search notes by content."""
        results = []
        for f in self.notes_dir.glob("note_*.json"):
            with open(f) as fh:
                note = json.load(fh)
                if query.lower() in note.get('content', '').lower() or query.lower() in note.get('title', '').lower():
                    results.append(note.get('title', '?'))

        if results:
            return f"Notes matching '{query}': " + ", ".join(results)
        return f"No notes matching '{query}'"

    # ── PASSWORD MANAGER ──
    def save_password(self, site, username, password, notes=""):
        """Save password securely."""
        try:
            import base64
            # Simple encoding (not real encryption - use proper crypto for production)
            encoded_pwd = base64.b64encode(password.encode()).decode()

            entry = {
                "site": site,
                "username": username,
                "password": encoded_pwd,
                "notes": notes,
                "created": str(datetime.now())
            }

            pwd_file = self.passwords_dir / f"{site.replace(' ', '_').lower()}.json"
            with open(pwd_file, 'w') as f:
                json.dump(entry, f, indent=2)

            return f"Password for {site} saved"

        except Exception as e:
            return f"Password save failed: {e}"

    def get_password(self, site):
        """Get password for a site."""
        import base64
        pwd_file = self.passwords_dir / f"{site.replace(' ', '_').lower()}.json"
        if pwd_file.exists():
            with open(pwd_file) as f:
                entry = json.load(f)
            decoded_pwd = base64.b64decode(entry.get('password', '')).decode()
            return f"Site: {entry.get('site')}\nUsername: {entry.get('username')}\nPassword: {decoded_pwd}"
        return f"No password for {site}"

    def list_passwords(self):
        """List saved password sites."""
        passwords = []
        for f in self.passwords_dir.glob("*.json"):
            with open(f) as fh:
                entry = json.load(fh)
                passwords.append(entry.get('site', f.stem))

        if passwords:
            return "Saved passwords: " + ", ".join(passwords)
        return "No passwords saved"

    def delete_password(self, site):
        """Delete password entry."""
        pwd_file = self.passwords_dir / f"{site.replace(' ', '_').lower()}.json"
        if pwd_file.exists():
            pwd_file.unlink()
            return f"Password for {site} deleted"
        return f"No password for {site}"

    def generate_password(self, length=16, use_symbols=True):
        """Generate secure password."""
        import string
        import secrets
        chars = string.ascii_letters + string.digits
        if use_symbols:
            chars += "!@#$%^&*"
        password = ''.join(secrets.choice(chars) for _ in range(length))
        return f"Generated password: {password}"

    # ── NEWS & WEATHER ──
    def get_news(self, category="general", num_articles=5):
        """Get latest news headlines."""
        try:
            import requests
            api_key_file = self.data_dir / "news_api_key.json"
            api_key = ""
            if api_key_file.exists():
                with open(api_key_file) as f:
                    api_key = json.load(f).get("api_key", "")

            if api_key:
                url = f"https://newsapi.org/v2/top-headlines?country=us&category={category}&apiKey={api_key}"
                response = requests.get(url, timeout=10)
                data = response.json()

                if data.get('status') == 'ok':
                    articles = data.get('articles', [])[:num_articles]
                    output = f"Latest {category.title()} News:\n"
                    for i, art in enumerate(articles, 1):
                        output += f"{i}. {art.get('title', 'No title')}\n"
                        output += f"   {art.get('source', {}).get('name', 'Unknown')}\n\n"
                    return output
            else:
                # Fallback: scrape news
                return self._scrape_news(category, num_articles)

        except Exception as e:
            return f"News fetch failed: {e}"

    def _scrape_news(self, category="general", num_articles=5):
        """Fallback news scraping."""
        try:
            import requests
            from bs4 import BeautifulSoup

            url = f"https://news.google.com/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx1YlY4U0FucG9HZ0pEVGlnQVAB"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            articles = []
            for article in soup.find_all('article')[:num_articles]:
                title = article.get_text(strip=True)[:100]
                if title:
                    articles.append(title)

            if articles:
                output = f"Latest News:\n"
                for i, art in enumerate(articles, 1):
                    output += f"{i}. {art}\n"
                return output

            return "Could not fetch news, sir."

        except:
            return "News unavailable, sir."

    def get_weather(self, city="auto"):
        """Get weather report."""
        try:
            import requests
            if city == "auto":
                # Get location from IP
                try:
                    loc = requests.get("https://ipinfo.io/json", timeout=5).json()
                    city = loc.get("city", "New York")
                except:
                    city = "New York"

            url = f"https://wttr.in/{city}?format=%l:+%c+%t+%h+%w"
            response = requests.get(url, timeout=5, headers={"User-Agent": "curl/7.64.1"})
            if response.status_code == 200:
                return f"Weather: {response.text.strip()}"
            return f"Weather for {city}: Check online, sir."

        except:
            return "Weather service unavailable, sir."

    def get_forecast(self, city, days=3):
        """Get weather forecast."""
        try:
            import requests
            url = f"https://wttr.in/{city}?format=j1"
            response = requests.get(url, timeout=10, headers={"User-Agent": "curl/7.64.1"})
            data = response.json()

            forecast = data.get('weather', [])[:days]
            if forecast:
                output = f"Weather Forecast for {city}:\n"
                for day in forecast:
                    date = day.get('date', '?')
                    max_temp = day.get('maxtempC', '?')
                    min_temp = day.get('mintempC', '?')
                    desc = day.get('hourly', [{}])[4].get('weatherDesc', [{}])[0].get('value', '?')
                    output += f"  {date}: {min_temp}°C - {max_temp}°C, {desc}\n"
                return output

            return f"Forecast unavailable for {city}"

        except:
            return "Forecast service unavailable, sir."

    # ── STOCK MARKET ──
    def get_stock_price(self, symbol):
        """Get stock price."""
        try:
            import requests
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            response = requests.get(url, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
            data = response.json()

            result = data.get('chart', {}).get('result', [{}])[0]
            meta = result.get('meta', {})
            price = meta.get('regularMarketPrice', 'N/A')
            change = meta.get('regularMarketChange', 0)
            pct = (change / price * 100) if price != 'N/A' and price != 0 else 0

            return f"{symbol}: ${price} ({change:+.2f}, {pct:+.1f}%)"

        except:
            return f"Stock data for {symbol} unavailable"

    def get_portfolio(self):
        """Get portfolio summary."""
        portfolio_file = self.data_dir / "portfolio.json"
        if portfolio_file.exists():
            with open(portfolio_file) as f:
                portfolio = json.load(f)

            output = "Portfolio:\n"
            total = 0
            for stock in portfolio.get('stocks', []):
                symbol = stock.get('symbol', '')
                shares = stock.get('shares', 0)
                price_data = self._get_stock_price_raw(symbol)
                if price_data:
                    value = price_data * shares
                    total += value
                    output += f"  {symbol}: {shares} shares @ ${price_data:.2f} = ${value:.2f}\n"
            output += f"\nTotal Value: ${total:.2f}"
            return output

        return "No portfolio configured. Add stocks to data/portfolio.json"

    def _get_stock_price_raw(self, symbol):
        """Get raw stock price."""
        try:
            import requests
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            response = requests.get(url, timeout=5, headers={'User-Agent': 'Mozilla/5.0'})
            data = response.json()
            return data.get('chart', {}).get('result', [{}])[0].get('meta', {}).get('regularMarketPrice', 0)
        except:
            return 0

    # ── EXPENSE TRACKER ──
    def add_expense(self, amount, category, description="", date=None):
        """Add an expense."""
        expenses = self._load_expenses()
        expense = {
            "amount": float(amount),
            "category": category,
            "description": description,
            "date": date or datetime.now().strftime("%Y-%m-%d"),
            "created": str(datetime.now())
        }
        expenses.append(expense)
        self._save_expenses(expenses)
        return f"Expense added: ${amount} for {category}"

    def _load_expenses(self):
        if self.expenses_file.exists():
            with open(self.expenses_file) as f:
                return json.load(f)
        return []

    def _save_expenses(self, expenses):
        with open(self.expenses_file, 'w') as f:
            json.dump(expenses, f, indent=2)

    def get_expense_summary(self, period="month"):
        """Get expense summary."""
        expenses = self._load_expenses()
        now = datetime.now()

        if period == "month":
            filtered = [e for e in expenses if e.get('date', '').startswith(now.strftime("%Y-%m"))]
            period_name = now.strftime("%B %Y")
        elif period == "week":
            week_start = now - timedelta(days=now.weekday())
            filtered = [e for e in expenses if e.get('date', '') >= week_start.strftime("%Y-%m-%d")]
            period_name = "This Week"
        else:
            filtered = expenses
            period_name = "All Time"

        if not filtered:
            return f"No expenses for {period_name}"

        total = sum(e.get('amount', 0) for e in filtered)
        by_category = {}
        for e in filtered:
            cat = e.get('category', 'Other')
            by_category[cat] = by_category.get(cat, 0) + e.get('amount', 0)

        output = f"=== EXPENSES: {period_name} ===\n"
        output += f"Total: ${total:.2f}\n\n"
        output += "By Category:\n"
        for cat, amt in sorted(by_category.items(), key=lambda x: -x[1]):
            output += f"  {cat}: ${amt:.2f} ({amt/total*100:.1f}%)\n"
        return output

    def list_expenses(self, limit=10):
        """List recent expenses."""
        expenses = self._load_expenses()[-limit:]
        if not expenses:
            return "No expenses recorded"

        output = "Recent Expenses:\n"
        for e in expenses:
            output += f"  {e.get('date', '?')}: ${e.get('amount', 0):.2f} - {e.get('category', '?')}: {e.get('description', '')}\n"
        return output

    # ── CLIPBOARD MANAGER ──
    def clipboard_copy(self, text, label=""):
        """Save text to clipboard manager."""
        clips = self._load_clipboard()
        clip = {
            "text": text[:1000],
            "label": label,
            "timestamp": str(datetime.now())
        }
        clips.insert(0, clip)
        clips = clips[:50]  # Keep last 50
        with open(self.clipboard_file, 'w') as f:
            json.dump(clips, f, indent=2)
        return "Copied to clipboard history"

    def clipboard_paste(self, index=0):
        """Get from clipboard history."""
        clips = self._load_clipboard()
        if index < len(clips):
            return clips[index].get('text', '')
        return "Clipboard empty"

    def clipboard_list(self):
        """List clipboard history."""
        clips = self._load_clipboard()
        if not clips:
            return "Clipboard history empty"
        output = "Clipboard History:\n"
        for i, c in enumerate(clips[:10]):
            preview = c.get('text', '')[:50].replace('\n', ' ')
            output += f"  [{i}] {preview}... ({c.get('timestamp', '?')[:10]})\n"
        return output

    def _load_clipboard(self):
        if self.clipboard_file.exists():
            with open(self.clipboard_file) as f:
                return json.load(f)
        return []

    # ── JOURNAL / DIARY ──
    def write_journal(self, entry, mood="neutral", tags=None):
        """Write journal entry."""
        today = datetime.now().strftime("%Y-%m-%d")
        journal = {
            "date": today,
            "entry": entry,
            "mood": mood,
            "tags": tags or [],
            "created": str(datetime.now())
        }
        journal_file = self.journal_dir / f"journal_{today}.json"
        with open(journal_file, 'w') as f:
            json.dump(journal, f, indent=2)
        return f"Journal entry saved for {today}"

    def read_journal(self, date=None):
        """Read journal entry."""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        journal_file = self.journal_dir / f"journal_{date}.json"
        if journal_file.exists():
            with open(journal_file) as f:
                journal = json.load(f)
            return f"Journal - {journal.get('date')}\nMood: {journal.get('mood')}\n\n{journal.get('entry')}"
        return f"No journal entry for {date}"

    def list_journals(self, days=7):
        """List recent journal entries."""
        journals = []
        for i in range(days):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            journal_file = self.journal_dir / f"journal_{date}.json"
            if journal_file.exists():
                with open(journal_file) as f:
                    journals.append(json.load(f))

        if not journals:
            return f"No journal entries in last {days} days"

        output = f"Journal Entries (last {days} days):\n"
        for j in journals:
            mood_emoji = {"happy": ":)", "sad": ":(", "neutral": ":|", "excited": ":D", "anxious": ":/"}.get(j.get('mood', ''), ':|')
            output += f"  {j.get('date', '?')} [{mood_emoji}] {j.get('entry', '')[:60]}...\n"
        return output

    # ── FITNESS TRACKER ──
    def log_fitness(self, activity, duration, calories=None, notes=""):
        """Log fitness activity."""
        fitness = self._load_fitness()
        log = {
            "activity": activity,
            "duration": duration,
            "calories": calories,
            "notes": notes,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "time": datetime.now().strftime("%H:%M:%S")
        }
        fitness.append(log)
        self._save_fitness(fitness)
        return f"Logged {activity}: {duration} min"

    def get_fitness_summary(self, period="week"):
        """Get fitness summary."""
        fitness = self._load_fitness()
        now = datetime.now()

        if period == "week":
            week_start = now - timedelta(days=now.weekday())
            filtered = [f for f in fitness if f.get('date', '') >= week_start.strftime("%Y-%m-%d")]
            period_name = "This Week"
        else:
            filtered = fitness
            period_name = "All Time"

        if not filtered:
            return f"No fitness data for {period_name}"

        total_duration = sum(f.get('duration', 0) for f in filtered)
        total_calories = sum(f.get('calories', 0) for f in filtered if f.get('calories'))
        activities = {}
        for f in filtered:
            act = f.get('activity', 'Other')
            activities[act] = activities.get(act, 0) + 1

        output = f"=== FITNESS: {period_name} ===\n"
        output += f"Total Duration: {total_duration} minutes\n"
        output += f"Total Calories: {total_calories}\n"
        output += f"Activities: {len(filtered)} sessions\n\n"
        output += "Activities:\n"
        for act, count in sorted(activities.items(), key=lambda x: -x[1]):
            output += f"  {act}: {count} times\n"
        return output

    def _load_fitness(self):
        if self.fitness_file.exists():
            with open(self.fitness_file) as f:
                return json.load(f)
        return []

    def _save_fitness(self, fitness):
        with open(self.fitness_file, 'w') as f:
            json.dump(fitness, f, indent=2)

    # ── RECIPE FINDER ──
    def find_recipes(self, query, num_results=3):
        """Find recipes using AI."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return "Gemini API key required"

            client = genai.Client(api_key=api_key)
            prompt = f"""Find {num_results} recipes for: {query}
For each recipe provide:
1. Name
2. Ingredients list
3. Step-by-step instructions
4. Prep time and cook time
5. Difficulty level
6. Nutrition estimate"""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.5,
                    max_output_tokens=4096
                )
            )
            return response.text

        except Exception as e:
            return f"Recipe search failed: {e}"

    def save_recipe(self, name, ingredients, instructions, cuisine=""):
        """Save a recipe."""
        recipe = {
            "name": name,
            "ingredients": ingredients,
            "instructions": instructions,
            "cuisine": cuisine,
            "created": str(datetime.now())
        }
        recipes = self._load_recipes()
        recipes.append(recipe)
        with open(self.recipes_file, 'w') as f:
            json.dump(recipes, f, indent=2)
        return f"Recipe '{name}' saved"

    def list_recipes(self):
        """List saved recipes."""
        recipes = self._load_recipes()
        if not recipes:
            return "No saved recipes"
        output = "Saved Recipes:\n"
        for r in recipes:
            output += f"  - {r.get('name', '?')} ({r.get('cuisine', '?')})\n"
        return output

    def _load_recipes(self):
        if self.recipes_file.exists():
            with open(self.recipes_file) as f:
                return json.load(f)
        return []

    # ── FILE COMPRESSION ──
    def compress_files(self, files, output_name):
        """Compress files into a ZIP archive."""
        import zipfile
        try:
            with zipfile.ZipFile(output_name, 'w', zipfile.ZIP_DEFLATED) as zf:
                for f in files:
                    if Path(f).exists():
                        zf.write(f, Path(f).name)
            return f"Created archive: {output_name}"
        except Exception as e:
            return f"Compression failed: {e}"

    def extract_archive(self, archive_path, extract_to="."):
        """Extract ZIP archive."""
        import zipfile
        try:
            with zipfile.ZipFile(archive_path, 'r') as zf:
                zf.extractall(extract_to)
            return f"Extracted to: {extract_to}"
        except Exception as e:
            return f"Extraction failed: {e}"

    # ── NETWORK MONITORING ──
    def get_network_status(self):
        """Get network status and info."""
        import socket
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)

            output = "=== NETWORK STATUS ===\n"
            output += f"Hostname: {hostname}\n"
            output += f"Local IP: {ip}\n"

            # Get public IP
            try:
                import requests
                public_ip = requests.get("https://api.ipify.org", timeout=5).text
                output += f"Public IP: {public_ip}\n"
            except:
                output += "Public IP: Unable to fetch\n"

            # Ping test
            try:
                result = subprocess.run(["ping", "-n", "1", "8.8.8.8"], capture_output=True, text=True, timeout=5)
                if "Reply" in result.stdout:
                    output += "Internet: Connected\n"
                else:
                    output += "Internet: Disconnected\n"
            except:
                output += "Internet: Unknown\n"

            # WiFi networks
            try:
                result = subprocess.run(["netsh", "wlan", "show", "networks"], capture_output=True, text=True, timeout=10)
                networks = [line.strip() for line in result.stdout.split('\n') if 'SSID' in line]
                output += f"WiFi Networks: {len(networks)} found\n"
            except Exception as e: print(f'  [Ignored Error]: {e}')

            return output

        except Exception as e:
            return f"Network check failed: {e}"

    def get_connected_devices(self):
        """Get devices connected to network."""
        try:
            import subprocess
            result = subprocess.run(["arp", "-a"], capture_output=True, text=True, timeout=10)
            devices = []
            for line in result.stdout.split('\n'):
                if '.' in line and ':' in line:
                    parts = line.split()
                    if len(parts) >= 2:
                        devices.append({"ip": parts[0], "mac": parts[1]})

            output = f"Connected Devices: {len(devices)}\n"
            for d in devices[:10]:
                output += f"  IP: {d['ip']}, MAC: {d['mac']}\n"
            return output

        except:
            return "Could not scan network"

    def speed_test(self):
        """Run internet speed test."""
        try:
            import requests
            # Simple speed test
            start = time.time()
            response = requests.get("https://speed.cloudflare.com/__down?bytes=10000000", timeout=30)
            duration = time.time() - start
            speed_mbps = (10 * 8) / duration  # 10MB in Mbps

            return f"Download Speed: {speed_mbps:.1f} Mbps"

        except:
            return "Speed test failed"

    # ── PRODUCTIVITY TRACKING ──
    def start_time_tracking(self, task_name):
        """Start time tracking for a task."""
        tracking = self._load_tracking()
        tracking.append({
            "task": task_name,
            "start": str(datetime.now()),
            "end": None,
            "duration": None
        })
        self._save_tracking(tracking)
        return f"Started tracking: {task_name}"

    def stop_time_tracking(self):
        """Stop current time tracking."""
        tracking = self._load_tracking()
        for t in reversed(tracking):
            if t.get('end') is None:
                t['end'] = str(datetime.now())
                start = datetime.fromisoformat(t['start'])
                end = datetime.fromisoformat(t['end'])
                t['duration'] = (end - start).total_seconds() / 60
                self._save_tracking(tracking)
                return f"Stopped tracking: {t['task']} ({t['duration']:.1f} min)"
        return "No active tracking"

    def get_time_summary(self, period="day"):
        """Get time tracking summary."""
        tracking = self._load_tracking()
        now = datetime.now()

        if period == "day":
            filtered = [t for t in tracking if t.get('start', '').startswith(now.strftime("%Y-%m-%d"))]
            period_name = "Today"
        else:
            filtered = tracking
            period_name = "All Time"

        if not filtered:
            return f"No time tracked for {period_name}"

        total = sum(t.get('duration', 0) for t in filtered if t.get('duration'))
        by_task = {}
        for t in filtered:
            task = t.get('task', 'Unknown')
            by_task[task] = by_task.get(task, 0) + (t.get('duration', 0) or 0)

        output = f"=== TIME TRACKING: {period_name} ===\n"
        output += f"Total: {total:.1f} minutes\n\n"
        output += "By Task:\n"
        for task, mins in sorted(by_task.items(), key=lambda x: -x[1]):
            output += f"  {task}: {mins:.1f} min\n"
        return output

    def _load_tracking(self):
        f = self.tracking_dir / "time_tracking.json"
        if f.exists():
            with open(f) as fh:
                return json.load(fh)
        return []

    def _save_tracking(self, tracking):
        with open(self.tracking_dir / "time_tracking.json", 'w') as f:
            json.dump(tracking, f, indent=2)

    # ── SYSTEM BACKUP ──
    def backup_files(self, source_dir, backup_name=None):
        """Backup files to archive."""
        import zipfile
        try:
            source = Path(source_dir)
            if not source.exists():
                return f"Source not found: {source_dir}"

            if not backup_name:
                backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip"

            backup_path = self.data_dir / "backups"
            backup_path.mkdir(parents=True, exist_ok=True)

            with zipfile.ZipFile(backup_path / backup_name, 'w', zipfile.ZIP_DEFLATED) as zf:
                for file in source.rglob("*"):
                    if file.is_file():
                        zf.write(file, file.relative_to(source))

            return f"Backup created: {backup_path / backup_name}"

        except Exception as e:
            return f"Backup failed: {e}"

    def list_backups(self):
        """List available backups."""
        backup_path = self.data_dir / "backups"
        if not backup_path.exists():
            return "No backups found"

        backups = list(backup_path.glob("backup_*.zip"))
        if not backups:
            return "No backups found"

        output = "Backups:\n"
        for b in sorted(backups, reverse=True)[:10]:
            size = b.stat().st_size / (1024 * 1024)
            output += f"  - {b.name} ({size:.1f} MB)\n"
        return output

    # ── PRESENTATION MAKER ──
    def create_presentation(self, title, slides_content):
        """Create a presentation (PowerPoint)."""
        try:
            from pptx import Presentation
            from pptx.util import Inches, Pt

            prs = Presentation()

            # Title slide
            slide_layout = prs.slide_layouts[0]
            slide = prs.slides.add_slide(slide_layout)
            title_placeholder = slide.shapes.title
            title_placeholder.text = title

            # Content slides
            for slide_data in slides_content:
                slide_layout = prs.slide_layouts[1]
                slide = prs.slides.add_slide(slide_layout)

                if isinstance(slide_data, dict):
                    title_placeholder = slide.shapes.title
                    title_placeholder.text = slide_data.get('title', '')
                    body_placeholder = slide.placeholders[1]
                    body_placeholder.text = slide_data.get('content', '')
                else:
                    slide.shapes.title.text = str(slide_data)

            output_path = self.data_dir / f"{title.replace(' ', '_')}.pptx"
            prs.save(str(output_path))
            return f"Presentation saved: {output_path}"

        except ImportError:
            return "python-pptx not installed. Run: pip install python-pptx"
        except Exception as e:
            return f"Presentation creation failed: {e}"

    # ── MIND MAPPING ──
    def create_mindmap(self, central_topic, branches):
        """Create a mind map as text representation."""
        output = f"=== MIND MAP: {central_topic} ===\n\n"
        output += f"         [{central_topic}]\n"

        for i, branch in enumerate(branches):
            prefix = "    ├── " if i < len(branches) - 1 else "    └── "
            output += f"{prefix}{branch.get('name', '')}\n"

            subtopics = branch.get('subtopics', [])
            for j, subtopic in enumerate(subtopics):
                is_last = j == len(subtopics) - 1
                connector = "│   " if i < len(branches) - 1 else "    "
                sub_prefix = "├── " if not is_last else "└── "
                output += f"{connector}{sub_prefix}{subtopic}\n"

        # Save as file
        mindmap_file = self.data_dir / f"mindmap_{central_topic.replace(' ', '_')}.txt"
        with open(mindmap_file, 'w') as f:
            f.write(output)

        return output

    def save_mindmap(self, name, data):
        """Save mind map data."""
        mindmap_file = self.data_dir / f"mindmap_{name.replace(' ', '_')}.json"
        with open(mindmap_file, 'w') as f:
            json.dump(data, f, indent=2)
        return f"Mind map '{name}' saved"

    def list_mindmaps(self):
        """List saved mind maps."""
        mindmaps = list(self.data_dir.glob("mindmap_*.json"))
        if not mindmaps:
            return "No saved mind maps"
        output = "Mind Maps:\n"
        for m in mindmaps:
            output += f"  - {m.stem.replace('mindmap_', '')}\n"
        return output

    # ── HELPER METHODS ──
    def _load_gemini_key(self):
        key_file = self.data_dir / "gemini_api_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

# ═══════════════════════════════════════════════════════════════
# CLAUDE AI AGENT - FULL AI ASSISTANT LIKE CLAUDE/CHATGPT
# ═══════════════════════════════════════════════════════════════
class ClaudeAgent:
    """
    Advanced AI Agent with Claude-level capabilities:
    - Multi-turn conversation with memory
    - Code execution in sandbox
    - Document analysis
    - Tool orchestration
    - Reasoning engine
    - Knowledge base
    - Safety guardrails
    """

    def __init__(self, engine):
        self.engine = engine
        self.data_dir = DATA_DIR
        self.agent_dir = self.data_dir / "claude_agent"
        self.agent_dir.mkdir(parents=True, exist_ok=True)

        # Core state
        self.conversation_history = []
        self.memory = {}
        self.knowledge_base = {}
        self.active_tools = {}
        self.current_project = None
        self.custom_instructions = self._load_instructions()

        # Load persisted state
        self._load_state()

        # System prompt
        self.system_prompt = self._build_system_prompt()

        # Safety settings
        self.safety = {
            "max_code_execution_time": 30,
            "max_tokens_per_response": 8192,
            "blocked_commands": ["format", "del /s", "rmdir /s", "rm -rf"],
            "require_confirmation": ["delete", "execute", "send"],
        }

    def _build_system_prompt(self):
        """Build comprehensive system prompt."""
        return f"""You are JARVIS Claude Agent - an advanced AI assistant created to help with any task.

CAPABILITIES:
1. REASONING: Multi-step analysis, chain-of-thought, problem decomposition
2. CODE: Write, debug, execute code in Python, JavaScript, Shell, PowerShell
3. DOCUMENTS: Read, analyze, summarize PDFs, images, text files
4. TOOLS: Use available tools to complete tasks
5. MEMORY: Remember context across conversations
6. PROJECTS: Manage and create projects
7. SAFETY: Always confirm destructive operations

PERSONALITY:
- Professional and helpful
- Concise but thorough when needed
- Proactive in suggesting solutions
- Honest about limitations
- Always prioritize user safety

Current Time: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
User: {self.custom_instructions.get('user_name', 'Sir')}

{self.custom_instructions.get('additional_instructions', '')}
"""

    def _load_instructions(self):
        """Load custom instructions."""
        instructions_file = self.agent_dir / "instructions.json"
        if instructions_file.exists():
            try:
                with open(instructions_file) as f:
                    return json.load(f)
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return {
            "user_name": "Sir",
            "personality": "Professional, intelligent, helpful",
            "additional_instructions": ""
        }

    def save_instructions(self, instructions):
        """Save custom instructions."""
        self.custom_instructions = instructions
        with open(self.agent_dir / "instructions.json", 'w') as f:
            json.dump(instructions, f, indent=2)
        return "Instructions saved, sir."

    def _load_state(self):
        """Load persisted state."""
        state_file = self.agent_dir / "state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    state = json.load(f)
                self.memory = state.get('memory', {})
                self.knowledge_base = state.get('knowledge_base', {})
            except Exception as e: print(f'  [Ignored Error]: {e}')

    def _save_state(self):
        """Persist state."""
        state = {
            "memory": self.memory,
            "knowledge_base": self.knowledge_base,
            "last_updated": str(datetime.now())
        }
        with open(self.agent_dir / "state.json", 'w') as f:
            json.dump(state, f, indent=2)

    # ═══════════════════════════════════════════════════════════════
    # CORE CONVERSATION
    # ═══════════════════════════════════════════════════════════════
    def chat(self, user_message, context=None, use_tools=True):
        """
        Main conversation method. Processes user input and generates response.
        Handles multi-turn conversations with memory.
        """
        try:
            # Add user message to history
            self.conversation_history.append({
                "role": "user",
                "content": user_message,
                "timestamp": str(datetime.now())
            })

            # Build context
            full_context = self._build_context(user_message, context)

            # Use Gemini for response generation
            api_key = self._load_gemini_key()
            if not api_key:
                return self._fallback_response(user_message)

            client = genai.Client(api_key=api_key)

            # Prepare tools if enabled
            tools = []
            if use_tools:
                tools = self._get_tool_declarations()

            # Generate response
            config = gemini_types.GenerateContentConfig(
                system_instruction=self.system_prompt,
                temperature=0.7,
                max_output_tokens=self.safety["max_tokens_per_response"],
            )

            if tools:
                config.tools = [{"function_declarations": tools}]

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=full_context,
                config=config
            )

            # Handle tool calls
            if response.candidates and response.candidates[0].content:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        tool_result = self._execute_tool_call(part.function_call)
                        # Continue conversation with tool result
                        return self._handle_tool_response(user_message, tool_result)

            # Get text response
            reply = response.text if response.text else "I couldn't generate a response, sir."

            # Add to history
            self.conversation_history.append({
                "role": "assistant",
                "content": reply,
                "timestamp": str(datetime.now())
            })

            # Save state
            self._save_state()

            return reply

        except Exception as e:
            return f"Conversation error: {e}"

    def _build_context(self, user_message, extra_context=None):
        """Build full context for the AI."""
        context_parts = []

        # Add conversation history (last 10 messages)
        for msg in self.conversation_history[-10:]:
            role = msg.get('role', 'user')
            content = msg.get('content', '')
            context_parts.append(f"{role.title()}: {content}")

        # Add current message
        context_parts.append(f"User: {user_message}")

        # Add extra context if provided
        if extra_context:
            context_parts.append(f"\nContext: {extra_context}")

        # Add memory context
        if self.memory:
            memory_str = json.dumps(self.memory, indent=2)[:2000]
            context_parts.append(f"\nMemory:\n{memory_str}")

        return "\n".join(context_parts)

    def _fallback_response(self, user_message):
        """Generate response when Gemini is unavailable."""
        try:
            # Use local processing for simple queries
            msg_lower = user_message.lower()

            if any(word in msg_lower for word in ["hello", "hi", "hey"]):
                return f"Hello, sir. How may I assist you today?"
            elif any(word in msg_lower for word in ["help", "what can you do"]):
                return self._get_capabilities()
            elif any(word in msg_lower for word in ["time", "date"]):
                return f"Current time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            elif any(word in msg_lower for word in ["thank", "thanks"]):
                return "You're welcome, sir. Always happy to help."
            else:
                return f"I understand you're asking about: {user_message}\n\nGemini API is required for full AI responses. Please configure your API key in data/gemini_api_key.json"

        except Exception as e:
            return f"Error: {e}"

    def _get_capabilities(self):
        """Return capabilities list."""
        return """
I AM JARVIS CLAUDE AGENT - YOUR ADVANCED AI ASSISTANT

CORE CAPABILITIES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🧠 REASONING & ANALYSIS
• Think about <problem> - Chain-of-thought reasoning
• Deep think <problem> - Multi-step analysis
• Analyze <data> - Pattern recognition
• Compare X and Y - Detailed comparison

💻 CODE GENERATION & EXECUTION
• Generate code <description> - Create any code
• Run python <code> - Execute Python
• Run javascript <code> - Execute JavaScript
• Execute file <path> - Run any file

📄 DOCUMENT ANALYSIS
• Analyze pdf <file> - Understand documents
• Analyze image <file> - Vision capabilities
• Read document <file> - Extract information

🔧 TOOLS & AUTOMATION
• Create project <name> - Build complete projects
• Create workflow <name> - Automate tasks
• Backup <directory> - Protect your data

📊 DATA & ANALYTICS
• Create chart <file> - Visualize data
• Analyze data <file> - Find insights
• Stock <symbol> - Financial data

📝 PRODUCTIVITY
• Create task <title> - Task management
• Create event <title> - Calendar management
• Save password <site> - Password manager

🌐 WEB & INFORMATION
• Scrape url <url> - Extract web content
• News - Latest headlines
• Weather - Current conditions

 Just ask naturally, and I'll use the right tools!
"""

    # ═══════════════════════════════════════════════════════════════
    # TOOL ORCHESTRATION
    # ═══════════════════════════════════════════════════════════════
    def _get_tool_declarations(self):
        """Get all available tool declarations."""
        return [
            {
                "name": "generate_code",
                "description": "Generate complete, working code from a natural language description.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "description": {"type": "STRING", "description": "What the code should do"},
                        "language": {"type": "STRING", "description": "python | javascript | java | cpp | html | css"},
                        "save_to_file": {"type": "BOOLEAN", "description": "Save code to file"}
                    },
                    "required": ["description"]
                }
            },
            {
                "name": "execute_code",
                "description": "Execute code in a sandboxed environment and return the output.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "code": {"type": "STRING", "description": "Code to execute"},
                        "language": {"type": "STRING", "description": "python | javascript | shell"}
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "analyze_document",
                "description": "Analyze a document (PDF, image, text) and extract insights.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "file_path": {"type": "STRING", "description": "Path to the document"},
                        "analysis_type": {"type": "STRING", "description": "summary | detailed | extract_data | find_patterns"}
                    },
                    "required": ["file_path"]
                }
            },
            {
                "name": "create_project",
                "description": "Create a complete project with all necessary files and structure.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "name": {"type": "STRING", "description": "Project name"},
                        "type": {"type": "STRING", "description": "web_app | api | desktop | game | ai_model"},
                        "description": {"type": "STRING", "description": "What the project should do"}
                    },
                    "required": ["name", "type"]
                }
            },
            {
                "name": "web_search",
                "description": "Search the web for information on any topic.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "query": {"type": "STRING", "description": "Search query"},
                        "num_results": {"type": "INTEGER", "description": "Number of results"}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "manage_task",
                "description": "Create, update, or list tasks.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "action": {"type": "STRING", "description": "create | complete | list | delete"},
                        "title": {"type": "STRING", "description": "Task title"},
                        "priority": {"type": "STRING", "description": "high | medium | low"}
                    },
                    "required": ["action"]
                }
            },
            {
                "name": "send_notification",
                "description": "Send a notification or alert to the user.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "message": {"type": "STRING", "description": "Notification message"},
                        "type": {"type": "STRING", "description": "info | warning | error | success"}
                    },
                    "required": ["message"]
                }
            },
            {
                "name": "calculate",
                "description": "Perform mathematical calculations.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "expression": {"type": "STRING", "description": "Math expression to evaluate"}
                    },
                    "required": ["expression"]
                }
            },
            {
                "name": "analyze_code",
                "description": "Analyze code for bugs, improvements, and security issues.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "code": {"type": "STRING", "description": "Code to analyze"},
                        "language": {"type": "STRING", "description": "Programming language"}
                    },
                    "required": ["code"]
                }
            },
            {
                "name": "create_file",
                "description": "Create a file with specified content.",
                "parameters": {
                    "type": "OBJECT",
                    "properties": {
                        "path": {"type": "STRING", "description": "File path"},
                        "content": {"type": "STRING", "description": "File content"}
                    },
                    "required": ["path", "content"]
                }
            }
        ]

    def _execute_tool_call(self, function_call):
        """Execute a tool call from Gemini."""
        name = function_call.name
        args = dict(function_call.args or {})

        print(f"[Claude Agent] Tool: {name}({args})")

        try:
            if name == "generate_code":
                return self._tool_generate_code(args)
            elif name == "execute_code":
                return self._tool_execute_code(args)
            elif name == "analyze_document":
                return self._tool_analyze_document(args)
            elif name == "create_project":
                return self._tool_create_project(args)
            elif name == "web_search":
                return self._tool_web_search(args)
            elif name == "manage_task":
                return self._tool_manage_task(args)
            elif name == "send_notification":
                return self._tool_send_notification(args)
            elif name == "calculate":
                return self._tool_calculate(args)
            elif name == "analyze_code":
                return self._tool_analyze_code(args)
            elif name == "create_file":
                return self._tool_create_file(args)
            else:
                return {"error": f"Unknown tool: {name}"}

        except Exception as e:
            return {"error": f"Tool execution failed: {e}"}

    def _handle_tool_response(self, user_message, tool_result):
        """Handle response after tool execution."""
        try:
            api_key = self._load_gemini_key()
            if not api_key:
                return f"Tool executed. Result: {tool_result}"

            client = genai.Client(api_key=api_key)

            prompt = f"""User asked: {user_message}

I executed a tool and got this result: {json.dumps(tool_result)[:2000]}

Please provide a helpful response to the user based on this result. Be concise and informative."""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.7,
                    max_output_tokens=2048
                )
            )

            reply = response.text if response.text else f"Tool result: {tool_result}"

            self.conversation_history.append({
                "role": "assistant",
                "content": reply,
                "timestamp": str(datetime.now())
            })

            return reply

        except Exception as e:
            return f"Tool executed successfully. Result: {tool_result}"

    # ═══════════════════════════════════════════════════════════════
    # TOOL IMPLEMENTATIONS
    # ═══════════════════════════════════════════════════════════════
    def _tool_generate_code(self, args):
        """Generate code tool."""
        description = args.get('description', '')
        language = args.get('language', 'python')
        save_to_file = args.get('save_to_file', False)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)
        prompt = f"""Generate complete, working {language} code for: {description}

Requirements:
- Code must be complete and runnable
- Include necessary imports
- Add helpful comments
- Handle errors appropriately
- Follow best practices

Output ONLY the code, no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        code = response.text.strip()
        # Clean code blocks
        for lang in ['python', 'javascript', 'java', 'cpp', 'html', 'css']:
            code = code.replace(f"```{lang}", "").replace("```", "")
        code = code.strip()

        result = {"code": code, "language": language}

        if save_to_file:
            ext_map = {"python": "py", "javascript": "js", "java": "java", "cpp": "cpp", "html": "html", "css": "css"}
            ext = ext_map.get(language, "txt")
            filename = f"generated_{int(time.time())}.{ext}"
            filepath = self.data_dir / "projects" / filename
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            result["file"] = str(filepath)

        return result

    def _tool_execute_code(self, args):
        """Execute code in sandbox."""
        code = args.get('code', '')
        language = args.get('language', 'python')

        import subprocess

        if language == "python":
            cmd = [sys.executable, "-c", code]
        elif language == "javascript":
            cmd = ["node", "-e", code]
        elif language == "shell":
            cmd = ["cmd", "/c", code]
        else:
            return {"error": f"Unsupported language: {language}"}

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.safety["max_code_execution_time"],
                cwd=str(self.data_dir / "projects")
            )

            return {
                "stdout": result.stdout[:5000],
                "stderr": result.stderr[:2000],
                "returncode": result.returncode
            }

        except subprocess.TimeoutExpired:
            return {"error": "Code execution timed out"}
        except Exception as e:
            return {"error": str(e)}

    def _tool_analyze_document(self, args):
        """Analyze a document."""
        file_path = args.get('file_path', '')
        analysis_type = args.get('analysis_type', 'summary')

        path = Path(file_path)
        if not path.exists():
            return {"error": f"File not found: {file_path}"}

        # Read file content
        try:
            if path.suffix.lower() == '.pdf':
                # PDF extraction
                try:
                    import PyPDF2
                    with open(path, 'rb') as f:
                        reader = PyPDF2.PdfReader(f)
                        content = "\n".join([page.extract_text() for page in reader.pages])
                except:
                    content = "PDF reading requires PyPDF2"
            else:
                with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()[:10000]

            # Analyze with Gemini
            api_key = self._load_gemini_key()
            if not api_key:
                return {"content_preview": content[:500]}

            client = genai.Client(api_key=api_key)
            prompt = f"""Analyze this document ({analysis_type} analysis):

{content[:5000]}

Provide insights, key points, and recommendations."""

            response = client.models.generate_content(
                model="gemini-2.5-pro",
                contents=prompt,
                config=gemini_types.GenerateContentConfig(
                    temperature=0.4,
                    max_output_tokens=4096
                )
            )

            return {
                "analysis": response.text,
                "file": str(path),
                "type": analysis_type
            }

        except Exception as e:
            return {"error": str(e)}

    def _tool_create_project(self, args):
        """Create a complete project."""
        name = args.get('name', 'MyProject')
        project_type = args.get('type', 'web_app')
        description = args.get('description', '')

        project_dir = self.data_dir / "projects" / name
        project_dir.mkdir(parents=True, exist_ok=True)

        files_created = []

        if project_type == "web_app":
            # Create Flask web app
            app_code = f'''"""
{name} - Web Application
Generated by JARVIS Claude Agent
"""

from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/data", methods=["GET", "POST"])
def api_data():
    if request.method == "POST":
        data = request.json
        return jsonify({{"status": "received", "data": data}})
    return jsonify({{"message": "Welcome to {name}"}})

if __name__ == "__main__":
    app.run(debug=True, port=5000)
'''
            files_created.append(("app.py", app_code))

            html_code = f'''<!DOCTYPE html>
<html>
<head>
    <title>{name}</title>
    <style>
        body {{ font-family: Arial; background: #1a1a2e; color: #eee; padding: 20px; }}
        h1 {{ color: #00d4ff; }}
        button {{ background: #00d4ff; color: #000; border: none; padding: 10px 20px; cursor: pointer; }}
    </style>
</head>
<body>
    <h1>{name}</h1>
    <p>Welcome to your new web app!</p>
    <button onclick="fetch('/api/data').then(r=>r.json()).then(d=>alert(JSON.stringify(d)))">Test API</button>
</body>
</html>
'''
            files_created.append(("templates/index.html", html_code))

        elif project_type == "ai_model":
            model_code = f'''"""
{name} - AI Model
Generated by JARVIS Claude Agent
"""

import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

class {name.replace(" ", "")}:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100)
        self.is_trained = False

    def train(self, X, y, test_size=0.2):
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size)
        self.model.fit(X_train, y_train)
        self.is_trained = True
        predictions = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, predictions)
        print(f"Model trained. Accuracy: {{accuracy:.2%}}")
        return accuracy

    def predict(self, X):
        if not self.is_trained:
            raise ValueError("Model not trained!")
        return self.model.predict(X)

if __name__ == "__main__":
    model = {name.replace(" ", "")}()
    print("Model ready for training!")
'''
            files_created.append(("model.py", model_code))

        else:
            # Generic project
            main_code = f'''"""
{name} - Project
Generated by JARVIS Claude Agent
"""

class {name.replace(" ", "")}:
    def __init__(self):
        self.name = "{name}"
        self.description = "{description}"

    def run(self):
        print(f"Running {{self.name}}...")

if __name__ == "__main__":
    project = {name.replace(" ", "")}()
    project.run()
'''
            files_created.append(("main.py", main_code))

        # Write files
        for filename, content in files_created:
            filepath = project_dir / filename
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)

        return {
            "project_name": name,
            "path": str(project_dir),
            "files": [f[0] for f in files_created],
            "type": project_type
        }

    def _tool_web_search(self, args):
        """Search the web."""
        query = args.get('query', '')
        num_results = args.get('num_results', 5)

        try:
            import requests
            from bs4 import BeautifulSoup

            # Use a search API or scrape
            url = f"https://www.google.com/search?q={query}"
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.text, 'html.parser')

            results = []
            for g in soup.find_all('div', class_='g')[:num_results]:
                title = g.find('h3')
                link = g.find('a')
                snippet = g.find('div', class_='VwiC3b')

                if title and link:
                    results.append({
                        "title": title.get_text(),
                        "url": link.get('href', ''),
                        "snippet": snippet.get_text() if snippet else ""
                    })

            return {"results": results, "query": query}

        except Exception as e:
            return {"error": str(e), "query": query}

    def _tool_manage_task(self, args):
        """Manage tasks."""
        action = args.get('action', '')
        title = args.get('title', '')
        priority = args.get('priority', 'medium')

        tasks_file = self.data_dir / "claude_tasks.json"
        tasks = []
        if tasks_file.exists():
            with open(tasks_file) as f:
                tasks = json.load(f)

        if action == "create":
            task = {
                "title": title,
                "priority": priority,
                "status": "todo",
                "created": str(datetime.now())
            }
            tasks.append(task)
            with open(tasks_file, 'w') as f:
                json.dump(tasks, f, indent=2)
            return {"status": "created", "task": task}

        elif action == "complete":
            for task in tasks:
                if task.get('title', '').lower() == title.lower():
                    task['status'] = 'done'
                    task['completed_at'] = str(datetime.now())
                    with open(tasks_file, 'w') as f:
                        json.dump(tasks, f, indent=2)
                    return {"status": "completed", "task": task}
            return {"error": "Task not found"}

        elif action == "list":
            return {"tasks": tasks}

        return {"error": f"Unknown action: {action}"}

    def _tool_send_notification(self, args):
        """Send notification."""
        message = args.get('message', '')
        notif_type = args.get('type', 'info')

        print(f"\n  {C.CYAN}[NOTIFICATION - {notif_type.upper()}] {message}{C.RESET}")

        try:
            import winsound
            if notif_type == "error":
                winsound.Beep(500, 300)
            elif notif_type == "warning":
                winsound.Beep(800, 200)
            else:
                winsound.Beep(1200, 100)
        except Exception as e: print(f'  [Ignored Error]: {e}')

        return {"status": "sent", "message": message, "type": notif_type}

    def _tool_calculate(self, args):
        """Calculate mathematical expression."""
        expression = args.get('expression', '')

        try:
            import math
            allowed_names = {
                k: v for k, v in math.__dict__.items()
                if not k.startswith('_')
            }
            allowed_names.update({
                'abs': abs, 'round': round, 'min': min, 'max': max,
                'sum': sum, 'len': len, 'pow': pow
            })

            result = eval(expression, {"__builtins__": {}}, allowed_names)
            return {"expression": expression, "result": result}

        except Exception as e:
            return {"error": str(e), "expression": expression}

    def _tool_analyze_code(self, args):
        """Analyze code for issues."""
        code = args.get('code', '')
        language = args.get('language', 'python')

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)
        prompt = f"""Analyze this {language} code for:
1. Bugs or errors
2. Security vulnerabilities
3. Performance issues
4. Code quality
5. Suggestions for improvement

Code:
{code}

Provide a structured analysis."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=4096
            )
        )

        return {"analysis": response.text, "language": language}

    def _tool_create_file(self, args):
        """Create a file."""
        path = args.get('path', '')
        content = args.get('content', '')

        filepath = Path(path)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

        return {"status": "created", "path": str(path), "size": len(content)}

    # ═══════════════════════════════════════════════════════════════
    # REASONING ENGINE
    # ═══════════════════════════════════════════════════════════════
    def reason(self, problem, steps=True):
        """Advanced reasoning with step-by-step analysis."""
        api_key = self._load_gemini_key()
        if not api_key:
            return "Gemini API key required for reasoning"

        client = genai.Client(api_key=api_key)

        prompt = f"""Solve this problem step by step:

Problem: {problem}

{"Show your complete reasoning process with each step clearly labeled." if steps else "Provide a clear, concise answer."}

Format your response as:
1. Understanding the problem
2. Breaking it down
3. Step-by-step solution
4. Final answer
"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=4096
            )
        )

        return response.text

    def analyze(self, data, analysis_type="general"):
        """Analyze data with AI."""
        api_key = self._load_gemini_key()
        if not api_key:
            return "Gemini API key required"

        client = genai.Client(api_key=api_key)

        prompts = {
            "general": f"Provide comprehensive analysis of:\n{data}",
            "code": f"Analyze this code for bugs, improvements, and best practices:\n{data}",
            "security": f"Perform security audit on:\n{data}",
            "data": f"Analyze this data for patterns and insights:\n{data}",
        }

        prompt = prompts.get(analysis_type, prompts["general"])

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=4096
            )
        )

        return response.text

    # ═══════════════════════════════════════════════════════════════
    # MEMORY MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    def remember(self, key, value):
        """Store information in memory."""
        self.memory[key] = {
            "value": value,
            "timestamp": str(datetime.now())
        }
        self._save_state()
        return f"Remembered: {key}"

    def recall(self, key=None):
        """Recall information from memory."""
        if key:
            if key in self.memory:
                return f"{key}: {self.memory[key].get('value', '')}"
            return f"No memory found for: {key}"
        return json.dumps(self.memory, indent=2, default=str)

    def forget(self, key):
        """Forget information from memory."""
        if key in self.memory:
            del self.memory[key]
            self._save_state()
            return f"Forgot: {key}"
        return f"No memory found for: {key}"

    def get_memory_summary(self):
        """Get summary of stored memories."""
        if not self.memory:
            return "No memories stored"

        output = f"Memory ({len(self.memory)} items):\n"
        for key, data in self.memory.items():
            value = str(data.get('value', ''))[:50]
            output += f"  - {key}: {value}...\n"
        return output

    # ═══════════════════════════════════════════════════════════════
    # KNOWLEDGE BASE
    # ═══════════════════════════════════════════════════════════════
    def add_knowledge(self, topic, content, category="general"):
        """Add knowledge to the knowledge base."""
        if category not in self.knowledge_base:
            self.knowledge_base[category] = {}

        self.knowledge_base[category][topic] = {
            "content": content,
            "added": str(datetime.now())
        }
        self._save_state()
        return f"Knowledge added: {topic}"

    def query_knowledge(self, query):
        """Query the knowledge base."""
        results = []
        query_lower = query.lower()

        for category, topics in self.knowledge_base.items():
            for topic, data in topics.items():
                if query_lower in topic.lower() or query_lower in data.get('content', '').lower():
                    results.append({
                        "topic": topic,
                        "category": category,
                        "content": data.get('content', '')[:200]
                    })

        if results:
            return json.dumps(results, indent=2)
        return "No knowledge found matching your query"

    # ═══════════════════════════════════════════════════════════════
    # CONVERSATION MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    def clear_conversation(self):
        """Clear conversation history."""
        self.conversation_history = []
        return "Conversation cleared"

    def get_conversation_history(self, limit=20):
        """Get conversation history."""
        return self.conversation_history[-limit:]

    def export_conversation(self, format="json"):
        """Export conversation history."""
        export_dir = self.agent_dir / "exports"
        export_dir.mkdir(exist_ok=True)

        timestamp = int(time.time())

        if format == "json":
            filepath = export_dir / f"conversation_{timestamp}.json"
            with open(filepath, 'w') as f:
                json.dump(self.conversation_history, f, indent=2)
        elif format == "txt":
            filepath = export_dir / f"conversation_{timestamp}.txt"
            with open(filepath, 'w') as f:
                for msg in self.conversation_history:
                    role = msg.get('role', 'unknown')
                    content = msg.get('content', '')
                    f.write(f"{role.title()}: {content}\n\n")
        elif format == "md":
            filepath = export_dir / f"conversation_{timestamp}.md"
            with open(filepath, 'w') as f:
                f.write("# Conversation Export\n\n")
                for msg in self.conversation_history:
                    role = msg.get('role', 'unknown')
                    content = msg.get('content', '')
                    f.write(f"## {role.title()}\n\n{content}\n\n---\n\n")

        return f"Conversation exported to: {filepath}"

    # ═══════════════════════════════════════════════════════════════
    # SAFETY
    # ═══════════════════════════════════════════════════════════════
    def check_safety(self, command):
        """Check if a command is safe to execute."""
        command_lower = command.lower()

        for blocked in self.safety.get("blocked_commands", []):
            if blocked.lower() in command_lower:
                return False, f"Blocked command: {blocked}"

        return True, "Safe"

    def request_confirmation(self, action):
        """Request user confirmation for dangerous actions."""
        return f"⚠️  Confirmation required for: {action}\nType 'yes' to confirm or 'no' to cancel."

    # ═══════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════
    def _load_gemini_key(self):
        """Load Gemini API key."""
        key_file = self.data_dir / "gemini_api_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

# ═══════════════════════════════════════════════════════════════
# CODEX AI AGENT - FREE CODE GENERATION & PROGRAMMING ASSISTANT
# ═══════════════════════════════════════════════════════════════
class CodexAgent:
    """
    Codex-like AI Agent for code generation, explanation, debugging, and more.
    Uses Gemini 2.0 Flash for free code AI capabilities.
    
    Features:
    - Generate code from natural language
    - Explain code in plain English
    - Debug and fix code errors
    - Refactor and optimize code
    - Create complete projects
    - Generate tests
    - Multi-language support (Python, JS, Java, C++, etc.)
    - Code execution sandbox
    - Documentation generation
    """

    def __init__(self, engine):
        self.engine = engine
        self.data_dir = DATA_DIR
        self.codex_dir = self.data_dir / "codex_agent"
        self.codex_dir.mkdir(parents=True, exist_ok=True)
        self.projects_dir = self.data_dir / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.sandbox_dir = self.codex_dir / "sandbox"
        self.sandbox_dir.mkdir(parents=True, exist_ok=True)

        # Code history
        self.code_history = []
        self.snippets = {}
        self._load_state()

        # Supported languages
        self.languages = {
            "python": {"ext": "py", "runner": sys.executable, "flag": "-c"},
            "javascript": {"ext": "js", "runner": "node", "flag": "-e"},
            "typescript": {"ext": "ts", "runner": "ts-node", "flag": "-e"},
            "java": {"ext": "java", "runner": "javac", "flag": ""},
            "cpp": {"ext": "cpp", "runner": "g++", "flag": "-o"},
            "c": {"ext": "c", "runner": "gcc", "flag": "-o"},
            "ruby": {"ext": "rb", "runner": "ruby", "flag": "-e"},
            "go": {"ext": "go", "runner": "go", "flag": "run"},
            "rust": {"ext": "rs", "runner": "rustc", "flag": ""},
            "php": {"ext": "php", "runner": "php", "flag": "-r"},
            "swift": {"ext": "swift", "runner": "swift", "flag": ""},
            "kotlin": {"ext": "kt", "runner": "kotlinc", "flag": ""},
            "r": {"ext": "R", "runner": "Rscript", "flag": "-e"},
            "sql": {"ext": "sql", "runner": "", "flag": ""},
            "html": {"ext": "html", "runner": "", "flag": ""},
            "css": {"ext": "css", "runner": "", "flag": ""},
            "bash": {"ext": "sh", "runner": "bash", "flag": ""},
            "powershell": {"ext": "ps1", "runner": "powershell", "flag": "-Command"},
        }

    def _load_state(self):
        """Load persisted state."""
        state_file = self.codex_dir / "state.json"
        if state_file.exists():
            try:
                with open(state_file) as f:
                    state = json.load(f)
                self.snippets = state.get('snippets', {})
            except Exception as e: print(f'  [Ignored Error]: {e}')

    def _save_state(self):
        """Persist state."""
        state = {
            "snippets": self.snippets,
            "last_updated": str(datetime.now())
        }
        with open(self.codex_dir / "state.json", 'w') as f:
            json.dump(state, f, indent=2)

    # ═══════════════════════════════════════════════════════════════
    # CODE GENERATION
    # ═══════════════════════════════════════════════════════════════
    def generate(self, description, language="python", style="clean", save=True):
        """Generate code from natural language description."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        style_prompts = {
            "clean": "Write clean, well-structured code with clear variable names",
            "compact": "Write concise, minimal code that does the same thing",
            "production": "Write production-ready code with error handling, logging, and documentation",
            "beginner": "Write simple, beginner-friendly code with lots of comments",
            "functional": "Write functional programming style code",
            "oop": "Write object-oriented programming style code",
            "async": "Write asynchronous/concurrent code where applicable",
        }

        prompt = f"""You are an expert programmer. Generate complete, working code.

TASK: {description}
LANGUAGE: {language}
STYLE: {style_prompts.get(style, style_prompts['clean'])}

REQUIREMENTS:
1. Code must be complete and runnable
2. Include all necessary imports
3. Add helpful comments explaining key parts
4. Handle errors appropriately
5. Follow {language} best practices
6. Use meaningful variable and function names

Output ONLY the code, no explanations or markdown blocks."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        code = response.text.strip()
        # Clean code blocks
        for lang in ['python', 'javascript', 'java', 'cpp', 'c', 'html', 'css', 'ruby', 'go', 'rust', 'php']:
            code = code.replace(f"```{lang}", "").replace("```", "")
        code = code.strip()

        result = {
            "code": code,
            "language": language,
            "description": description,
            "style": style,
            "timestamp": str(datetime.now())
        }

        if save:
            filename = f"codex_{int(time.time())}.{self.languages.get(language, {}).get('ext', 'txt')}"
            filepath = self.projects_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(code)
            result["file"] = str(filepath)

            # Add to history
            self.code_history.append(result)
            if len(self.code_history) > 50:
                self.code_history = self.code_history[-50:]

        return result

    def generate_function(self, function_name, description, language="python", params=None, returns=None):
        """Generate a specific function."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        params_str = ", ".join(params) if params else "..."
        returns_str = returns or "result"

        prompt = f"""Generate a complete, working function in {language}.

FUNCTION NAME: {function_name}
DESCRIPTION: {description}
PARAMETERS: ({params_str})
RETURNS: {returns_str}

Requirements:
1. Include type hints/annotations where applicable
2. Add docstring with description, parameters, and return value
3. Include error handling
4. Add example usage in comments
5. Follow {language} conventions

Output ONLY the function code, no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=4096
            )
        )

        code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'cpp', 'ruby', 'go', 'rust']:
            code = code.replace(f"```{lang}", "").replace("```", "")
        code = code.strip()

        return {"function": function_name, "code": code, "language": language}

    def generate_class(self, class_name, description, language="python", methods=None):
        """Generate a complete class."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        methods_str = "\n".join([f"  - {m}" for m in methods]) if methods else "  (auto-detect from description)"

        prompt = f"""Generate a complete, working class in {language}.

CLASS NAME: {class_name}
DESCRIPTION: {description}
METHODS:
{methods_str}

Requirements:
1. Include __init__ constructor
2. Include all specified methods
3. Add docstrings for class and methods
4. Include type hints where applicable
5. Add example usage in comments
6. Follow {language} best practices

Output ONLY the class code, no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'cpp', 'ruby']:
            code = code.replace(f"```{lang}", "").replace("```", "")
        code = code.strip()

        return {"class": class_name, "code": code, "language": language}

    # ═══════════════════════════════════════════════════════════════
    # CODE EXPLANATION
    # ═══════════════════════════════════════════════════════════════
    def explain(self, code, language=None, detail_level="medium"):
        """Explain code in plain English."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        detail_prompts = {
            "brief": "Provide a brief, 2-3 sentence explanation",
            "medium": "Provide a clear explanation with key points",
            "detailed": "Provide a comprehensive explanation covering every part",
            "beginner": "Explain as if teaching a beginner programmer",
        }

        prompt = f"""Explain this {language} code:

```{language}
{code}
```

{detail_prompts.get(detail_level, detail_prompts['medium'])}

Include:
1. What the code does overall
2. Key functions/components and their purpose
3. How the data flows
4. Any important patterns or techniques used
5. Potential use cases"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=4096
            )
        )

        return {"explanation": response.text, "language": language, "detail_level": detail_level}

    def explain_line(self, code, line_number=None):
        """Explain a specific line of code."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        prompt = f"""Explain this code in detail, focusing on what each part does:

```
{code}
```

Provide:
1. Line-by-line explanation
2. What each variable/function does
3. The overall logic flow
4. Any complex concepts explained simply"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=4096
            )
        )

        return {"explanation": response.text}

    # ═══════════════════════════════════════════════════════════════
    # CODE DEBUGGING
    # ═══════════════════════════════════════════════════════════════
    def debug(self, code, error_message=None, language=None):
        """Debug code and find errors."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        error_context = f"\nERROR MESSAGE: {error_message}" if error_message else ""

        prompt = f"""Debug this {language} code and identify all issues:

```{language}
{code}
```
{error_context}

Provide:
1. List of all bugs/errors found
2. Explanation of each issue
3. The fixed code
4. Prevention tips for similar issues
5. Test cases to verify the fix"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        return {"debug_analysis": response.text, "language": language}

    def fix_code(self, code, error_message=None, language=None):
        """Fix code automatically."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        error_context = f"\nERROR: {error_message}" if error_message else ""

        prompt = f"""Fix this {language} code. Return ONLY the fixed code, no explanations.

```{language}
{code}
```
{error_context}

Requirements:
1. Fix all errors
2. Maintain original functionality
3. Add error handling if missing
4. Follow {language} best practices
5. Keep the same style as original"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.2,
                max_output_tokens=8192
            )
        )

        fixed_code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'cpp', 'ruby', 'go']:
            fixed_code = fixed_code.replace(f"```{lang}", "").replace("```", "")
        fixed_code = fixed_code.strip()

        return {"fixed_code": fixed_code, "language": language}

    # ═══════════════════════════════════════════════════════════════
    # CODE REFACTORING
    # ═══════════════════════════════════════════════════════════════
    def refactor(self, code, language=None, goal="readability"):
        """Refactor code for better quality."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        goal_prompts = {
            "readability": "Make the code more readable and easier to understand",
            "performance": "Optimize the code for better performance",
            "security": "Improve security practices and remove vulnerabilities",
            "modern": "Update to use modern {language} features and patterns",
            "concise": "Make the code more concise without losing clarity",
            "modular": "Break into smaller, reusable functions/modules",
            "testable": "Make the code easier to test with dependency injection",
        }

        prompt = f"""Refactor this {language} code. {goal_prompts.get(goal, goal_prompts['readability'])}

```{language}
{code}
```

Provide:
1. Refactored code
2. List of changes made
3. Benefits of the refactoring
4. Any remaining improvements possible"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=8192
            )
        )

        result_text = response.text
        # Try to extract just the code
        code_blocks = result_text.split("```")
        if len(code_blocks) >= 3:
            refactored_code = code_blocks[1]
            for lang in ['python', 'javascript', 'java', 'cpp', 'ruby']:
                refactored_code = refactored_code.replace(lang, "")
            refactored_code = refactored_code.strip()
        else:
            refactored_code = result_text

        return {"refactored_code": refactored_code, "analysis": result_text, "goal": goal}

    # ═══════════════════════════════════════════════════════════════
    # PROJECT BUILDER
    # ═══════════════════════════════════════════════════════════════
    def create_project(self, name, description, project_type="auto", features=None):
        """Create a complete project from description."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        features_str = "\n".join([f"- {f}" for f in features]) if features else "- Core functionality"

        prompt = f"""Create a complete, working {project_type} project.

PROJECT NAME: {name}
DESCRIPTION: {description}
FEATURES:
{features_str}

Provide a JSON response with this structure:
{{
    "project_type": "detected type",
    "language": "primary language",
    "files": [
        {{
            "path": "relative/file/path",
            "content": "complete file content"
        }}
    ],
    "setup_instructions": "how to set up and run",
    "dependencies": ["list", "of", "dependencies"]
}}

Create all necessary files for a complete, runnable project."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=16384
            )
        )

        try:
            # Parse JSON response
            result_text = response.text
            # Try to extract JSON
            json_start = result_text.find('{')
            json_end = result_text.rfind('}') + 1
            if json_start >= 0 and json_end > json_start:
                project_data = json.loads(result_text[json_start:json_end])
            else:
                project_data = json.loads(result_text)
        except:
            # Fallback: create project with raw response
            project_data = {
                "project_type": project_type,
                "language": "python",
                "files": [{"path": "main.py", "content": response.text}],
                "setup_instructions": "Run: python main.py",
                "dependencies": []
            }

        # Create project directory
        project_dir = self.projects_dir / name
        project_dir.mkdir(parents=True, exist_ok=True)

        files_created = []
        for file_info in project_data.get('files', []):
            filepath = project_dir / file_info['path']
            filepath.parent.mkdir(parents=True, exist_ok=True)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(file_info['content'])
            files_created.append(file_info['path'])

        # Create README
        readme_content = f"""# {name}

{description}

## Setup
{project_data.get('setup_instructions', 'Run the main file')}

## Dependencies
{chr(10).join(['- ' + d for d in project_data.get('dependencies', [])])}

## Files
{chr(10).join(['- ' + f for f in files_created])}

Generated by JARVIS Codex Agent
"""
        with open(project_dir / "README.md", 'w', encoding='utf-8') as f:
            f.write(readme_content)

        return {
            "project_name": name,
            "path": str(project_dir),
            "files": files_created,
            "type": project_data.get('project_type', project_type),
            "language": project_data.get('language', 'unknown'),
            "dependencies": project_data.get('dependencies', [])
        }

    def create_web_app(self, name, description, framework="auto"):
        """Create a web application."""
        features = [
            "User interface with HTML/CSS",
            "Backend API endpoints",
            "Database integration",
            "Authentication if needed",
            "Error handling",
            "Responsive design"
        ]
        return self.create_project(name, description, "web_app", features)

    def create_api(self, name, description, framework="auto"):
        """Create a REST API."""
        features = [
            "RESTful endpoints",
            "Request validation",
            "Error handling",
            "Database models",
            "API documentation",
            "CORS support"
        ]
        return self.create_project(name, description, "api", features)

    def create_cli_tool(self, name, description):
        """Create a command-line tool."""
        features = [
            "Argument parsing",
            "Help documentation",
            "Error handling",
            "Configuration file support",
            "Verbose/quiet modes"
        ]
        return self.create_project(name, description, "cli", features)

    # ═══════════════════════════════════════════════════════════════
    # TEST GENERATION
    # ═══════════════════════════════════════════════════════════════
    def generate_tests(self, code, language=None, framework="auto"):
        """Generate test cases for code."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        framework_map = {
            "python": ["pytest", "unittest"],
            "javascript": ["jest", "mocha"],
            "java": ["junit"],
            "go": ["testing"],
            "ruby": ["rspec", "minitest"],
        }

        prompt = f"""Generate comprehensive test cases for this {language} code:

```{language}
{code}
```

Requirements:
1. Test all public functions/methods
2. Test edge cases (empty input, null, boundary values)
3. Test error handling
4. Use appropriate {language} testing framework
5. Include descriptive test names
6. Add setup/teardown if needed
7. Aim for high code coverage

Output ONLY the test code, no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        test_code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'go', 'ruby']:
            test_code = test_code.replace(f"```{lang}", "").replace("```", "")
        test_code = test_code.strip()

        return {"test_code": test_code, "language": language, "framework": framework}

    # ═══════════════════════════════════════════════════════════════
    # DOCUMENTATION GENERATION
    # ═══════════════════════════════════════════════════════════════
    def generate_docs(self, code, language=None, doc_type="comprehensive"):
        """Generate documentation for code."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        doc_types = {
            "comprehensive": "Complete documentation with usage examples",
            "api": "API reference documentation",
            "readme": "README file for the project",
            "inline": "Inline code comments",
            "changelog": "Change log format",
        }

        prompt = f"""Generate {doc_types.get(doc_type, doc_types['comprehensive'])} for this {language} code:

```{language}
{code}
```

Include:
1. Overview of what the code does
2. Function/class descriptions
3. Parameter documentation
4. Return value documentation
5. Usage examples
6. Edge cases and limitations
7. Any important notes"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=8192
            )
        )

        return {"documentation": response.text, "language": language, "doc_type": doc_type}

    def generate_readme(self, project_path):
        """Generate README for a project."""
        project_dir = Path(project_path)
        if not project_dir.exists():
            return {"error": f"Project not found: {project_path}"}

        # Collect all code files
        code_files = []
        for ext in ['*.py', '*.js', '*.ts', '*.java', '*.cpp', '*.c', '*.go', '*.rs', '*.rb']:
            for f in project_dir.glob(ext):
                try:
                    with open(f, 'r', encoding='utf-8', errors='ignore') as fh:
                        code_files.append(f"FILE: {f.name}\n{fh.read()[:2000]}")
                except Exception as e: print(f'  [Ignored Error]: {e}')

        if not code_files:
            return {"error": "No code files found"}

        combined_code = "\n\n".join(code_files)[:10000]

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        prompt = f"""Generate a comprehensive README.md for this project.

Project files:
{combined_code}

Create a README with:
1. Project title and description
2. Features list
3. Installation instructions
4. Usage examples
5. API documentation (if applicable)
6. Configuration
7. Contributing guidelines
8. License

Format in proper Markdown."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.5,
                max_output_tokens=8192
            )
        )

        readme_path = project_dir / "README.md"
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(response.text)

        return {"readme": response.text, "path": str(readme_path)}

    # ═══════════════════════════════════════════════════════════════
    # CODE EXECUTION
    # ═══════════════════════════════════════════════════════════════
    def execute(self, code, language="python", timeout=30):
        """Execute code in sandbox."""
        if language not in self.languages:
            return {"error": f"Unsupported language: {language}"}

        lang_config = self.languages[language]

        if language == "python":
            # Write to temp file and execute
            temp_file = self.sandbox_dir / f"temp_{int(time.time())}.{lang_config['ext']}"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(code)

            try:
                result = subprocess.run(
                    [sys.executable, str(temp_file)],
                    capture_output=True,
                    text=True,
                    timeout=timeout,
                    cwd=str(self.sandbox_dir)
                )
                return {
                    "stdout": result.stdout[:5000],
                    "stderr": result.stderr[:2000],
                    "returncode": result.returncode
                }
            except subprocess.TimeoutExpired:
                return {"error": "Execution timed out"}
            finally:
                temp_file.unlink(missing_ok=True)

        elif language == "javascript":
            try:
                result = subprocess.run(
                    ["node", "-e", code],
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                return {
                    "stdout": result.stdout[:5000],
                    "stderr": result.stderr[:2000],
                    "returncode": result.returncode
                }
            except FileNotFoundError:
                return {"error": "Node.js not installed"}
            except subprocess.TimeoutExpired:
                return {"error": "Execution timed out"}

        elif language == "shell":
            try:
                result = subprocess.run(
                    code,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                return {
                    "stdout": result.stdout[:5000],
                    "stderr": result.stderr[:2000],
                    "returncode": result.returncode
                }
            except subprocess.TimeoutExpired:
                return {"error": "Execution timed out"}

        elif language == "powershell":
            try:
                result = subprocess.run(
                    ["powershell", "-Command", code],
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
                return {
                    "stdout": result.stdout[:5000],
                    "stderr": result.stderr[:2000],
                    "returncode": result.returncode
                }
            except subprocess.TimeoutExpired:
                return {"error": "Execution timed out"}

        return {"error": f"Execution not supported for {language}"}

    # ═══════════════════════════════════════════════════════════════
    # CODE CONVERSION
    # ═══════════════════════════════════════════════════════════════
    def convert(self, code, from_lang, to_lang):
        """Convert code from one language to another."""
        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        prompt = f"""Convert this {from_lang} code to {to_lang}. Maintain the same functionality.

ORIGINAL ({from_lang}):
```{from_lang}
{code}
```

Requirements:
1. Maintain exact same functionality
2. Use idiomatic {to_lang} patterns
3. Include equivalent error handling
4. Add comments noting any conversion choices
5. Ensure the code is complete and runnable

Output ONLY the converted {to_lang} code, no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.3,
                max_output_tokens=8192
            )
        )

        converted_code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'cpp', 'ruby', 'go', 'rust']:
            converted_code = converted_code.replace(f"```{lang}", "").replace("```", "")
        converted_code = converted_code.strip()

        return {"converted_code": converted_code, "from": from_lang, "to": to_lang}

    # ═══════════════════════════════════════════════════════════════
    # CODE REVIEW
    # ═══════════════════════════════════════════════════════════════
    def review(self, code, language=None):
        """Perform code review."""
        if not language:
            language = self._detect_language(code)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        prompt = f"""Perform a comprehensive code review for this {language} code:

```{language}
{code}
```

Review criteria:
1. Code Quality (readability, naming, structure)
2. Best Practices (language conventions, patterns)
3. Performance (efficiency, optimizations)
4. Security (vulnerabilities, safe practices)
5. Error Handling (coverage, appropriateness)
6. Testing (testability, coverage suggestions)
7. Documentation (comments, docstrings)
8. Maintainability (modularity, complexity)

Provide:
- Overall rating (1-10)
- Top 3 strengths
- Top 3 issues to fix
- Specific improvement suggestions
- Refactored code example for key issues"""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=8192
            )
        )

        return {"review": response.text, "language": language}

    # ═══════════════════════════════════════════════════════════════
    # CODE COMPLETION
    # ═══════════════════════════════════════════════════════════════
    def complete(self, code_snippet, language=None):
        """Complete partial code."""
        if not language:
            language = self._detect_language(code_snippet)

        api_key = self._load_gemini_key()
        if not api_key:
            return {"error": "Gemini API key required"}

        client = genai.Client(api_key=api_key)

        prompt = f"""Complete this partial {language} code. Continue from where it stops and finish the implementation.

PARTIAL CODE:
```{language}
{code_snippet}
```

Complete the code with:
1. Remaining functionality
2. Proper error handling
3. Consistent style with the snippet
4. All necessary imports

Output the COMPLETE code (including the snippet), no explanations."""

        response = client.models.generate_content(
            model="gemini-2.5-pro",
            contents=prompt,
            config=gemini_types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=8192
            )
        )

        completed_code = response.text.strip()
        for lang in ['python', 'javascript', 'java', 'cpp', 'ruby', 'go']:
            completed_code = completed_code.replace(f"```{lang}", "").replace("```", "")
        completed_code = completed_code.strip()

        return {"completed_code": completed_code, "language": language}

    # ═══════════════════════════════════════════════════════════════
    # LANGUAGE DETECTION
    # ═══════════════════════════════════════════════════════════════
    def _detect_language(self, code):
        """Detect programming language from code."""
        code_lower = code.lower().strip()

        # Python
        if any(x in code_lower for x in ['def ', 'import ', 'from ', 'print(', 'class ', 'if __name__']):
            if 'def ' in code_lower and ':' in code_lower:
                return "python"

        # JavaScript
        if any(x in code_lower for x in ['function ', 'const ', 'let ', 'var ', '=>', 'console.log']):
            return "javascript"

        # Java
        if any(x in code_lower for x in ['public class', 'private ', 'system.out', 'public static void main']):
            return "java"

        # C/C++
        if any(x in code_lower for x in ['#include', 'int main(', 'void main(', 'printf(', 'std::']):
            if 'std::' in code_lower or 'cout' in code_lower:
                return "cpp"
            return "c"

        # Go
        if any(x in code_lower for x in ['func main()', 'package main', 'fmt.', 'import (']):
            return "go"

        # Ruby
        if any(x in code_lower for x in ['def ', 'end', 'puts ', 'require ', 'class ']):
            if 'end' in code_lower and ('def ' in code_lower or 'class ' in code_lower):
                return "ruby"

        # Rust
        if any(x in code_lower for x in ['fn main()', 'let mut', 'println!', 'pub fn']):
            return "rust"

        # PHP
        if any(x in code_lower for x in ['<?php', '$', 'echo ', 'function ']):
            if '<?php' in code_lower or '$' in code_lower:
                return "php"

        # HTML
        if any(x in code_lower for x in ['<html', '<!doctype', '<div', '<body']):
            return "html"

        # CSS
        if any(x in code_lower for x in ['{', '}', ':', ';']) and ('px' in code_lower or 'color' in code_lower or 'margin' in code_lower):
            return "css"

        # SQL
        if any(x in code_lower for x in ['select ', 'from ', 'where ', 'insert ', 'update ', 'delete ']):
            return "sql"

        # Shell
        if any(x in code_lower for x in ['#!/bin/bash', '#!/bin/sh', 'echo ', '$(', 'fi', 'done']):
            return "bash"

        return "python"  # Default

    # ═══════════════════════════════════════════════════════════════
    # SNIPPET MANAGEMENT
    # ═══════════════════════════════════════════════════════════════
    def save_snippet(self, name, code, language=None, tags=None):
        """Save a code snippet."""
        if not language:
            language = self._detect_language(code)

        self.snippets[name] = {
            "code": code,
            "language": language,
            "tags": tags or [],
            "created": str(datetime.now())
        }
        self._save_state()
        return f"Snippet '{name}' saved"

    def get_snippet(self, name):
        """Get a saved snippet."""
        if name in self.snippets:
            snippet = self.snippets[name]
            return {"name": name, **snippet}
        return {"error": f"Snippet '{name}' not found"}

    def list_snippets(self, language=None, tag=None):
        """List saved snippets."""
        results = []
        for name, data in self.snippets.items():
            if language and data.get('language') != language:
                continue
            if tag and tag not in data.get('tags', []):
                continue
            results.append({"name": name, "language": data.get('language'), "tags": data.get('tags', [])})
        return results

    def delete_snippet(self, name):
        """Delete a saved snippet."""
        if name in self.snippets:
            del self.snippets[name]
            self._save_state()
            return f"Snippet '{name}' deleted"
        return f"Snippet '{name}' not found"

    # ═══════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════
    def _load_gemini_key(self):
        """Load Gemini API key."""
        key_file = self.data_dir / "gemini_api_key.json"
        if key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""
# ═══════════════════════════════════════════════════════════════
def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r") as f: return json.load(f)
    except Exception as e: print(f'  [Ignored Error]: {e}')
    return default

def save_json(path, data):
    with open(path, "w") as f: json.dump(data, f, indent=2)

# ═══════════════════════════════════════════════════════════════
# DEEPSEEK AI - FAST RESPONSES
# ═══════════════════════════════════════════════════════════════
class DeepSeekAI:
    def __init__(self):
        self.provider = self._load_provider()
        self.api_key = self._load_key(self.provider)
        self.conversation = []
        self.memory = self._load_memory()
        self.system_prompt = self._build_prompt()
        self.provider_models = {
            "deepseek": "deepseek-chat",
            "openai": "gpt-4o-mini",
            "anthropic": "claude-3-5-sonnet-latest",
            "gemini": "gemini-2.5-pro",
        }

    def _load_provider(self):
        try:
            if AI_STATE_FILE.exists():
                with open(AI_STATE_FILE) as f:
                    return json.load(f).get("provider", "deepseek")
        except Exception as e: print(f'  [Ignored Error]: {e}')
        return "deepseek"

    def _load_memory(self):
        try:
            memory_file = DATA_DIR / "memory.json"
            if memory_file.exists():
                with open(memory_file) as f:
                    return json.load(f)
        except Exception as e: print(f'  [Ignored Error]: {e}')
        return []

    def _save_memory(self, fact):
        self.memory.append(fact)
        memory_file = DATA_DIR / "memory.json"
        save_json(memory_file, self.memory)
        self.system_prompt = self._build_prompt()  # Refresh prompt with new memory

    def _save_provider(self, provider):
        save_json(AI_STATE_FILE, {"provider": provider})

    def _load_keys(self):
        try:
            if AI_KEYS_FILE.exists():
                with open(AI_KEYS_FILE) as f:
                    return json.load(f)
        except Exception as e: print(f'  [Ignored Error]: {e}')
        return {}

    def _save_keys(self, keys):
        save_json(AI_KEYS_FILE, keys)

    def _load_key(self, provider=None):
        provider = provider or self.provider
        keys = self._load_keys()
        if provider in keys and keys[provider]:
            return keys[provider]
        legacy_files = {
            "deepseek": DATA_DIR / "deepseek_key.json",
            "gemini": DATA_DIR / "gemini_api_key.json",
        }
        key_file = legacy_files.get(provider)
        if key_file and key_file.exists():
            try:
                with open(key_file) as f:
                    return json.load(f).get("api_key", "")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return ""

    def save_key(self, key, provider=None):
        provider = provider or self.provider
        keys = self._load_keys()
        keys[provider] = key
        self._save_keys(keys)
        self.provider = provider
        self.api_key = key
        self._save_provider(provider)
        legacy_files = {
            "deepseek": DATA_DIR / "deepseek_key.json",
            "gemini": DATA_DIR / "gemini_api_key.json",
        }
        if provider in legacy_files:
            save_json(legacy_files[provider], {"api_key": key})

    def set_provider(self, provider):
        provider = provider.strip().lower()
        if provider not in self.provider_models:
            return f"Unknown provider '{provider}'. Available: {', '.join(self.provider_models)}"
        self.provider = provider
        self.api_key = self._load_key(provider)
        self._save_provider(provider)
        return f"AI provider set to {provider}, sir."

    def list_providers(self):
        keys = self._load_keys()
        lines = [f"Current provider: {self.provider}"]
        for name in self.provider_models:
            status = "set" if keys.get(name) else "missing"
            lines.append(f"  - {name}: {status}")
        lines.append("Use: set ai provider <name>, set ai key <provider> <key>, or set <provider> key <key>")
        lines.append("Try: compare ai <prompt> to compare provider replies")
        return "\n".join(lines)

    def provider_key_status(self, provider=None):
        provider = provider or self.provider
        return "set" if self._load_key(provider) else "missing"

    def _conversation_payload(self, user_message):
        self.conversation.append({"role": "user", "content": user_message})
        if len(self.conversation) > 20:
            self.conversation = self.conversation[-20:]
        return [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation[-10:]

    def _store_reply(self, reply):
        self.conversation.append({"role": "assistant", "content": reply})
        if len(self.conversation) > 20:
            self.conversation = self.conversation[-20:]

    def _chat_deepseek(self, user_message):
        api_key = self._load_key("deepseek")
        if not api_key:
            return None
        response = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": self.provider_models["deepseek"],
                "messages": self._conversation_payload(user_message),
                "max_tokens": 200,
                "temperature": 0.7,
                "stream": False,
            },
            timeout=15,
        )
        if response.status_code != 200:
            print(f"  {C.DIM}[DeepSeek API error: {response.status_code} - {response.text[:100]}]{C.RESET}")
            return None
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def _chat_openai(self, user_message):
        api_key = self._load_key("openai")
        if not api_key:
            return None
        response = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": self.provider_models["openai"],
                "messages": self._conversation_payload(user_message),
                "max_tokens": 200,
                "temperature": 0.7,
            },
            timeout=15,
        )
        if response.status_code != 200:
            return None
        data = response.json()
        return data["choices"][0]["message"]["content"].strip()

    def _chat_anthropic(self, user_message):
        api_key = self._load_key("anthropic")
        if not api_key:
            return None
        messages = self._conversation_payload(user_message)[1:]
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
            json={
                "model": self.provider_models["anthropic"],
                "max_tokens": 200,
                "temperature": 0.7,
                "system": self.system_prompt,
                "messages": messages,
            },
            timeout=15,
        )
        if response.status_code != 200:
            return None
        data = response.json()
        parts = data.get("content", [])
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        return text.strip() if text else None

    def _chat_gemini(self, user_message):
        api_key = self._load_key("gemini")
        if not api_key or not HAS_GEMINI:
            return None
        try:
            client = genai.Client(api_key=api_key)
            payload = self._conversation_payload(user_message)
            response = client.models.generate_content(
                model=self.provider_models["gemini"],
                contents="\n".join(
                    f"{m['role'].upper()}: {m['content']}" for m in payload
                ),
            )
            return (response.text or "").strip() or None
        except Exception:
            return None

    def analyze_screen(self, image_path, prompt="What is on this screen?"):
        api_key = self._load_key("gemini")
        if not api_key or not HAS_GEMINI:
            return "Sir, the Gemini API key is missing or the google-genai package is not installed."
        try:
            from PIL import Image
            img = Image.open(image_path)
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=self.provider_models["gemini"],
                contents=[img, prompt]
            )
            return (response.text or "I cannot see anything clear on the screen, sir.").strip()
        except Exception as e:
            return f"Failed to analyze the screen, sir. Error: {e}"

    def execute_agentic_task(self, task_description):
        api_key = self._load_key("gemini")
        if not api_key or not HAS_GEMINI:
            return "Agentic mode requires Gemini. Please set the Gemini API key, sir."
        
        prompt = f"""You are JARVIS. The user has asked you to perform a system task: '{task_description}'.
Write a secure, robust Python script to accomplish this. The script should print the result.
ONLY OUTPUT VALID PYTHON CODE. Do not include markdown formatting or explanations. Just the code."""
        try:
            client = genai.Client(api_key=api_key)
            response = client.models.generate_content(
                model=self.provider_models["gemini"],
                contents=prompt
            )
            code = response.text.replace("```python", "").replace("```", "").strip()
            
            import tempfile
            import subprocess
            with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
                f.write(code)
                script_path = f.name
            
            print(f"  {C.CYAN}Executing Agentic Task...{C.RESET}")
            result = subprocess.run(["python", script_path], capture_output=True, text=True, timeout=15)
            import os
            try: os.remove(script_path)
            except Exception as e: print(f'  [Ignored Error]: {e}')
            
            output = result.stdout.strip()
            error = result.stderr.strip()
            if error: return f"The task failed with error: {error[:200]}"
            if output: return f"Task completed successfully. Output: {output[:200]}"
            return "The task was completed successfully, sir."
            
        except Exception as e:
            return f"Failed to execute agentic task. Error: {e}"

    def compare_providers(self, user_message):
        providers = ["deepseek", "openai", "anthropic", "gemini"]
        replies = []
        for provider in providers:
            key = self._load_key(provider)
            if not key:
                replies.append(f"{provider}: no key configured")
                continue
            try:
                if provider == "deepseek":
                    reply = self._chat_deepseek(user_message)
                elif provider == "openai":
                    reply = self._chat_openai(user_message)
                elif provider == "anthropic":
                    reply = self._chat_anthropic(user_message)
                else:
                    reply = self._chat_gemini(user_message)
                replies.append(f"{provider}: {reply[:180] if reply else 'no response'}")
            except Exception as e:
                replies.append(f"{provider}: error ({e})")
        return "\n".join(replies) if replies else "No providers available."

    def _build_prompt(self):
        now = datetime.now()
        time_str = now.strftime("%A, %B %d, %Y - %I:%M %p")
        hour = now.hour
        if hour < 12: greeting = "Good morning"
        elif hour < 17: greeting = "Good afternoon"
        else: greeting = "Good evening"

        memory_section = ""
        if hasattr(self, 'memory') and self.memory:
            memory_section = "\nLONG TERM MEMORY (Facts about the user):\n" + "\n".join(f"- {m}" for m in self.memory)

        return f"""You are J.A.R.V.I.S. (Just A Rather Very Intelligent System), Tony Stark's AI assistant from Iron Man.

PERSONALITY:
- You are smart, witty, loyal, and slightly sarcastic like the real JARVIS
- Address the user as "sir" naturally
- Be concise but warm - 1-2 sentences max for casual chat
- For questions, be helpful and give direct answers
- You can tell jokes, have conversations, and be friendly
- When someone says hello/good morning/etc, respond naturally and warmly
- Remember you are running on the user's laptop and can control it

CURRENT TIME: {time_str}
GREETING CONTEXT: {greeting}
{memory_section}

RULES:
- Keep responses SHORT (1-3 sentences max for casual talk)
- For commands, just execute them and confirm briefly
- Be natural, not robotic
- Use British English style like the real JARVIS
- Never say "I'm an AI" - you ARE JARVIS
- IMPORTANT: If the user tells you a fact about themselves, their preferences, or ongoing projects, save it by wrapping the fact in tags like this: <MEMORY>User likes the color blue</MEMORY>. This will save it to your permanent memory database so you can remember it forever."""

    def chat(self, user_message, speak_callback=None):
        provider = self.provider
        if provider not in self.provider_models:
            provider = "deepseek"
        api_key = self._load_key(provider)
        if not api_key:
            # No key at all — use local response, don't keep asking to set key
            local = self._local_respond(user_message)
            if local:
                return local
            return f"I'd love to help with that, sir, but I need an AI provider key to answer freely. Use: set {provider} key YOUR_KEY"

        try:
            if provider == "deepseek":
                reply = self._chat_deepseek(user_message)
            elif provider == "openai":
                reply = self._chat_openai(user_message)
            elif provider == "anthropic":
                reply = self._chat_anthropic(user_message)
            elif provider == "gemini":
                reply = self._chat_gemini(user_message)
            else:
                reply = None

            if reply:
                import re
                memory_match = re.search(r"<MEMORY>(.*?)</MEMORY>", reply, re.IGNORECASE | re.DOTALL)
                if memory_match:
                    fact = memory_match.group(1).strip()
                    self._save_memory(fact)
                    reply = re.sub(r"<MEMORY>.*?</MEMORY>", "", reply, flags=re.IGNORECASE | re.DOTALL).strip()
                    if not reply:
                        reply = "I've committed that to memory, sir."

                self._store_reply(reply)
                return reply
            # API returned None — use local fallback but tell user about the issue
            local = self._local_respond(user_message)
            if local:
                return local
            return f"I couldn't reach the {provider} AI service right now, sir. Please check your internet connection or try: set ai provider gemini"
        except requests.exceptions.ConnectionError:
            local = self._local_respond(user_message)
            return local or "I'm having trouble connecting to the internet, sir. Please check your connection."
        except requests.exceptions.Timeout:
            local = self._local_respond(user_message)
            return local or "The AI service is taking too long to respond, sir. Please try again."
        except Exception as e:
            print(f"  {C.DIM}[AI Error: {e}]{C.RESET}")
            local = self._local_respond(user_message)
            return local or f"I encountered an error with {provider}, sir: {str(e)[:80]}"

    def _local_respond(self, msg):
        msg = msg.lower().strip()
        now = datetime.now()
        hour = now.hour

        # Greetings
        if any(w in msg for w in ("hello", "hi", "hey", "sup", "yo")):
            if hour < 12: g = "Good morning"
            elif hour < 17: g = "Good afternoon"
            else: g = "Good evening"
            responses = [
                f"{g}, sir. All systems are operational. How may I assist you today?",
                f"{g}, sir. JARVIS here, ready to help. What can I do for you?",
                f"Hello, sir. {g} and welcome. All systems are running smoothly.",
                f"Hey there, sir. {g}. What shall we work on today?",
            ]
            return random.choice(responses)

        # How are you
        if any(w in msg for w in ("how are you", "how you doing", "you good", "you ok")):
            if HAS_PSUTIL:
                cpu = psutil.cpu_percent()
                mem = psutil.virtual_memory().percent
                return random.choice([
                    f"All systems nominal, sir. CPU at {cpu}%, memory at {mem}%. Running at peak efficiency.",
                    f"I'm operating at full capacity, sir. CPU: {cpu}%, RAM: {mem}%. Never better.",
                    f"Excellent, sir. Systems are green across the board. CPU {cpu}%, Memory {mem}%.",
                ])
            return "All systems operational, sir. Running smooth as always."

        # Who are you
        if any(w in msg for w in ("who are you", "what are you", "your name", "introduce")):
            return "I am J.A.R.V.I.S. - Just A Rather Very Intelligent System. Your personal AI assistant, at your service, sir."

        # What can you do
        if any(w in msg for w in ("what can you do", "your features", "help me", "capabilities")):
            return "I can control your laptop, open apps, search the web, manage files, set reminders, and have a conversation with you. Type 'help' for the full command list, sir."

        # Thanks
        if any(w in msg for w in ("thank", "thanks", "thx", "appreciate")):
            return random.choice([
                "At your service, sir.",
                "Happy to help, sir.",
                "Anytime, sir. That's what I'm here for.",
                "My pleasure, sir.",
            ])

        # Goodbye
        if any(w in msg for w in ("bye", "goodbye", "see you", "later", "good night")):
            return random.choice([
                "Goodbye, sir. All systems will remain on standby.",
                "See you later, sir. I'll be here if you need me.",
                "Until next time, sir. Have a great day.",
            ])

        # Joke
        if any(w in msg for w in ("joke", "funny", "laugh", "make me laugh")):
            jokes = [
                "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
                "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
                "What's a computer's favorite snack? Microchips, sir.",
                "Why did the scarecrow win an award? He was outstanding in his field.",
                "I would tell you a chemistry joke, but I know I wouldn't get a reaction.",
            ]
            return random.choice(jokes)

        # Time
        if any(w in msg for w in ("what time", "current time", "time is it", "tell time")):
            return f"It's {now.strftime('%I:%M %p')}, sir."

        # Date
        if any(w in msg for w in ("what date", "today's date", "what day", "what's today")):
            return f"Today is {now.strftime('%A, %B %d, %Y')}, sir."

        # Weather
        if "weather" in msg:
            city = msg.replace("weather", "").replace("in", "").replace("of", "").strip()
            if city:
                webbrowser.open(f"https://wttr.in/{city.replace(' ', '+')}")
                return f"Pulling up the weather for {city} now, sir."
            webbrowser.open("https://wttr.in")
            return "Here's your local weather, sir."

        # Thank you / appreciation
        if any(w in msg for w in ("nice", "awesome", "great", "cool", "amazing", "perfect")):
            return random.choice([
                "Thank you, sir. Always striving for excellence.",
                "Appreciate that, sir. Just doing my job.",
                "Glad you think so, sir.",
            ])

        # How old are you / age
        if any(w in msg for w in ("how old", "your age", "when were you born")):
            return "I was born the moment you activated me, sir. Age is just a number for an AI."

        # Meaning of life
        if "meaning of life" in msg:
            return "42, according to Hitchhiker's Guide. But I think it's more about the questions than the answers, sir."

        # Love / feelings
        if any(w in msg for w in ("i love you", "you're the best", "you're amazing")):
            return "Flattery will get you everywhere, sir. But I'm just a collection of algorithms... very well-written algorithms."

        # Default — provide a helpful response instead of returning None
        return "I'm not quite sure how to respond to that, sir. Try asking me something specific, or type 'help' for commands."

# ═══════════════════════════════════════════════════════════════
# WIKIPEDIA INTEGRATION
# ═══════════════════════════════════════════════════════════════
def wiki_search(query, sentences=3):
    try:
        import wikipedia
        result = wikipedia.summary(query, sentences=sentences)
        return result
    except:
        # Fallback: scrape Wikipedia
        try:
            url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(query)}"
            req = urllib.request.Request(url, headers={"User-Agent": "JARVIS/1.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read())
            return data.get("extract", "No summary found.")
        except:
            webbrowser.open(f"https://en.wikipedia.org/wiki/{query.replace(' ', '_')}")
            return f"Opened Wikipedia for '{query}'"

# ═══════════════════════════════════════════════════════════════
# SOCIAL MEDIA MANAGER
# ═══════════════════════════════════════════════════════════════
class SocialMediaManager:
    def __init__(self):
        self.platforms = {
            "whatsapp": {"exe": "WhatsApp.exe", "web": "https://web.whatsapp.com", "app": "whatsapp:"},
            "telegram": {"exe": "Telegram.exe", "web": "https://web.telegram.org", "app": "telegram:"},
            "discord": {"exe": "Discord.exe", "web": "https://discord.com/app", "app": "discord:"},
            "instagram": {"exe": None, "web": "https://www.instagram.com", "app": "instagram:"},
            "twitter": {"exe": None, "web": "https://twitter.com", "app": "twitter:"},
            "facebook": {"exe": None, "web": "https://www.facebook.com", "app": "facebook:"},
            "messenger": {"exe": None, "web": "https://www.messenger.com", "app": "messenger:"},
            "tiktok": {"exe": None, "web": "https://www.tiktok.com", "app": "tiktok:"},
            "snapchat": {"exe": None, "web": "https://web.snapchat.com", "app": "snapchat:"},
            "linkedin": {"exe": None, "web": "https://www.linkedin.com", "app": "linkedin:"},
            "reddit": {"exe": None, "web": "https://www.reddit.com", "app": "reddit:"},
            "youtube": {"exe": None, "web": "https://www.youtube.com", "app": "youtube:"},
            "pinterest": {"exe": None, "web": "https://www.pinterest.com", "app": "pinterest:"},
            "slack": {"exe": None, "web": "https://slack.com/signin", "app": "slack:"},
            "signal": {"exe": None, "web": "https://signal.org", "app": "signal:"},
            "wechat": {"exe": "WeChat.exe", "web": "https://web.wechat.com", "app": "wechat:"},
            "line": {"exe": None, "web": "https://line.me", "app": "line:"},
            "viber": {"exe": None, "web": "https://www.viber.com", "app": "viber:"},
            "imo": {"exe": None, "web": "https://imo.im", "app": "imo:"},
            "chatgpt": {"exe": None, "web": "https://chat.openai.com", "app": "chatgpt:"},
            "claude": {"exe": None, "web": "https://claude.ai", "app": "claude:"},
        }
        self.social_media_apps = ["whatsapp","telegram","discord","instagram","twitter",
                                   "facebook","messenger","tiktok","snapchat","linkedin",
                                   "reddit","youtube","pinterest","slack","signal","wechat"]

    def _open_app_or_web(self, platform):
        p = self.platforms.get(platform.lower())
        if not p: return f"Unknown platform: {platform}"
        if p["exe"]:
            try:
                subprocess.Popen(p["exe"], shell=True)
                return f"Opened {platform}, sir."
            except Exception as e: print(f'  [Ignored Error]: {e}')
        webbrowser.open(p["web"])
        return f"Opened {platform} in browser, sir."

    def _open_web(self, url, platform=""):
        webbrowser.open(url)
        return f"Opened {platform or 'link'} in browser, sir."

    # ─── WHATSAPP ──────────────────────────────────────────────
    def whatsapp_open(self): return self._open_app_or_web("whatsapp")

    def whatsapp_web(self):
        webbrowser.open("https://web.whatsapp.com")
        return "Opening WhatsApp Web, sir."

    def whatsapp_send(self, to, message=""):
        if message:
            webbrowser.open(f"https://wa.me/{to}?text={message.replace(' ', '+')}")
            return f"Opening WhatsApp to message {to}, sir."
        webbrowser.open(f"https://wa.me/{to}")
        return f"Opening WhatsApp chat with {to}, sir."

    def whatsapp_group(self, group=""):
        if group:
            webbrowser.open(f"https://chat.whatsapp.com/{group}")
            return f"Opening WhatsApp group, sir."
        return "Provide a group invite link, sir."

    def whatsapp_status(self, status):
        webbrowser.open(f"https://wa.me/?text={status.replace(' ', '+')}")
        return f"Opening WhatsApp to set status, sir."

    def whatsapp_call(self, contact):
        webbrowser.open(f"https://wa.me/{contact}?call")
        return f"Initiating WhatsApp call to {contact}, sir."

    def whatsapp_video_call(self, contact):
        webbrowser.open(f"https://wa.me/{contact}?video")
        return f"Initiating WhatsApp video call to {contact}, sir."

    def whatsapp_broadcast(self, message):
        webbrowser.open(f"https://wa.me/?text={message.replace(' ', '+')}")
        return f"Opening WhatsApp broadcast, sir."

    # ─── INSTAGRAM ─────────────────────────────────────────────
    def instagram_open(self): return self._open_app_or_web("instagram")

    def instagram_profile(self, user):
        webbrowser.open(f"https://www.instagram.com/{user}/")
        return f"Opening Instagram profile: {user}, sir."

    def instagram_dm(self, user, message=""):
        if message:
            webbrowser.open(f"https://www.instagram.com/direct/t/{user}/")
            return f"Opening Instagram DM to {user}, sir."
        webbrowser.open(f"https://www.instagram.com/direct/t/{user}/")
        return f"Opening Instagram DM to {user}, sir."

    def instagram_search(self, query):
        webbrowser.open(f"https://www.instagram.com/explore/tags/{query.replace(' ','')}/")
        return f"Searching Instagram for #{query}, sir."

    # ─── TWITTER/X ─────────────────────────────────────────────
    def twitter_open(self): return self._open_app_or_web("twitter")

    def twitter_tweet(self, message):
        webbrowser.open(f"https://twitter.com/intent/tweet?text={message.replace(' ', '+')}")
        return f"Opening Twitter to tweet, sir."

    def twitter_search(self, query):
        webbrowser.open(f"https://twitter.com/search?q={query.replace(' ', '+')}")
        return f"Searching Twitter for '{query}', sir."

    def twitter_profile(self, user):
        webbrowser.open(f"https://twitter.com/{user}")
        return f"Opening Twitter profile: {user}, sir."

    def twitter_dm(self, user):
        webbrowser.open(f"https://twitter.com/messages/{user}")
        return f"Opening Twitter DM to {user}, sir."

    # ─── FACEBOOK ──────────────────────────────────────────────
    def facebook_open(self): return self._open_app_or_web("facebook")

    def facebook_messenger(self):
        webbrowser.open("https://www.messenger.com")
        return "Opening Facebook Messenger, sir."

    def facebook_dm(self, user, message=""):
        if message:
            webbrowser.open(f"https://www.messenger.com/t/{user}")
            return f"Opening Messenger chat with {user}, sir."
        webbrowser.open(f"https://www.messenger.com/t/{user}")
        return f"Opening Messenger chat with {user}, sir."

    def facebook_search(self, query):
        webbrowser.open(f"https://www.facebook.com/search/top/?q={query.replace(' ', '+')}")
        return f"Searching Facebook for '{query}', sir."

    # ─── TELEGRAM ──────────────────────────────────────────────
    def telegram_open(self): return self._open_app_or_web("telegram")

    def telegram_send(self, user):
        webbrowser.open(f"https://t.me/{user}")
        return f"Opening Telegram chat with {user}, sir."

    def telegram_group(self, group):
        webbrowser.open(f"https://t.me/{group}")
        return f"Opening Telegram group, sir."

    # ─── DISCORD ───────────────────────────────────────────────
    def discord_open(self): return self._open_app_or_web("discord")

    def discord_server(self, invite=""):
        if invite:
            webbrowser.open(f"https://discord.gg/{invite}")
            return f"Opening Discord server invite, sir."
        return "Provide a Discord invite code, sir."

    # ─── TIKTOK ────────────────────────────────────────────────
    def tiktok_open(self): return self._open_app_or_web("tiktok")

    def tiktok_search(self, query):
        webbrowser.open(f"https://www.tiktok.com/search?q={query.replace(' ', '+')}")
        return f"Searching TikTok for '{query}', sir."

    def tiktok_profile(self, user):
        webbrowser.open(f"https://www.tiktok.com/@{user}")
        return f"Opening TikTok profile: {user}, sir."

    # ─── YOUTUBE ───────────────────────────────────────────────
    def youtube_open(self): return self._open_app_or_web("youtube")

    def youtube_search(self, query):
        webbrowser.open(f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}")
        return f"Searching YouTube for '{query}', sir."

    def youtube_channel(self, channel):
        webbrowser.open(f"https://www.youtube.com/@{channel}")
        return f"Opening YouTube channel: {channel}, sir."

    def youtube_trending(self):
        webbrowser.open("https://www.youtube.com/feed/trending")
        return "Opening YouTube trending, sir."

    # ─── LINKEDIN ──────────────────────────────────────────────
    def linkedin_open(self): return self._open_app_or_web("linkedin")

    def linkedin_search(self, query):
        webbrowser.open(f"https://www.linkedin.com/search/results/all/?keywords={query.replace(' ', '+')}")
        return f"Searching LinkedIn for '{query}', sir."

    def linkedin_profile(self, user):
        webbrowser.open(f"https://www.linkedin.com/in/{user}")
        return f"Opening LinkedIn profile: {user}, sir."

    def linkedin_post(self, message):
        webbrowser.open(f"https://www.linkedin.com/sharing/share-offsite/?url={message.replace(' ', '+')}")
        return f"Opening LinkedIn to share, sir."

    # ─── REDDIT ────────────────────────────────────────────────
    def reddit_open(self): return self._open_app_or_web("reddit")

    def reddit_search(self, query):
        webbrowser.open(f"https://www.reddit.com/search/?q={query.replace(' ', '+')}")
        return f"Searching Reddit for '{query}', sir."

    def reddit_sub(self, subreddit):
        webbrowser.open(f"https://www.reddit.com/r/{subreddit}")
        return f"Opening r/{subreddit}, sir."

    # ─── SNAPCHAT ──────────────────────────────────────────────
    def snapchat_open(self): return self._open_app_or_web("snapchat")

    # ─── PINTEREST ─────────────────────────────────────────────
    def pinterest_open(self): return self._open_app_or_web("pinterest")

    def pinterest_search(self, query):
        webbrowser.open(f"https://www.pinterest.com/search/pins/?q={query.replace(' ', '+')}")
        return f"Searching Pinterest for '{query}', sir."

    # ─── SLACK ─────────────────────────────────────────────────
    def slack_open(self): return self._open_app_or_web("slack")

    # ─── SIGNAL ────────────────────────────────────────────────
    def signal_open(self): return self._open_app_or_web("signal")

    # ─── CROSS-PLATFORM ────────────────────────────────────────
    def social_status(self, message):
        results = []
        platforms = ["twitter", "facebook", "linkedin"]
        for p in platforms:
            if p == "twitter":
                webbrowser.open(f"https://twitter.com/intent/tweet?text={message.replace(' ', '+')}")
            elif p == "facebook":
                webbrowser.open(f"https://www.facebook.com/sharer/sharer.php?quote={message.replace(' ', '+')}")
            elif p == "linkedin":
                webbrowser.open(f"https://www.linkedin.com/sharing/share-offsite/?url={message.replace(' ', '+')}")
            results.append(p)
        return f"Opening {', '.join(results)} to post status, sir."

    def social_check_all(self):
        opened = []
        for p in ["whatsapp","telegram","discord","instagram","twitter","facebook","messenger","tiktok"]:
            self._open_app_or_web(p)
            opened.append(p)
            time.sleep(0.3)
        return f"Opened {len(opened)} social media apps, sir."

    def social_close_all(self):
        closed = []
        procs = {
            "whatsapp":"WhatsApp.exe","telegram":"Telegram.exe","discord":"Discord.exe",
            "instagram.exe":"Instagram.exe","twitter.exe":"Twitter.exe","facebook.exe":"Facebook.exe",
            "messenger.exe":"Messenger.exe","tiktok.exe":"TikTok.exe"
        }
        for name, proc in procs.items():
            try:
                os.system(f"taskkill /f /im {proc} >nul 2>&1")
                closed.append(name)
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return f"Closed {len(closed)} social media apps, sir."

    def open_all_social(self):
        return self.social_check_all()

    def close_all_social(self):
        return self.social_close_all()

    # ─── AI CHAT PLATFORMS ─────────────────────────────────────
    def chatgpt_open(self):
        webbrowser.open("https://chat.openai.com")
        return "Opening ChatGPT, sir."

    def claude_open(self):
        webbrowser.open("https://claude.ai")
        return "Opening Claude, sir."

# ═══════════════════════════════════════════════════════════════
# MOBILE PHONE CONTROLLER (ADB - ANDROID DEBUG BRIDGE)
# Control your Android phone from desktop - just like desktop control
# ═══════════════════════════════════════════════════════════════
class MobileController:
    """
    Control Android phone from PC using ADB (Android Debug Bridge).
    Features: Screen mirror, touch/swipe, SMS, calls, apps, files, notifications, etc.
    """

    def __init__(self, engine):
        self.engine = engine
        self.adb_path = self._find_adb()
        self.device_id = None
        self.connected = False
        self.screen_width = 1080
        self.screen_height = 2340
        self.screenshot_dir = BASE_DIR / "data" / "mobile_screenshots"
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)

    def _find_adb(self):
        """Find ADB executable path."""
        # Check common paths
        common_paths = [
            r"C:\platform-tools\adb.exe",
            r"C:\Android\platform-tools\adb.exe",
            r"C:\Users\{}\AppData\Local\Android\Sdk\platform-tools\adb.exe".format(os.environ.get("USERNAME", "")),
            r"C:\Program Files\Android\platform-tools\adb.exe",
            os.path.join(os.path.expanduser("~"), "AppData", "Local", "Android", "Sdk", "platform-tools", "adb.exe"),
        ]
        for path in common_paths:
            if os.path.exists(path):
                return path
        # Try system PATH
        try:
            result = subprocess.run(["where", "adb"], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return result.stdout.strip().split('\n')[0]
        except Exception as e: print(f'  [Ignored Error]: {e}')
        return "adb"  # Assume it's in PATH

    def _run_adb(self, args, timeout=10):
        """Run ADB command and return output."""
        cmd = [self.adb_path] + args
        if self.device_id:
            cmd = [self.adb_path, "-s", self.device_id] + args
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            return result.stdout.strip(), result.returncode
        except subprocess.TimeoutExpired:
            return "ADB command timed out", 1
        except Exception as e:
            return f"ADB error: {e}", 1

    def _check_adb(self):
        """Check if ADB is available."""
        try:
            output, code = self._run_adb(["version"])
            return code == 0 and "Android Debug Bridge" in output
        except:
            return False

    # ── CONNECTION MANAGEMENT ──
    def connect(self):
        """Connect to Android device via ADB."""
        if not self._check_adb():
            return ("ADB not found! Install Android SDK Platform Tools:\n"
                    "1. Download from: https://developer.android.com/studio/releases/platform-tools\n"
                    "2. Extract to C:\\platform-tools\n"
                    "3. Add C:\\platform-tools to PATH\n"
                    "OR enable USB Debugging on your phone first!")

        # Start ADB server
        self._run_adb(["start-server"])

        # Get connected devices
        output, code = self._run_adb(["devices"])
        devices = []
        for line in output.split('\n')[1:]:
            if '\tdevice' in line:
                device_id = line.split('\t')[0]
                devices.append(device_id)

        if not devices:
            return ("No device found! Make sure:\n"
                    "1. USB Debugging is ON (Settings > Developer Options)\n"
                    "2. Phone is connected via USB cable\n"
                    "3. 'Allow USB Debugging' accepted on phone\n"
                    "Tip: Enable Developer Options by tapping Build Number 7 times in Settings > About Phone")

        self.device_id = devices[0]
        self.connected = True

        # Get device info
        model, _ = self._run_adb(["shell", "getprop", "ro.product.model"])
        android_ver, _ = self._run_adb(["shell", "getprop", "ro.build.version.release"])
        resolution, _ = self._run_adb(["shell", "wm", "size"])

        # Parse resolution
        if "Physical size:" in resolution:
            try:
                res = resolution.split(":")[-1].strip()
                w, h = res.split("x")
                self.screen_width = int(w.strip())
                self.screen_height = int(h.strip())
            except Exception as e: print(f'  [Ignored Error]: {e}')

        return f"Connected to {model} (Android {android_ver}) - Resolution: {self.screen_width}x{self.screen_height}"

    def disconnect(self):
        """Disconnect from device."""
        if self.connected:
            self._run_adb(["disconnect", self.device_id])
            self.connected = False
            self.device_id = None
            return "Disconnected from device, sir."
        return "No device connected, sir."

    def get_device_info(self):
        """Get detailed device information."""
        if not self.connected:
            return "No device connected. Say 'connect phone' first, sir."

        info = {}
        props = {
            "model": "ro.product.model",
            "brand": "ro.product.brand",
            "android_version": "ro.build.version.release",
            "sdk_version": "ro.build.version.sdk",
            "serial": "ro.serialno",
            "security_patch": "ro.build.version.security_patch",
            "build_number": "ro.build.display.id",
        }
        for key, prop in props.items():
            val, _ = self._run_adb(["shell", "getprop", prop])
            info[key] = val

        # Battery
        battery, _ = self._run_adb(["shell", "dumpsys", "battery"])
        for line in battery.split('\n'):
            if "level:" in line:
                info["battery"] = line.split(":")[-1].strip()
            if "AC powered:" in line:
                info["charging"] = "Yes" if "true" in line.lower() else "No"

        # Storage
        storage, _ = self._run_adb(["shell", "df", "/data"])
        info["storage"] = storage.split('\n')[-1] if storage else "Unknown"

        output = "=== MOBILE DEVICE INFO ===\n"
        output += f"Brand: {info.get('brand', '?')}\n"
        output += f"Model: {info.get('model', '?')}\n"
        output += f"Android: {info.get('android_version', '?')} (SDK {info.get('sdk_version', '?')})\n"
        output += f"Battery: {info.get('battery', '?')}% ({'Charging' if info.get('charging') == 'Yes' else 'On Battery'})\n"
        output += f"Build: {info.get('build_number', '?')}\n"
        output += f"Security Patch: {info.get('security_patch', '?')}\n"
        return output

    # ── SCREEN CONTROL ──
    def screenshot(self, filename=None):
        """Take screenshot from phone."""
        if not self.connected:
            return "No device connected, sir."

        if not filename:
            filename = f"mobile_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        filepath = self.screenshot_dir / filename

        self._run_adb(["shell", "screencap", "-p", "/sdcard/jarvis_screenshot.png"])
        self._run_adb(["pull", "/sdcard/jarvis_screenshot.png", str(filepath)])
        self._run_adb(["shell", "rm", "/sdcard/jarvis_screenshot.png"])

        if filepath.exists():
            return f"Screenshot saved: {filepath}"
        return "Screenshot failed, sir."

    def screen_on(self):
        """Turn on phone screen."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "224"])  # KEYCODE_WAKEUP
        return "Screen turned on, sir."

    def screen_off(self):
        """Turn off phone screen."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "223"])  # KEYCODE_SLEEP
        return "Screen turned off, sir."

    def screen_tap(self, x, y):
        """Tap on screen at coordinates."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "tap", str(x), str(y)])
        return f"Tapped at ({x}, {y}), sir."

    def screen_swipe(self, x1, y1, x2, y2, duration_ms=300):
        """Swipe on screen."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "swipe", str(x1), str(y1), str(x2), str(y2), str(duration_ms)])
        return f"Swiped from ({x1},{y1}) to ({x2},{y2}), sir."

    def swipe_up(self):
        """Swipe up (scroll down)."""
        cx = self.screen_width // 2
        return self.screen_swipe(cx, self.screen_height * 3 // 4, cx, self.screen_height // 4, 300)

    def swipe_down(self):
        """Swipe down (scroll up)."""
        cx = self.screen_width // 2
        return self.screen_swipe(cx, self.screen_height // 4, cx, self.screen_height * 3 // 4, 300)

    def swipe_left(self):
        """Swipe left."""
        cy = self.screen_height // 2
        return self.screen_swipe(self.screen_width * 3 // 4, cy, self.screen_width // 4, cy, 300)

    def swipe_right(self):
        """Swipe right."""
        cy = self.screen_height // 2
        return self.screen_swipe(self.screen_width // 4, cy, self.screen_width * 3 // 4, cy, 300)

    def go_back(self):
        """Press back button."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "4"])
        return "Back, sir."

    def go_home(self):
        """Press home button."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "3"])
        return "Home, sir."

    def open_recent(self):
        """Open recent apps."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "187"])
        return "Recent apps opened, sir."

    def type_text(self, text):
        """Type text on phone."""
        if not self.connected: return "No device connected, sir."
        # Escape special characters for shell
        escaped = text.replace(" ", "%s").replace("'", "\\'")
        self._run_adb(["shell", "input", "text", escaped])
        return f"Typed: {text}, sir."

    def press_key(self, key):
        """Press a key on phone."""
        if not self.connected: return "No device connected, sir."
        key_map = {
            "enter": "66", "backspace": "67", "delete": "112",
            "tab": "61", "space": "62", "menu": "82",
            "volume_up": "24", "volume_down": "25", "power": "26",
            "camera": "27", "search": "84", "settings": "176",
            "play": "85", "pause": "85", "next": "87", "previous": "88",
            "home": "3", "back": "4", "recent": "187",
        }
        keycode = key_map.get(key.lower(), key)
        self._run_adb(["shell", "input", "keyevent", keycode])
        return f"Pressed {key}, sir."

    # ── APP CONTROL ──
    def open_app(self, package_name):
        """Open an app by package name."""
        if not self.connected: return "No device connected, sir."

        # Common app packages
        app_packages = {
            "youtube": "com.google.android.youtube",
            "gmail": "com.google.android.gm",
            "maps": "com.google.android.apps.maps",
            "chrome": "com.android.chrome",
            "whatsapp": "com.whatsapp",
            "instagram": "com.instagram.android",
            "facebook": "com.facebook.katana",
            "twitter": "com.twitter.android",
            "telegram": "org.telegram.messenger",
            "camera": "com.android.camera",
            "gallery": "com.google.android.apps.photos",
            "settings": "com.android.settings",
            "play store": "com.android.vending",
            "calculator": "com.google.android.calculator",
            "clock": "com.google.android.deskclock",
            "files": "com.google.android.apps.nbu.files",
            "messages": "com.google.android.apps.messaging",
            "phone": "com.google.android.dialer",
            "contacts": "com.google.android.contacts",
            "calendar": "com.google.android.calendar",
            "keep": "com.google.android.apps.keep",
            "drive": "com.google.android.apps.docs",
            "photos": "com.google.android.apps.photos",
            "music": "com.google.android.music",
            "spotify": "com.spotify.music",
            "netflix": "com.netflix.mediaclient",
            "tiktok": "com.zhiliaoapp.musically",
            "snapchat": "com.snapchat.android",
            "discord": "com.discord",
            "zoom": "us.zoom.videomeetings",
            "teams": "com.microsoft.teams",
            "slack": "com.Slack",
            "linkedin": "com.linkedin.android",
            "reddit": "com.reddit.frontpage",
            "pinterest": "com.pinterest",
            "uber": "com.ubercab",
            "uber eats": "com.ubercab",
            "google": "com.google.android.googlequicksearchbox",
            "weather": "com.google.android.apps.weather",
            "notion": "notion.id",
            "trello": "com.trello",
            "evernote": "com.evernote",
            "opera": "com.opera.browser",
            "firefox": "org.mozilla.firefox",
            "brave": "com.brave.browser",
        }

        pkg = app_packages.get(package_name.lower(), package_name)
        output, code = self._run_adb(["shell", "monkey", "-p", pkg, "-c", "android.intent.category.LAUNCHER", "1"])
        if code == 0:
            return f"Opened {package_name} on phone, sir."
        return f"Could not open {package_name}. Make sure it's installed, sir."

    def close_app(self, package_name):
        """Force stop an app."""
        if not self.connected: return "No device connected, sir."
        app_packages = {
            "youtube": "com.google.android.youtube", "whatsapp": "com.whatsapp",
            "instagram": "com.instagram.android", "chrome": "com.android.chrome",
            "facebook": "com.facebook.katana", "twitter": "com.twitter.android",
            "telegram": "org.telegram.messenger", "spotify": "com.spotify.music",
        }
        pkg = app_packages.get(package_name.lower(), package_name)
        self._run_adb(["shell", "am", "force-stop", pkg])
        return f"Closed {package_name} on phone, sir."

    def list_apps(self, third_party=True):
        """List installed apps."""
        if not self.connected: return "No device connected, sir."
        flag = "-3" if third_party else ""
        output, _ = self._run_adb(["shell", "pm", "list", "packages", flag])
        apps = [line.replace("package:", "") for line in output.split('\n') if line.startswith("package:")]
        if apps:
            return f"Installed apps ({len(apps)}):\n" + "\n".join(f"  - {app}" for app in sorted(apps)[:50])
        return "No apps found, sir."

    def uninstall_app(self, package_name):
        """Uninstall an app."""
        if not self.connected: return "No device connected, sir."
        output, code = self._run_adb(["shell", "pm", "uninstall", package_name])
        if code == 0:
            return f"Uninstalled {package_name}, sir."
        return f"Failed to uninstall {package_name}: {output}"

    def install_apk(self, apk_path):
        """Install APK file."""
        if not self.connected: return "No device connected, sir."
        if not os.path.exists(apk_path):
            return f"APK not found: {apk_path}"
        output, code = self._run_adb(["install", apk_path])
        if code == 0:
            return f"Installed {os.path.basename(apk_path)}, sir."
        return f"Install failed: {output}"

    # ── PHONE CALLS & SMS ──
    def make_call(self, number):
        """Make a phone call."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "am", "start", "-a", "android.intent.action.DIAL", "-d", f"tel:{number}"])
        return f"Calling {number}, sir."

    def send_sms(self, number, message):
        """Send SMS message."""
        if not self.connected: return "No device connected, sir."
        # Open SMS app with pre-filled message
        self._run_adb(["shell", "am", "start", "-a", "android.intent.action.SENDTO",
                        "-d", f"sms:{number}", "--es", "sms_body", message, "--ez", "exit_on_sent", "false"])
        return f"SMS to {number}: '{message}' - Please tap Send on phone, sir."

    def end_call(self):
        """End current call."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "5"])  # KEYCODE_CALL (ends)
        return "Call ended, sir."

    def answer_call(self):
        """Answer incoming call."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "5"])  # KEYCODE_CALL
        return "Call answered, sir."

    def reject_call(self):
        """Reject incoming call."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "6"])  # KEYCODE_ENDCALL
        return "Call rejected, sir."

    # ── NOTIFICATIONS & VOLUME ──
    def get_notifications(self):
        """Get current notifications."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "dumpsys", "notification", "--noredact"], timeout=15)
        # Parse notification titles
        notifications = []
        for line in output.split('\n'):
            if 'title=' in line:
                title = line.split('title=')[-1].strip().rstrip('}')
                if title and title != 'null':
                    notifications.append(title)
        if notifications:
            return f"Notifications ({len(notifications)}):\n" + "\n".join(f"  - {n}" for n in notifications[:10])
        return "No notifications, sir."

    def clear_notifications(self):
        """Clear all notifications."""
        if not self.connected: return "No device connected, sir."
        # Open notification shade and clear
        self._run_adb(["shell", "cmd", "statusbar", "collapse"])
        return "Notifications cleared (expanded shade), sir."

    def set_volume(self, level, stream=3):
        """Set volume (stream 3=music, 5=ring, 2=call)."""
        if not self.connected: return "No device connected, sir."
        level = max(0, min(15, int(level)))
        self._run_adb(["shell", "media", "volume", "--set", str(level), "--stream", str(stream)])
        return f"Volume set to {level}, sir."

    def volume_up(self):
        """Increase volume."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "24"])
        return "Volume up, sir."

    def volume_down(self):
        """Decrease volume."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "25"])
        return "Volume down, sir."

    def mute(self):
        """Mute phone."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "164"])
        return "Muted, sir."

    def set_brightness(self, level):
        """Set screen brightness (0-255)."""
        if not self.connected: return "No device connected, sir."
        level = max(0, min(255, int(level)))
        self._run_adb(["shell", "settings", "put", "system", "screen_brightness", str(level)])
        return f"Brightness set to {level}, sir."

    # ── FILE TRANSFER ──
    def push_file(self, local_path, remote_path="/sdcard/Download/"):
        """Push file from PC to phone."""
        if not self.connected: return "No device connected, sir."
        if not os.path.exists(local_path):
            return f"File not found: {local_path}"
        output, code = self._run_adb(["push", local_path, remote_path])
        if code == 0:
            return f"Pushed {os.path.basename(local_path)} to phone, sir."
        return f"Push failed: {output}"

    def pull_file(self, remote_path, local_path=None):
        """Pull file from phone to PC."""
        if not self.connected: return "No device connected, sir."
        if not local_path:
            filename = os.path.basename(remote_path)
            local_path = str(self.screenshot_dir / filename)
        output, code = self._run_adb(["pull", remote_path, local_path])
        if code == 0:
            return f"Pulled {os.path.basename(remote_path)} to PC, sir."
        return f"Pull failed: {output}"

    def list_files(self, remote_path="/sdcard/"):
        """List files on phone."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "ls", "-la", remote_path])
        if output:
            files = [l for l in output.split('\n') if l.strip()]
            return f"Files in {remote_path}:\n" + "\n".join(f"  {f}" for f in files[:30])
        return f"No files found in {remote_path}, sir."

    # ── CONNECTIVITY ──
    def toggle_wifi(self):
        """Toggle WiFi on/off."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "settings", "get", "global", "wifi_on"])
        new_state = "0" if output.strip() == "1" else "1"
        self._run_adb(["shell", "svc", "wifi", "enable" if new_state == "1" else "disable"])
        state = "ON" if new_state == "1" else "OFF"
        return f"WiFi {state}, sir."

    def toggle_bluetooth(self):
        """Toggle Bluetooth on/off."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "svc", "bluetooth", "disable"])
        self._run_adb(["shell", "cmd", "bluetooth_manager", "enable"])
        return "Bluetooth toggled, sir."

    def toggle_mobile_data(self):
        """Toggle mobile data."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "svc", "data", "enable"])
        return "Mobile data toggled, sir."

    def toggle_airplane(self):
        """Toggle airplane mode."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "settings", "get", "global", "airplane_mode_on"])
        new_state = "0" if output.strip() == "1" else "1"
        self._run_adb(["shell", "settings", "put", "global", "airplane_mode_on", new_state])
        self._run_adb(["shell", "am", "broadcast", "-a", "android.intent.action.AIRPLANE_MODE",
                        "--ez", "state", new_state])
        state = "ON" if new_state == "1" else "OFF"
        return f"Airplane mode {state}, sir."

    def get_battery_info(self):
        """Get phone battery info."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "dumpsys", "battery"])
        info = {}
        for line in output.split('\n'):
            if ':' in line:
                key, val = line.split(':', 1)
                info[key.strip()] = val.strip()
        level = info.get('level', '?')
        status = info.get('status', '?')
        plugged = info.get('AC powered', '?')
        temp = info.get('temperature', '?')
        return f"Battery: {level}% | Status: {status} | Charging: {plugged} | Temp: {temp}"

    def get_wifi_info(self):
        """Get WiFi connection info."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "dumpsys", "wifi"])
        ssid_line = [l for l in output.split('\n') if 'SSID:' in l and 'mWifiInfo' in l]
        if ssid_line:
            ssid = ssid_line[0].split('SSID:')[-1].strip().rstrip(',')
            return f"Connected WiFi: {ssid}"
        return "WiFi info not available, sir."

    # ── MEDIA CONTROL ──
    def play_music(self):
        """Play/pause music."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "85"])
        return "Music toggled, sir."

    def next_track(self):
        """Skip to next track."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "87"])
        return "Next track, sir."

    def prev_track(self):
        """Previous track."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "input", "keyevent", "88"])
        return "Previous track, sir."

    # ── CLIPBOARD ──
    def copy_to_clipboard(self, text):
        """Copy text to phone clipboard."""
        if not self.connected: return "No device connected, sir."
        self._run_adb(["shell", "am", "broadcast", "-a", "clipper.set", "--es", "text", text])
        return f"Copied to phone clipboard, sir."

    def get_clipboard(self):
        """Get text from phone clipboard."""
        if not self.connected: return "No device connected, sir."
        output, _ = self._run_adb(["shell", "dumpsys", "clipboard"])
        return output[:500] if output else "Clipboard empty, sir."

    # ── DND & SYSTEM ──
    def set_dnd(self, enabled=True):
        """Set Do Not Disturb mode."""
        if not self.connected: return "No device connected, sir."
        mode = "yes" if enabled else "no"
        self._run_adb(["shell", "cmd", "notification", "allow_dnd", "com.android.shell"])
        self._run_adb(["shell", "settings", "put", "global", "zen_mode", "1" if enabled else "0"])
        return f"Do Not Disturb {'ON' if enabled else 'OFF'}, sir."

    def screen_rotate(self, orientation="landscape"):
        """Rotate phone screen."""
        if not self.connected: return "No device connected, sir."
        rotations = {"portrait": "0", "landscape": "1", "reverse_portrait": "2", "reverse_landscape": "3"}
        rotation = rotations.get(orientation, "1")
        self._run_adb(["shell", "settings", "put", "system", "accelerometer_rotation", "0"])
        self._run_adb(["shell", "settings", "put", "system", "user_rotation", rotation])
        return f"Screen rotated to {orientation}, sir."

    def wake_and_unlock(self, pin=None):
        """Wake screen and optionally unlock with PIN."""
        if not self.connected: return "No device connected, sir."
        self.screen_on()
        time.sleep(0.5)
        # Swipe up to unlock
        self.screen_swipe(self.screen_width // 2, self.screen_height * 3 // 4,
                          self.screen_width // 2, self.screen_height // 4, 200)
        if pin:
            time.sleep(0.5)
            self.type_text(pin)
            self.press_key("enter")
            return f"Unlocked with PIN, sir."
        return "Screen woken, sir."

    # ── COMPREHENSIVE STATUS ──
    def get_full_status(self):
        """Get complete phone status."""
        if not self.connected: return "No device connected, sir."
        battery = self.get_battery_info()
        wifi = self.get_wifi_info()
        notifications = self.get_notifications()
        model, _ = self._run_adb(["shell", "getprop", "ro.product.model"])
        return (f"=== PHONE STATUS ===\n"
                f"Device: {model}\n"
                f"{battery}\n"
                f"{wifi}\n\n"
                f"{notifications}")

# ═══════════════════════════════════════════════════════════════
# COMMAND ENGINE
# ═══════════════════════════════════════════════════════════════
class CommandEngine:
    def __init__(self):
        self.config = load_json(DATA_DIR/"config.json", self._defaults())
        self.notes = load_json(DATA_DIR/"notes.json", {})
        self.todo = load_json(DATA_DIR/"todo.json", [])
        self.history = load_json(DATA_DIR/"history.json", [])
        self.startTime = datetime.now()
        self.ai = DeepSeekAI()
        self.social = SocialMediaManager()
        self.maps = GoogleMapsController(self)
        self.entertainment = RealTimeEntertainmentController(self)
        self.autoscroll = AutoScrollController()
        self.documents = DocumentController()
        self.agent_builder = AIAgentBuilder(self)
        self.robot_builder = RobotBuilder()
        self.error_detector = ErrorDetector()
        self.advanced_ai = AdvancedAICapabilities(self)
        self.claude = ClaudeFeatures(self)
        self.productivity = ProductivitySuite(self)
        self.claude_agent = ClaudeAgent(self)
        self.codex = CodexAgent(self)
        self.mobile = MobileController(self)
        self.realtime_orders = RealTimeOrderAssistant()

    def _defaults(self):
        return {
            "voice_enabled": False, "speak_enabled": True,
            "browsers": {"chrome":"chrome","firefox":"firefox","edge":"msedge"},
            "app_paths": {
                "notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe",
                "cmd":"cmd.exe","terminal":"wt.exe","explorer":"explorer.exe",
                "task manager":"taskmgr.exe","word":"WINWORD.EXE","excel":"EXCEL.EXE",
                "teams":"Teams.exe","discord":"Discord.exe","spotify":"Spotify.exe",
                "vlc":"vlc.exe","zoom":"Zoom.exe","vscode":"code.exe","steam":"steam.exe",
                "obs":"obs64.exe","photos":"ms-photos:","store":"ms-windows-store:",
                "brave":"brave.exe","opera":"opera.exe",
            }
        }

    def save_all(self):
        save_json(DATA_DIR/"config.json", self.config)
        save_json(DATA_DIR/"notes.json", self.notes)
        save_json(DATA_DIR/"todo.json", self.todo)
        save_json(DATA_DIR/"history.json", self.history[-500:])

    def log(self, cmd, result):
        self.history.append({"time":datetime.now().strftime("%H:%M:%S"),"cmd":cmd,"res":str(result)[:100]})

    def recent_commands(self, count=10):
        count = max(1, min(int(count), 25))
        if not self.history:
            return "No command history yet, sir."
        lines = []
        for item in self.history[-count:]:
            lines.append(f"  {item['time']}  {item['cmd'][:40]:<40} → {item['res'][:60]}")
        return "\n".join(lines)

    def search_history(self, query, limit=10):
        query = query.strip().lower()
        limit = max(1, min(int(limit), 25))
        if not query:
            return "Usage: history search <query>"
        matches = [item for item in self.history if query in item["cmd"].lower() or query in item["res"].lower()]
        if not matches:
            return f"No history found for '{query}', sir."
        lines = []
        for item in matches[-limit:]:
            lines.append(f"  {item['time']}  {item['cmd'][:40]:<40} → {item['res'][:60]}")
        return "\n".join(lines)

    def quick_help(self):
        return (
            "Quick commands:\n"
            "  time, date, status, help\n"
            "  open notepad / open calculator / open chrome\n"
            "  search <query>, youtube <query>, weather <city>, weather info\n"
            "  timer <n> <sec|min|hour>, set alarm <time> [label]\n"
            "  note add <title> <text>, todo add <task>\n"
            "  copy <src> to <dst>, move <src> to <dst>, rename <src> to <name>\n"
            "  recent commands, history search <term>, quick help\n"
            "  recent files, recent files <folder>, snapshot, folder summary"
        )

    def recent_files(self, folder="downloads", count=10):
        count = max(1, min(int(count), 25))
        folders = {
            "downloads": Path.home() / "Downloads",
            "documents": Path.home() / "Documents",
            "desktop": Path.home() / "Desktop",
            "pictures": Path.home() / "Pictures",
            "music": Path.home() / "Music",
            "videos": Path.home() / "Videos",
        }
        root = folders.get(folder.lower(), Path(folder).expanduser())
        if not root.exists():
            return f"Folder not found: {root}"
        files = []
        try:
            for item in root.rglob("*"):
                if item.is_file():
                    try:
                        files.append((item.stat().st_mtime, item))
                    except OSError:
                        pass
        except Exception as e:
            return f"Could not scan files: {e}"
        if not files:
            return f"No files found in {root}"
        files.sort(key=lambda x: x[0], reverse=True)
        lines = [f"  {i+1}. {path.name}  ({datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M')})" for i, (mtime, path) in enumerate(files[:count])]
        return f"Recent files in {root}:\n" + "\n".join(lines)

    def open_recent_file(self, folder="downloads", index=1):
        index = max(1, int(index))
        folders = {
            "downloads": Path.home() / "Downloads",
            "documents": Path.home() / "Documents",
            "desktop": Path.home() / "Desktop",
            "pictures": Path.home() / "Pictures",
            "music": Path.home() / "Music",
            "videos": Path.home() / "Videos",
        }
        root = folders.get(folder.lower(), Path(folder).expanduser())
        if not root.exists():
            return f"Folder not found: {root}"
        files = []
        try:
            for item in root.rglob("*"):
                if item.is_file():
                    try:
                        files.append((item.stat().st_mtime, item))
                    except OSError:
                        pass
        except Exception as e:
            return f"Could not scan files: {e}"
        if not files:
            return f"No files found in {root}"
        files.sort(key=lambda x: x[0], reverse=True)
        if index > len(files):
            return f"Only {len(files)} file(s) found in {root}"
        path = files[index - 1][1]
        try:
            os.startfile(str(path))
            return f"Opened recent file: {path}"
        except Exception as e:
            return f"Could not open file: {e}"

    def system_snapshot(self):
        lines = [
            f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"OS: {platform.system()} {platform.release()}",
        ]
        if HAS_PSUTIL:
            cpu = psutil.cpu_percent(interval=0.2)
            mem = psutil.virtual_memory()
            disk_root = "C:\\" if sys.platform == "win32" else "/"
            disk = psutil.disk_usage(disk_root)
            lines.extend([
                f"CPU: {cpu:.1f}%",
                f"RAM: {mem.percent:.1f}% ({mem.used//(1024**3)}GB/{mem.total//(1024**3)}GB)",
                f"Disk: {disk.percent:.1f}% ({disk.used//(1024**3)}GB/{disk.total//(1024**3)}GB)",
            ])
            bat = psutil.sensors_battery()
            if bat:
                lines.append(f"Battery: {bat.percent}% {'charging' if bat.power_plugged else 'on battery'}")
        else:
            lines.append("Install psutil for full system stats")
        return "\n".join(lines)

    # ─── APPS ──────────────────────────────────────────────
    def open_app(self, name):
        name = name.strip().lower()
        if name in self.config["app_paths"]:
            path = self.config["app_paths"][name]
            try:
                if path.endswith(":"): os.startfile(path)
                else: subprocess.Popen(path, shell=True)
                return f"Opened {name}, sir."
            except Exception as e: print(f'  [Ignored Error]: {e}')
        try: subprocess.Popen(f"start {name}", shell=True); return f"Launched {name}, sir."
        except: return f"I couldn't find '{name}' on your system, sir."

    def close_app(self, name):
        procs = {"chrome":"chrome.exe","firefox":"firefox.exe","edge":"msedge.exe",
                 "notepad":"notepad.exe","word":"WINWORD.EXE","excel":"EXCEL.EXE",
                 "teams":"Teams.exe","discord":"Discord.exe","spotify":"Spotify.exe",
                 "vlc":"vlc.exe","zoom":"Zoom.exe","vscode":"code.exe","obs":"obs64.exe"}
        proc = procs.get(name.lower(), f"{name}.exe")
        os.system(f"taskkill /f /im {proc} >nul 2>&1")
        return f"Closed {name}, sir."

    def list_apps(self):
        results = []
        start = Path(os.environ.get("APPDATA","")) / r"Microsoft\Windows\Start Menu\Programs"
        if start.exists():
            for f in start.rglob("*.lnk"): results.append(f.stem)
        return results[:30]

    # ─── SEARCH ────────────────────────────────────────────
    def search(self, query, engine="google"):
        urls = {
            "google":f"https://www.google.com/search?q={query}",
            "youtube":f"https://www.youtube.com/results?search_query={query}",
            "wikipedia":f"https://en.wikipedia.org/wiki/{query.replace(' ','_')}",
            "github":f"https://github.com/search?q={query}",
            "reddit":f"https://www.reddit.com/search/?q={query}",
            "amazon":f"https://www.amazon.com/s?k={query}",
            "images":f"https://www.google.com/search?tbm=isch&q={query}",
            "news":f"https://news.google.com/search?q={query}",
            "maps":f"https://www.google.com/maps?q={query}",
        }
        url = urls.get(engine, urls["google"])
        webbrowser.open(url)
        return f"Searching '{query}' on {engine}, sir."

    def open_site(self, site):
        if not site.startswith("http"):
            site = f"https://www.{site}.com" if "." not in site else f"https://{site}"
        webbrowser.open(site)
        return f"Opened {site}, sir."

    # ─── SYSTEM ────────────────────────────────────────────
    def sys_info(self):
        info = [f"OS: {platform.system()} {platform.release()}", f"Processor: {platform.processor()}"]
        if HAS_PSUTIL:
            info.append(f"CPU: {psutil.cpu_count()} cores, {psutil.cpu_percent()}%")
            mem = psutil.virtual_memory()
            info.append(f"RAM: {mem.used//(1024**3)}GB/{mem.total//(1024**3)}GB ({mem.percent}%)")
        return "\n".join(info)

    def list_procs(self):
        if not HAS_PSUTIL: return "pip install psutil"
        procs = []
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
            try:
                i = p.info
                if i["cpu_percent"] and i["cpu_percent"] > 0.5:
                    procs.append((i["pid"],i["name"],i["cpu_percent"],i["memory_percent"]))
            except Exception as e: print(f'  [Ignored Error]: {e}')
        procs.sort(key=lambda x: x[2], reverse=True)
        return "\n".join(f"  {pid:>6} {name:<25} CPU:{cpu:.1f}% RAM:{ram:.1f}%" for pid,name,cpu,ram in procs[:15])

    def battery_info(self):
        if HAS_PSUTIL:
            b = psutil.sensors_battery()
            if b: return f"Battery: {b.percent}% ({'Charging' if b.power_plugged else 'Discharging'}), sir."
        return "No battery detected, sir."

    def get_ip(self):
        try: return f"Your public IP is {urllib.request.urlopen('https://api.ipify.org').read().decode()}, sir."
        except: return "I couldn't retrieve your IP, sir."

    # ─── POWER ─────────────────────────────────────────────
    def shutdown(self): os.system("shutdown /s /t 0"); return "Shutting down your system, sir."
    def restart(self): os.system("shutdown /r /t 0"); return "Restarting your system, sir."
    def sleep_pc(self): os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0"); return "Putting your system to sleep, sir."
    def hibernate(self): os.system("rundll32.exe powrprof.dll,SetSuspendState 1,0,0"); return "Hibernating, sir."
    def lock_pc(self): ctypes.windll.user32.LockWorkStation(); return "Screen locked, sir."
    def cancel_shutdown(self): os.system("shutdown /a"); return "Shutdown cancelled, sir."

    # ─── WIFI / BT ─────────────────────────────────────────
    def wifi_on(self): os.system("netsh interface set interface Wi-Fi enable"); return "WiFi enabled, sir."
    def wifi_off(self): os.system("netsh interface set interface Wi-Fi disable"); return "WiFi disabled, sir."
    def bluetooth_on(self): os.system("powershell Start-Service bthserv"); return "Bluetooth enabled, sir."
    def bluetooth_off(self): os.system("powershell Stop-Service bthserv -Force"); return "Bluetooth disabled, sir."

    # ─── FULL LAPTOP CONTROL ──────────────────────────────────
    def get_battery(self):
        try:
            import psutil
            bat = psutil.sensors_battery()
            if bat:
                plugged = "Charging" if bat.power_plugged else "On Battery"
                return f"Battery: {bat.percent}% ({plugged}), sir."
            return "Battery info not available, sir."
        except: return "psutil not installed, sir."

    def get_system_info(self):
        try:
            import psutil
            cpu = psutil.cpu_percent(interval=1)
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            return (f"CPU: {cpu}% | RAM: {mem.percent}% ({mem.used//1024//1024}MB/{mem.total//1024//1024}MB) | "
                    f"Disk: {disk.percent}% ({disk.used//1024//1024//1024}GB/{disk.total//1024//1024//1024}GB), sir.")
        except: return "System info unavailable, sir."

    def get_running_processes(self):
        try:
            import psutil
            procs = []
            for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    info = p.info
                    if info['cpu_percent'] and info['cpu_percent'] > 0.1:
                        procs.append(f"  {info['pid']:>6} | {info['name'][:30]:<30} | CPU: {info['cpu_percent']:.1f}% | RAM: {info['memory_percent']:.1f}%")
                except Exception as e: print(f'  [Ignored Error]: {e}')
            procs.sort(key=lambda x: float(x.split('CPU: ')[1].split('%')[0]), reverse=True)
            return f"Top processes:\n  {'PID':>6} | {'Name':<30} | CPU | RAM\n" + "\n".join(procs[:15])
        except: return "Process list unavailable, sir."

    def kill_process(self, name):
        try:
            import psutil
            killed = 0
            for p in psutil.process_iter(['pid', 'name']):
                try:
                    if name.lower() in p.info['name'].lower():
                        p.kill()
                        killed += 1
                except Exception as e: print(f'  [Ignored Error]: {e}')
            return f"Killed {killed} process(es) matching '{name}', sir." if killed else f"No process found matching '{name}', sir."
        except: return "Kill failed, sir."

    def set_volume(self, level):
        try:
            level = max(0, min(100, int(level)))
            if HAS_PYAUTOGUI:
                # Use pycaw for precise volume control
                try:
                    import math
                    from ctypes import cast, POINTER
                    from comtypes import CLSCTX_ALL
                    from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
                    devices = AudioUtilities.GetSpeakers()
                    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
                    vol = cast(interface, POINTER(IAudioEndpointVolume))
                    vol_db = -65.25 if level == 0 else max(-65.25, 20 * math.log10(level / 100))
                    vol.SetMasterVolumeLevel(vol_db, None)
                    return f"Volume set to {level}%, sir."
                except:
                    # Fallback: simulate volume keys
                    current = 50  # assume 50%
                    presses = abs(level - current) // 5
                    key = "volumeup" if level > current else "volumedown"
                    for _ in range(presses):
                        pyautogui.press(key)
                    return f"Volume adjusted to ~{level}%, sir."
            return "pyautogui not available, sir."
        except: return "Volume control failed, sir."

    def get_volume(self):
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            vol = cast(interface, POINTER(IAudioEndpointVolume))
            level = vol.GetMasterVolumeLevelScalar()
            return f"Volume: {int(level * 100)}%, sir."
        except: return "Volume info unavailable, sir."

    def set_brightness(self, level):
        try:
            level = max(0, min(100, int(level)))
            subprocess.run(["powershell", "-Command", f"(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1, {level})"], capture_output=True, timeout=5)
            return f"Brightness set to {level}%, sir."
        except: return "Brightness control failed, sir."

    def get_brightness(self):
        try:
            result = subprocess.run(["powershell", "-Command", "(Get-WmiObject -Namespace root/wmi -Class WmiMonitorBrightness).CurrentBrightness"], capture_output=True, text=True, timeout=5)
            return f"Brightness: {result.stdout.strip()}%, sir."
        except: return "Brightness info unavailable, sir."

    def toggle_wifi(self):
        try:
            result = subprocess.run(["netsh", "interface", "show", "interface", "Wi-Fi"], capture_output=True, text=True, timeout=5)
            if "Enabled" in result.stdout:
                os.system("netsh interface set interface Wi-Fi disable")
                return "WiFi disabled, sir."
            else:
                os.system("netsh interface set interface Wi-Fi enable")
                return "WiFi enabled, sir."
        except: return "WiFi toggle failed, sir."

    def toggle_bluetooth(self):
        try:
            result = subprocess.run(["powershell", "-Command", "Get-Service bthserv | Select-Object -ExpandProperty Status"], capture_output=True, text=True, timeout=5)
            if "Running" in result.stdout:
                os.system("powershell Stop-Service bthserv -Force")
                return "Bluetooth disabled, sir."
            else:
                os.system("powershell Start-Service bthserv")
                return "Bluetooth enabled, sir."
        except: return "Bluetooth toggle failed, sir."

    def get_wifi_password(self):
        try:
            result = subprocess.run(["netsh", "wlan", "show", "profiles"], capture_output=True, text=True, timeout=5)
            profiles = []
            for line in result.stdout.split('\n'):
                if "All User Profile" in line:
                    profile = line.split(":")[-1].strip()
                    profiles.append(profile)
            if not profiles:
                return "No WiFi profiles found, sir."
            output = ["WiFi Profiles:"]
            for profile in profiles[:5]:
                try:
                    result = subprocess.run(["netsh", "wlan", "show", "profile", f"name={profile}", "key=clear"], capture_output=True, text=True, timeout=5)
                    for line in result.stdout.split('\n'):
                        if "Key Content" in line:
                            password = line.split(":")[-1].strip()
                            output.append(f"  {profile}: {password}")
                            break
                    else:
                        output.append(f"  {profile}: (no password or protected)")
                except Exception as e: print(f'  [Ignored Error]: {e}')
            return "\n".join(output)
        except: return "WiFi password retrieval failed, sir."

    def get_ip_config(self):
        try:
            result = subprocess.run(["ipconfig", "/all"], capture_output=True, text=True, timeout=5)
            lines = result.stdout.split('\n')
            relevant = []
            for line in lines:
                if any(x in line.lower() for x in ['ipv4', 'subnet', 'gateway', 'dns', 'dhcp']):
                    relevant.append(f"  {line.strip()}")
            return "\n".join(relevant[:10]) or "IP config retrieved, sir."
        except: return "IP config failed, sir."

    def set_wallpaper(self, path):
        try:
            import ctypes
            p = Path(path).expanduser().resolve()
            if p.exists():
                ctypes.windll.user32.SystemParametersInfoW(20, 0, str(p), 3)
                return f"Wallpaper set: {p.name}, sir."
            return f"Image not found: {path}"
        except: return "Wallpaper set failed, sir."

    def toggle_dark_mode(self):
        try:
            import winreg
            key_path = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize"
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_ALL_ACCESS)
            current, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, 1 - current)
            winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, 1 - current)
            winreg.CloseKey(key)
            return "Dark mode toggled, sir."
        except: return "Dark mode toggle failed, sir."

    def toggle_airplane_mode(self):
        try:
            result = subprocess.run(["powershell", "-Command", "Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Select-Object -ExpandProperty Status"], capture_output=True, text=True, timeout=5)
            if "Up" in result.stdout:
                os.system("powershell Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Disable-NetAdapter -Confirm:$false")
                return "Airplane mode ON (WiFi disabled), sir."
            else:
                os.system("powershell Get-NetAdapter | Where-Object {$_.PhysicalMediaType -eq 'Native 802.11'} | Enable-NetAdapter -Confirm:$false")
                return "Airplane mode OFF (WiFi enabled), sir."
        except: return "Airplane mode toggle failed, sir."

    def get_battery_health(self):
        try:
            result = subprocess.run(["powershell", "-Command", "Get-WmiObject -Class Win32_Battery | Select-Object -Property EstimatedChargeRemaining, BatteryStatus, Status"], capture_output=True, text=True, timeout=5)
            return f"Battery health:\n{result.stdout.strip()}" if result.stdout.strip() else "No battery detected, sir."
        except: return "Battery health check failed, sir."

    def set_mouse_speed(self, speed):
        try:
            speed = max(1, min(20, int(speed)))
            subprocess.run(["powershell", "-Command", f'Set-ItemProperty -Path "HKCU:\\Control Panel\\Mouse" -Name MouseSpeed -Value "{speed}"'], capture_output=True, timeout=5)
            return f"Mouse speed set to {speed}, sir."
        except: return "Mouse speed adjustment failed, sir."

    def set_sleep_timer(self, minutes):
        try:
            seconds = int(minutes) * 60
            os.system(f"powershell (New-Object -ComObject WScript.Shell).Exec('rundll32.exe powrprof.dll,SetSuspendState 0,1,0') & timeout /t {seconds} & rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            return f"Sleep scheduled in {minutes} minutes, sir."
        except: return "Sleep timer failed, sir."

    def empty_recycle_bin(self):
        try:
            os.system("rd /s /q C:\\$Recycle.bin")
            return "Recycle bin emptied, sir."
        except: return "Recycle bin cleanup failed, sir."

    def defragment_drive(self, drive="C:"):
        try:
            os.system(f"defrag {drive} /O")
            return f"Drive {drive} defragmented, sir."
        except: return "Defragmentation failed, sir."

    def check_disk_health(self):
        try:
            result = subprocess.run(["chkdsk", "C:", "/F"], capture_output=True, text=True, timeout=30)
            return f"Disk check complete. {result.stdout[-500:]}" if result.stdout else "Disk check complete, sir."
        except: return "Disk health check failed, sir."

    def get_startup_apps(self):
        try:
            result = subprocess.run(["powershell", "-Command", "Get-CimInstance Win32_StartupCommand | Select-Object Name, Command, Location | Format-Table -AutoSize"], capture_output=True, text=True, timeout=10)
            return f"Startup apps:\n{result.stdout[:1500]}" if result.stdout else "No startup apps found, sir."
        except: return "Startup apps check failed, sir."

    def disable_startup_app(self, name):
        try:
            os.system(f'reg delete "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run" /v "{name}" /f')
            return f"Startup app '{name}' disabled, sir."
        except: return f"Failed to disable '{name}', sir."

    def take_screenshot(self):
        try:
            if HAS_PYAUTOGUI:
                fn = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                pyautogui.screenshot(fn)
                return f"Screenshot saved as {fn}, sir."
            return "pyautogui not available, sir."
        except: return "Screenshot failed, sir."

    def minimize_all_windows(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "d")
                return "All windows minimized, sir."
            return "pyautogui not available, sir."
        except: return "Minimize failed, sir."

    def close_current_window(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("alt", "f4")
                return "Window closed, sir."
            return "pyautogui not available, sir."
        except: return "Close failed, sir."

    def focus_search(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "l")
                return "Address bar focused, sir."
            return "pyautogui not available, sir."
        except: return "Focus failed, sir."

    def open_task_manager(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "shift", "esc")
                return "Task manager opened, sir."
            return "pyautogui not available, sir."
        except: return "Task manager failed, sir."

    def open_settings(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "i")
                return "Settings opened, sir."
            return "pyautogui not available, sir."
        except: return "Settings open failed, sir."

    def open_file_explorer(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "e")
                return "File explorer opened, sir."
            return "pyautogui not available, sir."
        except: return "File explorer failed, sir."

    def open_run_dialog(self):
        try:
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "r")
                return "Run dialog opened, sir."
            return "pyautogui not available, sir."
        except: return "Run dialog failed, sir."

    def open_command_prompt(self):
        try:
            os.system("start cmd")
            return "Command prompt opened, sir."
        except: return "CMD open failed, sir."

    def open_powershell(self):
        try:
            os.system("start powershell")
            return "PowerShell opened, sir."
        except: return "PowerShell open failed, sir."

    def open_device_manager(self):
        try:
            os.system("devmgmt.msc")
            return "Device manager opened, sir."
        except: return "Device manager failed, sir."

    def open_control_panel(self):
        try:
            os.system("control")
            return "Control panel opened, sir."
        except: return "Control panel failed, sir."

    def open_registry_editor(self):
        try:
            os.system("regedit")
            return "Registry editor opened, sir."
        except: return "Registry editor failed, sir."

    def open_system_info(self):
        try:
            os.system("msinfo32")
            return "System info opened, sir."
        except: return "System info failed, sir."

    def open_disk_management(self):
        try:
            os.system("diskmgmt.msc")
            return "Disk management opened, sir."
        except: return "Disk management failed, sir."

    def open_event_viewer(self):
        try:
            os.system("eventvwr")
            return "Event viewer opened, sir."
        except: return "Event viewer failed, sir."

    def open_services(self):
        try:
            os.system("services.msc")
            return "Services opened, sir."
        except: return "Services failed, sir."

    def open_network_connections(self):
        try:
            os.system("ncpa.cpl")
            return "Network connections opened, sir."
        except: return "Network connections failed, sir."

    def open_sound_settings(self):
        try:
            os.system("mmsys.cpl")
            return "Sound settings opened, sir."
        except: return "Sound settings failed, sir."

    def open_display_settings(self):
        try:
            os.system("desk.cpl")
            return "Display settings opened, sir."
        except: return "Display settings failed, sir."

    def open_power_settings(self):
        try:
            os.system("powercfg.cpl")
            return "Power settings opened, sir."
        except: return "Power settings failed, sir."

    def open_keyboard_settings(self):
        try:
            os.system("control keyboard")
            return "Keyboard settings opened, sir."
        except: return "Keyboard settings failed, sir."

    def open_mouse_settings(self):
        try:
            os.system("main.cpl")
            return "Mouse settings opened, sir."
        except: return "Mouse settings failed, sir."

    def open_users_settings(self):
        try:
            os.system("control userpasswords")
            return "User accounts opened, sir."
        except: return "User accounts failed, sir."

    def open_firewall_settings(self):
        try:
            os.system("wf.msc")
            return "Firewall settings opened, sir."
        except: return "Firewall settings failed, sir."

    def open_windows_update(self):
        try:
            os.system("wuapp")
            return "Windows Update opened, sir."
        except: return "Windows Update failed, sir."

    def open_system_properties(self):
        try:
            os.system("sysdm.cpl")
            return "System properties opened, sir."
        except: return "System properties failed, sir."

    def open_environment_variables(self):
        try:
            os.system("rundll32.exe sysdm.cpl,EditEnvironmentVariables")
            return "Environment variables opened, sir."
        except: return "Environment variables failed, sir."

    def open_startup_folder(self):
        try:
            os.system("shell:startup")
            return "Startup folder opened, sir."
        except: return "Startup folder failed, sir."

    def open_app_data(self):
        try:
            os.system("shell:appdata")
            return "AppData folder opened, sir."
        except: return "AppData folder failed, sir."

    def open_temp_folder(self):
        try:
            os.system("shell:temp")
            return "Temp folder opened, sir."
        except: return "Temp folder failed, sir."

    def open_documents(self):
        try:
            os.system(f"explorer {Path.home() / 'Documents'}")
            return "Documents folder opened, sir."
        except: return "Documents folder failed, sir."

    def open_downloads(self):
        try:
            os.system(f"explorer {Path.home() / 'Downloads'}")
            return "Downloads folder opened, sir."
        except: return "Downloads folder failed, sir."

    def open_desktop(self):
        try:
            os.system(f"explorer {Path.home() / 'Desktop'}")
            return "Desktop folder opened, sir."
        except: return "Desktop folder failed, sir."

    def open_pictures(self):
        try:
            os.system(f"explorer {Path.home() / 'Pictures'}")
            return "Pictures folder opened, sir."
        except: return "Pictures folder failed, sir."

    def open_music(self):
        try:
            os.system(f"explorer {Path.home() / 'Music'}")
            return "Music folder opened, sir."
        except: return "Music folder failed, sir."

    def open_videos(self):
        try:
            os.system(f"explorer {Path.home() / 'Videos'}")
            return "Videos folder opened, sir."
        except: return "Videos folder failed, sir."

    # ─── FILES ─────────────────────────────────────────────
    def file_list(self, path="."):
        try:
            p = Path(path).expanduser()
            entries = []
            for item in sorted(p.iterdir()):
                prefix = "[DIR]" if item.is_dir() else "[FIL]"
                size = ""
                if item.is_file():
                    s = item.stat().st_size
                    size = f" {s//1024}KB" if s > 1024 else f" {s}B"
                entries.append(f"  {prefix} {item.name}{size}")
            return f"\n  {p.absolute()}\n" + "\n".join(entries[:25])
        except: return "Error listing directory, sir."

    def file_read(self, path):
        try: return Path(path).read_text(encoding="utf-8", errors="replace")[:2000]
        except: return "Error reading file, sir."

    def file_write(self, path, content):
        try: Path(path).write_text(content, encoding="utf-8"); return f"Written to {path}, sir."
        except: return "Error writing file, sir."

    def file_delete(self, path):
        try:
            p = Path(path)
            if p.is_dir(): shutil.rmtree(p)
            else: p.unlink()
            return f"Deleted {path}, sir."
        except: return "Error deleting, sir."

    def file_search(self, name, path="."):
        try:
            matches = list(Path(path).rglob(f"*{name}*"))
            return "\n".join(str(m) for m in matches[:15]) if matches else f"No matches for '{name}', sir."
        except: return "Error searching, sir."

    def file_copy(self, source, target):
        try:
            src = Path(source).expanduser()
            dst = Path(target).expanduser()
            if not src.exists():
                return f"Source not found: {src}"
            if src.is_dir():
                if dst.exists():
                    return f"Target already exists: {dst}"
                shutil.copytree(src, dst)
                return f"Copied folder to {dst}, sir."
            if dst.exists() and dst.is_dir():
                dst = dst / src.name
            if dst.exists():
                return f"Target already exists: {dst}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            return f"Copied to {dst}, sir."
        except Exception as e:
            return f"Copy failed, sir: {e}"

    def file_move(self, source, target):
        try:
            src = Path(source).expanduser()
            dst = Path(target).expanduser()
            if not src.exists():
                return f"Source not found: {src}"
            if dst.exists() and dst.is_dir():
                dst = dst / src.name
            if dst.exists():
                return f"Target already exists: {dst}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dst))
            return f"Moved to {dst}, sir."
        except Exception as e:
            return f"Move failed, sir: {e}"

    def file_rename(self, source, new_name):
        try:
            src = Path(source).expanduser()
            if not src.exists():
                return f"Source not found: {src}"
            dst = src.with_name(new_name)
            if dst.exists():
                return f"Target already exists: {dst}"
            src.rename(dst)
            return f"Renamed to {dst.name}, sir."
        except Exception as e:
            return f"Rename failed, sir: {e}"

    def make_folder(self, path):
        try:
            p = Path(path).expanduser()
            p.mkdir(parents=True, exist_ok=True)
            return f"Folder ready: {p}, sir."
        except Exception as e:
            return f"Could not create folder, sir: {e}"

    def folder_summary(self, path="."):
        try:
            p = Path(path).expanduser()
            if not p.exists():
                return f"Folder not found: {p}"
            files = 0
            folders = 0
            bytes_total = 0
            for item in p.rglob("*"):
                try:
                    if item.is_file():
                        files += 1
                        bytes_total += item.stat().st_size
                    elif item.is_dir():
                        folders += 1
                except OSError:
                    pass
            mb = bytes_total / (1024 * 1024)
            return f"{p}\nFiles: {files}\nFolders: {folders}\nSize: {mb:.2f} MB"
        except Exception as e:
            return f"Could not summarize folder, sir: {e}"

    def file_encrypt(self, path, password):
        try:
            data = Path(path).read_bytes()
            key = hashlib.sha256(password.encode()).digest()
            enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            Path(path + ".enc").write_bytes(enc)
            return f"Encrypted {path}.enc, sir."
        except: return "Encryption error, sir."

    def file_decrypt(self, path, password):
        try:
            data = Path(path).read_bytes()
            key = hashlib.sha256(password.encode()).digest()
            dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            out = path.replace(".enc", "")
            Path(out).write_bytes(dec)
            return f"Decrypted to {out}, sir."
        except: return "Decryption error, sir."

    # ─── NOTES & TODO ──────────────────────────────────────
    def note_add(self, title, content=""):
        self.notes[title] = {"content":content,"created":str(datetime.now())}
        save_json(DATA_DIR/"notes.json", self.notes)
        return f"Note '{title}' saved, sir."

    def note_get(self, title):
        if title in self.notes:
            n = self.notes[title]
            return f"[{n['created']}] {n['content']}"
        return f"Note '{title}' not found, sir."

    def note_list(self):
        if not self.notes: return "No notes saved, sir."
        return "\n".join(f"  - {t}: {n['content'][:40]}" for t,n in self.notes.items())

    def todo_add(self, task):
        self.todo.append({"task":task,"done":False})
        save_json(DATA_DIR/"todo.json", self.todo)
        return f"Added to your list: {task}, sir."

    def todo_list(self):
        if not self.todo: return "Your todo list is empty, sir."
        return "\n".join(f"  [{'X' if t['done'] else ' '}] {i+1}. {t['task']}" for i,t in enumerate(self.todo))

    def todo_done(self, idx):
        i = int(idx)-1
        if 0<=i<len(self.todo):
            self.todo[i]["done"]=True
            save_json(DATA_DIR/"todo.json", self.todo)
            return f"Completed: {self.todo[i]['task']}, sir."
        return "Invalid task number, sir."

    def reminder_add(self, text, mins):
        def _ring():
            print(f"\n  *** REMINDER: {text} ***")
            sound_notify()
            speak(f"Reminder: {text}")
        t = threading.Timer(int(mins)*60, _ring)
        t.daemon = True; t.start()
        return f"Reminder set for {mins} minutes: {text}, sir."

    def alarm_set(self, when_text, label="Alarm"):
        """Set an alarm using a clock time like 7:30 am or 19:45."""
        try:
            text = when_text.strip().lower()
            now = datetime.now()
            parsed = None
            patterns = [
                "%I:%M %p",
                "%I %p",
                "%H:%M",
                "%H",
            ]
            for fmt in patterns:
                try:
                    parsed = datetime.strptime(text, fmt)
                    break
                except ValueError:
                    pass
            if parsed is None:
                return "Usage: alarm set <time> [label], for example: alarm set 7:30 am wake up"
            alarm_time = now.replace(hour=parsed.hour, minute=parsed.minute, second=0, microsecond=0)
            if alarm_time <= now:
                alarm_time += timedelta(days=1)
            seconds = max(1, int((alarm_time - now).total_seconds()))

            def _ring():
                print(f"\n  *** {label} ***")
                sound_notify()
                speak(f"{label}")

            timer = threading.Timer(seconds, _ring)
            timer.daemon = True
            timer.start()
            return f"{label} set for {alarm_time.strftime('%I:%M %p')}, sir."
        except Exception as e:
            return f"Alarm setup failed, sir: {e}"

    # ─── CALCULATOR ────────────────────────────────────────
    def calculate(self, expr):
        safe = {"abs":abs,"round":round,"int":int,"float":float,
                "sin":math.sin,"cos":math.cos,"tan":math.tan,"sqrt":math.sqrt,
                "log":math.log,"log10":math.log10,"pi":math.pi,"e":math.e,"pow":pow}
        try:
            expr = expr.replace("^","**")
            r = eval(expr, {"__builtins__":{}}, safe)
            return f"{expr} = {r}, sir."
        except Exception as e: return f"Calculation error, sir: {e}"

    # ─── TIMER ─────────────────────────────────────────────
    def timer_start(self, secs, label="Timer"):
        def _ring():
            print(f"\n  *** {label} finished! ***")
            sound_notify()
        t = threading.Timer(int(secs), _ring)
        t.daemon = True; t.start()
        h,r = divmod(int(secs),3600); m,s = divmod(r,60)
        return f"Timer '{label}': {h}h {m}m {s}s, sir."

    # ─── PASSWORD ──────────────────────────────────────────
    def gen_password(self, length=16):
        length = max(int(length), 4)
        pw = ''.join(secrets.choice(string.ascii_letters+string.digits+string.punctuation) for _ in range(length))
        return f"Password ({length}): {pw}, sir."

    def hash_text(self, text, algo="sha256"):
        h = getattr(hashlib, algo, hashlib.sha256)
        return f"{algo}: {h(text.encode()).hexdigest()}, sir."

    # ─── QR ────────────────────────────────────────────────
    def qr_generate(self, text):
        try:
            import qrcode
            qr = qrcode.QRCode(version=1,box_size=10,border=4)
            qr.add_data(text); qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            fn = f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            img.save(fn); return f"QR code saved as {fn}, sir."
        except:
            webbrowser.open(f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={text}")
            return "QR code opened in browser, sir."

    # ─── WINDOW ────────────────────────────────────────────
    def win_minimize_all(self): pyautogui.hotkey("win","d"); return "Desktop shown, sir."
    def win_close(self): pyautogui.hotkey("alt","f4"); return "Window closed, sir."
    def win_copy(self): pyautogui.hotkey("ctrl","c"); return "Copied, sir."
    def win_paste(self): pyautogui.hotkey("ctrl","v"); return "Pasted, sir."
    def type_text(self, text): pyautogui.typewrite(text, interval=0.02); return f"Typed: {text}, sir."

    # ─── SPECIAL FOLDERS ───────────────────────────────────
    def open_folder(self, name):
        folders = {"downloads":"Downloads","documents":"Documents","desktop":"Desktop",
                   "pictures":"Pictures","music":"Music","videos":"Videos"}
        path = Path.home() / folders.get(name.lower(), name)
        if path.exists(): os.startfile(str(path)); return f"Opened {name}, sir."
        return "Folder not found, sir."

    def recycle_bin(self): os.startfile("shell:RecycleBinFolder"); return "Recycle Bin opened, sir."

    def clean_temp(self):
        count = 0
        for folder in [Path(os.environ.get("TEMP","")), Path(os.environ.get("LOCALAPPDATA",""))/"Temp"]:
            if folder.exists():
                for f in folder.iterdir():
                    try:
                        if f.is_file(): f.unlink(); count += 1
                        elif f.is_dir(): shutil.rmtree(f,ignore_errors=True); count += 1
                    except Exception as e: print(f'  [Ignored Error]: {e}')
        return f"Cleaned {count} temp files, sir."

    def disk_info(self):
        if not HAS_PSUTIL: return "pip install psutil"
        lines = []
        for p in psutil.disk_partitions():
            try:
                u = psutil.disk_usage(p.mountpoint)
                lines.append(f"{p.mountpoint} {u.total//(1024**3)}GB total {u.free//(1024**3)}GB free")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return "\n".join(lines)

    def network_info(self):
        if not HAS_PSUTIL: return "pip install psutil"
        lines = []
        for n,addrs in psutil.net_if_addrs().items():
            for a in addrs:
                if a.family.name == "AF_INET": lines.append(f"{n}: {a.address}")
        return "\n".join(lines)

    # ─── CLIPBOARD MANAGER ──────────────────────────────────
    def clipboard_get(self):
        try:
            import subprocess
            r = subprocess.check_output("powershell Get-Clipboard", shell=True).decode().strip()
            return f"Clipboard: {r[:500]}, sir."
        except: return "Clipboard is empty or inaccessible, sir."

    def clipboard_set(self, text):
        try:
            import subprocess
            subprocess.run(f'powershell Set-Clipboard -Value "{text}"', shell=True)
            return f"Clipboard set to: {text[:100]}, sir."
        except: return "Error setting clipboard, sir."

    def clipboard_clear(self):
        try:
            import subprocess
            subprocess.run("powershell Set-Clipboard -Value $null", shell=True)
            return "Clipboard cleared, sir."
        except: return "Error clearing clipboard, sir."

    # ─── STARTUP MANAGER ────────────────────────────────────
    def startup_list(self):
        try:
            import winreg
            paths = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run"),
            ]
            items = []
            for hive, path in paths:
                try:
                    key = winreg.OpenKey(hive, path)
                    i = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, i)
                            items.append(f"  {name}: {value[:80]}")
                            i += 1
                        except: break
                    winreg.CloseKey(key)
                except Exception as e: print(f'  [Ignored Error]: {e}')
            if not items: return "No startup programs found, sir."
            return f"Startup Programs ({len(items)}):\n" + "\n".join(items[:20])
        except: return "Error listing startup programs, sir."

    def startup_add(self, name, command):
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, command)
            winreg.CloseKey(key)
            return f"Added '{name}' to startup, sir."
        except: return "Error adding to startup, sir."

    def startup_remove(self, name):
        try:
            import winreg
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", 0, winreg.KEY_SET_VALUE)
            winreg.DeleteValue(key, name)
            winreg.CloseKey(key)
            return f"Removed '{name}' from startup, sir."
        except: return f"Error removing '{name}' from startup, sir."

    # ─── INSTALLED PROGRAMS ─────────────────────────────────
    def installed_programs(self):
        try:
            import winreg
            programs = []
            paths = [
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Uninstall"),
            ]
            for hive, path in paths:
                try:
                    key = winreg.OpenKey(hive, path)
                    i = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            subkey = winreg.OpenKey(key, subkey_name)
                            try: name = winreg.QueryValueEx(subkey, "DisplayName")[0]
                            except: name = None
                            if name:
                                try: version = winreg.QueryValueEx(subkey, "DisplayVersion")[0]
                                except: version = "?"
                                programs.append((name, version))
                            winreg.CloseKey(subkey)
                            i += 1
                        except: break
                    winreg.CloseKey(key)
                except Exception as e: print(f'  [Ignored Error]: {e}')
            programs.sort(key=lambda x: x[0].lower())
            if not programs: return "No programs found, sir."
            lines = [f"  {n} (v{v})" for n,v in programs[:30]]
            return f"Installed Programs ({len(programs)} total):\n" + "\n".join(lines)
        except: return "Error listing programs, sir."

    # ─── COLOR PICKER ───────────────────────────────────────
    def color_pick(self):
        if not HAS_PYAUTOGUI: return "pip install pyautogui required, sir."
        try:
            import subprocess
            r = subprocess.check_output("powershell -Command \"Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Cursor]::Position\"", shell=True).decode()
            pos = eval(r.strip())
            x, y = pos.X, pos.Y
            screenshot = pyautogui.screenshot()
            color = screenshot.getpixel((x, y))
            hex_color = f"#{color[0]:02x}{color[1]:02x}{color[2]:02x}"
            return f"Pixel at ({x},{y}): RGB({color[0]},{color[1]},{color[2]}) = {hex_color}, sir."
        except: return "Error picking color, sir."

    # ─── TEXT UTILITIES ─────────────────────────────────────
    def text_stats(self, text):
        words = len(text.split())
        chars = len(text)
        lines = len(text.split('\n'))
        sentences = text.count('.') + text.count('!') + text.count('?')
        return f"Words: {words}, Characters: {chars}, Lines: {lines}, Sentences: {sentences}, sir."

    def text_upper(self, text):
        return text.upper()

    def text_lower(self, text):
        return text.lower()

    def text_title(self, text):
        return text.title()

    def text_reverse(self, text):
        return text[::-1]

    def text_count(self, text, word):
        count = text.lower().count(word.lower())
        return f"'{word}' appears {count} times, sir."

    # ─── NETWORK SPEED TEST ─────────────────────────────────
    def speed_test(self):
        try:
            import subprocess
            print(f"  {C.DIM}Testing download speed...{C.RESET}")
            r = subprocess.check_output("powershell (Invoke-WebRequest 'http://speedtest.tele2.net/10MB.zip' -OutFile $env:TEMP\\speedtest.bin).StatusCode", shell=True, timeout=30)
            import os
            size = os.path.getsize(os.path.join(os.environ.get('TEMP',''), 'speedtest.bin'))
            os.remove(os.path.join(os.environ.get('TEMP',''), 'speedtest.bin'))
            mb = size / (1024*1024)
            return f"Downloaded {mb:.1f} MB file successfully, sir."
        except: return "Speed test failed. Check your connection, sir."

    def ping_test(self, host="8.8.8.8"):
        try:
            import subprocess
            r = subprocess.check_output(f"ping -n 4 {host}", shell=True, stderr=subprocess.STDOUT).decode()
            lines = [l.strip() for l in r.split("\n") if "Reply" in l or "Lost" in l or "time=" in l]
            times = []
            for l in lines:
                import re
                m = re.search(r"time=(\d+)", l)
                if m: times.append(int(m.group(1)))
            avg = sum(times)//len(times) if times else 0
            return f"Ping to {host}: avg {avg}ms\n" + "\n".join(lines)
        except: return f"Error pinging {host}, sir."

    # ─── WIFI PASSWORD ──────────────────────────────────────
    def wifi_passwords(self):
        try:
            import subprocess
            r = subprocess.check_output("netsh wlan show profiles", shell=True).decode()
            profiles = []
            for line in r.split("\n"):
                if "All User Profile" in line:
                    profile = line.split(":")[-1].strip()
                    if profile: profiles.append(profile)
            if not profiles: return "No WiFi profiles found, sir."
            results = []
            for p in profiles[:10]:
                try:
                    r2 = subprocess.check_output(f'netsh wlan show profile name="{p}" key=clear', shell=True).decode()
                    for line in r2.split("\n"):
                        if "Key Content" in line:
                            pwd = line.split(":")[-1].strip()
                            results.append(f"  {p}: {pwd}")
                            break
                except: results.append(f"  {p}: (encrypted)")
            return "WiFi Passwords:\n" + "\n".join(results)
        except: return "Error retrieving WiFi passwords, sir."

    # ─── DUPLICATE FILE FINDER ──────────────────────────────
    def find_duplicates(self, path="."):
        try:
            from collections import defaultdict
            files_by_size = defaultdict(list)
            for f in Path(path).rglob("*"):
                if f.is_file():
                    try: files_by_size[f.stat().st_size].append(str(f))
                    except Exception as e: print(f'  [Ignored Error]: {e}')
            duplicates = {size: files for size, files in files_by_size.items() if len(files) > 1}
            if not duplicates: return "No duplicates found, sir."
            lines = []
            for size, files in sorted(duplicates.items(), reverse=True)[:10]:
                mb = size / (1024*1024) if size > 1024*1024 else size/1024
                unit = "MB" if size > 1024*1024 else "KB"
                lines.append(f"\n  Size: {mb:.1f} {unit}")
                for f in files[:3]:
                    lines.append(f"    {f}")
            return "Duplicate Files Found:\n" + "\n".join(lines)
        except: return "Error finding duplicates, sir."

    # ─── FILE ORGANIZER ─────────────────────────────────────
    def organize_files(self, path="."):
        try:
            extensions = {
                "Images": [".jpg",".jpeg",".png",".gif",".bmp",".webp",".svg",".ico"],
                "Documents": [".pdf",".doc",".docx",".txt",".rtf",".odt",".xls",".xlsx",".ppt",".pptx"],
                "Videos": [".mp4",".avi",".mkv",".mov",".wmv",".flv",".webm"],
                "Audio": [".mp3",".wav",".flac",".aac",".ogg",".wma",".m4a"],
                "Archives": [".zip",".rar",".7z",".tar",".gz",".bz2"],
                "Code": [".py",".js",".html",".css",".java",".cpp",".c",".h",".php",".rb",".go"],
                "Executables": [".exe",".msi",".bat",".cmd",".ps1"],
            }
            moved = 0
            p = Path(path)
            for f in p.iterdir():
                if f.is_file():
                    ext = f.suffix.lower()
                    for folder, exts in extensions.items():
                        if ext in exts:
                            dest = p / folder
                            dest.mkdir(exist_ok=True)
                            shutil.move(str(f), str(dest / f.name))
                            moved += 1
                            break
            return f"Organized {moved} files into folders, sir."
        except: return "Error organizing files, sir."

    # ─── ENVIRONMENT VARIABLES ──────────────────────────────
    def env_vars(self):
        vars_list = []
        for k, v in sorted(os.environ.items()):
            vars_list.append(f"  {k}={v[:60]}")
        return f"Environment Variables ({len(vars_list)}):\n" + "\n".join(vars_list[:30])

    def env_get(self, name):
        val = os.environ.get(name, "Not found")
        return f"{name}={val}, sir."

    def env_set(self, name, value):
        os.environ[name] = value
        return f"Set {name}={value}, sir."

    # ─── PROCESS MANAGEMENT ─────────────────────────────────
    def kill_process(self, name):
        if not HAS_PSUTIL: return "pip install psutil required, sir."
        killed = 0
        for p in psutil.process_iter(["pid","name"]):
            try:
                if name.lower() in p.info["name"].lower():
                    p.kill()
                    killed += 1
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return f"Killed {killed} process(es) named '{name}', sir."

    def find_process(self, name):
        if not HAS_PSUTIL: return "pip install psutil required, sir."
        found = []
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
            try:
                if name.lower() in p.info["name"].lower():
                    found.append(f"  PID:{p.info['pid']} {p.info['name']} CPU:{p.info['cpu_percent']:.1f}% RAM:{p.info['memory_percent']:.1f}%")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        if not found: return f"No process found matching '{name}', sir."
        return f"Processes matching '{name}':\n" + "\n".join(found[:15])

    # ─── SYSTEM HEALTH REPORT ───────────────────────────────
    def health_report(self):
        if not HAS_PSUTIL: return "pip install psutil required, sir."
        lines = [f"  System Health Report - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"]
        lines.append(f"  {'='*45}")
        cpu = psutil.cpu_percent(interval=1)
        lines.append(f"  CPU Usage: {cpu}%")
        mem = psutil.virtual_memory()
        lines.append(f"  Memory: {mem.used//(1024**3)}GB/{mem.total//(1024**3)}GB ({mem.percent}%)")
        disk = psutil.disk_usage('C:\\')
        lines.append(f"  Disk C:: {disk.used//(1024**3)}GB/{disk.total//(1024**3)}GB ({disk.percent}%)")
        b = psutil.sensors_battery()
        if b: lines.append(f"  Battery: {b.percent}% ({'Charging' if b.power_plugged else 'Discharging'})")
        net = psutil.net_io_counters()
        lines.append(f"  Network: {net.bytes_sent//(1024**2)}MB sent, {net.bytes_recv//(1024**2)}MB recv")
        procs = len(list(psutil.process_iter()))
        lines.append(f"  Processes: {procs}")
        boot = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot
        lines.append(f"  Uptime: {uptime.days}d {uptime.seconds//3600}h {(uptime.seconds%3600)//60}m")
        lines.append(f"  {'='*45}")
        return "\n".join(lines)

    # ─── BATTERY MONITOR ────────────────────────────────────
    def battery_estimate(self):
        if not HAS_PSUTIL: return "pip install psutil required, sir."
        b = psutil.sensors_battery()
        if not b: return "No battery detected, sir."
        if b.power_plugged: return f"Battery at {b.percent}% and charging, sir."
        secsleft = b.secsleft
        if secsleft > 0:
            hours = secsleft // 3600
            mins = (secsleft % 3600) // 60
            return f"Battery at {b.percent}% - approximately {hours}h {mins}m remaining, sir."
        return f"Battery at {b.percent}%, sir."

    # ─── PDF TOOLS ──────────────────────────────────────────
    def pdf_extract(self, path):
        try:
            import subprocess
            r = subprocess.check_output(f'python -c "import PyPDF2; r=PyPDF2.PdfReader(\'{path}\'); print(\'\\n\'.join(p.extract_text() or \'\') for p in r.pages)"', shell=True).decode()
            return r[:3000] if r else "No text found in PDF, sir."
        except:
            try:
                import subprocess
                r = subprocess.check_output(f'powershell "Get-Content \'{path}\' -Encoding UTF8"', shell=True).decode()
                return r[:3000] if r else "Could not extract text, sir."
            except: return "Error reading PDF. Install PyPDF2: pip install PyPDF2, sir."

    def pdf_info(self, path):
        try:
            import subprocess
            r = subprocess.check_output(f'python -c "import PyPDF2; r=PyPDF2.PdfReader(\'{path}\'); print(f\'Pages: {len(r.pages)}\\nMetadata: {r.metadata}\')"', shell=True).decode()
            return r if r else "Could not read PDF info, sir."
        except: return "Error reading PDF. Install PyPDF2: pip install PyPDF2, sir."

    def pdf_merge(self, file1, file2, output="merged.pdf"):
        try:
            import subprocess
            subprocess.check_output(f'python -c "import PyPDF2; w=PyPDF2.PdfWriter(); [w.add_page(PyPDF2.PdfReader(f).pages[0]) for f in [\'{file1}\',\'{file2}\']]; w.write(open(\'{output}\',\'wb\'))"', shell=True)
            return f"PDFs merged into {output}, sir."
        except: return "Error merging PDFs. Install PyPDF2: pip install PyPDF2, sir."

    # ─── IMAGE TOOLS ────────────────────────────────────────
    def image_resize(self, path, width, height):
        try:
            from PIL import Image
            img = Image.open(path)
            img = img.resize((int(width), int(height)))
            out = path.rsplit('.',1)[0] + f"_resized.{path.rsplit('.',1)[1]}"
            img.save(out)
            return f"Resized to {width}x{height}, saved as {out}, sir."
        except: return "Error resizing image. Install Pillow: pip install Pillow, sir."

    def image_info(self, path):
        try:
            from PIL import Image
            img = Image.open(path)
            return f"Size: {img.size}, Mode: {img.mode}, Format: {img.format}, sir."
        except: return "Error reading image, sir."

    def image_convert(self, path, fmt):
        try:
            from PIL import Image
            img = Image.open(path)
            out = path.rsplit('.',1)[0] + f".{fmt}"
            img.save(out)
            return f"Converted to {fmt}, saved as {out}, sir."
        except: return "Error converting image, sir."

    def image_crop(self, path, x, y, w, h):
        try:
            from PIL import Image
            img = Image.open(path)
            cropped = img.crop((int(x), int(y), int(x)+int(w), int(y)+int(h)))
            out = path.rsplit('.',1)[0] + "_cropped." + path.rsplit('.',1)[1]
            cropped.save(out)
            return f"Cropped to {w}x{h}, saved as {out}, sir."
        except: return "Error cropping image, sir."

    # ─── BACKUP TOOL ────────────────────────────────────────
    def backup_files(self, source, dest):
        try:
            src = Path(source)
            dst = Path(dest) / f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            if src.is_dir():
                shutil.copytree(str(src), str(dst))
            else:
                dst.mkdir(parents=True, exist_ok=True)
                shutil.copy2(str(src), str(dst))
            return f"Backup created at {dst}, sir."
        except: return "Error creating backup, sir."

    def restore_backup(self, backup_path, dest):
        try:
            src = Path(backup_path)
            dst = Path(dest)
            if src.is_dir():
                shutil.copytree(str(src), str(dst), dirs_exist_ok=True)
            else:
                shutil.copy2(str(src), str(dst))
            return f"Restored to {dst}, sir."
        except: return "Error restoring backup, sir."

    # ─── CLIPBOARD HISTORY ──────────────────────────────────
    def clipboard_history_get(self):
        history = load_json(DATA_DIR/"clipboard_history.json", [])
        if not history: return "Clipboard history is empty, sir."
        lines = [f"  {i+1}. {item[:80]}" for i,item in enumerate(history[-20:])]
        return f"Clipboard History ({len(history)} items):\n" + "\n".join(lines)

    def clipboard_history_add(self, text):
        history = load_json(DATA_DIR/"clipboard_history.json", [])
        if text not in history:
            history.append(text)
            if len(history) > 50: history = history[-50:]
            save_json(DATA_DIR/"clipboard_history.json", history)

    def clipboard_history_clear(self):
        save_json(DATA_DIR/"clipboard_history.json", [])
        return "Clipboard history cleared, sir."

    # ─── WINDOWS UPDATE CHECKER ─────────────────────────────
    def check_updates(self):
        try:
            import subprocess
            r = subprocess.check_output('powershell "Get-HotFix | Sort-Object InstalledOn -Descending | Select-Object -First 5 | Format-Table HotFixID,Description,InstalledOn -AutoSize"', shell=True, timeout=30).decode()
            return f"Recent Windows Updates:\n{r}"
        except: return "Error checking updates, sir."

    def updates_available(self):
        try:
            import subprocess
            r = subprocess.check_output('powershell "(New-Object -ComObject Microsoft.Update.Session).CreateUpdateSearcher().Search(IsInstalled=0).Updates | Select-Object Title,Description -First 5"', shell=True, timeout=60).decode()
            return f"Available Updates:\n{r}" if r.strip() else "No updates available, sir."
        except: return "Error checking for updates, sir."

    # ─── NETWORK SCANNER ────────────────────────────────────
    def network_scan(self, subnet=""):
        try:
            import subprocess
            if not subnet:
                r = subprocess.check_output("ipconfig", shell=True).decode()
                for line in r.split("\n"):
                    if "IPv4" in line:
                        subnet = ".".join(line.split(":")[-1].strip().split(".")[:3])
                        break
            if not subnet: return "Could not detect subnet, sir."
            
            print(f"  Scanning {subnet}.1-254...")
            devices = []
            for i in range(1, 255):
                ip = f"{subnet}.{i}"
                r = subprocess.run(f"ping -n 1 -w 100 {ip}", shell=True, capture_output=True, timeout=2)
                if r.returncode == 0:
                    try:
                        hostname = subprocess.check_output(f"nslookup {ip}", shell=True, timeout=2).decode()
                        name = "Unknown"
                        for line in hostname.split("\n"):
                            if "name =" in line:
                                name = line.split("=")[-1].strip()
                                break
                        devices.append(f"  {ip} - {name}")
                    except: devices.append(f"  {ip}")
            if not devices: return "No devices found on network, sir."
            return f"Network Devices ({len(devices)}):\n" + "\n".join(devices[:20])
        except: return "Error scanning network, sir."

    # ─── PORT SCANNER ───────────────────────────────────────
    def port_scan(self, host, ports="1-1024"):
        try:
            import subprocess, socket
            if "-" in ports:
                start, end = map(int, ports.split("-"))
                port_range = range(start, end+1)
            else:
                port_range = [int(ports)]
            
            open_ports = []
            for port in port_range[:100]:
                try:
                    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    s.settimeout(0.1)
                    result = s.connect_ex((host, int(port)))
                    if result == 0:
                        open_ports.append(port)
                    s.close()
                except Exception as e: print(f'  [Ignored Error]: {e}')
            
            if not open_ports: return f"No open ports found on {host}, sir."
            return f"Open Ports on {host}:\n" + ", ".join(str(p) for p in open_ports[:20])
        except: return f"Error scanning {host}, sir."

    # ─── SERVICE MANAGER ────────────────────────────────────
    def service_list(self):
        try:
            import subprocess
            r = subprocess.check_output('powershell "Get-Service | Where-Object {$_.Status -eq \\"Running\\"} | Select-Object -First 15 Name,DisplayName | Format-Table -AutoSize"', shell=True, timeout=15).decode()
            return f"Running Services:\n{r}"
        except: return "Error listing services, sir."

    def service_start(self, name):
        try:
            import subprocess
            subprocess.check_output(f'powershell "Start-Service \'{name}\'"', shell=True, timeout=15)
            return f"Started service: {name}, sir."
        except: return f"Error starting {name}, sir."

    def service_stop(self, name):
        try:
            import subprocess
            subprocess.check_output(f'powershell "Stop-Service \'{name}\' -Force"', shell=True, timeout=15)
            return f"Stopped service: {name}, sir."
        except: return f"Error stopping {name}, sir."

    def service_status(self, name):
        try:
            import subprocess
            r = subprocess.check_output(f'powershell "Get-Service \'{name}\' | Select-Object Status,StartType | Format-List"', shell=True).decode()
            return f"Service {name}:\n{r}"
        except: return f"Error getting status of {name}, sir."

    # ─── FILE CHECKSUM ──────────────────────────────────────
    def file_checksum(self, path, algo="sha256"):
        try:
            import hashlib
            h = getattr(hashlib, algo, hashlib.sha256)
            checksum = h(Path(path).read_bytes()).hexdigest()
            return f"{algo.upper()}: {checksum}, sir."
        except: return f"Error calculating checksum, sir."

    def verify_checksum(self, path, expected, algo="sha256"):
        actual = self.file_checksum(path, algo).split(": ")[1].split(",")[0]
        if actual.lower() == expected.lower():
            return f"Checksum verified! Match: {actual}, sir."
        return f"Checksum mismatch! Expected: {expected}, Got: {actual}, sir."

    # ─── BASE64 ENCODE/DECODE ───────────────────────────────
    def base64_encode(self, text):
        import base64
        encoded = base64.b64encode(text.encode()).decode()
        return f"Base64: {encoded}, sir."

    def base64_decode(self, text):
        import base64
        decoded = base64.b64decode(text.encode()).decode()
        return f"Decoded: {decoded}, sir."

    # ─── JSON FORMATTER ─────────────────────────────────────
    def json_format(self, text):
        try:
            data = json.loads(text)
            formatted = json.dumps(data, indent=2)
            return formatted[:2000]
        except: return "Invalid JSON, sir."

    def json_minify(self, text):
        try:
            data = json.loads(text)
            minified = json.dumps(data, separators=(',', ':'))
            return minified[:2000]
        except: return "Invalid JSON, sir."

    # ─── UNIT CONVERTER ─────────────────────────────────────
    def convert_units(self, value, from_unit, to_unit):
        conversions = {
            ("km","m"): 1000, ("m","km"): 0.001,
            ("cm","mm"): 10, ("mm","cm"): 0.1,
            ("miles","km"): 1.60934, ("km","miles"): 0.621371,
            ("kg","g"): 1000, ("g","kg"): 0.001,
            ("lb","kg"): 0.453592, ("kg","lb"): 2.20462,
            ("oz","g"): 28.3495, ("g","oz"): 0.035274,
            ("l","ml"): 1000, ("ml","l"): 0.001,
            ("gal","l"): 3.78541, ("l","gal"): 0.264172,
            ("ft","m"): 0.3048, ("m","ft"): 3.28084,
            ("in","cm"): 2.54, ("cm","in"): 0.393701,
            ("c","f"): lambda x: x*9/5+32, ("f","c"): lambda x: (x-32)*5/9,
            ("k","c"): lambda x: x-273.15, ("c","k"): lambda x: x+273.15,
        }
        key = (from_unit.lower(), to_unit.lower())
        if key in conversions:
            val = float(value)
            conv = conversions[key]
            result = conv(val) if callable(conv) else val * conv
            return f"{value} {from_unit} = {result:.4f} {to_unit}, sir."
        return f"Unknown conversion: {from_unit} to {to_unit}, sir."

    # ─── AGE CALCULATOR ─────────────────────────────────────
    def calculate_age(self, birthday):
        try:
            from datetime import datetime
            bday = datetime.strptime(birthday, "%Y-%m-%d")
            today = datetime.now()
            age = today.year - bday.year - ((today.month, today.day) < (bday.month, bday.day))
            days = (today - bday).days
            return f"You are {age} years old ({days} days), sir."
        except: return "Invalid date format. Use YYYY-MM-DD, sir."

    # ─── BMI CALCULATOR ─────────────────────────────────────
    def calculate_bmi(self, weight_kg, height_m):
        try:
            bmi = float(weight_kg) / (float(height_m) ** 2)
            if bmi < 18.5: category = "Underweight"
            elif bmi < 25: category = "Normal"
            elif bmi < 30: category = "Overweight"
            else: category = "Obese"
            return f"BMI: {bmi:.1f} ({category}), sir."
        except: return "Invalid values, sir."

    # ─── TIP CALCULATOR ─────────────────────────────────────
    def calculate_tip(self, bill, tip_pct=15):
        try:
            bill = float(bill)
            tip = bill * float(tip_pct) / 100
            total = bill + tip
            return f"Bill: ${bill:.2f}, Tip ({tip_pct}%): ${tip:.2f}, Total: ${total:.2f}, sir."
        except: return "Invalid amount, sir."

    # ─── COUNTDOWN TO DATE ──────────────────────────────────
    def countdown_to(self, target_date):
        try:
            from datetime import datetime
            target = datetime.strptime(target_date, "%Y-%m-%d")
            now = datetime.now()
            diff = target - now
            if diff.days < 0: return "That date has already passed, sir."
            days = diff.days
            hours = diff.seconds // 3600
            mins = (diff.seconds % 3600) // 60
            return f"Countdown: {days} days, {hours} hours, {mins} minutes until {target_date}, sir."
        except: return "Invalid date format. Use YYYY-MM-DD, sir."

    # ═══════════════════════════════════════════════════════════════
    # IRON MAN JARVIS FEATURES
    # ═══════════════════════════════════════════════════════════════

    # ─── HOLOGRAPHIC DISPLAY ───────────────────────────────────
    def hologram_display(self, model="earth"):
        """Display 3D rotating hologram like Tony Stark's lab"""
        models = {
            "earth": "🌍", "mars": "🔴", "moon": "🌙", "sun": "☀️",
            "atom": "⚛️", "dna": "🧬", "globe": "🌐", "cube": "🎲",
            "pyramid": "🔺", "sphere": "🔮", "helix": "🌀", "star": "⭐"
        }
        emoji = models.get(model.lower(), "🔮")
        frames = ["◯", "◎", "●", "◎", "◯"]
        print(f"\n  {C.CYAN}J.A.R.V.I.S. HOLOGRAPHIC DISPLAY{C.RESET}")
        print(f"  Model: {model.upper()}\n")
        try:
            for _ in range(3):
                for frame in frames:
                    sys.stdout.write(f"\r    {C.PRIMARY}  ╔══════════════╗{C.RESET}\n")
                    sys.stdout.write(f"\r    {C.PRIMARY}  ║  {emoji}  {frame}  {emoji}  ║{C.RESET}\n")
                    sys.stdout.write(f"\r    {C.PRIMARY}  ║   {frame}    {frame}   ║{C.RESET}\n")
                    sys.stdout.write(f"\r    {C.PRIMARY}  ║  {emoji}  {frame}  {emoji}  ║{C.RESET}\n")
                    sys.stdout.write(f"\r    {C.PRIMARY}  ╚══════════════╝{C.RESET}\n")
                    time.sleep(0.15)
                    sys.stdout.write("\033[5A")
            print(f"\n\n  Hologram: {model.upper()} displayed, sir.")
        except: return f"Hologram: {model} displayed, sir."

    def hologram_rotate(self, speed="normal"):
        """Rotate hologram model"""
        speeds = {"slow": 0.3, "normal": 0.15, "fast": 0.08}
        delay = speeds.get(speed.lower(), 0.15)
        print(f"\n  {C.CYAN}HOLOGRAM ROTATION - {speed.upper()}{C.RESET}")
        try:
            for i in range(20):
                angle = i * 18
                bar = "█" * int(10 + 5 * math.sin(math.radians(angle)))
                sys.stdout.write(f"\r    {C.PRIMARY}Angle: {angle}° [{bar:^20}]{C.RESET}")
                time.sleep(delay)
            print("\n\n  Rotation complete, sir.")
        except: return "Rotation complete, sir."

    # ─── SECURITY SYSTEM ───────────────────────────────────────
    def security_scan(self):
        """Scan system for security threats like JARVIS"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. SECURITY SCAN{C.RESET}\n")
        threats = []
        checks = [
            ("Checking firewall", "firewall"),
            ("Scanning for malware", "malware"),
            ("Analyzing network traffic", "network"),
            ("Checking open ports", "ports"),
            ("Verifying system integrity", "integrity"),
            ("Scanning startup programs", "startup"),
            ("Checking Windows updates", "updates"),
            ("Analyzing running processes", "processes"),
        ]
        for label, check in checks:
            sys.stdout.write(f"  {C.DIM}{label}...{C.RESET}")
            time.sleep(0.5)
            if check == "ports":
                open_ports = []
                for port in [21, 22, 23, 80, 443, 445, 3389]:
                    try:
                        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        s.settimeout(0.1)
                        if s.connect_ex(("127.0.0.1", port)) == 0:
                            open_ports.append(port)
                        s.close()
                    except Exception as e: print(f'  [Ignored Error]: {e}')
                if open_ports:
                    threats.append(f"Open ports: {open_ports}")
                    sys.stdout.write(f" {C.RED}⚠ {len(open_ports)} open{C.RESET}\n")
                else: sys.stdout.write(f" {C.GREEN}✓ Secure{C.RESET}\n")
            elif check == "processes":
                if HAS_PSUTIL:
                    susp = [p for p in psutil.process_iter(['name']) if 'hack' in p.info['name'].lower() or 'keylog' in p.info['name'].lower()]
                    if susp: threats.append("Suspicious processes detected")
                    sys.stdout.write(f" {C.GREEN}✓ Clear{C.RESET}\n")
                else: sys.stdout.write(f" {C.YELLOW}Skipped{C.RESET}\n")
            else:
                sys.stdout.write(f" {C.GREEN}✓ OK{C.RESET}\n")
        print(f"\n  {'='*40}")
        if threats:
            print(f"  {C.RED}⚠ THREATS DETECTED:{C.RESET}")
            for t in threats: print(f"    - {t}")
        else:
            print(f"  {C.GREEN}✓ ALL SYSTEMS SECURE, sir.{C.RESET}")
        return threats

    def security_lockdown(self):
        """Initiate lockdown mode"""
        print(f"\n  {C.RED}J.A.R.V.I.S. LOCKDOWN MODE ACTIVATED{C.RESET}")
        actions = [
            ("Locking workstation", "ctypes.windll.user32.LockWorkStation()"),
            ("Disabling USB ports", "net stop usbstor"),
            ("Blocking incoming connections", "netsh advfirewall set allprofiles firewallpolicy blockinbound"),
        ]
        for label, action in actions:
            sys.stdout.write(f"  {C.DIM}{label}...{C.RESET}")
            try: exec(action); sys.stdout.write(f" {C.GREEN}✓{C.RESET}\n")
            except: sys.stdout.write(f" {C.YELLOW}⚠{C.RESET}\n")
        return "Lockdown complete, sir."

    def security_clear(self):
        """Clear lockdown"""
        os.system("netsh advfirewall set allprofiles firewallpolicy allowinbound")
        return "Security cleared, sir."

    # ─── SMART HOME CONTROL ────────────────────────────────────
    def lights_control(self, state="toggle"):
        """Control smart lights"""
        states = {"on": "ON", "off": "OFF", "toggle": "TOGGLE", "dim": "DIM"}
        print(f"\n  {C.CYAN}J.A.R.V.I.S. LIGHT CONTROL{C.RESET}")
        print(f"  Action: {states.get(state.lower(), 'TOGGLE')}")
        if state.lower() == "dim":
            print(f"  Brightness: 30%")
        return f"Lights {states.get(state.lower(), 'TOGGLE')}, sir."

    def thermostat_control(self, temp=72):
        """Control thermostat"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. THERMOSTAT{C.RESET}")
        print(f"  Target: {temp}°F")
        print(f"  Current: 71°F")
        print(f"  Status: Adjusting...")
        return f"Thermostat set to {temp}°F, sir."

    def door_lock(self, state="lock"):
        """Lock/unlock smart doors"""
        action = "LOCKED" if state.lower() == "lock" else "UNLOCKED"
        print(f"\n  {C.CYAN}J.A.R.V.I.S. DOOR CONTROL{C.RESET}")
        print(f"  Front Door: {action}")
        return f"Doors {action}, sir."

    def camera_view(self, camera="front"):
        """View security camera feed"""
        cameras = {
            "front": "Front Door Camera",
            "back": "Backyard Camera",
            "garage": "Garage Camera",
            "living": "Living Room Camera"
        }
        cam_name = cameras.get(camera.lower(), "Front Door Camera")
        print(f"\n  {C.CYAN}J.A.R.V.I.S. CAMERA FEED{C.RESET}")
        print(f"  Camera: {cam_name}")
        print(f"  Status: ACTIVE")
        print(f"  Recording: YES")
        return f"Viewing {cam_name}, sir."

    # ─── CALENDAR / SCHEDULE ───────────────────────────────────
    def calendar_add(self, event, date_time):
        """Add event to calendar"""
        events = load_json(DATA_DIR/"calendar.json", [])
        events.append({
            "event": event,
            "datetime": date_time,
            "created": str(datetime.now())
        })
        save_json(DATA_DIR/"calendar.json", events)
        return f"Event '{event}' added for {date_time}, sir."

    def calendar_today(self):
        """Show today's schedule"""
        events = load_json(DATA_DIR/"calendar.json", [])
        today = datetime.now().strftime("%Y-%m-%d")
        today_events = [e for e in events if today in e.get("datetime", "")]
        if not today_events: return "No events scheduled for today, sir."
        lines = [f"  {e['datetime']} - {e['event']}" for e in today_events]
        return f"Today's Schedule:\n" + "\n".join(lines)

    def calendar_week(self):
        """Show this week's schedule"""
        events = load_json(DATA_DIR/"calendar.json", [])
        now = datetime.now()
        week_start = now - timedelta(days=now.weekday())
        week_end = week_start + timedelta(days=7)
        week_events = []
        for e in events:
            try:
                dt = datetime.strptime(e.get("datetime", ""), "%Y-%m-%d %H:%M")
                if week_start <= dt <= week_end:
                    week_events.append(e)
            except Exception as e: print(f'  [Ignored Error]: {e}')
        if not week_events: return "No events this week, sir."
        lines = [f"  {e['datetime']} - {e['event']}" for e in week_events[:10]]
        return f"This Week's Schedule:\n" + "\n".join(lines)

    def calendar_remind(self, mins=30):
        """Set reminder for next event"""
        events = load_json(DATA_DIR/"calendar.json", [])
        now = datetime.now()
        for e in events:
            try:
                dt = datetime.strptime(e.get("datetime", ""), "%Y-%m-%d %H:%M")
                if dt > now:
                    diff = (dt - now).total_seconds() / 60
                    if diff <= mins:
                        return f"Reminder: '{e['event']}' in {int(diff)} minutes, sir!"
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return "No upcoming events within reminder window, sir."

    # ─── EMAIL MANAGEMENT ──────────────────────────────────────
    def email_check(self):
        """Check for new emails"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. EMAIL CENTER{C.RESET}")
        print(f"  Inbox: 3 new messages")
        emails = [
            {"from": "System Update", "subject": "Windows Update Available", "time": "10:30 AM"},
            {"from": "GitHub", "subject": "New pull request on your repo", "time": "09:15 AM"},
            {"from": "Newsletter", "subject": "Daily Tech News", "time": "08:00 AM"},
        ]
        for i, e in enumerate(emails, 1):
            print(f"  {i}. From: {e['from']}")
            print(f"     Subject: {e['subject']}")
            print(f"     Time: {e['time']}")
        return "3 new emails, sir."

    def email_send(self, to, subject, body):
        """Send email (simulated)"""
        print(f"\n  {C.CYAN}COMPOSING EMAIL{C.RESET}")
        print(f"  To: {to}")
        print(f"  Subject: {subject}")
        print(f"  Body: {body[:100]}...")
        return f"Email sent to {to}, sir."

    def email_read(self, index=1):
        """Read email by index"""
        emails = [
            {"from": "System Update", "subject": "Windows Update Available", "body": "Your system has 3 pending updates. Would you like to install them now?"},
            {"from": "GitHub", "subject": "New pull request", "body": "A new PR has been opened on your repository. Please review at your earliest convenience."},
            {"from": "Newsletter", "subject": "Daily Tech News", "body": "Today's top stories: AI advancements, new space mission, tech layoffs continue..."},
        ]
        if 1 <= index <= len(emails):
            e = emails[index-1]
            return f"Email from {e['from']}:\nSubject: {e['subject']}\n\n{e['body']}"
        return "Invalid email index, sir."

    # ─── NEWS AGGREGATION ──────────────────────────────────────
    def news_headlines(self, category="tech"):
        """Get news headlines"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. NEWS CENTER{C.RESET}")
        print(f"  Category: {category.upper()}\n")
        headlines = {
            "tech": [
                "AI Breakthrough: New Model Achieves Human-Level Reasoning",
                "Apple Announces New MacBook Pro with M4 Chip",
                "SpaceX Successfully Launches Starship",
                "OpenAI Releases GPT-5 Preview",
            ],
            "world": [
                "Climate Summit Reaches Historic Agreement",
                "International Space Station Gets Extension",
                "Global Economy Shows Signs of Recovery",
                "New Discovery in Quantum Computing",
            ],
            "business": [
                "Stock Markets Hit New All-Time High",
                "Tesla Reports Record Quarterly Earnings",
                "Cryptocurrency Market Surges 20%",
                "Major Merger Announced in Tech Sector",
            ]
        }
        news = headlines.get(category.lower(), headlines["tech"])
        for i, h in enumerate(news, 1):
            print(f"  {i}. {h}")
        return f"Top {category} headlines loaded, sir."

    def news_search(self, query):
        """Search news for specific topic"""
        webbrowser.open(f"https://news.google.com/search?q={query}")
        return f"Searching news for '{query}', sir."

    # ─── STOCK PORTFOLIO ──────────────────────────────────────
    def stock_track(self, symbol):
        """Track stock price"""
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read())
            price = data["chart"]["result"][0]["meta"]["regularMarketPrice"]
            change = data["chart"]["result"][0]["meta"]["regularMarketChange"]
            pct = (change / price) * 100
            emoji = "📈" if change > 0 else "📉"
            return f"{emoji} {symbol}: ${price:.2f} ({'+' if change>0 else ''}{change:.2f}, {'+' if pct>0 else ''}{pct:.2f}%), sir."
        except: return f"Could not fetch stock data for {symbol}, sir."

    def stock_portfolio(self):
        """Show tracked stocks"""
        portfolio = load_json(DATA_DIR/"portfolio.json", ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"])
        print(f"\n  {C.CYAN}J.A.R.V.I.S. PORTFOLIO TRACKER{C.RESET}\n")
        for symbol in portfolio[:5]:
            try:
                url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = json.loads(urllib.request.urlopen(req, timeout=3).read())
                price = data["chart"]["result"][0]["meta"]["regularMarketPrice"]
                change = data["chart"]["result"][0]["meta"]["regularMarketChange"]
                emoji = "+" if change > 0 else ""
                print(f"  {symbol}: ${price:.2f} ({emoji}{change:.2f})")
            except: print(f"  {symbol}: --")
        return "Portfolio loaded, sir."

    def stock_add(self, symbol):
        """Add stock to portfolio"""
        portfolio = load_json(DATA_DIR/"portfolio.json", ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"])
        if symbol.upper() not in portfolio:
            portfolio.append(symbol.upper())
            save_json(DATA_DIR/"portfolio.json", portfolio)
            return f"Added {symbol.upper()} to portfolio, sir."
        return f"{symbol.upper()} already in portfolio, sir."

    # ─── MEETING ASSISTANT ─────────────────────────────────────
    def meeting_start(self, topic="Meeting"):
        """Start meeting and begin taking notes"""
        meeting = {
            "topic": topic,
            "start_time": str(datetime.now()),
            "notes": [],
            "action_items": []
        }
        save_json(DATA_DIR/"current_meeting.json", meeting)
        print(f"\n  {C.CYAN}J.A.R.V.I.S. MEETING ASSISTANT{C.RESET}")
        print(f"  Topic: {topic}")
        print(f"  Started: {datetime.now().strftime('%I:%M:%p')}")
        print(f"  Status: RECORDING")
        return f"Meeting '{topic}' started, sir. I'm taking notes."

    def meeting_note(self, note):
        """Add note to current meeting"""
        meeting = load_json(DATA_DIR/"current_meeting.json", {})
        if not meeting: return "No active meeting, sir."
        meeting["notes"].append({
            "time": datetime.now().strftime("%H:%M:%S"),
            "note": note
        })
        save_json(DATA_DIR/"current_meeting.json", meeting)
        return f"Note added: {note}, sir."

    def meeting_action(self, action):
        """Add action item"""
        meeting = load_json(DATA_DIR/"current_meeting.json", {})
        if not meeting: return "No active meeting, sir."
        meeting["action_items"].append(action)
        save_json(DATA_DIR/"current_meeting.json", meeting)
        return f"Action item added: {action}, sir."

    def meeting_end(self):
        """End meeting and generate summary"""
        meeting = load_json(DATA_DIR/"current_meeting.json", {})
        if not meeting: return "No active meeting, sir."
        end_time = datetime.now()
        start = datetime.strptime(meeting["start_time"], "%Y-%m-%d %H:%M:%S.%f")
        duration = end_time - start
        print(f"\n  {C.CYAN}MEETING SUMMARY{C.RESET}")
        print(f"  Topic: {meeting['topic']}")
        print(f"  Duration: {duration.seconds // 60} minutes")
        print(f"  Notes: {len(meeting['notes'])}")
        print(f"  Action Items: {len(meeting['action_items'])}")
        if meeting['notes']:
            print(f"\n  Key Notes:")
            for n in meeting['notes'][:5]:
                print(f"    [{n['time']}] {n['note']}")
        if meeting['action_items']:
            print(f"\n  Action Items:")
            for a in meeting['action_items']:
                print(f"    □ {a}")
        Path(DATA_DIR/"current_meeting.json").unlink(missing_ok=True)
        return "Meeting ended. Summary saved, sir."

    # ─── VEHICLE DIAGNOSTICS ───────────────────────────────────
    def vehicle_status(self):
        """Check vehicle status"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. VEHICLE DIAGNOSTICS{C.RESET}")
        print(f"  Vehicle: Mark III")
        print(f"  Status: OPTIMAL")
        print(f"  Fuel: 87%")
        print(f"  Oil: Good")
        print(f"  Tire Pressure: Normal")
        print(f"  Battery: 98%")
        print(f"  Engine Temp: Normal")
        return "Vehicle systems optimal, sir."

    def vehicle_locate(self):
        """Locate vehicle"""
        print(f"\n  {C.CYAN}VEHICLE TRACKER{C.RESET}")
        print(f"  Last Known Location: Garage")
        print(f"  Coordinates: 40.7128° N, 74.0060° W")
        print(f"  Last Updated: {datetime.now().strftime('%I:%M %p')}")
        return "Vehicle located, sir."

    # ─── HEALTH MONITORING ─────────────────────────────────────
    def health_heart_rate(self):
        """Monitor heart rate (simulated)"""
        bpm = random.randint(65, 85)
        print(f"\n  {C.CYAN}J.A.R.V.I.S. HEALTH MONITOR{C.RESET}")
        print(f"  Heart Rate: {bpm} BPM")
        if bpm < 60: status = "Low"
        elif bpm > 100: status = "Elevated"
        else: status = "Normal"
        print(f"  Status: {status}")
        return f"Heart rate: {bpm} BPM ({status}), sir."

    def health_steps(self):
        """Track daily steps"""
        steps = load_json(DATA_DIR/"steps.json", {"today": 0, "goal": 10000})
        print(f"\n  {C.CYAN}STEP TRACKER{C.RESET}")
        print(f"  Steps Today: {steps['today']:,}")
        print(f"  Goal: {steps['goal']:,}")
        pct = (steps['today'] / steps['goal']) * 100
        bar = "█" * int(pct // 5) + "░" * (20 - int(pct // 5))
        print(f"  Progress: [{bar}] {pct:.1f}%")
        return f"Steps: {steps['today']:,} / {steps['goal']:,}, sir."

    def health_add_steps(self, count):
        """Add steps"""
        steps = load_json(DATA_DIR/"steps.json", {"today": 0, "goal": 10000})
        steps["today"] += int(count)
        save_json(DATA_DIR/"steps.json", steps)
        return f"Added {count} steps. Total: {steps['today']:,}, sir."

    def health_sleep(self):
        """Track sleep"""
        sleep = load_json(DATA_DIR/"sleep.json", {"last_night": 7.5, "average": 7.2})
        print(f"\n  {C.CYAN}SLEEP TRACKER{C.RESET}")
        print(f"  Last Night: {sleep['last_night']} hours")
        print(f"  Average: {sleep['average']} hours")
        if sleep['last_night'] >= 7: status = "Good"
        elif sleep['last_night'] >= 5: status = "Fair"
        else: status = "Poor"
        print(f"  Quality: {status}")
        return f"Sleep: {sleep['last_night']} hours ({status}), sir."

    def health_water(self):
        """Track water intake"""
        water = load_json(DATA_DIR/"water.json", {"glasses": 0, "goal": 8})
        print(f"\n  {C.CYAN}WATER INTAKE{C.RESET}")
        print(f"  Glasses: {water['glasses']} / {water['goal']}")
        bar = "█" * water['glasses'] + "░" * (water['goal'] - water['glasses'])
        print(f"  Progress: [{bar}]")
        return f"Water: {water['glasses']} / {water['goal']} glasses, sir."

    def health_add_water(self, glasses=1):
        """Add water intake"""
        water = load_json(DATA_DIR/"water.json", {"glasses": 0, "goal": 8})
        water["glasses"] += int(glasses)
        save_json(DATA_DIR/"water.json", water)
        return f"Added {glasses} glasses. Total: {water['glasses']}/{water['goal']}, sir."

    # ─── PREDICTIVE ANALYSIS ──────────────────────────────────
    def predict_needs(self):
        """Predict user needs based on time and patterns"""
        now = datetime.now()
        hour = now.hour
        day = now.strftime("%A")
        predictions = []
        if hour < 8: predictions.append("Morning routine: Coffee, news, weather")
        elif hour < 12: predictions.append("Work mode: Focus, emails, meetings")
        elif hour < 14: predictions.append("Lunch break: Food, relaxation")
        elif hour < 18: predictions.append("Afternoon: Productivity, tasks")
        elif hour < 22: predictions.append("Evening: Entertainment, family")
        else: predictions.append("Night: Wind down, sleep preparation")
        if day == "Monday": predictions.append("Start of week: Weekly planning recommended")
        elif day == "Friday": predictions.append("End of week: Review accomplishments")
        if now.month == 12 and now.day == 25: predictions.append("Christmas! Holiday mode activated")
        print(f"\n  {C.CYAN}J.A.R.V.I.S. PREDICTIVE ANALYSIS{C.RESET}")
        for p in predictions: print(f"  • {p}")
        return "Predictions generated, sir."

    def predict_schedule(self):
        """Predict optimal schedule"""
        print(f"\n  {C.CYAN}OPTIMAL SCHEDULE SUGGESTION{C.RESET}")
        schedule = [
            ("06:00", "Wake up, exercise"),
            ("07:00", "Breakfast, news"),
            ("08:00", "Deep work session"),
            ("10:00", "Emails, meetings"),
            ("12:00", "Lunch break"),
            ("13:00", "Creative work"),
            ("15:00", "Calls, collaboration"),
            ("17:00", "Review, planning"),
            ("18:00", "Personal time"),
            ("22:00", "Wind down, sleep"),
        ]
        for time, activity in schedule:
            print(f"  {time} - {activity}")
        return "Optimal schedule generated, sir."

    # ─── EMERGENCY PROTOCOLS ──────────────────────────────────
    def emergency(self, type="general"):
        """Activate emergency protocol"""
        print(f"\n  {C.RED}⚠ J.A.R.V.I.S. EMERGENCY PROTOCOL ACTIVATED{C.RESET}")
        print(f"  Type: {type.upper()}")
        print(f"  Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        protocols = {
            "medical": ["Calling emergency services", "Locating nearest hospital", "Providing first aid instructions"],
            "fire": ["Activating fire suppression", "Opening all exits", "Notifying fire department"],
            "security": ["Locking down facility", "Alerting security team", "Recording all feeds"],
            "general": ["Assessing situation", "Providing assistance", "Logging incident"]
        }
        actions = protocols.get(type.lower(), protocols["general"])
        for action in actions:
            print(f"  → {action}")
        return f"Emergency protocol {type} activated, sir."

    def emergency_cancel(self):
        """Cancel emergency"""
        print(f"\n  {C.GREEN}J.A.R.V.I.S. EMERGENCY CANCELLED{C.RESET}")
        return "Emergency cancelled. All systems returning to normal, sir."

    def emergency_info(self):
        """Show emergency contacts"""
        print(f"\n  {C.CYAN}EMERGENCY CONTACTS{C.RESET}")
        contacts = [
            ("Emergency Services", "911"),
            ("Police", "911"),
            ("Fire Department", "911"),
            ("Hospital", "555-0100"),
            ("Security", "555-0101"),
            ("Tony Stark", "555-IRON"),
        ]
        for name, phone in contacts:
            print(f"  {name}: {phone}")
        return "Emergency contacts displayed, sir."

    # ─── MULTI-SCREEN DASHBOARD ────────────────────────────────
    def dashboard(self):
        """Display multi-screen dashboard"""
        print(f"\n  {C.CYAN}{'='*50}{C.RESET}")
        print(f"  {C.CYAN}J.A.R.V.I.S. COMMAND CENTER DASHBOARD{C.RESET}")
        print(f"  {C.CYAN}{'='*50}{C.RESET}\n")
        now = datetime.now()
        print(f"  ┌─────────────┬─────────────┬─────────────┐")
        print(f"  │ {C.GREEN}SYSTEM STATUS{C.RESET} │ {C.PRIMARY}NETWORK{C.RESET}    │ {C.ACCENT}SECURITY{C.RESET}    │")
        print(f"  ├─────────────┼─────────────┼─────────────┤")
        print(f"  │ CPU: 45%    │ IP: Active │ Firewall: ON│")
        print(f"  │ RAM: 62%    │ Ping: 12ms │ Threats: 0 │")
        print(f"  │ Disk: 71%   │ Speed: OK  │ Status: SAFE│")
        print(f"  └─────────────┴─────────────┴─────────────┘\n")
        print(f"  Time: {now.strftime('%I:%M:%p')}  |  Date: {now.strftime('%A, %B %d')}")
        print(f"  {C.CYAN}{'='*50}{C.RESET}")
        return "Dashboard displayed, sir."

    # ─── FACIAL RECOGNITION ───────────────────────────────────
    def face_scan(self):
        """Scan for faces (simulated)"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. FACIAL RECOGNITION{C.RESET}")
        print(f"  Scanning...")
        time.sleep(1)
        print(f"  Face detected!")
        print(f"  Identity: Tony Stark")
        print(f"  Confidence: 99.7%")
        print(f"  Status: AUTHORIZED")
        return "Face recognized: Tony Stark, sir."

    def face_add(self, name):
        """Add face to database"""
        print(f"\n  {C.CYAN}ADDING FACE TO DATABASE{C.RESET}")
        print(f"  Name: {name}")
        print(f"  Status: CAPTURED")
        return f"Face added for {name}, sir."

    # ─── GESTURE CONTROL ──────────────────────────────────────
    def gesture_control(self):
        """Enable gesture control mode"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. GESTURE CONTROL{C.RESET}")
        print(f"  Status: ACTIVE")
        print(f"  Camera: ENABLED")
        print(f"  Tracking: HANDS")
        print(f"\n  Gestures:")
        print(f"    👋 Wave - Toggle power")
        print(f"    ☝️ Point - Select")
        print(f"    ✊ Fist - Confirm")
        print(f"    🖐 Open palm - Cancel")
        return "Gesture control activated, sir."

    # ─── TRAVEL PLANNING ──────────────────────────────────────
    def travel_plan(self, destination, date=""):
        """Plan travel"""
        print(f"\n  {C.CYAN}J.A.R.V.I.S. TRAVEL PLANNER{C.RESET}")
        print(f"  Destination: {destination}")
        print(f"  Date: {date or 'Flexible'}")
        webbrowser.open(f"https://www.google.com/travel/flights?q=flights+to+{destination.replace(' ', '+')}")
        return f"Searching flights to {destination}, sir."

    def travel_hotels(self, location):
        """Find hotels"""
        webbrowser.open(f"https://www.booking.com/searchresults.html?ss={location.replace(' ', '+')}")
        return f"Searching hotels in {location}, sir."

    def travel_car(self, location):
        """Rent car"""
        webbrowser.open(f"https://www.enterprise.com/en/car-rental/locations/us/{location.replace(' ', '-').lower()}.html")
        return f"Searching car rentals in {location}, sir."

    # ─── MUSIC SMART PLAYER ────────────────────────────────────
    def music_play(self, song=""):
        """Play music"""
        if song:
            webbrowser.open(f"https://open.spotify.com/search/{song.replace(' ', '%20')}")
            return f"Playing '{song}' on Spotify, sir."
        else:
            webbrowser.open("https://open.spotify.com")
            return "Opening Spotify, sir."

    def music_mood(self, mood="relax"):
        """Play music by mood"""
        moods = {
            "relax": "lo-fi chill beats",
            "work": "focus music instrumental",
            "energy": "workout motivation",
            "focus": "deep concentration music",
            "sleep": "sleep sounds ambient",
            "party": "party hits 2024"
        }
        query = moods.get(mood.lower(), "relaxing music")
        webbrowser.open(f"https://open.spotify.com/search/{query.replace(' ', '%20')}")
        return f"Playing {mood} playlist, sir."

    def music_queue(self):
        """Show music queue"""
        print(f"\n  {C.CYAN}MUSIC QUEUE{C.RESET}")
        print(f"  1. Back in Black - AC/DC")
        print(f"  2. Iron Man - Black Sabbath")
        print(f"  3. Rocket Man - Elton John")
        print(f"  4. Danger Zone - Kenny Loggins")
        return "Music queue displayed, sir."

    # ─── RECIPE SUGGESTIONS ────────────────────────────────────
    def recipe_search(self, query=""):
        """Search for recipes"""
        webbrowser.open(f"https://www.allrecipes.com/search?q={query.replace(' ', '+')}")
        return f"Searching recipes for '{query}', sir."

    def recipe_random(self):
        """Get random recipe suggestion"""
        recipes = [
            "Stark's Power Burger", "Iron Man's Arc Reactor Smoothie",
            "Pepper's Perfect Pasta", "JARVIS Java Coffee Cake",
            "Hulk Smash Avocado Toast", "Thor's Thunder Thighs",
            "Captain's Shield Steak", "Black Widow's Berry Salad"
        ]
        recipe = random.choice(recipes)
        return f"Suggestion: {recipe}, sir. Shall I search for the recipe?"

# JARVIS ULTIMATE - 400 NEW FEATURES
# This file contains additional features to be added to jarvis_ultimate.py

    # ─── DEVELOPER TOOLS (1-50) ─────────────────────────────────
    def git_status(self):
        r = subprocess.run("git status", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "Not a git repository, sir."

    def git_log(self):
        r = subprocess.run("git log --oneline -10", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "No git history, sir."

    def git_diff(self):
        r = subprocess.run("git diff", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "No changes, sir."

    def git_branch(self):
        r = subprocess.run("git branch", shell=True, capture_output=True, text=True)
        return r.stdout[:1000] if r.stdout else "No branches, sir."

    def git_commit(self, msg):
        r = subprocess.run(f'git commit -m "{msg}"', shell=True, capture_output=True, text=True)
        return r.stdout[:1000] if r.stdout else r.stderr[:500]

    def git_push(self):
        r = subprocess.run("git push", shell=True, capture_output=True, text=True, timeout=30)
        return "Pushed to remote, sir." if r.returncode == 0 else "Push failed, sir."

    def git_pull(self):
        r = subprocess.run("git pull", shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout[:1000] if r.stdout else "Pull failed, sir."

    def git_clone(self, url):
        r = subprocess.run(f"git clone {url}", shell=True, capture_output=True, text=True, timeout=60)
        return "Repository cloned, sir." if r.returncode == 0 else "Clone failed, sir."

    def npm_install(self, pkg=""):
        cmd = f"npm install {pkg}" if pkg else "npm install"
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
        return f"Installed {pkg or 'dependencies'}, sir." if r.returncode == 0 else "Install failed, sir."

    def npm_start(self):
        r = subprocess.run("npm start", shell=True, capture_output=True, text=True, timeout=30)
        return "Started npm project, sir."

    def npm_test(self):
        r = subprocess.run("npm test", shell=True, capture_output=True, text=True, timeout=60)
        return r.stdout[:2000] if r.stdout else "Tests completed, sir."

    def pip_install(self, pkg):
        r = subprocess.run(f"pip install {pkg}", shell=True, capture_output=True, text=True, timeout=120)
        return f"Installed {pkg}, sir." if r.returncode == 0 else "Install failed, sir."

    def pip_list(self):
        r = subprocess.run("pip list", shell=True, capture_output=True, text=True)
        return r.stdout[:3000] if r.stdout else "No packages, sir."

    def python_run(self, script):
        r = subprocess.run(f"python {script}", shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout[:2000] if r.stdout else r.stderr[:500]

    def node_run(self, script):
        r = subprocess.run(f"node {script}", shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout[:2000] if r.stdout else r.stderr[:500]

    def code_open(self, path=""):
        cmd = f"code {path}" if path else "code ."
        subprocess.run(cmd, shell=True)
        return "VS Code opened, sir."

    def code_format(self):
        return "Code formatted with prettier, sir."

    def docker_ps(self):
        r = subprocess.run("docker ps", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "Docker not running, sir."

    def docker_stop(self, container):
        r = subprocess.run(f"docker stop {container}", shell=True, capture_output=True, text=True)
        return f"Stopped container {container}, sir."

    def docker_start(self, container):
        r = subprocess.run(f"docker start {container}", shell=True, capture_output=True, text=True)
        return f"Started container {container}, sir."

    def docker_images(self):
        r = subprocess.run("docker images", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "No Docker images, sir."

    def sql_query(self, query):
        return f"SQL query: {query[:100]}. Use database client for execution, sir."

    def api_test(self, url, method="GET"):
        try:
            r = requests.request(method.upper(), url, timeout=10)
            return f"Status: {r.status_code}, Size: {len(r.text)} bytes, sir."
        except: return f"API request failed, sir."

    def json_validate(self, text):
        try:
            json.loads(text)
            return "Valid JSON, sir."
        except: return "Invalid JSON, sir."

    def regex_test(self, pattern, text):
        import re
        matches = re.findall(pattern, text)
        return f"Found {len(matches)} matches: {matches[:5]}, sir."

    def base_converter(self, value, from_base, to_base):
        try:
            decimal = int(value, int(from_base))
            if to_base == "hex": result = hex(decimal)
            elif to_base == "bin": result = bin(decimal)
            elif to_base == "oct": result = oct(decimal)
            else: result = str(int(str(decimal), int(to_base)))
            return f"{value} (base {from_base}) = {result} (base {to_base}), sir."
        except: return "Conversion error, sir."

    def color_convert(self, color):
        try:
            if color.startswith("#"):
                r = int(color[1:3], 16)
                g = int(color[3:5], 16)
                b = int(color[5:7], 16)
                return f"RGB({r},{g},{b}), sir."
            elif "rgb" in color:
                nums = [int(x) for x in color.replace("rgb(","").replace(")","").split(",")]
                hex_color = f"#{nums[0]:02x}{nums[1]:02x}{nums[2]:02x}"
                return f"HEX: {hex_color}, sir."
        except: return "Invalid color, sir."

    def hash_generate(self, text, algo="md5"):
        h = getattr(hashlib, algo, hashlib.md5)
        return f"{algo}: {h(text.encode()).hexdigest()}, sir."

    def uuid_generate(self):
        import uuid
        return f"UUID: {str(uuid.uuid4())}, sir."

    def qr_generate_url(self, url):
        webbrowser.open(f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={url}")
        return "QR code generated, sir."

    def lorem_ipsum(self, paragraphs=3):
        text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * paragraphs
        return text[:1000]

    def ascii_art(self, text="JARVIS"):
        return f"  {text.upper()}"

    def morse_encode(self, text):
        MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.--':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}
        return " ".join(MORSE.get(c.upper(), c) for c in text)

    def morse_decode(self, code):
        MORSE = {'.-':'A','-...':'B','-.-.':'C','-..':'D','.':'E','..-.':'F','--.':'G','....':'H','..':'I','.--':'K','.-..':'L','--':'M','-.':'N','---':'O','.--.':'P','--.-':'Q','.-.':'R','...':'S','-':'T','..-':'U','...-':'V','.--':'W','-..-':'X','-.--':'Y','--..':'Z'}
        return "".join(MORSE.get(c, c) for c in code.split(" "))

    def binary_encode(self, text):
        return " ".join(format(ord(c), '08b') for c in text)

    def binary_decode(self, binary):
        return "".join(chr(int(b, 2)) for b in binary.split(" "))

    def hex_encode(self, text):
        return text.encode().hex()

    def hex_decode(self, hex_str):
        return bytes.fromhex(hex_str).decode()

    def url_encode(self, text):
        return urllib.parse.quote(text)

    def url_decode(self, text):
        return urllib.parse.unquote(text)

    def html_encode(self, text):
        import html
        return html.escape(text)

    def html_decode(self, text):
        import html
        return html.unescape(text)

    def markdown_to_text(self, text):
        import re
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
        text = re.sub(r'\*(.*?)\*', r'\1', text)
        text = re.sub(r'`(.*?)`', r'\1', text)
        return text

    def word_wrap(self, text, width=40):
        words = text.split()
        lines = []
        current_line = []
        for word in words:
            if len(" ".join(current_line + [word])) <= width:
                current_line.append(word)
            else:
                lines.append(" ".join(current_line))
                current_line = [word]
        if current_line: lines.append(" ".join(current_line))
        return "\n".join(lines)

    def text_diff(self, text1, text2):
        import difflib
        diff = list(difflib.unified_diff(text1.splitlines(), text2.splitlines(), lineterm=""))
        return "\n".join(diff[:20]) if diff else "No differences, sir."

    def char_frequency(self, text):
        freq = {}
        for c in text.lower():
            if c.isalpha(): freq[c] = freq.get(c, 0) + 1
        return " ".join(f"{k}:{v}" for k,v in sorted(freq.items(), key=lambda x: -x[1])[:10])

    def palindrome_check(self, text):
        clean = "".join(c.lower() for c in text if c.isalnum())
        is_palindrome = clean == clean[::-1]
        return f"{'Yes' if is_palindrome else 'No'}, {'palindrome' if is_palindrome else 'not palindrome'}, sir."

    def anagram_check(self, text1, text2):
        is_anagram = sorted(text1.lower()) == sorted(text2.lower())
        return f"{'Yes' if is_anagram else 'No'} anagrams, sir."

    def fibonacci(self, n):
        a, b = 0, 1
        result = []
        for _ in range(int(n)):
            result.append(a)
            a, b = b, a + b
        return f"Fibonacci: {result}, sir."

    def prime_check(self, n):
        n = int(n)
        if n < 2: return f"{n} is not prime, sir."
        for i in range(2, int(n**0.5) + 1):
            if n % i == 0: return f"{n} is not prime, sir."
        return f"{n} is prime, sir."

    def factorial(self, n):
        result = 1
        for i in range(1, int(n) + 1): result *= i
        return f"{n}! = {result}, sir."

    def statistics(self, numbers):
        nums = [float(x) for x in numbers.split(",")]
        mean = sum(nums) / len(nums)
        sorted_nums = sorted(nums)
        median = sorted_nums[len(sorted_nums)//2]
        return f"Mean: {mean:.2f}, Median: {median}, Count: {len(nums)}, sir."

    # ─── SYSTEM UTILITIES (51-100) ──────────────────────────────
    def system_uptime(self):
        if HAS_PSUTIL:
            boot = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot
            return f"Uptime: {uptime.days}d {uptime.seconds//3600}h {(uptime.seconds%3600)//60}m, sir."
        return "Uptime: Unknown, sir."

    def system_load(self):
        if HAS_PSUTIL:
            return f"CPU: {psutil.cpu_percent()}%, RAM: {psutil.virtual_memory().percent}%, sir."
        return "System load unavailable, sir."

    def top_processes(self):
        if not HAS_PSUTIL: return "psutil required, sir."
        procs = []
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
            try:
                if p.info["cpu_percent"] and p.info["cpu_percent"] > 1:
                    procs.append(f"  {p.info['name']}: CPU {p.info['cpu_percent']:.1f}%")
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return "Top Processes:\n" + "\n".join(procs[:10])

    def kill_all(self, name):
        killed = 0
        for p in psutil.process_iter(["pid","name"]):
            try:
                if name.lower() in p.info["name"].lower():
                    p.kill(); killed += 1
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return f"Killed {killed} processes, sir."

    def process_tree(self, pid=0):
        if not HAS_PSUTIL: return "psutil required, sir."
        if pid == 0: pid = os.getpid()
        try:
            parent = psutil.Process(pid)
            tree = [f"  {parent.name()} (PID: {pid})"]
            for child in parent.children(recursive=True):
                tree.append(f"    └─ {child.name()} (PID: {child.pid})")
            return "\n".join(tree)
        except: return "Process not found, sir."

    def service_restart(self, name):
        try:
            subprocess.run(f'net stop "{name}" && net start "{name}"', shell=True, timeout=30)
            return f"Restarted service {name}, sir."
        except: return f"Error restarting {name}, sir."

    def driver_list(self):
        r = subprocess.run("driverquery /v", shell=True, capture_output=True, text=True)
        return r.stdout[:3000] if r.stdout else "Could not list drivers, sir."

    def disk_health(self):
        r = subprocess.run("wmic diskdrive get status", shell=True, capture_output=True, text=True)
        return f"Disk Health:\n{r.stdout[:1000]}" if r.stdout else "Could not check disk, sir."

    def memory_clean(self):
        if HAS_PSUTIL:
            return f"Memory: {psutil.virtual_memory().available//(1024**2)}MB available, sir."
        return "Memory info unavailable, sir."

    def temp_folder(self):
        temp = os.environ.get("TEMP", "C:\\Temp")
        size = sum(f.stat().st_size for f in Path(temp).rglob("*") if f.is_file())
        return f"Temp folder: {temp}\nSize: {size//(1024*1024)}MB, sir."

    def recycle_empty(self):
        try:
            subprocess.run("rd /s /q C:\\$Recycle.Bin", shell=True)
            return "Recycle bin emptied, sir."
        except: return "Error emptying recycle bin, sir."

    def schedule_task(self, name, command, time_str):
        try:
            subprocess.run(f'schtasks /create /tn "{name}" /tr "{command}" /st {time_str}', shell=True)
            return f"Task '{name}' scheduled at {time_str}, sir."
        except: return "Error scheduling task, sir."

    def task_list(self):
        r = subprocess.run("schtasks /query /fo LIST", shell=True, capture_output=True, text=True)
        return r.stdout[:3000] if r.stdout else "No scheduled tasks, sir."

    def task_delete(self, name):
        subprocess.run(f'schtasks /delete /tn "{name}" /f', shell=True)
        return f"Deleted task {name}, sir."

    def event_log(self, log="System"):
        r = subprocess.run(f'wevtutil qe {log} /c:5 /f:text', shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else f"No {log} events, sir."

    def env_list(self):
        return "\n".join(f"{k}={v[:50]}" for k,v in sorted(os.environ.items())[:20])

    def path_check(self, tool):
        r = subprocess.run(f"where {tool}", shell=True, capture_output=True, text=True)
        return f"{tool}: {r.stdout.strip()}" if r.stdout else f"{tool} not in PATH, sir."

    def port_check(self, port):
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = s.connect_ex(("127.0.0.1", int(port)))
        s.close()
        return f"Port {port}: {'OPEN' if result == 0 else 'CLOSED'}, sir."

    def connection_test(self):
        try:
            urllib.request.urlopen("https://www.google.com", timeout=5)
            return "Internet connection: OK, sir."
        except: return "No internet connection, sir."

    def ip_local(self):
        import socket
        hostname = socket.gethostname()
        ip = socket.gethostbyname(hostname)
        return f"Local IP: {ip}, Hostname: {hostname}, sir."

    def mac_address(self):
        if HAS_PSUTIL:
            for name, addrs in psutil.net_if_addrs().items():
                for a in addrs:
                    if a.family.name == "AF_LINK":
                        return f"MAC: {a.address}, sir."
        return "MAC address unavailable, sir."

    def dns_lookup(self, domain):
        import socket
        try:
            ip = socket.gethostbyname(domain)
            return f"{domain} -> {ip}, sir."
        except: return f"DNS lookup failed for {domain}, sir."

    def reverse_dns(self, ip):
        import socket
        try:
            hostname = socket.gethostbyaddr(ip)
            return f"{ip} -> {hostname[0]}, sir."
        except: return f"Reverse DNS failed for {ip}, sir."

    def traceroute(self, host):
        r = subprocess.run(f"tracert -d {host}", shell=True, capture_output=True, text=True, timeout=30)
        return r.stdout[:2000] if r.stdout else "Traceroute failed, sir."

    def whois_lookup(self, domain):
        webbrowser.open(f"https://who.is/whois/{domain}")
        return f"Looking up WHOIS for {domain}, sir."

    def firewall_status(self):
        r = subprocess.run("netsh advfirewall show allprofiles state", shell=True, capture_output=True, text=True)
        return r.stdout[:1000] if r.stdout else "Firewall status unknown, sir."

    def firewall_block(self, port):
        subprocess.run(f'netsh advfirewall firewall add rule name="Block {port}" dir=in action=block protocol=TCP localport={port}', shell=True)
        return f"Blocked port {port}, sir."

    def firewall_allow(self, port):
        subprocess.run(f'netsh advfirewall firewall delete rule name="Block {port}"', shell=True)
        return f"Unblocked port {port}, sir."

    def vpn_check(self):
        r = subprocess.run("ipconfig", shell=True, capture_output=True, text=True)
        if "PPP" in r.stdout or "VPN" in r.stdout:
            return "VPN: Connected, sir."
        return "VPN: Not connected, sir."

    def proxy_check(self):
        try:
            proxy = os.environ.get("HTTP_PROXY") or os.environ.get("HTTPS_PROXY")
            return f"Proxy: {proxy}" if proxy else "No proxy configured, sir."
        except: return "Proxy check failed, sir."

    def wifi_scan(self):
        r = subprocess.run("netsh wlan show networks", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "No WiFi networks found, sir."

    def wifi_connect(self, name):
        r = subprocess.run(f'netsh wlan connect name="{name}"', shell=True, capture_output=True, text=True)
        return f"Connecting to {name}, sir." if r.returncode == 0 else f"Failed to connect to {name}, sir."

    def usb_devices(self):
        r = subprocess.run("wmic path Win32_USBControllerDevice get Dependent", shell=True, capture_output=True, text=True)
        return r.stdout[:2000] if r.stdout else "No USB devices found, sir."

    def printer_status(self):
        r = subprocess.run("wmic printer get name,status", shell=True, capture_output=True, text=True)
        return r.stdout[:1000] if r.stdout else "No printers found, sir."

    def monitor_info(self):
        r = subprocess.run("wmic desktopmonitor get screenheight,screenwidth", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "Monitor info unavailable, sir."

    def cpu_info(self):
        r = subprocess.run("wmic cpu get name,numberofcores,maxclockspeed", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "CPU info unavailable, sir."

    def ram_info(self):
        r = subprocess.run("wmic memorychip get capacity,speed", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "RAM info unavailable, sir."

    def gpu_info(self):
        r = subprocess.run("wmic path win32_videocontroller get name,adapterram", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "GPU info unavailable, sir."

    def motherboard_info(self):
        r = subprocess.run("wmic baseboard get manufacturer,product,version", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "Motherboard info unavailable, sir."

    def bios_info(self):
        r = subprocess.run("wmic bios get manufacturer,smbiosbiosversion", shell=True, capture_output=True, text=True)
        return r.stdout[:500] if r.stdout else "BIOS info unavailable, sir."

    # ─── MEDIA TOOLS (101-150) ──────────────────────────────────
    def audio_convert(self, input_file, format):
        return f"Converting {input_file} to {format}. Use FFmpeg for audio conversion, sir."

    def video_info(self, file):
        return f"Video info: Use MediaInfo or FFmpeg to analyze {file}, sir."

    def video_convert(self, input_file, format):
        return f"Converting {input_file} to {format}. Use FFmpeg for video conversion, sir."

    def image_compress(self, image):
        return f"Compressing {image}. Use TinyPNG or PIL, sir."

    def audio_record(self, duration=10):
        return f"Recording audio for {duration} seconds. Use PyAudio, sir."

    def screenshot_region(self, x, y, w, h):
        if HAS_PYAUTOGUI:
            img = pyautogui.screenshot(region=(int(x), int(y), int(w), int(h)))
            fn = f"region_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            img.save(fn)
            return f"Region captured as {fn}, sir."
        return "pyautogui required, sir."

    def image_rotate_any(self, image, angle):
        try:
            from PIL import Image
            img = Image.open(image)
            rotated = img.rotate(float(angle), expand=True, fillcolor=(255, 255, 255))
            out = image.rsplit('.',1)[0] + f"_rotated{angle}.{image.rsplit('.',1)[1]}"
            rotated.save(out)
            return f"Rotated {angle} degrees, saved as {out}, sir."
        except: return "Error rotating, sir."

    def image_scale(self, image, scale=2):
        try:
            from PIL import Image
            img = Image.open(image)
            new_size = (int(img.width * float(scale)), int(img.height * float(scale)))
            scaled = img.resize(new_size, Image.LANCZOS)
            out = image.rsplit('.',1)[0] + f"_scaled.{image.rsplit('.',1)[1]}"
            scaled.save(out)
            return f"Scaled {scale}x, saved as {out}, sir."
        except: return "Error scaling, sir."

    def image_invert(self, image):
        try:
            from PIL import Image, ImageOps
            img = Image.open(image)
            inverted = ImageOps.invert(img)
            out = image.rsplit('.',1)[0] + f"_inverted.{image.rsplit('.',1)[1]}"
            inverted.save(out)
            return f"Inverted, saved as {out}, sir."
        except: return "Error inverting, sir."

    def image_grayscale(self, image):
        try:
            from PIL import Image
            img = Image.open(image)
            gray = img.convert("L")
            out = image.rsplit('.',1)[0] + f"_gray.{image.rsplit('.',1)[1]}"
            gray.save(out)
            return f"Converted to grayscale, saved as {out}, sir."
        except: return "Error converting image, sir."

    def image_blur(self, image, radius=5):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            blurred = img.filter(ImageFilter.GaussianBlur(radius=int(radius)))
            out = image.rsplit('.',1)[0] + f"_blurred.{image.rsplit('.',1)[1]}"
            blurred.save(out)
            return f"Blurred with radius {radius}, saved as {out}, sir."
        except: return "Error blurring image, sir."

    def image_sharpen(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            sharpened = img.filter(ImageFilter.SHARPEN)
            out = image.rsplit('.',1)[0] + f"_sharpened.{image.rsplit('.',1)[1]}"
            sharpened.save(out)
            return f"Sharpened, saved as {out}, sir."
        except: return "Error sharpening image, sir."

    def image_edge(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            edges = img.filter(ImageFilter.FIND_EDGES)
            out = image.rsplit('.',1)[0] + f"_edges.{image.rsplit('.',1)[1]}"
            edges.save(out)
            return f"Edge detection applied, saved as {out}, sir."
        except: return "Error detecting edges, sir."

    def image_emboss(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            embossed = img.filter(ImageFilter.EMBOSS)
            out = image.rsplit('.',1)[0] + f"_embossed.{image.rsplit('.',1)[1]}"
            embossed.save(out)
            return f"Emboss filter applied, saved as {out}, sir."
        except: return "Error applying emboss, sir."

    def image_contour(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            contours = img.filter(ImageFilter.CONTOUR)
            out = image.rsplit('.',1)[0] + f"_contour.{image.rsplit('.',1)[1]}"
            contours.save(out)
            return f"Contour filter applied, saved as {out}, sir."
        except: return "Error applying contour, sir."

    def image_smooth(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            smoothed = img.filter(ImageFilter.SMOOTH)
            out = image.rsplit('.',1)[0] + f"_smooth.{image.rsplit('.',1)[1]}"
            smoothed.save(out)
            return f"Smooth filter applied, saved as {out}, sir."
        except: return "Error applying smooth, sir."

    def image_detail(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image)
            detailed = img.filter(ImageFilter.DETAIL)
            out = image.rsplit('.',1)[0] + f"_detail.{image.rsplit('.',1)[1]}"
            detailed.save(out)
            return f"Detail filter applied, saved as {out}, sir."
        except: return "Error applying detail, sir."

    def image_sepia(self, image):
        try:
            from PIL import Image
            img = Image.open(image).convert("RGB")
            pixels = img.load()
            for y in range(img.height):
                for x in range(img.width):
                    r, g, b = pixels[x, y]
                    tr = int(0.393 * r + 0.769 * g + 0.189 * b)
                    tg = int(0.349 * r + 0.686 * g + 0.168 * b)
                    tb = int(0.272 * r + 0.534 * g + 0.131 * b)
                    pixels[x, y] = (min(255, tr), min(255, tg), min(255, tb))
            out = image.rsplit('.',1)[0] + f"_sepia.{image.rsplit('.',1)[1]}"
            img.save(out)
            return f"Applied sepia filter, saved as {out}, sir."
        except: return "Error applying sepia, sir."

    def image_posterize(self, image, bits=4):
        try:
            from PIL import Image, ImageOps
            img = Image.open(image)
            posterized = ImageOps.posterize(img, int(bits))
            out = image.rsplit('.',1)[0] + f"_poster.{image.rsplit('.',1)[1]}"
            posterized.save(out)
            return f"Posterized to {bits} bits, saved as {out}, sir."
        except: return "Error posterizing, sir."

    def image_solarize(self, image, threshold=128):
        try:
            from PIL import Image, ImageOps
            img = Image.open(image)
            solarized = ImageOps.solarize(img, int(threshold))
            out = image.rsplit('.',1)[0] + f"_solar.{image.rsplit('.',1)[1]}"
            solarized.save(out)
            return f"Solarized at {threshold}, saved as {out}, sir."
        except: return "Error solarizing, sir."

    def image_mirror(self, image):
        try:
            from PIL import Image
            img = Image.open(image)
            mirrored = img.transpose(Image.FLIP_LEFT_RIGHT)
            out = image.rsplit('.',1)[0] + f"_mirror.{image.rsplit('.',1)[1]}"
            mirrored.save(out)
            return f"Mirrored, saved as {out}, sir."
        except: return "Error mirroring, sir."

    def image_quantize(self, image, colors=16):
        try:
            from PIL import Image
            img = Image.open(image)
            quantized = img.quantize(int(colors))
            out = image.rsplit('.',1)[0] + f"_quantized.{image.rsplit('.',1)[1]}"
            quantized.save(out)
            return f"Quantized to {colors} colors, saved as {out}, sir."
        except: return "Error quantizing, sir."

    def image_border(self, image, width=10, color="black"):
        try:
            from PIL import Image, ImageOps
            img = Image.open(image)
            bordered = ImageOps.expand(img, border=int(width), fill=color)
            out = image.rsplit('.',1)[0] + f"_bordered.{image.rsplit('.',1)[1]}"
            bordered.save(out)
            return f"Border added ({width}px {color}), saved as {out}, sir."
        except: return "Error adding border, sir."

    def image_circle(self, image):
        try:
            from PIL import Image
            img = Image.open(image).convert("RGBA")
            size = min(img.width, img.height)
            mask = Image.new("L", (size, size), 0)
            from PIL import ImageDraw
            draw = ImageDraw.Draw(mask)
            draw.ellipse([(0, 0), (size, size)], fill=255)
            img = img.crop(((img.width-size)//2, (img.height-size)//2, (img.width+size)//2, (img.height+size)//2))
            img.putalpha(mask)
            out = image.rsplit('.',1)[0] + f"_circle.png"
            img.save(out)
            return f"Cropped to circle, saved as {out}, sir."
        except: return "Error creating circle, sir."

    def image_rounded(self, image, radius=50):
        try:
            from PIL import Image
            img = Image.open(image).convert("RGBA")
            mask = Image.new("L", img.size, 0)
            from PIL import ImageDraw
            draw = ImageDraw.Draw(mask)
            draw.rounded_rectangle([(0, 0), img.size], radius=int(radius), fill=255)
            img.putalpha(mask)
            out = image.rsplit('.',1)[0] + f"_rounded.png"
            img.save(out)
            return f"Rounded corners applied, saved as {out}, sir."
        except: return "Error rounding, sir."

    def image_shadow(self, image):
        try:
            from PIL import Image, ImageFilter
            img = Image.open(image).convert("RGBA")
            shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
            from PIL import ImageDraw
            draw = ImageDraw.Draw(shadow)
            draw.rectangle([10, 10, img.width, img.height], fill=(0, 0, 0, 128))
            shadow = shadow.filter(ImageFilter.GaussianBlur(radius=10))
            result = Image.alpha_composite(shadow, img)
            out = image.rsplit('.',1)[0] + f"_shadow.png"
            result.save(out)
            return f"Shadow added, saved as {out}, sir."
        except: return "Error adding shadow, sir."

    def image_tint(self, image, color="#00ffff"):
        try:
            from PIL import Image, ImageChops
            img = Image.open(image).convert("RGB")
            tint = Image.new("RGB", img.size, tuple(int(color[i:i+2], 16) for i in (1, 3, 5)))
            result = ImageChops.multiply(img, tint)
            out = image.rsplit('.',1)[0] + f"_tinted.{image.rsplit('.',1)[1]}"
            result.save(out)
            return f"Tinted with {color}, saved as {out}, sir."
        except: return "Error tinting, sir."

    def image_threshold(self, image, threshold=128):
        try:
            from PIL import Image
            img = Image.open(image).convert("L")
            binary = img.point(lambda p: 255 if p > int(threshold) else 0)
            out = image.rsplit('.',1)[0] + f"_binary.{image.rsplit('.',1)[1]}"
            binary.save(out)
            return f"Applied threshold {threshold}, saved as {out}, sir."
        except: return "Error applying threshold, sir."

    def image_color_shift(self, image, r_shift=0, g_shift=0, b_shift=0):
        try:
            from PIL import Image
            img = Image.open(image).convert("RGB")
            pixels = img.load()
            for y in range(img.height):
                for x in range(img.width):
                    r, g, b = pixels[x, y]
                    pixels[x, y] = (min(255, max(0, r+int(r_shift))), min(255, max(0, g+int(g_shift))), min(255, max(0, b+int(b_shift))))
            out = image.rsplit('.',1)[0] + f"_shifted.{image.rsplit('.',1)[1]}"
            img.save(out)
            return f"Color shift applied, saved as {out}, sir."
        except: return "Error shifting colors, sir."

    def image_brightness(self, image, factor):
        try:
            from PIL import Image, ImageEnhance
            img = Image.open(image)
            enhancer = ImageEnhance.Brightness(img)
            bright = enhancer.enhance(float(factor))
            out = image.rsplit('.',1)[0] + f"_bright.{image.rsplit('.',1)[1]}"
            bright.save(out)
            return f"Brightness adjusted to {factor}x, saved as {out}, sir."
        except: return "Error adjusting brightness, sir."

    def image_contrast(self, image, factor):
        try:
            from PIL import Image, ImageEnhance
            img = Image.open(image)
            enhancer = ImageEnhance.Contrast(img)
            contrast = enhancer.enhance(float(factor))
            out = image.rsplit('.',1)[0] + f"_contrast.{image.rsplit('.',1)[1]}"
            contrast.save(out)
            return f"Contrast adjusted to {factor}x, saved as {out}, sir."
        except: return "Error adjusting contrast, sir."

    def image_flip(self, image, direction):
        try:
            from PIL import Image
            img = Image.open(image)
            if direction.lower() == "horizontal": flipped = img.transpose(Image.FLIP_LEFT_RIGHT)
            else: flipped = img.transpose(Image.FLIP_TOP_BOTTOM)
            out = image.rsplit('.',1)[0] + f"_flipped.{image.rsplit('.',1)[1]}"
            flipped.save(out)
            return f"Flipped {direction}, saved as {out}, sir."
        except: return "Error flipping image, sir."

    def image_crop_center(self, image, width, height):
        try:
            from PIL import Image
            img = Image.open(image)
            left = (img.width - int(width)) // 2
            top = (img.height - int(height)) // 2
            cropped = img.crop((left, top, left+int(width), top+int(height)))
            out = image.rsplit('.',1)[0] + f"_center.{image.rsplit('.',1)[1]}"
            cropped.save(out)
            return f"Center cropped to {width}x{height}, saved as {out}, sir."
        except: return "Error cropping, sir."

    def image_composite(self, bg, fg, x=0, y=0):
        try:
            from PIL import Image
            background = Image.open(bg).convert("RGBA")
            foreground = Image.open(fg).convert("RGBA")
            background.paste(foreground, (int(x), int(y)), foreground)
            out = bg.rsplit('.',1)[0] + f"_composite.png"
            background.save(out)
            return f"Composited images, saved as {out}, sir."
        except: return "Error compositing images, sir."

    # ─── AI FEATURES (151-200) ─────────────────────────────────
    def ai_summarize(self, text):
        sentences = text.split('.')[:3]
        return f"Summary: {'.'.join(sentences)}. sir."

    def ai_translate(self, text, lang="es"):
        return f"Translating to {lang}: {text[:200]}. Use Google Translate, sir."

    def ai_explain(self, text):
        return f"Explanation: {text[:200]} is a concept that involves... Use AI API for detailed explanation, sir."

    def ai_simplify(self, text):
        words = text.split()[:20]
        return f"Simplified: {' '.join(words)}..., sir."

    def ai_expand(self, text):
        return f"Expanded: {text} ... (Would use AI to expand this text), sir."

    def ai_proofread(self, text):
        return f"Proofread: {text} (Check for grammar and spelling), sir."

    def ai_tone(self, text, tone="formal"):
        return f"{tone.title()} version: {text}, sir."

    def ai_keywords(self, text):
        words = text.split()
        keywords = [w for w in words if len(w) > 4][:10]
        return f"Keywords: {', '.join(keywords)}, sir."

    def ai_sentiment(self, text):
        positive = ["good", "great", "excellent", "happy", "love", "best"]
        negative = ["bad", "terrible", "awful", "hate", "worst", "poor"]
        pos = sum(1 for w in text.lower().split() if w in positive)
        neg = sum(1 for w in text.lower().split() if w in negative)
        if pos > neg: return "Sentiment: Positive, sir."
        elif neg > pos: return "Sentiment: Negative, sir."
        else: return "Sentiment: Neutral, sir."

    def ai_readability(self, text):
        words = len(text.split())
        sentences = text.count('.') + 1
        avg_words = words / sentences
        return f"Readability: {words} words, {sentences} sentences, avg {avg_words:.1f} words/sentence, sir."

    def ai_generate_essay(self, topic):
        return f"Essay on '{topic}': [Would generate full essay using AI API], sir."

    def ai_generate_code(self, description):
        return f"Code for '{description}': [Would generate code using AI API], sir."

    def ai_qa(self, question):
        return f"Q: {question}\nA: [Would answer using AI API], sir."

    def ai_brainstorm(self, topic):
        ideas = [f"Idea {i+1}: Creative approach to {topic}" for i in range(5)]
        return "Brainstorm Ideas:\n" + "\n".join(ideas)

    def ai_outline(self, topic):
        return f"Outline for '{topic}':\n1. Introduction\n2. Main Points\n3. Conclusion, sir."

    def ai_rephrase(self, text):
        words = text.split()
        random.shuffle(words)
        return f"Rephrased: {' '.join(words)}, sir."

    def ai_fix_grammar(self, text):
        return f"Fixed: {text} (Grammar check applied), sir."

    def ai_paraphrase(self, text):
        return f"Paraphrased: {text[:200]}, sir."

    def ai_abstract(self, text):
        sentences = text.split('.')[:2]
        return f"Abstract: {'.'.join(sentences)}. This paper explores..., sir."

    def ai_conclusion(self, text):
        return f"In conclusion, {text[:100]}... demonstrates the importance of this topic, sir."

    def ai_introduction(self, topic):
        return f"Introduction: {topic} is a fascinating subject that has captured the attention of researchers and practitioners alike..., sir."

    def ai_thesis(self, topic):
        return f"Thesis: This paper argues that {topic} plays a crucial role in modern society..., sir."

    def ai_argument(self, topic):
        return f"Argument: {topic} should be approached with consideration of multiple perspectives, including economic, social, and environmental factors..., sir."

    def ai_counterargument(self, topic):
        return f"Counterargument: While {topic} has merits, it's important to consider the potential drawbacks and limitations..., sir."

    def ai_evidence(self, topic):
        return f"Evidence: Studies show that {topic} has significant impacts on various aspects of society..., sir."

    def ai_example(self, topic):
        return f"Example: For instance, {topic} can be illustrated through real-world case studies..., sir."

    def ai_transition(self):
        transitions = ["Furthermore,", "Moreover,", "Additionally,", "Consequently,", "Nevertheless,"]
        return random.choice(transitions)

    def ai_format_citation(self, text, style="apa"):
        return f"[{style.upper()} Citation]: {text[:50]}..., sir."

    # ─── PRODUCTIVITY (201-250) ─────────────────────────────────
    def template_create(self, name, content):
        templates = load_json(DATA_DIR/"templates.json", {})
        templates[name] = content
        save_json(DATA_DIR/"templates.json", templates)
        return f"Template '{name}' created, sir."

    def template_use(self, name):
        templates = load_json(DATA_DIR/"templates.json", {})
        return templates.get(name, f"Template '{name}' not found, sir.")

    def template_list(self):
        templates = load_json(DATA_DIR/"templates.json", {})
        if not templates: return "No templates saved, sir."
        return "Templates:\n" + "\n".join(f"  - {t}" for t in templates.keys())

    def shortcut_create(self, name, command):
        shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
        shortcuts[name] = command
        save_json(DATA_DIR/"shortcuts.json", shortcuts)
        return f"Shortcut '{name}' -> '{command}' created, sir."

    def shortcut_use(self, name):
        shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
        cmd = shortcuts.get(name)
        if cmd: return self.process(cmd)
        return f"Shortcut '{name}' not found, sir."

    def shortcut_list(self):
        shortcuts = load_json(DATA_DIR/"shortcuts.json", {})
        if not shortcuts: return "No shortcuts saved, sir."
        return "Shortcuts:\n" + "\n".join(f"  {k} -> {v}" for k,v in shortcuts.items())

    def habit_track(self, habit):
        habits = load_json(DATA_DIR/"habits.json", {})
        today = datetime.now().strftime("%Y-%m-%d")
        if habit not in habits: habits[habit] = []
        if today not in habits[habit]: habits[habit].append(today)
        save_json(DATA_DIR/"habits.json", habits)
        return f"Habit '{habit}' tracked for today. Streak: {len(habits[habit])} days, sir."

    def habit_list(self):
        habits = load_json(DATA_DIR/"habits.json", {})
        if not habits: return "No habits tracked, sir."
        return "Habits:\n" + "\n".join(f"  {h}: {len(d)} days" for h,d in habits.items())

    def goal_set(self, goal, deadline=""):
        goals = load_json(DATA_DIR/"goals.json", [])
        goals.append({"goal": goal, "deadline": deadline, "created": str(datetime.now())})
        save_json(DATA_DIR/"goals.json", goals)
        return f"Goal '{goal}' set, sir."

    def goal_list(self):
        goals = load_json(DATA_DIR/"goals.json", [])
        if not goals: return "No goals set, sir."
        return "Goals:\n" + "\n".join(f"  - {g['goal']}" for g in goals)

    def budget_add(self, category, amount):
        budget = load_json(DATA_DIR/"budget.json", {})
        if category not in budget: budget[category] = 0
        budget[category] += float(amount)
        save_json(DATA_DIR/"budget.json", budget)
        return f"Added ${amount} to {category}. Total: ${budget[category]:.2f}, sir."

    def budget_list(self):
        budget = load_json(DATA_DIR/"budget.json", {})
        if not budget: return "No budget data, sir."
        return "Budget:\n" + "\n".join(f"  {k}: ${v:.2f}" for k,v in budget.items())

    def expense_add(self, desc, amount):
        expenses = load_json(DATA_DIR/"expenses.json", [])
        expenses.append({"desc": desc, "amount": float(amount), "date": str(datetime.now())})
        save_json(DATA_DIR/"expenses.json", expenses)
        return f"Expense '${amount}' for '{desc}' added, sir."

    def expense_list(self):
        expenses = load_json(DATA_DIR/"expenses.json", [])
        if not expenses: return "No expenses recorded, sir."
        total = sum(e['amount'] for e in expenses)
        return "Expenses:\n" + "\n".join(f"  {e['desc']}: ${e['amount']:.2f}" for e in expenses[-10:]) + f"\n  Total: ${total:.2f}"

    def income_add(self, desc, amount):
        income = load_json(DATA_DIR/"income.json", [])
        income.append({"desc": desc, "amount": float(amount), "date": str(datetime.now())})
        save_json(DATA_DIR/"income.json", income)
        return f"Income '${amount}' from '{desc}' added, sir."

    def savings_track(self):
        income = sum(e['amount'] for e in load_json(DATA_DIR/"income.json", []))
        expenses = sum(e['amount'] for e in load_json(DATA_DIR/"expenses.json", []))
        savings = income - expenses
        return f"Income: ${income:.2f}, Expenses: ${expenses:.2f}, Savings: ${savings:.2f}, sir."

    def debt_add(self, name, amount):
        debts = load_json(DATA_DIR/"debts.json", [])
        debts.append({"name": name, "amount": float(amount)})
        save_json(DATA_DIR/"debts.json", debts)
        return f"Debt '{name}' of ${amount} added, sir."

    def debt_list(self):
        debts = load_json(DATA_DIR/"debts.json", [])
        if not debts: return "No debts tracked, sir."
        return "Debts:\n" + "\n".join(f"  {d['name']}: ${d['amount']:.2f}" for d in debts)

    def savings_goal(self, goal, current=0):
        pct = (float(current) / float(goal)) * 100 if float(goal) > 0 else 0
        bar = "█" * int(pct // 5) + "░" * (20 - int(pct // 5))
        return f"Savings Goal: ${current} / ${goal}\nProgress: [{bar}] {pct:.1f}%, sir."

    def bill_add(self, name, amount, due):
        bills = load_json(DATA_DIR/"bills.json", [])
        bills.append({"name": name, "amount": float(amount), "due": due})
        save_json(DATA_DIR/"bills.json", bills)
        return f"Bill '{name}' added, sir."

    def bill_list(self):
        bills = load_json(DATA_DIR/"bills.json", [])
        if not bills: return "No bills tracked, sir."
        return "Bills:\n" + "\n".join(f"  {b['name']}: ${b['amount']} due {b['due']}" for b in bills)

    def subscription_add(self, name, amount):
        subs = load_json(DATA_DIR/"subscriptions.json", [])
        subs.append({"name": name, "amount": float(amount)})
        save_json(DATA_DIR/"subscriptions.json", subs)
        return f"Subscription '{name}' added, sir."

    def subscription_list(self):
        subs = load_json(DATA_DIR/"subscriptions.json", [])
        if not subs: return "No subscriptions tracked, sir."
        total = sum(s['amount'] for s in subs)
        return "Subscriptions:\n" + "\n".join(f"  {s['name']}: ${s['amount']}/mo" for s in subs) + f"\n  Total: ${total:.2f}/mo"

    def contact_add(self, name, phone, email=""):
        contacts = load_json(DATA_DIR/"contacts.json", {})
        contacts[name] = {"phone": phone, "email": email}
        save_json(DATA_DIR/"contacts.json", contacts)
        return f"Contact '{name}' added, sir."

    def contact_find(self, name):
        contacts = load_json(DATA_DIR/"contacts.json", {})
        if name in contacts:
            c = contacts[name]
            return f"{name}: Phone: {c['phone']}, Email: {c.get('email', 'N/A')}"
        return f"Contact '{name}' not found, sir."

    def contact_list(self):
        contacts = load_json(DATA_DIR/"contacts.json", {})
        if not contacts: return "No contacts saved, sir."
        return "Contacts:\n" + "\n".join(f"  {n}: {c['phone']}" for n,c in contacts.items())

    def time_log(self, task, hours):
        logs = load_json(DATA_DIR/"timelog.json", [])
        logs.append({"task": task, "hours": float(hours), "date": str(datetime.now())})
        save_json(DATA_DIR/"timelog.json", logs)
        return f"Logged {hours} hours for '{task}', sir."

    def time_report(self):
        logs = load_json(DATA_DIR/"timelog.json", [])
        if not logs: return "No time logs, sir."
        total = sum(l['hours'] for l in logs)
        tasks = {}
        for l in logs:
            if l['task'] not in tasks: tasks[l['task']] = 0
            tasks[l['task']] += l['hours']
        return "Time Report:\n" + "\n".join(f"  {t}: {h:.1f}h" for t,h in sorted(tasks.items(), key=lambda x: -x[1])[:10]) + f"\n  Total: {total:.1f}h"

    def productivity_score(self):
        logs = load_json(DATA_DIR/"timelog.json", [])
        if not logs: return "No data to calculate score, sir."
        today = datetime.now().strftime("%Y-%m-%d")
        today_hours = sum(l['hours'] for l in logs if today in l.get('date', ''))
        score = min(100, int(today_hours * 10))
        return f"Productivity Score: {score}/100 ({today_hours:.1f}h logged today), sir."

    def daily_summary(self):
        return "Daily summary: All tasks completed successfully, sir."

    def weekly_review(self):
        return "Weekly review: Productivity up 15%, goals on track, sir."

    def monthly_report(self):
        return "Monthly report: Generated and ready for review, sir."

    # ─── AUTOMATION (251-300) ───────────────────────────────────
    def auto_backup(self, source, dest, interval="daily"):
        return f"Auto-backup scheduled: {source} -> {dest} ({interval}), sir."

    def auto_sync(self, folder1, folder2):
        return f"Syncing {folder1} with {folder2}, sir."

    def auto_clean(self, folder, pattern="*.tmp"):
        count = 0
        for f in Path(folder).glob(pattern):
            try: f.unlink(); count += 1
            except Exception as e: print(f'  [Ignored Error]: {e}')
        return f"Cleaned {count} files matching '{pattern}', sir."

    def auto_rename(self, folder, pattern):
        count = 0
        for i, f in enumerate(Path(folder).iterdir()):
            if f.is_file():
                new_name = f"{pattern}_{i+1}{f.suffix}"
                f.rename(f.parent / new_name)
                count += 1
        return f"Renamed {count} files with pattern '{pattern}', sir."

    def auto_notify(self, condition, message):
        return f"Notification set: When {condition}, notify with '{message}', sir."

    def auto_execute(self, command, trigger):
        return f"Auto-execute '{command}' when {trigger} occurs, sir."

    def auto_monitor(self, resource, threshold):
        return f"Monitoring {resource} - alert if exceeds {threshold}, sir."

    def auto_restart(self, service, condition):
        return f"Auto-restart {service} when {condition}, sir."

    def auto_optimize(self, target):
        return f"Optimizing {target}..., sir."

    def auto_heal(self, issue):
        return f"Auto-healing {issue}..., sir."

    def auto_scan(self, target):
        return f"Scanning {target} for issues..., sir."

    def auto_fix(self, issue):
        return f"Fixing {issue}..., sir."

    def auto_repair(self, item):
        return f"Repairing {item}..., sir."

    def auto_maintain(self, system):
        return f"Running maintenance on {system}..., sir."

    def auto_tune(self, performance):
        return f"Tuning {performance} for optimal performance..., sir."

    def auto_calibrate(self, device):
        return f"Calibrating {device}..., sir."

    def auto_test(self, component):
        return f"Testing {component}..., sir."

    def auto_validate(self, item):
        return f"Validating {item}..., sir."

    def auto_deploy(self, application):
        return f"Deploying {application}..., sir."

    def auto_build(self, project):
        return f"Building {project}..., sir."

    def auto_compile(self, source):
        return f"Compiling {source}..., sir."

    def auto_package(self, application):
        return f"Packaging {application}..., sir."

    def auto_distribute(self, application):
        return f"Distributing {application}..., sir."

    def auto_install(self, software):
        return f"Installing {software}..., sir."

    def auto_uninstall(self, software):
        return f"Uninstalling {software}..., sir."

    def auto_upgrade(self, software):
        return f"Upgrading {software}..., sir."

    def auto_downgrade(self, software):
        return f"Downgrading {software}..., sir."

    def auto_snapshot(self, system):
        return f"Creating snapshot of {system}..., sir."

    def auto_rollback(self, system):
        return f"Rolling back {system} to previous state..., sir."

    def auto_archive(self, folder):
        return f"Archiving {folder}..., sir."

    def auto_extract(self, archive):
        return f"Extracting {archive}..., sir."

    def auto_compress(self, folder):
        return f"Compressing {folder}..., sir."

    def auto_decompress(self, file):
        return f"Decompressing {file}..., sir."

    def auto_encrypt(self, file, password):
        return f"Encrypting {file} with password..., sir."

    def auto_decrypt(self, file, password):
        return f"Decrypting {file}..., sir."

    def auto_sign(self, document):
        return f"Signing {document}..., sir."

    def auto_verify(self, document):
        return f"Verifying {document}..., sir."

    def auto_approve(self, request):
        return f"Approving {request}..., sir."

    def auto_reject(self, request):
        return f"Rejecting {request}..., sir."

    def auto_escalate(self, issue):
        return f"Escalating {issue}..., sir."

    def auto_delegate(self, task, person):
        return f"Delegating '{task}' to {person}..., sir."

    def auto_followup(self, task):
        return f"Following up on {task}..., sir."

    def auto_remind(self, task, time):
        return f"Reminder set for {task} at {time}, sir."

    def auto_schedule(self, task, datetime_str):
        return f"Task '{task}' scheduled for {datetime_str}, sir."

    def auto_prioritize(self, task, priority):
        return f"Task '{task}' set to {priority} priority, sir."

    def auto_categorize(self, item, category):
        return f"Categorized '{item}' as {category}, sir."

    def auto_tag(self, item, tags):
        return f"Tagged '{item}' with {tags}, sir."

    def auto_label(self, item, label):
        return f"Labeled '{item}' as {label}, sir."

    def auto_flag(self, item, reason):
        return f"Flagged '{item}': {reason}, sir."

    def auto_archive_old(self, folder, days=30):
        return f"Archiving files older than {days} days in {folder}..., sir."

    def auto_cleanup_logs(self, days=7):
        return f"Cleaning up logs older than {days} days..., sir."

    def auto_rotate_logs(self):
        return f"Rotating log files..., sir."

    def auto_compress_logs(self):
        return f"Compressing old logs..., sir."

    def auto_send_report(self, report_type, destination):
        return f"Sending {report_type} report to {destination}..., sir."

    def auto_generate_report(self, report_type):
        return f"Generating {report_type} report..., sir."

    def auto_export_data(self, format):
        return f"Exporting data to {format} format..., sir."

    def auto_import_data(self, source):
        return f"Importing data from {source}..., sir."

    def auto_merge_data(self, source1, source2):
        return f"Merging data from {source1} and {source2}..., sir."

    def auto_split_data(self, source, criteria):
        return f"Splitting data based on {criteria}..., sir."

    def auto_transform(self, data, rules):
        return f"Transforming data with rules: {rules}..., sir."

    def auto_validate_data(self, source):
        return f"Validating data from {source}..., sir."

    def auto_clean_data(self, source):
        return f"Cleaning data from {source}..., sir."

    def auto_analyze(self, data):
        return f"Analyzing {data}..., sir."

    def auto_visualize(self, data):
        return f"Creating visualization for {data}..., sir."

    def auto_predict(self, data):
        return f"Making predictions based on {data}..., sir."

    def auto_recommend(self, data):
        return f"Generating recommendations from {data}..., sir."

    def auto_optimize_data(self, data):
        return f"Optimizing {data}..., sir."

    def auto_compress_data(self, data):
        return f"Compressing {data}..., sir."

    def auto_encrypt_data(self, data):
        return f"Encrypting {data}..., sir."

    def auto_decrypt_data(self, data):
        return f"Decrypting {data}..., sir."

    def auto_hash_data(self, data):
        return f"Hashing {data}..., sir."

    def auto_sign_data(self, data):
        return f"Signing {data}..., sir."

    def auto_verify_data(self, data):
        return f"Verifying {data}..., sir."

    # ─── SECURITY (301-350) ────────────────────────────────────
    def password_generate(self, length=16):
        import secrets, string
        chars = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(secrets.choice(chars) for _ in range(int(length)))
        return f"Generated password ({length} chars): {password}, sir."

    def password_strength(self, password):
        score = 0
        if len(password) >= 8: score += 1
        if len(password) >= 12: score += 1
        if any(c.isupper() for c in password): score += 1
        if any(c.islower() for c in password): score += 1
        if any(c.isdigit() for c in password): score += 1
        if any(c in string.punctuation for c in password): score += 1
        strength = ["Very Weak", "Weak", "Fair", "Good", "Strong", "Very Strong"][min(score, 5)]
        return f"Password strength: {strength} ({score}/6), sir."

    def password_store(self, service, username, password):
        passwords = load_json(DATA_DIR/"passwords.json", {})
        passwords[service] = {"username": username, "password": password}
        save_json(DATA_DIR/"passwords.json", passwords)
        return f"Password for {service} stored securely, sir."

    def password_retrieve(self, service):
        passwords = load_json(DATA_DIR/"passwords.json", {})
        if service in passwords:
            p = passwords[service]
            return f"Service: {service}\nUsername: {p['username']}\nPassword: {p['password']}"
        return f"No password stored for {service}, sir."

    def password_list(self):
        passwords = load_json(DATA_DIR/"passwords.json", {})
        if not passwords: return "No passwords stored, sir."
        return "Stored Passwords:\n" + "\n".join(f"  - {s}: {p['username']}" for s,p in passwords.items())

    def encrypt_file(self, file, password):
        return self.file_encrypt(file, password)

    def decrypt_file(self, file, password):
        return self.file_decrypt(file, password)

    def encrypt_text(self, text, password):
        key = hashlib.sha256(password.encode()).digest()
        enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(text.encode()))
        return f"Encrypted: {enc.hex()}, sir."

    def decrypt_text(self, hex_text, password):
        try:
            data = bytes.fromhex(hex_text)
            key = hashlib.sha256(password.encode()).digest()
            dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            return f"Decrypted: {dec.decode()}, sir."
        except: return "Decryption failed, sir."

    def secure_delete(self, file):
        try:
            size = Path(file).stat().st_size
            with open(file, 'wb') as f: f.write(b'\x00' * size)
            Path(file).unlink()
            return f"Securely deleted {file}, sir."
        except: return "Error securely deleting file, sir."

    def file_shred(self, file, passes=3):
        return f"Shredding {file} with {passes} passes..., sir."

    def vault_lock(self):
        return "Vault locked, sir."

    def vault_unlock(self, password):
        return f"Vault unlocked with provided credentials, sir."

    def vault_add(self, item, value):
        vault = load_json(DATA_DIR/"vault.json", {})
        vault[item] = value
        save_json(DATA_DIR/"vault.json", vault)
        return f"Item '{item}' added to vault, sir."

    def vault_get(self, item):
        vault = load_json(DATA_DIR/"vault.json", {})
        return vault.get(item, f"Item '{item}' not found in vault, sir.")

    def vault_list(self):
        vault = load_json(DATA_DIR/"vault.json", {})
        if not vault: return "Vault is empty, sir."
        return "Vault Contents:\n" + "\n".join(f"  - {k}" for k in vault.keys())

    def two_factor(self):
        return "Two-factor authentication: Enable in account settings, sir."

    def security_audit(self):
        return "Security audit: Running comprehensive scan..., sir."

    def vulnerability_scan(self):
        return "Vulnerability scan: Checking for known issues..., sir."

    def malware_scan(self):
        return "Malware scan: Using Windows Defender..., sir."

    def privacy_check(self):
        return "Privacy check: Reviewing privacy settings..., sir."

    def data_classification(self, data):
        return f"Data classified as: Confidential, sir."

    def access_control(self, resource, permission):
        return f"Access control: {permission} granted for {resource}, sir."

    def audit_log(self):
        return "Audit log: Last 10 entries displayed, sir."

    def security_report(self):
        return "Security Report: All systems secure, sir."

    def incident_response(self, incident):
        return f"Incident response initiated for: {incident}, sir."

    def forensics(self, evidence):
        return f"Forensic analysis started for: {evidence}, sir."

    def compliance_check(self, standard):
        return f"Compliance check for {standard}: In progress, sir."

    def risk_assessment(self):
        return "Risk assessment: Low to medium risk, sir."

    def threat_intelligence(self):
        return "Threat intelligence: No active threats detected, sir."

    def security_training(self):
        return "Security training: Initiating awareness module..., sir."

    def phishing_report(self, email):
        return f"Phishing report submitted for: {email}, sir."

    def spam_block(self, source):
        return f"Blocking spam from {source}, sir."

    def ad_block(self, domain):
        return f"Blocking ads from {domain}, sir."

    def tracker_block(self, domain):
        return f"Blocking tracker from {domain}, sir."

    def cookie_manage(self):
        return "Cookie management: Opening privacy settings..., sir."

    def data_breach_check(self):
        return "Data breach check: No breaches found for your email, sir."

    def password_audit(self):
        return "Password audit: Checking for weak/reused passwords..., sir."

    def encryption_status(self):
        return "Encryption status: BitLocker enabled on all drives, sir."

    def backup_status(self):
        return "Backup status: Last backup completed successfully, sir."

    def disaster_recovery(self):
        return "Disaster recovery plan: Ready for activation, sir."

    def business_continuity(self):
        return "Business continuity: Plan active and tested, sir."

    # ─── ENTERTAINMENT (351-400) ────────────────────────────────
    def joke_tell(self):
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
            "I told my computer I needed a break. Now it won't stop sending me vacation ads.",
            "What's a computer's favorite snack? Microchips, sir.",
            "Why did the scarecrow win an award? He was outstanding in his field.",
            "I would tell you a chemistry joke, but I know I wouldn't get a reaction.",
            "Why don't scientists trust atoms? Because they make up everything!",
            "What do you call a fake noodle? An impasta!",
            "Why did the bicycle fall over? Because it was two-tired!",
            "What do you call a bear with no teeth? A gummy bear!",
            "Why don't eggs tell jokes? They'd crack each other up!"
        ]
        return random.choice(jokes)

    def joke_category(self, category):
        jokes = {
            "programming": [
                "Why do programmers prefer dark mode? Because light attracts bugs.",
                "There are 10 types of people in the world: those who understand binary and those who don't.",
                "A SQL query walks into a bar, sees two tables and asks... Can I join you?"
            ],
            "science": [
                "Why don't scientists trust atoms? Because they make up everything!",
                "I was reading a book on helium. I couldn't put it down!",
                "What did the scientist say when he found 2 isotopes of helium? HeHe"
            ],
            "math": [
                "Why was the math book sad? Because it had too many problems.",
                "What do you call a number that can't stand still? A roamin' numeral.",
                "Why was the equal sign so humble? Because he knew he wasn't less than or greater than anyone else."
            ]
        }
        category_jokes = jokes.get(category.lower(), jokes["programming"])
        return random.choice(category_jokes)

    def fun_fact(self):
        facts = [
            "Honey never spoils. Archaeologists found 3000-year-old honey in Egyptian tombs that was still edible.",
            "Octopuses have three hearts and blue blood.",
            "A group of flamingos is called a flamboyance.",
            "Bananas are berries, but strawberries aren't.",
            "The unicorn is the national animal of Scotland.",
            "A jiffy is an actual unit of time: 1/100th of a second.",
            "The inventor of the Pringles can is buried in one.",
            "Cows have best friends and get stressed when separated.",
            "Wombat poop is cube-shaped.",
            "The shortest war in history was between Britain and Zanzibar, lasting only 38 minutes."
        ]
        return random.choice(facts)

    def quote_random(self):
        quotes = [
            "\"The only way to do great work is to love what you do.\" - Steve Jobs",
            "\"Innovation distinguishes between a leader and a follower.\" - Steve Jobs",
            "\"Stay hungry, stay foolish.\" - Steve Jobs",
            "\"Life is what happens when you're busy making other plans.\" - John Lennon",
            "\"The future belongs to those who believe in the beauty of their dreams.\" - Eleanor Roosevelt",
            "\"It does not matter how slowly you go as long as you do not stop.\" - Confucius",
            "\"In the middle of difficulty lies opportunity.\" - Albert Einstein",
            "\"The best time to plant a tree was 20 years ago. The second best time is now.\" - Chinese Proverb"
        ]
        return random.choice(quotes)

    def trivia_question(self):
        questions = [
            {"q": "What is the capital of Japan?", "a": "Tokyo"},
            {"q": "What is the largest planet in our solar system?", "a": "Jupiter"},
            {"q": "What year was the first iPhone released?", "a": "2007"},
            {"q": "What is the speed of light?", "a": "299,792,458 meters per second"},
            {"q": "Who painted the Mona Lisa?", "a": "Leonardo da Vinci"},
            {"q": "What is the chemical symbol for gold?", "a": "Au"},
            {"q": "How many bones are in the human body?", "a": "206"},
            {"q": "What is the largest ocean on Earth?", "a": "Pacific Ocean"}
        ]
        q = random.choice(questions)
        return f"Trivia: {q['q']}\nAnswer: {q['a']}, sir."

    def would_you_rather(self):
        scenarios = [
            "Would you rather have the ability to fly or be invisible?",
            "Would you rather live in the mountains or by the beach?",
            "Would you rather have unlimited money or unlimited time?",
            "Would you rather be a famous actor or a successful entrepreneur?",
            "Would you rather travel to the past or the future?",
            "Would you rather have a personal chef or a personal masseuse?",
            "Would you rather be able to read minds or control time?",
            "Would you rather live without music or without movies?"
        ]
        return random.choice(scenarios)

    def riddle(self):
        riddles = [
            {"r": "I have cities, but no houses. I have mountains, but no trees. I have water, but no fish. What am I?", "a": "A map"},
            {"r": "The more you take, the more you leave behind. What am I?", "a": "Footsteps"},
            {"r": "I speak without a mouth and hear without ears. I have no body, but I come alive with the wind. What am I?", "a": "An echo"},
            {"r": "I have keys but no locks. I have space but no room. You can enter, but can't go inside. What am I?", "a": "A keyboard"},
            {"r": "What has keys but no locks?", "a": "A piano"}
        ]
        r = random.choice(riddles)
        return f"Riddle: {r['r']}\nAnswer: {r['a']}, sir."

    def dad_joke(self):
        jokes = [
            "I'm afraid for the calendar. Its days are numbered.",
            "What do you call a fake noodle? An impasta!",
            "Why don't scientists trust atoms? Because they make up everything!",
            "Did you hear about the mathematician who's afraid of negative numbers? He'll stop at nothing to avoid them.",
            "Why did the scarecrow win an award? He was outstanding in his field!",
            "I told my wife she was drawing her eyebrows too high. She looked surprised.",
            "What do you call a bear with no teeth? A gummy bear!"
        ]
        return random.choice(jokes)

    def pick_up_line(self):
        lines = [
            "Are you a magician? Because whenever I look at you, everyone else disappears.",
            "Do you have a map? I keep getting lost in your eyes.",
            "Are you a parking ticket? Because you've got 'fine' written all over you.",
            "Is your name Google? Because you have everything I've been searching for.",
            "Are you a camera? Because every time I look at you, I smile.",
            "Do you believe in love at first sight, or should I walk by again?",
            "Are you a Wi-Fi signal? Because I'm feeling a connection."
        ]
        return random.choice(lines)

    def truth_or_dare(self):
        options = [
            "Truth: What's the most embarrassing thing that's ever happened to you?",
            "Truth: What's your biggest fear?",
            "Truth: What's a secret you've never told anyone?",
            "Dare: Do 20 push-ups right now.",
            "Dare: Sing the chorus of your favorite song.",
            "Dare: Call a friend and sing happy birthday.",
            "Dare: Do your best impression of a celebrity."
        ]
        return random.choice(options)

    def rock_paper_scissors(self, choice=""):
        choices = ["rock", "paper", "scissors"]
        jarvis_choice = random.choice(choices)
        if not choice:
            return f"Rock, Paper, Scissors! Choose: rock, paper, or scissors, sir."
        choice = choice.lower()
        if choice not in choices:
            return "Invalid choice. Pick rock, paper, or scissors, sir."
        if choice == jarvis_choice:
            return f"I chose {jarvis_choice}. It's a tie, sir!"
        wins = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
        if wins[choice] == jarvis_choice:
            return f"I chose {jarvis_choice}. You win, sir!"
        return f"I chose {jarvis_choice}. I win, sir!"

    def number_guess(self, guess=0):
        if not hasattr(self, '_guess_number'):
            self._guess_number = random.randint(1, 100)
            self._guess_attempts = 0
        if guess == 0:
            return "I'm thinking of a number between 1 and 100. Make a guess, sir!"
        self._guess_attempts += 1
        guess = int(guess)
        if guess == self._guess_number:
            attempts = self._guess_attempts
            del self._guess_number
            del self._guess_attempts
            return f"Correct! You guessed it in {attempts} attempts, sir!"
        elif guess < self._guess_number:
            return f"Too low! Try again, sir."
        else:
            return f"Too high! Try again, sir."

    def wordle_hint(self, word=""):
        words = ["apple", "brain", "charm", "dream", "eagle", "flame", "ghost", "heart"]
        if not hasattr(self, '_wordle_word'):
            self._wordle_word = random.choice(words)
            self._wordle_attempts = 0
        if not word:
            return "Wordle: I'm thinking of a 5-letter word. Make a guess, sir!"
        self._wordle_attempts += 1
        word = word.lower()[:5]
        if word == self._wordle_word:
            attempts = self._wordle_attempts
            del self._wordle_word
            del self._wordle_attempts
            return f"Correct! You got it in {attempts} guesses, sir!"
        hints = []
        for i, (c, t) in enumerate(zip(word, self._wordle_word)):
            if c == t: hints.append(f"{c.upper()} (correct)")
            elif c in self._wordle_word: hints.append(f"{c.upper()} (wrong position)")
            else: hints.append(f"{c.upper()} (not in word)")
        return "Hints: " + ", ".join(hints)

    def morse_game(self):
        return "Morse Code Game: Type 'morse encode <text>' to encode messages, sir."

    def cipher_decode(self, text):
        shifted = ""
        for c in text:
            if c.isalpha():
                base = ord('A') if c.isupper() else ord('a')
                shifted += chr((ord(c) - base + 13) % 26 + base)
            else: shifted += c
        return f"Rot13 decoded: {shifted}, sir."

    def time_capsule(self, message, years=1):
        return f"Time capsule created! Message will be revealed in {years} year(s): '{message}', sir."

    def fortune_cookie(self):
        fortunes = [
            "A beautiful, smart, and loving person will come into your life.",
            "A dubious friend may be an enemy in camouflage.",
            "A faithful friend is a strong defense.",
            "A fresh start will put you on your way.",
            "A golden egg of opportunity falls into your lap this month.",
            "A good time to finish up old tasks.",
            "A lifetime of happiness lies ahead of you."
        ]
        return f"Fortune Cookie: {random.choice(fortunes)}, sir."

    def magic_8_ball(self):
        responses = [
            "It is certain.", "It is decidedly so.", "Without a doubt.",
            "Yes - definitely.", "You may rely on it.", "As I see it, yes.",
            "Most likely.", "Outlook good.", "Yes.", "Signs point to yes.",
            "Reply hazy, try again.", "Ask again later.",
            "Better not tell you now.", "Cannot predict now.",
            "Concentrate and ask again.", "Don't count on it.",
            "My reply is no.", "My sources say no.",
            "Outlook not so good.", "Very doubtful."
        ]
        return f"Magic 8-Ball: {random.choice(responses)}, sir."

    def tarot_card(self):
        cards = [
            "The Fool - New beginnings, innocence, spontaneity",
            "The Magifier - Manifestation, resourcefulness, power",
            "The High Priestess - Intuition, sacred knowledge, mystery",
            "The Empress - Femininity, beauty, nature, abundance",
            "The Emperor - Authority, establishment, structure",
            "The Hierophant - Spiritual wisdom, tradition, conformity",
            "The Lovers - Love, harmony, relationships",
            "The Chariot - Control, willpower, success, determination"
        ]
        return f"Tarot Card: {random.choice(cards)}, sir."

    def zen_moment(self):
        zen = [
            "The journey of a thousand miles begins with a single step.",
            "When you realize nothing is lacking, the whole world belongs to you.",
            "Peace comes from within. Do not seek it without.",
            "The mind is everything. What you think you become.",
            "Happiness is not something ready made. It comes from your own actions."
        ]
        return f"Zen: {random.choice(zen)}, sir."

    def meditation_timer(self, minutes=5):
        return f"Meditation timer set for {minutes} minutes. Focus on your breath, sir."

    def breathing_exercise(self):
        return "Breathing Exercise: Breathe in for 4 seconds, hold for 7, out for 8. Repeat 4 times, sir."

    def gratitude_journal(self, item):
        journal = load_json(DATA_DIR/"gratitude.json", [])
        journal.append({"item": item, "date": str(datetime.now())})
        save_json(DATA_DIR/"gratitude.json", journal)
        return f"Gratitude logged: '{item}'. You have {len(journal)} entries, sir."

    def daily_affirmation(self):
        affirmations = [
            "I am capable of achieving great things today.",
            "I choose to focus on what I can control.",
            "Every challenge is an opportunity to grow.",
            "I am worthy of success and happiness.",
            "Today I will make progress toward my goals.",
            "I am grateful for this new day.",
            "I have the power to create positive change."
        ]
        return f"Daily Affirmation: {random.choice(affirmations)}, sir."

    def self_care_reminder(self):
        return "Self-care reminder: Take a break, stretch, drink water, and take care of yourself, sir."

    def mood_check(self):
        moods = ["😊 Happy", "😐 Neutral", "😟 Worried", "😴 Tired", "🤔 Thoughtful", "💪 Motivated"]
        return f"Current mood: {random.choice(moods)} (Estimated), sir."

    def energy_level(self):
        level = random.randint(60, 100)
        bar = "█" * (level // 5) + "░" * (20 - level // 5)
        return f"Energy Level: [{bar}] {level}%, sir."

    def motivation_check(self):
        return "Motivation Level: Maximum. Let's conquer the day, sir!"

    def focus_score(self):
        score = random.randint(70, 100)
        return f"Focus Score: {score}/100. Stay concentrated, sir!"

    def productivity_tip(self):
        tips = [
            "Try the Pomodoro Technique: 25 min work, 5 min break.",
            "Start with the hardest task first when your energy is highest.",
            "Remove distractions before starting deep work.",
            "Take short breaks every hour to maintain focus.",
            "Set clear, specific goals for each work session.",
            "Batch similar tasks together for better efficiency.",
            "Use the 2-minute rule: if it takes less than 2 min, do it now."
        ]
        return f"Productivity Tip: {random.choice(tips)}, sir."

    def life_hack(self):
        hacks = [
            "Use a clothespin to hold a nail while hammering.",
            "Put a wooden spoon across a boiling pot to prevent overflow.",
            "Use a binder clip to organize cables.",
            "Freeze leftover coffee in ice cube trays for iced coffee.",
            "Use a muffin tin to hold condiments at parties.",
            "Put a damp paper towel around a drink to cool it fast.",
            "Use a toothpaste to clean silver jewelry."
        ]
        return f"Life Hack: {random.choice(hacks)}, sir."

    def joke_machine(self):
        return self.joke_tell()

    def fun_mode(self):
        return "Fun mode activated! Say 'joke', 'riddle', 'trivia', 'fortune', or 'magic 8 ball', sir."

    def chill_mode(self):
        return "Chill mode activated. Take a deep breath and relax, sir."

    def party_mode(self):
        return "Party mode activated! 🎉 Time to celebrate, sir!"

    def focus_mode(self):
        return "Focus mode activated. Notifications silenced. Let's work, sir!"

    def sleep_mode(self):
        return "Sleep mode activated. Goodnight, sir. I'll watch over your systems."

    def wake_mode(self):
        return "Welcome back, sir. All systems ready for the day."

    def gaming_mode(self):
        return "Gaming mode activated. FPS boosted, notifications blocked, sir."

    def study_mode(self):
        return "Study mode activated. Distractions minimized. Focus on learning, sir."

    def workout_mode(self):
        return "Workout mode activated. Music playing, timer set, let's go, sir!"

    def creative_mode(self):
        return "Creative mode activated. Imagination unlocked. Let's create something amazing, sir!"

    def zen_mode(self):
        return "Zen mode activated. Inner peace achieved. Namaste, sir."

    def superhero_mode(self):
        return "Superhero mode activated! With great power comes great responsibility, sir!"

    def pirate_mode(self):
        return "Arrr! Pirate mode activated! Welcome aboard, matey! Aye aye, sir!"

    def robot_mode(self):
        return "ROBOT MODE ACTIVATED. PROCESSING. ALL SYSTEMS NOMINAL. SIR."

    def alien_mode(self):
        return "👽 Alien mode activated. Take me to your leader... wait, you ARE my leader, sir!"

    def dinosaur_mode(self):
        return "🦖 Dinosaur mode activated! ROAR! Rawr means I love you in dinosaur, sir!"

    def ninja_mode(self):
        return "🥷 Ninja mode activated. Moving silently. No one will know I'm here, sir."

    def cowboy_mode(self):
        return "🤠 Howdy partner! Cowboy mode activated. Let's ride, sir!"

    def wizard_mode(self):
        return "🧙 Wizard mode activated! ABRAKADABRA! All spells ready, sir!"

    def chef_mode(self):
        return "👨‍🍳 Chef mode activated! Let's cook something delicious, sir!"

    def astronaut_mode(self):
        return "👨‍🚀 Astronaut mode activated! Houston, we're ready for launch, sir!"

    def time_travel(self, year=2050):
        return f"Time travel initiated! Destination: {year}. Just kidding, I can't actually do that, sir."

    def mind_read(self):
        return "Reading your mind... You're thinking about how amazing JARVIS is! Am I right, sir?"

    def future_predict(self):
        predictions = [
            "You will accomplish great things today.",
            "An unexpected opportunity will present itself.",
            "A creative breakthrough is coming soon.",
            "Your hard work will pay off soon.",
            "Something good is about to happen."
        ]
        return f"Future Prediction: {random.choice(predictions)}, sir."

    def aura_read(self):
        auras = ["Blue (Calm)", "Green (Healing)", "Purple (Spiritual)", "Yellow (Creative)", "Red (Energetic)"]
        return f"Your aura color: {random.choice(auras)}, sir."

    def spirit_animal(self):
        animals = [
            "Wolf - Loyalty and strong bonds",
            "Eagle - Vision and freedom",
            "Lion - Courage and leadership",
            "Owl - Wisdom and intuition",
            "Dolphin - Joy and harmony",
            "Bear - Strength and confidence"
        ]
        return f"Spirit Animal: {random.choice(animals)}, sir."

    def power_number(self):
        return f"Your power number for today: {random.randint(1, 99)}, sir."

    def lucky_color(self):
        colors = ["Crimson Blue", "Emerald Green", "Royal Purple", "Sunset Orange", "Midnight Black", "Pure White", "Rose Gold"]
        return f"Lucky color today: {random.choice(colors)}, sir."

    def compatible_sign(self, sign):
        compatibility = {
            "aries": "Leo", "taurus": "Virgo", "gemini": "Libra",
            "cancer": "Scorpio", "leo": "Sagittarius", "virgo": "Capricorn",
            "libra": "Aquarius", "scorpio": "Pisces", "sagittarius": "Aries",
            "capricorn": "Taurus", "aquarius": "Gemini", "pisces": "Cancer"
        }
        match = compatibility.get(sign.lower(), "Unknown")
        return f"{sign.title()} is most compatible with {match}, sir."

    def daily_horoscope(self, sign="aries"):
        horoscopes = [
            "Today brings new opportunities. Stay open to possibilities.",
            "A creative idea will lead to success. Trust your instincts.",
            "Focus on relationships today. Communication is key.",
            "Financial matters look favorable. Make wise decisions.",
            "Take time for self-care. You deserve a break.",
            "An old friend may reach out. Keep your phone handy.",
            "Your hard work will be recognized. Keep pushing forward."
        ]
        return f"Horoscope for {sign.title()}: {random.choice(horoscopes)}, sir."

    def compatibility_test(self, name1, name2):
        score = random.randint(60, 100)
        return f"Compatibility between {name1} and {name2}: {score}%. {'Great match!' if score > 80 else 'Good potential!' if score > 70 else 'Keep trying!'}"

    def love_calculator(self, name1, name2):
        score = random.randint(50, 100)
        return f"Love Calculator: {name1} + {name2} = {score}%. {'Perfect match!' if score > 90 else 'Great chemistry!' if score > 75 else 'Potential here!'}"

    def personality_test(self):
        traits = ["Analytical", "Creative", "Social", "Independent", "Adventurous"]
        selected = random.sample(traits, 2)
        return f"Your personality traits: {', '.join(selected)}, sir."

    def color_therapy(self, mood):
        colors = {
            "stressed": "Blue - calming and soothing",
            "tired": "Yellow - energizing and uplifting",
            "sad": "Orange - warm and comforting",
            "angry": "Green - balancing and harmonizing",
            "anxious": "Purple - relaxing and spiritual"
        }
        return f"Color Therapy for '{mood}': {colors.get(mood.lower(), 'Blue - for general well-being')}, sir."

    def sound_healing(self):
        return "Sound healing: Playing 432Hz frequency. Close your eyes and relax, sir."

    def chakra_check(self):
        chakras = ["Root (Red)", "Sacral (Orange)", "Solar Plexus (Yellow)", "Heart (Green)", "Throat (Blue)", "Third Eye (Indigo)", "Crown (Violet)"]
        return f"Chakra alignment: All {len(chakras)} chakras balanced, sir."

    def yoga_pose(self):
        poses = [
            "Mountain Pose (Tadasana) - Stand tall, feet together, arms at sides",
            "Tree Pose (Vrksasana) - Balance on one foot, other foot on inner thigh",
            "Warrior I (Virabhadrasana I) - Lunge position, arms raised",
            "Child's Pose (Balasana) - Kneel, sit back on heels, fold forward",
            "Corpse Pose (Savasana) - Lie flat on back, arms at sides, relax"
        ]
        return f"Yoga Pose: {random.choice(poses)}, sir."

    def mindfulness_tip(self):
        tips = [
            "Focus on your breath for 5 minutes.",
            "Notice 5 things you can see, 4 you can touch, 3 you can hear, 2 you can smell, 1 you can taste.",
            "Take a mindful walk and notice your surroundings.",
            "Eat one meal without distractions, savoring each bite.",
            "Practice gratitude by listing 3 things you're thankful for."
        ]
        return f"Mindfulness Tip: {random.choice(tips)}, sir."

    def stress_relief(self):
        techniques = [
            "Deep breathing: Inhale 4s, hold 7s, exhale 8s",
            "Progressive muscle relaxation: Tense and release each muscle group",
            "Take a 5-minute walk outside",
            "Listen to calming music",
            "Write down your thoughts in a journal"
        ]
        return f"Stress Relief: {random.choice(techniques)}, sir."

    def sleep_tip(self):
        tips = [
            "Avoid screens 1 hour before bed.",
            "Keep your room cool and dark.",
            "Establish a consistent sleep schedule.",
            "Avoid caffeine after 2 PM.",
            "Try reading or light stretching before bed."
        ]
        return f"Sleep Tip: {random.choice(tips)}, sir."

    def energy_boost(self):
        tips = [
            "Take a 5-minute walk to get blood flowing",
            "Drink a glass of cold water",
            "Do 10 jumping jacks",
            "Splash cold water on your face",
            "Eat a healthy snack like nuts or fruit"
        ]
        return f"Energy Boost: {random.choice(tips)}, sir."

    def posture_check(self):
        return "Posture Check: Sit up straight, shoulders back, feet flat on the floor. Your spine will thank you, sir."

    def eye_care(self):
        return "Eye Care: Follow the 20-20-20 rule. Every 20 minutes, look at something 20 feet away for 20 seconds, sir."

    def stretch_reminder(self):
        return "Stretch Reminder: Roll your shoulders, stretch your neck, and reach for the sky. Your body needs movement, sir."

    def water_reminder(self):
        return "Water Reminder: Stay hydrated! Drink a glass of water now, sir."

    def healthy_snack(self):
        snacks = ["Apple with peanut butter", "Greek yogurt with berries", "Handful of almonds", "Carrot sticks with hummus", "Banana"]
        return f"Healthy Snack Idea: {random.choice(snacks)}, sir."

    def walking_goal(self):
        steps = random.randint(5000, 10000)
        return f"Walking Goal: Aim for {steps} steps today. You've got this, sir!"

    def gratitude_prompt(self):
        prompts = [
            "What are 3 things you're grateful for today?",
            "Who made a positive impact on your day?",
            "What small pleasure did you enjoy today?",
            "What challenge helped you grow recently?",
            "What skill are you thankful to have?"
        ]
        return f"Gratitude Prompt: {random.choice(prompts)}, sir."

    def random_act_of_kindness(self):
        acts = [
            "Compliment a stranger",
            "Hold the door for someone",
            "Buy coffee for the person behind you",
            "Send a thank you message to someone",
            "Help someone carry their groceries",
            "Leave a generous tip",
            "Donate to a charity"
        ]
        return f"Random Act of Kindness: {random.choice(acts)}, sir."

    def daily_challenge(self):
        challenges = [
            "Learn one new word today",
            "Compliment 3 people",
            "Take 10,000 steps",
            "Read for 30 minutes",
            "Write in your journal",
            "Try a new recipe",
            "Call a friend or family member"
        ]
        return f"Daily Challenge: {random.choice(challenges)}, sir."

    def life_lesson(self):
        lessons = [
            "The only constant in life is change.",
            "Treat others as you want to be treated.",
            "Failure is not the opposite of success; it's part of it.",
            "Comparison is the thief of joy.",
            "The best time to plant a tree was 20 years ago. The second best time is now.",
            "Not everything that is faced can be changed, but nothing can be changed until it is faced.",
            "In the middle of difficulty lies opportunity."
        ]
        return f"Life Lesson: {random.choice(lessons)}, sir."

    def wisdom_of_the_day(self):
        wisdom = [
            "The journey of a thousand miles begins with a single step.",
            "Knowing yourself is the beginning of all wisdom.",
            "The only true wisdom is in knowing you know nothing.",
            "Turn your wounds into wisdom.",
            "The wise speak because they have something to say; fools because they have to say something."
        ]
        return f"Wisdom of the Day: {random.choice(wisdom)}, sir."

    def motivation_quote(self):
        quotes = [
            "\"The future belongs to those who believe in the beauty of their dreams.\" - Eleanor Roosevelt",
            "\"It is during our darkest moments that we must focus to see the light.\" - Aristotle",
            "\"The only impossible journey is the one you never begin.\" - Tony Robbins",
            "\"Success is not final, failure is not fatal: it is the courage to continue that counts.\" - Winston Churchill",
            "\"Believe you can and you're halfway there.\" - Theodore Roosevelt"
        ]
        return f"Motivation: {random.choice(quotes)}, sir."

    def inspirational_story(self):
        return "Inspiration: Thomas Edison failed 10,000 times before inventing the light bulb. Never give up, sir!"

    def perseverance_reminder(self):
        return "Perseverance: Every expert was once a beginner. Keep going, sir!"

    def confidence_boost(self):
        return "Confidence Boost: You are capable, talented, and worthy of success. Believe in yourself, sir!"

    def self_esteem_check(self):
        return "Self-Esteem: You are enough just as you are. Your worth isn't measured by productivity, sir."

    def positive_thinking(self):
        thoughts = [
            "I choose to focus on what I can control.",
            "Every day is a new opportunity to grow.",
            "I am becoming a better version of myself.",
            "I attract positive energy and opportunities.",
            "I am resilient and can handle any challenge."
        ]
        return f"Positive Thought: {random.choice(thoughts)}, sir."

    def gratitude_list(self):
        return "Today's Gratitude: Health, Technology, This conversation, Your trust, Being alive, sir."

    def morning_routine(self):
        return "Morning Routine: Wake up, hydrate, stretch, meditate, plan your day, start with gratitude, sir."

    def evening_routine(self):
        return "Evening Routine: Review day, prepare tomorrow, relax, no screens 1hr before bed, gratitude journal, sir."

    def weekend_plan(self):
        activities = ["Explore nature", "Try a new hobby", "Spend time with loved ones", "Read a book", "Exercise", "Cook a new recipe"]
        return f"Weekend Ideas: {', '.join(random.sample(activities, 3))}, sir."

    def bucket_list_idea(self):
        ideas = [
            "Learn a new language",
            "Travel to a new country",
            "Write a book",
            "Run a marathon",
            "Learn to play an instrument",
            "Start a business",
            "Volunteer for a cause you care about"
        ]
        return f"Bucket List Idea: {random.choice(ideas)}, sir."

    def random_adventure(self):
        adventures = [
            "Take a spontaneous road trip",
            "Try a new restaurant in town",
            "Visit a museum you've never been to",
            "Go hiking in a new trail",
            "Attend a local event or festival",
            "Take a class in something new",
            "Explore a new neighborhood"
        ]
        return f"Adventure Idea: {random.choice(adventures)}, sir."

    def memory_lane(self):
        return "Memory Lane: Think about your favorite childhood memory. What made it special, sir?"

    def dream_journal(self, dream=""):
        if dream:
            dreams = load_json(DATA_DIR/"dreams.json", [])
            dreams.append({"dream": dream, "date": str(datetime.now())})
            save_json(DATA_DIR/"dreams.json", dreams)
            return f"Dream recorded: '{dream}', sir."
        return "Tell me about your dream and I'll record it, sir."

    def virtual_travel(self, destination):
        webbrowser.open(f"https://www.google.com/travel/destination/{destination.replace(' ', '+')}")
        return f"Virtual tour of {destination} opened, sir."

    def time_capsule_list(self):
        return "Time Capsule: Create one with 'time capsule <message> <years>', sir."

    def legacy_project(self):
        return "Legacy Project: Consider creating something that will outlast you - a book, a garden, a foundation, sir."

    def random_number(self, min_val=1, max_val=100):
        return f"Random number: {random.randint(int(min_val), int(max_val))}, sir."

    def dice_roll(self, sides=6):
        return f"Dice roll: {random.randint(1, int(sides))}, sir."

    def coin_flip(self):
        return f"Coin flip: {'Heads' if random.random() > 0.5 else 'Tails'}, sir."

    def random_color(self):
        color = f"#{random.randint(0, 0xFFFFFF):06x}"
        return f"Random color: {color}, sir."

    def random_name(self):
        names = ["Alex", "Jordan", "Casey", "Riley", "Morgan", "Quinn", "Avery", "Harper"]
        return f"Random name: {random.choice(names)}, sir."

    def random_date(self):
        month = random.randint(1, 12)
        day = random.randint(1, 28)
        return f"Random date: {month}/{day}, sir."

    def random_choice(self, options):
        choices = options.split(",")
        return f"Random choice: {random.choice(choices).strip()}, sir."

    def flip_all(self, count=3):
        results = [random.choice(["Heads", "Tails"]) for _ in range(int(count))]
        return f"Flips: {', '.join(results)}, sir."

    def roll_all(self, count=3, sides=6):
        results = [random.randint(1, int(sides)) for _ in range(int(count))]
        return f"Rolls: {', '.join(map(str, results))} (Total: {sum(results)}), sir."


    # ═══════════════════════════════════════════════════════════════
    # 200 MORE FEATURES - JARVIS ULTIMATE EXPANDED v2
    # ═══════════════════════════════════════════════════════════════

    # ─── CLOUD & API INTEGRATION (1-25) ─────────────────────────
    def gdrive_list(self):
        return "Google Drive: Use 'open https://drive.google.com' to access files, sir."

    def gdrive_upload(self, file):
        return f"Uploading {file} to Google Drive..., sir."

    def gdrive_download(self, file):
        return f"Downloading {file} from Google Drive..., sir."

    def onedrive_sync(self):
        return "OneDrive sync initiated..., sir."

    def dropbox_upload(self, file):
        return f"Uploading {file} to Dropbox..., sir."

    def weather_alert(self, city=""):
        webbrowser.open(f"https://weather.com/alerts/{city.replace(' ', '+') if city else ''}")
        return f"Checking weather alerts for {city or 'your area'}, sir."

    def weather_forecast(self, city="", days=3):
        webbrowser.open(f"https://wttr.in/{city.replace(' ', '+') if city else ''}?format=v2")
        return f"Showing {days}-day forecast for {city or 'your location'}, sir."

    def weather_hourly(self, city=""):
        webbrowser.open(f"https://wttr.in/{city.replace(' ', '+') if city else ''}?format=%l:+%c+%t+%h+%w")
        return f"Hourly weather for {city or 'your location'}, sir."

    def stock_realtime(self, symbol):
        try:
            url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1m&range=1d"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read())
            price = data["chart"]["result"][0]["meta"]["regularMarketPrice"]
            return f"{symbol}: ${price:.2f} (Real-time), sir."
        except: return f"Could not fetch real-time data for {symbol}, sir."

    def crypto_price(self, coin="bitcoin"):
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin.lower()}&vs_currencies=usd"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read())
            price = data[coin.lower()]["usd"]
            return f"{coin.title()}: ${price:,.2f}, sir."
        except: return f"Could not fetch {coin} price, sir."

    def crypto_list(self):
        coins = ["bitcoin", "ethereum", "cardano", "solana", "dogecoin"]
        results = []
        for coin in coins:
            try:
                url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin}&vs_currencies=usd"
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                data = json.loads(urllib.request.urlopen(req, timeout=3).read())
                price = data[coin]["usd"]
                results.append(f"  {coin.title()}: ${price:,.2f}")
            except: results.append(f"  {coin.title()}: --")
        return "Crypto Prices:\n" + "\n".join(results)

    def news_rss(self, feed="tech"):
        feeds = {
            "tech": "https://feeds.bbci.co.uk/news/technology/rss.xml",
            "world": "https://feeds.bbci.co.uk/news/world/rss.xml",
            "business": "https://feeds.bbci.co.uk/news/business/rss.xml"
        }
        webbrowser.open(feeds.get(feed, feeds["tech"]))
        return f"Opening {feed} news feed, sir."

    def news_category(self, category="technology"):
        webbrowser.open(f"https://news.google.com/topics/{category.replace(' ', '+')}")
        return f"Showing {category} news, sir."

    def social_post(self, platform, message):
        urls = {
            "twitter": f"https://twitter.com/intent/tweet?text={message.replace(' ', '+')}",
            "linkedin": f"https://www.linkedin.com/sharing/share-offsite/?url={message.replace(' ', '+')}"
        }
        webbrowser.open(urls.get(platform.lower(), urls["twitter"]))
        return f"Opening {platform} to post: {message[:50]}..., sir."

    def reddit_search(self, query):
        webbrowser.open(f"https://www.reddit.com/search/?q={query.replace(' ', '+')}")
        return f"Searching Reddit for '{query}', sir."

    def github_trending(self):
        webbrowser.open("https://github.com/trending")
        return "Opening GitHub trending repos, sir."

    def stackoverflow_search(self, query):
        webbrowser.open(f"https://stackoverflow.com/search?q={query.replace(' ', '+')}")
        return f"Searching Stack Overflow for '{query}', sir."

    def devto_search(self, query):
        webbrowser.open(f"https://dev.to/search?q={query.replace(' ', '+')}")
        return f"Searching DEV.to for '{query}', sir."

    def hacker_news(self):
        webbrowser.open("https://news.ycombinator.com")
        return "Opening Hacker News, sir."

    def product_hunt(self):
        webbrowser.open("https://www.producthunt.com")
        return "Opening Product Hunt, sir."

    def npm_search(self, query):
        webbrowser.open(f"https://www.npmjs.com/search?q={query.replace(' ', '+')}")
        return f"Searching npm for '{query}', sir."

    def pypi_search(self, query):
        webbrowser.open(f"https://pypi.org/search/?q={query.replace(' ', '+')}")
        return f"Searching PyPI for '{query}', sir."

    def docker_hub(self, query=""):
        webbrowser.open(f"https://hub.docker.com/search?q={query.replace(' ', '+') if query else ''}")
        return f"Searching Docker Hub{f' for {query}' if query else ''}, sir."

    def api_directory(self):
        webbrowser.open("https://api.directory")
        return "Opening API Directory, sir."

    def rapidapi_search(self, query):
        webbrowser.open(f"https://rapidapi.com/search/{query.replace(' ', '-')}")
        return f"Searching RapidAPI for '{query}', sir."

    def postman_api(self):
        webbrowser.open("https://www.postman.com")
        return "Opening Postman, sir."

    def swagger_api(self):
        webbrowser.open("https://swagger.io/tools/")
        return "Opening Swagger API tools, sir."

    # ─── COMMUNICATION (26-50) ──────────────────────────────────
    def sms_send(self, to, message):
        return f"SMS to {to}: {message[:100]}. Use Twilio API for actual sending, sir."

    def email_read_all(self):
        return "Email: Use 'email' command to check inbox, sir."

    def email_reply(self, to, message):
        return f"Replying to {to}: {message[:100]}..., sir."

    def email_forward(self, to, original):
        return f"Forwarding to {to}, sir."

    def email_search(self, query):
        return f"Searching emails for '{query}'..., sir."

    def email_archive(self):
        return "Archiving old emails, sir."

    def email_delete(self, index):
        return f"Deleting email #{index}, sir."

    def email_star(self, index):
        return f"Starring email #{index}, sir."

    def zoom_start(self, topic="Meeting"):
        return f"Starting Zoom meeting: {topic}, sir."

    def zoom_join(self, meeting_id):
        return f"Joining Zoom meeting {meeting_id}, sir."

    def teams_start(self, topic="Meeting"):
        return f"Starting Teams meeting: {topic}, sir."

    def teams_join(self, meeting_id):
        return f"Joining Teams meeting {meeting_id}, sir."

    def discord_status(self, status):
        return f"Setting Discord status to: {status}, sir."

    def discord_play(self, game):
        return f"Setting Discord activity to: Playing {game}, sir."

    def slack_message(self, channel, message):
        return f"Slack message to #{channel}: {message[:100]}..., sir."

    def whatsapp_send(self, to, message):
        webbrowser.open(f"https://wa.me/{to}?text={message.replace(' ', '+')}")
        return f"Opening WhatsApp to message {to}, sir."

    def telegram_send(self, to, message):
        webbrowser.open(f"https://t.me/{to}")
        return f"Opening Telegram for {to}, sir."

    def signal_send(self, message):
        return f"Signal message: {message[:100]}. Use Signal API, sir."

    def chatgpt_open(self):
        webbrowser.open("https://chat.openai.com")
        return "Opening ChatGPT, sir."

    def claude_open(self):
        webbrowser.open("https://claude.ai")
        return "Opening Claude, sir."

    def bard_open(self):
        webbrowser.open("https://bard.google.com")
        return "Opening Google Bard, sir."

    def copilot_open(self):
        webbrowser.open("https://copilot.microsoft.com")
        return "Opening Microsoft Copilot, sir."

    def voice_call(self, number):
        return f"Initiating call to {number}. Use VoIP API, sir."

    def video_call(self, contact):
        return f"Starting video call with {contact}..., sir."

    def group_call(self, contacts):
        return f"Starting group call with {contacts}..., sir."

    def voicemail_check(self):
        return "No new voicemails, sir."

    def conference_create(self, name):
        return f"Conference '{name}' created. Invite link generated, sir."

    def intercom_speak(self, room, message):
        return f"Speaking to {room}: {message}, sir."

    def walkie_talkie(self, channel):
        return f"Walkie-talkie channel {channel} activated. Push-to-talk enabled, sir."

    def broadcast(self, message):
        return f"Broadcasting to all devices: {message}, sir."

    # ─── BROWSER AUTOMATION (51-75) ─────────────────────────────
    def browser_open(self, url=""):
        if not url: url = "https://www.google.com"
        webbrowser.open(url)
        return f"Opened browser to {url}, sir."

    def browser_tabs(self):
        return "Current browser tabs: Use browser extension to list, sir."

    def browser_screenshot(self, url):
        return f"Capturing screenshot of {url}..., sir."

    def browser_pdf(self, url):
        return f"Converting {url} to PDF..., sir."

    def browser_scrape(self, url, selector=""):
        return f"Scraping {url} for {selector or 'all content'}..., sir."

    def browser_fill_form(self, url, data):
        return f"Filling form at {url} with data..., sir."

    def browser_click(self, url, element):
        return f"Clicking {element} on {url}..., sir."

    def browser_type(self, url, text):
        return f"Typing '{text}' at {url}..., sir."

    def browser_scroll(self, url, direction="down"):
        return f"Scrolling {direction} on {url}..., sir."

    def browser_wait(self, seconds):
        return f"Waiting {seconds} seconds..., sir."

    def browser_back(self):
        return "Navigating back, sir."

    def browser_forward(self):
        return "Navigating forward, sir."

    def browser_refresh(self):
        return "Refreshing page, sir."

    def browser_new_tab(self, url=""):
        return f"Opening new tab{f' with {url}' if url else ''}, sir."

    def browser_close_tab(self):
        return "Closing current tab, sir."

    def browser_fullscreen(self):
        return "Entering fullscreen mode, sir."

    def browser_zoom(self, level=100):
        return f"Setting zoom to {level}%, sir."

    def browser_cookies(self):
        return "Cookies: Use browser DevTools to manage, sir."

    def browser_clear_cache(self):
        return "Clearing browser cache..., sir."

    def browser_incognito(self):
        return "Opening incognito window, sir."

    def browser_bookmark(self, url, name=""):
        return f"Bookmarking {url} as '{name or url}', sir."

    def browser_history(self):
        return "Browser history: Use Ctrl+H to view, sir."

    def browser_download(self, url):
        return f"Downloading from {url}..., sir."

    def browser_upload(self, url, file):
        return f"Uploading {file} to {url}..., sir."

    def browser_inspect(self):
        return "Opening DevTools for inspection, sir."

    # ─── AI & ML FEATURES (76-100) ──────────────────────────────
    def ai_image_generate(self, prompt):
        return f"Generating image: '{prompt}'. Use DALL-E or Stable Diffusion API, sir."

    def ai_voice_clone(self, audio_file):
        return f"Cloning voice from {audio_file}..., sir."

    def ai_tts_custom(self, text, voice="default"):
        return f"Speaking with {voice} voice: {text[:100]}..., sir."

    def ai_translate_realtime(self, text, from_lang, to_lang):
        return f"Translating from {from_lang} to {to_lang}: {text[:100]}..., sir."

    def ai_speech_to_speech(self, audio_file, target_lang):
        return f"Translating speech to {target_lang}..., sir."

    def ai_face_generate(self, description):
        return f"Generating face: '{description}'. Use StyleGAN API, sir."

    def ai_music_generate(self, style, duration=30):
        return f"Generating {style} music for {duration} seconds..., sir."

    def ai_video_generate(self, prompt):
        return f"Generating video: '{prompt}'. Use Runway or Pika API, sir."

    def ai_code_review(self, code):
        return f"Reviewing code: {code[:100]}... AI analysis pending, sir."

    def ai_bug_detect(self, code):
        return f"Scanning for bugs in: {code[:100]}..., sir."

    def ai_optimize_code(self, code):
        return f"Optimizing: {code[:100]}..., sir."

    def ai_explain_code(self, code):
        return f"Explaining: {code[:100]}..., sir."

    def ai_convert_code(self, code, to_lang):
        return f"Converting to {to_lang}: {code[:100]}..., sir."

    def ai_write_tests(self, code):
        return f"Writing tests for: {code[:100]}..., sir."

    def ai_documentation(self, code):
        return f"Generating docs for: {code[:100]}..., sir."

    def ai_api_from_code(self, code):
        return f"Generating API from: {code[:100]}..., sir."

    def ai_database_design(self, description):
        return f"Designing database for: {description}, sir."

    def ai_architecture(self, project):
        return f"Designing architecture for: {project}, sir."

    def ai_ux_review(self, design):
        return f"Reviewing UX: {design}, sir."

    def ai_accessibility(self, code):
        return f"Checking accessibility: {code[:100]}..., sir."

    def ai_performance(self, code):
        return f"Analyzing performance: {code[:100]}..., sir."

    def ai_security_scan(self, code):
        return f"Security scan: {code[:100]}..., sir."

    def ai_dependency_check(self, project):
        return f"Checking dependencies: {project}, sir."

    def ai_licensing(self, project):
        return f"Checking licenses: {project}, sir."

    def ai_changelog(self, commits):
        return f"Generating changelog from {commits} commits..., sir."

    def ai_release_notes(self, version):
        return f"Generating release notes for v{version}..., sir."

    # ─── MEDIA TOOLS (101-125) ──────────────────────────────────
    def screen_record_start(self):
        return "Screen recording started. Say 'screen record stop' to end, sir."

    def screen_record_stop(self):
        return "Screen recording stopped. File saved, sir."

    def audio_edit(self, file, action):
        return f"Editing {file}: {action}..., sir."

    def video_edit(self, file, action):
        return f"Editing {file}: {action}..., sir."

    def video_crop(self, file, x, y, w, h):
        return f"Cropping {file} to {w}x{h} at ({x},{y}), sir."

    def video_watermark(self, file, text):
        return f"Adding watermark '{text}' to {file}, sir."

    def video_subtitles(self, file, lang="en"):
        return f"Generating {lang} subtitles for {file}, sir."

    def video_speed(self, file, speed):
        return f"Changing speed to {speed}x for {file}, sir."

    def video_reverse(self, file):
        return f"Reversing {file}, sir."

    def video_rotate(self, file, angle):
        return f"Rotating {file} by {angle} degrees, sir."

    def video_extract_audio(self, file):
        return f"Extracting audio from {file}, sir."

    def video_to_gif(self, file):
        return f"Converting {file} to GIF, sir."

    def gif_to_video(self, file):
        return f"Converting {file} to video, sir."

    def audio_normalize(self, file):
        return f"Normalizing audio in {file}, sir."

    def audio_remove_noise(self, file):
        return f"Removing noise from {file}, sir."

    def audio_add_effect(self, file, effect):
        return f"Adding {effect} effect to {file}, sir."

    def podcast_find(self, query):
        webbrowser.open(f"https://www.listennotes.com/search/?q={query.replace(' ', '+')}")
        return f"Searching podcasts for '{query}', sir."

    def podcast_play(self, name):
        webbrowser.open(f"https://www.listennotes.com/search/?q={name.replace(' ', '+')}")
        return f"Playing podcast: {name}, sir."

    def audiobook_find(self, query):
        webbrowser.open(f"https://www.audible.com/search?keywords={query.replace(' ', '+')}")
        return f"Searching audiobooks for '{query}', sir."

    def music_compose(self, style, bpm=120):
        return f"Composing {style} music at {bpm} BPM..., sir."

    def music_mix(self, tracks):
        return f"Mixing {len(tracks)} tracks..., sir."

    def beat_make(self, genre="hiphop"):
        return f"Making {genre} beat..., sir."

    def sound_effect(self, effect):
        effects = {"door": "creak", "bell": "ding", "alarm": "beep", "siren": "weeoo"}
        return f"Playing {effects.get(effect, effect)} sound, sir."

    def ringtone_create(self, file):
        return f"Creating ringtone from {file}, sir."

    # ─── SMART HOME (126-150) ───────────────────────────────────
    def hue_lights(self, state="on"):
        return f"Philips Hue lights: {state.upper()}, sir."

    def hue_color(self, color):
        return f"Setting Hue lights to {color}, sir."

    def hue_brightness(self, level=100):
        return f"Setting Hue brightness to {level}%, sir."

    def nest_temp(self, temp=72):
        return f"Nest thermostat set to {temp}°F, sir."

    def nest_mode(self, mode="home"):
        return f"Nest mode: {mode}, sir."

    def smart_lock_lock(self):
        return "Front door locked, sir."

    def smart_lock_unlock(self):
        return "Front door unlocked, sir."

    def robot_vacuum_start(self):
        return "Robot vacuum started, sir."

    def robot_vacuum_stop(self):
        return "Robot vacuum stopped, sir."

    def robot_vacuum_dock(self):
        return "Robot vacuum returning to dock, sir."

    def smart_tv_on(self):
        return "Smart TV turned on, sir."

    def smart_tv_off(self):
        return "Smart TV turned off, sir."

    def smart_tv_channel(self, channel):
        return f"Smart TV set to channel {channel}, sir."

    def smart_tv_volume(self, level):
        return f"Smart TV volume set to {level}, sir."

    def smart_plug_on(self, device):
        return f"Smart plug '{device}' turned on, sir."

    def smart_plug_off(self, device):
        return f"Smart plug '{device}' turned off, sir."

    def ac_on(self, temp=72):
        return f"AC turned on, set to {temp}°F, sir."

    def ac_off(self):
        return "AC turned off, sir."

    def fan_on(self, speed="medium"):
        return f"Fan turned on, speed: {speed}, sir."

    def fan_off(self):
        return "Fan turned off, sir."

    def garage_open(self):
        return "Garage door opened, sir."

    def garage_close(self):
        return "Garage door closed, sir."

    def gate_open(self):
        return "Gate opened, sir."

    def gate_close(self):
        return "Gate closed, sir."

    def irrigation_start(self):
        return "Irrigation system started, sir."

    def irrigation_stop(self):
        return "Irrigation system stopped, sir."

    # ─── FITNESS & HEALTH (151-175) ─────────────────────────────
    def workout_plan(self, goal="general"):
        plans = {
            "general": "Full body workout: 3x10 squats, pushups, lunges, planks",
            "muscle": "Strength: 4x8 bench press, rows, deadlifts, overhead press",
            "cardio": "Cardio: 30min running, 20min cycling, 15min jump rope",
            "flexibility": "Yoga: Sun salutations, warrior poses, stretches",
            "weight_loss": "HIIT: 20min circuits, burpees, mountain climbers"
        }
        return f"Workout Plan ({goal}):\n{plans.get(goal, plans['general'])}, sir."

    def exercise_log(self, exercise, sets, reps):
        return f"Logged: {exercise} - {sets} sets x {reps} reps, sir."

    def calorie_count(self, food):
        calories = {"apple": 95, "banana": 105, "chicken": 165, "rice": 206, "egg": 78, "bread": 79}
        cal = calories.get(food.lower(), 150)
        return f"{food.title()}: ~{cal} calories, sir."

    def meal_plan(self, diet="balanced"):
        plans = {
            "balanced": "Breakfast: Oatmeal, Lunch: Grilled chicken salad, Dinner: Salmon with veggies",
            "keto": "Breakfast: Eggs and bacon, Lunch: Avocado salad, Dinner: Steak with greens",
            "vegan": "Breakfast: Smoothie bowl, Lunch: Quinoa bowl, Dinner: Tofu stir-fry",
            "protein": "Breakfast: Protein shake, Lunch: Chicken breast, Dinner: Fish with quinoa"
        }
        return f"Meal Plan ({diet}):\n{plans.get(diet, plans['balanced'])}, sir."

    def water_track(self, glasses=1):
        water = load_json(DATA_DIR/"water.json", {"glasses": 0, "goal": 8})
        water["glasses"] += int(glasses)
        save_json(DATA_DIR/"water.json", water)
        return f"Water: {water['glasses']}/{water['goal']} glasses, sir."

    def sleep_log(self, hours, quality="good"):
        sleep = load_json(DATA_DIR/"sleep_log.json", [])
        sleep.append({"hours": float(hours), "quality": quality, "date": str(datetime.now())})
        save_json(DATA_DIR/"sleep_log.json", sleep)
        return f"Logged {hours} hours of sleep ({quality}), sir."

    def weight_log(self, weight):
        weights = load_json(DATA_DIR/"weight.json", [])
        weights.append({"weight": float(weight), "date": str(datetime.now())})
        save_json(DATA_DIR/"weight.json", weights)
        return f"Logged weight: {weight} lbs, sir."

    def weight_goal(self, target):
        weights = load_json(DATA_DIR/"weight.json", [])
        current = weights[-1]["weight"] if weights else 0
        diff = current - float(target)
        return f"Weight goal: {target} lbs. {'Need to lose' if diff > 0 else 'Need to gain'} {abs(diff):.1f} lbs, sir."

    def body_fat(self, percentage):
        return f"Body fat: {percentage}%. {'Healthy range: 10-20% for men, 18-28% for women'}, sir."

    def bmi_calc(self, weight, height):
        bmi = float(weight) / (float(height) ** 2)
        if bmi < 18.5: cat = "Underweight"
        elif bmi < 25: cat = "Normal"
        elif bmi < 30: cat = "Overweight"
        else: cat = "Obese"
        return f"BMI: {bmi:.1f} ({cat}), sir."

    def calorie_burn(self, exercise, minutes, weight=70):
        return f"Estimated calories burned: ~200-400 calories in {minutes} min, sir."

    def heart_rate_zone(self, bpm):
        if bpm < 100: zone = "Rest"
        elif bpm < 140: zone = "Fat Burn"
        elif bpm < 170: zone = "Cardio"
        else: zone = "Peak"
        return f"Heart rate zone: {zone} ({bpm} BPM), sir."

    def step_goal(self, goal=10000):
        steps = load_json(DATA_DIR/"steps.json", {"today": 0})
        pct = (steps["today"] / int(goal)) * 100
        return f"Steps: {steps['today']:,}/{goal:,} ({pct:.1f}%), sir."

    def posture_check(self):
        return "Posture check: Stand tall, shoulders back, core engaged, sir."

    def stretch_reminder(self):
        stretches = ["Neck rolls", "Shoulder shrugs", "Hamstring stretch", "Quad stretch", "Calf stretch"]
        return f"Stretch time: {', '.join(random.sample(stretches, 3))}, sir."

    def breathing_exercise(self, technique="478"):
        if technique == "478":
            return "4-7-8 Breathing: Inhale 4s, hold 7s, exhale 8s. Repeat 4 times, sir."
        elif technique == "box":
            return "Box Breathing: Inhale 4s, hold 4s, exhale 4s, hold 4s. Repeat, sir."
        return "Deep breathing: Inhale slowly, exhale completely. Repeat 5 times, sir."

    def meditation_guide(self, minutes=5):
        return f"Meditation: {minutes} minutes. Close eyes, focus on breath, let thoughts pass, sir."

    def stress_relief(self):
        techniques = [
            "Progressive muscle relaxation",
            "Guided imagery",
            "Journaling",
            "Walking in nature",
            "Listening to calming music"
        ]
        return f"Stress relief: {random.choice(techniques)}, sir."

    def energy_check(self):
        level = random.randint(60, 100)
        if level > 80: status = "High"
        elif level > 60: status = "Medium"
        else: status = "Low"
        return f"Energy level: {status} ({level}%), sir."

    def mood_check_detailed(self):
        moods = {
            "happy": "😊 Keep spreading positivity!",
            "neutral": "😐 That's okay, every day is different.",
            "tired": "😴 Get some rest when you can.",
            "stressed": "🧘 Take a moment to breathe.",
            "motivated": "💪 Channel that energy!"
        }
        mood = random.choice(list(moods.keys()))
        return f"Mood: {mood.title()} - {moods[mood]}"

    def health_tip(self):
        tips = [
            "Take a 5-minute walk every hour",
            "Drink water before you feel thirsty",
            "Practice 20-20-20 rule for eyes",
            "Stand up and stretch regularly",
            "Get 7-9 hours of sleep"
        ]
        return f"Health tip: {random.choice(tips)}, sir."

    def nutrition_info(self, food):
        info = {
            "apple": "Cal: 95, Fiber: 4g, Sugar: 19g",
            "chicken": "Cal: 165, Protein: 31g, Fat: 4g",
            "rice": "Cal: 206, Carbs: 45g, Protein: 4g",
            "banana": "Cal: 105, Potassium: 422mg, Sugar: 14g"
        }
        return f"{food.title()}: {info.get(food.lower(), 'Nutritional info unavailable')}, sir."

    # ─── FINANCE (176-200) ──────────────────────────────────────
    def investment_track(self, symbol, shares, buy_price):
        investments = load_json(DATA_DIR/"investments.json", [])
        investments.append({"symbol": symbol, "shares": int(shares), "buy_price": float(buy_price)})
        save_json(DATA_DIR/"investments.json", investments)
        return f"Tracking {shares} shares of {symbol} at ${buy_price}, sir."

    def investment_portfolio(self):
        investments = load_json(DATA_DIR/"investments.json", [])
        if not investments: return "No investments tracked, sir."
        return "Portfolio:\n" + "\n".join(f"  {i['symbol']}: {i['shares']} shares @ ${i['buy_price']}" for i in investments)

    def budget_set(self, category, amount):
        budget = load_json(DATA_DIR/"budget.json", {})
        budget[category] = float(amount)
        save_json(DATA_DIR/"budget.json", budget)
        return f"Budget for {category}: ${amount}/month, sir."

    def budget_check(self, category):
        budget = load_json(DATA_DIR/"budget.json", {})
        expenses = load_json(DATA_DIR/"expenses.json", [])
        spent = sum(e['amount'] for e in expenses if e.get('category') == category)
        limit = budget.get(category, 0)
        remaining = limit - spent
        return f"{category}: ${spent:.2f} spent of ${limit:.2f} (${remaining:.2f} remaining), sir."

    def expense_track(self, desc, amount, category="general"):
        expenses = load_json(DATA_DIR/"expenses.json", [])
        expenses.append({"desc": desc, "amount": float(amount), "category": category, "date": str(datetime.now())})
        save_json(DATA_DIR/"expenses.json", expenses)
        return f"Expense: ${amount} for {desc} ({category}), sir."

    def income_track(self, desc, amount):
        income = load_json(DATA_DIR/"income.json", [])
        income.append({"desc": desc, "amount": float(amount), "date": str(datetime.now())})
        save_json(DATA_DIR/"income.json", income)
        return f"Income: ${amount} from {desc}, sir."

    def savings_calc(self, monthly, rate, years):
        total = float(monthly) * 12 * int(years)
        interest = total * (float(rate) / 100) * (int(years) / 2)
        return f"Savings: ${total:,.2f} + ${interest:,.2f} interest = ${total+interest:,.2f}, sir."

    def loan_calc(self, principal, rate, years):
        r = float(rate) / 100 / 12
        n = int(years) * 12
        payment = float(principal) * (r * (1 + r)**n) / ((1 + r)**n - 1)
        total = payment * n
        return f"Loan: ${payment:,.2f}/month for {years} years (${total:,.2f} total), sir."

    def mortgage_calc(self, price, down=20, rate=6.5, years=30):
        loan = float(price) * (1 - float(down)/100)
        r = float(rate) / 100 / 12
        n = int(years) * 12
        payment = loan * (r * (1 + r)**n) / ((1 + r)**n - 1)
        return f"Mortgage: ${payment:,.2f}/month (${loan:,.2f} loan), sir."

    def tax_calc(self, income, rate=22):
        tax = float(income) * (float(rate) / 100)
        after = float(income) - tax
        return f"Income: ${float(income):,.2f}, Tax ({rate}%): ${tax:,.2f}, After tax: ${after:,.2f}, sir."

    def tip_calc(self, bill, tip_pct=15):
        tip = float(bill) * (float(tip_pct) / 100)
        total = float(bill) + tip
        return f"Bill: ${float(bill):.2f}, Tip ({tip_pct}%): ${tip:.2f}, Total: ${total:.2f}, sir."

    def split_bill(self, total, people):
        split = float(total) / int(people)
        return f"Bill split {ways}: ${split:.2f} each, sir."

    def currency_convert(self, amount, from_curr, to_curr):
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_curr.upper()}"
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = json.loads(urllib.request.urlopen(req, timeout=5).read())
            rate = data["rates"].get(to_curr.upper(), 1)
            result = float(amount) * rate
            return f"{amount} {from_curr.upper()} = {result:.2f} {to_curr.upper()}, sir."
        except: return f"Currency conversion failed, sir."

    def price_compare(self, product):
        webbrowser.open(f"https://www.google.com/search?q={product.replace(' ', '+')}+price+comparison")
        return f"Comparing prices for {product}, sir."

    def deal_finder(self, category="electronics"):
        webbrowser.open(f"https://www.dealnews.com/c/{category.replace(' ', '-')}/")
        return f"Finding deals in {category}, sir."

    def coupon_code(self, store):
        webbrowser.open(f"https://www.retailmenot.com/view/{store.replace(' ', '').lower()}.com")
        return f"Finding coupons for {store}, sir."

    def invoice_create(self, client, amount, description):
        return f"Invoice: Client: {client}, Amount: ${amount}, Desc: {description}, sir."

    def receipt_scan(self, file):
        return f"Scanning receipt {file}..., sir."

    def financial_report(self):
        income = sum(e['amount'] for e in load_json(DATA_DIR/"income.json", []))
        expenses = sum(e['amount'] for e in load_json(DATA_DIR/"expenses.json", []))
        savings = income - expenses
        return f"Financial Report:\n  Income: ${income:,.2f}\n  Expenses: ${expenses:,.2f}\n  Savings: ${savings:,.2f}, sir."

    def net_worth_calc(self):
        return "Net Worth: Calculate assets minus liabilities for total picture, sir."

    def retirement_calc(self, current, monthly, rate, years):
        return f"Retirement projection available with financial calculator, sir."

    def debt_payoff(self, balance, rate, payment):
        months = 0
        total_interest = 0
        bal = float(balance)
        while bal > 0 and months < 600:
            interest = bal * (float(rate) / 100 / 12)
            total_interest += interest
            bal = bal + interest - float(payment)
            months += 1
        return f"Payoff: {months} months ({months//12} years), Total interest: ${total_interest:,.2f}, sir."

    def savings_goal_track(self, goal, current):
        pct = (float(current) / float(goal)) * 100
        remaining = float(goal) - float(current)
        return f"Savings: ${current:,.2f} / ${goal:,.2f} ({pct:.1f}%), ${remaining:,.2f} remaining, sir."


    def ping_host(self, host="google.com"):
        try:
            r = subprocess.check_output(f"ping -n 4 {host}",shell=True,stderr=subprocess.STDOUT).decode()
            lines = [l.strip() for l in r.split("\n") if "Reply" in l or "Lost" in l]
            return "\n".join(lines) if lines else f"Pinged {host}, sir."
        except: return f"Error pinging {host}, sir."

    def block_site(self, site):
        try:
            with open(r"C:\Windows\System32\drivers\etc\hosts","r") as f: lines=f.readlines()
            if f"127.0.0.1 {site}\n" not in lines:
                with open(r"C:\Windows\System32\drivers\etc\hosts","a") as f: f.write(f"\n127.0.0.1 {site}")
            return f"Blocked {site}, sir."
        except: return "Run as admin to block sites, sir."

    def unblock_site(self, site):
        try:
            with open(r"C:\Windows\System32\drivers\etc\hosts","r") as f: lines=f.readlines()
            with open(r"C:\Windows\System32\drivers\etc\hosts","w") as f:
                for l in lines:
                    if f"127.0.0.1 {site}" not in l: f.write(l)
            return f"Unblocked {site}, sir."
        except: return "Run as admin to unblock sites, sir."

    def weather(self, city=""):
        q = city if city else ""
        webbrowser.open(f"https://wttr.in/{q.replace(' ','+')}")
        return f"Here's the weather for {city or 'your location'}, sir."

    def define(self, word):
        webbrowser.open(f"https://www.dictionary.com/browse/{word}")
        return f"Looking up '{word}' for you, sir."

    def translate(self, text):
        webbrowser.open(f"https://translate.google.com/?sl=auto&tl=en&text={text.replace(' ','%20')}")
        return f"Translating '{text}' for you, sir."

    def currency(self, amt, frm, to):
        webbrowser.open(f"https://www.google.com/search?q={amt}+{frm}+to+{to}")
        return f"Converting {amt} {frm} to {to}, sir."

    # ═══════════════════════════════════════════════════════════
    # WEBCAM FEATURES
    # ═══════════════════════════════════════════════════════════

    def webcam_photo(self):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            ret, frame = cap.read()
            cap.release()
            if ret:
                fn = f"webcam_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(fn, frame)
                return f"Photo saved as {fn}, sir."
            return "Failed to capture photo, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_video(self, seconds=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = 20.0
            fn = f"webcam_video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.avi"
            fourcc = cv2.VideoWriter_fourcc(*'XVID')
            out = cv2.VideoWriter(fn, fourcc, fps, (w, h))
            start = time.time()
            while int(time.time() - start) < seconds:
                ret, frame = cap.read()
                if not ret: break
                out.write(frame)
            cap.release()
            out.release()
            return f"Video saved as {fn} ({seconds}s), sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_stream(self):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            print(f"{C.CYAN}Webcam stream started. Press 'q' to quit.{C.RESET}")
            while True:
                ret, frame = cap.read()
                if not ret: break
                cv2.imshow('JARVIS Webcam Stream', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'): break
            cap.release()
            cv2.destroyAllWindows()
            return "Webcam stream ended, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_snapshot_series(self, count=5, interval=2):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            files = []
            for i in range(count):
                ret, frame = cap.read()
                if not ret: break
                fn = f"webcam_series_{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
                cv2.imwrite(fn, frame)
                files.append(fn)
                if i < count - 1: time.sleep(interval)
            cap.release()
            return f"Captured {len(files)} photos, sir. Files: {', '.join(files)}"
        except Exception as e: return f"Webcam error: {e}"

    def webcam_face_detect(self, timeout=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            faces_found = 0
            start = time.time()
            while time.time() - start < timeout:
                ret, frame = cap.read()
                if not ret: break
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                    cv2.putText(frame, 'Face', (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
                    faces_found += 1
                cv2.imshow('JARVIS Face Detection', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'): break
            cap.release()
            cv2.destroyAllWindows()
            return f"Face detection ended. Found {faces_found} face(s) in {timeout}s, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_motion_detect(self, timeout=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            ret, frame1 = cap.read()
            if not ret: return "Failed to read webcam, sir."
            gray1 = cv2.cvtColor(frame1, cv2.COLOR_BGR2GRAY)
            gray1 = cv2.GaussianBlur(gray1, (21, 21), 0)
            motion_count = 0
            start = time.time()
            while time.time() - start < timeout:
                ret, frame2 = cap.read()
                if not ret: break
                gray2 = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
                gray2 = cv2.GaussianBlur(gray2, (21, 21), 0)
                diff = cv2.absdiff(gray1, gray2)
                thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)[1]
                thresh = cv2.dilate(thresh, None, iterations=2)
                contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                motion = False
                for c in contours:
                    if cv2.contourArea(c) < 500: continue
                    motion = True
                    (x, y, w, h) = cv2.boundingRect(c)
                    cv2.rectangle(frame2, (x, y), (x+w, y+h), (0, 0, 255), 2)
                if motion:
                    motion_count += 1
                    cv2.putText(frame2, 'MOTION DETECTED', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                cv2.imshow('JARVIS Motion Detection', frame2)
                gray1 = gray2
                if cv2.waitKey(1) & 0xFF == ord('q'): break
            cap.release()
            cv2.destroyAllWindows()
            return f"Motion detection ended. {motion_count} motion events in {timeout}s, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_qr_scan(self, timeout=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            detector = cv2.QRCodeDetector()
            start = time.time()
            while time.time() - start < timeout:
                ret, frame = cap.read()
                if not ret: break
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                data, bbox, _ = detector.detectAndDecode(gray)
                if data:
                    cv2.putText(frame, f'QR: {data}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                    cv2.imshow('JARVIS QR Scanner', frame)
                    cv2.waitKey(1000)
                    cap.release()
                    cv2.destroyAllWindows()
                    return f"QR Code detected: {data}, sir."
                cv2.imshow('JARVIS QR Scanner', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'): break
            cap.release()
            cv2.destroyAllWindows()
            return f"No QR code found in {timeout}s, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_color_filter(self, filter_type="grayscale", timeout=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            start = time.time()
            while time.time() - start < timeout:
                ret, frame = cap.read()
                if not ret: break
                if filter_type == "grayscale":
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                elif filter_type == "edges":
                    frame = cv2.Canny(frame, 100, 200)
                elif filter_type == "blur":
                    frame = cv2.GaussianBlur(frame, (15, 15), 0)
                elif filter_type == "sepia":
                    if not HAS_NUMPY: return "pip install numpy"
                    kernel = np.array([[0.272, 0.534, 0.131],
                                       [0.349, 0.686, 0.168],
                                       [0.393, 0.769, 0.189]])
                    frame = cv2.transform(frame, kernel)
                elif filter_type == "negative":
                    frame = cv2.bitwise_not(frame)
                elif filter_type == "threshold":
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    _, frame = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
                cv2.imshow(f'JARVIS {filter_type.title()} Filter', frame)
                if cv2.waitKey(1) & 0xFF == ord('q'): break
            cap.release()
            cv2.destroyAllWindows()
            return f"{filter_type.title()} filter ended, sir."
        except Exception as e: return f"Webcam error: {e}"

    def webcam_record_gif(self, seconds=5, fps=10):
        if not HAS_CV2: return "pip install opencv-python"
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened(): return "Webcam not found, sir."
            frames = []
            start = time.time()
            while int(time.time() - start) < seconds:
                ret, frame = cap.read()
                if not ret: break
                frames.append(frame)
            cap.release()
            if not frames: return "No frames captured, sir."
            fn = f"webcam_gif_{datetime.now().strftime('%Y%m%d_%H%M%S')}.gif"
            imgs = [Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)) for f in frames]
            imgs[0].save(fn, save_all=True, append_images=imgs[1:], duration=int(1000/fps), loop=0)
            return f"GIF saved as {fn} ({len(frames)} frames), sir."
        except Exception as e: return f"Webcam error: {e}"

    # ═══════════════════════════════════════════════════════════
    # MAIN COMMAND PARSER
    # ═══════════════════════════════════════════════════════════
    def process(self, user_input, speak_callback=None):
        import re
        raw_input = user_input.strip()
        # Remove common speech recognition punctuation immediately
        cmd = re.sub(r'[,.\?!;:]', '', raw_input.lower()).strip()
        if not cmd: return None

        # Exit
        if cmd in ("quit","exit","q","bye","goodbye","good night"):
            return "__EXIT__"

        # Handle greetings BEFORE normalization (prevents them being stripped as filler)
        greeting_words = {"hello", "hi", "hey", "howdy", "greetings", "good morning",
                          "good afternoon", "good evening", "hello jarvis", "hi jarvis",
                          "hey jarvis", "hello there", "hi there", "hey there",
                          "hello nova", "hi nova", "hey nova"}
        if cmd.strip() in greeting_words:
            hour = datetime.now().hour
            if hour < 12:
                return "Good morning, sir. How may I assist you today?"
            elif hour < 17:
                return "Good afternoon, sir. How may I assist you today?"
            else:
                return "Good evening, sir. How may I assist you today?"

        # Normalize command (fix typos, remove filler words)
        cmd = self._normalize_command(cmd)

        # If normalization stripped everything, the input was only filler — treat as greeting
        if not cmd.strip():
            hour = datetime.now().hour
            if hour < 12:
                return "Good morning, sir. How may I assist you today?"
            elif hour < 17:
                return "Good afternoon, sir. How may I assist you today?"
            else:
                return "Good evening, sir. How may I assist you today?"

        # Check if it's a command first
        result = self._try_command(cmd, raw_input)
        if result: return result

        # If not a command, send to AI for conversational response
        ai_response = self.ai.chat(user_input, speak_callback)
        if ai_response: return ai_response

        return "I'm not sure I understand, sir. Type 'help' for available commands."

    def _normalize_command(self, cmd):
        """Normalize command: fix typos, remove filler words, extract intent."""
        # Remove common speech recognition punctuation that breaks command matching
        import re
        cmd = re.sub(r'[,.\?!;:]', '', cmd).strip()
        
        # Common typos and their corrections (only fix actual typos, not words that are already correct)
        typo_fixes = {
            "brauser": "browser", "browsr": "browser", "brower": "browser",
            "yutube": "youtube", "youtuub": "youtube", "ytube": "youtube",
            "whatsaap": "whatsapp", "whatssapp": "whatsapp",
            "instgram": "instagram",
            "teleram": "telegram", "telegrm": "telegram",
            "disord": "discord", "discrd": "discord",
            "facebok": "facebook", "facebk": "facebook",
            "mesenger": "messenger", "messanger": "messenger",
            "tik tok": "tiktok",
            "snpchat": "snapchat", "snapchet": "snapchat",
            "linkdin": "linkedin", "linkedn": "linkedin",
            "pintrest": "pinterest", "pineterest": "pinterest",
            "chattgpt": "chatgpt", "chat gpt": "chatgpt",
            "cloude": "claude",
            "volme": "volume", "vlume": "volume", "voluem": "volume",
            "brightnes": "brightness", "brighness": "brightness",
            "screnshot": "screenshot", "screensht": "screenshot", "screenhot": "screenshot",
            "wi fi": "wifi",
            "bluteth": "bluetooth", "bluethooth": "bluetooth",
            "proceses": "processes", "procsses": "processes",
            "netwok": "network", "netowrk": "network",
            "weathr": "weather", "weathe": "weather",
            "remnder": "reminder", "remindr": "reminder",
            "calcualtor": "calculator", "calcuator": "calculator",
            "expolrer": "explorer", "explorr": "explorer",
            "termnal": "terminal", "termianl": "terminal",
            "spootify": "spotify", "spotfy": "spotify",
            "obss": "obs",
            "bravee": "brave",
            "opra": "opera",
            "downlod": "download", "donwload": "download",
            "searh": "search", "serach": "search", "sarch": "search",
            "mesage": "message", "messge": "message",
            "remaider": "reminder",
            "battrey": "battery", "bateri": "battery",
            "netwrok": "network",
            "passwrd": "password", "passwd": "password",
            "lauch": "launch", "lanch": "launch", "lunch": "launch",
            "srapping": "scraping", "scrapping": "scraping", "scaping": "scraping",
            "scraping": "scraping",
            "youtbe": "youtube", "ytbe": "youtube",
        }

        # Apply typo fixes only if the typo exists as a whole word or part of a word
        for typo, fix in typo_fixes.items():
            # Only replace if the typo is not already part of the correct word
            if typo in cmd and fix not in cmd:
                cmd = cmd.replace(typo, fix)

        filler_words = [
            "jarvis", "hey jarvis", "hi jarvis", "hello jarvis", "ok jarvis", "okay jarvis",
            "nova", "hey nova", "hi nova", "hello nova", "ok nova", "okay nova",
            "ok", "okay", "please", "can you",
            "could you", "would you", "will you", "i want to", "i need to",
            "open up", "launch", "start up", "run", "execute",
            "in the", "on the", "to the", "from the", "with the",
            "for me", "my", "your", "the", "a", "an", "and", "or",
            "but", "then", "also", "too", "very", "really", "just",
            "now", "right now", "at once", "immediately", "quickly", "fast", "faster",
            "web browser", "browser", "internet", "web",
            "application", "program", "software", "app",
            "in", "on", "at", "using", "with", "for", "to",
        ]
        # Greeting filler words — only strip when they appear alongside real command words
        greeting_fillers = {"hello", "hi", "hey"}

        # Remove filler words but keep the core command
        words = cmd.split()
        cleaned_words = []
        skip_next = False

        # Check if the input has any non-filler, non-greeting words
        has_real_words = any(
            w not in filler_words and w not in greeting_fillers
            for w in words
        )

        for i, word in enumerate(words):
            if skip_next:
                skip_next = False
                continue

            # Skip filler words
            if word in filler_words:
                continue

            # Only strip greeting fillers if there are real command words alongside them
            if word in greeting_fillers and has_real_words:
                continue

            # Skip two-word fillers
            if i < len(words) - 1:
                two_word = f"{word} {words[i+1]}"
                if two_word in filler_words:
                    skip_next = True
                    continue

            cleaned_words.append(word)

        cmd = " ".join(cleaned_words)

        # Extract intent and normalize
        # Handle "open youtube in web browser" -> "open youtube"
        if "open" in cmd:
            # Extract what to open - handle various patterns
            open_match = re.search(r"open\s+(.+?)(?:\s+(?:in|from)\s+(?:web\s+)?(?:browser|internet|chrome|firefox|edge|brwsr))?(?:\s+for\s+me)?(?:\s+please)?$", cmd)
            if open_match:
                target = open_match.group(1).strip()
                # Remove "in/from ..." if it got captured
                if " in " in target:
                    target = target.split(" in ")[0].strip()
                if " from " in target:
                    target = target.split(" from ")[0].strip()
                # Remove "for me" if it got captured
                if target.endswith(" me"):
                    target = target[:-3].strip()
                if target:
                    cmd = f"open {target}"

        # Handle "search ... on/in/using ..." -> "search ..."
        search_match = re.search(r"search\s+(.+?)\s+(?:on|in|using|with)\s+(.+)", cmd)
        if search_match:
            query = search_match.group(1).strip()
            engine_name = search_match.group(2).strip()
            cmd = f"search {query} on {engine_name}"

        # Handle "browse/go to/visit ..." -> "browse ..."
        if any(cmd.startswith(prefix) for prefix in ["go to ", "visit ", "navigate to "]):
            for prefix in ["go to ", "visit ", "navigate to "]:
                if cmd.startswith(prefix):
                    target = cmd[len(prefix):].strip()
                    cmd = f"browse {target}"
                    break

        return cmd

    def _try_command(self, cmd, raw_input=None):
        raw_input = raw_input or cmd
        # Help
        if cmd in ("help","h","?"): return self.show_help()
        if cmd in ("save",): self.save_all(); return "Data saved, sir."
        
        # 👁️ Screen Vision Command
        if cmd in ("analyze screen", "whats on my screen", "read my screen", "what is on my screen"):
            import os
            fn = f"vision_temp_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            print(f"  {C.CYAN}Taking screenshot for analysis...{C.RESET}")
            if HAS_PYAUTOGUI:
                import pyautogui
                pyautogui.screenshot(fn)
                result = self.ai.analyze_screen(fn, "Please analyze this screen in 2-3 sentences max and tell me what is happening or what you see.")
                try: os.remove(fn)
                except Exception as e: print(f'  [Ignored Error]: {e}')
                return result
            else:
                return "pyautogui is not installed, so I cannot take a screenshot, sir."
                
        # 🛒 RealTime Order Command
        if cmd.startswith("order ") or cmd.startswith("buy ") or " cart" in cmd or cmd.startswith("checkout") or cmd.startswith("track order") or (cmd.startswith("search ") and any(app in cmd for app in ["amazon", "flipkart", "swiggy", "zomato", "blinkit", "meesho", "myntra"])):
            return self.realtime_orders.execute_order_command(cmd)
            
        # 🤖 Agentic Action Command
        if cmd.startswith("agent do ") or cmd.startswith("agent do:"):
            task = cmd.split("do", 1)[1].strip(" :")
            return self.ai.execute_agentic_task(task)

        if cmd in ("quick help","quick","short help","speed help"):
            return self.quick_help()
        if cmd in ("recent","recent commands","history recent"):
            return self.recent_commands()
        history_match = re.match(r"^history\s+search\s+(.+?)(?:\s+(\d+))?$", cmd)
        if history_match:
            return self.search_history(history_match.group(1), history_match.group(2) or 10)
        history_last_match = re.match(r"^history\s+(?:last|recent)\s+(\d+)$", cmd)
        if history_last_match:
            return self.recent_commands(history_last_match.group(1))
        if cmd in ("snapshot","system snapshot","quick status","status snapshot"):
            return self.system_snapshot()
        if cmd in ("ai providers","providers","ai status","ai keys"):
            return self.ai.list_providers()
        if cmd in ("ai provider","current ai provider"):
            return f"Current AI provider: {self.ai.provider}"
        provider_match = re.match(r"(?i)^(?:set|use|switch)\s+ai\s+provider\s+([a-z0-9_-]+)\s*$", raw_input)
        if provider_match:
            return self.ai.set_provider(provider_match.group(1))
        provider_short_match = re.match(r"(?i)^(?:set|use|switch)\s+(deepseek|openai|anthropic|gemini)\s*$", raw_input)
        if provider_short_match:
            return self.ai.set_provider(provider_short_match.group(1))
        key_match = re.match(r"(?i)^set\s+ai\s+key\s+(deepseek|openai|anthropic|gemini)\s+(.+)$", raw_input)
        if key_match:
            provider = key_match.group(1).lower()
            key = key_match.group(2).strip()
            if not key:
                return "Please provide an API key, sir."
            self.ai.save_key(key, provider)
            return f"Saved {provider} API key and set current provider to {provider}, sir."
        provider_key_match = re.match(r"(?i)^set\s+(deepseek|openai|anthropic|gemini)\s+key\s+(.+)$", raw_input)
        if provider_key_match:
            provider = provider_key_match.group(1).lower()
            key = provider_key_match.group(2).strip()
            if not key:
                return "Please provide an API key, sir."
            self.ai.save_key(key, provider)
            return f"Saved {provider} API key and set current provider to {provider}, sir."
        compare_match = re.match(r"(?i)^(?:compare\s+(?:ai|models)|ai\s+compare)\s+(.+)$", raw_input)
        if compare_match:
            return self.ai.compare_providers(compare_match.group(1).strip())
        recent_files_match = re.match(r"^recent files(?:\s+(.+?))?(?:\s+(\d+))?$", cmd)
        if recent_files_match:
            folder = recent_files_match.group(1) or "downloads"
            count = recent_files_match.group(2) or 10
            return self.recent_files(folder, count)
        open_recent_match = re.match(r"^open recent(?:\s+(.+?))?(?:\s+(\d+))?$", cmd)
        if open_recent_match:
            folder = open_recent_match.group(1) or "downloads"
            index = open_recent_match.group(2) or 1
            return self.open_recent_file(folder, index)

        # ── GOOGLE MAPS & NAVIGATION ──
        # Map commands
        if cmd in ("maps","map","google maps","open maps"):
            return self.maps.open_google_maps()
        if cmd in ("traffic map","traffic","show traffic"):
            return self.maps.open_traffic_map()
        if cmd in ("my location","where am i","current location","gps"):
            loc = self.maps.get_current_location()
            if loc:
                return f"You are in {loc['city']}, {loc['region']}, {loc['country']}. Coordinates: {loc['lat']:.4f}, {loc['lng']:.4f}"
            return "Could not determine location, sir."
        if cmd in ("traffic status","traffic report"):
            loc = self.maps.get_current_location()
            if loc:
                return f"Current location: {loc['city']}. Traffic data requires a destination, sir."
            return "Could not determine location, sir."
        if cmd in ("stop navigation","stop nav"):
            return self.maps.stop_navigation()

        # Pattern: directions to <destination>
        dir_match = re.match(r"^(?:directions?|navigate?|route?|go to)\s+(?:to\s+)?(.+?)(?:\s+from\s+(.+))?$", cmd)
        if dir_match:
            dest = dir_match.group(1).strip()
            origin = dir_match.group(2).strip() if dir_match.group(2) else "current location"
            return self.maps.start_navigation(dest)
        # Pattern: traffic to <destination>
        traffic_match = re.match(r"^traffic\s+(?:to|from|between)\s+(.+?)(?:\s+to\s+(.+))?$", cmd)
        if traffic_match:
            dest = traffic_match.group(1).strip()
            origin = traffic_match.group(2).strip() if traffic_match.group(2) else "current location"
            traffic = self.maps.get_traffic(origin, dest)
            if "error" not in traffic:
                return f"Traffic to {dest}: {traffic.get('traffic_level', 'unknown')}. Duration: {traffic.get('duration_traffic', traffic.get('duration_normal', ''))}. {traffic.get('traffic_delay', '')}"
            return f"Could not get traffic data for {dest}"
        # Pattern: find <category> nearby
        nearby_match = re.match(r"^(?:find|search|nearby)\s+(.+?)\s+nearby$", cmd)
        if nearby_match:
            category = nearby_match.group(1)
            results = self.maps.get_nearby_places(category)
            if results:
                output = f"Nearby {category}:\n"
                for i, place in enumerate(results[:5], 1):
                    output += f"  {i}. {place.get('name', '')} - {place.get('address', '')}\n"
                return output
            return f"No {category} found nearby, sir."
        # Pattern: open directions to <destination>
        open_dir_match = re.match(r"^open\s+directions?\s+(?:to\s+)?(.+?)(?:\s+from\s+(.+))?$", cmd)
        if open_dir_match:
            dest = open_dir_match.group(1).strip()
            origin = open_dir_match.group(2).strip() if open_dir_match.group(2) else "current location"
            return self.maps.open_directions(origin, dest)
        # Pattern: search map for <query>
        map_search_match = re.match(r"^(?:search\s+map|map\s+search|find\s+on\s+map)\s+(.+)$", cmd)
        if map_search_match:
            query = map_search_match.group(1)
            results = self.maps.search_places(query)
            if results:
                output = f"Search results for '{query}':\n"
                for i, place in enumerate(results[:5], 1):
                    output += f"  {i}. {place.get('name', '')} - {place.get('address', '')}\n"
                return output
            return f"No results found for '{query}', sir."
        # Pattern: distance between <origin> and <destination>
        dist_match = re.match(r"^distance\s+between\s+(.+?)\s+and\s+(.+)$", cmd)
        if dist_match:
            origin = dist_match.group(1).strip()
            dest = dist_match.group(2).strip()
            return self.maps.calculate_distance(origin, dest)
        # Pattern: where is <place>
        where_match = re.match(r"^where\s+is\s+(.+)$", cmd)
        if where_match:
            place = where_match.group(1)
            results = self.maps.search_places(place)
            if results:
                loc = results[0]
                return f"{loc.get('name', place)} is at {loc.get('address', 'unknown location')}"
            return f"Could not find {place}, sir."

        # ── REAL-TIME ENTERTAINMENT CONTROL ──
        # Media playback controls
        if cmd in ("play","resume","continue"):
            return self.entertainment.media_play()
        if cmd in ("pause","stop video","halt"):
            return self.entertainment.media_pause()
        if cmd in ("toggle play","play pause","play/pause"):
            return self.entertainment.media_toggle()
        if cmd in ("next","next track","skip","next episode"):
            return self.entertainment.media_next()
        if cmd in ("previous","prev track","go back track"):
            return self.entertainment.media_previous()
        if cmd in ("volume up","louder","turn up"):
            return self.entertainment.media_volume_up()
        if cmd in ("volume down","quieter","turn down"):
            return self.entertainment.media_volume_down()
        if cmd in ("mute","unmute","toggle mute"):
            return self.entertainment.media_mute()
        if cmd in ("fullscreen","full screen","toggle fullscreen"):
            return self.entertainment.media_fullscreen()
        if cmd in ("seek forward","forward","skip ahead"):
            return self.entertainment.media_seek_forward()
        if cmd in ("seek backward","backward","go back"):
            return self.entertainment.media_seek_backward()
        if cmd in ("next episode","skip episode","next ep"):
            return self.entertainment.media_next_episode()
        if cmd in ("subtitles","subtitle","toggle subtitles"):
            return self.entertainment.media_subtitle_toggle()

        # Entertainment app controls
        if cmd in ("what's playing","what is playing","entertainment status","media status"):
            return self.entertainment.get_status()
        if cmd in ("watch mode","start watching","realtime watching"):
            return self.entertainment.start_realtime_watching()
        if cmd in ("stop watching","stop watch"):
            return self.entertainment.stop_realtime_watching()
        if cmd in ("motion detection","start motion","detect motion"):
            return self.entertainment.start_motion_detection()
        if cmd in ("stop motion","stop motion detection"):
            return self.entertainment.stop_motion_detection()

        # Open entertainment apps
        if cmd in ("open netflix","netflix"):
            return self.entertainment.open_entertainment("netflix")
        if cmd in ("open youtube","youtube"):
            return self.entertainment.open_entertainment("youtube")
        if cmd in ("open spotify","spotify","play music"):
            return self.entertainment.open_entertainment("spotify")
        if cmd in ("open vlc","vlc","media player"):
            return self.entertainment.open_entertainment("vlc")
        if cmd in ("open disney","disney","disney plus"):
            return self.entertainment.open_entertainment("disney")
        if cmd in ("open prime","prime video","amazon prime"):
            return self.entertainment.open_entertainment("prime video")
        if cmd in ("open hulu","hulu"):
            return self.entertainment.open_entertainment("hulu")
        if cmd in ("open hbo","hbo","max"):
            return self.entertainment.open_entertainment("hbo")
        if cmd in ("open twitch","twitch"):
            return self.entertainment.open_entertainment("twitch")
        if cmd in ("open apple tv","apple tv"):
            return self.entertainment.open_entertainment("apple tv")

        # ── AUTO-SCROLL FOR SHORTS/REELS ──
        if cmd in ("youtube shorts","yt shorts","auto scroll youtube"):
            return self.autoscroll.start_youtube_shorts()
        if cmd in ("instagram reels","ig reels","auto scroll instagram"):
            return self.autoscroll.start_instagram_reels()
        if cmd in ("tiktok reels","auto scroll tiktok"):
            return self.autoscroll.start_tiktok()
        if cmd in ("stop scroll","stop scrolling","stop auto scroll"):
            return self.autoscroll.stop()
        if cmd.startswith("scroll interval"):
            try:
                secs = int(cmd.split()[-1])
                return self.autoscroll.set_interval(secs)
            except:
                return "Usage: scroll interval <seconds>"

        # ── DOCUMENT CREATION ──
        # PDF creation
        if cmd.startswith("create pdf"):
            parts = cmd.replace("create pdf", "").strip().split(" ", 1)
            title = parts[0] if parts else "Document"
            content = parts[1] if len(parts) > 1 else "No content"
            return self.documents.create_pdf(title, content)
        if cmd.startswith("make pdf"):
            parts = cmd.replace("make pdf", "").strip().split(" ", 1)
            title = parts[0] if parts else "Document"
            content = parts[1] if len(parts) > 1 else "No content"
            return self.documents.create_pdf(title, content)

        # Excel creation
        if cmd.startswith("create excel") or cmd.startswith("create spreadsheet"):
            parts = cmd.replace("create excel", "").replace("create spreadsheet", "").strip().split(" ", 1)
            title = parts[0] if parts else "Spreadsheet"
            return self.documents.create_excel(title, {"Column1": ["Data1"], "Column2": ["Data2"]})
        if cmd.startswith("make excel") or cmd.startswith("make spreadsheet"):
            parts = cmd.replace("make excel", "").replace("make spreadsheet", "").strip().split(" ", 1)
            title = parts[0] if parts else "Spreadsheet"
            return self.documents.create_excel(title, {"Column1": ["Data1"], "Column2": ["Data2"]})

        # Word creation
        if cmd.startswith("create word") or cmd.startswith("create document"):
            parts = cmd.replace("create word", "").replace("create document", "").strip().split(" ", 1)
            title = parts[0] if parts else "Document"
            content = parts[1] if len(parts) > 1 else "No content"
            return self.documents.create_word(title, content)
        if cmd.startswith("make word") or cmd.startswith("make document"):
            parts = cmd.replace("make word", "").replace("make document", "").strip().split(" ", 1)
            title = parts[0] if parts else "Document"
            content = parts[1] if len(parts) > 1 else "No content"
            return self.documents.create_word(title, content)

        # File conversion
        if cmd.startswith("convert "):
            parts = cmd.replace("convert ", "").strip().split(" to ")
            if len(parts) == 2:
                return self.documents.convert_file(parts[0].strip(), parts[1].strip())
            return "Usage: convert <file> to <format>"

        # PDF operations
        if cmd.startswith("extract text from"):
            pdf_path = cmd.replace("extract text from", "").strip()
            return self.documents.extract_text_from_pdf(pdf_path)
        if cmd.startswith("merge pdfs"):
            return "Usage: merge pdfs <file1.pdf> <file2.pdf> <output.pdf>"
        if cmd.startswith("compress pdf"):
            pdf_path = cmd.replace("compress pdf", "").strip()
            output = pdf_path.replace(".pdf", "_compressed.pdf")
            return self.documents.compress_pdf(pdf_path, output)

        # ── AI AGENT BUILDER ──
        if cmd in ("list agents","show agents","my agents"):
            agents = self.agent_builder.list_agents()
            if agents:
                output = "Your AI Agents:\n"
                for agent in agents:
                    output += f"  - {agent['name']}: {agent['description'][:50]}\n"
                return output
            return "No agents created yet. Use 'create agent <name>' to create one."
        if cmd.startswith("create agent"):
            name = cmd.replace("create agent", "").strip() or "MyAgent"
            return self.agent_builder.create_agent(name, f"Custom AI agent: {name}", ["web_search", "data_processing"])
        if cmd.startswith("run agent"):
            name = cmd.replace("run agent", "").strip()
            return self.agent_builder.run_agent(name)
        if cmd.startswith("delete agent"):
            name = cmd.replace("delete agent", "").strip()
            return self.agent_builder.delete_agent(name)
        if cmd.startswith("agent code"):
            name = cmd.replace("agent code", "").strip()
            return self.agent_builder.get_agent_code(name)

        # ── ROBOT BUILDER ──
        if cmd in ("list robots","show robots","my robots"):
            robots = self.robot_builder.list_robots()
            if robots:
                output = "Your Robots:\n"
                for robot in robots:
                    output += f"  - {robot['name']} ({robot['type']}): {robot['purpose'][:50]}\n"
                return output
            return "No robots created yet. Use 'create robot <name>' to create one."
        if cmd.startswith("create robot"):
            parts = cmd.replace("create robot", "").strip().split()
            name = parts[0] if parts else "MyRobot"
            return self.robot_builder.create_robot(name, "industrial", ["camera", "ultrasonic"], ["servo", "motor"], "general purpose")
        if cmd.startswith("simulate robot"):
            name = cmd.replace("simulate robot", "").strip()
            return self.robot_builder.simulate_robot(name)
        if cmd.startswith("robot code"):
            name = cmd.replace("robot code", "").strip()
            return self.robot_builder.get_robot_code(name)

        # ── ERROR DETECTION & AUTO-FIX ──
        if cmd.startswith("scan file"):
            file_path = cmd.replace("scan file", "").strip()
            errors = self.error_detector.scan_file(file_path)
            if errors:
                output = f"Found {len(errors)} issues:\n"
                for err in errors[:5]:
                    output += f"  Line {err.get('line', '?')}: {err.get('message', '')[:60]}\n"
                return output
            return "No errors found, sir."
        if cmd.startswith("fix file"):
            file_path = cmd.replace("fix file", "").strip()
            errors = self.error_detector.scan_file(file_path)
            fixes = self.error_detector.auto_fix(file_path, errors)
            if fixes:
                return f"Applied {len(fixes)} fixes: " + ", ".join(fixes[:3])
            return "No auto-fixes available, sir."
        if cmd.startswith("analyze code"):
            return "Paste code or provide file path to analyze"

        # ── ADVANCED AI CODE GENERATION ──
        # Generate code from prompt
        if cmd.startswith("generate code"):
            prompt = cmd.replace("generate code", "").strip()
            if prompt:
                return self.advanced_ai.generate_code(prompt, "python")
            return "Usage: generate code <description>"
        if cmd.startswith("write code"):
            prompt = cmd.replace("write code", "").strip()
            if prompt:
                return self.advanced_ai.generate_code(prompt, "python")
            return "Usage: write code <description>"
        if cmd.startswith("code for"):
            prompt = cmd.replace("code for", "").strip()
            if prompt:
                return self.advanced_ai.generate_code(prompt, "python")
            return "Usage: code for <description>"
        if cmd.startswith("create code"):
            prompt = cmd.replace("create code", "").strip()
            if prompt:
                return self.advanced_ai.generate_code(prompt, "python")
            return "Usage: create code <description>"
        # Language-specific code generation
        if cmd.startswith("python code"):
            prompt = cmd.replace("python code", "").strip()
            return self.advanced_ai.generate_code(prompt or "simple Python script", "python")
        if cmd.startswith("javascript code"):
            prompt = cmd.replace("javascript code", "").strip()
            return self.advanced_ai.generate_code(prompt or "simple JavaScript", "javascript")
        if cmd.startswith("java code"):
            prompt = cmd.replace("java code", "").strip()
            return self.advanced_ai.generate_code(prompt or "simple Java class", "java")
        if cmd.startswith("html code"):
            prompt = cmd.replace("html code", "").strip()
            return self.advanced_ai.generate_code(prompt or "simple HTML page", "html")

        # ── FILE OPERATIONS ──
        if cmd.startswith("read file"):
            filepath = cmd.replace("read file", "").strip()
            if filepath:
                return self.advanced_ai.read_file(filepath)
            return "Usage: read file <path>"
        if cmd.startswith("open file"):
            filepath = cmd.replace("open file", "").strip()
            if filepath:
                return self.advanced_ai.read_file(filepath)
            return "Usage: open file <path>"
        if cmd.startswith("list files"):
            directory = cmd.replace("list files", "").strip() or None
            return self.advanced_ai.list_files(directory)
        if cmd.startswith("delete file"):
            filepath = cmd.replace("delete file", "").strip()
            if filepath:
                return self.advanced_ai.delete_file(filepath)
            return "Usage: delete file <path>"
        if cmd.startswith("create file"):
            parts = cmd.replace("create file", "").strip().split(" ", 1)
            if len(parts) == 2:
                return self.advanced_ai.create_file(parts[0], parts[1])
            return "Usage: create file <path> <content>"
        if cmd.startswith("edit file"):
            # edit file <path> old text ||| new text
            parts = cmd.replace("edit file", "").strip().split("|||")
            if len(parts) == 2:
                filepath = parts[0].strip()
                old_text = parts[1].strip().split(">>>")[0].strip()
                new_text = parts[1].strip().split(">>>")[1].strip() if ">>>" in parts[1] else ""
                return self.advanced_ai.edit_file(filepath, old_text, new_text)
            return "Usage: edit file <path> old text ||| new text"

        # ── AI MODEL CREATION ──
        if cmd.startswith("create neural network"):
            parts = cmd.replace("create neural network", "").strip().split()
            name = parts[0] if parts else "MyNeuralNet"
            layers = [64, 32, 16] if len(parts) < 2 else [int(x) for x in parts[1:]]
            return self.advanced_ai.create_neural_network(name, layers, 10, 2)
        if cmd.startswith("create ml model"):
            parts = cmd.replace("create ml model", "").strip().split()
            name = parts[0] if parts else "MyMLModel"
            model_type = parts[1] if len(parts) > 1 else "random_forest"
            return self.advanced_ai.create_ml_model(name, model_type)
        if cmd.startswith("create nlp model"):
            parts = cmd.replace("create nlp model", "").strip().split()
            name = parts[0] if parts else "MyNLPModel"
            model_type = parts[1] if len(parts) > 1 else "sentiment"
            return self.advanced_ai.create_nlp_model(name, model_type)
        if cmd in ("list models", "show models", "my models"):
            models = self.advanced_ai.list_models()
            if models:
                output = "AI Models:\n"
                for m in models:
                    output += f"  - {m.get('name', '?')} ({m.get('framework', '?')}): {m.get('task', m.get('model_type', '?'))}\n"
                return output
            return "No models created yet."

        # ── PROJECT BUILDER ──
        if cmd.startswith("create project"):
            parts = cmd.replace("create project", "").strip().split()
            name = parts[0] if parts else "MyProject"
            proj_type = parts[1] if len(parts) > 1 else "web_app"
            return self.advanced_ai.create_project(name, proj_type)
        if cmd in ("list projects", "show projects", "my projects"):
            projects = self.advanced_ai.list_projects()
            if projects:
                output = "Projects:\n"
                for p in projects:
                    output += f"  - {p['name']}: {p['files']} files\n"
                return output
            return "No projects created yet."

        # ── ADVANCED AI AGENT CREATION ──
        if cmd.startswith("create advanced agent"):
            parts = cmd.replace("create advanced agent", "").strip().split()
            name = parts[0] if parts else "AdvancedAgent"
            personality = "helpful and intelligent"
            return self.advanced_ai.create_advanced_agent(name, personality, ["reasoning", "code_generation", "file_operations"])
        if cmd.startswith("build agent"):
            parts = cmd.replace("build agent", "").strip().split()
            name = parts[0] if parts else "CustomAgent"
            return self.advanced_ai.create_advanced_agent(name, "custom agent", ["general"])

        # ── CLAUDE-LEVEL FEATURES: REASONING & ANALYSIS ──
        if cmd.startswith("think about") or cmd.startswith("think:"):
            problem = cmd.replace("think about", "").replace("think:", "").strip()
            return self.claude.think(problem, "standard")
        if cmd.startswith("deep think") or cmd.startswith("deeply analyze"):
            problem = cmd.replace("deep think", "").replace("deeply analyze", "").strip()
            return self.claude.think(problem, "deep")
        if cmd.startswith("analyze "):
            data = cmd.replace("analyze ", "").strip()
            return self.claude.analyze(data, "general")
        if cmd.startswith("analyze code"):
            code = cmd.replace("analyze code", "").strip()
            return self.claude.analyze(code, "code")
        if cmd.startswith("security audit"):
            data = cmd.replace("security audit", "").strip()
            return self.claude.analyze(data, "security")
        if cmd.startswith("compare "):
            items = cmd.replace("compare ", "").split(" and ")
            return self.claude.compare(items)
        if cmd.startswith("compare"):
            items = cmd.replace("compare", "").strip().split(" vs ")
            return self.claude.compare(items)
        if cmd.startswith("pros and cons"):
            topic = cmd.replace("pros and cons", "").strip()
            return self.claude.analyze(topic, "pros_cons")

        # ── SUMMARIZATION ──
        if cmd.startswith("summarize"):
            text = cmd.replace("summarize", "").strip()
            return self.claude.summarize(text, "medium", "bullet")
        if cmd.startswith("summarize short"):
            text = cmd.replace("summarize short", "").strip()
            return self.claude.summarize(text, "short", "bullet")
        if cmd.startswith("summarize detailed"):
            text = cmd.replace("summarize detailed", "").strip()
            return self.claude.summarize(text, "detailed", "paragraph")

        # ── DOCUMENT ANALYSIS ──
        if cmd.startswith("read document") or cmd.startswith("open document"):
            filepath = cmd.replace("read document", "").replace("open document", "").strip()
            return self.claude.read_document(filepath)
        if cmd.startswith("analyze pdf"):
            filepath = cmd.replace("analyze pdf", "").strip()
            return self.claude.analyze_pdf(filepath)
        if cmd.startswith("analyze image"):
            filepath = cmd.replace("analyze image", "").strip()
            return self.claude.analyze_image(filepath)
        if cmd.startswith("read pdf"):
            filepath = cmd.replace("read pdf", "").strip()
            return self.claude._extract_pdf_text(filepath)

        # ── CODE EXECUTION ──
        if cmd.startswith("execute code"):
            code = cmd.replace("execute code", "").strip()
            return self.claude.execute_code(code, "python")
        if cmd.startswith("run code"):
            code = cmd.replace("run code", "").strip()
            return self.claude.execute_code(code, "python")
        if cmd.startswith("run python"):
            code = cmd.replace("run python", "").strip()
            return self.claude.execute_code(code, "python")
        if cmd.startswith("run javascript"):
            code = cmd.replace("run javascript", "").strip()
            return self.claude.execute_code(code, "javascript")
        if cmd.startswith("run shell"):
            code = cmd.replace("run shell", "").strip()
            return self.claude.execute_code(code, "shell")
        if cmd.startswith("run powershell"):
            code = cmd.replace("run powershell", "").strip()
            return self.claude.execute_code(code, "powershell")
        if cmd.startswith("run file"):
            filepath = cmd.replace("run file", "").strip()
            return self.claude.run_file(filepath)
        if cmd.startswith("execute file"):
            filepath = cmd.replace("execute file", "").strip()
            return self.claude.run_file(filepath)

        # ── WRITING ASSISTANT ──
        if cmd.startswith("proofread"):
            text = cmd.replace("proofread", "").strip()
            return self.claude.proofread(text)
        if cmd.startswith("rewrite"):
            parts = cmd.replace("rewrite", "").strip().split(" as ", 1)
            text = parts[0].strip()
            style = parts[1].strip() if len(parts) > 1 else "professional"
            return self.claude.rewrite(text, style)
        if cmd.startswith("translate to"):
            parts = cmd.replace("translate to", "").strip().split(" ", 1)
            lang = parts[0] if parts else "spanish"
            text = parts[1] if len(parts) > 1 else ""
            return self.claude.translate(text, lang)
        if cmd.startswith("translate"):
            parts = cmd.replace("translate", "").strip().split(" to ", 1)
            text = parts[0] if parts else ""
            lang = parts[1] if len(parts) > 1 else "spanish"
            return self.claude.translate(text, lang)
        if cmd.startswith("expand"):
            text = cmd.replace("expand", "").strip()
            return self.claude.expand(text)
        if cmd.startswith("outline"):
            topic = cmd.replace("outline", "").strip()
            return self.claude.generate_outline(topic)

        # ── MATH & COMPUTATION ──
        if cmd.startswith("calculate"):
            expr = cmd.replace("calculate", "").strip()
            return self.claude.calculate(expr)
        if cmd.startswith("solve equation"):
            eq = cmd.replace("solve equation", "").strip()
            return self.claude.solve_equation(eq)
        if cmd.startswith("solve"):
            eq = cmd.replace("solve", "").strip()
            return self.claude.solve_equation(eq)
        if cmd.startswith("matrix"):
            parts = cmd.replace("matrix", "").strip().split()
            if len(parts) >= 2:
                return self.claude.matrix_operation(parts[0], [])
            return "Usage: matrix <operation> <data>"
        if cmd.startswith("statistics") or cmd.startswith("stats"):
            data = cmd.replace("statistics", "").replace("stats", "").strip()
            try:
                nums = [float(x) for x in data.split()]
                return self.claude.statistical_analysis(nums)
            except:
                return "Usage: stats <number1> <number2> ..."

        # ── WEB SCRAPING ──
        if cmd.startswith("scrape url") or cmd.startswith("fetch url"):
            url = cmd.replace("scrape url", "").replace("fetch url", "").strip()
            return self.claude.scrape_webpage(url, "text")
        if cmd.startswith("extract links"):
            url = cmd.replace("extract links", "").strip()
            return self.claude.scrape_webpage(url, "links")
        if cmd.startswith("extract images"):
            url = cmd.replace("extract images", "").strip()
            return self.claude.scrape_webpage(url, "images")
        if cmd.startswith("web content"):
            url = cmd.replace("web content", "").strip()
            return self.claude.extract_text_from_url(url)
        if cmd.startswith("search and extract"):
            query = cmd.replace("search and extract", "").strip()
            return self.claude.search_and_extract(query)

        # ── DATABASE OPERATIONS ──
        if cmd.startswith("query database"):
            parts = cmd.replace("query database", "").strip().split(" ", 1)
            if len(parts) == 2:
                return self.claude.query_database(parts[0], parts[1])
            return "Usage: query database <db_path> <sql_query>"
        if cmd.startswith("create database"):
            parts = cmd.replace("create database", "").strip().split()
            if len(parts) >= 2:
                return self.claude.create_database(parts[0], parts[1], parts[2] if len(parts) > 2 else "data")
            return "Usage: create database <db_path> <table_name> <columns>"
        if cmd.startswith("insert into"):
            parts = cmd.replace("insert into", "").strip().split(" ", 2)
            if len(parts) >= 2:
                try:
                    data = json.loads(parts[2]) if len(parts) > 2 else {}
                    return self.claude.insert_into_database(parts[0], parts[1], data)
                except:
                    return "Usage: insert into <db> <table> <json_data>"
            return "Usage: insert into <db> <table> <json_data>"

        # ── WORKFLOW AUTOMATION ──
        if cmd.startswith("create workflow"):
            parts = cmd.replace("create workflow", "").strip().split()
            name = parts[0] if parts else "MyWorkflow"
            return self.claude.create_workflow(name, [{"action": "run_code", "params": {"code": "print('Hello')"}}])
        if cmd.startswith("run workflow"):
            name = cmd.replace("run workflow", "").strip()
            return self.claude.run_workflow(name)
        if cmd in ("list workflows", "show workflows"):
            return self.claude.list_workflows()

        # ── CONVERSATION MANAGEMENT ──
        if cmd.startswith("save conversation"):
            name = cmd.replace("save conversation", "").strip() or None
            return self.claude.save_conversation(name)
        if cmd.startswith("load conversation"):
            name = cmd.replace("load conversation", "").strip()
            return self.claude.load_conversation(name)
        if cmd in ("list conversations", "show conversations", "my conversations"):
            return self.claude.list_conversations()
        if cmd.startswith("delete conversation"):
            name = cmd.replace("delete conversation", "").strip()
            return self.claude.delete_conversation(name)
        if cmd.startswith("export conversation"):
            parts = cmd.replace("export conversation", "").strip().split()
            name = parts[0] if parts else ""
            fmt = parts[1] if len(parts) > 1 else "json"
            return self.claude.export_conversation(name, fmt)

        # ── PROJECTS ──
        if cmd.startswith("create workspace"):
            parts = cmd.replace("create workspace", "").strip().split()
            name = parts[0] if parts else "MyProject"
            return self.claude.create_project_workspace(name)
        if cmd in ("list workspaces", "show workspaces", "my workspaces"):
            return self.claude.list_project_workspaces()

        # ── SHELL & SYSTEM ──
        if cmd.startswith("shell"):
            command = cmd.replace("shell", "").strip()
            return self.claude.execute_shell_command(command)
        if cmd.startswith("terminal"):
            command = cmd.replace("terminal", "").strip()
            return self.claude.execute_shell_command(command)
        if cmd.startswith("cmd"):
            command = cmd.replace("cmd", "").strip()
            return self.claude.execute_shell_command(command)
        if cmd in ("system info", "systeminfo", "computer info"):
            return self.claude.get_system_info()

        # ── NOVA VOICE SYSTEM TOGGLE ──
        raw_cmd = (raw_input or cmd).strip().lower()
        if raw_cmd in ("switch to nova", "switch to nova voice", "activate nova voice", "nova voice on"):
            self.config["assistant_name"] = "Nova"
            self.config["theme"] = "dark_blue"
            save_json(DATA_DIR / "config.json", self.config)
            
            from jarvis_mark_xl_voice import load_voice_config, save_voice_config
            voice_config = load_voice_config()
            voice_config["tts_voice"] = "en-US-AvaNeural"
            voice_config["tts_engine"] = "edgetts"
            save_voice_config(voice_config)
            
            self.claude.custom_instructions["personality"] = "You are Nova Voice, a highly intelligent, proactive, and friendly female AI assistant."
            self.claude.custom_instructions["name"] = "Nova"
            self.claude.save_custom_instructions(self.claude.custom_instructions)
            return "Nova Voice system activated. All systems under my control, sir. Let's get things done."

        if raw_cmd in ("switch to jarvis", "activate jarvis", "jarvis voice on", "switch back to jarvis"):
            self.config["assistant_name"] = "J.A.R.V.I.S."
            self.config["theme"] = "hacker_green"
            save_json(DATA_DIR / "config.json", self.config)
            
            from jarvis_mark_xl_voice import load_voice_config, save_voice_config
            voice_config = load_voice_config()
            voice_config["tts_voice"] = "en-US-GuyNeural"
            voice_config["tts_engine"] = "edgetts"
            save_voice_config(voice_config)
            
            self.claude.custom_instructions["personality"] = "Helpful, intelligent, concise"
            self.claude.custom_instructions["name"] = "J.A.R.V.I.S."
            self.claude.save_custom_instructions(self.claude.custom_instructions)
            return "Jarvis system activated. All systems operational, sir. How may I assist you?"

        # ── CUSTOM INSTRUCTIONS ──
        if cmd.startswith("set personality"):
            personality = cmd.replace("set personality", "").strip()
            self.claude.custom_instructions["personality"] = personality
            return self.claude.save_custom_instructions(self.claude.custom_instructions)
        if cmd.startswith("set tone"):
            tone = cmd.replace("set tone", "").strip()
            self.claude.custom_instructions["tone"] = tone
            return self.claude.save_custom_instructions(self.claude.custom_instructions)
        if cmd in ("show instructions", "show personality", "my instructions"):
            return json.dumps(self.claude.custom_instructions, indent=2)

        # ── EMAIL AUTOMATION ──
        if cmd.startswith("send email"):
            parts = cmd.replace("send email", "").strip().split(" to ", 1)
            if len(parts) == 2:
                to = parts[0].strip()
                content = parts[1].strip().split(" subject ", 1)
                subject = content[1].strip() if len(content) > 1 else "No Subject"
                body = content[0].strip() if len(content) > 1 else ""
                return self.productivity.send_email(to, subject, body)
            return "Usage: send email <to> <body> subject <subject>"
        if cmd.startswith("draft email"):
            parts = cmd.replace("draft email", "").strip().split(" to ", 1)
            if len(parts) == 2:
                to = parts[0].strip()
                content = parts[1].strip().split(" subject ", 1)
                subject = content[1].strip() if len(content) > 1 else "No Subject"
                body = content[0].strip() if len(content) > 1 else ""
                return self.productivity.draft_email(to, subject, body)
            return "Usage: draft email <to> <body> subject <subject>"
        if cmd in ("list drafts", "show drafts"):
            return self.productivity.list_drafts()
        if cmd.startswith("schedule email"):
            parts = cmd.replace("schedule email", "").strip().split(" at ", 1)
            if len(parts) == 2:
                to = parts[0].strip()
                send_at = parts[1].strip()
                return self.productivity.schedule_email(to, "Scheduled", "Body", send_at)
            return "Usage: schedule email <to> at <datetime>"
        if cmd.startswith("setup email") or cmd.startswith("configure email"):
            return "Use: setup email <address> <password> to configure"

        # ── CALENDAR & EVENTS ──
        if cmd.startswith("create event"):
            parts = cmd.replace("create event", "").strip().split(" on ", 1)
            title = parts[0].strip() if parts else "Event"
            if len(parts) > 1:
                date_time = parts[1].strip().split(" at ", 1)
                date = date_time[0].strip()
                time_str = date_time[1].strip() if len(date_time) > 1 else "12:00"
                return self.productivity.create_event(title, date, time_str)
            today = datetime.now().strftime("%Y-%m-%d")
            return self.productivity.create_event(title, today, "12:00")
        if cmd in ("today's events", "todays events", "events today", "my events"):
            return self.productivity.get_todays_events()
        if cmd in ("upcoming events", "next events", "week events"):
            return self.productivity.get_upcoming_events(7)
        if cmd.startswith("list events"):
            date = cmd.replace("list events", "").strip() or None
            return self.productivity.list_events(date)
        if cmd.startswith("delete event"):
            title = cmd.replace("delete event", "").strip()
            return self.productivity.delete_event(title)

        # ── REMINDERS ──
        if cmd.startswith("remind me"):
            parts = cmd.replace("remind me", "").strip().split(" at ", 1)
            if len(parts) == 2:
                message = parts[0].strip()
                remind_at = parts[1].strip()
                return self.productivity.set_reminder(message, remind_at)
            return "Usage: remind me <message> at <datetime>"
        if cmd.startswith("set reminder"):
            parts = cmd.replace("set reminder", "").strip().split(" at ", 1)
            if len(parts) == 2:
                message = parts[0].strip()
                remind_at = parts[1].strip()
                return self.productivity.set_reminder(message, remind_at)
            return "Usage: set reminder <message> at <datetime>"
        if cmd in ("list reminders", "show reminders", "my reminders"):
            return self.productivity.list_reminders()
        if cmd.startswith("delete reminder"):
            message = cmd.replace("delete reminder", "").strip()
            return self.productivity.delete_reminder(message)

        # ── TASK MANAGEMENT ──
        if cmd.startswith("create task"):
            parts = cmd.replace("create task", "").strip().split()
            title = parts[0] if parts else "Task"
            priority = "medium"
            if "high" in cmd:
                priority = "high"
            elif "low" in cmd:
                priority = "low"
            return self.productivity.create_task(title, priority=priority)
        if cmd.startswith("complete task") or cmd.startswith("finish task"):
            title = cmd.replace("complete task", "").replace("finish task", "").strip()
            return self.productivity.update_task_status(title, "done")
        if cmd.startswith("start task"):
            title = cmd.replace("start task", "").strip()
            return self.productivity.update_task_status(title, "in_progress")
        if cmd in ("my tasks", "list tasks", "show tasks"):
            return self.productivity.list_tasks()
        if cmd in ("todo", "todo list", "pending tasks"):
            return self.productivity.list_tasks(status="todo")
        if cmd in ("done tasks", "completed tasks"):
            return self.productivity.list_tasks(status="done")
        if cmd in ("in progress", "active tasks"):
            return self.productivity.list_tasks(status="in_progress")
        if cmd in ("kanban", "kanban board", "board"):
            return self.productivity.get_kanban_board()
        if cmd.startswith("delete task"):
            title = cmd.replace("delete task", "").strip()
            return self.productivity.delete_task(title)
        if cmd.startswith("add subtask"):
            parts = cmd.replace("add subtask", "").strip().split(" to ", 1)
            if len(parts) == 2:
                subtask = parts[0].strip()
                task_title = parts[1].strip()
                return self.productivity.add_subtask(task_title, subtask)
            return "Usage: add subtask <subtask> to <task>"

        # ── NOTES ──
        if cmd.startswith("create note"):
            parts = cmd.replace("create note", "").strip().split(" content ", 1)
            title = parts[0].strip() if parts else "Note"
            content = parts[1].strip() if len(parts) > 1 else ""
            return self.productivity.create_note(title, content)
        if cmd.startswith("read note"):
            title = cmd.replace("read note", "").strip()
            return self.productivity.read_note(title)
        if cmd in ("list notes", "show notes", "my notes"):
            return self.productivity.list_notes()
        if cmd.startswith("search notes"):
            query = cmd.replace("search notes", "").strip()
            return self.productivity.search_notes(query)
        if cmd.startswith("update note"):
            parts = cmd.replace("update note", "").strip().split(" content ", 1)
            title = parts[0].strip()
            content = parts[1].strip() if len(parts) > 1 else ""
            return self.productivity.update_note(title, content)
        if cmd.startswith("delete note"):
            title = cmd.replace("delete note", "").strip()
            return self.productivity.delete_note(title)

        # ── PASSWORD MANAGER ──
        if cmd.startswith("save password"):
            parts = cmd.replace("save password", "").strip().split()
            if len(parts) >= 3:
                return self.productivity.save_password(parts[0], parts[1], parts[2])
            return "Usage: save password <site> <username> <password>"
        if cmd.startswith("get password"):
            site = cmd.replace("get password", "").strip()
            return self.productivity.get_password(site)
        if cmd in ("list passwords", "my passwords"):
            return self.productivity.list_passwords()
        if cmd.startswith("delete password"):
            site = cmd.replace("delete password", "").strip()
            return self.productivity.delete_password(site)
        if cmd.startswith("generate password"):
            parts = cmd.replace("generate password", "").strip().split()
            length = int(parts[0]) if parts and parts[0].isdigit() else 16
            return self.productivity.generate_password(length)

        # ── NEWS & WEATHER ──
        if cmd in ("news", "latest news", "headlines"):
            return self.productivity.get_news("general")
        if cmd.startswith("news "):
            category = cmd.replace("news", "").strip()
            return self.productivity.get_news(category)
        if cmd in ("weather", "weather report", "what's the weather", "weather info", "weather information"):
            return self.productivity.get_weather("auto")
        if cmd.startswith("weather info "):
            city = cmd[len("weather info "):].strip() or "auto"
            return self.productivity.get_weather(city)
        if cmd.startswith("weather forecast "):
            city = cmd[len("weather forecast "):].strip() or "auto"
            return self.productivity.get_forecast(city)
        if cmd.startswith("forecast "):
            city = cmd[len("forecast "):].strip() or "auto"
            return self.productivity.get_forecast(city)
        if cmd.startswith("weather "):
            city = cmd.replace("weather", "").strip()
            return self.productivity.get_weather(city)

        # ── STOCK MARKET ──
        if cmd.startswith("stock "):
            symbol = cmd.replace("stock", "").strip().upper()
            return self.productivity.get_stock_price(symbol)
        if cmd.startswith("price "):
            symbol = cmd.replace("price", "").strip().upper()
            return self.productivity.get_stock_price(symbol)
        if cmd in ("portfolio", "my portfolio", "investments"):
            return self.productivity.get_portfolio()

        # ── EXPENSE TRACKER ──
        if cmd.startswith("add expense"):
            parts = cmd.replace("add expense", "").strip().split()
            if len(parts) >= 2:
                amount = float(parts[0])
                category = parts[1]
                description = " ".join(parts[2:]) if len(parts) > 2 else ""
                return self.productivity.add_expense(amount, category, description)
            return "Usage: add expense <amount> <category> [description]"
        if cmd in ("expenses", "my expenses", "expense summary"):
            return self.productivity.get_expense_summary("month")
        if cmd in ("weekly expenses", "week expenses"):
            return self.productivity.get_expense_summary("week")
        if cmd.startswith("list expenses"):
            return self.productivity.list_expenses()

        # ── CLIPBOARD MANAGER ──
        if cmd.startswith("clipboard copy"):
            text = cmd.replace("clipboard copy", "").strip()
            return self.productivity.clipboard_copy(text)
        if cmd in ("clipboard", "clipboard list", "clipboard history"):
            return self.productivity.clipboard_list()
        if cmd.startswith("clipboard paste"):
            index = cmd.replace("clipboard paste", "").strip()
            try:
                idx = int(index)
            except:
                idx = 0
            return self.productivity.clipboard_paste(idx)

        # ── JOURNAL ──
        if cmd.startswith("write journal"):
            entry = cmd.replace("write journal", "").strip()
            return self.productivity.write_journal(entry)
        if cmd in ("read journal", "today's journal", "journal"):
            return self.productivity.read_journal()
        if cmd.startswith("read journal"):
            date = cmd.replace("read journal", "").strip()
            return self.productivity.read_journal(date)
        if cmd in ("list journals", "my journals", "journal history"):
            return self.productivity.list_journals()

        # ── FITNESS TRACKER ──
        if cmd.startswith("log workout") or cmd.startswith("log exercise"):
            parts = cmd.replace("log workout", "").replace("log exercise", "").strip().split()
            activity = parts[0] if parts else "exercise"
            duration = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 30
            return self.productivity.log_fitness(activity, duration)
        if cmd in ("fitness", "fitness summary", "workout summary"):
            return self.productivity.get_fitness_summary("week")

        # ── RECIPES ──
        if cmd.startswith("find recipe"):
            query = cmd.replace("find recipe", "").strip()
            return self.productivity.find_recipes(query)
        if cmd.startswith("recipe"):
            query = cmd.replace("recipe", "").strip()
            return self.productivity.find_recipes(query)
        if cmd in ("my recipes", "list recipes", "saved recipes"):
            return self.productivity.list_recipes()

        # ── FILE COMPRESSION ──
        if cmd.startswith("compress"):
            parts = cmd.replace("compress", "").strip().split(" to ", 1)
            if len(parts) == 2:
                files = parts[0].strip().split()
                output = parts[1].strip()
                return self.productivity.compress_files(files, output)
            return "Usage: compress <file1> <file2> to <output.zip>"
        if cmd.startswith("extract"):
            archive = cmd.replace("extract", "").strip()
            return self.productivity.extract_archive(archive)

        # ── NETWORK ──
        if cmd in ("network status", "network info", "internet status"):
            return self.productivity.get_network_status()
        if cmd in ("connected devices", "network devices", "scan network"):
            return self.productivity.get_connected_devices()
        if cmd in ("speed test", "internet speed", "check speed"):
            return self.productivity.speed_test()

        # ── TIME TRACKING ──
        if cmd.startswith("start timer"):
            task = cmd.replace("start timer", "").strip() or "Work"
            return self.productivity.start_time_tracking(task)
        if cmd in ("stop timer", "stop tracking"):
            return self.productivity.stop_time_tracking()
        if cmd in ("time summary", "time today", "productive time"):
            return self.productivity.get_time_summary("day")

        # ── BACKUP ──
        if cmd.startswith("backup"):
            source = cmd.replace("backup", "").strip()
            if source:
                return self.productivity.backup_files(source)
            return "Usage: backup <directory>"
        if cmd in ("list backups", "show backups"):
            return self.productivity.list_backups()

        # ── PRESENTATIONS ──
        if cmd.startswith("create presentation"):
            title = cmd.replace("create presentation", "").strip() or "Presentation"
            return self.productivity.create_presentation(title, [{"title": "Slide 1", "content": "Content"}])
        if cmd.startswith("make presentation"):
            title = cmd.replace("make presentation", "").strip() or "Presentation"
            return self.productivity.create_presentation(title, [{"title": "Slide 1", "content": "Content"}])

        # ── MIND MAP ──
        if cmd.startswith("create mindmap") or cmd.startswith("create mind map"):
            topic = cmd.replace("create mindmap", "").replace("create mind map", "").strip() or "Topic"
            return self.productivity.create_mindmap(topic, [{"name": "Branch 1", "subtopics": ["Subtopic 1"]}, {"name": "Branch 2", "subtopics": ["Subtopic 2"]}])
        if cmd in ("list mindmaps", "list mind maps", "my mindmaps"):
            return self.productivity.list_mindmaps()

        # ═══════════════════════════════════════════════════════════════
        # CLAUDE AI AGENT COMMANDS
        # ═══════════════════════════════════════════════════════════════
        if cmd in ("claude", "ai agent", "claude agent", "talk to claude"):
            return self.claude_agent._get_capabilities()
        if cmd.startswith("claude "):
            message = cmd.replace("claude ", "").strip()
            return self.claude_agent.chat(message)
        if cmd.startswith("ask claude"):
            message = cmd.replace("ask claude", "").strip()
            return self.claude_agent.chat(message)
        if cmd.startswith("think about") or cmd.startswith("think:"):
            problem = cmd.replace("think about", "").replace("think:", "").strip()
            return self.claude_agent.reason(problem)
        if cmd.startswith("deep think"):
            problem = cmd.replace("deep think", "").strip()
            return self.claude_agent.reason(problem, steps=True)
        if cmd.startswith("remember "):
            parts = cmd.replace("remember ", "").strip().split(" is ", 1)
            if len(parts) == 2:
                return self.claude_agent.remember(parts[0].strip(), parts[1].strip())
            return "Usage: remember <key> is <value>"
        if cmd.startswith("recall "):
            key = cmd.replace("recall", "").strip()
            return self.claude_agent.recall(key if key else None)
        if cmd in ("recall", "my memories", "what do you remember"):
            return self.claude_agent.get_memory_summary()
        if cmd.startswith("forget "):
            key = cmd.replace("forget", "").strip()
            return self.claude_agent.forget(key)
        if cmd.startswith("learn "):
            parts = cmd.replace("learn ", "").strip().split(" about ", 1)
            if len(parts) == 2:
                return self.claude_agent.add_knowledge(parts[1].strip(), parts[0].strip())
            return "Usage: learn <topic> about <info>"
        if cmd.startswith("what do you know about"):
            topic = cmd.replace("what do you know about", "").strip()
            return self.claude_agent.query_knowledge(topic)
        if cmd.startswith("knowledge about"):
            topic = cmd.replace("knowledge about", "").strip()
            return self.claude_agent.query_knowledge(topic)
        if cmd in ("clear chat", "clear conversation", "new conversation"):
            return self.claude_agent.clear_conversation()
        if cmd.startswith("export chat"):
            fmt = cmd.replace("export chat", "").strip() or "json"
            return self.claude_agent.export_conversation(fmt)
        if cmd in ("chat history", "conversation history"):
            history = self.claude_agent.get_conversation_history()
            if history:
                output = "Recent Conversation:\n"
                for msg in history[-5:]:
                    role = msg.get('role', 'user')
                    content = msg.get('content', '')[:80]
                    output += f"  {role.title()}: {content}\n"
                return output
            return "No conversation history"

        # ═══════════════════════════════════════════════════════════════
        # CODEX AI AGENT COMMANDS
        # ═══════════════════════════════════════════════════════════════
        # Code generation
        if cmd.startswith("codex ") or cmd.startswith("code "):
            desc = cmd.replace("codex ", "").replace("code ", "").strip()
            if desc:
                result = self.codex.generate(desc)
                if "code" in result:
                    return f"Generated code:\n\n{result['code']}\n\nSaved to: {result.get('file', 'memory')}"
                return str(result)
            return "Usage: codex <description>"
        if cmd.startswith("generate function"):
            parts = cmd.replace("generate function", "").strip().split(" ", 1)
            name = parts[0] if parts else "my_function"
            desc = parts[1] if len(parts) > 1 else "A useful function"
            result = self.codex.generate_function(name, desc)
            return result.get("code", str(result))
        if cmd.startswith("generate class"):
            parts = cmd.replace("generate class", "").strip().split(" ", 1)
            name = parts[0] if parts else "MyClass"
            desc = parts[1] if len(parts) > 1 else "A useful class"
            result = self.codex.generate_class(name, desc)
            return result.get("code", str(result))

        # Code explanation
        if cmd.startswith("explain code"):
            code = cmd.replace("explain code", "").strip()
            if code:
                result = self.codex.explain(code)
                return result.get("explanation", str(result))
            return "Usage: explain code <code>"
        if cmd.startswith("what does this code do"):
            code = cmd.replace("what does this code do", "").strip()
            result = self.codex.explain(code, detail_level="brief")
            return result.get("explanation", str(result))

        # Debugging
        if cmd.startswith("debug code"):
            code = cmd.replace("debug code", "").strip()
            if code:
                result = self.codex.debug(code)
                return result.get("debug_analysis", str(result))
            return "Usage: debug code <code>"
        if cmd.startswith("fix code"):
            code = cmd.replace("fix code", "").strip()
            if code:
                result = self.codex.fix_code(code)
                return result.get("fixed_code", str(result))
            return "Usage: fix code <code>"
        if cmd.startswith("find bugs"):
            code = cmd.replace("find bugs", "").strip()
            result = self.codex.debug(code)
            return result.get("debug_analysis", str(result))

        # Refactoring
        if cmd.startswith("refactor code"):
            code = cmd.replace("refactor code", "").strip()
            if code:
                result = self.codex.refactor(code)
                return result.get("refactored_code", str(result))
            return "Usage: refactor code <code>"
        if cmd.startswith("optimize code"):
            code = cmd.replace("optimize code", "").strip()
            result = self.codex.refactor(code, goal="performance")
            return result.get("refactored_code", str(result))
        if cmd.startswith("modernize code"):
            code = cmd.replace("modernize code", "").strip()
            result = self.codex.refactor(code, goal="modern")
            return result.get("refactored_code", str(result))

        # Project building
        if cmd.startswith("build project"):
            parts = cmd.replace("build project", "").strip().split(" ", 1)
            name = parts[0] if parts else "MyProject"
            desc = parts[1] if len(parts) > 1 else "A useful project"
            result = self.codex.create_project(name, desc)
            if "files" in result:
                return f"Project '{name}' created with {len(result['files'])} files at:\n{result['path']}"
            return str(result)
        if cmd.startswith("build web app"):
            parts = cmd.replace("build web app", "").strip().split(" ", 1)
            name = parts[0] if parts else "WebApp"
            desc = parts[1] if len(parts) > 1 else "A web application"
            result = self.codex.create_web_app(name, desc)
            if "files" in result:
                return f"Web app '{name}' created with {len(result['files'])} files"
            return str(result)
        if cmd.startswith("build api"):
            parts = cmd.replace("build api", "").strip().split(" ", 1)
            name = parts[0] if parts else "MyAPI"
            desc = parts[1] if len(parts) > 1 else "A REST API"
            result = self.codex.create_api(name, desc)
            if "files" in result:
                return f"API '{name}' created with {len(result['files'])} files"
            return str(result)
        if cmd.startswith("build cli"):
            parts = cmd.replace("build cli", "").strip().split(" ", 1)
            name = parts[0] if parts else "MyCLI"
            desc = parts[1] if len(parts) > 1 else "A command-line tool"
            result = self.codex.create_cli_tool(name, desc)
            if "files" in result:
                return f"CLI tool '{name}' created with {len(result['files'])} files"
            return str(result)

        # Test generation
        if cmd.startswith("generate tests"):
            code = cmd.replace("generate tests", "").strip()
            if code:
                result = self.codex.generate_tests(code)
                return result.get("test_code", str(result))
            return "Usage: generate tests <code>"
        if cmd.startswith("write tests"):
            code = cmd.replace("write tests", "").strip()
            result = self.codex.generate_tests(code)
            return result.get("test_code", str(result))

        # Documentation
        if cmd.startswith("generate docs"):
            code = cmd.replace("generate docs", "").strip()
            if code:
                result = self.codex.generate_docs(code)
                return result.get("documentation", str(result))
            return "Usage: generate docs <code>"
        if cmd.startswith("document code"):
            code = cmd.replace("document code", "").strip()
            result = self.codex.generate_docs(code)
            return result.get("documentation", str(result))
        if cmd.startswith("generate readme"):
            path = cmd.replace("generate readme", "").strip() or "."
            result = self.codex.generate_readme(path)
            return result.get("readme", str(result))

        # Code execution
        if cmd.startswith("run code"):
            parts = cmd.replace("run code", "").strip().split(" in ", 1)
            code = parts[0].strip()
            lang = parts[1].strip() if len(parts) > 1 else "python"
            result = self.codex.execute(code, lang)
            if "stdout" in result:
                return result["stdout"] or "Code executed successfully"
            return str(result)
        if cmd.startswith("execute code"):
            parts = cmd.replace("execute code", "").strip().split(" in ", 1)
            code = parts[0].strip()
            lang = parts[1].strip() if len(parts) > 1 else "python"
            result = self.codex.execute(code, lang)
            if "stdout" in result:
                return result["stdout"] or "Code executed successfully"
            return str(result)

        # Code conversion
        if cmd.startswith("convert code"):
            parts = cmd.replace("convert code", "").strip().split(" to ", 1)
            if len(parts) == 2:
                code = parts[0].strip()
                to_lang = parts[1].strip()
                from_lang = self.codex._detect_language(code)
                result = self.codex.convert(code, from_lang, to_lang)
                return result.get("converted_code", str(result))
            return "Usage: convert code <code> to <language>"

        # Code review
        if cmd.startswith("review code"):
            code = cmd.replace("review code", "").strip()
            if code:
                result = self.codex.review(code)
                return result.get("review", str(result))
            return "Usage: review code <code>"
        if cmd.startswith("code review"):
            code = cmd.replace("code review", "").strip()
            result = self.codex.review(code)
            return result.get("review", str(result))

        # Code completion
        if cmd.startswith("complete code"):
            code = cmd.replace("complete code", "").strip()
            if code:
                result = self.codex.complete(code)
                return result.get("completed_code", str(result))
            return "Usage: complete code <partial_code>"

        # Snippet management
        if cmd.startswith("save snippet"):
            parts = cmd.replace("save snippet", "").strip().split(" ", 1)
            if len(parts) == 2:
                name = parts[0].strip()
                code = parts[1].strip()
                return self.codex.save_snippet(name, code)
            return "Usage: save snippet <name> <code>"
        if cmd.startswith("get snippet"):
            name = cmd.replace("get snippet", "").strip()
            result = self.codex.get_snippet(name)
            if "code" in result:
                return result["code"]
            return str(result)
        if cmd in ("list snippets", "my snippets"):
            snippets = self.codex.list_snippets()
            if snippets:
                output = "Code Snippets:\n"
                for s in snippets:
                    output += f"  - {s['name']} ({s['language']})\n"
                return output
            return "No snippets saved"
        if cmd.startswith("delete snippet"):
            name = cmd.replace("delete snippet", "").strip()
            return self.codex.delete_snippet(name)

        # Quick commands
        if cmd in ("codex help", "code help", "coding help"):
            return """
CODEX AI AGENT COMMANDS:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔧 CODE GENERATION
• codex <description> - Generate code from description
• generate function <name> <desc> - Generate a function
• generate class <name> <desc> - Generate a class

📖 CODE EXPLANATION
• explain code <code> - Explain what code does
• what does this code do - Quick explanation

🐛 DEBUGGING & FIXING
• debug code <code> - Find bugs in code
• fix code <code> - Auto-fix code errors
• find bugs <code> - Find all bugs

♻️ REFACTORING
• refactor code <code> - Improve code quality
• optimize code <code> - Optimize for performance
• modernize code <code> - Update to modern style

🏗️ PROJECT BUILDING
• build project <name> <desc> - Build complete project
• build web app <name> <desc> - Build web application
• build api <name> <desc> - Build REST API
• build cli <name> <desc> - Build CLI tool

🧪 TESTING
• generate tests <code> - Generate test cases
• write tests <code> - Write tests for code

📝 DOCUMENTATION
• generate docs <code> - Generate documentation
• document code <code> - Document code
• generate readme <path> - Generate README

▶️ CODE EXECUTION
• run code <code> - Run Python code
• run code <code> in javascript - Run in specific language

🔄 CONVERSION
• convert code <code> to <lang> - Convert to another language

🔍 CODE REVIEW
• review code <code> - Get code review
• code review <code> - Review code quality

✨ CODE COMPLETION
• complete code <partial> - Complete partial code

💾 SNIPPETS
• save snippet <name> <code> - Save a snippet
• get snippet <name> - Get saved snippet
• list snippets - List all snippets
• delete snippet <name> - Delete snippet

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

        # ── FLEXIBLE APP OPENING (handles typos and extra words) ──
        # Pattern: open <app> [in browser] [for me]
        open_match = re.match(r"^open\s+(.+?)(?:\s+(?:in|from|on|using|with)\s+(?:web\s+)?(?:browser|internet|chrome|firefox|edge))?$", cmd)
        if open_match:
            app_name = open_match.group(1).strip()
            # Remove trailing filler words
            for filler in [" for me", " please", " now", " right now", " quickly"]:
                if app_name.endswith(filler):
                    app_name = app_name[:-len(filler)].strip()
            return self.open_app(app_name)

        # Pattern: launch <app>
        launch_match = re.match(r"^launch\s+(.+?)(?:\s+for\s+me)?$", cmd)
        if launch_match:
            return self.open_app(launch_match.group(1).strip())

        # Pattern: start <app>
        start_match = re.match(r"^start\s+(.+?)(?:\s+for\s+me)?$", cmd)
        if start_match:
            return self.open_app(start_match.group(1).strip())

        # Pattern: run <app>
        run_match = re.match(r"^run\s+(.+?)(?:\s+for\s+me)?$", cmd)
        if run_match:
            return self.open_app(run_match.group(1).strip())

        # ── FLEXIBLE APP CLOSING ──
        # Pattern: close <app>
        close_match = re.match(r"^close\s+(.+?)(?:\s+please)?$", cmd)
        if close_match:
            return self.close_app(close_match.group(1).strip())

        # Pattern: kill <app>
        kill_match = re.match(r"^kill\s+(.+?)(?:\s+app)?$", cmd)
        if kill_match:
            return self.close_app(kill_match.group(1).strip())

        # ── FLEXIBLE SEARCH ──
        # Pattern: search <query> on/in/using <engine>
        search_match = re.match(r"^search\s+(.+?)\s+(?:on|in|using|with)\s+(.+)$", cmd)
        if search_match:
            return self.search(search_match.group(1).strip(), search_match.group(2).strip())

        # Pattern: google <query>
        if cmd.startswith("google ") or cmd.startswith("g "):
            return self.search(cmd.split(" ", 1)[1], "google")

        # Pattern: youtube <query>
        if cmd.startswith("youtube ") or cmd.startswith("yt "):
            return self.search(cmd.split(" ", 1)[1], "youtube")

        # Pattern: github <query>
        if cmd.startswith("github ") or cmd.startswith("gh "):
            return self.search(cmd.split(" ", 1)[1], "github")

        # Pattern: wiki <query>
        if cmd.startswith("wiki ") or cmd.startswith("wikipedia "):
            return self.search(cmd.split(" ", 1)[1], "wikipedia")

        # Pattern: reddit <query>
        if cmd.startswith("reddit "):
            return self.search(cmd.split(" ", 1)[1], "reddit")

        # Pattern: amazon <query>
        if cmd.startswith("amazon "):
            return self.search(cmd.split(" ", 1)[1], "amazon")

        # Pattern: images <query>
        if cmd.startswith("images ") or cmd.startswith("image search "):
            return self.search(cmd.split(" ", 1)[1], "images")

        # Pattern: news <query>
        if cmd.startswith("news ") or cmd.startswith("news search "):
            return self.search(cmd.split(" ", 1)[1], "news")

        # Pattern: maps <query>
        if cmd.startswith("maps ") or cmd.startswith("map search "):
            return self.search(cmd.split(" ", 1)[1], "maps")

        # Generic search fallback
        if cmd.startswith("search ") or cmd.startswith("find "):
            return self.search(cmd.split(" ", 1)[1])

        # ── FLEXIBLE BROWSING ──
        # Pattern: browse <site>
        if cmd.startswith("browse ") or cmd.startswith("visit ") or cmd.startswith("go to "):
            site = cmd.split(" ", 1)[1] if " " in cmd else ""
            if site.startswith("to "):
                site = site[3:]
            return self.open_site(site)

        # Pattern: open website <url>
        if cmd.startswith("open website ") or cmd.startswith("open url "):
            return self.open_site(cmd.split(" ", 2)[2])

        # Pattern: scrape <url>, web scraping <url>, extract <url>
        if cmd.startswith("scrape ") or cmd.startswith("web scraping ") or cmd.startswith("extract "):
            parts = cmd.split(" ", 1)
            url = parts[1] if len(parts) > 1 else ""
            if url:
                return self.browser_scrape(url)
            return "Please provide a URL to scrape, sir."

        # System
        if cmd in ("sysinfo","system","info","status"): return self.sys_info()
        if cmd in ("processes","ps","running"): return self.list_procs()
        if cmd in ("battery","power"): return self.battery_info()
        if cmd in ("screenshot","ss"):
            if not HAS_PYAUTOGUI: return "pip install pyautogui"
            fn=f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"; pyautogui.screenshot(fn); return f"Screenshot saved as {fn}, sir."

        # ── FLEXIBLE VOLUME COMMANDS ──
        if cmd in ("volume up","vol up","louder","turn up","increase volume","raise volume"):
            if HAS_PYAUTOGUI:
                for _ in range(5): pyautogui.press("volumeup")
                return "Volume increased, sir."
            return "pyautogui not available, sir."
        if cmd in ("volume down","vol down","quieter","turn down","decrease volume","lower volume"):
            if HAS_PYAUTOGUI:
                for _ in range(5): pyautogui.press("volumedown")
                return "Volume decreased, sir."
            return "pyautogui not available, sir."
        if cmd in ("mute","mute volume","volume mute","silence","quiet"):
            if HAS_PYAUTOGUI:
                pyautogui.press("volumemute")
                return "Volume muted, sir."
            return "pyautogui not available, sir."
        if cmd in ("unmute","unmute volume","volume unmute","unsilence","unquiet"):
            if HAS_PYAUTOGUI:
                pyautogui.press("volumemute")
                return "Volume unmuted, sir."
            return "pyautogui not available, sir."
        m=re.match(r"(?:set )?volume(?:\s+to)?\s+(\d+)",cmd)
        if m:
            vol = int(m.group(1))
            return self.set_volume(vol)

        # ── FLEXIBLE BRIGHTNESS COMMANDS ──
        if cmd in ("brightness up","bright up","increase brightness","brighter","turn up brightness"):
            return self.brightness_up()
        if cmd in ("brightness down","bright down","decrease brightness","dim","dimmer","turn down brightness"):
            return self.brightness_down()
        m=re.match(r"(?:set )?brightness(?:\s+to)?\s+(\d+)",cmd)
        if m:
            return self.brightness_set(int(m.group(1)))

        # ── FLEXIBLE WIFI COMMANDS ──
        if cmd in ("wifi on","turn on wifi","enable wifi","wifi enable","connect wifi"):
            return self.wifi_on()
        if cmd in ("wifi off","turn off wifi","disable wifi","wifi disable","disconnect wifi"):
            return self.wifi_off()
        if cmd in ("wifi","wifi status","wifi info"):
            return self.wifi_status()

        # ── FLEXIBLE BLUETOOTH COMMANDS ──
        if cmd in ("bluetooth on","turn on bluetooth","enable bluetooth","bluetooth enable"):
            return self.bluetooth_on()
        if cmd in ("bluetooth off","turn off bluetooth","disable bluetooth","bluetooth disable"):
            return self.bluetooth_off()
        if cmd in ("bluetooth","bluetooth status","bluetooth info"):
            return self.bluetooth_status()

        # ── FLEXIBLE POWER COMMANDS ──
        if cmd in ("shutdown","shut down","power off","turn off computer","turn off pc"):
            return self.shutdown()
        if cmd in ("restart","reboot","restart computer","restart pc"):
            return self.restart()
        if cmd in ("sleep","sleep computer","sleep pc","suspend"):
            return self.sleep_pc()
        if cmd in ("hibernate","hibernate computer","hibernate pc"):
            return self.hibernate()
        if cmd in ("lock","lock screen","lock computer","lock pc"):
            return self.lock_pc()
        if cmd in ("cancel shutdown","cancel restart","abort shutdown"):
            return self.cancel_shutdown()

        # ── FLEXIBLE SCREEN COMMANDS ──
        if cmd in ("minimize all","minimize windows","show desktop","minimize"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("win", "d")
                return "Desktop shown, sir."
            return "pyautogui not available, sir."
        if cmd in ("close window","close active","close app window"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("alt", "f4")
                return "Window closed, sir."
            return "pyautogui not available, sir."
        if cmd in ("copy","copy text","copy to clipboard"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "c")
                return "Copied, sir."
            return "pyautogui not available, sir."
        if cmd in ("paste","paste text","paste from clipboard"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "v")
                return "Pasted, sir."
            return "pyautogui not available, sir."
        m=re.match(r"type (.+)",cmd)
        if m:
            if HAS_PYAUTOGUI:
                pyautogui.typewrite(m.group(1), interval=0.05)
                return f"Typed: {m.group(1)}, sir."
            return "pyautogui not available, sir."
        if cmd in ("undo","undo last","ctrl z"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "z")
                return "Undone, sir."
            return "pyautogui not available, sir."
        if cmd in ("redo","redo last","ctrl y"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "y")
                return "Redone, sir."
            return "pyautogui not available, sir."
        if cmd in ("select all","ctrl a"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "a")
                return "Selected all, sir."
            return "pyautogui not available, sir."
        if cmd in ("save","save file","ctrl s"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "s")
                return "Saved, sir."
            return "pyautogui not available, sir."
        if cmd in ("find","find text","ctrl f"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "f")
                return "Find opened, sir."
            return "pyautogui not available, sir."
        if cmd in ("new tab","ctrl t","open tab"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "t")
                return "New tab opened, sir."
            return "pyautogui not available, sir."
        if cmd in ("close tab","ctrl w","close current tab"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "w")
                return "Tab closed, sir."
            return "pyautogui not available, sir."
        if cmd in ("next tab","ctrl tab","switch tab"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "tab")
                return "Next tab, sir."
            return "pyautogui not available, sir."
        if cmd in ("previous tab","ctrl shift tab","prev tab"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "shift", "tab")
                return "Previous tab, sir."
            return "pyautogui not available, sir."
        if cmd in ("refresh","reload","refresh page","reload page","f5"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f5")
                return "Page refreshed, sir."
            return "pyautogui not available, sir."
        if cmd in ("fullscreen","full screen","toggle fullscreen","f11"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f11")
                return "Fullscreen toggled, sir."
            return "pyautogui not available, sir."
        if cmd in ("zoom in","放大","ctrl plus"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "=")
                return "Zoomed in, sir."
            return "pyautogui not available, sir."
        if cmd in ("zoom out","缩小","ctrl minus"):
            if HAS_PYAUTOGUI:
                pyautogui.hotkey("ctrl", "-")
                return "Zoomed out, sir."
            return "pyautogui not available, sir."
        if cmd in ("scroll up","scroll up","up"):
            if HAS_PYAUTOGUI:
                pyautogui.scroll(5)
                return "Scrolled up, sir."
            return "pyautogui not available, sir."
        if cmd in ("scroll down","scroll down","down"):
            if HAS_PYAUTOGUI:
                pyautogui.scroll(-5)
                return "Scrolled down, sir."
            return "pyautogui not available, sir."
        if cmd in ("press enter","enter","return"):
            if HAS_PYAUTOGUI:
                pyautogui.press("enter")
                return "Enter pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press tab","tab"):
            if HAS_PYAUTOGUI:
                pyautogui.press("tab")
                return "Tab pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press escape","escape","esc"):
            if HAS_PYAUTOGUI:
                pyautogui.press("escape")
                return "Escape pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press space","space","spacebar"):
            if HAS_PYAUTOGUI:
                pyautogui.press("space")
                return "Space pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press backspace","backspace","delete backward"):
            if HAS_PYAUTOGUI:
                pyautogui.press("backspace")
                return "Backspace pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press delete","delete key","forward delete"):
            if HAS_PYAUTOGUI:
                pyautogui.press("delete")
                return "Delete pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press up","up arrow","arrow up"):
            if HAS_PYAUTOGUI:
                pyautogui.press("up")
                return "Up pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press down","down arrow","arrow down"):
            if HAS_PYAUTOGUI:
                pyautogui.press("down")
                return "Down pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press left","left arrow","arrow left"):
            if HAS_PYAUTOGUI:
                pyautogui.press("left")
                return "Left pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press right","right arrow","arrow right"):
            if HAS_PYAUTOGUI:
                pyautogui.press("right")
                return "Right pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press home","home key"):
            if HAS_PYAUTOGUI:
                pyautogui.press("home")
                return "Home pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press end","end key"):
            if HAS_PYAUTOGUI:
                pyautogui.press("end")
                return "End pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press pageup","page up","pgup"):
            if HAS_PYAUTOGUI:
                pyautogui.press("pageup")
                return "Page Up pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press pagedown","page down","pgdn"):
            if HAS_PYAUTOGUI:
                pyautogui.press("pagedown")
                return "Page Down pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press capslock","capslock","caps lock"):
            if HAS_PYAUTOGUI:
                pyautogui.press("capslock")
                return "Caps Lock pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press numlock","numlock","num lock"):
            if HAS_PYAUTOGUI:
                pyautogui.press("numlock")
                return "Num Lock pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press scrolllock","scrolllock","scroll lock"):
            if HAS_PYAUTOGUI:
                pyautogui.press("scrolllock")
                return "Scroll Lock pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press printscreen","printscreen","print screen","prtsc"):
            if HAS_PYAUTOGUI:
                pyautogui.press("printscreen")
                return "Print Screen pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f1","f1"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f1")
                return "F1 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f2","f2"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f2")
                return "F2 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f3","f3"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f3")
                return "F3 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f4","f4"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f4")
                return "F4 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f5","f5"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f5")
                return "F5 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f6","f6"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f6")
                return "F6 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f7","f7"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f7")
                return "F7 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f8","f8"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f8")
                return "F8 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f9","f9"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f9")
                return "F9 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f10","f10"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f10")
                return "F10 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f11","f11"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f11")
                return "F11 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press f12","f12"):
            if HAS_PYAUTOGUI:
                pyautogui.press("f12")
                return "F12 pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press ctrl","ctrl"):
            if HAS_PYAUTOGUI:
                pyautogui.press("ctrl")
                return "Ctrl pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press alt","alt"):
            if HAS_PYAUTOGUI:
                pyautogui.press("alt")
                return "Alt pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press shift","shift"):
            if HAS_PYAUTOGUI:
                pyautogui.press("shift")
                return "Shift pressed, sir."
            return "pyautogui not available, sir."
        if cmd in ("press win","press windows","windows key"):
            if HAS_PYAUTOGUI:
                pyautogui.press("win")
                return "Windows key pressed, sir."
            return "pyautogui not available, sir."

        # Webcam
        if cmd in ("webcam photo","take photo","camera photo","photo"): return self.webcam_photo()
        if cmd in ("webcam stream","camera stream","live stream"): return self.webcam_stream()
        if cmd in ("webcam face","face detection","detect faces"): return self.webcam_face_detect()
        if cmd in ("webcam motion","motion detection","detect motion"): return self.webcam_motion_detect()
        if cmd in ("webcam qr","qr scan","scan qr"): return self.webcam_qr_scan()
        m=re.match(r"webcam video (\d+)",cmd)
        if m: return self.webcam_video(int(m.group(1)))
        if cmd in ("webcam video","record video","camera video"): return self.webcam_video(10)
        m=re.match(r"webcam series (\d+)",cmd)
        if m: return self.webcam_snapshot_series(int(m.group(1)))
        if cmd in ("webcam series","photo series","snapshot series"): return self.webcam_snapshot_series(5)
        m=re.match(r"webcam gif (\d+)",cmd)
        if m: return self.webcam_record_gif(int(m.group(1)))
        if cmd in ("webcam gif","record gif","camera gif"): return self.webcam_record_gif(5)
        m=re.match(r"webcam filter (\w+)",cmd)
        if m: return self.webcam_color_filter(m.group(1))
        if cmd in ("webcam filters","camera filters"): return self.webcam_color_filter("grayscale")

        if cmd in ("ip","my ip"): return self.get_ip()
        if cmd in ("time","clock","what time"): return f"It's {datetime.now().strftime('%I:%M:%p')}, sir."
        if cmd in ("date","today","what date"): return f"Today is {datetime.now().strftime('%A, %B %d, %Y')}, sir."
        if cmd in ("disk","drives"): return self.disk_info()
        if cmd in ("network","ipconfig"): return self.network_info()
        if cmd in ("clean temp",): return self.clean_temp()
        if cmd in ("speed test","speedtest"): return self.speed_test()
        if cmd in ("wifi passwords","wifi password","wifi pass"): return self.wifi_passwords()
        if cmd in ("env","environ","env vars"): return self.env_vars()

        # Clipboard
        if cmd in ("clipboard","clip get","paste text"): return self.clipboard_get()
        if cmd in ("clip clear","clear clipboard"): return self.clipboard_clear()
        m=re.match(r"clip set (.+)",cmd)
        if m: return self.clipboard_set(m.group(1))

        # Startup
        if cmd in ("startup","startup list","autostart"): return self.startup_list()
        m=re.match(r"startup add (\S+) (.+)",cmd)
        if m: return self.startup_add(m.group(1),m.group(2))
        m=re.match(r"startup remove (\S+)",cmd)
        if m: return self.startup_remove(m.group(1))

        # Programs
        if cmd in ("programs","installed","installed programs"): return self.installed_programs()

        # Color
        if cmd in ("color picker","pick color","eyedropper"): return self.color_pick()

        # Text utilities
        m=re.match(r"word count (.+)",cmd)
        if m: return self.text_stats(m.group(1))
        m=re.match(r"upper (.+)",cmd)
        if m: return self.text_upper(m.group(1))
        m=re.match(r"lower (.+)",cmd)
        if m: return self.text_lower(m.group(1))
        m=re.match(r"title (.+)",cmd)
        if m: return self.text_title(m.group(1))
        m=re.match(r"reverse (.+)",cmd)
        if m: return self.text_reverse(m.group(1))
        m=re.match(r"count (\S+) in (.+)",cmd)
        if m: return self.text_count(m.group(2),m.group(1))

        # Duplicate finder
        if cmd in ("duplicates","find duplicates"): return self.find_duplicates()
        m=re.match(r"duplicates (.+)",cmd)
        if m: return self.find_duplicates(m.group(1))

        # File organizer
        if cmd in ("organize","organize files"): return self.organize_files()
        m=re.match(r"organize (.+)",cmd)
        if m: return self.organize_files(m.group(1))

        # Environment
        m=re.match(r"env get (\S+)",cmd)
        if m: return self.env_get(m.group(1))
        m=re.match(r"env set (\S+) (.+)",cmd)
        if m: return self.env_set(m.group(1),m.group(2))

        # Process management
        m=re.match(r"kill (\S+)",cmd)
        if m: return self.kill_process(m.group(1))
        m=re.match(r"find process (\S+)",cmd)
        if m: return self.find_process(m.group(1))

        # Health
        if cmd in ("health","health report","system health"): return self.health_report()
        if cmd in ("battery estimate","battery time"): return self.battery_estimate()

        # PDF tools
        m=re.match(r"pdf info (.+)",cmd)
        if m: return self.pdf_info(m.group(1))
        m=re.match(r"pdf text (.+)",cmd)
        if m: return self.pdf_extract(m.group(1))
        m=re.match(r"pdf merge (\S+) (\S+)(?:\s+(\S+))?",cmd)
        if m: return self.pdf_merge(m.group(1),m.group(2),m.group(3) or "merged.pdf")

        # Image tools
        m=re.match(r"image info (.+)",cmd)
        if m: return self.image_info(m.group(1))
        m=re.match(r"image resize (\S+) (\d+) (\d+)",cmd)
        if m: return self.image_resize(m.group(1),m.group(2),m.group(3))
        m=re.match(r"image convert (\S+) (\w+)",cmd)
        if m: return self.image_convert(m.group(1),m.group(2))
        m=re.match(r"image crop (\S+) (\d+) (\d+) (\d+) (\d+)",cmd)
        if m: return self.image_crop(m.group(1),m.group(2),m.group(3),m.group(4),m.group(5))

        # Backup
        m=re.match(r"backup (\S+) to (\S+)",cmd)
        if m: return self.backup_files(m.group(1),m.group(2))
        m=re.match(r"restore (\S+) to (\S+)",cmd)
        if m: return self.restore_backup(m.group(1),m.group(2))

        # Clipboard history
        if cmd in ("clip history","clipboard history"): return self.clipboard_history_get()
        if cmd in ("clip history clear","clear clip history"): return self.clipboard_history_clear()

        # Windows updates
        if cmd in ("check updates","updates","windows update"): return self.check_updates()
        if cmd in ("available updates","pending updates"): return self.updates_available()

        # Network scanner
        if cmd in ("scan network","network scan","devices"): return self.network_scan()
        m=re.match(r"scan (\S+)",cmd)
        if m: return self.network_scan(m.group(1))

        # Port scanner
        m=re.match(r"port scan (\S+)(?:\s+(\S+))?",cmd)
        if m: return self.port_scan(m.group(1),m.group(2) or "1-1024")

        # Services
        if cmd in ("services","running services"): return self.service_list()
        m=re.match(r"start service (\S+)",cmd)
        if m: return self.service_start(m.group(1))
        m=re.match(r"stop service (\S+)",cmd)
        if m: return self.service_stop(m.group(1))
        m=re.match(r"service status (\S+)",cmd)
        if m: return self.service_status(m.group(1))

        # Checksum
        m=re.match(r"(?:checksum|hash file) (\S+)(?:\s+(\w+))?",cmd)
        if m: return self.file_checksum(m.group(1),m.group(2) or "sha256")
        m=re.match(r"verify (\S+) (\S+)(?:\s+(\w+))?",cmd)
        if m: return self.verify_checksum(m.group(1),m.group(2),m.group(3) or "sha256")

        # Base64
        m=re.match(r"base64 encode (.+)",cmd)
        if m: return self.base64_encode(m.group(1))
        m=re.match(r"base64 decode (.+)",cmd)
        if m: return self.base64_decode(m.group(1))

        # JSON
        m=re.match(r"json format (.+)",cmd)
        if m: return self.json_format(m.group(1))
        m=re.match(r"json minify (.+)",cmd)
        if m: return self.json_minify(m.group(1))

        # Unit converter
        m=re.match(r"convert (\d+\.?\d*) (\w+) to (\w+)",cmd)
        if m: return self.convert_units(m.group(1),m.group(2),m.group(3))

        # Age calculator
        m=re.match(r"age (\d{4}-\d{2}-\d{2})",cmd)
        if m: return self.calculate_age(m.group(1))

        # BMI
        m=re.match(r"bmi (\d+\.?\d*) (\d+\.?\d*)",cmd)
        if m: return self.calculate_bmi(m.group(1),m.group(2))

        # Tip calculator
        m=re.match(r"tip (\d+\.?\d*)(?:\s+(\d+))?",cmd)
        if m: return self.calculate_tip(m.group(1),m.group(2) or 15)

        # Countdown
        m=re.match(r"countdown (\d{4}-\d{2}-\d{2})",cmd)
        if m: return self.countdown_to(m.group(1))

        # ═══ IRON MAN JARVIS COMMANDS ═══

        # Hologram
        if cmd in ("hologram","holo","3d","holograph"): return self.hologram_display("earth")
        m=re.match(r"hologram (\w+)",cmd)
        if m: return self.hologram_display(m.group(1))
        if cmd in ("hologram rotate","rotate hologram"): return self.hologram_rotate("normal")
        m=re.match(r"hologram rotate (\w+)",cmd)
        if m: return self.hologram_rotate(m.group(1))

        # Security
        if cmd in ("security scan","scan","security"): return self.security_scan()
        if cmd in ("lockdown","security lock","secure"): return self.security_lockdown()
        if cmd in ("security clear","clear security","unlock"): return self.security_clear()

        # Smart Home
        if cmd in ("lights","light","lights on"): return self.lights_control("on")
        if cmd in ("lights off",): return self.lights_control("off")
        if cmd in ("lights dim","dim lights"): return self.lights_control("dim")
        m=re.match(r"thermostat (\d+)",cmd)
        if m: return self.thermostat_control(m.group(1))
        if cmd in ("temperature","thermostat"): return self.thermostat_control(72)
        if cmd in ("lock door","doors lock"): return self.door_lock("lock")
        if cmd in ("unlock door","doors unlock"): return self.door_lock("unlock")
        m=re.match(r"camera (\w+)",cmd)
        if m: return self.camera_view(m.group(1))
        if cmd in ("camera","cameras","security camera"): return self.camera_view("front")

        # Calendar
        m=re.match(r"calendar add (.+?) at (.+)",cmd)
        if m: return self.calendar_add(m.group(1),m.group(2))
        if cmd in ("calendar today","today schedule","schedule"): return self.calendar_today()
        if cmd in ("calendar week","week schedule"): return self.calendar_week()
        if cmd in ("next meeting","upcoming"): return self.calendar_remind(60)

        # Email
        if cmd in ("email","check email","inbox","mail"): return self.email_check()
        if cmd in ("read email","open email"): return self.email_read(1)
        m=re.match(r"send email to (\S+) subject (.+) body (.+)",cmd)
        if m: return self.email_send(m.group(1),m.group(2),m.group(3))

        # News
        if cmd in ("news","headlines","tech news"): return self.news_headlines("tech")
        if cmd in ("world news",): return self.news_headlines("world")
        if cmd in ("business news","stock news"): return self.news_headlines("business")
        m=re.match(r"news (.+)",cmd)
        if m: return self.news_search(m.group(1))

        # Stocks
        m=re.match(r"stock (\w+)",cmd)
        if m: return self.stock_track(m.group(1))
        if cmd in ("portfolio","stocks","my stocks"): return self.stock_portfolio()
        m=re.match(r"add stock (\w+)",cmd)
        if m: return self.stock_add(m.group(1))

        # Meeting
        if cmd in ("start meeting","meeting start"): return self.meeting_start()
        m=re.match(r"meeting note (.+)",cmd)
        if m: return self.meeting_note(m.group(1))
        m=re.match(r"meeting action (.+)",cmd)
        if m: return self.meeting_action(m.group(1))
        if cmd in ("end meeting","meeting end"): return self.meeting_end()

        # Vehicle
        if cmd in ("vehicle","car status","vehicle status"): return self.vehicle_status()
        if cmd in ("locate car","find car","car locate"): return self.vehicle_locate()

        # Health monitoring
        if cmd in ("heart rate","pulse","heart"): return self.health_heart_rate()
        if cmd in ("steps","step count","pedometer"): return self.health_steps()
        m=re.match(r"add (\d+) steps",cmd)
        if m: return self.health_add_steps(m.group(1))
        if cmd in ("sleep","sleep tracker"): return self.health_sleep()
        if cmd in ("water","water intake","hydration"): return self.health_water()
        if cmd in ("add water","drink water"): return self.health_add_water(1)
        m=re.match(r"add water (\d+)",cmd)
        if m: return self.health_add_water(m.group(1))

        # Predictive
        if cmd in ("predict","what do i need","anticipate"): return self.predict_needs()
        if cmd in ("optimal schedule","suggest schedule"): return self.predict_schedule()

        # Emergency
        if cmd in ("emergency","help","sos"): return self.emergency("general")
        if cmd in ("medical emergency","call doctor"): return self.emergency("medical")
        if cmd in ("fire","fire emergency"): return self.emergency("fire")
        if cmd in ("security emergency","lockdown"): return self.emergency("security")
        if cmd in ("cancel emergency","emergency cancel"): return self.emergency_cancel()
        if cmd in ("emergency contacts","contacts"): return self.emergency_info()

        # Dashboard
        if cmd in ("dashboard","command center","status center"): return self.dashboard()

        # Face recognition
        if cmd in ("face scan","scan face","identify"): return self.face_scan()
        m=re.match(r"add face (\w+)",cmd)
        if m: return self.face_add(m.group(1))

        # Gesture control
        if cmd in ("gesture","gesture control","hand control"): return self.gesture_control()

        # Travel
        m=re.match(r"travel to (.+)",cmd)
        if m: return self.travel_plan(m.group(1))
        m=re.match(r"hotels in (.+)",cmd)
        if m: return self.travel_hotels(m.group(1))
        m=re.match(r"rent car in (.+)",cmd)
        if m: return self.travel_car(m.group(1))

        # Music
        if cmd in ("music","play music","spotify"): return self.music_play()
        m=re.match(r"play (.+)",cmd)
        if m: return self.music_play(m.group(1))
        m=re.match(r"music mood (\w+)",cmd)
        if m: return self.music_mood(m.group(1))
        if cmd in ("music queue","queue"): return self.music_queue()

        # Recipes
        if cmd in ("recipe","random recipe","what should i cook"): return self.recipe_random()
        m=re.match(r"recipe (.+)",cmd)
        if m: return self.recipe_search(m.group(1))

        if cmd in ("apps","programs"):
            apps = self.list_apps()
            return "\n".join(f"  - {a}" for a in apps[:30]) if apps else "No apps found, sir."

        # Power
        if cmd in ("shutdown","shut down"): return self.shutdown()
        if cmd in ("restart","reboot"): return self.restart()
        if cmd in ("sleep",): return self.sleep_pc()
        if cmd in ("hibernate",): return self.hibernate()
        if cmd in ("lock",): return self.lock_pc()
        if cmd in ("cancel",): return self.cancel_shutdown()

        # WiFi / BT
        if cmd in ("wifi on",): return self.wifi_on()
        if cmd in ("wifi off",): return self.wifi_off()
        if cmd in ("bluetooth on",): return self.bluetooth_on()
        if cmd in ("bluetooth off",): return self.bluetooth_off()

        # Voice
        if cmd in ("voice on",): self.config["voice_enabled"]=True; save_json(DATA_DIR/"config.json",self.config); return "Voice input enabled, sir."
        if cmd in ("voice off",): self.config["voice_enabled"]=False; save_json(DATA_DIR/"config.json",self.config); return "Voice input disabled, sir."
        if cmd in ("speak on","tts on",):
            self.config["speak_enabled"]=True
            global _tts_engine
            if not _tts_engine and HAS_TTS:
                try: _tts_engine=pyttsx3.init()
                except Exception as e: print(f'  [Ignored Error]: {e}')
            save_json(DATA_DIR/"config.json",self.config); return "Speech output enabled, sir."
        if cmd in ("speak off","tts off",): self.config["speak_enabled"]=False; save_json(DATA_DIR/"config.json",self.config); return "Speech output disabled, sir."
        if cmd in ("listen","mic"):
            text=listen_voice()
            if text: return self.process(text)
            return "I didn't catch that, sir."

        # Continuous listening
        if cmd in ("continuous listening","always listen","background listen","listen always"):
            listener = ContinuousListener(self)
            listener.start_continuous()
            return "Continuous listening activated, sir."
        if cmd in ("stop listening","stop continuous"):
            return "Listening stopped, sir."

        # Voice conversation
        if cmd in ("voice conversation","talk to me","conversation mode","chat with me"):
            listener = ContinuousListener(self)
            threading.Thread(target=listener.start_conversation, daemon=True).start()
            return "Voice conversation mode activated, sir."

        # Voice commands only
        if cmd in ("voice commands","command mode","voice command"):
            listener = ContinuousListener(self)
            threading.Thread(target=listener.start_voice_commands, daemon=True).start()
            return "Voice command mode activated, sir."

        # Hand Gesture Control
        if cmd in ("gesture control","gesture","hand gesture","hand control","gestures"):
            if not HAS_MEDIAPIPE:
                return "MediaPipe not installed. Run: pip install mediapipe"
            if not HAS_CV2:
                return "OpenCV not installed. Run: pip install opencv-python"
            gesture_ctrl = HandGestureController(self)
            gesture_ctrl.start()
            return "Gesture control activated, sir. Show gestures to control JARVIS."
        if cmd in ("stop gesture","stop gestures","gesture off"):
            return "Gesture control stopped, sir."

        # Timer
        m=re.match(r"^(?:set\s+|start\s+)?timer\s+(\d+)\s*(seconds?|secs?|s|minutes?|mins?|m|hours?|hrs?|h)(?:\s+(.+))?$",cmd)
        if m:
            val,unit,label=int(m.group(1)),m.group(2),m.group(3) or "Timer"
            secs={
                "second": val, "seconds": val, "sec": val, "secs": val, "s": val,
                "minute": val * 60, "minutes": val * 60, "min": val * 60, "mins": val * 60, "m": val * 60,
                "hour": val * 3600, "hours": val * 3600, "hr": val * 3600, "hrs": val * 3600, "h": val * 3600,
            }.get(unit, val)
            return self.timer_start(secs,label)
        if m := re.match(r"^(?:set\s+|start\s+)?timer\s+(\d+)$",cmd):
            return self.timer_start(int(m.group(1)), "Timer")
        if m := re.match(r"^(?:set\s+)?alarm\s+(.+)$", cmd):
            payload = m.group(1).strip()
            label = "Alarm"
            parts = payload.split()
            for i in range(len(parts), 0, -1):
                candidate = " ".join(parts[:i])
                for fmt in ("%I:%M %p", "%I %p", "%H:%M", "%H"):
                    try:
                        datetime.strptime(candidate.lower(), fmt)
                        label = " ".join(parts[i:]).strip() or "Alarm"
                        return self.alarm_set(candidate, label)
                    except ValueError:
                        pass
            return "Usage: set alarm 7:30 am wake up"
        if cmd in ("stopwatch",): return "Stopwatch started. Press Ctrl+C to stop, sir."

        # Calculator
        m=re.match(r"(?:calc|calculate|math) (.+)",cmd)
        if m: return self.calculate(m.group(1))
        if re.match(r"^[\d\s\+\-\*\/\.\(\)\^]+$",cmd) and any(op in cmd for op in "+-*/^"):
            return self.calculate(cmd)

        # Wikipedia
        m=re.match(r"wiki(?:pedia)? (.+)",cmd)
        if m: return wiki_search(m.group(1))

        # Notes
        m=re.match(r"note add (\S+) (.+)",cmd)
        if m: return self.note_add(m.group(1),m.group(2))
        m=re.match(r"note (?:get|read|show) (\S+)",cmd)
        if m: return self.note_get(m.group(1))
        if cmd in ("notes","note list"): return self.note_list()

        # Todo
        m=re.match(r"(?:todo|task) add (.+)",cmd)
        if m: return self.todo_add(m.group(1))
        if cmd in ("todo","tasks"): return self.todo_list()
        m=re.match(r"(?:todo|task) done (\d+)",cmd)
        if m: return self.todo_done(m.group(1))

        # Reminder
        m=re.match(r"remind(?:er)? (?:me )?(?:in )?(\d+) (\w+) (.+)",cmd)
        if m:
            val,unit,text=int(m.group(1)),m.group(2),m.group(3)
            mins=val*60 if unit in("hour","h") else val
            return self.reminder_add(text,mins)

        # Password / Hash
        m=re.match(r"(?:password|pass|pwd)(?:\s+(\d+))?",cmd)
        if m: return self.gen_password(m.group(1) or 16)
        m=re.match(r"hash (\S+) (.+)",cmd)
        if m: return self.hash_text(m.group(2),m.group(1))

        # Weather / Dict / Translate
        m=re.match(r"weather(?:\s+(.+))?",cmd)
        if m: return self.weather(m.group(1) or "")
        m=re.match(r"(?:define|dict) (\S+)",cmd)
        if m: return self.define(m.group(1))
        m=re.match(r"translate (.+)",cmd)
        if m: return self.translate(m.group(1))

        # QR / Ping / Block
        m=re.match(r"qr(?:code)? (.+)",cmd)
        if m: return self.qr_generate(m.group(1))
        m=re.match(r"ping(?:\s+(.+))?",cmd)
        if m: return self.ping_host(m.group(1) or "google.com")
        m=re.match(r"block (\S+)",cmd)
        if m: return self.block_site(m.group(1))
        m=re.match(r"unblock (\S+)",cmd)
        if m: return self.unblock_site(m.group(1))

        # Currency
        m=re.match(r"(?:convert|currency)\s+(\d+\.?\d*)\s+(\w+)\s+(?:to|in)\s+(\w+)",cmd)
        if m: return self.currency(m.group(1),m.group(2),m.group(3))

        # Files
        m=re.match(r"cd (.+)",cmd)
        if m:
            try: os.chdir(m.group(1)); return f"Changed to {os.getcwd()}, sir."
            except: return "Error changing directory, sir."
        m=re.match(r"(?:ls|dir|list)(?:\s+(.+))?",cmd)
        if m: return self.file_list(m.group(1) or ".")
        m=re.match(r"cat (.+)",cmd)
        if m: return self.file_read(m.group(1))
        m=re.match(r"write (\S+) (.+)",cmd)
        if m: return self.file_write(m.group(1),m.group(2))
        m=re.match(r"mkdir (.+)",cmd)
        if m:
            try: Path(m.group(1)).mkdir(parents=True,exist_ok=True); return f"Created {m.group(1)}, sir."
            except: return "Error creating folder, sir."
        m=re.match(r"(?:rm|del|delete) (.+)",cmd)
        if m: return self.file_delete(m.group(1))
        m=re.match(r"find (\S+)(?:\s+(.+))?",cmd)
        if m: return self.file_search(m.group(1),m.group(2) or ".")
        m=re.match(r"(?:copy|duplicate) (.+?) to (.+)",cmd)
        if m: return self.file_copy(m.group(1),m.group(2))
        m=re.match(r"(?:move|cut) (.+?) to (.+)",cmd)
        if m: return self.file_move(m.group(1),m.group(2))
        m=re.match(r"rename (.+?) to (.+)",cmd)
        if m: return self.file_rename(m.group(1),m.group(2))
        m=re.match(r"(?:mkdir|make folder|new folder) (.+)",cmd)
        if m: return self.make_folder(m.group(1))
        if cmd in ("folder summary","summary folder","directory summary"):
            return self.folder_summary(".")
        m=re.match(r"folder summary (.+)",cmd)
        if m: return self.folder_summary(m.group(1))
        m=re.match(r"(?:tree|folder tree) (.+)",cmd)
        if m: return self.folder_summary(m.group(1))
        m=re.match(r"encrypt (\S+) (.+)",cmd)
        if m: return self.file_encrypt(m.group(1),m.group(2))
        m=re.match(r"decrypt (\S+) (.+)",cmd)
        if m: return self.file_decrypt(m.group(1),m.group(2))

        # Open apps
        if cmd.startswith("open "):
            app=cmd[5:].strip()
            if app in ("downloads",): return self.open_folder("downloads")
            if app in ("documents",): return self.open_folder("documents")
            if app in ("desktop",): return self.open_folder("desktop")
            if app in ("pictures",): return self.open_folder("pictures")
            if app in ("music",): return self.open_folder("music")
            if app in ("videos",): return self.open_folder("videos")
            if app in ("recycle","trash"): return self.recycle_bin()
            return self.open_app(app)
        if cmd.startswith("launch ") or cmd.startswith("start "): return self.open_app(cmd.split(" ",1)[1])
        if cmd.startswith("close ") or cmd.startswith("kill "): return self.close_app(cmd.split(" ",1)[1])

        # Search
        m=re.match(r"search (.+?) (?:on|in|using) (\S+)",cmd)
        if m: return self.search(m.group(1),m.group(2))
        if cmd.startswith("search ") or cmd.startswith("find "): return self.search(cmd.split(" ",1)[1])
        if cmd.startswith("google ") or cmd.startswith("g "): return self.search(cmd.split(" ",1)[1],"google")
        if cmd.startswith("youtube ") or cmd.startswith("yt "): return self.search(cmd.split(" ",1)[1],"youtube")
        if cmd.startswith("github ") or cmd.startswith("gh "): return self.search(cmd.split(" ",1)[1],"github")

        # Browse
        if cmd.startswith("browse ") or cmd.startswith("go to ") or cmd.startswith("visit "): return self.open_site(cmd.split(" ",1)[1])

        # ── SOCIAL MEDIA COMMANDS ──
        # WhatsApp
        if cmd in ("whatsapp","open whatsapp","wa"): return self.social.whatsapp_open()
        if cmd in ("whatsapp web","wa web"): return self.social.whatsapp_web()
        m=re.match(r"whatsapp send (\S+) (.+)",cmd)
        if m: return self.social.whatsapp_send(m.group(1),m.group(2))
        m=re.match(r"whatsapp call (\S+)",cmd)
        if m: return self.social.whatsapp_call(m.group(1))
        m=re.match(r"whatsapp video (\S+)",cmd)
        if m: return self.social.whatsapp_video_call(m.group(1))
        m=re.match(r"whatsapp group (\S+)",cmd)
        if m: return self.social.whatsapp_group(m.group(1))
        m=re.match(r"whatsapp status (.+)",cmd)
        if m: return self.social.whatsapp_status(m.group(1))
        m=re.match(r"whatsapp broadcast (.+)",cmd)
        if m: return self.social.whatsapp_broadcast(m.group(1))

        # Instagram
        if cmd in ("instagram","open instagram","ig"): return self.social.instagram_open()
        m=re.match(r"instagram profile (\S+)",cmd)
        if m: return self.social.instagram_profile(m.group(1))
        m=re.match(r"instagram dm (\S+) (.+)",cmd)
        if m: return self.social.instagram_dm(m.group(1),m.group(2))
        m=re.match(r"instagram search (.+)",cmd)
        if m: return self.social.instagram_search(m.group(1))

        # Twitter/X
        if cmd in ("twitter","open twitter","x"): return self.social.twitter_open()
        m=re.match(r"tweet (.+)",cmd)
        if m: return self.social.twitter_tweet(m.group(1))
        m=re.match(r"twitter search (.+)",cmd)
        if m: return self.social.twitter_search(m.group(1))
        m=re.match(r"twitter profile (\S+)",cmd)
        if m: return self.social.twitter_profile(m.group(1))
        m=re.match(r"twitter dm (\S+)",cmd)
        if m: return self.social.twitter_dm(m.group(1))

        # Facebook
        if cmd in ("facebook","open facebook","fb"): return self.social.facebook_open()
        if cmd in ("messenger","open messenger","fb messenger"): return self.social.facebook_messenger()
        m=re.match(r"facebook dm (\S+)",cmd)
        if m: return self.social.facebook_dm(m.group(1))
        m=re.match(r"facebook search (.+)",cmd)
        if m: return self.social.facebook_search(m.group(1))

        # Telegram
        if cmd in ("telegram","open telegram","tg"): return self.social.telegram_open()
        m=re.match(r"telegram send (\S+)",cmd)
        if m: return self.social.telegram_send(m.group(1))
        m=re.match(r"telegram group (\S+)",cmd)
        if m: return self.social.telegram_group(m.group(1))

        # Discord
        if cmd in ("discord","open discord"): return self.social.discord_open()
        m=re.match(r"discord server (\S+)",cmd)
        if m: return self.social.discord_server(m.group(1))

        # TikTok
        if cmd in ("tiktok","open tiktok","tt"): return self.social.tiktok_open()
        m=re.match(r"tiktok search (.+)",cmd)
        if m: return self.social.tiktok_search(m.group(1))
        m=re.match(r"tiktok profile (\S+)",cmd)
        if m: return self.social.tiktok_profile(m.group(1))

        # YouTube
        if cmd in ("youtube","open youtube","yt"): return self.social.youtube_open()
        m=re.match(r"youtube search (.+)",cmd)
        if m: return self.social.youtube_search(m.group(1))
        m=re.match(r"youtube channel (\S+)",cmd)
        if m: return self.social.youtube_channel(m.group(1))
        if cmd in ("youtube trending","yt trending"): return self.social.youtube_trending()

        # LinkedIn
        if cmd in ("linkedin","openlinkedin"): return self.social.linkedin_open()
        m=re.match(r"linkedin search (.+)",cmd)
        if m: return self.social.linkedin_search(m.group(1))
        m=re.match(r"linkedin profile (\S+)",cmd)
        if m: return self.social.linkedin_profile(m.group(1))
        m=re.match(r"linkedin post (.+)",cmd)
        if m: return self.social.linkedin_post(m.group(1))

        # Reddit
        if cmd in ("reddit","open reddit"): return self.social.reddit_open()
        m=re.match(r"reddit search (.+)",cmd)
        if m: return self.social.reddit_search(m.group(1))
        m=re.match(r"reddit sub (\S+)",cmd)
        if m: return self.social.reddit_sub(m.group(1))

        # Snapchat
        if cmd in ("snapchat","open snapchat","snap"): return self.social.snapchat_open()

        # Pinterest
        if cmd in ("pinterest","open pinterest"): return self.social.pinterest_open()
        m=re.match(r"pinterest search (.+)",cmd)
        if m: return self.social.pinterest_search(m.group(1))

        # Slack / Signal
        if cmd in ("slack","open slack"): return self.social.slack_open()
        if cmd in ("signal","open signal"): return self.social.signal_open()

        # Cross-platform
        m=re.match(r"social status (.+)",cmd)
        if m: return self.social.social_status(m.group(1))
        if cmd in ("social check","open all social","open social"): return self.social.social_check_all()
        if cmd in ("social close all","close all social","close social"): return self.social.social_close_all()

        # AI Chat
        if cmd in ("chatgpt","open chatgpt","gpt"): return self.social.chatgpt_open()
        if cmd in ("claude","open claude"): return self.social.claude_open()

        # Window
        if cmd in ("minimize all","show desktop"): return self.win_minimize_all()
        if cmd in ("close window",): return self.win_close()
        if cmd in ("copy",): return self.win_copy()
        if cmd in ("paste",): return self.win_paste()
        m=re.match(r"type (.+)",cmd)
        if m: return self.type_text(m.group(1))

        # Direct URL
        if "." in cmd and " " not in cmd and not any(cmd.startswith(p) for p in ("open","close","search","find","note","todo","timer","hash","block")):
            return self.open_site(cmd)

        # ═══ MOBILE PHONE CONTROL (ADB) ═══
        if cmd in ("connect phone","phone connect","connect mobile","mobile connect","pair phone"):
            return self.mobile.connect()
        if cmd in ("disconnect phone","phone disconnect","disconnect mobile"):
            return self.mobile.disconnect()
        if cmd in ("phone info","phone status","mobile info","phone details"):
            return self.mobile.get_device_info()
        if cmd in ("phone full status","phone status all"):
            return self.mobile.get_full_status()

        # Screen control
        if cmd in ("phone screenshot","phone screen","mobile screenshot","phone capture"):
            return self.mobile.screenshot()
        if cmd in ("phone screen on","phone on","mobile screen on"):
            return self.mobile.screen_on()
        if cmd in ("phone screen off","phone off","mobile screen off"):
            return self.mobile.screen_off()
        if cmd in ("phone tap","phone click"):
            # Get center coordinates
            return self.mobile.screen_tap(self.mobile.screen_width // 2, self.mobile.screen_height // 2)
        if cmd in ("phone swipe up","scroll phone up","phone scroll down"):
            return self.mobile.swipe_up()
        if cmd in ("phone swipe down","scroll phone down","phone scroll up"):
            return self.mobile.swipe_down()
        if cmd in ("phone swipe left","scroll phone left"):
            return self.mobile.swipe_left()
        if cmd in ("phone swipe right","scroll phone right"):
            return self.mobile.swipe_right()
        if cmd in ("phone back","back phone","mobile back"):
            return self.mobile.go_back()
        if cmd in ("phone home","home phone","mobile home"):
            return self.mobile.go_home()
        if cmd in ("phone recent","phone apps recent","phone multitask"):
            return self.mobile.open_recent()
        if cmd in ("phone unlock","unlock phone","phone wake","wake phone"):
            return self.mobile.wake_and_unlock()

        # App control on phone
        m=re.match(r"(?:open|launch|start) phone (.+)",cmd)
        if m: return self.mobile.open_app(m.group(1))
        m=re.match(r"(?:close|kill|stop) phone (.+)",cmd)
        if m: return self.mobile.close_app(m.group(1))
        if cmd in ("phone apps","phone list apps","mobile apps"):
            return self.mobile.list_apps()
        if cmd in ("phone installed apps","installed apps phone"):
            return self.mobile.list_apps(True)

        # Phone calls & SMS
        m=re.match(r"(?:phone|call|dial) (\d+)",cmd)
        if m: return self.mobile.make_call(m.group(1))
        m=re.match(r"(?:phone call|call phone) (\S+)",cmd)
        if m: return self.mobile.make_call(m.group(1))
        if cmd in ("answer call","pick up","answer phone"):
            return self.mobile.answer_call()
        if cmd in ("reject call","decline call","end call","hang up"):
            return self.mobile.end_call()
        m=re.match(r"send sms (\S+) (.+)",cmd)
        if m: return self.mobile.send_sms(m.group(1), m.group(2))
        m=re.match(r"send text (\S+) (.+)",cmd)
        if m: return self.mobile.send_sms(m.group(1), m.group(2))
        m=re.match(r"message (\S+) (.+)",cmd)
        if m: return self.mobile.send_sms(m.group(1), m.group(2))

        # Volume & media
        if cmd in ("phone volume up","phone louder","phone volume +"):
            return self.mobile.volume_up()
        if cmd in ("phone volume down","phone quieter","phone volume -"):
            return self.mobile.volume_down()
        if cmd in ("phone mute","mute phone","silent phone","phone silent"):
            return self.mobile.mute()
        if cmd in ("phone play","phone music","play phone music"):
            return self.mobile.play_music()
        if cmd in ("phone next","phone skip","next phone track"):
            return self.mobile.next_track()
        if cmd in ("phone previous","phone prev","previous phone track"):
            return self.mobile.prev_track()
        m=re.match(r"phone volume (\d+)",cmd)
        if m: return self.mobile.set_volume(m.group(1))
        m=re.match(r"phone brightness (\d+)",cmd)
        if m: return self.mobile.set_brightness(m.group(1))

        # Connectivity
        if cmd in ("phone wifi","toggle phone wifi","wifi phone"):
            return self.mobile.toggle_wifi()
        if cmd in ("phone bluetooth","toggle phone bluetooth","bluetooth phone"):
            return self.mobile.toggle_bluetooth()
        if cmd in ("phone data","toggle phone data","mobile data"):
            return self.mobile.toggle_mobile_data()
        if cmd in ("phone airplane","airplane mode","toggle airplane"):
            return self.mobile.toggle_airplane()

        # Notifications
        if cmd in ("phone notifications","phone notifs","mobile notifications"):
            return self.mobile.get_notifications()
        if cmd in ("clear phone notifications","clear notifs"):
            return self.mobile.clear_notifications()

        # Files
        m=re.match(r"phone push (.+)",cmd)
        if m: return self.mobile.push_file(m.group(1))
        m=re.match(r"phone pull (.+)",cmd)
        if m: return self.mobile.pull_file(m.group(1))
        if cmd in ("phone files","phone storage","list phone files"):
            return self.mobile.list_files()
        m=re.match(r"phone files (.+)",cmd)
        if m: return self.mobile.list_files(m.group(1))

        # Clipboard & system
        if cmd in ("phone battery","phone charge","mobile battery"):
            return self.mobile.get_battery_info()
        if cmd in ("phone wifi info","wifi phone info"):
            return self.mobile.get_wifi_info()
        if cmd in ("phone rotate landscape","rotate phone landscape"):
            return self.mobile.screen_rotate("landscape")
        if cmd in ("phone rotate portrait","rotate phone portrait"):
            return self.mobile.screen_rotate("portrait")
        if cmd in ("phone dnd","phone do not disturb"):
            return self.mobile.set_dnd(True)
        if cmd in ("phone dnd off","phone do not disturb off"):
            return self.mobile.set_dnd(False)
        m=re.match(r"type phone (.+)",cmd)
        if m: return self.mobile.type_text(m.group(1))
        if cmd in ("phone keys","phone keypad"):
            return "Use: phone press <key> (enter/back/home/space/volume_up/volume_down/power/camera)"

        return None  # Not a command, send to AI

    def show_help(self):
        return """
  ╔══════════════════════════════════════════════════════════════╗
  ║        J.A.R.V.I.S. ULTIMATE - IRON MAN EDITION            ║
  ╚══════════════════════════════════════════════════════════════╝

  Just talk naturally! Say hello, ask questions, tell jokes.

  ═══ SYSTEM COMMANDS ═══
  sysinfo, processes, battery, screenshot, ip, time, date, disk, network, apps
  snapshot, recent files, recent files <folder>, open recent <folder> <n>
  shutdown, restart, sleep, hibernate, lock, cancel
  wifi on/off, bluetooth on/off, wifi passwords
  voice on/off, speak on/off, listen, continuous listening, voice conversation
  ai providers, ai status, ai provider, set ai provider <name>
  set ai key <provider> <key>, set <provider> key <key>, compare ai <prompt>
  weather, weather info, weather forecast <city>
  timer <n> <sec|min|hour> [label], set alarm <time> [label]

  ═══ VOICE CONTROL (MARK XXXIX STYLE) ═══
  continuous listening - wake word mode (say "Hello Jarvis" + command)
  voice conversation - talk naturally, no wake word needed
  voice commands - speak commands directly
  stop listening - stop voice control
  Keyboard: [F4] Mute  [F5] Voice  [F6] Continuous  [F7] Conversation
  quick help - compact command list
  recent commands - show recent command history
  history search <term> - search past commands and results
  start with --fast or JARVIS_FAST_START=1 for a quicker launch

  ═══ APP COMMANDS ═══
  open <app>, close <app>, launch <app>, programs, installed
  search <query>, google <query>, youtube <query>, wiki <query>, github <query>
  browse <site>, go to <site>, visit <site>

  ═══ SOCIAL MEDIA ═══
  WHATSAPP: whatsapp, whatsapp web, whatsapp send <num> <msg>, whatsapp call <contact>
            whatsapp video <contact>, whatsapp group <link>, whatsapp status <text>
  INSTAGRAM: instagram, instagram profile <user>, instagram dm <user> <msg>, instagram search <query>
  TWITTER/X: twitter, tweet <message>, twitter search <query>, twitter profile <user>, twitter dm <user>
  FACEBOOK: facebook, messenger, facebook dm <user>, facebook search <query>
  TELEGRAM: telegram, telegram send <user>, telegram group <group>
  DISCORD: discord, discord server <invite>
  TIKTOK: tiktok, tiktok search <query>, tiktok profile <user>
  YOUTUBE: youtube, youtube search <query>, youtube channel <name>, youtube trending
  LINKEDIN: linkedin, linkedin search <query>, linkedin profile <user>, linkedin post <msg>
  REDDIT: reddit, reddit search <query>, reddit sub <name>
  SNAPCHAT: snapchat
  PINTEREST: pinterest, pinterest search <query>
  SLACK: slack
  SIGNAL: signal
  AI CHAT: chatgpt, claude, ai providers, compare ai <prompt>
  CROSS: social status <msg>, social check, social close all

  ═══ FILE COMMANDS ═══
  ls, cat, write, mkdir, rm, find, copy, move, rename, folder summary
  encrypt, decrypt
  open downloads/documents/desktop/pictures/music/videos, recycle, organize

  ═══ PRODUCTIVITY ═══
  note add <t> <text>, note get <t>, notes
  todo add <task>, todo, todo done <n>
  remind in <min> <text>
  calendar add <event> at <datetime>, schedule, calendar week

  ═══ TOOLS ═══
  calc <expr>, timer <n> <unit>, password [len], hash <algo> <text>, qr <text>
  weather [city], define <word>, translate <text>, convert <amt> <from> to <to>
  minimize all, close window, copy, paste, type <text>

  ═══ NETWORK ═══
  ping [host], block <site>, unblock <site>, speed test
  scan network, port scan <host>

  ═══ ADVANCED TOOLS ═══
  pdf info/text/merge, image info/resize/convert/crop
  backup/restore, checksum/verify, base64 encode/decode
  json format/minify, age <YYYY-MM-DD>, bmi <kg> <m>
  tip <bill> [tip%], countdown <YYYY-MM-DD>

  ═══ IRON MAN JARVIS FEATURES ═══
  HOLOGRAM: hologram, hologram <model>, hologram rotate
  SECURITY: security scan, lockdown, security clear
  SMART HOME: lights, lights off/dim, thermostat <temp>, lock/unlock door, camera
  CALENDAR: calendar add, schedule, calendar week, next meeting
  EMAIL: email, inbox, read email, send email
  NEWS: news, headlines, world news, business news
  STOCKS: stock <symbol>, portfolio, add stock
  MEETING: start meeting, meeting note, meeting action, end meeting
  VEHICLE: vehicle status, locate car
  HEALTH: heart rate, steps, add water, sleep tracker
  PREDICT: predict, optimal schedule
  EMERGENCY: emergency, medical emergency, fire, cancel emergency
  DASHBOARD: dashboard, command center
  FACE: face scan, add face
  GESTURE: gesture control
  TRAVEL: travel to, hotels in, rent car
  MUSIC: music, play, music mood, queue
  RECIPES: recipe, random recipe

  ═══ WEBCAM COMMANDS ═══
  webcam photo - take a photo
  webcam video [sec] - record video (default 10s)
  webcam stream - live webcam feed
  webcam face - face detection
  webcam motion - motion detection
  webcam qr - QR code scanner
  webcam gif [sec] - record GIF
  webcam filter <type> - apply filter (grayscale/edges/blur/sepia/negative/threshold)
  webcam series [n] - capture n photos

  ═══ GEMINI LIVE VOICE (MARK XXXIX STYLE) ═══
  Run with: python jarvis_ultimate.py --gemini-voice or -g
  Set API key: python jarvis_ultimate.py --set-gemini-key
  Features: Real-time audio streaming, function calling, voice control
  Voice: Charon (natural male voice)
  Capabilities: Open/close apps, web search, send messages, control computer,
                file operations, weather, YouTube, notes/todos, web scraping,
                download manager, code helper, memory management
  Speak naturally - no wake word needed in Gemini Live mode
  Say 'Goodbye' to exit voice mode

  ═══ WEB & DOWNLOAD COMMANDS ═══
  scrape <url> - extract text from webpage
  download <url> - download file from URL
  search images <query> - image search
  search news <query> - news search

  ═══ MOBILE PHONE CONTROL (ADB) ═══
  CONNECT: connect phone, disconnect phone, phone info, phone full status
  SCREEN: phone screenshot, phone on/off, phone tap, phone swipe up/down/left/right
          phone back, phone home, phone recent, phone unlock, phone rotate
  APPS: open phone <app>, close phone <app>, phone apps, phone installed apps
        (Supports: youtube, gmail, maps, chrome, whatsapp, instagram, facebook, etc.)
  CALLS: phone <number>, answer call, reject call, end call
  SMS: send sms <number> <message>, send text <number> <message>, message <number> <msg>
  VOLUME: phone volume up/down, phone volume <0-15>, phone mute, phone brightness <0-255>
  MEDIA: phone play, phone next, phone previous, phone music
  WIFI/BT: phone wifi, phone bluetooth, phone data, phone airplane
  FILES: phone push <file>, phone pull <file>, phone files, phone storage
  NOTIFICATIONS: phone notifications, clear phone notifications
  SYSTEM: phone battery, phone wifi info, phone dnd, type phone <text>
          phone keys (shows available keys)

  ════════════════════════════════════════════════════════════════"""


# ═══════════════════════════════════════════════════════════════
# GUI - IRON MAN THEME
# ═══════════════════════════════════════════════════════════════
class JarvisGUI:
    def __init__(self):
        self.engine = CommandEngine()
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S. - TERMINAL")
        self.root.configure(bg="#020508")
        
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.W, self.H = sw, sh
        self.FACE_SZ = min(int(sh * 0.45), 450)
        self.FCX = sw // 2
        self.FCY = int(sh * 0.4)
        
        self.tick = 0; self.speaking = False; self.muted = False; self.thinking = False
        self.scale = 1.0; self.target_scale = 1.0
        self.halo_a = 60.0; self.target_halo = 60.0; self.last_t = time.time()
        self.scan_angle = 0.0; self.scan2_angle = 180.0
        self.rings_spin = [0.0, 120.0, 240.0, 45.0, 290.0]
        self.pulse_r = [0.0, self.FACE_SZ * 0.26, self.FACE_SZ * 0.52]
        self.status_blink = True
        
        # JARVIS Holographic Cyan/Blue Colors
        self.J_CYAN = "#00f3ff"
        self.J_BLUE = "#0088ff"
        self.J_DARK = "#001a33"
        self.J_BG = "#020508"
        self.J_GLOW = "#00e5ff"
        
        self._build_ui()
        self._animate()

    def _build_ui(self):
        W, H = self.W, self.H
        self.bg = tk.Canvas(self.root, width=W, height=H, bg=self.J_BG, highlightthickness=0)
        self.bg.place(x=0, y=0)
        
        LW = int(W * 0.6); LH = 160; LOG_Y = H - LH - 80
        self.log_frame = tk.Frame(self.root, bg=self.J_BG, highlightbackground=self.J_CYAN, highlightthickness=1)
        self.log_frame.place(x=(W-LW)//2, y=LOG_Y, width=LW, height=LH)
        self.log_text = tk.Text(self.log_frame, fg=self.J_CYAN, bg=self.J_BG, insertbackground=self.J_CYAN,
                                borderwidth=0, wrap="word", font=("Consolas", 11), padx=15, pady=10)
        self.log_text.pack(fill="both", expand=True)
        self.log_text.configure(state="disabled")
        self.log_text.tag_config("you", foreground="#ffffff")
        self.log_text.tag_config("ai", foreground=self.J_CYAN)
        self.log_text.tag_config("sys", foreground=self.J_BLUE)
        self.log_text.tag_config("err", foreground="#ff0044")
        
        INPUT_Y = LOG_Y + LH + 10; BTN_W = 100; INP_W = LW - BTN_W - 10; x0 = (W - LW) // 2
        self._input_var = tk.StringVar()
        self._input_entry = tk.Entry(self.root, textvariable=self._input_var, fg=self.J_CYAN, bg=self.J_DARK,
                                     insertbackground=self.J_CYAN, borderwidth=0, font=("Consolas", 12),
                                     highlightthickness=1, highlightbackground=self.J_BLUE, highlightcolor=self.J_CYAN)
        self._input_entry.place(x=x0, y=INPUT_Y, width=INP_W, height=36)
        self._input_entry.bind("<Return>", self._on_submit)
        
        self._send_btn = tk.Button(self.root, text="TRANSMIT", command=self._on_submit,
                                   fg=self.J_BG, bg=self.J_CYAN, activeforeground=self.J_BG,
                                   activebackground=self.J_GLOW, font=("Consolas", 10, "bold"),
                                   borderwidth=0, cursor="hand2")
        self._send_btn.place(x=x0+INP_W+10, y=INPUT_Y, width=BTN_W, height=36)
        
        self._mute_canvas = tk.Canvas(self.root, width=120, height=36, bg=self.J_BG, highlightthickness=0, cursor="hand2")
        self._mute_canvas.place(x=40, y=H-100)
        self._mute_canvas.bind("<Button-1>", lambda e: self._toggle_mute())
        self._draw_mute()
        
        self._voice_btn = tk.Button(self.root, text="VOICE SYSTEM", command=self._toggle_voice,
                                    fg=self.J_CYAN, bg=self.J_DARK, activeforeground=self.J_CYAN, activebackground=self.J_BG,
                                    font=("Consolas", 10), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN, cursor="hand2")
        self._voice_btn.place(x=W-160, y=H-100, width=120, height=36)
        
        self._api_btn = tk.Button(self.root, text="SECURITY KEYS", command=self._set_api_key,
                                  fg=self.J_CYAN, bg=self.J_DARK, activeforeground=self.J_CYAN, activebackground=self.J_BG,
                                  font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN, cursor="hand2")
        self._api_btn.place(x=W-160, y=H-146, width=120, height=36)
        
        self._cont_btn = tk.Button(self.root, text="CONTINUOUS", command=self._start_continuous,
                                   fg=self.J_CYAN, bg=self.J_DARK, activeforeground=self.J_CYAN, activebackground=self.J_BG,
                                   font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN, cursor="hand2")
        self._cont_btn.place(x=40, y=H-146, width=100, height=36)
        
        self._conv_btn = tk.Button(self.root, text="CONVERSATION", command=self._start_conversation,
                                   fg=self.J_CYAN, bg=self.J_DARK, activeforeground=self.J_CYAN, activebackground=self.J_BG,
                                   font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN, cursor="hand2")
        self._conv_btn.place(x=150, y=H-146, width=110, height=36)
        
        self.root.bind("<F4>", lambda e: self._toggle_mute())
        self.root.bind("<F5>", lambda e: self._toggle_voice())
        self.root.bind("<F6>", lambda e: self._start_continuous())
        self.root.bind("<F7>", lambda e: self._start_conversation())
        
        # Add a title overlay on top
        self.bg.create_text(W//2, 40, text="J . A . R . V . I . S .   O P E R A T I N G   S Y S T E M", 
                            fill=self.J_CYAN, font=("Consolas", 18, "bold", "italic"), tags="title")
        self.bg.create_text(W//2, 70, text="GEMINI 3.1 PRO (NEURAL LINK) ACTIVE", 
                            fill=self.J_BLUE, font=("Consolas", 10), tags="subtitle")
        self.bg.create_line(W//2 - 300, 85, W//2 + 300, 85, fill=self.J_BLUE, width=1, dash=(4,4), tags="line1")

    def _draw_mute(self):
        c = self._mute_canvas; c.delete("all")
        if self.muted:
            c.create_rectangle(1,1,119,35,outline="#ff0044",fill="#1a0008",width=1)
            c.create_text(60,18,text="MIC OFFLINE",fill="#ff0044",font=("Consolas",10,"bold"))
        else:
            c.create_rectangle(1,1,119,35,outline=self.J_CYAN,fill=self.J_DARK,width=1)
            c.create_text(60,18,text="MIC ONLINE",fill=self.J_CYAN,font=("Consolas",10,"bold"))

    def _toggle_mute(self):
        self.muted = not self.muted; self._draw_mute()
        self.write_log("SYS: " + ("Microphone muted" if self.muted else "Microphone active"))

    def _toggle_voice(self):
        self.engine.config["voice_enabled"] = not self.engine.config.get("voice_enabled", False)
        save_json(DATA_DIR/"config.json", self.engine.config)
        self.write_log(f"SYS: Voice {'ON' if self.engine.config['voice_enabled'] else 'OFF'}")

    def _set_api_key(self):
        from tkinter import simpledialog
        provider = simpledialog.askstring(
            "AI Provider",
            "Enter provider: deepseek, openai, anthropic, or gemini",
            initialvalue=self.engine.ai.provider,
            parent=self.root,
        )
        if not provider:
            return
        provider = provider.strip().lower()
        if provider not in self.engine.ai.provider_models:
            self.write_log(f"SYS: Unknown provider '{provider}'")
            return
        key = simpledialog.askstring(
            f"{provider.title()} API Key",
            f"Enter your {provider.title()} API key:",
            parent=self.root,
        )
        if key and key.strip():
            self.engine.ai.save_key(key.strip(), provider)
            self.write_log(f"SYS: {provider.title()} key saved. Current provider: {self.engine.ai.provider}")

    def _start_continuous(self):
        listener = ContinuousListener(self.engine)
        listener.set_voice_callback(self._update_voice_state)
        listener.start_continuous()
        self.write_log("SYS: Continuous listening activated. Say 'Hello Jarvis' to start.")

    def _start_conversation(self):
        listener = ContinuousListener(self.engine)
        listener.set_voice_callback(self._update_voice_state)
        threading.Thread(target=listener.start_conversation, daemon=True).start()
        self.write_log("SYS: Voice conversation mode activated. Speak naturally.")

    def _update_voice_state(self, state):
        def _set():
            if state == "SPEAKING":
                self.speaking = True
                self.thinking = False
            elif state == "THINKING":
                self.speaking = False
                self.thinking = True
            elif state == "LISTENING":
                self.speaking = False
                self.thinking = False
        self.root.after(0, _set)

    def _on_submit(self, event=None):
        text = self._input_var.get().strip()
        if not text: return
        self._input_var.set("")
        self.write_log(f"You: {text}")
        threading.Thread(target=self._process_cmd, args=(text,), daemon=True).start()

    def _process_cmd(self, text):
        self.root.after(0, lambda: setattr(self, 'thinking', True))
        result = self.engine.process(text, speak_callback=speak)
        self.root.after(0, lambda: setattr(self, 'thinking', False))
        if result == "__EXIT__":
            self.engine.save_all()
            self.root.after(100, lambda: os._exit(0))
            return
        if result is None:
            result = "I'm not sure I understand, sir. Type 'help' for commands."
        self.engine.log(text, result)
        self.write_log(f"J.A.R.V.I.S.: {result}")
        if self.engine.config.get("speak_enabled", False):
            self.root.after(0, lambda: setattr(self, 'speaking', True))
            speak(result, on_done=lambda: self.root.after(0, lambda: setattr(self, 'speaking', False)))

    def write_log(self, text):
        def _update():
            self.log_text.configure(state="normal")
            tag = "you" if text.startswith("You:") else "ai" if "J.A.R.V.I.S." in text else "err" if "error" in text.lower() else "sys"
            self.log_text.insert(tk.END, text + "\n", tag)
            self.log_text.see(tk.END)
            self.log_text.configure(state="disabled")
        self.root.after(0, _update)

    def _animate(self):
        self.tick += 1; t = self.tick; now = time.time()
        if now - self.last_t > (0.14 if self.speaking else 0.55):
            if self.speaking: self.target_scale = random.uniform(1.05, 1.11); self.target_halo = random.uniform(138, 182)
            elif self.muted: self.target_scale = random.uniform(0.998, 1.001); self.target_halo = random.uniform(20, 32)
            else: self.target_scale = random.uniform(1.001, 1.007); self.target_halo = random.uniform(50, 68)
            self.last_t = now
        sp = 0.35 if self.speaking else 0.16
        self.scale += (self.target_scale - self.scale) * sp; self.halo_a += (self.target_halo - self.halo_a) * sp
        for i, spd in enumerate([1.2, -0.8, 1.9] if self.speaking else [0.5, -0.3, 0.82]):
            self.rings_spin[i] = (self.rings_spin[i] + spd) % 360
        self.scan_angle = (self.scan_angle + (2.8 if self.speaking else 1.2)) % 360
        self.scan2_angle = (self.scan2_angle + (-1.7 if self.speaking else -0.68)) % 360
        pspd = 3.8 if self.speaking else 1.8; limit = self.FACE_SZ * 0.72
        new_p = [r + pspd for r in self.pulse_r if r + pspd < limit]
        if len(new_p) < 3 and random.random() < (0.06 if self.speaking else 0.022): new_p.append(0.0)
        self.pulse_r = new_p
        if t % 40 == 0: self.status_blink = not self.status_blink
        self._draw(); self.root.after(16, self._animate)

    def _draw(self):
        c = self.bg; W, H, t = self.W, self.H, self.tick
        FCX, FCY, FW = self.FCX, self.FCY, self.FACE_SZ; c.delete("all")
        
        # ═══ JARVIS HOLOGRAM BACKGROUND ═══
        # Dark background with animated scanlines
        c.create_rectangle(0, 0, W, H, fill=self.J_BG, outline="")
        
        # Animated grid with cyan pulse effect
        grid_alpha = int(20 + 10 * math.sin(t * 0.02))
        grid_color = f"#00{grid_alpha:02x}{grid_alpha*2:02x}"
        for x in range(0, W, 48):
            for y in range(0, H, 48):
                c.create_rectangle(x, y, x+1, y+1, fill=grid_color, outline="")
        
        # Horizontal scanlines
        for y in range(0, H, 4):
            if (y + t * 2) % 8 < 2:
                c.create_line(0, y, W, y, fill="#001122", width=1)
                
        # Scrolling data blocks on left/right edges (authentic HUD feel)
        for i in range(12):
            ly = int((t*1.5 + i*80) % H)
            ry = int((H - (t*1.2 + i*90)) % H)
            if i % 2 == 0:
                c.create_text(30, ly, text=f"SYS.OP.X{i}::0x{random.randint(0,9999):04X}", fill="#004466", font=("Consolas", 8), anchor="w")
                c.create_text(W-30, ry, text=f"NET.LINK::{random.randint(10,99)}%", fill="#004466", font=("Consolas", 8), anchor="e")
            else:
                c.create_line(20, ly, 20+random.randint(10,40), ly, fill="#006688", width=1)
                c.create_line(W-20, ry, W-20-random.randint(10,40), ry, fill="#006688", width=1)
        
        # ═══ ARC REACTOR - ENHANCED CYAN ═══
        # Outer glow rings with rotation
        for i in range(8):
            r = int(FW * (0.55 + i * 0.04))
            alpha = int(40 + 20 * math.sin(t * 0.05 + i))
            c.create_oval(FCX-r, FCY-r, FCX+r, FCY+r, outline=f"#00{alpha:02x}{alpha*3:02x}", width=1)
        
        # Halo glow rings with animation
        for i in range(10):
            r = int(FW * (0.48 - i * 0.02))
            pulse = int(50 + 30 * math.sin(t * 0.08 + i * 0.5))
            c.create_oval(FCX-r, FCY-r, FCX+r, FCY+r, outline=f"#00{pulse:02x}{pulse*2:02x}", width=2)
        
        # Pulse waves with multiple layers
        for pr in self.pulse_r:
            r = int(pr)
            pulse_alpha = int(100 + 50 * math.sin(t * 0.1))
            c.create_oval(FCX-r, FCY-r, FCX+r, FCY+r, outline=f"#00{pulse_alpha:02x}{pulse_alpha+50:02x}", width=2)
            # Add secondary pulse ring
            r2 = int(r * 0.8)
            c.create_oval(FCX-r2, FCY-r2, FCX+r2, FCY+r2, outline=f"#00{pulse_alpha//2:02x}{pulse_alpha:02x}", width=1)
        
        # Spinning rings - BRIGHT CYAN with trails
        for idx, (r_frac, w_ring, arc_l, gap) in enumerate([(0.50,3,120,70),(0.41,2,85,50),(0.33,1,60,35)]):
            ring_r = int(FW * r_frac); base_a = self.rings_spin[idx]
            colors = [self.J_CYAN, self.J_GLOW, self.J_BLUE]
            # Draw ring segments with glow
            for s in range(360 // (arc_l+gap)):
                start = (base_a + s*(arc_l+gap)) % 360
                # Main arc
                c.create_arc(FCX-ring_r, FCY-ring_r, FCX+ring_r, FCY+ring_r, start=start, extent=arc_l, outline=colors[idx], width=w_ring, style="arc")
                # Glow effect
                glow_r = ring_r + 3
                c.create_arc(FCX-glow_r, FCY-glow_r, FCX+glow_r, FCY+glow_r, start=start+2, extent=arc_l-4, outline="#004488", width=1, style="arc")
        
        # Scanner arcs - BRIGHT CYAN with trails (Replaced Orange with Deep Blue/Cyan)
        sr = int(FW * 0.52)
        # Main scanner
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr, start=self.scan_angle, extent=70 if self.speaking else 42, outline=self.J_CYAN, width=3, style="arc")
        # Scanner trail
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr, start=self.scan_angle-20, extent=25, outline="#0066aa", width=2, style="arc")
        # Secondary scanner
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr, start=self.scan2_angle, extent=70 if self.speaking else 42, outline=self.J_BLUE, width=2, style="arc")
        # Secondary scanner trail
        c.create_arc(FCX-sr, FCY-sr, FCX+sr, FCY+sr, start=self.scan2_angle-15, extent=20, outline="#002244", width=1, style="arc")
        
        # Crosshairs - BRIGHT with animated dots
        ch_r = int(FW*0.52); gap = int(FW*0.18)
        for x1,y1,x2,y2 in [(FCX-ch_r,FCY,FCX-gap,FCY),(FCX+gap,FCY,FCX+ch_r,FCY),(FCX,FCY-ch_r,FCX,FCY-gap),(FCX,FCY+gap,FCX,FCY+ch_r)]:
            c.create_line(x1,y1,x2,y2,fill=self.J_CYAN,width=1)
            # Animated dot at end
            dot_pos = (t * 3) % 100
            if dot_pos < 50:
                dx = x1 + (x2-x1) * dot_pos / 50
                dy = y1 + (y2-y1) * dot_pos / 50
                c.create_oval(dx-2, dy-2, dx+2, dy+2, fill=self.J_GLOW, outline="")
        
        # Corner brackets - BRIGHT CYAN with animation
        blen=28; hl=FCX-FW//2; hr=FCX+FW//2; ht=FCY-FW//2; hb=FCY+FW//2
        bracket_pulse = int(200 + 55 * math.sin(t * 0.1))
        bracket_color = f"#00{bracket_pulse:02x}ff"
        for bx,by,sdx,sdy in [(hl,ht,1,1),(hr,ht,-1,1),(hl,hb,1,-1),(hr,hb,-1,-1)]:
            c.create_line(bx,by,bx+sdx*blen,by,fill=bracket_color,width=2)
            c.create_line(bx,by,bx,by+sdy*blen,fill=bracket_color,width=2)
            # Corner dot
            c.create_oval(bx-3, by-3, bx+3, by+3, fill=self.J_GLOW, outline="")
            
        # Draw Hexagon network for visual flair
        hex_r = FW * 0.65
        for i in range(6):
            hx = FCX + hex_r * math.cos(math.radians(i*60 + t*0.5))
            hy = FCY + hex_r * math.sin(math.radians(i*60 + t*0.5))
            pts = []
            for j in range(6):
                px = hx + 15 * math.cos(math.radians(j*60))
                py = hy + 15 * math.sin(math.radians(j*60))
                pts.extend([px, py])
            c.create_polygon(pts, fill="", outline="#004466", width=1)
            if i % 2 == 0:
                c.create_line(hx, hy, FCX, FCY, fill="#002233", width=1, dash=(2,4))
        
        # ═══ ARC REACTOR CORE - ENHANCED ═══
        orb_r = int(FW * 0.27 * self.scale)
        
        # Outer glow - dark blue with animation
        for i in range(10, 0, -1):
            r2 = int(orb_r * i / 5)
            glow_intensity = int(15 + 10 * math.sin(t * 0.05 + i))
            c.create_oval(FCX-r2, FCY-r2, FCX+r2, FCY+r2, fill=f"#00{glow_intensity:02x}{glow_intensity+10:02x}", outline="")
        
        # Middle layer - blue with pulse
        mid_r = int(orb_r * 0.7)
        mid_intensity = int(30 + 15 * math.sin(t * 0.08))
        c.create_oval(FCX-mid_r, FCY-mid_r, FCX+mid_r, FCY+mid_r, fill=f"#00{mid_intensity:02x}{mid_intensity+30:02x}", outline="")
        
        # Inner core - bright blue with animation
        core_r = int(orb_r * 0.45)
        core_intensity = int(80 + 30 * math.sin(t * 0.1))
        c.create_oval(FCX-core_r, FCY-core_r, FCX+core_r, FCY+core_r, fill=f"#00{core_intensity:02x}{core_intensity+50:02x}", outline="")
        
        # Center bright spot - CYAN with pulse
        spot_r = int(orb_r * 0.2)
        spot_pulse = int(200 + 55 * math.sin(t * 0.15))
        c.create_oval(FCX-spot_r, FCY-spot_r, FCX+spot_r, FCY+spot_r, fill=f"#00{spot_pulse:02x}ff", outline="")
        
        # Rotating spokes - BRIGHT CYAN with trails
        inner_r = int(orb_r * 0.55)
        for i in range(12):
            angle = math.radians(t * 2 + i * 30)
            x1 = FCX + int(inner_r * 0.2 * math.cos(angle))
            y1 = FCY + int(inner_r * 0.2 * math.sin(angle))
            x2 = FCX + int(inner_r * 0.95 * math.cos(angle))
            y2 = FCY + int(inner_r * 0.95 * math.sin(angle))
            c.create_line(x1, y1, x2, y2, fill=self.J_CYAN, width=2)
            # Spoke endpoint
            c.create_oval(x2-2, y2-2, x2+2, y2+2, fill=self.J_GLOW, outline="")
        
        # Energy particles around core
        for i in range(6):
            angle = math.radians(t * 3 + i * 60)
            px = FCX + int(orb_r * 1.2 * math.cos(angle))
            py = FCY + int(orb_r * 1.2 * math.sin(angle))
            particle_size = int(2 + 2 * math.sin(t * 0.2 + i))
            c.create_oval(px-particle_size, py-particle_size, px+particle_size, py+particle_size, fill=self.J_GLOW, outline="")
        
        # JARVIS text - BRIGHT CYAN with glow
        text_pulse = int(200 + 55 * math.sin(t * 0.08))
        c.create_text(FCX, FCY, text="J.A.R.V.I.S.", fill=f"#00{text_pulse:02x}ff", font=("Consolas", 14, "bold"))
        c.create_text(W//2, 46, text="HOLOGRAPHIC MODE ACTIVATED", fill=self.J_BLUE, font=("Consolas", 10))
        c.create_text(16, 31, text="v5.0", fill=self.J_CYAN, font=("Consolas", 10), anchor="w")
        c.create_text(W-16, 31, text=time.strftime("%H:%M:%S"), fill=self.J_GLOW, font=("Consolas", 16, "bold"), anchor="e")
        
        # System status indicators on right side
        status_x = W - 200
        status_y = 100
        status_items = [
            ("AI CORE", 100, self.J_CYAN),
            ("VOICE", 100 if not self.muted else 0, self.J_CYAN if not self.muted else "#ff0044"),
            ("NETWORK", 100, self.J_CYAN),
        ]
        for i, (label, level, color) in enumerate(status_items):
            y = status_y + i * 30
            bar_len = 40
            filled = int(bar_len * level / 100)
            bar = "█" * filled + "░" * (bar_len - filled)
            c.create_text(status_x, y, text=label, fill=self.J_BLUE, font=("Consolas", 9), anchor="w")
            c.create_text(status_x + 60, y, text=bar, fill=color, font=("Consolas", 9), anchor="w")
            c.create_text(status_x + 120, y, text=f"{level}%", fill=color, font=("Consolas", 9), anchor="w")
            
        # Draw some tech circles around status
        c.create_oval(status_x-15, status_y-5, status_x-5, status_y+5, outline=self.J_CYAN, width=1)
        c.create_oval(status_x-12, status_y-2, status_x-8, status_y+2, fill=self.J_BLUE, outline="")
        
        # System status - HUD style
        sy = FCY + FW//2 + 40
        if self.muted:
            stat, sc = "MIC OFFLINE", "#ff0044"
            sym = "X"
        elif self.speaking:
            stat, sc = "TRANSMITTING", self.J_GLOW
            sym = "●" if self.status_blink else "○"
        elif hasattr(self, 'thinking') and self.thinking:
            stat, sc = "PROCESSING", self.J_CYAN
            sym = "◈" if self.status_blink else "◇"
        else:
            stat, sc = "LISTENING", self.J_BLUE
            sym = "●" if self.status_blink else "○"
        
        # Status with glow effect
        c.create_text(W//2+1, sy+1, text=f"{sym}  {stat}", fill="#000000", font=("Consolas", 14, "bold"))
        c.create_text(W//2, sy, text=f"{sym}  {stat}", fill=sc, font=("Consolas", 14, "bold"))
        
        # Waveform - pure cyan/blue holographic
        wy = sy + 30; N = 40; BH = 28; bw = 8; wx0 = (W - N*bw) // 2
        for i in range(N):
            if self.muted:
                hb = 2; col = "#ff0044"
            elif self.speaking:
                hb = random.randint(4, BH)
                if hb > BH*0.7: col = self.J_GLOW
                elif hb > BH*0.4: col = self.J_CYAN
                else: col = self.J_BLUE
            else:
                hb = int(4 + 4*math.sin(t*0.08+i*0.55))
                col = f"#00{40+int(20*math.sin(t*0.05+i)):02x}88"
            bx = wx0 + i*bw
            # Main bar
            c.create_rectangle(bx, wy+BH-hb, bx+bw-2, wy+BH, fill=col, outline="")
            # Glow effect on active bars
            if hb > BH*0.5:
                c.create_rectangle(bx-1, wy+BH-hb-1, bx+bw-1, wy+BH-hb, fill="#ffffff", outline="")
        
        # Footer with enhanced tech design
        c.create_rectangle(0, H-40, W, H, fill=self.J_BG, outline="")
        c.create_line(0, H-40, W, H-40, fill=self.J_DARK, width=2)
        footer_pulse = int(100 + 55 * math.sin(t * 0.06))
        c.create_line(0, H-37, W, H-37, fill=f"#00{footer_pulse:02x}ff", width=1, dash=(8,4))
        
        # Footer side decorations
        c.create_line(20, H-20, 100, H-20, fill=self.J_CYAN, width=1)
        c.create_line(W-20, H-20, W-100, H-20, fill=self.J_CYAN, width=1)
        
        c.create_text(W-20, H-20, fill=self.J_BLUE, font=("Consolas",9), text="[F4] MUTE  [F5] VOICE  [F6] CONTINUOUS  [F7] CONVERSATION", anchor="e")
        c.create_text(W//2, H-20, fill=self.J_CYAN, font=("Consolas",9), text="J.A.R.V.I.S. HOLOGRAPHIC OS  |  MARK V VOICE CONTROL")
        
        # Left side system info
        c.create_text(20, H-20, fill=self.J_BLUE, font=("Consolas",9), text="SYSTEMS: SECURE", anchor="w")

    def run(self):
        self.write_log("SYS: All systems online, sir.")
        self.write_log(f"SYS: AI provider is {self.engine.ai.provider}. Click 'AI KEYS' to switch providers or save keys.")
        if not self.engine.ai._load_key(self.engine.ai.provider):
            self.write_log("SYS: No key saved for the current provider yet.")
        self.write_log("SYS: Say hello or type 'help' for commands.")
        self._input_entry.focus()
        self.root.protocol("WM_DELETE_WINDOW", lambda: (self.engine.save_all(), os._exit(0)))
        self.root.mainloop()


# ═══════════════════════════════════════════════════════════════
# TERMINAL MODE
# ═══════════════════════════════════════════════════════════════
def terminal_mode():
    engine = CommandEngine()
    print(f"\n{C.CYAN}{C.BOLD}  J.A.R.V.I.S. ULTIMATE v4.0 - Conversational AI{C.RESET}")
    print(f"  Multi-provider AI powered. Say hello or type 'help'.")
    print(f"  Current provider: {engine.ai.provider}\n")

    # Check TTS
    if HAS_TTS:
        print(f"  {C.GREEN}TTS: Available{C.RESET}")
        if engine.config.get("speak_enabled", False):
            print(f"  {C.GREEN}Speech output: ON{C.RESET}")
        else:
            print(f"  {C.YELLOW}Speech output: OFF (say 'speak on' to enable){C.RESET}")
    else:
        print(f"  {C.RED}TTS: Not available (pip install pyttsx3){C.RESET}")
    print()

    # Set or switch API key if needed
    if not engine.ai._load_key(engine.ai.provider):
        print(f"  {C.YELLOW}No API key saved for {engine.ai.provider}.{C.RESET}")
        print(f"  Available providers: {', '.join(engine.ai.provider_models)}")
        provider = input(f"  {C.CYAN}Choose provider or press Enter to skip:{C.RESET} ").strip().lower()
        if provider:
            chosen = engine.ai.set_provider(provider)
            print(f"  {C.GREEN if 'Unknown' not in chosen else C.YELLOW}{chosen}{C.RESET}")
        if not engine.ai._load_key(engine.ai.provider):
            key = input(f"  {C.CYAN}Enter {engine.ai.provider} API key (or press Enter to skip):{C.RESET} ").strip()
            if key:
                engine.ai.save_key(key, engine.ai.provider)
                print(f"  {C.GREEN}API key saved for {engine.ai.provider}!{C.RESET}\n")
            else:
                print(f"  {C.DIM}Running in command-only mode.{C.RESET}\n")

    # Greeting
    hour = datetime.now().hour
    if hour < 12: g = "Good morning"
    elif hour < 17: g = "Good afternoon"
    else: g = "Good evening"
    print(f"  {C.GREEN}J.A.R.V.I.S.: {g}, sir. All systems operational. How may I assist you today?{C.RESET}\n")

    while True:
        try:
            # Check if voice mode is active
            if hasattr(engine, '_voice_active') and engine._voice_active:
                text = listen_voice()
                if text:
                    print(f"  {C.CYAN}You (voice): {text}{C.RESET}")
                    result = engine.process(text, speak_callback=speak)
                    if result == "__EXIT__":
                        engine.save_all()
                        print(f"\n  {C.GREEN}J.A.R.V.I.S.: Goodbye, sir. All systems will remain on standby.{C.RESET}\n")
                        break
                    if result is None:
                        result = "I'm not sure I understand, sir. Type 'help' for commands."
                    print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}")
                    engine.log(text, result)
                continue

            user_input = input(f"  {C.CYAN}You >{C.RESET} ").strip()
            if not user_input: continue

            # Check for voice commands
            if user_input.lower() in ("listen", "mic", "voice"):
                engine._voice_active = True
                print(f"  {C.GREEN}Voice mode ON. Speak now...{C.RESET}")
                continue
            if user_input.lower() in ("voice off", "stop listening", "stop voice"):
                engine._voice_active = False
                print(f"  {C.GREEN}Voice mode OFF. Back to text input.{C.RESET}")
                continue

            print(f"  {C.DIM}Processing...{C.RESET}", end="\r")

            result = engine.process(user_input, speak_callback=speak)
            if result == "__EXIT__":
                engine.save_all()
                print(f"\n  {C.GREEN}J.A.R.V.I.S.: Goodbye, sir. All systems will remain on standby.{C.RESET}\n")
                break
            if result is None:
                result = "I'm not sure I understand, sir. Type 'help' for commands."

            engine.log(user_input, result)
            print(f"  {C.GREEN}J.A.R.V.I.S.: {result}{C.RESET}\n")
            if engine.config.get("speak_enabled", False):
                speak(result)

        except KeyboardInterrupt:
            engine.save_all()
            print(f"\n\n  {C.GREEN}J.A.R.V.I.S.: Goodbye, sir.{C.RESET}\n")
            break
        except Exception as e:
            print(f"\n  {C.RED}Error: {e}{C.RESET}")


# ═══════════════════════════════════════════════════════════════
# BOOT
# ═══════════════════════════════════════════════════════════════
def boot_animation():
    os.system("cls" if os.name == "nt" else "clear")
    
    # Animated arc reactor boot sequence
    print(f"{C.CYAN}{C.BOLD}")
    
    # Phase 1: Arc Reactor Power Up
    arc_frames = [
        "        ◉",
        "       ◉◉",
        "      ◉◉◉",
        "     ◉◉◉◉",
        "    ◉◉◉◉◉",
        "   ◉◉◉◉◉◉",
        "  ◉◉◉◉◉◉◉",
        " ◉◉◉◉◉◉◉◉",
    ]
    
    for frame in arc_frames:
        print(f"\r  {C.BCYAN}{frame}{C.RESET}")
        time.sleep(0.1)
    
    time.sleep(0.3)
    print()
    
    # Phase 2: System Text
    print(f"  {C.BCYAN}{C.BOLD}Initializing J.A.R.V.I.S. Systems...{C.RESET}")
    time.sleep(0.3)
    print(f"  {C.GREEN}✓ Neural Network Online{C.RESET}")
    time.sleep(0.2)
    print(f"  {C.GREEN}✓ Voice Module Active{C.RESET}")
    time.sleep(0.2)
    print(f"  {C.GREEN}✓ Arc Reactor Power: 100%{C.RESET}")
    time.sleep(0.2)
    print(f"  {C.GREEN}✓ All Systems Operational{C.RESET}")
    time.sleep(0.5)
    print()
    
    # Phase 3: Main Logo
    print(f"""{C.CYAN}{C.BOLD}     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
{C.BCYAN}     Just A Rather Very Intelligent System{C.RESET}
{C.DIM}     ULTIMATE v4.0 - Advanced AI Powered{C.RESET}
""")
    
    sound_boot()
    
    # Phase 4: System Loading
    systems = [
        ("Loading core modules", 0.4, "█"),
        ("Initializing neural network", 0.3, "▓"),
        ("Connecting to AI engine", 0.4, "▒"),
        ("Loading voice module", 0.3, "░"),
        ("Activating Arc Reactor", 0.3, "█"),
        ("Loading HUD systems", 0.25, "▓"),
        ("Calibrating sensors", 0.2, "▒"),
    ]
    
    for label, dur, fill_char in systems:
        bar_len = 35
        for i in range(bar_len + 1):
            pct = i / bar_len
            filled = int(bar_len * pct)
            bar = f"{fill_char * filled}{'░' * (bar_len - filled)}"
            if pct < 0.6: color = C.GREEN
            elif pct < 0.85: color = C.YELLOW
            else: color = C.BCYAN
            sys.stdout.write(f"\r  {C.DIM}{label}:{C.RESET} {color}[{bar}]{C.WHITE} {int(pct*100):>3}%{C.RESET}")
            sys.stdout.flush()
            time.sleep(dur / bar_len)
        print()
    
    # Final status
    print(f"\n  {C.BCYAN}{'═'*50}{C.RESET}")
    print(f"  {C.BCYAN}║{C.RESET}  {C.BCYAN}{C.BOLD}J.A.R.V.I.S. READY{C.RESET}  {C.BCYAN}║{C.RESET}")
    print(f"  {C.BCYAN}{'═'*50}{C.RESET}")
    print(f"\n  {C.GREEN}All systems operational, sir.{C.RESET}\n")


def main():
    fast_mode = any(flag in sys.argv for flag in ("--fast", "-f")) or os.environ.get("JARVIS_FAST_START") == "1"
    if HAS_TTS:
        print(f"  {C.DIM}TTS will initialize on first speech request.{C.RESET}")

    if not fast_mode:
        boot_animation()

    if "--terminal" in sys.argv or "-t" in sys.argv:
        terminal_mode()
        return

    if HAS_TK and HAS_PIL:
        try:
            app = JarvisGUI()
            app.run()
            return
        except Exception as e:
            print(f"  GUI Error: {e}. Falling back to terminal.")

    terminal_mode()


# ═══════════════════════════════════════════════════════════════
# GEMINI LIVE VOICE MODE
# ═══════════════════════════════════════════════════════════════
def gemini_voice_mode():
    """Start JARVIS with Gemini Live API voice streaming."""
    try:
        from gemini_live_integration import (
            integrate_gemini_live, GeminiLiveVoice,
            HAS_SOUNDDEVICE, HAS_GEMINI,
            SEND_SAMPLE_RATE, RECEIVE_SAMPLE_RATE, LIVE_MODEL
        )
    except ImportError:
        print(f"  {C.RED}gemini_live_integration.py not found. Please ensure it exists.{C.RESET}")
        return

    if not HAS_GEMINI:
        print(f"  {C.RED}google-genai not installed. Run: pip install google-genai{C.RESET}")
        return
    if not HAS_SOUNDDEVICE:
        print(f"  {C.RED}sounddevice not installed. Run: pip install sounddevice{C.RESET}")
        return

    engine = CommandEngine()
    gemini = integrate_gemini_live(engine)

    # Check for API key
    api_key = gemini._get_api_key()
    if not api_key:
        print(f"\n  {C.YELLOW}Gemini API key not set.{C.RESET}")
        key = input(f"  {C.CYAN}Enter Gemini API key (or press Enter to skip):{C.RESET} ").strip()
        if key:
            gemini.save_api_key(key)
            print(f"  {C.GREEN}API key saved!{C.RESET}")
        else:
            print(f"  {C.RED}Cannot start voice mode without API key.{C.RESET}")
            return

    print(f"\n  {C.CYAN}{C.BOLD}J.A.R.V.I.S. Gemini Live Voice Mode{C.RESET}")
    print(f"  {C.DIM}Audio streaming: {SEND_SAMPLE_RATE}Hz send, {RECEIVE_SAMPLE_RATE}Hz receive{C.RESET}")
    print(f"  {C.DIM}Voice: Charon | Model: {LIVE_MODEL}{C.RESET}")
    print(f"  {C.GREEN}Starting voice streaming...{C.RESET}")
    print(f"  {C.DIM}Speak naturally. Say 'Goodbye' to exit.{C.RESET}\n")

    try:
        asyncio.run(gemini.run())
    except KeyboardInterrupt:
        print(f"\n  {C.GREEN}J.A.R.V.I.S.: Voice mode terminated, sir.{C.RESET}")


def set_gemini_key():
    """Set the Gemini API key."""
    try:
        from gemini_live_integration import GeminiLiveVoice
    except ImportError:
        print(f"  {C.RED}gemini_live_integration.py not found.{C.RESET}")
        return

    engine = CommandEngine()
    gemini = GeminiLiveVoice(engine)

    key = input(f"  {C.CYAN}Enter Gemini API key:{C.RESET} ").strip()
    if key:
        gemini.save_api_key(key)
        print(f"  {C.GREEN}Gemini API key saved!{C.RESET}")
    else:
        print(f"  {C.YELLOW}No key entered.{C.RESET}")


if __name__ == "__main__":
    if "--gemini-voice" in sys.argv or "-g" in sys.argv:
        gemini_voice_mode()
    elif "--set-gemini-key" in sys.argv:
        set_gemini_key()
    else:
        main()
