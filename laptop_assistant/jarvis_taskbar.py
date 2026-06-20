"""
J.A.R.V.I.S. Virtual Taskbar
Windows-style taskbar with running apps, system tray, and clock
"""

import sys
import time
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QLinearGradient, QIcon
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, 
    QFrame, QMenu, QSystemTrayIcon
)

sys.path.insert(0, str(Path(__file__).parent))

class TaskbarColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    PRIMARY_DIM = "#007a99"
    GREEN = "#00ff88"
    ACCENT = "#ff6b00"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


def qcol(h: str, a: int = 255) -> QColor:
    c = QColor(h)
    c.setAlpha(a)
    return c


class TaskbarAppButton(QPushButton):
    """Button representing a running app in taskbar"""
    def __init__(self, title: str, icon=None, parent=None):
        super().__init__(title, parent)
        self.title = title
        self.icon = icon
        self.setFixedHeight(32)
        self.setMinimumWidth(120)
        self.setMaximumWidth(180)
        self.setStyleSheet(f"""
            QPushButton {{
                background: {TaskbarColors.BG_LIGHT};
                color: {TaskbarColors.TEXT};
                border: 1px solid {TaskbarColors.BORDER};
                border-radius: 4px;
                padding: 4px 8px;
                font-family: 'Consolas';
                font-size: 10px;
            }}
            QPushButton:hover {{
                background: {TaskbarColors.PRIMARY_DIM};
                border: 1px solid {TaskbarColors.PRIMARY};
            }}
            QPushButton:pressed {{
                background: {TaskbarColors.PRIMARY};
                color: {TaskbarColors.BG};
            }}
        """)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)


class VirtualTaskbar(QWidget):
    """Main taskbar widget"""
    
    app_clicked = pyqtSignal(str)
    start_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(40)
        self.running_apps = {}
        
        # Main layout
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 2)
        layout.setSpacing(4)
        
        # Start button
        self.start_btn = QPushButton("🚀 JARVIS")
        self.start_btn.setFixedWidth(100)
        self.start_btn.setStyleSheet(f"""
            QPushButton {{
                background: {TaskbarColors.PRIMARY};
                color: {TaskbarColors.BG};
                border: 1px solid {TaskbarColors.PRIMARY};
                border-radius: 4px;
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #40e8ff;
            }}
        """)
        self.start_btn.clicked.connect(self.start_clicked.emit)
        layout.addWidget(self.start_btn)
        
        # Separator
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet(f"color: {TaskbarColors.BORDER};")
        layout.addWidget(sep1)
        
        # Running apps area
        self.apps_layout = QHBoxLayout()
        self.apps_layout.setSpacing(2)
        layout.addLayout(self.apps_layout, stretch=1)
        
        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet(f"color: {TaskbarColors.BORDER};")
        layout.addWidget(sep2)
        
        # System tray area
        tray_layout = QHBoxLayout()
        tray_layout.setSpacing(8)
        
        # Volume icon
        self.vol_label = QLabel("🔊")
        self.vol_label.setStyleSheet(f"color: {TaskbarColors.TEXT}; font-size: 14px;")
        tray_layout.addWidget(self.vol_label)
        
        # Network icon
        self.net_label = QLabel("📶")
        self.net_label.setStyleSheet(f"color: {TaskbarColors.TEXT}; font-size: 14px;")
        tray_layout.addWidget(self.net_label)
        
        # Clock
        self.clock_label = QLabel()
        self.clock_label.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        self.clock_label.setStyleSheet(f"color: {TaskbarColors.PRIMARY};")
        tray_layout.addWidget(self.clock_label)
        
        layout.addLayout(tray_layout)
        
        # Update clock every second
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()
        
        # Set stylesheet
        self.setStyleSheet(f"""
            QWidget {{
                background: {TaskbarColors.BG};
                border-top: 1px solid {TaskbarColors.BORDER};
            }}
        """)
    
    def update_clock(self):
        """Update clock display"""
        current_time = time.strftime("%H:%M:%S")
        current_date = time.strftime("%b %d")
        self.clock_label.setText(f"{current_date} | {current_time}")
    
    def add_app(self, app_id: str, title: str, icon=None):
        """Add running app to taskbar"""
        if app_id in self.running_apps:
            return
        
        btn = TaskbarAppButton(title, icon)
        btn.clicked.connect(lambda: self.app_clicked.emit(app_id))
        self.apps_layout.addWidget(btn)
        self.running_apps[app_id] = btn
    
    def remove_app(self, app_id: str):
        """Remove app from taskbar"""
        if app_id in self.running_apps:
            btn = self.running_apps[app_id]
            self.apps_layout.removeWidget(btn)
            btn.deleteLater()
            del self.running_apps[app_id]
    
    def update_app_title(self, app_id: str, new_title: str):
        """Update app button text"""
        if app_id in self.running_apps:
            self.running_apps[app_id].setText(new_title)
    
    def highlight_app(self, app_id: str):
        """Flash/highlight an app button"""
        if app_id in self.running_apps:
            btn = self.running_apps[app_id]
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {TaskbarColors.PRIMARY};
                    color: {TaskbarColors.BG};
                    border: 2px solid {TaskbarColors.PRIMARY};
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-family: 'Consolas';
                    font-size: 10px;
                    font-weight: bold;
                }}
            """)
