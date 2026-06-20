import sys
with open('jarvis_ultimate.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'jarvis_realtime_orders' in line.lower() or 'realtimeorderassistant' in line.lower():
            print(f"{i+1}: {line.strip()}")
