"""
J.A.R.V.I.S. Self-Browsing System & Hardware Screen Integration
Web browser, screen sharing, AI project display, hardware integration
"""

import sys
import os
import json
import subprocess
import threading
import webbrowser
from pathlib import Path
from datetime import datetime
from PyQt6.QtCore import Qt, QTimer, QSize, pyqtSignal, QUrl
from PyQt6.QtGui import QColor, QFont, QIcon
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
    QLineEdit, QLabel, QFrame, QComboBox, QSplitter,
    QTabWidget, QMessageBox, QToolBar, QStatusBar
)

sys.path.insert(0, str(Path(__file__).parent))

# Try to import web engine for browser
try:
    from PyQt6.QtWebEngineWidgets import QWebEngineView
    from PyQt6.QtWebEngineCore import QWebEngineSettings
    HAS_WEBENGINE = True
except ImportError:
    HAS_WEBENGINE = False
    # Will use system browser as fallback

try:
    import screeninfo
    HAS_SCREENINFO = True
except:
    HAS_SCREENINFO = False

DATA_DIR = Path(__file__).parent / "data" / "browser"
DATA_DIR.mkdir(parents=True, exist_ok=True)


class BrowserColors:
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


class AIProject:
    """AI Project display configuration"""
    def __init__(self, name, url, description, category):
        self.name = name
        self.url = url
        self.description = description
        self.category = category
        self.icon = "🤖"


# Pre-configured AI projects and demos
AI_PROJECTS = [
    AIProject("JARVIS Dashboard", "http://localhost:3000", "Main JARVIS control dashboard", "Dashboard"),
    AIProject("System Monitor", "http://localhost:8080", "Real-time system metrics", "Monitoring"),
    AIProject("AI Chat Interface", "https://chat.openai.com", "AI conversation interface", "AI Tools"),
    AIProject("Stable Diffusion", "http://localhost:7860", "AI image generation", "AI Tools"),
    AIProject("Ollama WebUI", "http://localhost:3000", "Local AI model interface", "AI Tools"),
    AIProject("Grafana Dashboard", "http://localhost:3000", "Data visualization", "Monitoring"),
    AIProject("Home Assistant", "http://localhost:8123", "Smart home control", "IoT"),
    AIProject("Camera Feed", "http://localhost:5000", "Live camera stream", "Hardware"),
    AIProject("Robot Control", "http://localhost:5001", "Robot interface", "Hardware"),
    AIProject("Sensor Dashboard", "http://localhost:5002", "IoT sensor data", "Hardware"),
]


class HardwareDisplay:
    """Hardware screen display manager"""
    def __init__(self):
        self.screens = []
        self.detect_screens()
    
    def detect_screens(self):
        """Detect connected displays"""
        if HAS_SCREENINFO:
            try:
                self.screens = screeninfo.get_monitors()
            except:
                self.screens = []
        else:
            self.screens = []
    
    def get_screen_info(self):
        """Get information about all screens"""
        info = []
        for i, screen in enumerate(self.screens):
            info.append({
                "id": i,
                "name": screen.name if hasattr(screen, 'name') else f"Display {i}",
                "width": screen.width,
                "height": screen.height,
                "x": screen.x,
                "y": screen.y,
                "is_primary": screen.is_primary if hasattr(screen, 'is_primary') else (i == 0)
            })
        return info
    
    def move_window_to_screen(self, window, screen_id):
        """Move a window to specific screen"""
        if screen_id < len(self.screens):
            screen = self.screens[screen_id]
            window.move(screen.x, screen.y)
            return True
        return False


