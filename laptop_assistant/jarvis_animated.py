"""
J.A.R.V.I.S. - Animated Terminal UI
Rotating display, voice commands, speaking/listening animations
"""

import os, sys, subprocess, webbrowser, ctypes, time, json, re, math
import hashlib, secrets, string, shutil, threading, platform, random
import struct, socket, itertools
from pathlib import Path
from datetime import datetime, timedelta
from difflib import get_close_matches

if sys.platform == "win32":
    try:
        os.system("chcp 65001 >nul 2>&1")
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stdin.reconfigure(encoding='utf-8', errors='replace')
    except: pass

try: import psutil; HAS_PSUTIL = True
except: HAS_PSUTIL = False
try: import pyautogui; HAS_PYAUTOGUI = True
except: HAS_PYAUTOGUI = False
try: import speech_recognition as sr; HAS_SPEECH = True
except: HAS_SPEECH = False
try: import pyttsx3; HAS_TTS = True
except: HAS_TTS = False

_tts_engine = None

# ═══════════════════════════════════════════════════════════════
# TERMINAL CONTROL
# ═══════════════════════════════════════════════════════════════
class Term:
    CYAN    = "\033[36m"
    BCYAN   = "\033[96m"
    GREEN   = "\033[32m"
    BGREEN  = "\033[92m"
    YELLOW  = "\033[33m"
    BYELLOW = "\033[93m"
    RED     = "\033[31m"
    BRED    = "\033[91m"
    BLUE    = "\033[34m"
    BBLUE   = "\033[94m"
    MAGENTA = "\033[35m"
    BMAGENTA= "\033[95m"
    WHITE   = "\033[37m"
    BWHITE  = "\033[97m"
    DIM     = "\033[2m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"
    CLEAR   = "\033[2J\033[H"
    HIDE_CURSOR = "\033[?25l"
    SHOW_CURSOR = "\033[?25h"

    @staticmethod
    def move(row, col):
        sys.stdout.write(f"\033[{row};{col}H")

    @staticmethod
    def clear_line():
        sys.stdout.write("\033[2K")

    @staticmethod
    def flush():
        sys.stdout.flush()

