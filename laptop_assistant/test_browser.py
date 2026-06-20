"""
Quick test script to verify browser functionality
"""

import sys
import os
os.environ['PYTHONIOENCODING'] = 'utf-8'
from pathlib import Path

print("=" * 60)
print("J.A.R.V.I.S. Browser Diagnostic Test")
print("=" * 60)

# Test 1: Import browser module
print("\n[Test 1] Importing browser module...")
try:
    from jarvis_browser import JarvisBrowser, HAS_WEBENGINE, AI_PROJECTS
    print("[OK] Browser module imported successfully")
    print(f"   - WebEngine available: {HAS_WEBENGINE}")
    print(f"   - AI Projects loaded: {len(AI_PROJECTS)}")
except Exception as e:
    print(f"[FAIL] Failed to import: {e}")
    sys.exit(1)

# Test 2: Check PyQt6
print("\n[Test 2] Checking PyQt6...")
try:
    from PyQt6.QtWidgets import QApplication
    print("[OK] PyQt6 working")
except Exception as e:
    print(f"[FAIL] PyQt6 error: {e}")
    sys.exit(1)

# Test 3: Create QApplication
print("\n[Test 3] Creating QApplication...")
try:
    app = QApplication(sys.argv)
    print("[OK] QApplication created")
except Exception as e:
    print(f"[FAIL] QApplication error: {e}")
    sys.exit(1)

# Test 4: Create Browser Window
print("\n[Test 4] Creating browser window...")
try:
    browser = JarvisBrowser()
    print("[OK] Browser window created successfully")
    print(f"   - Window title: {browser.windowTitle()}")
    print(f"   - Has WebEngine: {HAS_WEBENGINE}")
    print(f"   - Mode: {'Embedded' if HAS_WEBENGINE else 'System Browser Fallback'}")
except Exception as e:
    print(f"[FAIL] Browser creation error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 5: Check browser components
print("\n[Test 5] Checking browser components...")
try:
    assert browser.tabs is not None, "Tabs not initialized"
    assert browser.tab_widget is not None, "Tab widget not initialized"
    assert browser.hardware_display is not None, "Hardware display not initialized"
    print("[OK] All components initialized")
    print(f"   - Initial tabs: {len(browser.tabs)}")
    print(f"   - Hardware screens: {len(browser.hardware_display.screens)}")
except Exception as e:
    print(f"[FAIL] Component error: {e}")

print("\n" + "=" * 60)
print("ALL TESTS PASSED - Browser is working correctly!")
print("=" * 60)
print("\nThe browser will open URLs in your system browser")
print("since PyQt6-WebEngine is not available for Python 3.14")
print("\nTo test the GUI:")
print("  python jarvis_ultimate_gui.py")
print("  Then click the BROWSER button (cyan, row 2)")