class BrowserTab(QWidget):
    """Single browser tab"""
    
    def __init__(self, url: str = "about:blank", parent=None):
        super().__init__(parent)
        self.current_url = url
        self.setup_ui()
        
        if HAS_WEBENGINE and url != "about:blank":
            self.navigate(url)
    
    def setup_ui(self):
        """Setup browser tab UI"""
        if HAS_WEBENGINE:
            # Web engine view
            layout = QVBoxLayout(self)
            layout.setContentsMargins(0, 0, 0, 0)
            layout.setSpacing(0)
            
            self.web_view = QWebEngineView()
            self.web_view.urlChanged.connect(self.on_url_changed)
            self.web_view.loadProgress.connect(self.on_load_progress)
            layout.addWidget(self.web_view)
        else:
            # Fallback: Use system browser
            layout = QVBoxLayout(self)
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.setContentsMargins(20, 20, 20, 20)
            
            icon = QLabel("🌐")
            icon.setFont(QFont("Segoe UI Emoji", 64))
            icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon.setStyleSheet("background: transparent; color: #00d4ff;")
            layout.addWidget(icon)
            
            msg = QLabel("""
                <h2 style='color: #00d4ff;'>🌐 J.A.R.V.I.S. Browser</h2>
                <p style='color: #8ffcff; font-size: 14px;'>URLs will open in your default web browser</p>
                <p style='color: #3a8a9a; font-size: 12px;'>For embedded browser, install Python 3.12 or 3.13:</p>
                <code style='color: #00ff88; font-size: 12px;'>py -3.12 -m pip install PyQt6 PyQt6-WebEngine</code>
            """)
            msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
            msg.setWordWrap(True)
            msg.setStyleSheet("""
                background: #010d14; 
                padding: 40px;
                border-radius: 8px;
                color: #8ffcff;
            """)
            layout.addWidget(msg)
            
            self.web_view = None
    
    def navigate(self, url: str):
        """Navigate to URL"""
        try:
            if not url.startswith(('http://', 'https://', 'file://')):
                url = 'http://' + url
            
            self.current_url = url
            
            if HAS_WEBENGINE and self.web_view:
                self.web_view.load(QUrl(url))
            else:
                # Fallback: Open in system browser
                webbrowser.open(url)
        except Exception as e:
            print(f"Browser navigation error: {e}")
    
    def on_url_changed(self, url):
        """Handle URL change"""
        self.current_url = url.toString()
    
    def on_load_progress(self, progress):
        """Handle loading progress"""
        pass  # Could emit signal for progress bar
    
    def go_back(self):
        """Go back in history"""
        if self.web_view:
            self.web_view.back()
    
    def go_forward(self):
        """Go forward in history"""
        if self.web_view:
            self.web_view.forward()
    
    def reload(self):
        """Reload page"""
        if self.web_view:
            self.web_view.reload()
    
    def get_title(self):
        """Get page title"""
        if self.web_view:
            return self.web_view.title()
        return "Browser"


