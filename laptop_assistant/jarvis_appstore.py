"""
J.A.R.V.I.S. App Store & Installer
Download and install games, social media, AI apps, and official software
"""

import sys
import os
import json
import subprocess
import threading
import time
import requests
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal, QThread
from PyQt6.QtGui import QColor, QFont, QIcon
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
    QListWidgetItem, QPushButton, QLineEdit, QLabel, 
    QFrame, QComboBox, QProgressBar, QMessageBox,
    QScrollArea, QGridLayout, QSplitter, QTabWidget
)

sys.path.insert(0, str(Path(__file__).parent))

DATA_DIR = Path(__file__).parent / "data" / "appstore"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DOWNLOADS_DIR = Path.home() / "Downloads" / "JARVIS_Apps"
DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)


class StoreColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    PRIMARY_DIM = "#007a99"
    GREEN = "#00ff88"
    GREEN_DIM = "#00aa55"
    RED = "#ff3355"
    ACCENT = "#ff6b00"
    ACCENT2 = "#ffcc00"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class AppCategory:
    GAMES = "Games"
    SOCIAL = "Social Media"
    AI_TOOLS = "AI Tools"
    PRODUCTIVITY = "Productivity"
    BROWSERS = "Browsers"
    MEDIA = "Media Players"
    DEVELOPMENT = "Development"
    UTILITIES = "Utilities"


