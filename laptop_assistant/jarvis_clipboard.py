"""
J.A.R.V.I.S. Clipboard Manager
Track and manage clipboard history
"""

import sys
import json
import time
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QClipboard
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
    QListWidgetItem, QPushButton, QLabel, QFrame,
    QMenu, QMessageBox, QApplication
)

sys.path.insert(0, str(Path(__file__).parent))

DATA_DIR = Path(__file__).parent / "data" / "clipboard"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class ClipColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    PRIMARY_DIM = "#007a99"
    GREEN = "#00ff88"
    RED = "#ff3355"
    ACCENT = "#ff6b00"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class ClipboardManager(QWidget):
    """Clipboard manager with history"""
    
    item_selected = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Clipboard Manager")
        self.setMinimumSize(400, 600)
        self.resize(450, 650)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.clipboard = QApplication.clipboard()
        self.history = []
        self.max_items = 100
        self.monitoring = False
        
        self.load_history()
        self.setup_ui()
        
        # Monitor clipboard changes
        self.clipboard.dataChanged.connect(self.on_clipboard_changed)
        self.monitoring = True
    
    def setup_ui(self):
        """Setup clipboard manager UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(42)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {ClipColors.BG_LIGHT},
                    stop:1 {ClipColors.BORDER});
                border: 1px solid {ClipColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 4, 10, 4)
        
        title = QLabel("📋 CLIPBOARD HISTORY")
        title.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {ClipColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Item count
        self.count_label = QLabel(f"{len(self.history)} items")
        self.count_label.setFont(QFont("Consolas", 8))
        self.count_label.setStyleSheet(f"color: {ClipColors.TEXT_DIM}; background: transparent;")
        header_layout.addWidget(self.count_label)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(26, 26)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {ClipColors.RED};
                border: 1px solid {ClipColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {ClipColors.RED};
                color: {ClipColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Control buttons
        ctrl_frame = QFrame()
        ctrl_frame.setFixedHeight(36)
        ctrl_frame.setStyleSheet(f"""
            QFrame {{
                background: {ClipColors.BG_LIGHT};
                border: 1px solid {ClipColors.BORDER};
            }}
        """)
        ctrl_layout = QHBoxLayout(ctrl_frame)
        ctrl_layout.setContentsMargins(8, 2, 8, 2)
        ctrl_layout.setSpacing(4)
        
        # Clear button
        clear_btn = QPushButton("🗑️ Clear All")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {ClipColors.RED};
                color: {ClipColors.WHITE};
                border: 1px solid {ClipColors.RED};
                border-radius: 4px;
                padding: 4px 10px;
                font-family: 'Consolas';
                font-size: 9px;
            }}
            QPushButton:hover {{
                background: #ff5577;
            }}
        """)
        clear_btn.clicked.connect(self.clear_history)
        ctrl_layout.addWidget(clear_btn)
        
        # Save button
        save_btn = QPushButton("💾 Save")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: {ClipColors.GREEN};
                color: {ClipColors.BG};
                border: 1px solid {ClipColors.GREEN};
                border-radius: 4px;
                padding: 4px 10px;
                font-family: 'Consolas';
                font-size: 9px;
            }}
            QPushButton:hover {{
                background: #33ffaa;
            }}
        """)
        save_btn.clicked.connect(self.save_history)
        ctrl_layout.addWidget(save_btn)
        
        ctrl_layout.addStretch()
        
        # Status
        self.status_label = QLabel("Monitoring clipboard...")
        self.status_label.setFont(QFont("Consolas", 8))
        self.status_label.setStyleSheet(f"color: {ClipColors.TEXT_DIM}; background: transparent;")
        ctrl_layout.addWidget(self.status_label)
        
        main_layout.addWidget(ctrl_frame)
        
        # History list
        self.list_widget = QListWidget()
        self.list_widget.setFont(QFont("Consolas", 9))
        self.list_widget.setStyleSheet(f"""
            QListWidget {{
                background: {ClipColors.BG};
                color: {ClipColors.TEXT};
                border: 1px solid {ClipColors.BORDER};
            }}
            QListWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {ClipColors.BORDER};
            }}
            QListWidget::item:selected {{
                background: {ClipColors.PRIMARY_DIM};
                color: {ClipColors.WHITE};
            }}
            QListWidget::item:hover {{
                background: rgba(0, 212, 255, 0.1);
            }}
        """)
        self.list_widget.itemDoubleClicked.connect(self.on_item_double_clicked)
        self.list_widget.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self.show_context_menu)
        main_layout.addWidget(self.list_widget)
        
        # Populate list
        self.populate_list()
        
        # Main frame styling
        self.setStyleSheet(f"""
            QWidget {{
                background: {ClipColors.BG};
            }}
        """)
    
    def on_clipboard_changed(self):
        """Handle clipboard content change"""
        if not self.monitoring:
            return
        
        try:
            text = self.clipboard.text()
            if text and text.strip():
                text = text.strip()
                # Avoid duplicates
                if not self.history or self.history[0]["text"] != text:
                    item = {
                        "text": text,
                        "timestamp": datetime.now().isoformat(),
                        "length": len(text)
                    }
                    self.history.insert(0, item)
                    
                    # Limit history
                    if len(self.history) > self.max_items:
                        self.history = self.history[:self.max_items]
                    
                    self.populate_list()
                    self.update_count()
        except:
            pass
    
    def populate_list(self):
        """Populate the list widget"""
        self.list_widget.clear()
        
        for item in self.history:
            # Truncate long text
            display_text = item["text"][:80] + "..." if len(item["text"]) > 80 else item["text"]
            display_text = display_text.replace('\n', ' ↵ ')
            
            # Format with timestamp
            try:
                dt = datetime.fromisoformat(item["timestamp"])
                time_str = dt.strftime("%H:%M:%S")
            except:
                time_str = "??:??:??"
            
            list_item = QListWidgetItem(f"[{time_str}] {display_text}")
            list_item.setData(Qt.ItemDataRole.UserRole, item)
            self.list_widget.addItem(list_item)
    
    def on_item_double_clicked(self, item):
        """Handle double click on item"""
        data = item.data(Qt.ItemDataRole.UserRole)
        if data:
            text = data["text"]
            self.clipboard.setText(text)
            self.status_label.setText(f"Copied to clipboard ({len(text)} chars)")
            self.item_selected.emit(text)
    
    def show_context_menu(self, pos):
        """Show right-click context menu"""
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {ClipColors.BG_LIGHT};
                color: {ClipColors.TEXT};
                border: 1px solid {ClipColors.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 20px;
            }}
            QMenu::item:selected {{
                background: {ClipColors.PRIMARY_DIM};
                color: {ClipColors.WHITE};
            }}
        """)
        
        copy_action = menu.addAction("📋 Copy to Clipboard")
        copy_action.triggered.connect(self.copy_selected)
        
        menu.addSeparator()
        delete_action = menu.addAction("🗑️ Delete")
        delete_action.triggered.connect(self.delete_selected)
        
        menu.exec(self.list_widget.mapToGlobal(pos))
    
    def copy_selected(self):
        """Copy selected item to clipboard"""
        current_item = self.list_widget.currentItem()
        if current_item:
            self.on_item_double_clicked(current_item)
    
    def delete_selected(self):
        """Delete selected item"""
        current_row = self.list_widget.currentRow()
        if current_row >= 0:
            self.history.pop(current_row)
            self.populate_list()
            self.update_count()
            self.save_history()
    
    def clear_history(self):
        """Clear all clipboard history"""
        reply = QMessageBox.question(
            self, "Clear History",
            "Clear all clipboard history?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.history.clear()
            self.populate_list()
            self.update_count()
            self.save_history()
            self.status_label.setText("History cleared")
    
    def update_count(self):
        """Update item count label"""
        self.count_label.setText(f"{len(self.history)} items")
    
    def save_history(self):
        """Save history to file"""
        try:
            history_file = DATA_DIR / "clipboard_history.json"
            with open(history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2)
            self.status_label.setText("History saved")
        except Exception as e:
            self.status_label.setText(f"Error: {str(e)}")
    
    def load_history(self):
        """Load history from file"""
        try:
            history_file = DATA_DIR / "clipboard_history.json"
            if history_file.exists():
                with open(history_file, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
        except:
            self.history = []
