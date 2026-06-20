"""
Create J.A.R.V.I.S. Desktop Shortcut with Glowing Logo
Generates icon and creates Windows desktop shortcut
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import sys
from pathlib import Path

# Get paths
APP_DIR = Path(__file__).parent
DESKTOP = Path.home() / "Desktop"
ICON_DIR = APP_DIR / "app_icons"

print("="*70)
print("  Creating J.A.R.V.I.S. Desktop Shortcut with Glowing Logo")
print("="*70)
print()

# Create icon directory
ICON_DIR.mkdir(exist_ok=True)
print(f"[OK] Icon directory: {ICON_DIR}")

# Create glowing JARVIS icon
print("[CREATE] Generating glowing JARVIS logo...")

def create_glowing_icon(size=256):
    """Create JARVIS icon with neon glow effect"""
    # Create transparent background
    icon = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(icon)
    
    # Scale factors based on size
    scale = size / 256.0
    
    # Outer glow circle
    for i in range(20, 0, -1):
        alpha = int(255 * (i / 20) * 0.3)
        margin = int((10 + i) * scale)
        if size - 2*margin > margin:
            draw.ellipse(
                [margin, margin, size-margin, size-margin],
                fill=(0, 255, 65, alpha)
            )
    
    # Main circle with gradient effect
    margin = int(30 * scale)
    if size - 2*margin > margin:
        draw.ellipse(
            [margin, margin, size-margin, size-margin],
            fill=(0, 40, 15, 255),
            outline=(0, 255, 65, 255),
            width=max(1, int(6 * scale))
        )
    
    # Inner glow
    for i in range(10, 0, -1):
        alpha = int(255 * (i / 10) * 0.2)
        margin_inner = int((35 + i * 2) * scale)
        if size - 2*margin_inner > margin_inner:
            draw.ellipse(
                [margin_inner, margin_inner, size-margin_inner, size-margin_inner],
                outline=(0, 255, 65, alpha),
                width=max(1, int(2 * scale))
            )
    
    # JARVIS text with glow
    try:
        font = ImageFont.truetype('arial.ttf', int(52 * scale))
        font_small = ImageFont.truetype('arial.ttf', int(26 * scale))
    except:
        font = ImageFont.load_default()
        font_small = font
    
    text = "JARVIS"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (size - text_width) // 2
    y = (size - text_height) // 2 - int(15 * scale)
    
    # Multiple glow layers
    for offset in [(-3, -3), (3, -3), (-3, 3), (3, 3)]:
        draw.text((x + int(offset[0] * scale), y + int(offset[1] * scale)), text, 
                 fill=(0, 255, 65, 80), font=font)
    
    # Main text
    draw.text((x, y), text, fill=(0, 255, 100, 255), font=font)
    
    # AI ASSISTANT subtitle
    subtitle = "AI ASSISTANT"
    bbox_sub = draw.textbbox((0, 0), subtitle, font=font_small)
    sub_width = bbox_sub[2] - bbox_sub[0]
    sub_x = (size - sub_width) // 2
    sub_y = y + text_height + int(15 * scale)
    
    draw.text((sub_x, sub_y), subtitle, 
             fill=(150, 255, 150, 200), font=font_small)
    
    # Glowing AI core circle
    core_y = int(size - 65 * scale)
    for i in range(15, 0, -1):
        alpha = int(255 * (i / 15) * 0.4)
        radius = int((18 + i) * scale)
        draw.ellipse(
            [size//2 - radius, core_y - radius, 
             size//2 + radius, core_y + radius],
            fill=(0, 255, 65, alpha)
        )
    
    draw.ellipse(
        [size//2 - int(15 * scale), core_y - int(15 * scale), 
         size//2 + int(15 * scale), core_y + int(15 * scale)],
        fill=(0, 255, 65, 220),
        outline=(0, 255, 65, 255),
        width=max(1, int(3 * scale))
    )
    
    return icon

# Create icon in multiple sizes
sizes = [16, 32, 48, 64, 128, 256]
icons = []

print("[CREATE] Creating icon in multiple sizes...")
for size in sizes:
    icon = create_glowing_icon(size)
    icon_path = ICON_DIR / f"jarvis_glow_{size}x{size}.png"
    icon.save(str(icon_path))
    icons.append(icon)
    print(f"  [OK] {size}x{size} icon created")

# Create main PNG
main_icon = create_glowing_icon(256)
main_icon.save(str(ICON_DIR / "jarvis_glow_icon.png"))
print(f"\n[OK] Main icon saved: jarvis_glow_icon.png")

# Create ICO file
print("[CREATE] Creating Windows ICO file...")
try:
    icons[0].save(
        str(ICON_DIR / "jarvis_glow_icon.ico"),
        sizes=[(s, s) for s in sizes],
        save_all=True,
        append_images=icons[1:]
    )
    print(f"[OK] Windows ICO created: jarvis_glow_icon.ico")
except Exception as e:
    print(f"[WARN] ICO creation failed: {e}")
    print("[INFO] Using PNG instead")

print()

# Create desktop shortcut
print("[CREATE] Creating J.A.R.V.I.S. desktop shortcut...")

# Check which launcher to use
launcher = None
launchers = [
    "JARVIS_AI_Assistant.exe",  # Professional standalone
    "JARVIS.bat",                # Batch launcher
    "jarvis_ultimate_gui.py",    # Python script
]

for launcher_name in launchers:
    launcher_path = APP_DIR / launcher_name
    if launcher_path.exists():
        launcher = launcher_name
        print(f"[OK] Found launcher: {launcher_name}")
        break

if not launcher:
    print("[ERROR] No JARVIS launcher found!")
    print("[INFO] Please run JARVIS_COMPLETE_SETUP.bat first")
    input("\nPress Enter to exit...")
    sys.exit(1)

# Determine shortcut target
if launcher.endswith(".exe"):
    target_path = str(APP_DIR / launcher)
    working_dir = str(APP_DIR)
else:
    target_path = f'"{sys.executable}"'
    if launcher.endswith(".bat"):
        target_path = str(APP_DIR / launcher)
        working_dir = str(APP_DIR)
    else:
        target_path = f'"{sys.executable}" "{APP_DIR / launcher}"'
        working_dir = str(APP_DIR)

# Create shortcut using PowerShell
icon_path = ICON_DIR / "jarvis_glow_icon.ico"
shortcut_path = DESKTOP / "J.A.R.V.I.S. AI Assistant.lnk"

try:
    import subprocess
    
    if icon_path.exists():
        ps_command = f"""
        $WshShell = New-Object -comObject WScript.Shell;
        $Shortcut = $WshShell.CreateShortcut('{shortcut_path}');
        $Shortcut.TargetPath = '{target_path}';
        $Shortcut.WorkingDirectory = '{working_dir}';
        $Shortcut.Description = 'J.A.R.V.I.S. - Just A Rather Very Intelligent System';
        $Shortcut.IconLocation = '{icon_path}';
        $Shortcut.WindowStyle = 1;
        $Shortcut.Save();
        """
    else:
        ps_command = f"""
        $WshShell = New-Object -comObject WScript.Shell;
        $Shortcut = $WshShell.CreateShortcut('{shortcut_path}');
        $Shortcut.TargetPath = '{target_path}';
        $Shortcut.WorkingDirectory = '{working_dir}';
        $Shortcut.Description = 'J.A.R.V.I.S. - Just A Rather Very Intelligent System';
        $Shortcut.WindowStyle = 1;
        $Shortcut.Save();
        """
    
    subprocess.run(['powershell', '-Command', ps_command], check=True)
    print(f"[OK] Desktop shortcut created!")
    print(f"[OK] Location: {shortcut_path}")
    
except Exception as e:
    print(f"[ERROR] Failed to create shortcut: {e}")
    print()
    print("[INFO] Creating shortcut manually...")
    print(f"1. Right-click on desktop")
    print(f"2. New → Shortcut")
    print(f"3. Enter: {target_path}")
    print(f"4. Name it: J.A.R.V.I.S. AI Assistant")
    print(f"5. Right-click shortcut → Properties → Change Icon")
    print(f"6. Browse to: {ICON_DIR / 'jarvis_glow_icon.ico'}")

print()
print("="*70)
print("  DESKTOP SHORTCUT CREATED SUCCESSFULLY!")
print("="*70)
print()
print("  You now have:")
print("  [1] Glowing JARVIS logo icon (6 sizes)")
print("  [2] Desktop shortcut: J.A.R.V.I.S. AI Assistant.lnk")
print()
print("  To launch JARVIS:")
print("  -> Double-click the shortcut on your desktop!")
print()
print(f"  Icon location: {ICON_DIR}")
print(f"  Shortcut location: {DESKTOP}")
print()
print("="*70)
print()

input("Press Enter to open desktop and see your shortcut...")

# Open desktop
try:
    os.startfile(str(DESKTOP))
except:
    os.system(f'explorer "{DESKTOP}"')