# Official app database with download links
APP_DATABASE = {
    AppCategory.GAMES: [
        {
            "name": "Steam",
            "version": "Latest",
            "size": "2.8 MB",
            "description": "Gaming platform with thousands of games",
            "icon": "🎮",
            "installer_url": "https://cdn.cloudflare.steamstatic.com/client/installer/steam-setup.exe",
            "installer_name": "steam-setup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Epic Games Launcher",
            "version": "Latest",
            "size": "1.5 MB",
            "description": "Free games and Epic Store",
            "icon": "🎯",
            "installer_url": "https://launcher-public-service-prod06.ol.epicgames.com/launcher/api/installer/download/EpicGamesLauncherInstaller.msi",
            "installer_name": "EpicGamesLauncher.msi",
            "silent_install": "/quiet"
        },
        {
            "name": "Discord",
            "version": "Latest",
            "size": "70 MB",
            "description": "Voice, video, and text chat for gamers",
            "icon": "💬",
            "installer_url": "https://discord.com/api/downloads/distributions/app/installers/latest?channel=stable&platform=win&arch=x64",
            "installer_name": "DiscordSetup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Minecraft Launcher",
            "version": "Latest",
            "size": "150 MB",
            "description": "Official Minecraft game launcher",
            "icon": "⛏️",
            "installer_url": "https://launcher.mojang.com/download/MinecraftInstaller.exe",
            "installer_name": "MinecraftInstaller.exe",
            "silent_install": "/S"
        },
        {
            "name": "GOG Galaxy",
            "version": "Latest",
            "size": "45 MB",
            "description": "DRM-free gaming platform",
            "icon": "🕹️",
            "installer_url": "https://content-system.gog.com/open_basedist/?build=galaxy-client&product=galaxy&type=installer",
            "installer_name": "GOG_Galaxy_2.0.exe",
            "silent_install": "/VERYSILENT"
        }
    ],
    AppCategory.SOCIAL: [
        {
            "name": "WhatsApp Desktop",
            "version": "Latest",
            "size": "85 MB",
            "description": "Official WhatsApp desktop app",
            "icon": "📱",
            "installer_url": "https://web.whatsapp.com/desktop/windows/release/x64/WhatsApp.exe",
            "installer_name": "WhatsApp.exe",
            "silent_install": "/SILENT"
        },
        {
            "name": "Telegram Desktop",
            "version": "Latest",
            "size": "35 MB",
            "description": "Fast and secure messaging app",
            "icon": "✈️",
            "installer_url": "https://telegram.org/dl/desktop/win64",
            "installer_name": "tsetup-x64.exe",
            "silent_install": "/VERYSILENT"
        },
        {
            "name": "Zoom",
            "version": "Latest",
            "size": "65 MB",
            "description": "Video conferencing and meetings",
            "icon": "📹",
            "installer_url": "https://zoom.us/client/latest/ZoomInstaller.exe",
            "installer_name": "ZoomInstaller.exe",
            "silent_install": "/silent"
        },
        {
            "name": "Microsoft Teams",
            "version": "Latest",
            "size": "95 MB",
            "description": "Team collaboration and chat",
            "icon": "👥",
            "installer_url": "https://teams.microsoft.com/downloads/desktopurl?env=production&os=windows&arch=x64&managedInstaller=microsoftTeams",
            "installer_name": "Teams_windows_x64.exe",
            "silent_install": "/silent"
        },
        {
            "name": "Skype",
            "version": "Latest",
            "size": "70 MB",
            "description": "Video calls and messaging",
            "icon": "📞",
            "installer_url": "https://go.skype.com/client.download.full?platform=windows",
            "installer_name": "SkypeSetup.exe",
            "silent_install": "/VERYSILENT"
        }
    ],
    AppCategory.AI_TOOLS: [
        {
            "name": "Ollama",
            "version": "Latest",
            "size": "600 MB",
            "description": "Run AI models locally on your PC",
            "icon": "🤖",
            "installer_url": "https://ollama.com/download/OllamaSetup.exe",
            "installer_name": "OllamaSetup.exe",
            "silent_install": "/VERYSILENT"
        },
        {
            "name": "LM Studio",
            "version": "Latest",
            "size": "400 MB",
            "description": "Local AI model management and chat",
            "icon": "🧠",
            "installer_url": "https://lmstudio.ai/download/windows",
            "installer_name": "LMStudio-Setup.exe",
            "silent_install": "/SILENT"
        },
        {
            "name": "Stable Diffusion WebUI",
            "version": "Latest",
            "size": "2 GB",
            "description": "AI image generation tool",
            "icon": "🎨",
            "installer_url": "https://github.com/AUTOMATIC1111/stable-diffusion-webui/releases/latest",
            "installer_name": "stable-diffusion-webui.zip",
            "silent_install": None
        },
        {
            "name": "Claude Desktop",
            "version": "Latest",
            "size": "120 MB",
            "description": "Anthropic's AI assistant desktop app",
            "icon": "💡",
            "installer_url": "https://claude.ai/download/windows",
            "installer_name": "ClaudeDesktop.exe",
            "silent_install": "/SILENT"
        }
    ],
    AppCategory.PRODUCTIVITY: [
        {
            "name": "Microsoft Office 365",
            "version": "Latest",
            "size": "3 GB",
            "description": "Word, Excel, PowerPoint, and more",
            "icon": "📄",
            "installer_url": "https://officecdn.microsoft.com/pr/wsus/setup.exe",
            "installer_name": "OfficeSetup.exe",
            "silent_install": "/configure config.xml"
        },
        {
            "name": "Notion",
            "version": "Latest",
            "size": "90 MB",
            "description": "All-in-one workspace",
            "icon": "📝",
            "installer_url": "https://www.notion.so/desktop/win32/x64",
            "installer_name": "NotionSetup.exe",
            "silent_install": "/SILENT"
        },
        {
            "name": "Obsidian",
            "version": "Latest",
            "size": "100 MB",
            "description": "Powerful knowledge base with Markdown",
            "icon": "🔮",
            "installer_url": "https://obsidian.md/download",
            "installer_name": "ObsidianSetup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Adobe Acrobat Reader",
            "version": "Latest",
            "size": "200 MB",
            "description": "PDF reader and editor",
            "icon": "📕",
            "installer_url": "https://ardownload2.adobe.com/pub/adobe/reader/win/AcrobatDC/2400320139/AcroRdrDC2400320139_en_US.exe",
            "installer_name": "AcroRdrDC.exe",
            "silent_install": "/sAll /rs"
        }
    ],
    AppCategory.BROWSERS: [
        {
            "name": "Google Chrome",
            "version": "Latest",
            "size": "1 MB",
            "description": "Fast and secure web browser",
            "icon": "🌐",
            "installer_url": "https://dl.google.com/chrome/install/latest/chrome_installer.exe",
            "installer_name": "ChromeSetup.exe",
            "silent_install": "/silent /install"
        },
        {
            "name": "Mozilla Firefox",
            "version": "Latest",
            "size": "50 MB",
            "description": "Privacy-focused browser",
            "icon": "🦊",
            "installer_url": "https://download.mozilla.org/?product=firefox-latest&os=win64&lang=en-US",
            "installer_name": "FirefoxSetup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Microsoft Edge",
            "version": "Latest",
            "size": "1.3 MB",
            "description": "Chromium-based browser from Microsoft",
            "icon": "🔵",
            "installer_url": "https://go.microsoft.com/fwlink/?linkid=2109047&Channel=Stable&language=en&brand=M100",
            "installer_name": "MicrosoftEdgeSetup.exe",
            "silent_install": "/install"
        },
        {
            "name": "Brave Browser",
            "version": "Latest",
            "size": "95 MB",
            "description": "Privacy-first browser with ad blocking",
            "icon": "🦁",
            "installer_url": "https://laptop-updates.brave.com/latest/win64",
            "installer_name": "BraveSetup.exe",
            "silent_install": "/SILENT"
        }
    ],
    AppCategory.MEDIA: [
        {
            "name": "VLC Media Player",
            "version": "Latest",
            "size": "40 MB",
            "description": "Plays any video/audio format",
            "icon": "🎬",
            "installer_url": "https://download.videolan.org/vlc/last/win64/vlc-3.0.21-win64.exe",
            "installer_name": "vlc-setup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Spotify",
            "version": "Latest",
            "size": "70 MB",
            "description": "Music streaming service",
            "icon": "🎵",
            "installer_url": "https://download.scdn.co/SpotifySetup.exe",
            "installer_name": "SpotifySetup.exe",
            "silent_install": "/SILENT"
        },
        {
            "name": "OBS Studio",
            "version": "Latest",
            "size": "120 MB",
            "description": "Live streaming and screen recording",
            "icon": "📺",
            "installer_url": "https://cdn-fastly.obsproject.com/downloads/OBS-Studio-30.2-Full-Installer-x64.exe",
            "installer_name": "OBS-Studio-Setup.exe",
            "silent_install": "/S"
        },
        {
            "name": "HandBrake",
            "version": "Latest",
            "size": "20 MB",
            "description": "Video transcoder and converter",
            "icon": "🎞️",
            "installer_url": "https://handbrake.fr/rotation.php?file=HandBrake-1.9.0-x86_64-Win_GUI.exe",
            "installer_name": "HandBrake-setup.exe",
            "silent_install": "/S"
        }
    ],
    AppCategory.DEVELOPMENT: [
        {
            "name": "Visual Studio Code",
            "version": "Latest",
            "size": "95 MB",
            "description": "Lightweight code editor",
            "icon": "💻",
            "installer_url": "https://update.code.visualstudio.com/latest/win32-x64-user/stable",
            "installer_name": "VSCodeSetup.exe",
            "silent_install": "/VERYSILENT /mergetasks=!runcode"
        },
        {
            "name": "Python 3.12",
            "version": "3.12.0",
            "size": "25 MB",
            "description": "Python programming language",
            "icon": "🐍",
            "installer_url": "https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe",
            "installer_name": "python-3.12.0.exe",
            "silent_install": "/quiet InstallAllUsers=1 PrependPath=1"
        },
        {
            "name": "Git",
            "version": "Latest",
            "size": "50 MB",
            "description": "Version control system",
            "icon": "📦",
            "installer_url": "https://github.com/git-for-windows/git/releases/latest/download/Git-2.43.0-64-bit.exe",
            "installer_name": "Git-setup.exe",
            "silent_install": "/VERYSILENT"
        },
        {
            "name": "Node.js",
            "version": "Latest",
            "size": "30 MB",
            "description": "JavaScript runtime environment",
            "icon": "🟢",
            "installer_url": "https://nodejs.org/dist/v20.10.0/node-v20.10.0-x64.msi",
            "installer_name": "node-v20.10.0-x64.msi",
            "silent_install": "/quiet"
        }
    ],
    AppCategory.UTILITIES: [
        {
            "name": "7-Zip",
            "version": "Latest",
            "size": "1.5 MB",
            "description": "File archiver with high compression",
            "icon": "📦",
            "installer_url": "https://www.7-zip.org/a/7z2301-x64.exe",
            "installer_name": "7z-setup.exe",
            "silent_install": "/S"
        },
        {
            "name": "CCleaner",
            "version": "Latest",
            "size": "30 MB",
            "description": "System cleaner and optimizer",
            "icon": "🧹",
            "installer_url": "https://download.ccleaner.com/ccsetup5115.exe",
            "installer_name": "ccsetup.exe",
            "silent_install": "/S"
        },
        {
            "name": "WinRAR",
            "version": "Latest",
            "size": "3 MB",
            "description": "Archive manager for RAR/ZIP files",
            "icon": "📚",
            "installer_url": "https://www.rarlab.com/rar/winrar-x64-624.exe",
            "installer_name": "winrar-setup.exe",
            "silent_install": "/S"
        },
        {
            "name": "Everything",
            "version": "Latest",
            "size": "2 MB",
            "description": "Lightning-fast file search",
            "icon": "🔍",
            "installer_url": "https://www.voidtools.com/Everything-1.4.1.1024.x64-Setup.exe",
            "installer_name": "Everything-setup.exe",
            "silent_install": "/S"
        }
    ]
}


