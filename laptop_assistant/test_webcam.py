import sys, os
sys.path.insert(0, 'C:/Users/DELL/laptop_assistant')
os.chdir('C:/Users/DELL/laptop_assistant')

print("Testing webcam...")
try:
    import cv2
    print("cv2 imported OK")
    print(f"cv2 version: {cv2.__version__}")
    
    cap = cv2.VideoCapture(0)
    if cap.isOpened():
        w = cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        h = cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        print(f"Webcam opened: {w}x{h}")
        
        ret, frame = cap.read()
        if ret:
            fname = 'test_photo.jpg'
            cv2.imwrite(fname, frame)
            size = os.path.getsize(fname)
            print(f"Photo saved: {fname} ({size} bytes)")
        else:
            print("Failed to read frame")
        
        cap.release()
        print("Webcam released OK")
    else:
        print("Failed to open webcam")
except ImportError:
    print("cv2 NOT installed - installing...")
    os.system("pip install opencv-python numpy")
    print("Installed. Re-run this script.")
except Exception as e:
    print(f"Error: {e}")