class JarvisBrowser(QWidget):
    """Main JARVIS Browser Window"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Browser - Self-Browsing System")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.tabs = []
        self.current_tab_index = 0
        self.hardware_display = HardwareDisplay()
        self.bookmarks = self.load_bookmarks()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup browser UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ── HEADER ──
        header = QFrame()
        header.setFixedHeight(52)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {BrowserColors.BG_LIGHT},
                    stop:1 {BrowserColors.BORDER});
                border: 1px solid {BrowserColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 6, 10, 6)
        header_layout.setSpacing(6)
        
        # Title
        title = QLabel("🌐 J.A.R.V.I.S. BROWSER")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {BrowserColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        # Navigation buttons
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(4)
        
        back_btn = QPushButton("◀")
        back_btn.setFixedSize(28, 28)
        back_btn.setToolTip("Go Back")
        back_btn.clicked.connect(self.go_back)
        nav_layout.addWidget(back_btn)
        
        forward_btn = QPushButton("▶")
        forward_btn.setFixedSize(28, 28)
        forward_btn.setToolTip("Go Forward")
        forward_btn.clicked.connect(self.go_forward)
        nav_layout.addWidget(forward_btn)
        
        reload_btn = QPushButton("⟳")
        reload_btn.setFixedSize(28, 28)
        reload_btn.setToolTip("Reload")
        reload_btn.clicked.connect(self.reload_page)
        nav_layout.addWidget(reload_btn)
        
        header_layout.addLayout(nav_layout)
        
        # URL bar
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search...")
        self.url_bar.setFont(QFont("Consolas", 10))
        self.url_bar.setStyleSheet(f"""
            QLineEdit {{
                background: {BrowserColors.BG};
                color: {BrowserColors.TEXT};
                border: 1px solid {BrowserColors.BORDER};
                border-radius: 4px;
                padding: 6px 10px;
            }}
            QLineEdit:focus {{
                border: 1px solid {BrowserColors.PRIMARY};
            }}
        """)
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        header_layout.addWidget(self.url_bar, stretch=1)
        
        # New tab button
        new_tab_btn = QPushButton("+")
        new_tab_btn.setFixedSize(28, 28)
        new_tab_btn.setToolTip("New Tab")
        new_tab_btn.clicked.connect(self.new_tab)
        header_layout.addWidget(new_tab_btn)
        
        # Hardware screen button
        screen_btn = QPushButton("🖥️ Screen")
        screen_btn.setToolTip("Move to Hardware Screen")
        screen_btn.clicked.connect(self.show_screen_selector)
        header_layout.addWidget(screen_btn)
        
        # AI Projects button
        projects_btn = QPushButton("🤖 AI Projects")
        projects_btn.setToolTip("View AI Projects")
        projects_btn.clicked.connect(self.show_ai_projects)
        header_layout.addWidget(projects_btn)
        
        # Close button
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(28, 28)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # ── STATUS BAR (create before tabs) ──
        status_frame = QFrame()
        status_frame.setFixedHeight(28)
        status_frame.setStyleSheet(f"""
            QFrame {{
                background: {BrowserColors.BG_LIGHT};
                border: 1px solid {BrowserColors.BORDER};
            }}
        """)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(10, 2, 10, 2)
        
        self.status_label = QLabel("Ready")
        self.status_label.setFont(QFont("Consolas", 8))
        self.status_label.setStyleSheet(f"color: {BrowserColors.TEXT_DIM}; background: transparent;")
        status_layout.addWidget(self.status_label)
        
        status_layout.addStretch()
        
        self.tab_count_label = QLabel("1 tab")
        self.tab_count_label.setFont(QFont("Consolas", 8))
        self.tab_count_label.setStyleSheet(f"color: {BrowserColors.TEXT_DIM}; background: transparent;")
        status_layout.addWidget(self.tab_count_label)
        
        # ── TAB BAR ──
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabsClosable(True)
        self.tab_widget.tabCloseRequested.connect(self.close_tab)
        self.tab_widget.currentChanged.connect(self.on_tab_changed)
        self.tab_widget.setStyleSheet(f"""
            QTabWidget::pane {{
                border: 1px solid {BrowserColors.BORDER};
                background: {BrowserColors.BG};
            }}
            QTabBar::tab {{
                background: {BrowserColors.BG_LIGHT};
                color: {BrowserColors.TEXT};
                border: 1px solid {BrowserColors.BORDER};
                padding: 8px 16px;
                margin-right: 2px;
                font-family: 'Consolas';
                font-size: 9px;
                min-width: 120px;
            }}
            QTabBar::tab:selected {{
                background: {BrowserColors.PRIMARY_DIM};
                color: {BrowserColors.WHITE};
                border-bottom-color: {BrowserColors.BG};
            }}
        """)
        
        # Create initial tab (now tab_count_label exists)
        self.new_tab()
        
        main_layout.addWidget(self.tab_widget)
        main_layout.addWidget(status_frame)
    
    def new_tab(self, url: str = "about:blank"):
        """Create new browser tab"""
        tab = BrowserTab(url)
        tab_index = self.tab_widget.addTab(tab, "New Tab")
        self.tabs.append(tab)
        self.tab_widget.setCurrentIndex(tab_index)
        self.current_tab_index = tab_index
        self.update_tab_count()
        self.status_label.setText(f"New tab created")
    
    def close_tab(self, index):
        """Close browser tab"""
        if len(self.tabs) > 1:
            self.tab_widget.removeTab(index)
            self.tabs.pop(index)
            self.update_tab_count()
            self.status_label.setText(f"Tab closed")
        else:
            self.close()
    
    def on_tab_changed(self, index):
        """Handle tab change"""
        if 0 <= index < len(self.tabs):
            self.current_tab_index = index
            tab = self.tabs[index]
            self.url_bar.setText(tab.current_url)
            self.update_tab_title(index)
    
    def update_tab_title(self, index):
        """Update tab title"""
        if 0 <= index < len(self.tabs):
            tab = self.tabs[index]
            title = tab.get_title()
            self.tab_widget.setTabText(index, title[:20])
    
    def update_tab_count(self):
        """Update tab count label"""
        self.tab_count_label.setText(f"{len(self.tabs)} tab(s)")
    
    def navigate_to_url(self):
        """Navigate to URL in URL bar"""
        url = self.url_bar.text().strip()
        if url and self.current_tab_index < len(self.tabs):
            self.tabs[self.current_tab_index].navigate(url)
            self.status_label.setText(f"Loading: {url}")
    
    def go_back(self):
        """Go back"""
        if self.current_tab_index < len(self.tabs):
            self.tabs[self.current_tab_index].go_back()
    
    def go_forward(self):
        """Go forward"""
        if self.current_tab_index < len(self.tabs):
            self.tabs[self.current_tab_index].go_forward()
    
    def reload_page(self):
        """Reload current page"""
        if self.current_tab_index < len(self.tabs):
            self.tabs[self.current_tab_index].reload()
            self.status_label.setText("Reloading...")
    
    def show_ai_projects(self):
        """Show AI projects dialog"""
        dialog = AIProjectsDialog(self)
        dialog.project_selected.connect(self.open_project)
        dialog.exec()
    
    def open_project(self, project: AIProject):
        """Open AI project in browser"""
        self.new_tab(project.url)
        self.status_label.setText(f"Opened: {project.name}")
    
    def show_screen_selector(self):
        """Show screen selector for hardware display"""
        screens = self.hardware_display.get_screen_info()
        
        if not screens:
            QMessageBox.information(
                self, "Screen Info",
                "No additional screens detected.\n\n"
                "Connect external display to use this feature."
            )
            return
        
        # Create selection dialog
        dialog = QMessageBox(self)
        dialog.setWindowTitle("Select Hardware Screen")
        dialog.setText("Choose display to move browser to:")
        
        screen_text = ""
        for screen in screens:
            primary = " (Primary)" if screen['is_primary'] else ""
            screen_text += f"Screen {screen['id']}: {screen['width']}x{screen['height']}{primary}\n"
        
        dialog.setInformativeText(screen_text)
        dialog.setStandardButtons(
            QMessageBox.StandardButton.Ok | 
            QMessageBox.StandardButton.Cancel
        )
        
        if dialog.exec() == QMessageBox.StandardButton.Ok:
            # Move to first non-primary screen (external display)
            for screen in screens:
                if not screen['is_primary']:
                    self.hardware_display.move_window_to_screen(self, screen['id'])
                    self.status_label.setText(f"Moved to Screen {screen['id']}")
                    break
    
    def load_bookmarks(self):
        """Load bookmarks from file"""
        bookmark_file = DATA_DIR / "bookmarks.json"
        if bookmark_file.exists():
            try:
                with open(bookmark_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_bookmarks(self):
        """Save bookmarks to file"""
        bookmark_file = DATA_DIR / "bookmarks.json"
        with open(bookmark_file, 'w') as f:
            json.dump(self.bookmarks, f, indent=2)


class AIProjectsDialog(QWidget):
    """AI Projects selection dialog"""
    
    project_selected = pyqtSignal(object)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("AI Projects & Hardware Integration")
        self.setFixedSize(700, 600)
        self.setWindowFlags(
            Qt.WindowType.Dialog |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup dialog UI"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(48)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {BrowserColors.BG_LIGHT},
                    stop:1 {BrowserColors.BORDER});
                border: 1px solid {BrowserColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(12, 6, 12, 6)
        
        title = QLabel("🤖 AI PROJECTS & HARDWARE")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {BrowserColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(26, 26)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(header)
        
        # Projects list
        projects_frame = QFrame()
        projects_frame.setStyleSheet(f"""
            QFrame {{
                background: {BrowserColors.BG};
                border: 1px solid {BrowserColors.BORDER};
            }}
        """)
        projects_layout = QVBoxLayout(projects_frame)
        projects_layout.setContentsMargins(10, 10, 10, 10)
        
        # Category filter
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(6)
        
        categories = ["All", "AI Tools", "Hardware", "Monitoring", "IoT", "Dashboard"]
        self.category_buttons = {}
        
        for cat in categories:
            btn = QPushButton(cat)
            btn.setCheckable(True)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {BrowserColors.BG_LIGHT};
                    color: {BrowserColors.TEXT};
                    border: 1px solid {BrowserColors.BORDER};
                    border-radius: 4px;
                    padding: 4px 10px;
                    font-family: 'Consolas';
                    font-size: 9px;
                }}
                QPushButton:checked {{
                    background: {BrowserColors.PRIMARY_DIM};
                    color: {BrowserColors.WHITE};
                    border: 1px solid {BrowserColors.PRIMARY};
                }}
            """)
            btn.clicked.connect(lambda checked, c=cat: self.filter_projects(c))
            filter_layout.addWidget(btn)
            self.category_buttons[cat] = btn
        
        projects_layout.addLayout(filter_layout)
        
        # Projects grid
        from PyQt6.QtWidgets import QScrollArea, QGridLayout
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")
        
        self.projects_widget = QWidget()
        self.projects_widget.setStyleSheet("background: transparent;")
        self.projects_grid = QGridLayout(self.projects_widget)
        self.projects_grid.setContentsMargins(5, 5, 5, 5)
        self.projects_grid.setSpacing(8)
        
        self.display_projects(AI_PROJECTS)
        
        scroll.setWidget(self.projects_widget)
        projects_layout.addWidget(scroll)
        
        layout.addWidget(projects_frame)
    
    def display_projects(self, projects):
        """Display projects in grid"""
        # Clear existing
        while self.projects_grid.count():
            child = self.projects_grid.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        row, col = 0, 0
        for project in projects:
            card = ProjectCard(project)
            card.clicked.connect(lambda p=project: self.on_project_clicked(p))
            self.projects_grid.addWidget(card, row, col)
            
            col += 1
            if col >= 2:
                col = 0
                row += 1
    
    def filter_projects(self, category):
        """Filter projects by category"""
        # Uncheck other buttons
        for cat, btn in self.category_buttons.items():
            if cat != category:
                btn.setChecked(False)
        
        if category == "All":
            self.display_projects(AI_PROJECTS)
        else:
            filtered = [p for p in AI_PROJECTS if p.category == category]
            self.display_projects(filtered)
    
    def on_project_clicked(self, project):
        """Handle project selection"""
        self.project_selected.emit(project)
        self.close()