class DownloadThread(QThread):
    """Background thread for downloading files"""
    progress = pyqtSignal(int)
    finished = pyqtSignal(bool, str)
    status = pyqtSignal(str)
    
    def __init__(self, url: str, filename: str):
        super().__init__()
        self.url = url
        self.filename = filename
        self._is_cancelled = False
    
    def run(self):
        try:
            self.status.emit(f"Downloading: {self.filename}")
            filepath = DOWNLOADS_DIR / self.filename
            
            response = requests.get(self.url, stream=True, timeout=300)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if self._is_cancelled:
                        self.status.emit("Download cancelled")
                        self.finished.emit(False, "Cancelled")
                        return
                    
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            percent = int((downloaded / total_size) * 100)
                            self.progress.emit(percent)
            
            self.status.emit("Download complete!")
            self.finished.emit(True, str(filepath))
            
        except Exception as e:
            self.status.emit(f"Download failed: {str(e)}")
            self.finished.emit(False, str(e))
    
    def cancel(self):
        self._is_cancelled = True


class InstallThread(QThread):
    """Background thread for installing applications"""
    progress = pyqtSignal(int)
    finished = pyqtSignal(bool, str)
    status = pyqtSignal(str)
    
    def __init__(self, filepath: str, silent_args: str = None):
        super().__init__()
        self.filepath = filepath
        self.silent_args = silent_args
    
    def run(self):
        try:
            self.status.emit(f"Installing: {Path(self.filepath).name}")
            
            cmd = f'"{self.filepath}"'
            if self.silent_args:
                cmd += f" {self.silent_args}"
            
            process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for installation to complete
            stdout, stderr = process.communicate()
            
            if process.returncode == 0:
                self.status.emit("Installation successful!")
                self.finished.emit(True, "Installed successfully")
            else:
                error_msg = stderr.decode('utf-8', errors='ignore') if stderr else "Unknown error"
                self.status.emit(f"Installation failed: {error_msg}")
                self.finished.emit(False, error_msg)
                
        except Exception as e:
            self.status.emit(f"Installation error: {str(e)}")
            self.finished.emit(False, str(e))


