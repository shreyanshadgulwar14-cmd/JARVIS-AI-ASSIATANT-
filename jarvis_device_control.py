"""
JARVIS Physical Device Control Module
Control Arduino, Raspberry Pi, sensors, motors, and other hardware
Voice and text command support
"""

import sys
import json
import time
import serial
import threading
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))


class PhysicalDeviceController:
    """
    Control physical devices:
    - Arduino (via serial/USB)
    - Raspberry Pi GPIO
    - Sensors (temperature, humidity, motion, etc.)
    - Motors and servos
    - LEDs and displays
    - Relays and switches
    """
    
    def __init__(self):
        self.connected_devices = {}
        self.serial_port = None
        self.is_connected = False
        self.device_commands = self._load_device_commands()
        self.sensor_data = {}
        
    def _load_device_commands(self):
        """Load device command mappings"""
        return {
            # LED Control
            "led on": {"type": "digital", "pin": 13, "value": 1, "response": "LED turned ON"},
            "led off": {"type": "digital", "pin": 13, "value": 0, "response": "LED turned OFF"},
            "led blink": {"type": "blink", "pin": 13, "interval": 500, "response": "LED blinking started"},
            "led stop": {"type": "stop_blink", "pin": 13, "response": "LED blinking stopped"},
            
            # Servo Control
            "servo 0": {"type": "servo", "pin": 9, "angle": 0, "response": "Servo moved to 0°"},
            "servo 45": {"type": "servo", "pin": 9, "angle": 45, "response": "Servo moved to 45°"},
            "servo 90": {"type": "servo", "pin": 9, "angle": 90, "response": "Servo moved to 90°"},
            "servo 180": {"type": "servo", "pin": 9, "angle": 180, "response": "Servo moved to 180°"},
            
            # Motor Control
            "motor forward": {"type": "motor", "direction": "forward", "speed": 255, "response": "Motor running FORWARD"},
            "motor backward": {"type": "motor", "direction": "backward", "speed": 255, "response": "Motor running BACKWARD"},
            "motor stop": {"type": "motor", "direction": "stop", "speed": 0, "response": "Motor STOPPED"},
            
            # Relay Control
            "relay 1 on": {"type": "digital", "pin": 2, "value": 1, "response": "Relay 1 ON"},
            "relay 1 off": {"type": "digital", "pin": 2, "value": 0, "response": "Relay 1 OFF"},
            "relay 2 on": {"type": "digital", "pin": 3, "value": 1, "response": "Relay 2 ON"},
            "relay 2 off": {"type": "digital", "pin": 3, "value": 0, "response": "Relay 2 OFF"},
            
            # Buzzer
            "buzzer on": {"type": "digital", "pin": 8, "value": 1, "response": "Buzzer ON"},
            "buzzer off": {"type": "digital", "pin": 8, "value": 0, "response": "Buzzer OFF"},
            
            # Sensors
            "read temperature": {"type": "sensor", "sensor": "temperature", "response": "Reading temperature..."},
            "read humidity": {"type": "sensor", "sensor": "humidity", "response": "Reading humidity..."},
            "read distance": {"type": "sensor", "sensor": "distance", "response": "Reading distance..."},
            "read motion": {"type": "sensor", "sensor": "motion", "response": "Checking motion sensor..."},
            "read all sensors": {"type": "sensor", "sensor": "all", "response": "Reading all sensors..."}
        }
    
    def connect_arduino(self, port: str = "COM3", baud_rate: int = 9600) -> str:
        """
        Connect to Arduino via serial/USB
        
        Args:
            port: Serial port (e.g., COM3, /dev/ttyUSB0)
            baud_rate: Baud rate (default 9600)
        """
        try:
            if self.is_connected:
                self.disconnect()
            
            self.serial_port = serial.Serial(port, baud_rate, timeout=1)
            self.is_connected = True
            self.connected_devices["arduino"] = {
                "port": port,
                "baud_rate": baud_rate,
                "connected_at": datetime.now().isoformat()
            }
            
            time.sleep(2)  # Wait for Arduino to reset
            
            return f"✅ Arduino connected on {port} at {baud_rate} baud"
            
        except serial.SerialException as e:
            return f"❌ Failed to connect to Arduino: {str(e)}"
        except Exception as e:
            return f"❌ Connection error: {str(e)}"
    
    def disconnect(self):
        """Disconnect from Arduino"""
        if self.serial_port and self.is_connected:
            try:
                self.serial_port.close()
                self.is_connected = False
                return "✅ Arduino disconnected"
            except Exception as e:
                return f"❌ Disconnect error: {str(e)}"
        return "Not connected to Arduino"
    
    def execute_device_command(self, command: str) -> str:
        """
        Execute physical device command
        
        Commands:
        - "connect arduino"
        - "disconnect arduino"
        - "led on/off/blink"
        - "servo [angle]"
        - "motor forward/backward/stop"
        - "relay [1/2] on/off"
        - "buzzer on/off"
        - "read [sensor name]"
        - "custom [command]"
        """
        command_lower = command.lower().strip()
        
        # Connect/Disconnect
        if "connect arduino" in command_lower:
            return self.connect_arduino()
        
        if "disconnect" in command_lower:
            return self.disconnect()
        
        # Custom command
        if command_lower.startswith("custom "):
            custom_cmd = command_lower.replace("custom ", "")
            return self._send_custom_command(custom_cmd)
        
        # Find matching command
        for cmd_key, cmd_config in self.device_commands.items():
            if cmd_key in command_lower:
                return self._execute_command(cmd_key, cmd_config)
        
        return f"Device command not recognized. Try: 'led on', 'servo 90', 'motor forward', 'read temperature', or 'connect arduino'"
    
    def _execute_command(self, cmd_key: str, cmd_config: dict) -> str:
        """Execute a device command"""
        if not self.is_connected:
            return f"⚠️ Arduino not connected. Use 'connect arduino' first.\n(Demo mode: {cmd_config['response']})"
        
        try:
            cmd_type = cmd_config["type"]
            
            if cmd_type == "digital":
                self._send_digital(cmd_config["pin"], cmd_config["value"])
                return f"✅ {cmd_config['response']}"
            
            elif cmd_type == "servo":
                self._send_servo(cmd_config["pin"], cmd_config["angle"])
                return f"✅ {cmd_config['response']}"
            
            elif cmd_type == "motor":
                self._send_motor(cmd_config["direction"], cmd_config["speed"])
                return f"✅ {cmd_config['response']}"
            
            elif cmd_type == "blink":
                self._start_blink(cmd_config["pin"], cmd_config["interval"])
                return f"✅ {cmd_config['response']}"
            
            elif cmd_type == "stop_blink":
                self._stop_blink(cmd_config["pin"])
                return f"✅ {cmd_config['response']}"
            
            elif cmd_type == "sensor":
                return self._read_sensor(cmd_config["sensor"])
            
            else:
                return f"Unknown command type: {cmd_type}"
                
        except Exception as e:
            return f"❌ Command execution error: {str(e)}"
    
    def _send_digital(self, pin: int, value: int):
        """Send digital write command to Arduino"""
        command = f"DIGITAL:{pin}:{value}\n"
        self.serial_port.write(command.encode())
    
    def _send_servo(self, pin: int, angle: int):
        """Send servo control command"""
        command = f"SERVO:{pin}:{angle}\n"
        self.serial_port.write(command.encode())
    
    def _send_motor(self, direction: str, speed: int):
        """Send motor control command"""
        command = f"MOTOR:{direction}:{speed}\n"
        self.serial_port.write(command.encode())
    
    def _start_blink(self, pin: int, interval: int):
        """Start LED blinking"""
        command = f"BLINK:{pin}:{interval}\n"
        self.serial_port.write(command.encode())
    
    def _stop_blink(self, pin: int):
        """Stop LED blinking"""
        command = f"STOP_BLINK:{pin}\n"
        self.serial_port.write(command.encode())
    
    def _read_sensor(self, sensor_type: str) -> str:
        """Read sensor data"""
        if sensor_type == "all":
            results = []
            for sensor in ["temperature", "humidity", "distance", "motion"]:
                results.append(self._read_single_sensor(sensor))
            return "\n".join(results)
        else:
            return self._read_single_sensor(sensor_type)
    
    def _read_single_sensor(self, sensor_type: str) -> str:
        """Read a single sensor"""
        if not self.is_connected:
            # Demo mode - return simulated data
            return self._demo_sensor_reading(sensor_type)
        
        try:
            # Request sensor data
            command = f"READ:{sensor_type}\n"
            self.serial_port.write(command.encode())
            
            # Wait for response
            time.sleep(0.5)
            
            if self.serial_port.in_waiting > 0:
                response = self.serial_port.readline().decode().strip()
                return f"📊 {sensor_type.title()}: {response}"
            else:
                return f"❌ No response from {sensor_type} sensor"
                
        except Exception as e:
            return f"❌ Error reading {sensor_type}: {str(e)}"
    
    def _demo_sensor_reading(self, sensor_type: str) -> str:
        """Generate demo sensor reading"""
        import random
        
        readings = {
            "temperature": f"{random.uniform(20, 35):.1f}°C",
            "humidity": f"{random.uniform(40, 80):.1f}%",
            "distance": f"{random.uniform(10, 100):.1f} cm",
            "motion": "DETECTED" if random.random() > 0.5 else "No motion"
        }
        
        return f"📊 {sensor_type.title()}: {readings.get(sensor_type, 'Unknown')}"
    
    def _send_custom_command(self, custom_cmd: str) -> str:
        """Send custom command to Arduino"""
        if not self.is_connected:
            return f"⚠️ Arduino not connected. (Would send: {custom_cmd})"
        
        try:
            self.serial_port.write(f"{custom_cmd}\n".encode())
            time.sleep(0.5)
            
            if self.serial_port.in_waiting > 0:
                response = self.serial_port.readline().decode().strip()
                return f"✅ Command sent. Response: {response}"
            else:
                return f"✅ Command sent: {custom_cmd}"
                
        except Exception as e:
            return f"❌ Error: {str(e)}"
    
    def get_status(self) -> str:
        """Get device status"""
        status = "🔧 PHYSICAL DEVICE STATUS\n"
        status += "=" * 40 + "\n"
        status += f"Arduino: {'CONNECTED' if self.is_connected else 'DISCONNECTED'}\n"
        
        if self.is_connected and "arduino" in self.connected_devices:
            arduino = self.connected_devices["arduino"]
            status += f"Port: {arduino['port']}\n"
            status += f"Baud Rate: {arduino['baud_rate']}\n"
            status += f"Connected: {arduino['connected_at'][:19]}\n"
        
        status += "=" * 40 + "\n"
        status += f"Available Commands: {len(self.device_commands)}\n"
        status += "Types: LED, Servo, Motor, Relay, Buzzer, Sensors"
        
        return status
    
    def get_available_commands(self) -> list:
        """Get list of available commands"""
        return list(self.device_commands.keys())


# Test/Demo
if __name__ == "__main__":
    print("=" * 60)
    print("JARVIS Physical Device Control - Test Mode")
    print("=" * 60)
    
    controller = PhysicalDeviceController()
    
    print(f"\nAvailable Commands: {len(controller.device_commands)}")
    print("\nCommand Categories:")
    print("  💡 LED Control: on, off, blink, stop")
    print("  🔄 Servo Control: 0°, 45°, 90°, 180°")
    print("  ⚙️ Motor Control: forward, backward, stop")
    print("  🔌 Relay Control: relay 1/2 on/off")
    print("  🔊 Buzzer: on, off")
    print("  📊 Sensors: temperature, humidity, distance, motion")
    
    print("\n" + "=" * 60)
    print("Test Commands (Demo Mode - No Arduino Required):")
    print("=" * 60)
    
    test_commands = [
        "led on",
        "servo 90",
        "motor forward",
        "read temperature",
        "read all sensors",
        "status"
    ]
    
    print("\nRunning test commands...\n")
    for cmd in test_commands:
        print(f"> {cmd}")
        result = controller.execute_device_command(cmd)
        print(f"  {result}\n")
        print("-" * 60 + "\n")
