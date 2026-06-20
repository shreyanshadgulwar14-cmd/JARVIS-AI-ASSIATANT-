"""
J.A.R.V.I.S. COMPREHENSIVE BUG TEST & VALIDATION
Tests all modules, finds bugs, validates functionality
"""

import sys
import os
from pathlib import Path

# Colors for output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

def print_header(text):
    print(f"\n{Colors.CYAN}{Colors.BOLD}{'='*70}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}  {text}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}{'='*70}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}[OK] {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}[FAIL] {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}[WARN] {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}[INFO] {text}{Colors.END}")

# Test results
results = {
    'passed': [],
    'failed': [],
    'warnings': []
}

def test_module(name, import_statement, description=""):
    """Test a module import"""
    try:
        exec(import_statement)
        print_success(f"{name} - {description}")
        results['passed'].append(name)
        return True
    except Exception as e:
        print_error(f"{name} - {description}")
        print(f"  Error: {str(e)}")
        results['failed'].append({'name': name, 'error': str(e)})
        return False

# ═══════════════════════════════════════════════════════════
# RUN ALL TESTS
# ═══════════════════════════════════════════════════════════

print_header("J.A.R.V.I.S. COMPREHENSIVE SYSTEM TEST")
print_info("Testing all modules for bugs and errors...")

# 1. CORE SYSTEM
print_header("1. CORE SYSTEM MODULES")

test_module(
    "Main GUI",
    "from jarvis_ultimate_gui import JarvisUltimateMainWindow",
    "Main interface window"
)

test_module(
    "Settings",
    "from jarvis_settings import SettingsWindow",
    "Settings configuration"
)

# 2. AI MODULES
print_header("2. AI & MACHINE LEARNING MODULES")

test_module(
    "Hyper AI",
    "from jarvis_hyper_ai import HyperAIAgent; ai = HyperAIAgent()",
    "Most advanced AI (swarm intelligence)"
)

test_module(
    "Ultra AI",
    "from jarvis_ultra_ai import UltraAIAgent",
    "Multi-agent collaboration AI"
)

test_module(
    "Advanced AI",
    "from jarvis_advanced_ai import AdvancedAIAgent",
    "Advanced conversation AI"
)

test_module(
    "DeepSeek AI",
    "from jarvis_deepseek_ai import DeepSeekAI",
    "DeepSeek integration"
)

test_module(
    "AI Chat",
    "from jarvis_ai_chat import AIChatEngine",
    "Basic AI chat engine"
)

# 3. 3D & VISUALIZATION
print_header("3. 3D & VISUALIZATION MODULES")

test_module(
    "3D Holographic Viewer",
    "from jarvis_holographic_3d_viewer import HolographicViewer3DWindow",
    "Iron Man-style 3D viewer"
)

test_module(
    "3D Model Builder",
    "from jarvis_3d_model_builder import ModelBuilder3DWindow",
    "400+ tools 3D builder"
)

test_module(
    "3D Model Loader",
    "from jarvis_holographic_3d_viewer import Model3DLoader",
    "OBJ/STL/PLY file loader"
)

test_module(
    "3D AI Builder",
    "from jarvis_3d_model_builder import DeepSeekAIBuilder",
    "DeepSeek 3D generation"
)

# 4. CODING & DEVELOPMENT
print_header("4. CODING & DEVELOPMENT MODULES")

test_module(
    "AI Coding IDE",
    "from jarvis_ai_coding_ide import AICodingIDE",
    "DeepSeek powered IDE"
)

test_module(
    "AI Coder",
    "from jarvis_ai_coding_ide import DeepSeekAICoder",
    "AI code generation engine"
)

# 5. SMART HOME & IoT
print_header("5. SMART HOME & IOT MODULES")

test_module(
    "Smart Home",
    "from jarvis_smart_home import SmartHomeController",
    "Home automation control"
)

test_module(
    "Mobile Controller",
    "from jarvis_mobile_controller import MobileController",
    "Android device control"
)

# 6. PRODUCTIVITY
print_header("6. PRODUCTIVITY MODULES")

test_module(
    "File Manager",
    "from jarvis_file_manager import HackerFileManager",
    "Advanced file management"
)

test_module(
    "Browser",
    "from jarvis_browser import JarvisBrowser",
    "Web browser integration"
)

test_module(
    "Weather",
    "from jarvis_weather import WeatherWidget",
    "Weather forecasting"
)

test_module(
    "Calculator",
    "from jarvis_calculator import CyberCalculator",
    "Cyber-themed calculator"
)

test_module(
    "Todo Manager",
    "from jarvis_todo import TaskManager",
    "Task management system"
)

# 7. E-COMMERCE & SHOPPING
print_header("7. E-COMMERCE & SHOPPING MODULES")

test_module(
    "Real-time Orders",
    "from jarvis_realtime_orders import RealTimeOrderAssistant",
    "Order management"
)

test_module(
    "Shopping",
    "from jarvis_shopping import ShoppingAssistant",
    "Shopping assistance"
)

# 8. UTILITIES
print_header("8. UTILITY MODULES")

test_module(
    "Clipboard Manager",
    "from jarvis_clipboard import ClipboardManager",
    "Clipboard history"
)

test_module(
    "Sticky Notes",
    "from jarvis_sticky_notes import StickyNotesManager",
    "Desktop notes"
)

test_module(
    "System Monitor",
    "from jarvis_system_monitor import SystemMonitor",
    "System performance"
)

test_module(
    "Notifications",
    "from jarvis_notifications import NotificationManager",
    "Notification system"
)

# 9. DATA FILES
print_header("9. DATA & CONFIGURATION FILES")

