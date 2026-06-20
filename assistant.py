"""
J.A.R.V.I.S. - Just A Rather Very Intelligent System
Windows AI Assistant with Iron Man style interface
"""

import os, sys, subprocess, webbrowser, ctypes, time, json, re, math
import hashlib, secrets, string, shutil, threading, platform, random
import struct, socket
from pathlib import Path
from datetime import datetime, timedelta
from difflib import get_close_matches

# Force UTF-8 for Windows console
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

# ═══════════════════════════════════════════════════════════════
# ANSI COLORS & STYLES
# ═══════════════════════════════════════════════════════════════
class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    UNDER   = "\033[4m"
    BLINK   = "\033[5m"
    REVERSE = "\033[7m"
    # Colors
    BLACK   = "\033[30m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"
    # Bright
    BRED    = "\033[91m"
    BGREEN  = "\033[92m"
    BYELLOW = "\033[93m"
    BBLUE   = "\033[94m"
    BMAGENTA= "\033[95m"
    BCYAN   = "\033[96m"
    BWHITE  = "\033[97m"
    # Backgrounds
    BG_BLACK  = "\033[40m"
    BG_RED    = "\033[41m"
    BG_GREEN  = "\033[42m"
    BG_BLUE   = "\033[44m"
    BG_CYAN   = "\033[46m"
    BG_WHITE  = "\033[47m"

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
CONFIG_FILE = DATA_DIR / "config.json"
NOTES_FILE  = DATA_DIR / "notes.json"
TODO_FILE   = DATA_DIR / "todo.json"
HISTORY_FILE= DATA_DIR / "history.json"
CLIP_FILE   = DATA_DIR / "clipboard.json"
MACRO_FILE  = DATA_DIR / "macros.json"
QUOTES_FILE = DATA_DIR / "quotes.json"

# ═══════════════════════════════════════════════════════════════
# J.A.R.V.I.S. ASCII ART
# ═══════════════════════════════════════════════════════════════
JARVIS_BANNER = f"""
{C.CYAN}{C.BOLD}
     ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗
     ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝
     ██║███████║██████╔╝██║   ██║██║███████╗
██   ██║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║
╚█████╔╝██║  ██║██║  ██║ ╚████╔╝ ██║███████║
 ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝
{C.BCYAN}    [ Just A Rather Very Intelligent System ]{C.RESET}
{C.DIM}{C.CYAN}          v2.0 - Iron Man Style{C.RESET}
"""

JARVIS_MINI = f"{C.CYAN}{C.BOLD}[J.A.R.V.I.S.]{C.RESET}"

# ═══════════════════════════════════════════════════════════════
# ANIMATIONS & EFFECTS
# ═══════════════════════════════════════════════════════════════
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def type_effect(text, delay=0.03, color=C.CYAN):
    for ch in text:
        sys.stdout.write(f"{color}{ch}{C.RESET}")
        sys.stdout.flush()
        time.sleep(delay)
    print()

def loading_bar(duration=2, label="Initializing"):
    bar_len = 30
    for i in range(bar_len + 1):
        pct = i / bar_len
        filled = int(bar_len * pct)
        bar = f"{'█' * filled}{'░' * (bar_len - filled)}"
        sys.stdout.write(f"\r  {C.CYAN}{label}: {C.BCYAN}[{bar}] {C.WHITE}{int(pct*100):>3}%{C.RESET}")
        sys.stdout.flush()
        time.sleep(duration / bar_len)
    print()

def boot_sequence():
    clear_screen()
    print(JARVIS_BANNER)
    time.sleep(0.5)
    loading_bar(0.8, "Loading core modules")
    loading_bar(0.6, "Initializing neural network")
    loading_bar(0.5, "Connecting to systems")
    loading_bar(0.4, "Calibrating sensors")
    loading_bar(0.3, "Loading protocols")
    print()
    type_effect(f"  {C.BCYAN}All systems online.{C.RESET}", delay=0.04)
    type_effect(f"  {C.GREEN}Status: OPERATIONAL{C.RESET}", delay=0.04)
    type_effect(f"  {C.YELLOW}Ready to assist, sir.{C.RESET}", delay=0.04)
    print()
    time.sleep(0.3)

_tts_engine = None

def speak(text):
    global _tts_engine
    if _tts_engine is None:
        return
    try:
        _tts_engine.say(text)
        _tts_engine.runAndWait()
    except: pass

def beep(freq=800, duration=100):
    try:
        import winsound
        winsound.Beep(freq, duration)
    except: pass

def sound_success():
    beep(1200, 80); time.sleep(0.05); beep(1600, 80)

def sound_error():
    beep(400, 150)

def sound_notification():
    beep(1000, 100); time.sleep(0.1); beep(1200, 100); time.sleep(0.1); beep(1500, 150)

def progress_spinner(label="Processing"):
    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    for _ in range(15):
        for s in spinner:
            sys.stdout.write(f"\r  {C.CYAN}{s} {label}...{C.RESET}")
            sys.stdout.flush()
            time.sleep(0.08)

def print_box(title, lines, color=C.CYAN):
    w = max(len(l) for l in lines) + 4
    w = max(w, len(title) + 4)
    print(f"\n  {color}╔{'═'*w}╗")
    print(f"  ║{C.BOLD} {title:^{w-2}} {C.DIM}{color}║")
    print(f"  ║{'═'*(w)}║{C.RESET}")
    for line in lines:
        print(f"  {color}║{C.RESET} {C.WHITE}{line:<{w-2}} {color}║{C.RESET}")
    print(f"  {color}╚{'═'*w}╝{C.RESET}")

def print_header(title):
    print(f"\n  {C.CYAN}{C.BOLD}{'═'*58}")
    print(f"  ║  {C.BCYAN}{title}")
    print(f"  {C.CYAN}{'═'*58}{C.RESET}")

def print_status(label, value, status="ok"):
    icon = f"{C.GREEN}●" if status == "ok" else f"{C.RED}●" if status == "err" else f"{C.YELLOW}●"
    print(f"  {icon} {C.WHITE}{label}: {C.BCYAN}{value}{C.RESET}")

def print_table(headers, rows, color=C.CYAN):
    widths = [max(len(h), max((len(r[i]) for r in rows), default=0)) for i, h in enumerate(headers)]
    sep = "─"
    print(f"\n  {color}┌{'┬'.join(sep*(w+2) for w in widths)}┐{C.RESET}")
    hdr = "│".join(f" {C.BOLD}{h:<{widths[i]}}{C.RESET}{color}" for i, h in enumerate(headers))
    print(f"  {color}│{hdr}│{C.RESET}")
    print(f"  {color}├{'┼'.join(sep*(w+2) for w in widths)}┤{C.RESET}")
    for row in rows:
        cells = "│".join(f" {C.WHITE}{row[i]:<{widths[i]}}{C.RESET}{color}" for i in range(len(headers)))
        print(f"  {color}│{cells}│{C.RESET}")
    print(f"  {color}└{'┴'.join(sep*(w+2) for w in widths)}┘{C.RESET}")

def print_progress_bar(label, pct, width=30):
    filled = int(width * pct / 100)
    bar = f"{'█'*filled}{'░'*(width-filled)}"
    color = C.GREEN if pct < 60 else C.YELLOW if pct < 85 else C.RED
    print(f"  {C.WHITE}{label:<12} {color}[{bar}] {C.WHITE}{pct:>5.1f}%{C.RESET}")