class AppCard(QWidget):
    """App display card"""
    install_clicked = pyqtSignal(dict)
    
    def __init__(self, app_data: dict, parent=None):
        super().__init__(parent)
        self.app_data = app_data
        self.setup_ui()
    
    def setup_ui(self):
        """Setup app card UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        self.setStyleSheet(f"""
            QWidget {{
                background: {StoreColors.BG_LIGHT};
                border: 1px solid {StoreColors.BORDER};
                border-radius: 8px;
            }}
            QWidget:hover {{
                border: 1px solid {StoreColors.PRIMARY};
                background: rgba(0, 212, 255, 0.05);
            }}
        """)
        
        # Header with icon and name
        header_layout = QHBoxLayout()
        header_layout.setSpacing(10)
        
        # Icon
        icon_label = QLabel(self.app_data.get("icon", "📦"))
        icon_label.setFont(QFont("Segoe UI Emoji", 28))
        icon_label.setStyleSheet("background: transparent;")
        header_layout.addWidget(icon_label)
        
        # App info
        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)
        
        name_label = QLabel(self.app_data["name"])
        name_label.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        name_label.setStyleSheet(f"""
            color: {StoreColors.PRIMARY};
            background: transparent;
        """)
        info_layout.addWidget(name_label)
        
        version_label = QLabel(f"v{self.app_data.get('version', 'Latest')} | {self.app_data.get('size', 'Unknown')}")
        version_label.setFont(QFont("Consolas", 8))
        version_label.setStyleSheet(f"color: {StoreColors.TEXT_DIM}; background: transparent;")
        info_layout.addWidget(version_label)
        
        header_layout.addLayout(info_layout)
        header_layout.addStretch()
        
        # Install button
        install_btn = QPushButton("Install")
        install_btn.setFixedWidth(80)
        install_btn.setStyleSheet(f"""
            QPushButton {{
                background: {StoreColors.GREEN};
                color: {StoreColors.BG};
                border: 1px solid {StoreColors.GREEN};
                border-radius: 4px;
                padding: 6px 12px;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #33ffaa;
            }}
            QPushButton:pressed {{
                background: {StoreColors.GREEN_DIM};
            }}
        """)
        install_btn.clicked.connect(lambda: self.install_clicked.emit(self.app_data))
        header_layout.addWidget(install_btn)
        
        layout.addLayout(header_layout)
        
        # Description
        desc_label = QLabel(self.app_data.get("description", ""))
        desc_label.setFont(QFont("Consolas", 9))
        desc_label.setWordWrap(True)
        desc_label.setStyleSheet(f"""
            color: {StoreColors.TEXT};
            background: transparent;
        """)
        layout.addWidget(desc_label)
    
    def update_status(self, status: str, color: str):
        """Update installation status"""
        # This would be enhanced to show progress bars, etc.
        pass


class AppStoreWindow(QWidget):
    """Main App Store window"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS App Store")
        self.setMinimumSize(900, 700)
        self.resize(1000, 750)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.current_downloads = {}
        self.installed_apps = self.load_installed_apps()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup App Store UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(52)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {StoreColors.BG_LIGHT},
                    stop:1 {StoreColors.BORDER});
                border: 1px solid {StoreColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 6, 12, 6)
        
        # Title
        title = QLabel("🛒 J.A.R.V.I.S. APP STORE")
        title.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {StoreColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search apps...")
        self.search_input.setFixedWidth(250)
        self.search_input.setFont(QFont("Consolas", 10))
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background: {StoreColors.BG};
                color: {StoreColors.TEXT};
                border: 1px solid {StoreColors.BORDER};
                border-radius: 4px;
                padding: 6px 10px;
            }}
            QLineEdit:focus {{
                border: 1px solid {StoreColors.PRIMARY};
            }}
        """)
        self.search_input.textChanged.connect(self.filter_apps)
        header_layout.addWidget(self.search_input)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {StoreColors.RED};
                border: 1px solid {StoreColors.RED};
                border-radius: 4px;
                font-size: 14px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {StoreColors.RED};
                color: {StoreColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Category tabs
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {StoreColors.BORDER};
                background: {StoreColors.BG};
            }}
            QTabBar::tab {{
                background: {StoreColors.BG_LIGHT};
                color: {StoreColors.TEXT};
                border: 1px solid {StoreColors.BORDER};
                padding: 8px 16px;
                margin-right: 2px;
                font-family: 'Consolas';
                font-size: 10px;
            }}
            QTabBar::tab:selected {{
                background: {StoreColors.PRIMARY_DIM};
                color: {StoreColors.WHITE};
                border-bottom-color: {StoreColors.BG};
            }}
            QTabBar::tab:hover {{
                background: rgba(0, 212, 255, 0.1);
            }}
        """)
        
        # Create tabs for each category
        for category in APP_DATABASE.keys():
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setStyleSheet("background: transparent; border: none;")
            
            content_widget = QWidget()
            content_widget.setStyleSheet("background: transparent;")
            grid_layout = QGridLayout(content_widget)
            grid_layout.setContentsMargins(10, 10, 10, 10)
            grid_layout.setSpacing(10)
            
            row, col = 0, 0
            for app_data in APP_DATABASE[category]:
                card = AppCard(app_data)
                card.install_clicked.connect(self.on_install_app)
                grid_layout.addWidget(card, row, col)
                
                col += 1
                if col >= 2:
                    col = 0
                    row += 1
            
            grid_layout.setRowStretch(row + 1, 1)
            scroll.setWidget(content_widget)
            self.tab_widget.addTab(scroll, f"{category}")
        
        main_layout.addWidget(self.tab_widget)
        
        # Status bar
        status_frame = QFrame()
        status_frame.setFixedHeight(32)
        status_frame.setStyleSheet(f"""
            QFrame {{
                background: {StoreColors.BG_LIGHT};
                border: 1px solid {StoreColors.BORDER};
            }}
        """)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(10, 2, 10, 2)
        
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Consolas", 9))
        self.status_label.setStyleSheet(f"color: {StoreColors.TEXT_DIM}; background: transparent;")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.downloads_label = QLabel("0 downloads")
        self.downloads_label.setFont(QFont("Consolas", 9))
        self.downloads_label.setStyleSheet(f"color: {StoreColors.TEXT_DIM}; background: transparent;")
        status_layout.addWidget(self.downloads_label)
        
        main_layout.addWidget(status_frame)
    
    def on_install_app(self, app_data: dict):
        """Handle install button click"""
        app_name = app_data["name"]
        
        # Check if already installed
        if app_name in self.installed_apps:
            reply = QMessageBox.question(
                self, "Already Installed",
                f"{app_name} is already installed. Reinstall?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        # Download and install
        self.download_and_install(app_data)
    
    def download_and_install(self, app_data: dict):
        """Download and install application"""
        app_name = app_data["name"]
        installer_url = app_data.get("installer_url")
        installer_name = app_data.get("installer_name")
        silent_args = app_data.get("silent_install")
        
        if not installer_url or not installer_name:
            QMessageBox.warning(self, "Error", "No installer available for this app.")
            return
        
        self.status_label.setText(f"Downloading {app_name}...")
        
        # Start download
        download_thread = DownloadThread(installer_url, installer_name)
        download_thread.progress.connect(lambda p: self.status_label.setText(f"Downloading {app_name}: {p}%"))
        download_thread.finished.connect(
            lambda success, msg: self.on_download_finished(success, msg, app_data)
        )
        download_thread.status.connect(lambda s: self.status_label.setText(s))
        
        self.current_downloads[app_name] = download_thread
        download_thread.start()
    
    def on_download_finished(self, success: bool, message: str, app_data: dict):
        """Handle download completion"""
        app_name = app_data["name"]
        
        if app_name in self.current_downloads:
            del self.current_downloads[app_name]
        
        if not success:
            self.status_label.setText(f"Download failed: {message}")
            QMessageBox.critical(self, "Download Failed", f"Failed to download {app_name}:\n{message}")
            return
        
        # Start installation
        filepath = message
        silent_args = app_data.get("silent_install")
        
        self.status_label.setText(f"Installing {app_name}...")
        
        install_thread = InstallThread(filepath, silent_args)
        install_thread.finished.connect(
            lambda success, msg: self.on_install_finished(success, msg, app_name)
        )
        install_thread.status.connect(lambda s: self.status_label.setText(s))
        install_thread.start()
    
    def on_install_finished(self, success: bool, message: str, app_name: str):
        """Handle installation completion"""
        if success:
            self.status_label.setText(f"{app_name} installed successfully!")
            self.installed_apps.append(app_name)
            self.save_installed_apps()
            
            QMessageBox.information(
                self, "Installation Complete",
                f"{app_name} has been installed successfully!"
            )
        else:
            self.status_label.setText(f"Installation failed: {message}")
            QMessageBox.critical(self, "Installation Failed", f"Failed to install {app_name}:\n{message}")
    
    def filter_apps(self, search_text: str):
        """Filter apps by search text"""
        # This would filter and display only matching apps
        # For now, just update status
        if search_text:
            self.status_label.setText(f"Searching for: {search_text}")
        else:
            self.status_label.setText("Ready")
    
    def load_installed_apps(self):
        """Load list of installed apps"""
        installed_file = DATA_DIR / "installed_apps.json"
        if installed_file.exists():
            try:
                with open(installed_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_installed_apps(self):
        """Save list of installed apps"""
        installed_file = DATA_DIR / "installed_apps.json"
        with open(installed_file, 'w') as f:
            json.dump(self.installed_apps, f, indent=2)
