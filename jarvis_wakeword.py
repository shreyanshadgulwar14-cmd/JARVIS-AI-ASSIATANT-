"""
JARVIS Wake Word Detector
Continuously listens for "Hey JARVIS" or "Jarvis" wake word
Activates the main assistant when detected
"""

import sys
import time
import threading
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

try:
    import speech_recognition as sr
    HAS_SPEECH = True
except ImportError:
    HAS_SPEECH = False
    print("Warning: speech_recognition not installed")

try:
    import pyaudio
    HAS_PYAUDIO = True
except ImportError:
    HAS_PYAUDIO = False
    print("Warning: pyaudio not installed")


class WakeWordDetector:
    """
    Continuously listens for wake word "Hey JARVIS" or "Jarvis"
    Triggers callback when detected
    """
    
    # Wake word variations
    WAKE_WORDS = [
        "hey jarvis",
        "jarvis",
        "hey jarvis.",
        "jarvis.",
        "hey nova",
        "nova",
        "hey nova.",
        "nova.",
    ]
    
    def __init__(self, callback=None, sensitivity=0.5):
        """
        Initialize wake word detector
        
        Args:
            callback: Function to call when wake word detected
            sensitivity: Recognition sensitivity (0.0-1.0)
        """
        self.callback = callback
        self.sensitivity = sensitivity
        self.is_listening = False
        self.is_running = False
        self.listener_thread = None
        self.recognizer = None
        self.microphone = None
        
        if HAS_SPEECH:
            self.recognizer = sr.Recognizer()
            self.recognizer.energy_threshold = 4000  # Adjust for ambient noise
            self.recognizer.dynamic_energy_threshold = True
            self.microphone = sr.Microphone()
    
    def start(self):
        """Start wake word detection in background thread"""
        if self.is_running:
            print("[WakeWord] Already running")
            return False
        
        if not HAS_SPEECH:
            print("[WakeWord] speech_recognition not available")
            return False
        
        self.is_running = True
        self.is_listening = True
        self.listener_thread = threading.Thread(target=self._listen_loop, daemon=True)
        self.listener_thread.start()
        
        print("[WakeWord] Wake word detector started")
        print("[WakeWord] Say 'Hey JARVIS' to activate")
        return True
    
    def stop(self):
        """Stop wake word detection"""
        self.is_running = False
        self.is_listening = False
        if self.listener_thread:
            self.listener_thread.join(timeout=2)
        print("[WakeWord] Wake word detector stopped")
    
    def _listen_loop(self):
        """Main listening loop (runs in background thread)"""
        print("[WakeWord] Listening loop started...")
        
        with self.microphone as source:
            # Calibrate for ambient noise
            print("[WakeWord] Calibrating for ambient noise... (2 seconds)")
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
            print(f"[WakeWord] Energy threshold: {self.recognizer.energy_threshold}")
        
        while self.is_running:
            try:
                if not self.is_listening:
                    time.sleep(0.5)
                    continue
                
                # Listen for audio
                with self.microphone as source:
                    # Short timeout to allow stopping
                    audio = self.recognizer.listen(source, timeout=1, phrase_time_limit=5)
                
                # Try to recognize speech
                try:
                    text = self.recognizer.recognize_google(audio).lower()
                    print(f"[WakeWord] Heard: '{text}'")
                    
                    # Check for wake word
                    if self._is_wake_word(text):
                        print(f"[WakeWord] WAKE WORD DETECTED: '{text}'")
                        self._on_wake_word_detected(text)
                        
                        # Pause briefly to avoid double-triggering
                        time.sleep(2)
                        
                except sr.UnknownValueError:
                    # Speech was unintelligible
                    pass
                except sr.RequestError as e:
                    print(f"[WakeWord] API error: {e}")
                    time.sleep(5)  # Wait before retrying
                    
            except sr.WaitTimeoutError:
                # Timeout, continue listening
                pass
            except Exception as e:
                print(f"[WakeWord] Error: {e}")
                time.sleep(1)
    
    def _is_wake_word(self, text):
        """Check if text contains wake word"""
        text = text.strip().lower()
        
        for wake_word in self.WAKE_WORDS:
            if wake_word in text:
                return True
        
        return False
    
    def _on_wake_word_detected(self, text):
        """Handle wake word detection"""
        print(f"[WakeWord] Triggering callback...")
        
        if self.callback:
            try:
                self.callback(text)
            except Exception as e:
                print(f"[WakeWord] Callback error: {e}")
    
    def pause(self):
        """Pause listening (e.g., while JARVIS is speaking)"""
        self.is_listening = False
        print("[WakeWord] Paused")
    
    def resume(self):
        """Resume listening"""
        self.is_listening = True
        print("[WakeWord] Resumed")


class WakeWordStatus:
    """Simple status tracker for wake word detector"""
    
    def __init__(self):
        self.active = False
        self.last_triggered = None
        self.trigger_count = 0
    
    def on_trigger(self, text):
        """Record wake word trigger"""
        self.active = True
        self.last_triggered = datetime.now()
        self.trigger_count += 1
        print(f"[Status] Wake word triggered: {text}")
        print(f"[Status] Total triggers: {self.trigger_count}")
    
    def reset(self):
        """Reset active status"""
        self.active = False
    
    def get_status(self):
        """Get status summary"""
        return {
            "active": self.active,
            "last_triggered": self.last_triggered,
            "trigger_count": self.trigger_count
        }


# Test/Demo mode
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS Wake Word Detector - Test Mode")
    print("=" * 60)
    
    if not HAS_SPEECH:
        print("\nError: speech_recognition not installed")
        print("Install with: pip install SpeechRecognition")
        sys.exit(1)
    
    if not HAS_PYAUDIO:
        print("\nError: pyaudio not installed")
        print("Install with: pip install pyaudio")
        sys.exit(1)
    
    status = WakeWordStatus()
    
    def on_wake(text):
        """Callback when wake word detected"""
        status.on_trigger(text)
        print("\n" + "=" * 60)
        print("JARVIS ACTIVATED!")
        print(f"Wake word: {text}")
        print("=" * 60 + "\n")
    
    detector = WakeWordDetector(callback=on_wake)
    
    print("\nStarting wake word detector...")
    print("Say 'Hey JARVIS' or 'Jarvis' to test")
    print("Press Ctrl+C to stop\n")
    
    try:
        detector.start()
        
        # Keep running
        while True:
            time.sleep(1)
            if status.trigger_count > 0:
                print(f"  Triggers: {status.trigger_count}")
                
    except KeyboardInterrupt:
        print("\n\nStopping...")
        detector.stop()
        print("Done!")
