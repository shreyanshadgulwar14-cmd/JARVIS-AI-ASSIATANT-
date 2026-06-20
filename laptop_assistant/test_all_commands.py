import sys, os
sys.path.insert(0, 'C:/Users/DELL/laptop_assistant')
os.chdir('C:/Users/DELL/laptop_assistant')

from jarvis_ultimate import CommandEngine

j = CommandEngine.__new__(CommandEngine)
j.speaking = False
j.muted = False
j.thinking = False
j.notes = []
j.todo = []
j.config = {"voice_enabled": True, "speak_enabled": True}

print("=" * 60)
print("  COMPREHENSIVE JARVIS COMMAND TEST")
print("=" * 60)

tests = []

def test(name, cmd, expected_prefix=None):
    try:
        result = j._try_command(cmd)
        status = "PASS" if result and "Unknown" not in result else "CHECK"
        tests.append((name, status, result[:80] if result else "None"))
    except Exception as e:
        tests.append((name, "FAIL", str(e)[:80]))

# === BASIC COMMANDS ===
print("\n--- BASIC COMMANDS ---")
test("time", "time")
test("date", "date")
test("help", "help")
test("status", "status")
test("version", "version")

# === APP LAUNCHING ===
print("\n--- APP LAUNCHING ---")
test("open notepad", "open notepad")
test("open calculator", "open calculator")
test("open paint", "open paint")
test("open explorer", "open explorer")
test("open task manager", "open task manager")
test("open cmd", "open cmd")
test("open powershell", "open powershell")
test("open chrome", "open chrome")
test("open firefox", "open firefox")
test("open word", "open word")
test("open excel", "open excel")
test("open ppt", "open ppt")
test("open outlook", "open outlook")
test("open teams", "open teams")
test("open discord", "open discord")
test("open steam", "open steam")
test("open vlc", "open vlc")

# === SYSTEM ===
print("\n--- SYSTEM ---")
test("volume up", "volume up")
test("volume down", "volume down")
test("mute", "mute volume")
test("unmute", "unmute volume")
test("screenshot", "screenshot")
test("lock screen", "lock screen")
test("shutdown", "shutdown")
test("restart", "restart")
test("sleep", "sleep")
test("hibernate", "hibernate")

# === NETWORK ===
print("\n--- NETWORK ---")
test("wifi on", "wifi on")
test("wifi off", "wifi off")
test("bluetooth on", "bluetooth on")
test("bluetooth off", "bluetooth off")
test("ip address", "ip address")
test("speed test", "speed test")

# === WEB ===
print("\n--- WEB ---")
test("google search", "google artificial intelligence")
test("youtube search", "youtube music")
test("open website", "open youtube.com")
test("weather", "weather")

# === VOICE ===
print("\n--- VOICE CONTROL ---")
test("voice on", "voice on")
test("voice off", "voice off")
test("speak on", "speak on")
test("speak off", "speak off")
test("continuous listening", "continuous listening")
test("stop listening", "stop listening")
test("voice conversation", "voice conversation")
test("mute toggle", "mute")

# === WEBCAM ===
print("\n--- WEBCAM ---")
test("webcam photo", "webcam photo")
test("webcam video", "webcam video 2")
test("webcam face", "webcam face")
test("webcam qr", "webcam qr")
test("webcam filter", "webcam filter grayscale")

# === PRODUCTIVITY ===
print("\n--- PRODUCTIVITY ---")
test("note", "note buy groceries")
test("todo", "todo finish project")
test("remind", "remind call mom")
test("timer", "timer 5 minutes")
test("alarm", "alarm 9:00")
test("calendar", "calendar")
test("pomodoro", "pomodoro start")

# === MATH ===
print("\n--- MATH ---")
test("calc 2+2", "calc 2+2")
test("calculate 10*5", "calculate 10*5")

# === FILES ===
print("\n--- FILES ---")
test("list files", "list files")
test("disk space", "disk space")
test("disk usage", "disk usage")
test("recent files", "recent files")

# === PASSWORD ===
print("\n--- SECURITY ---")
test("password", "password 16")
test("hash", "hash hello")

# === TTS/STT ===
print("\n--- TTS/STT ---")
test("say hello", "say hello world")
test("read file", "read file")

# === TOGGLES ===
print("\n--- TOGGLES ---")
test("dark mode", "dark mode")
test("airplane mode", "airplane mode")
test("night mode", "night mode")
test("focus mode", "focus mode")
test("do not disturb", "do not disturb")
test("battery saver", "battery saver")

# === WEATHER/NEWS ===
print("\n--- INFO ---")
test("news", "news")
test("forecast", "forecast")
test("sunrise", "sunrise")
test("sunset", "sunset")

# === FUN ===
print("\n--- FUN ---")
test("joke", "joke")
test("quote", "quote")
test("trivia", "trivia")
test("riddle", "riddle")
test("compliment", "compliment")
test("motivate", "motivate me")

# === SYSTEM INFO ===
print("\n--- SYSTEM INFO ---")
test("cpu usage", "cpu usage")
test("memory usage", "memory usage")
test("battery", "battery")
test("screen brightness", "screen brightness")
test("window size", "window size")

# === PROGRAMMING ===
print("\n--- PROGRAMMING ---")
test("json format", "json format {\"a\":1}")
test("base64 encode", "base64 encode hello")
test("base64 decode", "base64 decode aGVsbG8=")
test("url encode", "url encode hello world")
test("hash md5", "hash md5 hello")

# === CLIPBOARD ===
print("\n--- CLIPBOARD ---")
test("copy", "copy to clipboard")
test("paste", "paste from clipboard")
test("clipboard read", "read clipboard")

# === GESTURES ===
print("\n--- GESTURES ---")
test("wave hand", "wave hand")
test("peace sign", "peace sign")
test("thumbs up", "thumbs up")
test("fist bump", "fist bump")

# === MULTIPLY ===
print("\n--- MULTIPLY ---")
test("multiply table", "multiply table")
test("roman numeral", "roman numeral 42")
test("factorial", "factorial 10")
test("fibonacci", "fibonacci 10")

# === COLOR ===
print("\n--- COLOR ---")
test("color picker", "color picker")
test("hex to rgb", "hex to rgb ff0000")
test("random color", "random color")

# === PRIVACY ===
print("\n--- PRIVACY ---")
test("clear history", "clear history")
test("clear trash", "clear trash")

# === DISPLAY ===
print("\n--- DISPLAY ---")
test("brightness up", "brightness up")
test("brightness down", "brightness down")
test("toggle wi-fi", "toggle wi-fi")

# === COMPREHENSIVE RESULTS ===
print("\n" + "=" * 60)
print("  TEST RESULTS")
print("=" * 60)

pass_count = sum(1 for _, s, _ in tests if s == "PASS")
check_count = sum(1 for _, s, _ in tests if s == "CHECK")
fail_count = sum(1 for _, s, _ in tests if s == "FAIL")

print(f"\n  PASS: {pass_count}/{len(tests)}")
print(f"  CHECK: {check_count}/{len(tests)}")
print(f"  FAIL: {fail_count}/{len(tests)}")

print("\n--- FAILED/CHECK ITEMS ---")
for name, status, result in tests:
    if status != "PASS":
        print(f"  [{status}] {name}: {result}")

print("\n" + "=" * 60)