# ═══════════════════════════════════════════════════════════════
# ANIMATION ENGINE
# ═══════════════════════════════════════════════════════════════
class Animator:
    def __init__(self):
        self.running = False
        self.thread = None
        self.mode = "idle"

    def start(self, mode="idle"):
        self.mode = mode
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._animate, daemon=True)
            self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=0.5)

    def set_mode(self, mode):
        self.mode = mode

    def _animate(self):
        frames = {
            "idle": [
                f"  {Term.CYAN}{Term.BOLD}        ╔══════════════════════════╗{Term.RESET}",
                f"  {Term.CYAN}{Term.BOLD}        ║   {Term.BCYAN}J.A.R.V.I.S.{Term.CYAN}   ║{Term.RESET}",
                f"  {Term.CYAN}{Term.BOLD}        ╚══════════════════════════╝{Term.RESET}",
            ],
            "thinking": [
                f"  {Term.YELLOW}{Term.BOLD}  [ .       ]{Term.RESET}  Processing...",
                f"  {Term.YELLOW}{Term.BOLD}  [   .     ]{Term.RESET}  Processing...",
                f"  {Term.YELLOW}{Term.BOLD}  [     .   ]{Term.RESET}  Processing...",
                f"  {Term.YELLOW}{Term.BOLD}  [       . ]{Term.RESET}  Processing...",
                f"  {Term.YELLOW}{Term.BOLD}  [     .   ]{Term.RESET}  Processing...",
                f"  {Term.YELLOW}{Term.BOLD}  [   .     ]{Term.RESET}  Processing...",
            ],
            "speaking": [
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▂▃▄▅▆▇█{Term.YELLOW}▇▆▅▄▃▂{Term.CYAN}▃▄▅▆▇█▇▆▅▄▃{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▃▄▅▆▇█▇▆▅▄▃{Term.YELLOW}▂▃▄▅▆▇█▇▆▅▄{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▄▅▆▇█▇▆▅▄▃▂{Term.YELLOW}▃▄▅▆▇█▇▆▅▄{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▅▆▇█▇▆▅▄▃▂▃{Term.YELLOW}▄▅▆▇█▇▆▅▄▃{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▆▇█▇▆▅▄▃▂▃▄{Term.YELLOW}▅▆▇█▇▆▅▄▃▂{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▇█▇▆▅▄▃▂▃▄▅{Term.YELLOW}▆▇█▇▆▅▄▃▂▃{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}█▇▆▅▄▃▂▃▄▅▆{Term.YELLOW}▇█▇▆▅▄▃▂▃▄{Term.RESET}  Speaking...",
                f"  {Term.BCYAN}  ♪ {Term.GREEN}▇▆▅▄▃▂▃▄▅▆▇{Term.YELLOW}█▇▆▅▄▃▂▃▄▅{Term.RESET}  Speaking...",
            ],
            "listening": [
                f"  {Term.GREEN}{Term.BOLD}  ( ( ( {Term.BGREEN}●{Term.GREEN} ) ) ){Term.RESET}  Listening...",
                f"  {Term.GREEN}{Term.BOLD}  ( ( (   {Term.BGREEN}●{Term.GREEN}   ) ) ){Term.RESET}  Listening...",
                f"  {Term.GREEN}{Term.BOLD}  ( ( (     {Term.BGREEN}●{Term.GREEN}     ) ) ){Term.RESET}  Listening...",
                f"  {Term.GREEN}{Term.BOLD}  ( ( (   {Term.BGREEN}●{Term.GREEN}   ) ) ){Term.RESET}  Listening...",
            ],
            "online": [
                f"  {Term.GREEN}{Term.BOLD}  ● SYSTEMS ONLINE{Term.RESET}",
                f"  {Term.BGREEN}{Term.BOLD}  ● SYSTEMS ONLINE{Term.RESET}",
                f"  {Term.GREEN}{Term.BOLD}  ● SYSTEMS ONLINE{Term.RESET}",
                f"  {Term.DIM}{Term.GREEN}  ○ SYSTEMS ONLINE{Term.RESET}",
            ],
            "wave": [
                f"  {Term.CYAN}        .       *       .{Term.RESET}",
                f"  {Term.CYAN}      .   *   .   .   *{Term.RESET}",
                f"  {Term.CYAN}    *   .   *   .   *   .{Term.RESET}",
                f"  {Term.CYAN}  .   *   .   *   .   *{Term.RESET}",
                f"  {Term.CYAN}*   .   *   .   *   .   *{Term.RESET}",
                f"  {Term.CYAN}  .   *   .   *   .   *{Term.RESET}",
                f"  {Term.CYAN}    *   .   *   .   *   .{Term.RESET}",
                f"  {Term.CYAN}      .   *   .   .   *{Term.RESET}",
            ],
            "scanning": [
                f"  {Term.BCYAN}  ▓▓▓░░░░░░░░░░░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░▓▓▓░░░░░░░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░▓▓▓░░░░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░▓▓▓░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░▓▓▓░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░░░▓▓▓░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░░░░░▓▓▓░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░░░░░░░▓▓▓{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░░░░░▓▓▓░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░░░▓▓▓░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░░░░▓▓▓░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░░░░▓▓▓░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░░░░▓▓▓░░░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░░░░▓▓▓░░░░░░░░░░░░░░░{Term.RESET}",
                f"  {Term.BCYAN}  ░▓▓▓░░░░░░░░░░░░░░░░░░{Term.RESET}",
            ],
            "pulse": [
                f"  {Term.RED}     ◉{Term.RESET}",
                f"  {Term.RED}    ◉◉{Term.RESET}",
                f"  {Term.RED}   ◉◉◉{Term.RESET}",
                f"  {Term.RED}  ◉◉◉◉{Term.RESET}",
                f"  {Term.RED} ◉◉◉◉◉{Term.RESET}",
                f"  {Term.RED}◉◉◉◉◉◉{Term.RESET}",
                f"  {Term.RED} ◉◉◉◉◉{Term.RESET}",
                f"  {Term.RED}  ◉◉◉◉{Term.RESET}",
                f"  {Term.RED}   ◉◉◉{Term.RESET}",
                f"  {Term.RED}    ◉◉{Term.RESET}",
                f"  {Term.RED}     ◉{Term.RESET}",
            ],
            "spiral": [
                f"  {Term.MAGENTA}       *{Term.RESET}",
                f"  {Term.BMAGENTA}      * *{Term.RESET}",
                f"  {Term.MAGENTA}     *   *{Term.RESET}",
                f"  {Term.BMAGENTA}    *     *{Term.RESET}",
                f"  {Term.MAGENTA}   *       *{Term.RESET}",
                f"  {Term.BMAGENTA}  *    *    *{Term.RESET}",
                f"  {Term.MAGENTA} *   *   *   *{Term.RESET}",
                f"  {Term.BMAGENTA}*  *  *  *  *  *{Term.RESET}",
            ],
        }

        idx = 0
        while self.running:
            frame_list = frames.get(self.mode, frames["idle"])
            frame = frame_list[idx % len(frame_list)]
            Term.move(1, 1)
            Term.clear_line()
            sys.stdout.write(f"\r{frame}")
            Term.flush()
            idx += 1
            speed = {"speaking": 0.08, "listening": 0.2, "thinking": 0.15,
                     "scanning": 0.06, "wave": 0.1, "pulse": 0.1, "spiral": 0.12}.get(self.mode, 0.3)
            time.sleep(speed)

# ═══════════════════════════════════════════════════════════════
# ASCII ART FRAMES
# ═══════════════════════════════════════════════════════════════
JARVIS_LOGO = f"""
{Term.CYAN}{Term.BOLD}
         ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
         ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
         ██║███████║██████╔╝██║   ██║██║███████╗
    ██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
    ╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
     ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
{Term.BCYAN}        Just A Rather Very Intelligent System{Term.RESET}
"""

RING_FRAMES = [
    f"""{Term.CYAN}
              ╭──────────────╮
           ╭──┤   {Term.BCYAN}{Term.BOLD}J.A.R.V.I.S.{Term.CYAN}   ├──╮
          │   ╰──────────────╯   │
          │    {Term.GREEN}●{Term.CYAN} ONLINE          │
          │    {Term.DIM}v2.0             │{Term.CYAN}
           ╰──────────────────────╯{Term.RESET}""",

    f"""{Term.BCYAN}
              ╭──────────────╮
           ╭──┤   {Term.CYAN}{Term.BOLD}J.A.R.V.I.S.{Term.BCYAN}   ├──╮
          │   ╰──────────────╯   │
          │    {Term.GREEN}●{Term.BCYAN} ONLINE          │
          │    {Term.DIM}v2.0             │{Term.BCYAN}
           ╰──────────────────────╯{Term.RESET}""",

    f"""{Term.GREEN}
              ╭──────────────╮
           ╭──┤   {Term.BGREEN}{Term.BOLD}J.A.R.V.I.S.{Term.GREEN}   ├──╮
          │   ╰──────────────╯   │
          │    {Term.GREEN}●{Term.GREEN} ONLINE          │
          │    {Term.DIM}v2.0             │{Term.GREEN}
           ╰──────────────────────╯{Term.RESET}""",

    f"""{Term.BCYAN}
              ╭──────────────╮
           ╭──┤   {Term.BCYAN}{Term.BOLD}J.A.R.V.I.S.{Term.BCYAN}   ├──╮
          │   ╰──────────────╯   │
          │    {Term.GREEN}●{Term.BCYAN} ONLINE          │
          │    {Term.DIM}v2.0             │{Term.BCYAN}
           ╰──────────────────────╯{Term.RESET}""",
]

# ═══════════════════════════════════════════════════════════════
# SOUND EFFECTS
# ═══════════════════════════════════════════════════════════════
def beep(freq=800, dur=100):
    try:
        import winsound
        winsound.Beep(freq, dur)
    except: pass

def sound_ok():
    beep(1200, 60); time.sleep(0.03); beep(1600, 60)

def sound_err():
    beep(400, 120)

def sound_notify():
    beep(1000, 80); time.sleep(0.08); beep(1200, 80); time.sleep(0.08); beep(1500, 120)

def sound_boot():
    for f in [400, 600, 800, 1000, 1200, 1400, 1600]:
        beep(f, 60); time.sleep(0.02)

# ═══════════════════════════════════════════════════════════════
# SPEECH ENGINE
# ═══════════════════════════════════════════════════════════════
def speak(text, animator=None):
    if animator:
        animator.set_mode("speaking")
        time.sleep(0.3)
    def _speak_thread():
        engine = None
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'male' in voice.name.lower() or 'david' in voice.name.lower() or 'guy' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            engine.setProperty('rate', 175)
            engine.setProperty('volume', 0.9)
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
        finally:
            try:
                if engine:
                    engine.stop()
                    del engine
            except Exception:
                pass
    thread = threading.Thread(target=_speak_thread, daemon=True)
    thread.start()
    if animator:
        time.sleep(1.5)
        animator.set_mode("idle")
        time.sleep(0.2)

def listen_voice(animator=None):
    if not HAS_SPEECH:
        print(f"\n  {Term.RED}SpeechRecognition not installed{Term.RESET}")
        return None
    recognizer = sr.Recognizer()
    if animator:
        animator.set_mode("listening")
    with sr.Microphone() as source:
        print(f"\n  {Term.GREEN}Listening... (speak now){Term.RESET}")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
            if animator:
                animator.set_mode("thinking")
            text = recognizer.recognize_google(audio)
            print(f"  {Term.BCYAN}You said: {text}{Term.RESET}")
            return text.lower()
        except:
            if animator:
                animator.set_mode("idle")
            return None

# ═══════════════════════════════════════════════════════════════
# PROGRESS & STATUS ANIMATIONS
# ═══════════════════════════════════════════════════════════════
def boot_animation():
    print(Term.CLEAR)
    print(Term.HIDE_CURSOR)
    sys.stdout.write(Term.CLEAR)
    Term.flush()

    # Logo
    print(JARVIS_LOGO)
    sound_boot()
    time.sleep(0.5)

    # Rotating ring
    for i in range(4):
        print(f"\r{RING_FRAMES[i % len(RING_FRAMES)]}", end="")
        Term.flush()
        time.sleep(0.3)

    print()

    # Loading bars
    bars = [
        ("Initializing neural network", 0.7),
        ("Loading combat protocols", 0.5),
        ("Calibrating HUD systems", 0.4),
        ("Connecting to Stark servers", 0.6),
        ("Loading voice module", 0.3),
        ("Syncing databases", 0.4),
        ("Activating Arc Reactor", 0.5),
    ]

    for label, dur in bars:
        bar_len = 30
        for i in range(bar_len + 1):
            pct = i / bar_len
            filled = int(bar_len * pct)
            bar = f"{'█' * filled}{'░' * (bar_len - filled)}"
            color = Term.GREEN if pct < 0.6 else Term.YELLOW if pct < 0.85 else Term.BCYAN
            sys.stdout.write(f"\r  {Term.DIM}{label}:{Term.RESET} {color}[{bar}]{Term.WHITE} {int(pct*100):>3}%{Term.RESET}")
            Term.flush()
            time.sleep(dur / bar_len)
        print()

    print()
    print(f"  {Term.GREEN}{Term.BOLD}  ✓ All systems operational{Term.RESET}")
    print(f"  {Term.BCYAN}  ✓ Ready to assist, sir{Term.RESET}")
    print(f"  {Term.DIM}  ✓ Type 'help' for commands{Term.RESET}")
    print()
    time.sleep(0.5)

def progress_spinner(label="Processing", duration=2):
    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    for _ in range(int(duration * 10)):
        for s in spinner:
            sys.stdout.write(f"\r  {Term.CYAN}{s} {label}...{Term.RESET}")
            Term.flush()
            time.sleep(0.1)

def progress_bar(label, pct, width=30):
    filled = int(width * pct / 100)
    bar = f"{'█'*filled}{'░'*(width-filled)}"
    color = Term.GREEN if pct < 60 else Term.YELLOW if pct < 85 else Term.RED
    sys.stdout.write(f"\r  {Term.WHITE}{label:<12} {color}[{bar}] {Term.WHITE}{pct:>5.1f}%{Term.RESET}")
    Term.flush()

def print_status_bar(jarvis):
    elapsed = (datetime.now() - jarvis.startTime).seconds
    h, r = divmod(elapsed, 3600)
    m, s = divmod(r, 60)
    cpu = psutil.cpu_percent() if HAS_PSUTIL else 0
    mem = psutil.virtual_memory().percent if HAS_PSUTIL else 0
    bat = ""
    if HAS_PSUTIL:
        b = psutil.sensors_battery()
        if b: bat = f" BAT:{b.percent}%"
    line = f"  {Term.DIM}{'─'*56}{Term.RESET}"
    info = f"  {Term.CYAN}J.A.R.V.I.S.{Term.RESET} {Term.DIM}|{Term.RESET} CPU:{cpu:.0f}% RAM:{mem:.0f}%{bat} {Term.DIM}|{Term.RESET} Up:{h:02d}:{m:02d}:{s:02d} {Term.DIM}|{Term.RESET} {Term.GREEN}● ONLINE{Term.RESET}"
    sys.stdout.write(f"\r{line}\n{info}\r")
    Term.flush()

# ═══════════════════════════════════════════════════════════════
# DATA FILES
# ═══════════════════════════════════════════════════════════════
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

def load_json(path, default):
    try:
        if path.exists():
            with open(path, "r") as f: return json.load(f)
    except: pass
    return default

def save_json(path, data):
    with open(path, "w") as f: json.dump(data, f, indent=2)

# ═══════════════════════════════════════════════════════════════
# JARVIS AI CLASS
# ═══════════════════════════════════════════════════════════════
class JarvisAI:
    def __init__(self):
        self.startTime = datetime.now()
        self.config = load_json(DATA_DIR/"config.json", self._defaults())
        self.history = load_json(DATA_DIR/"history.json", [])
        self.notes = load_json(DATA_DIR/"notes.json", {})
        self.todo = load_json(DATA_DIR/"todo.json", [])
        self.voice_mode = self.config.get("voice_enabled", False)
        self.speak_mode = self.config.get("speak_enabled", False)
        self.animator = Animator()
        if HAS_TTS and self.speak_mode:
            global _tts_engine
            try: _tts_engine = pyttsx3.init()
            except: pass

    def _defaults(self):
        return {
            "voice_enabled": False, "speak_enabled": False,
            "default_browser": "chrome", "search_engine": "google",
            "browsers": {"chrome":"chrome","firefox":"firefox","edge":"msedge","opera":"opera","brave":"brave"},
            "app_paths": {
                "notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe",
                "cmd":"cmd.exe","terminal":"wt.exe","explorer":"explorer.exe",
                "task manager":"taskmgr.exe","word":"WINWORD.EXE","excel":"EXCEL.EXE",
                "teams":"Teams.exe","discord":"Discord.exe","spotify":"Spotify.exe",
                "vlc":"vlc.exe","zoom":"Zoom.exe","vscode":"code.exe","steam":"steam.exe",
                "obs":"obs64.exe","photos":"ms-photos:","store":"ms-windows-store:",
            }
        }

    def save_all(self):
        save_json(DATA_DIR/"config.json", self.config)
        save_json(DATA_DIR/"history.json", self.history[-500:])
        save_json(DATA_DIR/"notes.json", self.notes)
        save_json(DATA_DIR/"todo.json", self.todo)

    def log(self, cmd, result):
        self.history.append({"time":datetime.now().strftime("%H:%M:%S"),"command":cmd,"result":str(result)[:100]})

    # ─── COMMAND PARSER ────────────────────────────────────
    def parse(self, cmd):
        cmd = cmd.strip().lower()
        if not cmd: return None

        # Exit
        if cmd in ("quit","exit","q","bye","goodbye"):
            self.save_all()
            print(f"\n  {Term.CYAN}Shutting down J.A.R.V.I.S...{Term.RESET}")
            self.animator.stop()
            print(f"  {Term.GREEN}All systems secured. Goodbye, sir.{Term.RESET}")
            print(Term.SHOW_CURSOR)
            sys.exit(0)

        # Voice toggles
        if cmd in ("voice on","enable voice"):
            self.voice_mode=True; self.config["voice_enabled"]=True
            save_json(DATA_DIR/"config.json",self.config); return "Voice ON"
        if cmd in ("voice off","disable voice"):
            self.voice_mode=False; self.config["voice_enabled"]=False
            save_json(DATA_DIR/"config.json",self.config); return "Voice OFF"
        if cmd in ("speak on","tts on","enable speech"):
            self.speak_mode=True; self.config["speak_enabled"]=True
            global _tts_engine
            if not _tts_engine and HAS_TTS:
                try: _tts_engine=pyttsx3.init()
                except: pass
            save_json(DATA_DIR/"config.json",self.config); return "Speech ON"
        if cmd in ("speak off","tts off","disable speech"):
            self.speak_mode=False; self.config["speak_enabled"]=False
            save_json(DATA_DIR/"config.json",self.config); return "Speech OFF"
        if cmd in ("listen","mic","voice command"):
            text = listen_voice(self.animator)
            return self.process(text) if text else "Could not understand"

        # Animation modes
        if cmd in ("animate wave","waves","particles"):
            self.animator.set_mode("wave"); time.sleep(2); self.animator.set_mode("idle")
            return "Wave animation complete"
        if cmd in ("animate spiral","spiral"):
            self.animator.set_mode("spiral"); time.sleep(2); self.animator.set_mode("idle")
            return "Spiral complete"
        if cmd in ("animate pulse","pulse"):
            self.animator.set_mode("pulse"); time.sleep(2); self.animator.set_mode("idle")
            return "Pulse complete"
        if cmd in ("animate scan","scan","scanning"):
            self.animator.set_mode("scanning"); time.sleep(2); self.animator.set_mode("idle")
            return "Scan complete"

        # System
        if cmd in ("dashboard","monitor","stats"):
            return self.dashboard()
        if cmd in ("sysinfo","system","info","status"):
            return self.sys_info()
        if cmd in ("processes","ps","running"):
            return self.list_procs()
        if cmd in ("battery","power"):
            if HAS_PSUTIL:
                b=psutil.sensors_battery()
                if b: return f"Battery: {b.percent}% ({'Charging' if b.power_plugged else 'Discharging'})"
            return "No battery info"
        if cmd in ("screenshot","ss"):
            if not HAS_PYAUTOGUI: return "pip install pyautogui"
            fn=f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            pyautogui.screenshot(fn); return f"Saved: {fn}"
        if cmd in ("ip","my ip"):
            try: return f"IP: {__import__('urllib.request',fromlist=['urlopen']).urlopen('https://api.ipify.org').read().decode()}"
            except: return "Could not get IP"
        if cmd in ("time","clock"): return datetime.now().strftime("%H:%M:%S")
        if cmd in ("date","today"): return datetime.now().strftime("%A, %B %d, %Y")
        if cmd in ("uptime",):
            if HAS_PSUTIL: return f"Up: {str(datetime.now()-datetime.fromtimestamp(psutil.boot_time())).split('.')[0]}"
            return "Unknown"
        if cmd in ("disk","drives"):
            if not HAS_PSUTIL: return "pip install psutil"
            lines=[]
            for p in psutil.disk_partitions():
                try: u=psutil.disk_usage(p.mountpoint); lines.append(f"{p.mountpoint} {u.total//(1024**3)}GB total {u.free//(1024**3)}GB free")
                except: pass
            return "\n".join(lines) if lines else "No disks"
        if cmd in ("network","ipconfig"):
            if not HAS_PSUTIL: return "pip install psutil"
            lines=[]
            for n,addrs in psutil.net_if_addrs().items():
                for a in addrs:
                    if a.family.name=="AF_INET": lines.append(f"{n}: {a.address}")
            return "\n".join(lines) if lines else "No network"
        if cmd in ("clean temp",): 
            count=0
            for f in [Path(os.environ.get("TEMP","")),Path(os.environ.get("LOCALAPPDATA",""))/"Temp"]:
                if f.exists():
                    for i in f.iterdir():
                        try:
                            if i.is_file(): i.unlink(); count+=1
                            elif i.is_dir(): shutil.rmtree(i,ignore_errors=True); count+=1
                        except: pass
            return f"Cleaned {count} files"
        if cmd in ("apps","programs"):
            results=[]
            start=Path(os.environ.get("APPDATA",""))/r"Microsoft\Windows\Start Menu\Programs"
            if start.exists():
                for f in start.rglob("*.lnk"): results.append(f.stem)
            return "\n".join(results[:30]) if results else "No apps"

        # Power
        if cmd in ("shutdown","shut down"): os.system("shutdown /s /t 0"); return "Shutting down..."
        if cmd in ("restart","reboot"): os.system("shutdown /r /t 0"); return "Restarting..."
        if cmd in ("sleep",): os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0"); return "Sleeping..."
        if cmd in ("hibernate",): os.system("rundll32.exe powrprof.dll,SetSuspendState 1,0,0"); return "Hibernating..."
        if cmd in ("lock",): ctypes.windll.user32.LockWorkStation(); return "Locked"
        if cmd in ("cancel",): os.system("shutdown /a"); return "Cancelled"

        # WiFi/BT
        if cmd in ("wifi on",): os.system("netsh interface set interface Wi-Fi enable"); return "WiFi ON"
        if cmd in ("wifi off",): os.system("netsh interface set interface Wi-Fi disable"); return "WiFi OFF"
        if cmd in ("bluetooth on",): os.system("powershell Start-Service bthserv"); return "BT ON"
        if cmd in ("bluetooth off",): os.system("powershell Stop-Service bthserv -Force"); return "BT OFF"

        # Volume/Brightness
        m=re.match(r"(?:set )?volume (\d+)",cmd)
        if m: return f"Volume: {m.group(1)}%"
        m=re.match(r"(?:set )?brightness (\d+)",cmd)
        if m: return f"Brightness: {m.group(1)}%"

        # Timer
        m=re.match(r"timer (\d+) (\w+)(?:\s+(.+))?",cmd)
        if m:
            val,unit,label=int(m.group(1)),m.group(2),m.group(3) or "Timer"
            secs={"sec":val,"s":val,"min":val*60,"m":val*60,"hour":val*3600,"h":val*3600}.get(unit,val)
            def _ring():
                print(f"\n  {Term.RED}{Term.BOLD}*** {label} finished! ***{Term.RESET}")
                sound_notify()
            t=threading.Timer(secs,_ring); t.daemon=True; t.start()
            h,r=divmod(secs,3600); ms,s=divmod(r,60)
            return f"Timer '{label}': {h}h {ms}m {s}s"
        if cmd in ("stopwatch",):
            print(f"\n  {Term.CYAN}Stopwatch started (Ctrl+C to stop){Term.RESET}")
            start=time.time()
            try:
                while True:
                    e=time.time()-start; h,r=divmod(e,3600); m,s=divmod(r,60)
                    sys.stdout.write(f"\r  {Term.GREEN}{int(h):02d}:{int(m):02d}:{s:05.2f}{Term.RESET}")
                    Term.flush(); time.sleep(0.1)
            except KeyboardInterrupt:
                e=time.time()-start; h,r=divmod(e,3600); m,s=divmod(r,60)
                return f"\n  Stopped: {int(h):02d}:{int(m):02d}:{s:05.2f}"
        if cmd in ("pomodoro","pom"):
            print(f"\n  {Term.CYAN}Pomodoro: 25min work / 5min break (Ctrl+C to stop){Term.RESET}")
            try:
                cycle=1
                while True:
                    print(f"\n  {Term.GREEN}WORK - Cycle {cycle}{Term.RESET}")
                    for rem in range(25*60,0,-1):
                        m,s=divmod(rem,60)
                        sys.stdout.write(f"\r  {Term.GREEN}{m:02d}:{s:02d} remaining{Term.RESET}")
                        Term.flush(); time.sleep(1)
                    sound_notify()
                    print(f"\n  {Term.YELLOW}BREAK{Term.RESET}")
                    for rem in range(5*60,0,-1):
                        m,s=divmod(rem,60)
                        sys.stdout.write(f"\r  {Term.YELLOW}{m:02d}:{s:02d} remaining{Term.RESET}")
                        Term.flush(); time.sleep(1)
                    cycle+=1; sound_notify()
            except KeyboardInterrupt: return f"\n  Stopped after {cycle} cycles"

        # Calculator
        m=re.match(r"(?:calc|calculate|math) (.+)",cmd)
        if m:
            try:
                safe={"abs":abs,"round":round,"int":int,"float":float,"sin":math.sin,"cos":math.cos,"tan":math.tan,"sqrt":math.sqrt,"log":math.log,"pi":math.pi,"e":math.e,"pow":pow}
                r=eval(m.group(1).replace("^","**"),{"__builtins__":{}},safe)
                return f"{m.group(1)} = {r}"
            except Exception as e: return f"Error: {e}"
        if re.match(r"^[\d\s\+\-\*\/\.\(\)\^]+$",cmd) and any(op in cmd for op in "+-*/^"):
            try:
                safe={"abs":abs,"round":round,"int":int,"float":float,"sin":math.sin,"cos":math.cos,"tan":math.tan,"sqrt":math.sqrt,"log":math.log,"pi":math.pi,"e":math.e,"pow":pow}
                r=eval(cmd.replace("^","**"),{"__builtins__":{}},safe)
                return f"{cmd} = {r}"
            except: pass

        # Notes
        m=re.match(r"note add (\S+) (.+)",cmd)
        if m:
            self.notes[m.group(1)]={"content":m.group(2),"created":str(datetime.now())}
            save_json(DATA_DIR/"notes.json",self.notes); return f"Note saved: {m.group(1)}"
        m=re.match(r"note (?:get|read|show) (\S+)",cmd)
        if m:
            if m.group(1) in self.notes:
                n=self.notes[m.group(1)]; return f"[{n['created']}] {n['content']}"
            return f"Note not found: {m.group(1)}"
        if cmd in ("notes","note list"):
            if not self.notes: return "No notes"
            return "\n".join(f"  {t}: {n['content'][:40]}" for t,n in self.notes.items())
        m=re.match(r"note delete (\S+)",cmd)
        if m:
            if m.group(1) in self.notes: del self.notes[m.group(1)]; save_json(DATA_DIR/"notes.json",self.notes); return f"Deleted: {m.group(1)}"
            return "Not found"

        # Todo
        m=re.match(r"(?:todo|task) add (.+)",cmd)
        if m:
            self.todo.append({"task":m.group(1),"done":False}); save_json(DATA_DIR/"todo.json",self.todo)
            return f"Added: {m.group(1)}"
        if cmd in ("todo","tasks"):
            if not self.todo: return "Empty"
            return "\n".join(f"  [{'X' if t['done'] else ' '}] {i+1}. {t['task']}" for i,t in enumerate(self.todo))
        m=re.match(r"(?:todo|task) done (\d+)",cmd)
        if m:
            i=int(m.group(1))-1
            if 0<=i<len(self.todo): self.todo[i]["done"]=True; save_json(DATA_DIR/"todo.json",self.todo); return f"Done: {self.todo[i]['task']}"
            return "Invalid"

        # Password
        m=re.match(r"(?:password|pass|pwd)(?:\s+(\d+))?",cmd)
        if m:
            length=max(int(m.group(1) or 16),4)
            pw=''.join(secrets.choice(string.ascii_letters+string.digits+string.punctuation) for _ in range(length))
            return f"Password ({length}): {pw}"

        # Hash
        m=re.match(r"hash (\S+) (.+)",cmd)
        if m:
            h=getattr(hashlib,m.group(1),hashlib.sha256)
            return f"{m.group(1)}: {h(m.group(2).encode()).hexdigest()}"

        # Weather
        m=re.match(r"weather(?:\s+(.+))?",cmd)
        if m:
            webbrowser.open(f"https://wttr.in/{(m.group(1) or '').replace(' ','+')}")
            return f"Weather for {m.group(1) or 'location'}"

        # Dictionary
        m=re.match(r"(?:define|dict) (\S+)",cmd)
        if m: webbrowser.open(f"https://www.dictionary.com/browse/{m.group(1)}"); return f"Looking up {m.group(1)}"
        m=re.match(r"translate (.+)",cmd)
        if m: webbrowser.open(f"https://translate.google.com/?sl=auto&tl=en&text={m.group(1).replace(' ','%20')}"); return f"Translating..."

        # QR Code
        m=re.match(r"qr(?:code)? (.+)",cmd)
        if m:
            try:
                import qrcode
                qr=qrcode.QRCode(version=1,box_size=10,border=4)
                qr.add_data(m.group(1)); qr.make(fit=True)
                img=qr.make_image(fill_color="black",back_color="white")
                fn=f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                img.save(fn); return f"QR saved: {fn}"
            except:
                webbrowser.open(f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={m.group(1)}")
                return "QR opened in browser"

        # Network
        m=re.match(r"ping(?:\s+(.+))?",cmd)
        if m:
            try:
                r=subprocess.check_output(f"ping -n 4 {m.group(1) or 'google.com'}",shell=True,stderr=subprocess.STDOUT).decode()
                lines=[l.strip() for l in r.split("\n") if "Reply" in l or "Lost" in l]
                return "\n".join(lines) if lines else "Pinged"
            except: return "Error"
        if cmd in ("speed","speedtest"):
            webbrowser.open("https://fast.com"); return "Opening speed test..."

        # Site blocker
        m=re.match(r"block (\S+)",cmd)
        if m:
            try:
                with open(r"C:\Windows\System32\drivers\etc\hosts","r") as f: lines=f.readlines()
                if f"127.0.0.1 {m.group(1)}\n" not in lines:
                    with open(r"C:\Windows\System32\drivers\etc\hosts","a") as f: f.write(f"\n127.0.0.1 {m.group(1)}")
                return f"Blocked: {m.group(1)}"
            except: return "Run as admin"
        m=re.match(r"unblock (\S+)",cmd)
        if m:
            try:
                with open(r"C:\Windows\System32\drivers\etc\hosts","r") as f: lines=f.readlines()
                with open(r"C:\Windows\System32\drivers\etc\hosts","w") as f:
                    for l in lines:
                        if f"127.0.0.1 {m.group(1)}" not in l: f.write(l)
                return f"Unblocked: {m.group(1)}"
            except: return "Run as admin"

        # Clipboard
        if cmd in ("clip list","clipboard"):
            if HAS_PYAUTOGUI:
                try:
                    import pyperclip
                    return f"Clipboard: {pyperclip.paste()[:100]}"
                except: pass
            return "Install pyperclip"

        # File ops
        m=re.match(r"(?:ls|dir|list)(?:\s+(.+))?",cmd)
        if m:
            try:
                p=Path(m.group(1) or ".").expanduser()
                entries=[]
                for item in sorted(p.iterdir()):
                    prefix=f"[D]" if item.is_dir() else "[F]"
                    size=""
                    if item.is_file():
                        s=item.stat().st_size
                        size=f" {s//1024}KB" if s>1024 else f" {s}B"
                    entries.append(f"  {prefix} {item.name}{Term.DIM}{size}{Term.RESET}")
                return f"\n  {p.absolute()}\n"+"\n".join(entries[:25])
            except Exception as e: return f"Error: {e}"
        m=re.match(r"cat (.+)",cmd)
        if m:
            try: return Path(m.group(1)).read_text(encoding="utf-8",errors="replace")[:2000]
            except: return "Error reading"
        m=re.match(r"write (\S+) (.+)",cmd)
        if m:
            try: Path(m.group(1)).write_text(m.group(2),encoding="utf-8"); return f"Written: {m.group(1)}"
            except: return "Error"
        m=re.match(r"mkdir (.+)",cmd)
        if m:
            try: Path(m.group(1)).mkdir(parents=True,exist_ok=True); return f"Created: {m.group(1)}"
            except: return "Error"
        m=re.match(r"(?:rm|del|delete) (.+)",cmd)
        if m:
            try:
                p=Path(m.group(1))
                if p.is_dir(): shutil.rmtree(p)
                else: p.unlink()
                return f"Deleted: {m.group(1)}"
            except: return "Error"
        m=re.match(r"encrypt (\S+) (.+)",cmd)
        if m:
            try:
                data=Path(m.group(1)).read_bytes()
                key=hashlib.sha256(m.group(2).encode()).digest()
                enc=bytes(b^key[i%len(key)] for i,b in enumerate(data))
                Path(m.group(1)+".enc").write_bytes(enc)
                return f"Encrypted: {m.group(1)}.enc"
            except: return "Error"
        m=re.match(r"decrypt (\S+) (.+)",cmd)
        if m:
            try:
                data=Path(m.group(1)).read_bytes()
                key=hashlib.sha256(m.group(2).encode()).digest()
                dec=bytes(b^key[i%len(key)] for i,b in enumerate(data))
                Path(m.group(1).replace(".enc","")).write_bytes(dec)
                return f"Decrypted"
            except: return "Error"

        # Open apps
        if cmd.startswith("open "):
            app=cmd[5:].strip()
            if app in ("downloads",): os.startfile(str(Path.home()/f"Downloads")); return "Opened Downloads"
            if app in ("documents",): os.startfile(str(Path.home()/f"Documents")); return "Opened Documents"
            if app in ("desktop",): os.startfile(str(Path.home()/f"Desktop")); return "Opened Desktop"
            if app in ("pictures",): os.startfile(str(Path.home()/f"Pictures")); return "Opened Pictures"
            if app in ("recycle","trash"): os.startfile("shell:RecycleBinFolder"); return "Recycle Bin"
            path=self.config["app_paths"].get(app,app)
            try:
                if path.endswith(":"): os.startfile(path)
                else: subprocess.Popen(path,shell=True)
                return f"Opened {app}"
            except: return f"Error opening {app}"
        if cmd.startswith("close ") or cmd.startswith("kill "):
            name=cmd.split(" ",1)[1]
            procs={"chrome":"chrome.exe","firefox":"firefox.exe","edge":"msedge.exe","notepad":"notepad.exe","word":"WINWORD.EXE","excel":"EXCEL.EXE","teams":"Teams.exe","discord":"Discord.exe","spotify":"Spotify.exe","vlc":"vlc.exe","zoom":"Zoom.exe","vscode":"code.exe","obs":"obs64.exe"}
            proc=procs.get(name,f"{name}.exe")
            os.system(f"taskkill /f /im {proc} >nul 2>&1"); return f"Closed {name}"

        # Search
        m=re.match(r"search (.+?) (?:on|in|using) (\S+)",cmd)
        if m:
            urls={"google":f"https://www.google.com/search?q={m.group(1)}","youtube":f"https://www.youtube.com/results?search_query={m.group(1)}","github":f"https://github.com/search?q={m.group(1)}","wikipedia":f"https://en.wikipedia.org/wiki/{m.group(1).replace(' ','_')}","reddit":f"https://www.reddit.com/search/?q={m.group(1)}"}
            url=urls.get(m.group(2),f"https://www.google.com/search?q={m.group(1)}")
            webbrowser.open(url); return f"Searching on {m.group(2)}"
        if cmd.startswith("search ") or cmd.startswith("find "):
            q=cmd.split(" ",1)[1]; webbrowser.open(f"https://www.google.com/search?q={q}"); return f"Searching: {q}"
        if cmd.startswith("google ") or cmd.startswith("g "):
            q=cmd.split(" ",1)[1]; webbrowser.open(f"https://www.google.com/search?q={q}"); return f"Google: {q}"
        if cmd.startswith("youtube ") or cmd.startswith("yt "):
            q=cmd.split(" ",1)[1]; webbrowser.open(f"https://www.youtube.com/results?search_query={q}"); return f"YouTube: {q}"
        if cmd.startswith("wiki "):
            q=cmd.split(" ",1)[1]; webbrowser.open(f"https://en.wikipedia.org/wiki/{q.replace(' ','_')}"); return f"Wikipedia: {q}"
        if cmd.startswith("github ") or cmd.startswith("gh "):
            q=cmd.split(" ",1)[1]; webbrowser.open(f"https://github.com/search?q={q}"); return f"GitHub: {q}"

        # Browse
        if cmd.startswith("browse ") or cmd.startswith("go to ") or cmd.startswith("visit "):
            site=cmd.split(" ",1)[1]
            if not site.startswith("http"): site=f"https://{'www.' if '.' not in site else ''}{site}{'.com' if '.' not in site else ''}"
            webbrowser.open(site); return f"Opened {site}"

        # Window
        if cmd in ("minimize all","show desktop"): pyautogui.hotkey("win","d"); return "Desktop"
        if cmd in ("close window",): pyautogui.hotkey("alt","f4"); return "Closed"
        if cmd in ("maximize",): pyautogui.hotkey("win","up"); return "Maximized"
        if cmd in ("copy",): pyautogui.hotkey("ctrl","c"); return "Copied"
        if cmd in ("paste",): pyautogui.hotkey("ctrl","v"); return "Pasted"
        if cmd in ("undo",): pyautogui.hotkey("ctrl","z"); return "Undone"
        if cmd in ("redo",): pyautogui.hotkey("ctrl","y"); return "Redone"
        if cmd in ("save file",): pyautogui.hotkey("ctrl","s"); return "Saved"
        m=re.match(r"type (.+)",cmd)
        if m: pyautogui.typewrite(m.group(1),interval=0.02); return f"Typed: {m.group(1)}"
        m=re.match(r"mouse (\d+) (\d+)",cmd)
        if m: pyautogui.moveTo(int(m.group(1)),int(m.group(2))); return f"Mouse -> ({m.group(1)},{m.group(2)})"
        m=re.match(r"click(?:\s+(\d+)\s+(\d+))?",cmd)
        if m:
            if m.group(1): pyautogui.click(int(m.group(1)),int(m.group(2))); return f"Clicked ({m.group(1)},{m.group(2)})"
            pyautogui.click(); return "Clicked"

        # Fun
        if cmd in ("joke","funny","laugh"):
            jokes=["Why do programmers prefer dark mode? Light attracts bugs!","Why was the computer cold? It left its Windows open!","What's a computer's least favorite food? Spam!","How do trees access the internet? They log in!","What do you call a computer that sings? A-Dell!","Why do Java developers wear glasses? They can't C#!","What did the router say to the doctor? It hurts when IP!","Why was the math book sad? Too many problems!","Why don't scientists trust atoms? They make up everything!","Why did the scarecrow win an award? Outstanding in his field!"]
            return f"{Term.YELLOW}{random.choice(jokes)}{Term.RESET}"
        if cmd in ("quote","motivation","inspire"):
            quotes=["The only way to do great work is to love what you do. - Steve Jobs","Stay hungry, stay foolish. - Steve Jobs","Talk is cheap. Show me the code. - Linus Torvalds","First, solve the problem. Then, write the code. - John Johnson","Innovation distinguishes between a leader and a follower. - Steve Jobs","Success is not final, failure is not fatal. - Churchill","The best time to plant a tree was 20 years ago. - Chinese Proverb","Code is like humor. When you have to explain it, it's bad. - Cory House"]
            return f"{Term.CYAN}{random.choice(quotes)}{Term.RESET}"

        # Animations
        if cmd in ("animations","animation list"):
            return "Animations: wave, spiral, pulse, scan (type 'animate <name>')"

        # Help
        if cmd in ("help","h","?"): return self.show_help()

        return None

    def dashboard(self):
        if not HAS_PSUTIL: return "pip install psutil"
        print(Term.CLEAR)
        print(f"\n  {Term.CYAN}{Term.BOLD}{'='*56}{Term.RESET}")
        print(f"  {Term.BCYAN}  J.A.R.V.I.S. SYSTEM MONITOR{Term.RESET}")
        print(f"  {Term.CYAN}{'='*56}{Term.RESET}\n")

        self.animator.set_mode("scanning")
        time.sleep(0.5)

        for _ in range(3):
            cpu=psutil.cpu_percent(interval=0.5)
            progress_bar("CPU", cpu)
            print()
            mem=psutil.virtual_memory()
            progress_bar("RAM", mem.percent)
            print(f"    {Term.DIM}{mem.used//(1024**3)}GB / {mem.total//(1024**3)}GB{Term.RESET}")
            disk=psutil.disk_usage("/")
            progress_bar("DISK", disk.percent)
            print(f"    {Term.DIM}{disk.used//(1024**3)}GB / {disk.total//(1024**3)}GB{Term.RESET}")
            net=psutil.net_io_counters()
            print(f"\n  {Term.GREEN}NET Sent:{net.bytes_sent//(1024**2)}MB  Recv:{net.bytes_recv//(1024**2)}MB{Term.RESET}")
            bat=psutil.sensors_battery()
            if bat:
                bc=Term.GREEN if bat.power_plugged else (Term.RED if bat.percent<20 else Term.YELLOW)
                print(f"  {bc}BAT {bat.percent}% {'Charging' if bat.power_plugged else 'Battery'}{Term.RESET}")
            print(f"\n  {Term.DIM}Top Processes:{Term.RESET}")
            procs=[]
            for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
                try:
                    i=p.info
                    if i["cpu_percent"] and i["cpu_percent"]>0.5: procs.append((i["name"],i["cpu_percent"],i["memory_percent"]))
                except: pass
            procs.sort(key=lambda x:x[1],reverse=True)
            for name,cpu_pct,ram in procs[:6]:
                print(f"    {name:<25} {Term.GREEN}CPU:{cpu_pct:5.1f}% {Term.CYAN}RAM:{ram:5.1f}%{Term.RESET}")

        self.animator.set_mode("idle")
        print(f"\n  {Term.DIM}Press Enter to return...{Term.RESET}", end="")
        input()
        return ""

    def sys_info(self):
        info=[f"OS: {platform.system()} {platform.release()}"]
        info.append(f"Machine: {platform.machine()}")
        info.append(f"Processor: {platform.processor()}")
        if HAS_PSUTIL:
            info.append(f"CPU: {psutil.cpu_count()} cores, {psutil.cpu_percent()}% usage")
            mem=psutil.virtual_memory()
            info.append(f"RAM: {mem.used//(1024**3)}GB / {mem.total//(1024**3)}GB ({mem.percent}%)")
        return "\n".join(info)

    def list_procs(self):
        if not HAS_PSUTIL: return "pip install psutil"
        procs=[]
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
            try:
                i=p.info
                if i["cpu_percent"] and i["cpu_percent"]>0.5:
                    procs.append((i["pid"],i["name"],i["cpu_percent"],i["memory_percent"]))
            except: pass
        procs.sort(key=lambda x:x[2],reverse=True)
        return "\n".join(f"  {pid:>6} {name:<25} CPU:{cpu:.1f}% RAM:{ram:.1f}%" for pid,name,cpu,ram in procs[:15])

    def show_help(self):
        return f"""
{Term.CYAN}{Term.BOLD}  J.A.R.V.I.S. COMMANDS{Term.RESET}
  {'='*50}

  {Term.BCYAN}VOICE & SPEECH{Term.RESET}
    voice on/off              Toggle voice input
    speak on/off              Toggle speech output
    listen                    Voice command

  {Term.BCYAN}SYSTEM{Term.RESET}
    dashboard                 Live system monitor
    sysinfo                   System info
    processes                 Running processes
    battery                   Battery status
    screenshot                Take screenshot
    ip/time/date/uptime       Quick info
    disk                      Disk info
    network                   Network interfaces

  {Term.BCYAN}POWER{Term.RESET}
    shutdown/restart/sleep    Power options
    lock/cancel               Lock PC

  {Term.BCYAN}WIFI & BLUETOOTH{Term.RESET}
    wifi on/off               WiFi control
    bluetooth on/off          BT control

  {Term.BCYAN}APPS & SEARCH{Term.RESET}
    open <app>                Open app
    close <app>               Close app
    apps                      List apps
    search <query>            Google search
    youtube/wiki/github...    Quick search
    browse <site>             Open website

  {Term.BCYAN}FILES{Term.RESET}
    ls [path]                 List directory
    cat <file>                Read file
    write <file> <text>       Write file
    mkdir <path>              Create folder
    rm <file>                 Delete
    find <name>               Search files
    encrypt/decrypt           File encryption

  {Term.BCYAN}NOTES & TASKS{Term.RESET}
    note add <t> <text>       Add note
    notes                     List notes
    todo add <task>           Add task
    todo                      List tasks

  {Term.BCYAN}TOOLS{Term.RESET}
    calc <expr>               Calculator
    timer <n> <unit> [label]  Timer
    stopwatch                 Stopwatch
    pomodoro                  Focus timer
    password [len]            Password gen
    hash <algo> <text>        Hash text
    qr <text>                 QR code
    ping [host]               Ping test
    block/unblock <site>      Block site
    weather [city]            Weather
    define <word>             Dictionary
    translate <text>          Translate

  {Term.BCYAN}ANIMATIONS{Term.RESET}
    animate wave              Wave effect
    animate spiral            Spiral effect
    animate pulse             Pulse effect
    animate scan              Scanning effect

  {Term.BCYAN}WINDOW{Term.RESET}
    minimize all              Show desktop
    close window              Close active
    copy/paste/undo/redo      Clipboard
    type <text>               Type text
    mouse <x> <y>             Move mouse
    click [x] [y]             Click

  {Term.BCYAN}FUN{Term.RESET}
    joke                      Tell a joke
    quote                     Motivation

  {'='*50}"""

    def process(self, text):
        self.animator.set_mode("thinking")
        time.sleep(0.3)
        result = self.parse(text)
        if result is None: result = f"Unknown: '{text}'. Type 'help'."
        self.log(text, result)
        self.animator.set_mode("idle")
        return result

# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    jarvis = JarvisAI()
    boot_animation()

    print(Term.SHOW_CURSOR)

    while True:
        try:
            if jarvis.voice_mode:
                text = listen_voice(jarvis.animator)
                if text: user_input = text
                else: continue
            else:
                user_input = input(f"\n  {Term.CYAN}{Term.BOLD}J.A.R.V.I.S. >{Term.RESET} ").strip()
                if not user_input: continue

            result = jarvis.process(user_input)
            if result:
                print(f"\n  {Term.GREEN}{Term.BOLD}{result}{Term.RESET}")
                speak(result, jarvis.animator)

        except KeyboardInterrupt:
            jarvis.save_all()
            jarvis.animator.stop()
            print(Term.SHOW_CURSOR)
            print(f"\n\n  {Term.CYAN}Shutting down...{Term.RESET}")
            print(f"  {Term.GREEN}Goodbye, sir.{Term.RESET}\n")
            break
        except SystemExit: break
        except Exception as e:
            jarvis.animator.set_mode("idle")
            print(f"\n  {Term.RED}Error: {e}{Term.RESET}")


if __name__ == "__main__":
    main()