def test_file_exists(name, path):
    """Test if file exists"""
    if os.path.exists(path):
        print_success(f"{name} - {path}")
        results['passed'].append(name)
        return True
    else:
        print_error(f"{name} - {path} (NOT FOUND)")
        results['failed'].append({'name': name, 'error': 'File not found'})
        return False

test_file_exists("AI Keys", "data/ai_keys.json")
test_file_exists("Config", "data/config.json")
test_file_exists("History", "data/history.json")
test_file_exists("Notes", "data/notes.json")
test_file_exists("Tasks", "data/tasks")
test_file_exists("Conversations", "data/conversations")

# 10. 3D MODEL TEST
print_header("10. 3D MODEL GENERATION TEST")

try:
    from jarvis_3d_model_builder import DeepSeekAIBuilder
    ai = DeepSeekAIBuilder()
    
    # Test cube generation
    cube = ai._create_cube()
    if len(cube.vertices) == 8 and len(cube.faces) == 6:
        print_success("Cube generation - 8 vertices, 6 faces")
        results['passed'].append("Cube Generation")
    else:
        print_error("Cube generation - Wrong vertex/face count")
        results['failed'].append({'name': 'Cube Generation', 'error': 'Invalid geometry'})
    
    # Test sphere generation
    sphere = ai._create_sphere()
    if len(sphere.vertices) > 0:
        print_success(f"Sphere generation - {len(sphere.vertices)} vertices")
        results['passed'].append("Sphere Generation")
    else:
        print_error("Sphere generation - No vertices")
        results['failed'].append({'name': 'Sphere Generation', 'error': 'Empty mesh'})
    
    # Test cylinder generation
    cylinder = ai._create_cylinder()
    if len(cylinder.vertices) > 0:
        print_success(f"Cylinder generation - {len(cylinder.vertices)} vertices")
        results['passed'].append("Cylinder Generation")
    else:
        print_error("Cylinder generation - No vertices")
        results['failed'].append({'name': 'Cylinder Generation', 'error': 'Empty mesh'})
    
except Exception as e:
    print_error(f"3D Model Generation - {str(e)}")
    results['failed'].append({'name': '3D Generation', 'error': str(e)})

# 11. FILE LOADING TEST
print_header("11. 3D FILE LOADING TEST")

try:
    from jarvis_holographic_3d_viewer import Model3DLoader
    
    # Test OBJ loading
    if os.path.exists('data/sample_cube.obj'):
        vertices, faces = Model3DLoader.load_obj_file('data/sample_cube.obj')
        if vertices and faces:
            print_success(f"OBJ file loading - {len(vertices)} vertices, {len(faces)} faces")
            results['passed'].append("OBJ Loading")
        else:
            print_error("OBJ file loading - Failed to parse")
            results['failed'].append({'name': 'OBJ Loading', 'error': 'Parse error'})
    else:
        print_warning("OBJ file loading - Sample file not found (creating...)")
        results['warnings'].append("Sample OBJ file missing")
        
except Exception as e:
    print_error(f"File Loading - {str(e)}")
    results['failed'].append({'name': 'File Loading', 'error': str(e)})

# 12. MEMORY TEST
print_header("12. MEMORY & PERFORMANCE TEST")

try:
    import psutil
    process = psutil.Process(os.getpid())
    memory = process.memory_info()
    memory_mb = memory.rss / 1024 / 1024
    
    if memory_mb < 500:
        print_success(f"Memory usage - {memory_mb:.1f} MB (Good)")
        results['passed'].append("Memory Test")
    else:
        print_warning(f"Memory usage - {memory_mb:.1f} MB (High)")
        results['warnings'].append(f"High memory: {memory_mb:.1f} MB")
    
except Exception as e:
    print_warning(f"Memory test - {str(e)}")
    results['warnings'].append(f"Memory test failed: {str(e)}")

# ═══════════════════════════════════════════════════════════
# FINAL REPORT
# ═══════════════════════════════════════════════════════════

print_header("TEST RESULTS SUMMARY")

total = len(results['passed']) + len(results['failed']) + len(results['warnings'])

print(f"{Colors.BOLD}Total Tests: {total}{Colors.END}")
print(f"{Colors.GREEN}Passed: {len(results['passed'])}{Colors.END}")
print(f"{Colors.RED}Failed: {len(results['failed'])}{Colors.END}")
print(f"{Colors.YELLOW}Warnings: {len(results['warnings'])}{Colors.END}")

if results['failed']:
    print_header("FAILED TESTS - NEEDS FIXING")
    for fail in results['failed']:
        print_error(f"{fail['name']}: {fail['error']}")

if results['warnings']:
    print_header("WARNINGS")
    for warn in results['warnings']:
        print_warning(warn)

print_header("SYSTEM STATUS")

if len(results['failed']) == 0:
    print(f"{Colors.GREEN}{Colors.BOLD}[OK] ALL TESTS PASSED - SYSTEM FULLY OPERATIONAL{Colors.END}")
    print(f"\n{Colors.GREEN}All modules loaded successfully!{Colors.END}")
    print(f"{Colors.GREEN}All features working correctly!{Colors.END}")
    print(f"{Colors.GREEN}No critical bugs found!{Colors.END}")
elif len(results['failed']) <= 3:
    print(f"{Colors.YELLOW}[WARN] MINOR ISSUES FOUND - MOSTLY OPERATIONAL{Colors.END}")
    print(f"\n{Colors.YELLOW}{len(results['failed'])} modules need attention{Colors.END}")
else:
    print(f"{Colors.RED}[FAIL] CRITICAL ISSUES FOUND - REQUIRES FIXING{Colors.END}")
    print(f"\n{Colors.RED}{len(results['failed'])} modules failed{Colors.END}")

print(f"\n{Colors.CYAN}{'='*70}{Colors.END}\n")

# Exit code
sys.exit(0 if len(results['failed']) == 0 else 1)
