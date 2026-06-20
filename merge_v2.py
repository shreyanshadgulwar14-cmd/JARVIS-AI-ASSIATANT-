import os

# Read main file
with open(r'C:\Users\DELL\laptop_assistant\jarvis_ultimate.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Read new features file
with open(r'C:\Users\DELL\laptop_assistant\more_features.py', 'r', encoding='utf-8') as f:
    new_features = f.read()

# Insert before ping_host method
marker = '    def ping_host(self, host="google.com"):'
if marker in content:
    content = content.replace(marker, new_features + '\n\n' + marker)
    with open(r'C:\Users\DELL\laptop_assistant\jarvis_ultimate.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print('Features added successfully!')
else:
    print('Marker not found')