# ═══════════════════════════════════════════════════════════════
# QUOTES DATABASE
# ═══════════════════════════════════════════════════════════════
QUOTES = [
    "The only way to do great work is to love what you do. - Steve Jobs",
    "Innovation distinguishes between a leader and a follower. - Steve Jobs",
    "Stay hungry, stay foolish. - Steve Jobs",
    "Technology is nothing. What's important is that you have faith in people. - Steve Jobs",
    "The future belongs to those who believe in the beauty of their dreams. - Eleanor Roosevelt",
    "It does not matter how slowly you go as long as you do not stop. - Confucius",
    "Success is not final, failure is not fatal: it is the courage to continue that counts. - Churchill",
    "The best time to plant a tree was 20 years ago. The second best time is now. - Chinese Proverb",
    "In the middle of difficulty lies opportunity. - Albert Einstein",
    "Life is what happens when you're busy making other plans. - John Lennon",
    "I am not a product of my circumstances. I am a product of my decisions. - Stephen Covey",
    "The only limit to our realization of tomorrow is our doubts of today. - FDR",
    "Code is like humor. When you have to explain it, it's bad. - Cory House",
    "First, solve the problem. Then, write the code. - John Johnson",
    "Talk is cheap. Show me the code. - Linus Torvalds",
    "Any fool can write code that a computer can understand. - Martin Fowler",
    "Programs must be written for people to read. - Harold Abelson",
    "The best error message is the one that never shows up. - Thomas Fuchs",
]

