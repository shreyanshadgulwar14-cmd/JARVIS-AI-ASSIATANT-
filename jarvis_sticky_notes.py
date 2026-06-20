"""
J.A.R.V.I.S. Sticky Notes Widget
Cyberpunk-themed floating notes with save/load
"""

import sys
import json
import time
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QTextCursor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, 
    QPushButton, QLabel, QFrame, QMessageBox
)

sys.path.insert(0, str(Path(__file__).parent))

DATA_DIR = Path(__file__).parent / "data" / "notes"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class NoteColors:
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
    NOTE_YELLOW = "#ffcc00"


class StickyNote(QWidget):
    """Single sticky note window"""
    
    note_closed = pyqtSignal(str)
    
    def __init__(self, note_id: str = None, parent=None):
        super().__init__(parent)
        self.note_id = note_id or f"note_{int(time.time())}"
        self.created_at = datetime.now().isoformat()
        self.modified_at = self.created_at
        
        self.setWindowTitle(f"JARVIS Note - {self.note_id}")
        self.setMinimumSize(300, 250)
        self.resize(350, 300)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setup_ui()
        self.load_note()
        
        # Auto-save every 30 seconds
        self.save_timer = QTimer(self)
        self.save_timer.timeout.connect(self.save_note)
        self.save_timer.start(30000)
    
    def setup_ui(self):
        """Setup user interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(36)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {NoteColors.BG_LIGHT},
                    stop:1 {NoteColors.BORDER});
                border: 1px solid {NoteColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(8, 2, 8, 2)
        
        # Title
        self.title_label = QLabel(f"📝 {self.note_id}")
        self.title_label.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        self.title_label.setStyleSheet(f"""
            color: {NoteColors.NOTE_YELLOW};
            background: transparent;
        """)
        header_layout.addWidget(self.title_label)
        
        header_layout.addStretch()
        
        # Time label
        self.time_label = QLabel()
        self.time_label.setFont(QFont("Consolas", 7))
        self.time_label.setStyleSheet(f"color: {NoteColors.TEXT_DIM}; background: transparent;")
        header_layout.addWidget(self.time_label)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {NoteColors.RED};
                border: 1px solid {NoteColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {NoteColors.RED};
                color: {NoteColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Text editor
        self.editor = QTextEdit()
        self.editor.setFont(QFont("Consolas", 10))
        self.editor.setStyleSheet(f"""
            QTextEdit {{
                background: {NoteColors.BG};
                color: {NoteColors.TEXT};
                border: 1px solid {NoteColors.BORDER};
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
                padding: 8px;
                selection-background-color: {NoteColors.PRIMARY_DIM};
            }}
            QTextEdit:focus {{
                border: 1px solid {NoteColors.PRIMARY};
            }}
        """)
        self.editor.setPlaceholderText("Type your note here...")
        self.editor.textChanged.connect(self.on_text_changed)
        main_layout.addWidget(self.editor)
        
        # Footer with save button
        footer = QFrame()
        footer.setFixedHeight(32)
        footer.setStyleSheet(f"""
            QFrame {{
                background: {NoteColors.BG_LIGHT};
                border: 1px solid {NoteColors.BORDER};
                border-bottom-left-radius: 8px;
                border-bottom-right-radius: 8px;
            }}
        """)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(8, 2, 8, 2)
        
        save_btn = QPushButton("💾 Save")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background: {NoteColors.GREEN};
                color: {NoteColors.BG};
                border: 1px solid {NoteColors.GREEN};
                border-radius: 4px;
                padding: 4px 12px;
                font-family: 'Consolas';
                font-size: 9px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #33ffaa;
            }}
        """)
        save_btn.clicked.connect(self.save_note)
        footer_layout.addWidget(save_btn)
        
        footer_layout.addStretch()
        
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Consolas", 8))
        self.status_label.setStyleSheet(f"color: {NoteColors.TEXT_DIM}; background: transparent;")
        footer_layout.addWidget(self.status_label)
        
        main_layout.addWidget(footer)
    
    def on_text_changed(self):
        """Handle text changes"""
        self.modified_at = datetime.now().isoformat()
        self.update_time_label()
    
    def update_time_label(self):
        """Update time display"""
        try:
            dt = datetime.fromisoformat(self.modified_at)
            time_str = dt.strftime("%H:%M:%S")
            self.time_label.setText(f"Modified: {time_str}")
        except:
            self.time_label.setText("")
    
    def save_note(self):
        """Save note to file"""
        try:
            note_data = {
                "id": self.note_id,
                "created_at": self.created_at,
                "modified_at": self.modified_at,
                "content": self.editor.toPlainText()
            }
            
            note_file = DATA_DIR / f"{self.note_id}.json"
            with open(note_file, 'w', encoding='utf-8') as f:
                json.dump(note_data, f, indent=2)
            
            self.status_label.setText("✓ Saved")
            QTimer.singleShot(2000, lambda: self.status_label.setText("Ready"))
        except Exception as e:
            self.status_label.setText(f"✗ Error: {str(e)}")
    
    def load_note(self):
        """Load note from file"""
        try:
            note_file = DATA_DIR / f"{self.note_id}.json"
            if note_file.exists():
                with open(note_file, 'r', encoding='utf-8') as f:
                    note_data = json.load(f)
                
                self.editor.setPlainText(note_data.get("content", ""))
                self.created_at = note_data.get("created_at", self.created_at)
                self.modified_at = note_data.get("modified_at", self.modified_at)
                self.status_label.setText("✓ Loaded")
            else:
                self.status_label.setText("New note")
            
            self.update_time_label()
        except Exception as e:
            self.status_label.setText(f"✗ Error: {str(e)}")
    
    def close(self):
        """Close and save note"""
        self.save_note()
        self.note_closed.emit(self.note_id)
        super().close()


class StickyNotesManager:
    """Manager for all sticky notes"""
    
    def __init__(self):
        self.notes = {}
        self.load_all_notes()
    
    def load_all_notes(self):
        """Load all saved notes"""
        if not DATA_DIR.exists():
            return
        
        for note_file in DATA_DIR.glob("*.json"):
            try:
                with open(note_file, 'r', encoding='utf-8') as f:
                    note_data = json.load(f)
                self.notes[note_data["id"]] = note_data
            except:
                pass
    
    def create_note(self) -> StickyNote:
        """Create a new sticky note"""
        note = StickyNote()
        note.show()
        return note
    
    def open_note(self, note_id: str) -> StickyNote:
        """Open an existing note"""
        if note_id in self.notes:
            note = StickyNote(note_id)
            note.show()
            return note
        return None
    
    def get_all_note_ids(self):
        """Get list of all note IDs"""
        return list(self.notes.keys())
    
    def delete_note(self, note_id: str):
        """Delete a note file"""
        try:
            note_file = DATA_DIR / f"{note_id}.json"
            if note_file.exists():
                note_file.unlink()
            if note_id in self.notes:
                del self.notes[note_id]
        except:
            pass
