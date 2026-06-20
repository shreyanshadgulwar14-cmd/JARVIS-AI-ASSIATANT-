"""
J.A.R.V.I.S. Task/Todo Manager
Cyberpunk-themed task management with categories
"""

import sys
import json
import time
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, 
    QListWidgetItem, QPushButton, QLineEdit, QLabel, 
    QFrame, QComboBox, QCheckBox, QMessageBox, QMenu
)

sys.path.insert(0, str(Path(__file__).parent))

DATA_DIR = Path(__file__).parent / "data" / "tasks"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class TaskColors:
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


class TaskManager(QWidget):
    """Task/Todo manager widget"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Task Manager")
        self.setMinimumSize(450, 650)
        self.resize(500, 700)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.tasks = []
        self.load_tasks()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup task manager UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(42)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {TaskColors.BG_LIGHT},
                    stop:1 {TaskColors.BORDER});
                border: 1px solid {TaskColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 4, 10, 4)
        
        title = QLabel("✅ TASK MANAGER")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {TaskColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Task count
        self.count_label = QLabel("0 tasks")
        self.count_label.setFont(QFont("Consolas", 9))
        self.count_label.setStyleSheet(f"color: {TaskColors.TEXT_DIM}; background: transparent;")
        header_layout.addWidget(self.count_label)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(26, 26)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {TaskColors.RED};
                border: 1px solid {TaskColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {TaskColors.RED};
                color: {TaskColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Add task input
        input_frame = QFrame()
        input_frame.setStyleSheet(f"""
            QFrame {{
                background: {TaskColors.BG_LIGHT};
                border: 1px solid {TaskColors.BORDER};
            }}
        """)
        input_layout = QVBoxLayout(input_frame)
        input_layout.setContentsMargins(10, 8, 10, 8)
        input_layout.setSpacing(6)
        
        # Task input row
        task_input_layout = QHBoxLayout()
        task_input_layout.setSpacing(4)
        
        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Enter new task...")
        self.task_input.setFont(QFont("Consolas", 10))
        self.task_input.setStyleSheet(f"""
            QLineEdit {{
                background: {TaskColors.BG};
                color: {TaskColors.TEXT};
                border: 1px solid {TaskColors.BORDER};
                border-radius: 4px;
                padding: 6px 10px;
            }}
            QLineEdit:focus {{
                border: 1px solid {TaskColors.PRIMARY};
            }}
        """)
        self.task_input.returnPressed.connect(self.add_task)
        task_input_layout.addWidget(self.task_input, stretch=1)
        
        # Priority selector
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Low", "Medium", "High"])
        self.priority_combo.setFont(QFont("Consolas", 9))
        self.priority_combo.setStyleSheet(f"""
            QComboBox {{
                background: {TaskColors.BG};
                color: {TaskColors.TEXT};
                border: 1px solid {TaskColors.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        task_input_layout.addWidget(self.priority_combo)
        
        # Add button
        add_btn = QPushButton("➕ Add")
        add_btn.setStyleSheet(f"""
            QPushButton {{
                background: {TaskColors.GREEN};
                color: {TaskColors.BG};
                border: 1px solid {TaskColors.GREEN};
                border-radius: 4px;
                padding: 6px 12px;
                font-family: 'Consolas';
                font-size: 10px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #33ffaa;
            }}
        """)
        add_btn.clicked.connect(self.add_task)
        task_input_layout.addWidget(add_btn)
        
        input_layout.addLayout(task_input_layout)
        main_layout.addWidget(input_frame)
        
        # Filter buttons
        filter_frame = QFrame()
        filter_frame.setFixedHeight(36)
        filter_frame.setStyleSheet(f"""
            QFrame {{
                background: {TaskColors.BG};
                border: 1px solid {TaskColors.BORDER};
            }}
        """)
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(8, 2, 8, 2)
        filter_layout.setSpacing(4)
        
        self.filter_all = QPushButton("All")
        self.filter_all.setCheckable(True)
        self.filter_all.setChecked(True)
        self.filter_all.clicked.connect(lambda: self.filter_tasks("all"))
        
        self.filter_active = QPushButton("Active")
        self.filter_active.setCheckable(True)
        self.filter_active.clicked.connect(lambda: self.filter_tasks("active"))
        
        self.filter_completed = QPushButton("Completed")
        self.filter_completed.setCheckable(True)
        self.filter_completed.clicked.connect(lambda: self.filter_tasks("completed"))
        
        for btn in [self.filter_all, self.filter_active, self.filter_completed]:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {TaskColors.BG_LIGHT};
                    color: {TaskColors.TEXT};
                    border: 1px solid {TaskColors.BORDER};
                    border-radius: 4px;
                    padding: 4px 10px;
                    font-family: 'Consolas';
                    font-size: 9px;
                }}
                QPushButton:checked {{
                    background: {TaskColors.PRIMARY_DIM};
                    color: {TaskColors.WHITE};
                    border: 1px solid {TaskColors.PRIMARY};
                }}
            """)
            filter_layout.addWidget(btn)
        
        filter_layout.addStretch()
        
        # Clear completed button
        clear_btn = QPushButton("🗑️ Clear Done")
        clear_btn.setStyleSheet(f"""
            QPushButton {{
                background: {TaskColors.RED};
                color: {TaskColors.WHITE};
                border: 1px solid {TaskColors.RED};
                border-radius: 4px;
                padding: 4px 8px;
                font-family: 'Consolas';
                font-size: 9px;
            }}
            QPushButton:hover {{
                background: #ff5577;
            }}
        """)
        clear_btn.clicked.connect(self.clear_completed)
        filter_layout.addWidget(clear_btn)
        
        main_layout.addWidget(filter_frame)
        
        # Task list
        self.task_list = QListWidget()
        self.task_list.setFont(QFont("Consolas", 10))
        self.task_list.setStyleSheet(f"""
            QListWidget {{
                background: {TaskColors.BG};
                color: {TaskColors.TEXT};
                border: 1px solid {TaskColors.BORDER};
            }}
            QListWidget::item {{
                padding: 8px;
                border-bottom: 1px solid {TaskColors.BORDER};
            }}
            QListWidget::item:selected {{
                background: {TaskColors.PRIMARY_DIM};
                color: {TaskColors.WHITE};
            }}
        """)
        self.task_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.task_list.customContextMenuRequested.connect(self.show_context_menu)
        main_layout.addWidget(self.task_list)
        
        # Load tasks
        self.populate_tasks()
        self.update_count()
    
    def add_task(self):
        """Add a new task"""
        text = self.task_input.text().strip()
        if not text:
            return
        
        priority = self.priority_combo.currentText()
        task = {
            "id": int(time.time()),
            "text": text,
            "priority": priority,
            "completed": False,
            "created": datetime.now().isoformat()
        }
        
        self.tasks.insert(0, task)
        self.task_input.clear()
        self.populate_tasks()
        self.save_tasks()
        self.update_count()
    
    def populate_tasks(self, filter_type="all"):
        """Populate task list"""
        self.task_list.clear()
        
        for task in self.tasks:
            # Apply filter
            if filter_type == "active" and task["completed"]:
                continue
            if filter_type == "completed" and not task["completed"]:
                continue
            
            # Format task text
            priority_color = {
                "Low": TaskColors.TEXT_DIM,
                "Medium": TaskColors.ACCENT2,
                "High": TaskColors.RED
            }.get(task["priority"], TaskColors.TEXT)
            
            status_icon = "✅" if task["completed"] else "⬜"
            priority_icon = {"Low": "🔵", "Medium": "🟡", "High": "🔴"}.get(task["priority"], "⚪")
            
            item_text = f"{status_icon} {priority_icon} [{task['priority']}] {task['text']}"
            item = QListWidgetItem(item_text)
            item.setData(Qt.ItemDataRole.UserRole, task)
            
            if task["completed"]:
                item.setForeground(QColor(TaskColors.TEXT_DIM))
            
            self.task_list.addItem(item)
    
    def toggle_task(self, task_id: int):
        """Toggle task completion"""
        for task in self.tasks:
            if task["id"] == task_id:
                task["completed"] = not task["completed"]
                self.populate_tasks()
                self.save_tasks()
                self.update_count()
                break
    
    def delete_task(self, task_id: int):
        """Delete a task"""
        self.tasks = [t for t in self.tasks if t["id"] != task_id]
        self.populate_tasks()
        self.save_tasks()
        self.update_count()
    
    def clear_completed(self):
        """Clear all completed tasks"""
        reply = QMessageBox.question(
            self, "Clear Completed",
            "Delete all completed tasks?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.tasks = [t for t in self.tasks if not t["completed"]]
            self.populate_tasks()
            self.save_tasks()
            self.update_count()
    
    def filter_tasks(self, filter_type: str):
        """Filter tasks by type"""
        # Update button states
        self.filter_all.setChecked(filter_type == "all")
        self.filter_active.setChecked(filter_type == "active")
        self.filter_completed.setChecked(filter_type == "completed")
        
        self.populate_tasks(filter_type)
    
    def show_context_menu(self, pos):
        """Show right-click menu"""
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {TaskColors.BG_LIGHT};
                color: {TaskColors.TEXT};
                border: 1px solid {TaskColors.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 20px;
            }}
            QMenu::item:selected {{
                background: {TaskColors.PRIMARY_DIM};
                color: {TaskColors.WHITE};
            }}
        """)
        
        current_item = self.task_list.currentItem()
        if current_item:
            task = current_item.data(Qt.ItemDataRole.UserRole)
            
            toggle_action = menu.addAction("✅ Toggle Complete")
            toggle_action.triggered.connect(lambda: self.toggle_task(task["id"]))
            
            menu.addSeparator()
            delete_action = menu.addAction("🗑️ Delete")
            delete_action.triggered.connect(lambda: self.delete_task(task["id"]))
        
        menu.exec(self.task_list.mapToGlobal(pos))
    
    def update_count(self):
        """Update task count"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t["completed"])
        self.count_label.setText(f"{total} tasks ({completed} done)")
    
    def save_tasks(self):
        """Save tasks to file"""
        tasks_file = DATA_DIR / "tasks.json"
        with open(tasks_file, 'w') as f:
            json.dump(self.tasks, f, indent=2)
    
    def load_tasks(self):
        """Load tasks from file"""
        tasks_file = DATA_DIR / "tasks.json"
        if tasks_file.exists():
            try:
                with open(tasks_file, 'r') as f:
                    self.tasks = json.load(f)
            except:
                self.tasks = []