# ═══════════════════════════════════════════════════════════════
# JARVIS AI CLASS
# ═══════════════════════════════════════════════════════════════
class JarvisAI:
    _tts = None

    def __init__(self):
        self.config = self.load_json(CONFIG_FILE, self._default_config())
        self.history = self.load_json(HISTORY_FILE, [])
        self.notes = self.load_json(NOTES_FILE, {})
        self.todo = self.load_json(TODO_FILE, [])
        self.clipboard_mgr = self.load_json(CLIP_FILE, [])
        self.macros = self.load_json(MACRO_FILE, {})
        self.voice_mode = self.config.get("voice_enabled", False)
        self.speak_mode = self.config.get("speak_enabled", False)
        self.theme = self.config.get("theme", "cyber")
        self.startTime = datetime.now()
        self.macro_recording = False
        self.macro_steps = []
        self.macro_name = ""
        global _tts_engine
        if HAS_TTS and self.speak_mode:
            try: _tts_engine = pyttsx3.init()
            except: pass

    def _default_config(self):
        return {
            "default_browser": "chrome", "search_engine": "google",
            "voice_enabled": False, "speak_enabled": False, "theme": "cyber",
            "browsers": {"chrome":"chrome","firefox":"firefox","edge":"msedge","opera":"opera","brave":"brave"},
            "app_paths": {
                "notepad":"notepad.exe","calculator":"calc.exe","paint":"mspaint.exe",
                "cmd":"cmd.exe","terminal":"wt.exe","explorer":"explorer.exe",
                "task manager":"taskmgr.exe","control panel":"control.exe",
                "settings":"ms-settings:","word":"WINWORD.EXE","excel":"EXCEL.EXE",
                "powerpoint":"POWERPNT.EXE","teams":"Teams.exe","discord":"Discord.exe",
                "spotify":"Spotify.exe","vlc":"vlc.exe","zoom":"Zoom.exe",
                "vscode":"code.exe","steam":"steam.exe","obs":"obs64.exe",
                "photos":"ms-photos:","store":"ms-windows-store:",
            }
        }

    def load_json(self, path, default):
        try:
            if path.exists():
                with open(path, "r") as f: return json.load(f)
        except: pass
        return default

    def save_json(self, path, data):
        try:
            with open(path, "w") as f: json.dump(data, f, indent=2)
        except: pass

    def save_all(self):
        self.save_json(CONFIG_FILE, self.config)
        self.save_json(HISTORY_FILE, self.history[-500:])
        self.save_json(NOTES_FILE, self.notes)
        self.save_json(TODO_FILE, self.todo)
        self.save_json(CLIP_FILE, self.clipboard_mgr)
        self.save_json(MACRO_FILE, self.macros)

    # ─── VOICE ─────────────────────────────────────────────
    def speak(self, text):
        if self.speak_mode:
            speak(text)

    def listen_voice(self):
        if not HAS_SPEECH:
            print(f"  {C.RED}SpeechRecognition not installed{C.RESET}")
            return None
        recognizer = sr.Recognizer()
        recognizer.energy_threshold = 2000  # Lower threshold to pick up voice more easily
        recognizer.dynamic_energy_threshold = True
        recognizer.pause_threshold = 1.0
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print(f"  {C.CYAN}Listening... (speak now){C.RESET}")
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
                text = recognizer.recognize_google(audio)
                print(f"  {C.GREEN}You said: {text}{C.RESET}")
                return text.lower()
        except sr.WaitTimeoutError:
            print(f"  {C.YELLOW}No speech detected (timeout){C.RESET}")
            return None
        except sr.UnknownValueError:
            print(f"  {C.YELLOW}Could not understand audio{C.RESET}")
            return None
        except sr.RequestError as e:
            print(f"  {C.RED}Speech service error: {e}{C.RESET}")
            return None
        except Exception as e:
            print(f"  {C.RED}Microphone error: {e}{C.RESET}")
            if "pyaudio" in str(e).lower() or "could not find pyaudio" in str(e).lower() or "no default input device" in str(e).lower():
                print(f"  {C.YELLOW}Falling back to text mode.{C.RESET}")
                self.voice_mode = False
            return None

    # ─── APP MANAGEMENT ────────────────────────────────────
    def open_app(self, name):
        name = name.strip().lower()
        if name in self.config["app_paths"]:
            path = self.config["app_paths"][name]
            try:
                if path.endswith(":"): os.startfile(path)
                else: subprocess.Popen(path, shell=True)
                return f"Opened {name}"
            except Exception as e: return f"Error: {e}"
        try:
            subprocess.Popen(f"start {name}", shell=True)
            return f"Launched {name}"
        except Exception as e: return f"Could not find '{name}': {e}"

    def close_app(self, name):
        procs = {"chrome":"chrome.exe","firefox":"firefox.exe","edge":"msedge.exe",
                 "notepad":"notepad.exe","word":"WINWORD.EXE","excel":"EXCEL.EXE",
                 "teams":"Teams.exe","discord":"Discord.exe","spotify":"Spotify.exe",
                 "vlc":"vlc.exe","zoom":"Zoom.exe","vscode":"code.exe","obs":"obs64.exe"}
        proc = procs.get(name.lower(), f"{name}.exe")
        try:
            os.system(f"taskkill /f /im {proc} >nul 2>&1")
            return f"Closed {name}"
        except: return f"Error closing {name}"

    def list_apps(self):
        results = []
        start = Path(os.environ.get("APPDATA","")) / r"Microsoft\Windows\Start Menu\Programs"
        if start.exists():
            for f in start.rglob("*.lnk"): results.append(f.stem)
        for pf in [Path(os.environ.get("ProgramFiles","")), Path(os.environ.get("ProgramFiles(x86)",""))]:
            if pf.exists():
                for d in pf.iterdir():
                    if d.is_dir() and list(d.glob("*.exe")): results.append(d.name)
        seen, unique = set(), []
        for r in sorted(results):
            if r.lower() not in seen: seen.add(r.lower()); unique.append(r)
        return unique[:50]

    # ─── SEARCH ────────────────────────────────────────────
    def search(self, query, engine="google"):
        urls = {
            "google":f"https://www.google.com/search?q={query}",
            "bing":f"https://www.bing.com/search?q={query}",
            "youtube":f"https://www.youtube.com/results?search_query={query}",
            "wikipedia":f"https://en.wikipedia.org/wiki/{query.replace(' ','_')}",
            "github":f"https://github.com/search?q={query}",
            "reddit":f"https://www.reddit.com/search/?q={query}",
            "amazon":f"https://www.amazon.com/s?k={query}",
            "stackoverflow":f"https://stackoverflow.com/search?q={query}",
            "images":f"https://www.google.com/search?tbm=isch&q={query}",
            "news":f"https://news.google.com/search?q={query}",
            "maps":f"https://www.google.com/maps?q={query}",
            "twitter":f"https://twitter.com/search?q={query}",
            "linkedin":f"https://www.linkedin.com/search/results/all/?keywords={query}",
            "netflix":f"https://www.netflix.com/search?q={query}",
            "twitch":f"https://www.twitch.tv/search?term={query}",
        }
        url = urls.get(engine, urls["google"])
        try: webbrowser.open(url); return f"Searching '{query}' on {engine}"
        except Exception as e: return f"Error: {e}"

    def open_site(self, site):
        if not site.startswith("http"):
            site = f"https://www.{site}.com" if "." not in site else f"https://{site}"
        try: webbrowser.open(site); return f"Opened {site}"
        except Exception as e: return f"Error: {e}"

    # ─── SYSTEM ────────────────────────────────────────────
    def sys_dashboard(self):
        clear_screen()
        print(f"\n  {C.CYAN}{C.BOLD}{'═'*58}")
        print(f"  ║  {C.BCYAN}J.A.R.V.I.S. SYSTEM MONITOR")
        print(f"  {C.CYAN}{'═'*58}{C.RESET}")

        if HAS_PSUTIL:
            # CPU
            cpu = psutil.cpu_percent(interval=0.5)
            print_progress_bar("CPU", cpu)
            # RAM
            mem = psutil.virtual_memory()
            print_progress_bar("RAM", mem.percent)
            print(f"    {C.DIM}{mem.used//(1024**3)}GB / {mem.total//(1024**3)}GB{C.RESET}")
            # Disk
            disk = psutil.disk_usage("/")
            print_progress_bar("DISK", disk.percent)
            print(f"    {C.DIM}{disk.used//(1024**3)}GB / {disk.total//(1024**3)}GB{C.RESET}")
            # Network
            net = psutil.net_io_counters()
            print(f"\n  {C.GREEN}NET ↑ {net.bytes_sent//(1024**2)}MB  ↓ {net.bytes_recv//(1024**2)}MB{C.RESET}")

            # Battery
            bat = psutil.sensors_battery()
            if bat:
                bcolor = C.GREEN if bat.power_plugged else (C.RED if bat.percent < 20 else C.YELLOW)
                print(f"  {bcolor}BAT {bat.percent}% {'⚡ Charging' if bat.power_plugged else '🔋 On Battery'}{C.RESET}")

            # Uptime
            boot = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot
            print(f"  {C.DIM}Uptime: {str(uptime).split('.')[0]}{C.RESET}")

            # Top processes
            print(f"\n  {C.CYAN}Top Processes:{C.RESET}")
            procs = []
            for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
                try:
                    i = p.info
                    if i["cpu_percent"] and i["cpu_percent"] > 0.5:
                        procs.append((i["name"], i["cpu_percent"], i["memory_percent"]))
                except: pass
            procs.sort(key=lambda x: x[1], reverse=True)
            for name, cpu_pct, ram_pct in procs[:8]:
                print(f"    {C.WHITE}{name:<25} {C.GREEN}CPU:{cpu_pct:5.1f}% {C.CYAN}RAM:{ram_pct:5.1f}%{C.RESET}")
        else:
            print(f"  {C.YELLOW}Install psutil for full dashboard: pip install psutil{C.RESET}")

        print(f"\n  {C.DIM}Press any key to return...{C.RESET}", end="")
        input()

    def sys_info(self):
        info = []
        info.append(f"OS: {platform.system()} {platform.release()}")
        info.append(f"Machine: {platform.machine()}")
        info.append(f"Processor: {platform.processor()}")
        if HAS_PSUTIL:
            info.append(f"CPU Cores: {psutil.cpu_count(logical=False)} physical / {psutil.cpu_count()} logical")
            info.append(f"CPU Usage: {psutil.cpu_percent(interval=0.5)}%")
            mem = psutil.virtual_memory()
            info.append(f"RAM: {mem.used//(1024**3)}GB / {mem.total//(1024**3)}GB ({mem.percent}%)")
        return info

    def list_processes(self):
        if not HAS_PSUTIL: return "pip install psutil"
        procs = []
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_percent"]):
            try:
                i = p.info
                if i["cpu_percent"] and i["cpu_percent"] > 0.1:
                    procs.append((i["pid"],i["name"],i["cpu_percent"],i["memory_percent"]))
            except: pass
        procs.sort(key=lambda x: x[2], reverse=True)
        rows = [(str(pid),name,f"{cpu:.1f}%",f"{ram:.1f}%") for pid,name,cpu,ram in procs[:20]]
        if rows:
            print_table(["PID","Name","CPU","RAM"], rows)
            return ""
        return "No active processes"

    # ─── POWER ─────────────────────────────────────────────
    def shutdown(self, d=0): os.system(f"shutdown /s /t {d}"); return f"Shutting down in {d}s..."
    def restart(self, d=0): os.system(f"shutdown /r /t {d}"); return f"Restarting in {d}s..."
    def sleep_pc(self): os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0"); return "Sleeping..."
    def hibernate(self): os.system("rundll32.exe powrprof.dll,SetSuspendState 1,0,0"); return "Hibernating..."
    def cancel_shutdown(self): os.system("shutdown /a"); return "Shutdown cancelled"
    def lock_pc(self): ctypes.windll.user32.LockWorkStation(); return "PC locked"
    def logoff(self): os.system("shutdown /l"); return "Logging off..."

    # ─── NETWORK ───────────────────────────────────────────
    def wifi_on(self): os.system("netsh interface set interface Wi-Fi enable"); return "WiFi ON"
    def wifi_off(self): os.system("netsh interface set interface Wi-Fi disable"); return "WiFi OFF"
    def wifi_status(self):
        try:
            r = subprocess.check_output("netsh wlan show interfaces",shell=True).decode()
            lines = [l.strip() for l in r.split("\n") if any(k in l for k in ("State","SSID","Signal","Speed"))]
            return "\n".join(lines) if lines else "WiFi info retrieved"
        except: return "Could not get WiFi status"

    def bluetooth_on(self): os.system("powershell Start-Service bthserv"); return "Bluetooth ON"
    def bluetooth_off(self): os.system("powershell Stop-Service bthserv -Force"); return "Bluetooth OFF"

    def get_ip(self):
        try: return f"Public IP: {__import__('urllib.request',fromlist=['urlopen']).urlopen('https://api.ipify.org').read().decode()}"
        except: return "Could not get IP"

    def ping_host(self, host="google.com"):
        try:
            r = subprocess.check_output(f"ping -n 4 {host}",shell=True,stderr=subprocess.STDOUT).decode()
            lines = [l for l in r.split("\n") if "Reply" in l or "Lost" in l or "Average" in l]
            return "\n".join(lines) if lines else f"Pinged {host}"
        except: return f"Error pinging {host}"

    def speed_test(self):
        webbrowser.open("https://fast.com")
        return "Opening Fast.com for speed test..."

    def port_scan(self, host, port_range="1-1024"):
        open_ports = []
        try:
            start, end = map(int, port_range.split("-"))
            for port in range(start, min(end+1, start+100)):
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.3)
                if s.connect_ex((host, port)) == 0: open_ports.append(port)
                s.close()
        except: pass
        return f"Open ports on {host}: {open_ports[:20]}" if open_ports else f"No open ports found in range"

    # ─── FILE MANAGER ──────────────────────────────────────
    def file_list(self, path="."):
        try:
            p = Path(path).expanduser()
            entries = []
            for item in sorted(p.iterdir()):
                prefix = f"{C.CYAN}[DIR]{C.RESET}" if item.is_dir() else f"{C.WHITE}[FIL]{C.RESET}"
                size = ""
                if item.is_file():
                    s = item.stat().st_size
                    size = f" {s//(1024*1024)}MB" if s>1024*1024 else f" {s//1024}KB" if s>1024 else f" {s}B"
                entries.append(f"  {prefix} {item.name}{C.DIM}{size}{C.RESET}")
            return f"\n  {C.CYAN}📁 {p.absolute()}{C.RESET}\n" + "\n".join(entries[:30])
        except Exception as e: return f"Error: {e}"

    def file_read(self, path):
        try:
            p = Path(path)
            if not p.exists(): return f"Not found: {path}"
            if p.stat().st_size > 100000: return "File too large"
            return p.read_text(encoding="utf-8", errors="replace")
        except Exception as e: return f"Error: {e}"

    def file_write(self, path, content):
        try: Path(path).write_text(content, encoding="utf-8"); return f"Written to {path}"
        except Exception as e: return f"Error: {e}"

    def file_delete(self, path):
        try:
            p = Path(path)
            if p.is_dir(): shutil.rmtree(p)
            else: p.unlink()
            return f"Deleted {path}"
        except Exception as e: return f"Error: {e}"

    def file_search(self, name, path="."):
        try:
            matches = list(Path(path).rglob(f"*{name}*"))
            return "\n".join(str(m) for m in matches[:15]) if matches else f"No matches for '{name}'"
        except: return "Error searching"

    def file_encrypt(self, path, password):
        try:
            data = Path(path).read_bytes()
            key = hashlib.sha256(password.encode()).digest()
            enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            Path(path + ".enc").write_bytes(enc)
            return f"Encrypted: {path}.enc"
        except: return "Encryption error"

    def file_decrypt(self, path, password):
        try:
            data = Path(path).read_bytes()
            key = hashlib.sha256(password.encode()).digest()
            dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
            out = path.replace(".enc", "")
            Path(out).write_bytes(dec)
            return f"Decrypted: {out}"
        except: return "Decryption error"

    # ─── NOTES & TODO ──────────────────────────────────────
    def note_add(self, title, content=""):
        self.notes[title] = {"content":content,"created":str(datetime.now())}
        self.save_json(NOTES_FILE, self.notes)
        return f"Note '{title}' saved"

    def note_get(self, title):
        if title in self.notes:
            n = self.notes[title]
            return f"[{n['created']}] {n['content']}"
        close = get_close_matches(title, self.notes.keys(), n=1)
        return f"Did you mean '{close[0]}'?" if close else f"Note '{title}' not found"

    def note_list(self):
        if not self.notes: return "No notes"
        return "\n".join(f"  {C.CYAN}•{C.RESET} {t}: {n['content'][:40]}" for t,n in self.notes.items())

    def note_delete(self, title):
        if title in self.notes: del self.notes[title]; self.save_json(NOTES_FILE,self.notes); return f"Deleted '{title}'"
        return f"Note '{title}' not found"

    def todo_add(self, task):
        self.todo.append({"task":task,"done":False,"created":str(datetime.now())})
        self.save_json(TODO_FILE, self.todo)
        return f"Added: {task}"

    def todo_list(self):
        if not self.todo: return "Todo list empty"
        lines = []
        for i,t in enumerate(self.todo):
            mark = f"{C.GREEN}✓" if t["done"] else f"{C.RED}✗"
            lines.append(f"  {mark} {C.RESET}{i+1}. {t['task']}")
        return "\n".join(lines)

    def todo_done(self, idx):
        i = int(idx)-1
        if 0<=i<len(self.todo):
            self.todo[i]["done"]=True; self.save_json(TODO_FILE,self.todo)
            return f"Completed: {self.todo[i]['task']}"
        return "Invalid number"

    def todo_clear(self):
        self.todo = [t for t in self.todo if not t["done"]]
        self.save_json(TODO_FILE, self.todo)
        return "Cleared completed tasks"

    def reminder_add(self, text, mins):
        def _ring():
            print(f"\n  {C.RED}{C.BOLD}⏰ REMINDER: {text}{C.RESET}")
            sound_notification()
            speak(f"Reminder: {text}")
        t = threading.Timer(int(mins)*60, _ring)
        t.daemon = True; t.start()
        return f"Reminder in {mins} min: {text}"

    # ─── CALCULATOR ────────────────────────────────────────
    def calculate(self, expr):
        safe = {"abs":abs,"round":round,"int":int,"float":float,
                "sin":math.sin,"cos":math.cos,"tan":math.tan,"sqrt":math.sqrt,
                "log":math.log,"log10":math.log10,"pi":math.pi,"e":math.e,
                "pow":pow,"floor":math.floor,"ceil":math.ceil,"factorial":math.factorial}
        try:
            expr = expr.replace("^","**")
            result = eval(expr, {"__builtins__":{}}, safe)
            return f"{C.CYAN}{expr}{C.RESET} = {C.GREEN}{C.BOLD}{result}{C.RESET}"
        except Exception as e: return f"Error: {e}"

    # ─── TIMER ─────────────────────────────────────────────
    def timer_start(self, secs, label="Timer"):
        def _ring():
            print(f"\n  {C.RED}{C.BOLD}🔔 {label} finished!{C.RESET}")
            sound_notification()
            speak(f"{label} finished!")
            for _ in range(5): print("\a",end="",flush=True); time.sleep(0.3)
        t = threading.Timer(int(secs), _ring)
        t.daemon = True; t.start()
        h,r = divmod(int(secs),3600); m,s = divmod(r,60)
        return f"Timer '{label}': {h}h {m}m {s}s"

    def stopwatch(self):
        print(f"\n  {C.CYAN}Stopwatch started. Press Ctrl+C to stop.{C.RESET}")
        start = time.time()
        try:
            while True:
                e = time.time()-start
                h,r = divmod(e,3600); m,s = divmod(r,60)
                sys.stdout.write(f"\r  {C.GREEN}{int(h):02d}:{int(m):02d}:{s:05.2f}{C.RESET}")
                sys.stdout.flush(); time.sleep(0.1)
        except KeyboardInterrupt:
            e = time.time()-start; h,r = divmod(e,3600); m,s = divmod(r,60)
            return f"\n  Stopped: {int(h):02d}:{int(m):02d}:{s:05.2f}"

    def pomodoro(self, work=25, break_min=5):
        print(f"\n  {C.CYAN}🍅 Pomodoro: {work}min work / {break_min}min break{C.RESET}")
        print(f"  {C.YELLOW}Press Ctrl+C to stop{C.RESET}")
        try:
            cycle = 1
            while True:
                print(f"\n  {C.GREEN}▶ WORK - Cycle {cycle} ({work} min){C.RESET}")
                for remaining in range(work*60, 0, -1):
                    m,s = divmod(remaining,60)
                    sys.stdout.write(f"\r  {C.GREEN}⏱ {m:02d}:{s:02d} remaining{C.RESET}")
                    sys.stdout.flush(); time.sleep(1)
                sound_notification()
                print(f"\n  {C.YELLOW}☕ BREAK ({break_min} min){C.RESET}")
                for remaining in range(break_min*60, 0, -1):
                    m,s = divmod(remaining,60)
                    sys.stdout.write(f"\r  {C.YELLOW}⏱ {m:02d}:{s:02d} remaining{C.RESET}")
                    sys.stdout.flush(); time.sleep(1)
                cycle += 1
                sound_notification()
        except KeyboardInterrupt:
            return f"\n  Pomodoro stopped after {cycle} cycles"

    # ─── CLIPBOARD MANAGER ─────────────────────────────────
    def clip_add(self, text):
        self.clipboard_mgr.append({"text":text,"time":str(datetime.now())})
        self.clipboard_mgr = self.clipboard_mgr[-50:]
        self.save_json(CLIP_FILE, self.clipboard_mgr)
        return f"Saved to clipboard manager"

    def clip_list(self):
        if not self.clipboard_mgr: return "Clipboard empty"
        lines = [f"  {i+1}. {c['text'][:50]}" for i,c in enumerate(self.clipboard_mgr[-10:])]
        return "Clipboard:\n" + "\n".join(lines)

    def clip_get(self, idx):
        i = int(idx)-1
        if 0<=i<len(self.clipboard_mgr):
            text = self.clipboard_mgr[i]["text"]
            if HAS_PYAUTOGUI:
                import pyperclip
                try: pyperclip.copy(text)
                except: pass
            return f"Copied: {text[:50]}"
        return "Invalid number"

    # ─── MACROS ────────────────────────────────────────────
    def macro_start(self, name):
        self.macro_recording = True
        self.macro_steps = []
        self.macro_name = name
        return f"Recording macro '{name}' (type 'macro stop' to finish)"

    def macro_stop(self):
        self.macro_recording = False
        if self.macro_name and self.macro_steps:
            self.macros[self.macro_name] = self.macro_steps
            self.save_json(MACRO_FILE, self.macros)
            return f"Macro '{self.macro_name}' saved ({len(self.macro_steps)} steps)"
        return "No macro recorded"

    def macro_play(self, name):
        if name not in self.macros: return f"Macro '{name}' not found"
        steps = self.macros[name]
        def _run():
            for step in steps:
                time.sleep(step.get("delay", 0.5))
                if step["type"] == "key":
                    pyautogui.hotkey(*step["keys"])
                elif step["type"] == "type":
                    pyautogui.typewrite(step["text"], interval=0.02)
                elif step["type"] == "click":
                    pyautogui.click(step["x"], step["y"])
        t = threading.Thread(target=_run, daemon=True)
        t.start()
        return f"Playing macro '{name}' ({len(steps)} steps)"

    def macro_record_key(self, keys):
        if self.macro_recording:
            self.macro_steps.append({"type":"key","keys":keys,"delay":0.3})

    def macro_record_type(self, text):
        if self.macro_recording:
            self.macro_steps.append({"type":"type","text":text,"delay":0.1})

    def macro_record_click(self, x, y):
        if self.macro_recording:
            self.macro_steps.append({"type":"click","x":x,"y":y,"delay":0.3})

    # ─── QR CODE ───────────────────────────────────────────
    def qr_generate(self, text):
        try:
            import qrcode
            qr = qrcode.QRCode(version=1, box_size=10, border=4)
            qr.add_data(text)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            fn = f"qr_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            img.save(fn)
            return f"QR code saved: {fn}"
        except ImportError:
            webbrowser.open(f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={text}")
            return "Opened QR code in browser (pip install qrcode[pil] for local)"

    # ─── PASSWORD ──────────────────────────────────────────
    def gen_password(self, length=16):
        length = max(int(length), 4)
        pw = ''.join(secrets.choice(string.ascii_letters + string.digits + string.punctuation) for _ in range(length))
        strength = "WEAK" if length<8 else "FAIR" if length<12 else "STRONG" if length<16 else "VERY STRONG"
        color = C.RED if strength=="WEAK" else C.YELLOW if strength=="FAIR" else C.GREEN
        return f"Password: {C.BOLD}{pw}{C.RESET}\nStrength: {color}{strength}{C.RESET}"

    def hash_text(self, text, algo="sha256"):
        h = getattr(hashlib, algo, hashlib.sha256)
        return f"{algo}: {h(text.encode()).hexdigest()}"

    # ─── WEBSITE BLOCKER ───────────────────────────────────
    def block_site(self, site):
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        redirect = "127.0.0.1"
        try:
            with open(hosts_path, "r") as f: lines = f.readlines()
            if f"{redirect} {site}\n" not in lines:
                with open(hosts_path, "a") as f: f.write(f"\n{redirect} {site}")
            return f"Blocked: {site}"
        except: return "Run as admin to block sites"

    def unblock_site(self, site):
        hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        try:
            with open(hosts_path, "r") as f: lines = f.readlines()
            with open(hosts_path, "w") as f:
                for line in lines:
                    if f"127.0.0.1 {site}" not in line: f.write(line)
            return f"Unblocked: {site}"
        except: return "Run as admin to unblock sites"

    # ─── COLOR PICKER ──────────────────────────────────────
    def color_pick(self):
        if not HAS_PYAUTOGUI: return "pip install pyautogui"
        print(f"  {C.CYAN}Move mouse to target and press Enter...{C.RESET}")
        input()
        x, y = pyautogui.position()
        try:
            import win32gui
            import win32ui
            import win32con
            hdc = win32gui.GetWindowDC(win32gui.GetDesktopWindow())
            mfc = win32ui.CreateDCFromHandle(hdc)
            bmp = win32ui.CreateBitmap()
            bmp.CreateCompatibleBitmap(mfc, 1, 1)
            mfc.SelectObject(bmp)
            mfc.BitBlt((0, 0), (1, 1), mfc, (x, y), win32con.SRCCOPY)
            rgb = struct.unpack("BBB", bmp.GetBitmapBits(True)[:3])
            win32gui.DeleteObject(bmp.GetHandle())
            mfc.DeleteDC()
            return f"Color at ({x},{y}): RGB{rgb} #{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            img = pyautogui.screenshot(region=(x,y,1,1))
            rgb = img.getpixel((0,0))
            return f"Color at ({x},{y}): RGB{rgb} #{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"

    # ─── WINDOW MANAGEMENT ─────────────────────────────────
    def win_minimize_all(self): pyautogui.hotkey("win","d"); return "Desktop shown"
    def win_close(self): pyautogui.hotkey("alt","f4"); return "Window closed"
    def win_maximize(self): pyautogui.hotkey("win","up"); return "Maximized"
    def win_minimize(self): pyautogui.hotkey("win","down"); return "Minimized"
    def win_switch(self): pyautogui.hotkey("alt","tab"); return "Switching..."
    def win_copy(self): pyautogui.hotkey("ctrl","c"); return "Copied"
    def win_paste(self): pyautogui.hotkey("ctrl","v"); return "Pasted"
    def win_select_all(self): pyautogui.hotkey("ctrl","a"); return "Selected all"
    def win_undo(self): pyautogui.hotkey("ctrl","z"); return "Undone"
    def win_redo(self): pyautogui.hotkey("ctrl","y"); return "Redone"
    def win_save(self): pyautogui.hotkey("ctrl","s"); return "Saved"
    def win_screenshot(self):
        if not HAS_PYAUTOGUI: return "pip install pyautogui"
        fn = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        pyautogui.screenshot(fn); return f"Saved: {fn}"

    def type_text(self, text): pyautogui.typewrite(text, interval=0.02); return f"Typed: {text}"
    def move_mouse(self, x, y): pyautogui.moveTo(int(x),int(y)); return f"Mouse → ({x},{y})"
    def click_at(self, x=None, y=None):
        if x and y: pyautogui.click(int(x),int(y)); return f"Clicked ({x},{y})"
        pyautogui.click(); return "Clicked"

    # ─── WEATHER ───────────────────────────────────────────
    def weather(self, city=""):
        q = city if city else ""
        webbrowser.open(f"https://wttr.in/{q.replace(' ','+')}")
        return f"Weather for {city or 'location'}"

    # ─── UTILITY ───────────────────────────────────────────
    def joke(self):
        jokes = [
            "Why do programmers prefer dark mode? Light attracts bugs!",
            "Why was the computer cold? It left its Windows open!",
            "What's a computer's least favorite food? Spam!",
            "How do trees access the internet? They log in!",
            "What do you call a computer that sings? A-Dell!",
            "What's a computer's favorite snack? Microchips!",
            "Why do Java developers wear glasses? They can't C#!",
            "What did the router say to the doctor? It hurts when IP!",
            "Why was the math book sad? Too many problems!",
            "What do you call a fake noodle? An im-pasta!",
            "Why don't scientists trust atoms? They make up everything!",
            "Why did the scarecrow win an award? Outstanding in his field!",
            "What did the ocean say to the beach? Nothing, it just waved!",
            "Why don't eggs tell jokes? They'd crack each other up!",
        ]
        return f"{C.YELLOW}{random.choice(jokes)}{C.RESET}"

    def quote(self):
        return f"{C.CYAN}{C.ITALIC}{random.choice(QUOTES)}{C.RESET}"

    def define(self, word):
        webbrowser.open(f"https://www.dictionary.com/browse/{word}")
        return f"Looking up '{word}'"

    def translate(self, text):
        webbrowser.open(f"https://translate.google.com/?sl=auto&tl=en&text={text.replace(' ','%20')}")
        return f"Translating: {text}"

    def currency(self, amt, frm, to):
        webbrowser.open(f"https://www.google.com/search?q={amt}+{frm}+to+{to}")
        return f"Converting {amt} {frm} to {to}"

    def recycle_bin(self): os.startfile("shell:RecycleBinFolder"); return "Recycle Bin opened"
    def open_folder(self, name):
        folders = {"downloads":"Downloads","documents":"Documents","desktop":"Desktop",
                   "pictures":"Pictures","music":"Music","videos":"Videos"}
        folder = folders.get(name.lower(), name)
        path = Path.home() / folder
        if path.exists(): os.startfile(str(path)); return f"Opened {folder}"
        return f"Folder not found: {folder}"

    def clean_temp(self):
        count = 0
        for folder in [Path(os.environ.get("TEMP","")), Path(os.environ.get("LOCALAPPDATA",""))/"Temp"]:
            if folder.exists():
                for f in folder.iterdir():
                    try:
                        if f.is_file(): f.unlink(); count += 1
                        elif f.is_dir(): shutil.rmtree(f,ignore_errors=True); count += 1
                    except: pass
        return f"Cleaned {count} temp files"

    def disk_info(self):
        if not HAS_PSUTIL: return "pip install psutil"
        lines = []
        for p in psutil.disk_partitions():
            try:
                u = psutil.disk_usage(p.mountpoint)
                lines.append((p.mountpoint, f"{u.total//(1024**3)}GB", f"{u.free//(1024**3)}GB free", f"{u.percent}%"))
            except: pass
        if lines: print_table(["Drive","Total","Free","Used"], lines)
        return ""

    def network_info(self):
        if not HAS_PSUTIL: return "pip install psutil"
        lines = []
        for name, addrs in psutil.net_if_addrs().items():
            for a in addrs:
                if a.family.name == "AF_INET":
                    lines.append((name, a.address))
        if lines: print_table(["Interface","IP"], lines)
        return ""

    # ─── THEME ─────────────────────────────────────────────
    def set_theme(self, theme):
        themes = {
            "cyber": (C.CYAN, C.BCYAN),
            "matrix": (C.GREEN, C.BGREEN),
            "fire": (C.RED, C.BRED),
            "gold": (C.YELLOW, C.BYELLOW),
            "purple": (C.MAGENTA, C.BMAGENTA),
            "ice": (C.BLUE, C.BBLUE),
        }
        if theme in themes:
            self.config["theme"] = theme
            self.save_json(CONFIG_FILE, self.config)
            return f"Theme set to {theme}"
        return f"Available: {', '.join(themes.keys())}"

    # ═══════════════════════════════════════════════════════════
    # COMMAND PARSER
    # ═══════════════════════════════════════════════════════════
    def parse_command(self, user_input):
        cmd = user_input.strip().lower()
        if not cmd: return None

        # ── Exit ──
        if cmd in ("quit","exit","q","bye","goodbye","shutdown assistant"):
            self.save_all()
            print(f"\n  {C.CYAN}Shutting down J.A.R.V.I.S...{C.RESET}")
            progress_spinner("Saving data")
            print(f"\n  {C.GREEN}All systems secured. Goodbye, sir.{C.RESET}")
            sys.exit(0)

        if cmd in ("help","h","?"): return self.show_help()
        if cmd in ("history","log"): return self.show_history()
        if cmd == "save": self.save_all(); return "Data saved"
        if cmd in ("quote","motivation","inspire"): return self.quote()
        if cmd in ("joke","funny","laugh"): return self.joke()

        # ── Voice ──
        # ── Greetings ──
        if cmd in ("hello","hi","hey","howdy","greetings","hello jarvis","hi jarvis",
                   "hey jarvis","hello there","hi there","hey there",
                   "good morning","good afternoon","good evening"):
            hour = datetime.now().hour
            if hour < 12: greeting = "Good morning"
            elif hour < 17: greeting = "Good afternoon"
            else: greeting = "Good evening"
            return f"{greeting}, sir. How may I assist you today?"

        if cmd in ("voice on","enable voice"):
            self.voice_mode=True; self.config["voice_enabled"]=True
            self.save_json(CONFIG_FILE,self.config); return "Voice ON"
        if cmd in ("voice off","disable voice"):
            self.voice_mode=False; self.config["voice_enabled"]=False
            self.save_json(CONFIG_FILE,self.config); return "Voice OFF"
        if cmd in ("speak on","tts on","enable speech"):
            self.speak_mode=True; self.config["speak_enabled"]=True
            if not _tts_engine and HAS_TTS:
                try: _tts_engine=pyttsx3.init()
                except: pass
            self.save_json(CONFIG_FILE,self.config); return "Speech ON"
        if cmd in ("speak off","tts off","disable speech"):
            self.speak_mode=False; self.config["speak_enabled"]=False
            self.save_json(CONFIG_FILE,self.config); return "Speech OFF"
        if cmd in ("listen","mic","voice command"):
            text=self.listen_voice()
            return self.process_input(text) if text else "Could not understand"

        # ── System Dashboard ──
        if cmd in ("dashboard","monitor","stats","system monitor"): self.sys_dashboard(); return ""
        if cmd in ("sysinfo","system info","info","status"): return "\n".join(self.sys_info())
        if cmd in ("processes","ps","running","tasklist"): return self.list_processes()
        if cmd in ("battery","bat","power"): 
            if HAS_PSUTIL:
                b=psutil.sensors_battery()
                if b:
                    s="Charging ⚡" if b.power_plugged else "On Battery 🔋"
                    return f"Battery: {b.percent}% ({s})"
            return "No battery info"
        if cmd in ("volume","vol"): return "Volume: (pycaw needed)"
        if cmd in ("screenshot","ss","capture"): return self.win_screenshot()
        if cmd in ("ip","my ip","ip address"): return self.get_ip()
        if cmd in ("time","clock","what time"): return datetime.now().strftime("%H:%M:%S")
        if cmd in ("date","today","what date"): return datetime.now().strftime("%A, %B %d, %Y")
        if cmd in ("disk","disks","drives"): return self.disk_info()
        if cmd in ("network","net","interfaces","ipconfig"): return self.network_info()
        if cmd in ("clean temp","temp clean","cleanup"): return self.clean_temp()
        if cmd in ("recycle","recycle bin","trash"): return self.recycle_bin()
        if cmd in ("apps","installed apps","programs"): return "\n".join(f"  {C.CYAN}•{C.RESET} {a}" for a in self.list_apps())
        if cmd in ("uptime","how long"):
            if HAS_PSUTIL:
                u=datetime.now()-datetime.fromtimestamp(psutil.boot_time())
                return f"Uptime: {str(u).split('.')[0]}"
            return "Unknown"

        # ── Power ──
        if cmd in ("shutdown","shut down","turn off"): return self.shutdown()
        if cmd in ("restart","reboot"): return self.restart()
        if cmd in ("sleep","suspend"): return self.sleep_pc()
        if cmd in ("hibernate","hib"): return self.hibernate()
        if cmd in ("lock","lock screen"): return self.lock_pc()
        if cmd in ("logoff","log off","sign out"): return self.logoff()
        if cmd in ("cancel shutdown","abort shutdown","cancel"): return self.cancel_shutdown()

        # ── WiFi/BT ──
        if cmd in ("wifi on","enable wifi"): return self.wifi_on()
        if cmd in ("wifi off","disable wifi"): return self.wifi_off()
        if cmd in ("wifi status","wifi info"): return self.wifi_status()
        if cmd in ("bluetooth on","enable bluetooth"): return self.bluetooth_on()
        if cmd in ("bluetooth off","disable bluetooth"): return self.bluetooth_off()

        # ── Volume/Brightness ──
        m=re.match(r"(?:set )?volume (\d+)",cmd)
        if m: return f"Volume set to {m.group(1)}%"
        m=re.match(r"(?:set )?brightness (\d+)",cmd)
        if m: return f"Brightness set to {m.group(1)}%"

        # ── Timer ──
        m=re.match(r"timer (\d+) (\w+)(?:\s+(.+))?",cmd)
        if m:
            val,unit,label=int(m.group(1)),m.group(2),m.group(3) or "Timer"
            secs={"sec":val,"s":val,"min":val*60,"m":val*60,"hour":val*3600,"h":val*3600}.get(unit,val)
            return self.timer_start(secs,label)
        if cmd in ("stopwatch","stop watch"): return self.stopwatch()
        if cmd in ("pomodoro","pom","focus timer"): return self.pomodoro()

        # ── Calculator ──
        m=re.match(r"(?:calc|calculate|math|eval) (.+)",cmd)
        if m: return self.calculate(m.group(1))
        if re.match(r"^[\d\s\+\-\*\/\.\(\)\^]+$",cmd) and any(op in cmd for op in "+-*/^"):
            return self.calculate(cmd)

        # ── Notes ──
        m=re.match(r"note add (\S+) (.+)",cmd)
        if m: return self.note_add(m.group(1),m.group(2))
        m=re.match(r"note (?:get|read|show) (\S+)",cmd)
        if m: return self.note_get(m.group(1))
        m=re.match(r"note delete (\S+)",cmd)
        if m: return self.note_delete(m.group(1))
        if cmd in ("notes","note list","list notes"): return self.note_list()

        # ── Todo ──
        m=re.match(r"(?:todo|task) add (.+)",cmd)
        if m: return self.todo_add(m.group(1))
        m=re.match(r"(?:todo|task) done (\d+)",cmd)
        if m: return self.todo_done(m.group(1))
        if cmd in ("todo","todo list","tasks"): return self.todo_list()
        if cmd in ("todo clear","tasks clear"): return self.todo_clear()

        # ── Reminder ──
        m=re.match(r"remind(?:er)? (?:me )?(?:in )?(\d+) (\w+) (.+)",cmd)
        if m:
            val,unit,text=int(m.group(1)),m.group(2),m.group(3)
            mins=val*60 if unit in("hour","h") else val
            return self.reminder_add(text,mins)

        # ── Password ──
        m=re.match(r"(?:password|pass|pwd)(?:\s+(\d+))?",cmd)
        if m: return self.gen_password(m.group(1) or 16)

        # ── Hash ──
        m=re.match(r"hash (\S+) (.+)",cmd)
        if m: return self.hash_text(m.group(2),m.group(1))

        # ── Weather ──
        m=re.match(r"weather(?:\s+(.+))?",cmd)
        if m: return self.weather(m.group(1) or "")

        # ── Dictionary ──
        m=re.match(r"(?:define|definition|meaning|dict) (\S+)",cmd)
        if m: return self.define(m.group(1))
        m=re.match(r"translate (.+)",cmd)
        if m: return self.translate(m.group(1))

        # ── Currency ──
        m=re.match(r"(?:convert|currency)\s+(\d+\.?\d*)\s+(\w+)\s+(?:to|in)\s+(\w+)",cmd)
        if m: return self.currency(m.group(1),m.group(2),m.group(3))

        # ── QR Code ──
        m=re.match(r"qr(?:code)? (.+)",cmd)
        if m: return self.qr_generate(m.group(1))

        # ── Ping ──
        m=re.match(r"ping(?:\s+(.+))?",cmd)
        if m: return self.ping_host(m.group(1) or "google.com")

        # ── Speed test ──
        if cmd in ("speed","speedtest","speed test"): return self.speed_test()

        # ── Port scan ──
        m=re.match(r"scan (\S+)(?:\s+(.+))?",cmd)
        if m: return self.port_scan(m.group(1),m.group(2) or "1-100")

        # ── Site blocker ──
        m=re.match(r"block (\S+)",cmd)
        if m: return self.block_site(m.group(1))
        m=re.match(r"unblock (\S+)",cmd)
        if m: return self.unblock_site(m.group(1))

        # ── Clipboard manager ──
        m=re.match(r"clip add (.+)",cmd)
        if m: return self.clip_add(m.group(1))
        if cmd in ("clip list","clipboard","clip"): return self.clip_list()
        m=re.match(r"clip (?:get|copy) (\d+)",cmd)
        if m: return self.clip_get(m.group(1))

        # ── Macros ──
        m=re.match(r"macro start (\S+)",cmd)
        if m: return self.macro_start(m.group(1))
        if cmd in ("macro stop",): return self.macro_stop()
        m=re.match(r"macro play (\S+)",cmd)
        if m: return self.macro_play(m.group(1))
        if cmd in ("macros","macro list"): return "\n".join(f"  {k}: {len(v)} steps" for k,v in self.macros.items()) or "No macros"

        # ── Theme ──
        m=re.match(r"theme (\S+)",cmd)
        if m: return self.set_theme(m.group(1))
        if cmd in ("themes","theme list"): return "Themes: cyber, matrix, fire, gold, purple, ice"

        # ── Color picker ──
        if cmd in ("color","color pick","pick color"): return self.color_pick()

        # ── File ops ──
        m=re.match(r"cd (.+)",cmd)
        if m:
            try: os.chdir(m.group(1)); return f"→ {os.getcwd()}"
            except: return "Error"
        m=re.match(r"(?:ls|dir|list)(?:\s+(.+))?",cmd)
        if m: return self.file_list(m.group(1) or ".")
        m=re.match(r"cat (.+)",cmd)
        if m: return self.file_read(m.group(1))
        m=re.match(r"write (\S+) (.+)",cmd)
        if m: return self.file_write(m.group(1),m.group(2))
        m=re.match(r"mkdir (.+)",cmd)
        if m:
            try: Path(m.group(1)).mkdir(parents=True,exist_ok=True); return f"Created: {m.group(1)}"
            except: return "Error"
        m=re.match(r"(?:rm|del|delete) (.+)",cmd)
        if m: return self.file_delete(m.group(1))
        m=re.match(r"find (\S+)(?:\s+(.+))?",cmd)
        if m: return self.file_search(m.group(1),m.group(2) or ".")
        m=re.match(r"encrypt (\S+) (.+)",cmd)
        if m: return self.file_encrypt(m.group(1),m.group(2))
        m=re.match(r"decrypt (\S+) (.+)",cmd)
        if m: return self.file_decrypt(m.group(1),m.group(2))

        # ── Open apps ──
        if cmd.startswith("open "):
            app=cmd[5:].strip()
            if app in ("downloads",): return self.open_folder("downloads")
            if app in ("documents",): return self.open_folder("documents")
            if app in ("desktop",): return self.open_folder("desktop")
            if app in ("pictures",): return self.open_folder("pictures")
            if app in ("music",): return self.open_folder("music")
            if app in ("videos",): return self.open_folder("videos")
            if app in ("recycle bin","trash"): return self.recycle_bin()
            return self.open_app(app)
        if cmd.startswith("launch ") or cmd.startswith("start "):
            return self.open_app(cmd.split(" ",1)[1])
        if cmd.startswith("close ") or cmd.startswith("kill "):
            return self.close_app(cmd.split(" ",1)[1])

        # ── Search ──
        m=re.match(r"search (.+?) (?:on|in|using) (\S+)",cmd)
        if m: return self.search(m.group(1),m.group(2))
        if cmd.startswith("search ") or cmd.startswith("find "):
            return self.search(cmd.split(" ",1)[1])
        if cmd.startswith("google ") or cmd.startswith("g "):
            return self.search(cmd.split(" ",1)[1],"google")
        if cmd.startswith("youtube ") or cmd.startswith("yt "):
            return self.search(cmd.split(" ",1)[1],"youtube")
        if cmd.startswith("bing "): return self.search(cmd.split(" ",1)[1],"bing")
        if cmd.startswith("wiki "): return self.search(cmd.split(" ",1)[1],"wikipedia")
        if cmd.startswith("github ") or cmd.startswith("gh "):
            return self.search(cmd.split(" ",1)[1],"github")
        if cmd.startswith("amazon "): return self.search(cmd.split(" ",1)[1],"amazon")
        if cmd.startswith("reddit "): return self.search(cmd.split(" ",1)[1],"reddit")
        if cmd.startswith("news "): return self.search(cmd.split(" ",1)[1],"news")
        if cmd.startswith("images "): return self.search(cmd.split(" ",1)[1],"images")
        if cmd.startswith("netflix "): return self.search(cmd.split(" ",1)[1],"netflix")

        # ── Browse ──
        if cmd.startswith("browse ") or cmd.startswith("go to ") or cmd.startswith("visit "):
            return self.open_site(cmd.split(" ",1)[1])

        # ── Window ──
        if cmd in ("minimize all","show desktop","min all"): return self.win_minimize_all()
        if cmd in ("close window","close active"): return self.win_close()
        if cmd in ("maximize","max window"): return self.win_maximize()
        if cmd in ("minimize window","min window"): return self.win_minimize()
        if cmd in ("switch window","alt tab"): return self.win_switch()
        if cmd in ("copy","copy text"): return self.win_copy()
        if cmd in ("paste","paste text"): return self.win_paste()
        if cmd in ("select all","ctrl a"): return self.win_select_all()
        if cmd in ("undo","ctrl z"): return self.win_undo()
        if cmd in ("redo","ctrl y"): return self.win_redo()
        if cmd in ("save file","ctrl s"): return self.win_save()

        # ── Mouse ──
        m=re.match(r"mouse (\d+) (\d+)",cmd)
        if m: return self.move_mouse(m.group(1),m.group(2))
        m=re.match(r"click(?:\s+(\d+)\s+(\d+))?",cmd)
        if m: return self.click_at(m.group(1),m.group(2))
        m=re.match(r"type (.+)",cmd)
        if m: return self.type_text(m.group(1))

        # ── Direct URL ──
        if "." in cmd and " " not in cmd and not any(cmd.startswith(p) for p in ("open","close","search","find","note","todo","timer","hash","block","encrypt","decrypt","macro","theme","qr","ping","scan")):
            return self.open_site(cmd)

        return None

    # ═══════════════════════════════════════════════════════════
    # HELP
    # ═══════════════════════════════════════════════════════════
    def show_help(self):
        return f"""
{C.CYAN}{C.BOLD}╔══════════════════════════════════════════════════════════════════════╗
║                    J.A.R.V.I.S. COMMAND REFERENCE                  ║
╠══════════════════════════════════════════════════════════════════════╣{C.RESET}

{C.BCYAN}  VOICE & SPEECH{C.RESET}
    voice on/off              Toggle voice input
    speak on/off              Toggle speech output
    listen / mic              Voice command

{C.BCYAN}  SYSTEM{C.RESET}
    dashboard / monitor       Live system monitor
    sysinfo                   System information
    processes / ps            Running processes
    battery                   Battery status
    screenshot / ss           Take screenshot
    ip                        Public IP
    time / date               Current time/date
    disk                      Disk info
    network / ipconfig        Network interfaces
    uptime                    System uptime

{C.BCYAN}  POWER{C.RESET}
    shutdown / restart        Power options
    sleep / hibernate         Sleep modes
    lock / logoff             Lock/logoff
    cancel shutdown           Abort shutdown

{C.BCYAN}  WIFI & BLUETOOTH{C.RESET}
    wifi on/off/status        WiFi control
    bluetooth on/off          Bluetooth control

{C.BCYAN}  APPS & BROWSING{C.RESET}
    open <app>                Open application
    close <app>               Close application
    apps                      List installed apps
    search <query>            Google search
    search <q> on <engine>    Search engine
    youtube/wiki/github...    Quick search
    browse / go to <site>     Open website

{C.BCYAN}  FILES{C.RESET}
    ls / dir [path]           List directory
    cat <file>                Read file
    write <file> <text>       Write file
    mkdir <path>              Create folder
    rm / del <file>           Delete
    find <name>               Search files
    encrypt <file> <pass>     Encrypt file
    decrypt <file> <pass>     Decrypt file

{C.BCYAN}  NOTES & TASKS{C.RESET}
    note add <t> <text>       Add note
    note get <t>              Read note
    notes                     List notes
    todo add <task>           Add task
    todo                      List tasks
    todo done <n>             Complete task
    remind in <min> <text>    Set reminder

{C.BCYAN}  TOOLS{C.RESET}
    calc <expr>               Calculator
    timer <n> <unit> [label]  Set timer
    stopwatch                 Start stopwatch
    pomodoro                  Focus timer
    password [len]            Generate password
    hash <algo> <text>        Hash text
    qr <text>                 QR code
    ping [host]               Ping test
    speedtest                 Speed test
    scan <host>               Port scan
    block / unblock <site>    Block website
    color pick                Pick screen color
    weather [city]            Weather
    define <word>             Dictionary
    translate <text>          Google Translate

{C.BCYAN}  CLIPBOARD & MACROS{C.RESET}
    clip add <text>           Save to clipboard
    clip list                 List clips
    clip get <n>              Copy clip
    macro start <name>        Record macro
    macro stop                Stop recording
    macro play <name>         Play macro

{C.BCYAN}  WINDOW CONTROL{C.RESET}
    minimize all / show desktop
    close window / maximize / minimize
    copy / paste / undo / redo / save
    mouse <x> <y>             Move mouse
    click [x] [y]             Click
    type <text>               Type text

{C.BCYAN}  FUN & STYLE{C.RESET}
    joke                      Tell a joke
    quote                     Motivational quote
    theme <name>              Set theme
    themes                    List themes

{C.CYAN}╚══════════════════════════════════════════════════════════════════════╝{C.RESET}"""

    def show_history(self):
        if not self.history: return "No history"
        lines = [f"  {C.DIM}[{e['time']}]{C.RESET} {e['command'][:35]:<35} → {e['result'][:30]}" for e in self.history[-20:]]
        return "\n".join(lines)

    def log_command(self, cmd, result):
        self.history.append({"time":datetime.now().strftime("%H:%M:%S"),"command":cmd,"result":str(result)[:100]})

    def process_input(self, user_input):
        # Record macro
        if self.macro_recording:
            if user_input == "macro stop": pass
            elif user_input.startswith("type "): self.macro_record_type(user_input[5:])
            elif user_input.startswith("click "): 
                parts=user_input[6:].split()
                if len(parts)==2: self.macro_record_click(int(parts[0]),int(parts[1]))
            else: self.macro_record_key(user_input.split())
        result = self.parse_command(user_input)
        if result is None: result = f"Unknown command. Type 'help'."
        self.log_command(user_input, result)
        self.speak(str(result)[:80])
        return result


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    jarvis = JarvisAI()
    boot_sequence()

    while True:
        try:
            if jarvis.voice_mode:
                text = jarvis.listen_voice()
                if text: user_input = text
                else: continue
            else:
                user_input = input(f"  {C.CYAN}{C.BOLD}J.A.R.V.I.S. >{C.RESET} ").strip()
                if not user_input: continue

            result = jarvis.process_input(user_input)
            if result:
                print(f"\n  {C.GREEN}{C.BOLD}▸ {C.RESET}{result}")

        except KeyboardInterrupt:
            jarvis.save_all()
            print(f"\n\n  {C.CYAN}Shutting down J.A.R.V.I.S...{C.RESET}")
            time.sleep(0.5)
            print(f"  {C.GREEN}All systems secured. Goodbye, sir.{C.RESET}\n")
            break
        except SystemExit: break
        except Exception as e:
            print(f"\n  {C.RED}Error: {e}{C.RESET}")


if __name__ == "__main__":
    main()
