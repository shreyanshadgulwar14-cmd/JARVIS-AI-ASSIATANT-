with open('jarvis_ultimate.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()
with open('voice.txt', 'w', encoding='utf-8') as f2:
    for i, line in enumerate(lines):
        if 'class ContinuousListener' in line or 'def listen_voice' in line or 'def process' in line:
            f2.write(f"{i+1}: {line.strip()[:100]}\n")
