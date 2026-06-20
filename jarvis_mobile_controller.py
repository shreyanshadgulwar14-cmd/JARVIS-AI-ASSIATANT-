"""
JARVIS Mobile Phone Controller
Control your smartphone from JARVIS via WiFi/USB
"""

import subprocess
import json
import os
from datetime import datetime
from pathlib import Path

class MobileController:
    """Control mobile phone via ADB (Android) or network"""
    
    def __init__(self):
        self.device_connected = False
        self.device_info = {}
        self.phone_data = {
            "files": [],
            "apps": [],
            "battery": {},
            "storage": {},
            "contacts": [],
            "messages": [],
            "notifications": []
        }
        
        # Check if ADB is available
        self.adb_available = self._check_adb()
        
        if self.adb_available:
            self._connect_device()
    
    def _check_adb(self) -> bool:
        """Check if ADB is installed"""
        try:
            result = subprocess.run(
                ["adb", "version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except:
            return False
    
    def _connect_device(self):
        """Connect to mobile device via ADB"""
        if not self.adb_available:
            return
        
        try:
            # Check connected devices
            result = subprocess.run(
                ["adb", "devices"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if "device" in result.stdout:
                self.device_connected = True
                self._get_device_info()
        except Exception as e:
            print(f"ADB connection error: {e}")
    
    def _get_device_info(self):
        """Get device information"""
        if not self.device_connected:
            return
        
        try:
            # Get device model
            model = subprocess.run(
                ["adb", "shell", "getprop", "ro.product.model"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Get Android version
            version = subprocess.run(
                ["adb", "shell", "getprop", "ro.build.version.release"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Get battery info
            battery = subprocess.run(
                ["adb", "shell", "dumpsys", "battery"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            self.device_info = {
                "model": model.stdout.strip(),
                "android_version": version.stdout.strip(),
                "battery_info": battery.stdout,
                "connected_at": datetime.now().isoformat()
            }
        except:
            pass
    
    def execute_command(self, command: str) -> str:
        """Execute mobile control command"""
        cmd_lower = command.lower()
        
        # Check connection first
        if not self.device_connected and not cmd_lower.startswith("connect"):
            return "⚠️ Phone not connected!\n\nConnect your phone first:\n1. Enable USB debugging on phone\n2. Connect via USB cable\n3. Say 'connect phone'\n\nOR use WiFi:\nSay 'connect phone via wifi [IP]'"
        
        # Route commands
        if "connect" in cmd_lower:
            return self._connect_phone(command)
        
        elif "battery" in cmd_lower:
            return self._get_battery_status()
        
        elif "screenshot" in cmd_lower or "screen" in cmd_lower:
            return self._take_screenshot()
        
        elif "files" in cmd_lower or "list" in cmd_lower:
            return self._list_files(command)
        
        elif "download" in cmd_lower or "pull" in cmd_lower:
            return self._download_file(command)
        
        elif "upload" in cmd_lower or "push" in cmd_lower:
            return self._upload_file(command)
        
        elif "apps" in cmd_lower or "applications" in cmd_lower:
            return self._list_apps()
        
        elif "install" in cmd_lower:
            return self._install_app(command)
        
        elif "uninstall" in cmd_lower:
            return self._uninstall_app(command)
        
        elif "notification" in cmd_lower:
            return self._get_notifications()
        
        elif "message" in cmd_lower or "sms" in cmd_lower:
            return self._send_sms(command)
        
        elif "call" in cmd_lower:
            return self._make_call(command)
        
        elif "wifi" in cmd_lower:
            return self._control_wifi(command)
        
        elif "bluetooth" in cmd_lower:
            return self._control_bluetooth(command)
        
        elif "volume" in cmd_lower:
            return self._control_volume(command)
        
        elif "brightness" in cmd_lower:
            return self._control_brightness(command)
        
        elif "location" in cmd_lower or "gps" in cmd_lower:
            return self._get_location()
        
        elif "storage" in cmd_lower:
            return self._get_storage_info()
        
        elif "reboot" in cmd_lower:
            return self._reboot_phone()
        
        elif "status" in cmd_lower:
            return self._phone_status()
        
        else:
            return self._get_help()
    
    def _connect_phone(self, command: str) -> str:
        """Connect to phone"""
        cmd_lower = command.lower()
        
        if "wifi" in cmd_lower or "tcpip" in cmd_lower:
            # WiFi connection
            try:
                # Extract IP address
                parts = cmd_lower.split()
                ip_address = None
                for part in parts:
                    if part.replace(".", "").isdigit():
                        ip_address = part
                        break
                
                if not ip_address:
                    return "Please provide phone's IP address. Example: 'connect phone via wifi 192.168.1.100'"
                
                # Connect via WiFi
                subprocess.run(
                    ["adb", "connect", ip_address],
                    capture_output=True,
                    timeout=10
                )
                
                self.device_connected = True
                self._get_device_info()
                
                return f"✅ Connected to phone via WiFi!\n📱 IP: {ip_address}"
            except Exception as e:
                return f"❌ WiFi connection failed: {str(e)}"
        
        else:
            # USB connection
            if not self.adb_available:
                return "❌ ADB not installed!\n\nInstall ADB:\n1. Download from: https://developer.android.com/studio/releases/platform-tools\n2. Add to PATH\n3. Restart JARVIS"
            
            try:
                subprocess.run(
                    ["adb", "kill-server"],
                    capture_output=True,
                    timeout=5
                )
                
                subprocess.run(
                    ["adb", "start-server"],
                    capture_output=True,
                    timeout=5
                )
                
                result = subprocess.run(
                    ["adb", "devices"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if "device" in result.stdout:
                    self.device_connected = True
                    self._get_device_info()
                    return "✅ Phone connected via USB!\n📱 Ready to control"
                else:
                    return "❌ No phone detected!\n\nPlease:\n1. Enable USB debugging on phone\n2. Connect USB cable\n3. Allow USB debugging prompt on phone\n4. Try again"
            except Exception as e:
                return f"❌ USB connection failed: {str(e)}"
    
    def _get_battery_status(self) -> str:
        """Get phone battery status"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            battery = subprocess.run(
                ["adb", "shell", "dumpsys", "battery"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Parse battery info
            lines = battery.stdout.split("\n")
            level = "Unknown"
            status = "Unknown"
            health = "Unknown"
            
            for line in lines:
                if "level" in line:
                    level = line.split(":")[1].strip()
                elif "status" in line:
                    status = line.split(":")[1].strip()
                elif "health" in line:
                    health = line.split(":")[1].strip()
            
            return f"🔋 BATTERY STATUS\n{'='*40}\n📊 Level: {level}%\n⚡ Status: {status}\n💚 Health: {health}"
        except Exception as e:
            return f"❌ Error getting battery: {str(e)}"
    
    def _take_screenshot(self) -> str:
        """Take phone screenshot"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            # Take screenshot on phone
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            phone_path = f"/sdcard/screenshot_{timestamp}.png"
            local_path = f"screenshot_phone_{timestamp}.png"
            
            subprocess.run(
                ["adb", "shell", "screencap", "-p", phone_path],
                capture_output=True,
                timeout=10
            )
            
            # Download to computer
            subprocess.run(
                ["adb", "pull", phone_path, local_path],
                capture_output=True,
                timeout=10
            )
            
            # Clean up phone
            subprocess.run(
                ["adb", "shell", "rm", phone_path],
                capture_output=True,
                timeout=5
            )
            
            return f"📸 SCREENSHOT CAPTURED\n{'='*40}\n💾 Saved as: {local_path}\n📱 From: {self.device_info.get('model', 'Phone')}"
        except Exception as e:
            return f"❌ Screenshot failed: {str(e)}"
    
    def _list_files(self, command: str) -> str:
        """List files on phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        # Default path
        path = "/sdcard"
        if "download" in command.lower():
            path = "/sdcard/Download"
        elif "dcim" in command.lower() or "photo" in command.lower():
            path = "/sdcard/DCIM"
        elif "document" in command.lower():
            path = "/sdcard/Documents"
        
        try:
            result = subprocess.run(
                ["adb", "shell", "ls", "-la", path],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                files = result.stdout.strip().split("\n")
                file_count = len(files) - 1  # Exclude total line
                
                response = f"📁 FILES IN {path}\n{'='*40}\n"
                response += f"📊 Total: {file_count} items\n\n"
                
                # Show first 10 files
                for f in files[:11]:
                    response += f"   {f}\n"
                
                if file_count > 10:
                    response += f"\n... and {file_count - 10} more items"
                
                return response
            else:
                return f"❌ Cannot access {path}"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def _download_file(self, command: str) -> str:
        """Download file from phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        # Extract file path (simplified)
        # This is a basic implementation
        return "📥 DOWNLOAD MODE\nPlease specify the file path on your phone.\nExample: 'download /sdcard/Download/file.pdf'"
    
    def _upload_file(self, command: str) -> str:
        """Upload file to phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        return "📤 UPLOAD MODE\nPlease specify the file to upload.\nExample: 'upload document.pdf to /sdcard/Documents'"
    
    def _list_apps(self) -> str:
        """List installed apps"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            result = subprocess.run(
                ["adb", "shell", "pm", "list", "packages", "-3"],  # -3 for 3rd party only
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                packages = result.stdout.strip().split("\n")
                app_count = len(packages)
                
                response = f"📱 INSTALLED APPS\n{'='*40}\n"
                response += f"📊 Total: {app_count} apps\n\n"
                
                # Show first 15 apps
                for pkg in packages[:15]:
                    app_name = pkg.replace("package:", "")
                    response += f"   • {app_name}\n"
                
                if app_count > 15:
                    response += f"\n... and {app_count - 15} more apps"
                
                return response
            else:
                return "❌ Cannot list apps"
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def _install_app(self, command: str) -> str:
        """Install APK on phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        return "📦 INSTALL MODE\nPlease provide APK file path.\nExample: 'install app.apk'"
    
    def _uninstall_app(self, command: str) -> str:
        """Uninstall app from phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        return "🗑️ UNINSTALL MODE\nPlease provide package name.\nExample: 'uninstall com.example.app'"
    
    def _get_notifications(self) -> str:
        """Get phone notifications"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            result = subprocess.run(
                ["adb", "shell", "dumpsys", "notification"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return f"🔔 PHONE NOTIFICATIONS\n{'='*40}\nNotification dump retrieved.\nCheck device for active notifications."
        except:
            return "❌ Cannot retrieve notifications"
    
    def _send_sms(self, command: str) -> str:
        """Send SMS from phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        return "📱 SMS MODE\nPlease provide phone number and message.\nExample: 'send SMS to +1234567890: Hello!'"
    
    def _make_call(self, command: str) -> str:
        """Make phone call"""
        if not self.device_connected:
            return "Phone not connected"
        
        return "📞 CALL MODE\nPlease provide phone number.\nExample: 'call +1234567890'"
    
    def _control_wifi(self, command: str) -> str:
        """Control WiFi"""
        if not self.device_connected:
            return "Phone not connected"
        
        cmd_lower = command.lower()
        
        try:
            if "on" in cmd_lower or "enable" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "svc", "wifi", "enable"],
                    capture_output=True,
                    timeout=5
                )
                return "✅ WiFi enabled on phone"
            elif "off" in cmd_lower or "disable" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "svc", "wifi", "disable"],
                    capture_output=True,
                    timeout=5
                )
                return "✅ WiFi disabled on phone"
            else:
                return "Say 'wifi on' or 'wifi off'"
        except Exception as e:
            return f"❌ WiFi control failed: {str(e)}"
    
    def _control_bluetooth(self, command: str) -> str:
        """Control Bluetooth"""
        if not self.device_connected:
            return "Phone not connected"
        
        cmd_lower = command.lower()
        
        try:
            if "on" in cmd_lower or "enable" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "settings", "put", "global", "bluetooth_on", "1"],
                    capture_output=True,
                    timeout=5
                )
                return "✅ Bluetooth enabled"
            elif "off" in cmd_lower or "disable" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "settings", "put", "global", "bluetooth_on", "0"],
                    capture_output=True,
                    timeout=5
                )
                return "✅ Bluetooth disabled"
            else:
                return "Say 'bluetooth on' or 'bluetooth off'"
        except Exception as e:
            return f"❌ Bluetooth control failed: {str(e)}"
    
    def _control_volume(self, command: str) -> str:
        """Control phone volume"""
        if not self.device_connected:
            return "Phone not connected"
        
        cmd_lower = command.lower()
        
        try:
            if "up" in cmd_lower or "increase" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "input", "keyevent", "KEYCODE_VOLUME_UP"],
                    capture_output=True,
                    timeout=5
                )
                return "🔊 Volume increased"
            elif "down" in cmd_lower or "decrease" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "input", "keyevent", "KEYCODE_VOLUME_DOWN"],
                    capture_output=True,
                    timeout=5
                )
                return "🔉 Volume decreased"
            elif "mute" in cmd_lower or "silent" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "input", "keyevent", "KEYCODE_VOLUME_MUTE"],
                    capture_output=True,
                    timeout=5
                )
                return "🔇 Phone muted"
            else:
                return "Say 'volume up', 'volume down', or 'mute'"
        except Exception as e:
            return f"❌ Volume control failed: {str(e)}"
    
    def _control_brightness(self, command: str) -> str:
        """Control screen brightness"""
        if not self.device_connected:
            return "Phone not connected"
        
        cmd_lower = command.lower()
        
        try:
            if "max" in cmd_lower or "high" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "settings", "put", "system", "screen_brightness", "255"],
                    capture_output=True,
                    timeout=5
                )
                return "☀️ Brightness set to maximum"
            elif "min" in cmd_lower or "low" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "settings", "put", "system", "screen_brightness", "0"],
                    capture_output=True,
                    timeout=5
                )
                return "🌙 Brightness set to minimum"
            elif "medium" in cmd_lower or "half" in cmd_lower:
                subprocess.run(
                    ["adb", "shell", "settings", "put", "system", "screen_brightness", "127"],
                    capture_output=True,
                    timeout=5
                )
                return "🌓 Brightness set to medium"
            else:
                return "Say 'brightness max', 'brightness min', or 'brightness medium'"
        except Exception as e:
            return f"❌ Brightness control failed: {str(e)}"
    
    def _get_location(self) -> str:
        """Get phone location"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            result = subprocess.run(
                ["adb", "shell", "dumpsys", "location"],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            return f"📍 LOCATION INFO\n{'='*40}\nLocation services info retrieved.\nCheck phone for GPS coordinates."
        except:
            return "❌ Cannot get location"
    
    def _get_storage_info(self) -> str:
        """Get phone storage info"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            result = subprocess.run(
                ["adb", "shell", "df"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            return f"💾 STORAGE INFO\n{'='*40}\n{result.stdout}"
        except:
            return "❌ Cannot get storage info"
    
    def _reboot_phone(self) -> str:
        """Reboot phone"""
        if not self.device_connected:
            return "Phone not connected"
        
        try:
            subprocess.run(
                ["adb", "reboot"],
                capture_output=True,
                timeout=5
            )
            return "🔄 Phone is rebooting..."
        except Exception as e:
            return f"❌ Reboot failed: {str(e)}"
    
    def _phone_status(self) -> str:
        """Get phone status"""
        if not self.device_connected:
            return "❌ Phone not connected"
        
        response = f"📱 PHONE STATUS\n{'='*40}\n"
        response += f"✅ Status: Connected\n"
        response += f"🔧 Connection: {'WiFi' if 'tcpip' in str(self.device_info) else 'USB'}\n"
        
        if self.device_info:
            response += f"\n📋 Device Info:\n"
            response += f"   • Model: {self.device_info.get('model', 'Unknown')}\n"
            response += f"   • Android: {self.device_info.get('android_version', 'Unknown')}\n"
            response += f"   • Connected: {self.device_info.get('connected_at', 'Unknown')}\n"
        
        response += f"\n💡 Commands:\n"
        response += f"   - 'battery' - Check battery\n"
        response += f"   - 'screenshot' - Take screenshot\n"
        response += f"   - 'list apps' - Show installed apps\n"
        response += f"   - 'list files' - Browse files\n"
        response += f"   - 'volume up/down' - Control volume\n"
        response += f"   - 'wifi on/off' - Toggle WiFi\n"
        response += f"   - 'brightness max/min' - Screen brightness\n"
        
        return response
    
    def _get_help(self) -> str:
        """Get help for mobile control"""
        return """📱 MOBILE PHONE CONTROLLER
========================================

🔌 CONNECTION:
   • connect phone - Connect via USB
   • connect phone via wifi [IP] - WiFi
   • phone status - Show status

📊 INFORMATION:
   • battery - Check battery level
   • storage - Check storage space
   • list apps - Installed applications
   • list files - Browse phone files
   • location - GPS location
   • notifications - View notifications

📸 MEDIA:
   • screenshot - Take phone screenshot
   • download [file] - Download from phone
   • upload [file] - Upload to phone

🔧 CONTROLS:
   • volume up/down/mute - Sound control
   • brightness max/min/medium - Screen
   • wifi on/off - Toggle WiFi
   • bluetooth on/off - Toggle Bluetooth

📱 ACTIONS:
   • send SMS to [number]: [message]
   • call [number] - Make phone call
   • install [apk] - Install app
   • uninstall [package] - Remove app
   • reboot - Reboot phone

💡 SETUP:
1. Install ADB on computer
2. Enable USB debugging on phone
3. Connect via USB or WiFi
4. Start controlling!"""


if __name__ == "__main__":
    print("JARVIS Mobile Controller")
    print("="*50)
    
    controller = MobileController()
    
    if controller.adb_available:
        print("✅ ADB is available")
        if controller.device_connected:
            print(f"✅ Phone connected: {controller.device_info.get('model', 'Unknown')}")
        else:
            print("⚠️ No phone connected")
            print("Say 'connect phone' to connect")
    else:
        print("❌ ADB not installed")
        print("Install ADB to use mobile control")
