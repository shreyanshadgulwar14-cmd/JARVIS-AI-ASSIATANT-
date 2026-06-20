"""
J.A.R.V.I.S. Notification System
Popup notifications with cyberpunk styling
"""

import sys
import time
from pathlib import Path
from PyQt6.QtCore import Qt, QTimer, QSize, QPropertyAnimation, QEasingCurve, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QFrame, QGraphicsDropShadowEffect
)

sys.path.insert(0, str(Path(__file__).parent))


class NotifColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    GREEN = "#00ff88"
    ACCENT = "#ff6b00"
    RED = "#ff3355"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class NotificationPopup(QWidget):
    """Single notification popup"""
    
    dismissed = pyqtSignal()
    
    def __init__(self, title: str, message: str, notif_type: str = "info", parent=None):
        super().__init__(parent)
        self.notif_type = notif_type
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(320, 100)
        
        # Setup UI
        self.setup_ui(title, message)
        
        # Animation
        self.opacity = 1.0
        self.fade_timer = QTimer(self)
        self.fade_timer.timeout.connect(self.fade_out)
        
        # Auto-dismiss after 5 seconds
        self.auto_close_timer = QTimer(self)
        self.auto_close_timer.timeout.connect(self.dismiss)
        self.auto_close_timer.start(5000)
        
        # Position at top-right
        self.position_notification()
    
    def setup_ui(self, title: str, message: str):
        """Setup notification UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Main frame
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background: {NotifColors.BG};
                border: 2px solid {self.get_border_color()};
                border-radius: 8px;
            }}
        """)
        
        # Add shadow
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(self.get_border_color(), 150))
        frame.setGraphicsEffect(shadow)
        
        layout = QVBoxLayout(frame)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(6)
        
        # Header with icon and title
        header_layout = QHBoxLayout()
        
        icon = self.get_type_icon()
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI Emoji", 16))
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        title_label.setStyleSheet(f"""
            color: {self.get_border_color()};
            background: transparent;
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(20, 20)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {NotifColors.TEXT_DIM};
                border: 1px solid {NotifColors.BORDER};
                border-radius: 4px;
                font-size: 10px;
            }}
            QPushButton:hover {{
                background: {NotifColors.RED};
                color: {NotifColors.WHITE};
                border: 1px solid {NotifColors.RED};
            }}
        """)
        close_btn.clicked.connect(self.dismiss)
        header_layout.addWidget(close_btn)
        
        layout.addLayout(header_layout)
        
        # Message
        msg_label = QLabel(message)
        msg_label.setFont(QFont("Consolas", 9))
        msg_label.setWordWrap(True)
        msg_label.setStyleSheet(f"""
            color: {NotifColors.TEXT};
            background: transparent;
        """)
        layout.addWidget(msg_label)
        
        main_layout.addWidget(frame)
    
    def get_type_icon(self):
        """Get icon based on notification type"""
        icons = {
            "info": "ℹ️",
            "success": "✅",
            "warning": "⚠️",
            "error": "❌",
            "system": "🖥️",
            "voice": "🎤",
            "file": "📁"
        }
        return icons.get(self.notif_type, icons["info"])
    
    def get_border_color(self):
        """Get border color based on type"""
        colors = {
            "info": NotifColors.PRIMARY,
            "success": NotifColors.GREEN,
            "warning": NotifColors.ACCENT,
            "error": NotifColors.RED,
            "system": NotifColors.PRIMARY,
            "voice": NotifColors.GREEN,
            "file": NotifColors.ACCENT
        }
        return colors.get(self.notif_type, NotifColors.PRIMARY)
    
    def position_notification(self):
        """Position at top-right of screen"""
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        x = screen.width() - self.width() - 20
        y = 20
        self.move(x, y)
    
    def fade_out(self):
        """Fade out animation"""
        self.opacity -= 0.1
        if self.opacity <= 0:
            self.fade_timer.stop()
            self.close()
        else:
            self.setWindowOpacity(self.opacity)
    
    def dismiss(self):
        """Dismiss notification"""
        self.auto_close_timer.stop()
        self.fade_timer.start(30)
        self.dismissed.emit()


class NotificationManager:
    """Manages all notifications"""
    
    def __init__(self):
        self.active_notifications = []
        self.max_notifications = 5
    
    def show_notification(self, title: str, message: str, notif_type: str = "info"):
        """Show a new notification"""
        # Remove oldest notification if at max
        if len(self.active_notifications) >= self.max_notifications:
            oldest = self.active_notifications.pop(0)
            try:
                oldest.close()
            except:
                pass
        
        # Create new notification
        notif = NotificationPopup(title, message, notif_type)
        notif.show()
        notif.dismissed.connect(lambda: self.remove_notification(notif))
        self.active_notifications.append(notif)
        
        return notif
    
    def remove_notification(self, notif):
        """Remove notification from active list"""
        if notif in self.active_notifications:
            self.active_notifications.remove(notif)
    
    def clear_all(self):
        """Clear all active notifications"""
        for notif in self.active_notifications[:]:
            try:
                notif.close()
            except:
                pass
        self.active_notifications.clear()
    
    def show_info(self, title: str, message: str):
        """Show info notification"""
        return self.show_notification(title, message, "info")
    
    def show_success(self, title: str, message: str):
        """Show success notification"""
        return self.show_notification(title, message, "success")
    
    def show_warning(self, title: str, message: str):
        """Show warning notification"""
        return self.show_notification(title, message, "warning")
    
    def show_error(self, title: str, message: str):
        """Show error notification"""
        return self.show_notification(title, message, "error")
    
    def show_system(self, title: str, message: str):
        """Show system notification"""
        return self.show_notification(title, message, "system")
