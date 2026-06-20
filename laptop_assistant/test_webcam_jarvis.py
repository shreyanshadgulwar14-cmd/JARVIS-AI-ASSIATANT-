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

print("=== Testing JARVIS Webcam Features ===\n")

# Test 1: webcam_photo
print("1. Testing webcam_photo...")
result = j.webcam_photo()
print(f"   Result: {result}\n")

# Test 2: webcam_video (2 seconds)
print("2. Testing webcam_video (2 sec)...")
result = j.webcam_video(seconds=2)
print(f"   Result: {result}\n")

# Test 3: webcam_face_detect
print("3. Testing webcam_face_detect...")
result = j.webcam_face_detect()
print(f"   Result: {result}\n")

# Test 4: webcam_color_filter
print("4. Testing webcam_color_filter (grayscale)...")
result = j.webcam_color_filter(filter_type="grayscale")
print(f"   Result: {result}\n")

# Test 5: webcam_qr_scan
print("5. Testing webcam_qr_scan...")
result = j.webcam_qr_scan()
print(f"   Result: {result}\n")

# Test 6: webcam_motion_detect
print("6. Testing webcam_motion_detect (2 sec)...")
result = j.webcam_motion_detect()
print(f"   Result: {result}\n")

print("=== All webcam tests complete ===")
