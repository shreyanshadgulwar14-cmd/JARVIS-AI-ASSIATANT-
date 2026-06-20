"""
J.A.R.V.I.S. Desktop Icons System
Draggable desktop icons with right-click menus
"""

import sys
import os
from pathlib import Path
from PyQt6.QtCore import Qt, QRectF, QSize, pyqtSignal, QPointF, QTimer
from PyQt6.QtGui import (
    QColor, QFont, QPainter, QPen, QLinearGradient, QIcon, 
    QPixmap, QPainterPath, QDrag, QCursor
)
from PyQt6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout, QMenu, 
    QMessageBox, QInputDialog, QApplication
)

sys.path.insert(0, str(Path(__file__).parent))

class DesktopIconColors:
    BG = "#00060a"
    ICON_BG = "#010d14"
    BORDER = "#0d3347"
    BORDER_HOVER = "#1a5c7a"
    PRIMARY = "#00d4ff"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"
    GREEN = "#00ff88"
    ACCENT = "#ff6b00"


class DesktopIcon(QWidget):
    """Single desktop icon with label"""
    
    icon_double_clicked = pyqtSignal(str)
    icon_right_clicked = pyqtSignal(str, object)
    
    def __init__(self, name: str, icon_type: str = "default", parent=None):
        super().__init__(parent)
        self.name = name
        self.icon_type = icon_type
        self.setFixedSize(80, 90)
        self.setMouseTracking(True)
        
        # Layout
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(4)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Icon label (emoji)
        self.icon_label = QLabel(self.get_icon_emoji())
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.icon_label.setFont(QFont("Segoe UI Emoji", 28))
        self.icon_label.setStyleSheet(f"""
            QLabel {{
                background: transparent;
                color: {DesktopIconColors.PRIMARY};
            }}
        """)
        layout.addWidget(self.icon_label)
        
        # Name label
        self.name_label = QLabel(name)
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_label.setFont(QFont("Consolas", 8))
        self.name_label.setWordWrap(True)
        self.name_label.setStyleSheet(f"""
            QLabel {{
                background: transparent;
                color: {DesktopIconColors.TEXT};
                border: none;
            }}
            QLabel:hover {{
                color: {DesktopIconColors.PRIMARY};
            }}
        """)
        layout.addWidget(self.name_label)
        
        self.setStyleSheet(f"""
            QWidget {{
                background: transparent;
                border: 1px solid transparent;
                border-radius: 6px;
            }}
            QWidget:hover {{
                background: rgba(0, 212, 255, 0.1);
                border: 1px solid {DesktopIconColors.BORDER_HOVER};
            }}
        """)
        
        # Dragging state
        self.dragging = False
        self.drag_start_pos = None
    
    def get_icon_emoji(self):
        """Get emoji based on icon type"""
        icons = {
            "computer": "💻",
            "folder": "📁",
            "files": "📂",
            "terminal": "⌨️",
            "calculator": "🧮",
            "notes": "📝",
            "calendar": "📅",
            "settings": "⚙️",
            "browser": "🌐",
            "music": "🎵",
            "weather": "🌤️",
            "screenshot": "📸",
            "taskbar": "📊",
            "trash": "🗑️",
            "default": "📌"
        }
        return icons.get(self.icon_type, icons["default"])
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start_pos = event.pos()
            self.dragging = False
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_context_menu(event.globalPosition().toPoint())
        super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        if self.drag_start_pos and not self.dragging:
            distance = (event.pos() - self.drag_start_pos).manhattanLength()
            if distance > QApplication.startDragDistance():
                self.dragging = True
                # Start drag operation
                drag = QDrag(self)
                mime_data = self.window().createMimeDataFromDrag(self.name)
                drag.setMimeData(mime_data)
                drag.exec(Qt.DropAction.MoveAction)
        super().mouseMoveEvent(event)
    
    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.icon_double_clicked.emit(self.name)
        super().mouseDoubleClickEvent(event)
    
    def show_context_menu(self, pos):
        """Show right-click context menu"""
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {DesktopIconColors.ICON_BG};
                color: {DesktopIconColors.TEXT};
                border: 1px solid {DesktopIconColors.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 20px;
            }}
            QMenu::item:selected {{
                background: {DesktopIconColors.PRIMARY_DIM};
                color: {DesktopIconColors.WHITE};
            }}
        """)
        
        # Add menu actions
        open_action = menu.addAction("🚀 Open")
        open_action.triggered.connect(lambda: self.icon_double_clicked.emit(self.name))
        
        menu.addSeparator()
        rename_action = menu.addAction("✏️ Rename")
        rename_action.triggered.connect(self.rename_icon)
        
        delete_action = menu.addAction("🗑️ Delete")
        delete_action.triggered.connect(self.delete_icon)
        
        menu.addSeparator()
        props_action = menu.addAction("ℹ️ Properties")
        props_action.triggered.connect(self.show_properties)
        
        menu.exec(pos)
    
    def rename_icon(self):
        """Rename the icon"""
        new_name, ok = QInputDialog.getText(
            self, "Rename", "Enter new name:", 
            text=self.name
        )
        if ok and new_name:
            self.name = new_name
            self.name_label.setText(new_name)
    
    def delete_icon(self):
        """Delete the icon"""
        reply = QMessageBox.question(
            self, "Delete", 
            f"Delete '{self.name}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.setParent(None)
            self.deleteLater()
    
    def show_properties(self):
        """Show icon properties"""
        QMessageBox.information(
            self, "Properties",
            f"Name: {self.name}\nType: {self.icon_type}\nSize: 80x90"
        )


class DesktopIconsArea(QWidget):
    """Area containing all desktop icons"""
    
    icon_activated = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.icons = {}
        self.setup_default_icons()
        
    def setup_default_icons(self):
        """Create default desktop icons"""
        default_icons = [
            ("My Computer", "computer", (20, 20)),
            ("File Manager", "files", (20, 120)),
            ("Terminal", "terminal", (20, 220)),
            ("Calculator", "calculator", (20, 320)),
            ("Sticky Notes", "notes", (20, 420)),
            ("Calendar", "calendar", (120, 20)),
            ("Weather", "weather", (120, 120)),
            ("Music Player", "music", (120, 220)),
            ("Screenshots", "screenshot", (120, 320)),
            ("Settings", "settings", (120, 420)),
            ("Web Browser", "browser", (220, 20)),
            ("Task Manager", "taskbar", (220, 120)),
            ("Recycle Bin", "trash", (220, 220)),
        ]
        
        for name, icon_type, position in default_icons:
            self.add_icon(name, icon_type, position)
    
    def add_icon(self, name: str, icon_type: str, position: tuple):
        """Add a desktop icon"""
        icon = DesktopIcon(name, icon_type, self)
        icon.move(position[0], position[1])
        icon.icon_double_clicked.connect(self.icon_activated.emit)
        icon.show()
        self.icons[name] = icon
        return icon
    
    def remove_icon(self, name: str):
        """Remove a desktop icon"""
        if name in self.icons:
            icon = self.icons[name]
            icon.setParent(None)
            icon.deleteLater()
            del self.icons[name]
    
    def get_icon_positions(self):
        """Get all icon positions for saving"""
        positions = {}
        for name, icon in self.icons.items():
            positions[name] = (icon.x(), icon.y())
        return positions
    
    def load_icon_positions(self, positions: dict):
        """Load saved icon positions"""
        for name, pos in positions.items():
            if name in self.icons:
                self.icons[name].move(pos[0], pos[1])