class ProjectCard(QWidget):
    """Project display card"""
    
    clicked = pyqtSignal(object)
    
    def __init__(self, project: AIProject, parent=None):
        super().__init__(parent)
        self.project = project
        self.setup_ui()
    
    def setup_ui(self):
        """Setup project card"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        
        self.setStyleSheet(f"""
            QWidget {{
                background: {BrowserColors.BG_LIGHT};
                border: 1px solid {BrowserColors.BORDER};
                border-radius: 6px;
            }}
            QWidget:hover {{
                border: 1px solid {BrowserColors.PRIMARY};
                background: rgba(0, 212, 255, 0.05);
            }}
        """)
        
        # Header
        header_layout = QHBoxLayout()
        
        icon = QLabel(self.project.icon)
        icon.setFont(QFont("Segoe UI Emoji", 24))
        header_layout.addWidget(icon)
        
        info_layout = QVBoxLayout()
        name = QLabel(self.project.name)
        name.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        name.setStyleSheet(f"color: {BrowserColors.PRIMARY}; background: transparent;")
        info_layout.addWidget(name)
        
        category = QLabel(self.project.category)
        category.setFont(QFont("Consolas", 7))
        category.setStyleSheet(f"color: {BrowserColors.TEXT_DIM}; background: transparent;")
        info_layout.addWidget(category)
        
        header_layout.addLayout(info_layout)
        layout.addLayout(header_layout)
        
        # Description
        desc = QLabel(self.project.description)
        desc.setFont(QFont("Consolas", 8))
        desc.setWordWrap(True)
        desc.setStyleSheet(f"color: {BrowserColors.TEXT}; background: transparent;")
        layout.addWidget(desc)
        
        # URL
        url = QLabel(self.project.url)
        url.setFont(QFont("Consolas", 7))
        url.setStyleSheet(f"color: {BrowserColors.TEXT_DIM}; background: transparent;")
        layout.addWidget(url)
        
        # Open button
        open_btn = QPushButton("🚀 Open in Browser")
        open_btn.setStyleSheet(f"""
            QPushButton {{
                background: {BrowserColors.GREEN};
                color: {BrowserColors.BG};
                border: 1px solid {BrowserColors.GREEN};
                border-radius: 4px;
                padding: 6px;
                font-family: 'Consolas';
                font-size: 9px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: #33ffaa;
            }}
        """)
        open_btn.clicked.connect(lambda: self.clicked.emit(self.project))
        layout.addWidget(open_btn)
