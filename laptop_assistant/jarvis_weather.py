"""
J.A.R.V.I.S. Weather Widget
Live weather display with cyberpunk theme
"""

import sys
import json
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QSize
from PyQt6.QtGui import QColor, QFont, QPixmap
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QInputDialog
)

sys.path.insert(0, str(Path(__file__).parent))

try:
    import requests
    HAS_REQUESTS = True
except:
    HAS_REQUESTS = False

DATA_DIR = Path(__file__).parent / "data" / "weather"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class WeatherColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    GREEN = "#00ff88"
    ACCENT = "#ff6b00"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class WeatherWidget(QWidget):
    """Weather display widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Weather")
        self.setFixedSize(400, 450)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.api_key = None
        self.city = "New York"
        self.weather_data = None
        
        self.load_config()
        self.setup_ui()
        
        # Update every 10 minutes
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.fetch_weather)
        self.update_timer.start(600000)
        
        # Initial fetch
        if HAS_REQUESTS:
            self.fetch_weather()
    
    def setup_ui(self):
        """Setup weather widget UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(42)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {WeatherColors.BG_LIGHT},
                    stop:1 {WeatherColors.BORDER});
                border: 1px solid {WeatherColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 4, 10, 4)
        
        title = QLabel("🌤️ WEATHER")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {WeatherColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Settings button
        settings_btn = QPushButton("⚙️")
        settings_btn.setFixedSize(26, 26)
        settings_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {WeatherColors.TEXT};
                border: 1px solid {WeatherColors.BORDER};
                border-radius: 4px;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background: {WeatherColors.PRIMARY_DIM};
                border: 1px solid {WeatherColors.PRIMARY};
            }}
        """)
        settings_btn.clicked.connect(self.change_settings)
        header_layout.addWidget(settings_btn)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(26, 26)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {WeatherColors.RED};
                border: 1px solid {WeatherColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {WeatherColors.RED};
                color: {WeatherColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Main content
        content = QFrame()
        content.setStyleSheet(f"""
            QFrame {{
                background: {WeatherColors.BG};
                border: 1px solid {WeatherColors.BORDER};
            }}
        """)
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(15)
        
        # City name
        self.city_label = QLabel(self.city)
        self.city_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.city_label.setFont(QFont("Consolas", 18, QFont.Weight.Bold))
        self.city_label.setStyleSheet(f"""
            color: {WeatherColors.PRIMARY};
            background: transparent;
        """)
        content_layout.addWidget(self.city_label)
        
        # Weather icon (large emoji)
        self.icon_label = QLabel("🌡️")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 64))
        self.icon_label.setStyleSheet("background: transparent;")
        content_layout.addWidget(self.icon_label)
        
        # Temperature
        self.temp_label = QLabel("--°C")
        self.temp_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.temp_label.setFont(QFont("Consolas", 48, QFont.Weight.Bold))
        self.temp_label.setStyleSheet(f"""
            color: {WeatherColors.WHITE};
            background: transparent;
        """)
        content_layout.addWidget(self.temp_label)
        
        # Description
        self.desc_label = QLabel("Loading...")
        self.desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.desc_label.setFont(QFont("Consolas", 12))
        self.desc_label.setWordWrap(True)
        self.desc_label.setStyleSheet(f"""
            color: {WeatherColors.TEXT};
            background: transparent;
        """)
        content_layout.addWidget(self.desc_label)
        
        # Details grid
        details_layout = QHBoxLayout()
        details_layout.setSpacing(20)
        
        # Humidity
        humidity_layout = QVBoxLayout()
        humidity_icon = QLabel("💧")
        humidity_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        humidity_icon.setFont(QFont("Segoe UI Emoji", 24))
        humidity_icon.setStyleSheet("background: transparent;")
        humidity_layout.addWidget(humidity_icon)
        
        self.humidity_label = QLabel("--%")
        self.humidity_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.humidity_label.setFont(QFont("Consolas", 11))
        self.humidity_label.setStyleSheet(f"color: {WeatherColors.PRIMARY}; background: transparent;")
        humidity_layout.addWidget(self.humidity_label)
        
        details_layout.addLayout(humidity_layout)
        
        # Wind
        wind_layout = QVBoxLayout()
        wind_icon = QLabel("💨")
        wind_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        wind_icon.setFont(QFont("Segoe UI Emoji", 24))
        wind_icon.setStyleSheet("background: transparent;")
        wind_layout.addWidget(wind_icon)
        
        self.wind_label = QLabel("-- km/h")
        self.wind_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.wind_label.setFont(QFont("Consolas", 11))
        self.wind_label.setStyleSheet(f"color: {WeatherColors.ACCENT}; background: transparent;")
        wind_layout.addWidget(self.wind_label)
        
        details_layout.addLayout(wind_layout)
        
        # Feels like
        feels_layout = QVBoxLayout()
        feels_icon = QLabel("🌡️")
        feels_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        feels_icon.setFont(QFont("Segoe UI Emoji", 24))
        feels_icon.setStyleSheet("background: transparent;")
        feels_layout.addWidget(feels_icon)
        
        self.feels_label = QLabel("--°C")
        self.feels_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.feels_label.setFont(QFont("Consolas", 11))
        self.feels_label.setStyleSheet(f"color: {WeatherColors.GREEN}; background: transparent;")
        feels_layout.addWidget(self.feels_label)
        
        details_layout.addLayout(feels_layout)
        
        content_layout.addLayout(details_layout)
        
        # Update time
        self.time_label = QLabel("Last update: --")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setFont(QFont("Consolas", 8))
        self.time_label.setStyleSheet(f"color: {WeatherColors.TEXT_DIM}; background: transparent;")
        content_layout.addWidget(self.time_label)
        
        main_layout.addWidget(content)
    
    def change_settings(self):
        """Change city settings"""
        new_city, ok = QInputDialog.getText(
            self, "Change City",
            "Enter city name:",
            text=self.city
        )
        if ok and new_city:
            self.city = new_city
            self.city_label.setText(self.city)
            self.save_config()
            self.fetch_weather()
    
    def fetch_weather(self):
        """Fetch weather data from API"""
        if not HAS_REQUESTS:
            self.desc_label.setText("requests module not installed")
            return
        
        # Using OpenWeatherMap API (free tier)
        if not self.api_key:
            self.desc_label.setText("Please set API key in settings")
            return
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                "q": self.city,
                "appid": self.api_key,
                "units": "metric"
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if response.status_code == 200:
                self.weather_data = data
                self.update_display(data)
            else:
                self.desc_label.setText(f"Error: {data.get('message', 'Unknown')}")
        except Exception as e:
            self.desc_label.setText(f"Error: {str(e)}")
    
    def update_display(self, data):
        """Update weather display"""
        try:
            # Temperature
            temp = data["main"]["temp"]
            self.temp_label.setText(f"{temp:.1f}°C")
            
            # Description
            desc = data["weather"][0]["description"].title()
            self.desc_label.setText(desc)
            
            # Icon
            main_weather = data["weather"][0]["main"].lower()
            self.icon_label.setText(self.get_weather_icon(main_weather))
            
            # Details
            humidity = data["main"]["humidity"]
            self.humidity_label.setText(f"{humidity}%")
            
            wind_speed = data["wind"]["speed"] * 3.6  # m/s to km/h
            self.wind_label.setText(f"{wind_speed:.1f} km/h")
            
            feels_like = data["main"]["feels_like"]
            self.feels_label.setText(f"{feels_like:.1f}°C")
            
            # Update time
            now = datetime.now().strftime("%H:%M:%S")
            self.time_label.setText(f"Last update: {now}")
            
        except Exception as e:
            self.desc_label.setText(f"Display error: {str(e)}")
    
    def get_weather_icon(self, weather: str):
        """Get emoji for weather condition"""
        icons = {
            "clear": "☀️",
            "clouds": "☁️",
            "rain": "🌧️",
            "drizzle": "🌦️",
            "thunderstorm": "⛈️",
            "snow": "🌨️",
            "mist": "🌫️",
            "fog": "🌫️",
            "haze": "🌫️",
            "smoke": "🌫️"
        }
        for key, icon in icons.items():
            if key in weather:
                return icon
        return "🌡️"
    
    def load_config(self):
        """Load API key from config"""
        config_file = DATA_DIR / "weather_config.json"
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.api_key = config.get("api_key")
                    self.city = config.get("city", "New York")
                    self.city_label.setText(self.city)
            except:
                pass
    
    def save_config(self):
        """Save config"""
        config_file = DATA_DIR / "weather_config.json"
        config = {
            "api_key": self.api_key,
            "city": self.city
        }
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
