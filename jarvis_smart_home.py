"""
JARVIS Smart Home Control Module
Control lights, fans, AC, and other smart devices via voice/text
"""

import sys
import json
import time
import requests
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))


class SmartHomeController:
    """
    Smart home device controller
    Supports: Lights, Fans, AC, TV, Speakers, Locks, Curtains, etc.
    """
    
    def __init__(self):
        self.devices = self._load_devices()
        self.device_states = {}
        self._initialize_states()
    
    def _load_devices(self):
        """Load device configuration"""
        default_devices = {
            "living_room_light": {
                "name": "Living Room Light",
                "type": "light",
                "location": "Living Room",
                "protocol": "wifi",
                "ip": "192.168.1.100"
            },
            "bedroom_light": {
                "name": "Bedroom Light",
                "type": "light",
                "location": "Bedroom",
                "protocol": "wifi",
                "ip": "192.168.1.101"
            },
            "kitchen_light": {
                "name": "Kitchen Light",
                "type": "light",
                "location": "Kitchen",
                "protocol": "wifi",
                "ip": "192.168.1.102"
            },
            "living_room_fan": {
                "name": "Living Room Fan",
                "type": "fan",
                "location": "Living Room",
                "protocol": "wifi",
                "ip": "192.168.1.103",
                "speed": 3
            },
            "bedroom_fan": {
                "name": "Bedroom Fan",
                "type": "fan",
                "location": "Bedroom",
                "protocol": "wifi",
                "ip": "192.168.1.104",
                "speed": 3
            },
            "ac_unit": {
                "name": "Air Conditioner",
                "type": "ac",
                "location": "Living Room",
                "protocol": "wifi",
                "ip": "192.168.1.105",
                "temperature": 24,
                "mode": "cool"
            },
            "smart_tv": {
                "name": "Smart TV",
                "type": "tv",
                "location": "Living Room",
                "protocol": "wifi",
                "ip": "192.168.1.106"
            },
            "front_door": {
                "name": "Front Door Lock",
                "type": "lock",
                "location": "Entrance",
                "protocol": "wifi",
                "ip": "192.168.1.107"
            },
            "smart_speaker": {
                "name": "Smart Speaker",
                "type": "speaker",
                "location": "Living Room",
                "protocol": "wifi",
                "ip": "192.168.1.108",
                "volume": 50
            }
        }
        
        # Try to load custom config
        config_file = Path(__file__).parent / "data" / "smart_home_devices.json"
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        return default_devices
    
    def _initialize_states(self):
        """Initialize device states (all off by default)"""
        for device_id, device in self.devices.items():
            self.device_states[device_id] = {
                "on": False,
                "brightness": 100 if device["type"] == "light" else None,
                "speed": device.get("speed", 3) if device["type"] == "fan" else None,
                "temperature": device.get("temperature", 24) if device["type"] == "ac" else None,
                "mode": device.get("mode", "cool") if device["type"] == "ac" else None,
                "volume": device.get("volume", 50) if device["type"] == "speaker" else None,
                "locked": True if device["type"] == "lock" else None
            }
    
    def execute_command(self, command: str) -> str:
        """
        Execute smart home command
        
        Commands:
        - "turn on [device/location]"
        - "turn off [device/location]"
        - "set [device] brightness to [level]"
        - "set [device] speed to [level]"
        - "set [device] temperature to [temp]"
        - "set [device] volume to [level]"
        - "lock [device]"
        - "unlock [device]"
        - "status [device/location]"
        - "status all"
        """
        command_lower = command.lower().strip()
        
        # Turn ON
        if "turn on" in command_lower or "switch on" in command_lower or "power on" in command_lower:
            return self._handle_turn_on(command_lower)
        
        # Turn OFF
        if "turn off" in command_lower or "switch off" in command_lower or "power off" in command_lower:
            return self._handle_turn_off(command_lower)
        
        # Set brightness
        if "brightness" in command_lower:
            return self._handle_brightness(command_lower)
        
        # Set speed (fan)
        if "speed" in command_lower and "fan" in command_lower:
            return self._handle_fan_speed(command_lower)
        
        # Set temperature (AC)
        if "temperature" in command_lower or "temp" in command_lower:
            return self._handle_temperature(command_lower)
        
        # Set volume
        if "volume" in command_lower:
            return self._handle_volume(command_lower)
        
        # Lock/Unlock
        if "lock" in command_lower:
            return self._handle_lock(command_lower, lock=True)
        if "unlock" in command_lower:
            return self._handle_lock(command_lower, lock=False)
        
        # Status
        if "status" in command_lower:
            return self._handle_status(command_lower)
        
        # All off
        if "all off" in command_lower or "everything off" in command_lower:
            return self._handle_all_off()
        
        # All on
        if "all on" in command_lower or "everything on" in command_lower:
            return self._handle_all_on()
        
        return f"Sorry, I don't understand that smart home command. Try: 'turn on lights', 'set AC temperature', or 'status all'"
    
    def _find_device(self, search_term: str):
        """Find device by name or location"""
        search_term = search_term.lower()
        
        # Exact match by device ID
        if search_term in self.devices:
            return search_term, self.devices[search_term]
        
        # Search by name or location
        for device_id, device in self.devices.items():
            if search_term in device["name"].lower() or search_term in device["location"].lower() or search_term in device["type"].lower():
                return device_id, device
        
        return None, None
    
    def _handle_turn_on(self, command: str) -> str:
        """Handle turn on command"""
        # Extract device name
        device_search = command.replace("turn on", "").replace("switch on", "").replace("power on", "").strip()
        
        if not device_search or device_search in ["all", "everything"]:
            return self._handle_all_on()
        
        device_id, device = self._find_device(device_search)
        
        if not device_id:
            return f"Device '{device_search}' not found. Available devices: {', '.join([d['name'] for d in self.devices.values()])}"
        
        # Turn on device
        self.device_states[device_id]["on"] = True
        
        # In real implementation, send command to device
        # self._send_device_command(device_id, "on")
        
        return f"✅ {device['name']} turned ON"
    
    def _handle_turn_off(self, command: str) -> str:
        """Handle turn off command"""
        device_search = command.replace("turn off", "").replace("switch off", "").replace("power off", "").strip()
        
        if not device_search or device_search in ["all", "everything"]:
            return self._handle_all_off()
        
        device_id, device = self._find_device(device_search)
        
        if not device_id:
            return f"Device '{device_search}' not found."
        
        # Turn off device
        self.device_states[device_id]["on"] = False
        
        return f"✅ {device['name']} turned OFF"
    
    def _handle_brightness(self, command: str) -> str:
        """Handle brightness control"""
        # Extract device and brightness level
        try:
            parts = command.split()
            brightness = None
            device_search = ""
            
            for i, part in enumerate(parts):
                if "brightness" in part.lower() and i + 2 < len(parts):
                    # Try to get number after "to"
                    if parts[i+1].lower() == "to":
                        brightness = int(parts[i+2])
                        device_search = " ".join(parts[:i])
                        break
            
            if not brightness:
                return "Please specify brightness level (0-100)"
            
            device_id, device = self._find_device(device_search)
            
            if not device_id or device["type"] != "light":
                return "Light device not found"
            
            brightness = max(0, min(100, brightness))
            self.device_states[device_id]["on"] = True
            self.device_states[device_id]["brightness"] = brightness
            
            return f"✅ {device['name']} brightness set to {brightness}%"
            
        except Exception as e:
            return f"Error setting brightness: {str(e)}"
    
    def _handle_fan_speed(self, command: str) -> str:
        """Handle fan speed control"""
        try:
            parts = command.split()
            speed = None
            device_search = ""
            
            for i, part in enumerate(parts):
                if "speed" in part.lower() and i + 2 < len(parts):
                    if parts[i+1].lower() == "to":
                        speed = int(parts[i+2])
                        device_search = " ".join(parts[:i])
                        break
            
            if not speed:
                return "Please specify fan speed (1-5)"
            
            device_id, device = self._find_device(device_search)
            
            if not device_id or device["type"] != "fan":
                return "Fan device not found"
            
            speed = max(1, min(5, speed))
            self.device_states[device_id]["on"] = True
            self.device_states[device_id]["speed"] = speed
            
            return f"✅ {device['name']} speed set to {speed}/5"
            
        except Exception as e:
            return f"Error setting fan speed: {str(e)}"
    
    def _handle_temperature(self, command: str) -> str:
        """Handle AC temperature control"""
        try:
            parts = command.split()
            temp = None
            device_search = ""
            
            for i, part in enumerate(parts):
                if "temperature" in part.lower() or "temp" in part.lower():
                    if i + 2 < len(parts) and parts[i+1].lower() == "to":
                        temp = int(parts[i+2])
                        device_search = " ".join(parts[:i])
                    elif i + 1 < len(parts):
                        temp = int(parts[i+1])
                        device_search = " ".join(parts[:i])
                    break
            
            if not temp:
                return "Please specify temperature (16-30°C)"
            
            device_id, device = self._find_device(device_search)
            
            if not device_id or device["type"] != "ac":
                return "AC device not found"
            
            temp = max(16, min(30, temp))
            self.device_states[device_id]["on"] = True
            self.device_states[device_id]["temperature"] = temp
            
            return f"✅ AC temperature set to {temp}°C"
            
        except Exception as e:
            return f"Error setting temperature: {str(e)}"
    
    def _handle_volume(self, command: str) -> str:
        """Handle volume control"""
        try:
            parts = command.split()
            volume = None
            device_search = ""
            
            for i, part in enumerate(parts):
                if "volume" in part.lower() and i + 2 < len(parts):
                    if parts[i+1].lower() == "to":
                        volume = int(parts[i+2])
                        device_search = " ".join(parts[:i])
                    break
            
            if not volume:
                return "Please specify volume level (0-100)"
            
            device_id, device = self._find_device(device_search)
            
            if not device_id or device["type"] != "speaker":
                return "Speaker device not found"
            
            volume = max(0, min(100, volume))
            self.device_states[device_id]["on"] = True
            self.device_states[device_id]["volume"] = volume
            
            return f"✅ {device['name']} volume set to {volume}%"
            
        except Exception as e:
            return f"Error setting volume: {str(e)}"
    
    def _handle_lock(self, command: str, lock: bool) -> str:
        """Handle door lock/unlock"""
        device_search = command.replace("lock", "").replace("unlock", "").strip()
        
        device_id, device = self._find_device(device_search)
        
        if not device_id or device["type"] != "lock":
            return "Lock device not found"
        
        self.device_states[device_id]["locked"] = lock
        
        action = "LOCKED" if lock else "UNLOCKED"
        return f"✅ {device['name']} {action}"
    
    def _handle_status(self, command: str) -> str:
        """Handle device status query"""
        if "all" in command:
            return self._get_all_status()
        
        device_search = command.replace("status", "").strip()
        device_id, device = self._find_device(device_search)
        
        if not device_id:
            return "Device not found"
        
        return self._get_device_status(device_id, device)
    
    def _get_device_status(self, device_id: str, device: dict) -> str:
        """Get status of specific device"""
        state = self.device_states[device_id]
        status = f"📊 {device['name']} ({device['location']})\n"
        status += f"   Power: {'ON' if state['on'] else 'OFF'}\n"
        
        if state.get("brightness") is not None:
            status += f"   Brightness: {state['brightness']}%\n"
        if state.get("speed") is not None:
            status += f"   Speed: {state['speed']}/5\n"
        if state.get("temperature") is not None:
            status += f"   Temperature: {state['temperature']}°C\n"
        if state.get("volume") is not None:
            status += f"   Volume: {state['volume']}%\n"
        if state.get("locked") is not None:
            status += f"   Status: {'LOCKED' if state['locked'] else 'UNLOCKED'}\n"
        
        return status
    
    def _get_all_status(self) -> str:
        """Get status of all devices"""
        status = "🏠 SMART HOME STATUS\n"
        status += "=" * 40 + "\n"
        
        for device_id, device in self.devices.items():
            state = self.device_states[device_id]
            icon = "🟢" if state["on"] else "⚫"
            status += f"{icon} {device['name']}: {'ON' if state['on'] else 'OFF'}\n"
        
        return status
    
    def _handle_all_on(self) -> str:
        """Turn on all devices"""
        for device_id in self.devices:
            self.device_states[device_id]["on"] = True
        
        return "✅ All devices turned ON"
    
    def _handle_all_off(self) -> str:
        """Turn off all devices"""
        for device_id in self.devices:
            self.device_states[device_id]["on"] = False
        
        return "✅ All devices turned OFF"
    
    def get_devices_list(self) -> list:
        """Get list of all devices"""
        return list(self.devices.values())
    
    def save_configuration(self):
        """Save device configuration"""
        config_file = Path(__file__).parent / "data" / "smart_home_devices.json"
        with open(config_file, 'w') as f:
            json.dump(self.devices, f, indent=2)


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS Smart Home Control - Test Mode")
    print("=" * 60)
    
    controller = SmartHomeController()
    
    print(f"\nLoaded {len(controller.devices)} devices:")
    for device_id, device in controller.devices.items():
        print(f"  - {device['name']} ({device['type']})")
    
    print("\n" + "=" * 60)
    print("Test Commands (or type your own):")
    print("1. turn on living room light")
    print("2. turn off bedroom light")
    print("3. set AC temperature to 22")
    print("4. set fan speed to 3")
    print("5. status all")
    print("6. all off")
    print("=" * 60)
    
    # Run test commands
    test_commands = [
        "turn on living room light",
        "turn on bedroom fan",
        "set AC temperature to 22",
        "status all",
        "all off"
    ]
    
    print("\nRunning test commands...\n")
    for cmd in test_commands:
        print(f"> {cmd}")
        result = controller.execute_command(cmd)
        print(f"  {result}\n")
