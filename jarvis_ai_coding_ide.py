"""
J.A.R.V.I.S. AI CODING IDE v1.0
DeepSeek AI Powered - Completely Free
Automated Code Generation | Debugging | Refactoring | Execution
"""

import sys
import os
import json
import subprocess
import threading
from pathlib import Path
from datetime import datetime

try:
    from PyQt6.QtWidgets import (
        QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
        QPushButton, QSplitter, QFrame, QApplication, QTextEdit,
        QLineEdit, QTabWidget, QFileDialog, QMessageBox, QComboBox,
        QTreeWidget, QTreeWidgetItem, QStatusBar, QToolBar, QMenu,
        QMenuBar
    )
    from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QSize
    from PyQt6.QtGui import (
        QColor, QFont, QKeySequence, QAction, QIcon, QTextCursor
    )
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False
    print("PyQt6 required")
    sys.exit(1)


class DeepSeekAICoder:
    """DeepSeek AI Code Generation and Assistance"""
    
    def __init__(self):
        self.api_key = self._load_api_key()
        self.base_url = "https://api.deepseek.com/v1"
        self.conversation_history = []
    
    def _load_api_key(self):
        try:
            keys_file = Path(__file__).parent / "data" / "ai_keys.json"
            if keys_file.exists():
                with open(keys_file, 'r') as f:
                    keys = json.load(f)
                    return keys.get("deepseek", "")
        except:
            pass
        return ""
    
    def generate_code(self, prompt: str, language: str = "python") -> str:
        """Generate code from description"""
        if not self.api_key:
            return self._demo_code(prompt, language)
        
        import requests
        
        system_prompt = f"""You are an expert {language} programmer. Generate clean, efficient, well-commented code.

Rules:
- Write complete, working code
- Include error handling
- Add helpful comments
- Follow best practices
- Use modern syntax
- Make it production-ready

Return ONLY the code, no explanations."""
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"Write {language} code to: {prompt}"}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 4096
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except:
            pass
        
        return self._demo_code(prompt, language)
    
    def explain_code(self, code: str) -> str:
        """Explain what code does"""
        if not self.api_key:
            return "Code explanation requires DeepSeek API key"
        
        import requests
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "user", "content": f"Explain this code step by step:\n\n```{code}\n```"}
                    ],
                    "temperature": 0.5,
                    "max_tokens": 2048
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except:
            pass
        
        return "Explanation unavailable"
    
    def debug_code(self, code: str, error: str) -> str:
        """Debug and fix code"""
        if not self.api_key:
            return "Debugging requires DeepSeek API key"
        
        import requests
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "user", "content": f"Fix this code. Error: {error}\n\nCode:\n```{code}\n```\n\nReturn only the fixed code."}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 4096
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except:
            pass
        
        return "Debug unavailable"
    
    def refactor_code(self, code: str, goal: str) -> str:
        """Refactor code for better performance/readability"""
        if not self.api_key:
            return "Refactoring requires DeepSeek API key"
        
        import requests
        
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": "deepseek-chat",
                    "messages": [
                        {"role": "user", "content": f"Refactor this code to: {goal}\n\nCode:\n```{code}\n```\n\nReturn only the refactored code."}
                    ],
                    "temperature": 0.5,
                    "max_tokens": 4096
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except:
            pass
        
        return "Refactor unavailable"
    
    def _demo_code(self, prompt: str, language: str) -> str:
        """Generate demo code without API"""
        return f"""# {language} code generated by J.A.R.V.I.S. AI IDE
# To enable full AI features, set DeepSeek API key in Settings

def main():
    \"\"\"
    Generated code for: {prompt}
    Language: {language}
    \"\"\"
    print("Hello from J.A.R.V.I.S. AI IDE!")
    print("Set DeepSeek API key for full AI code generation")
    
    # Your code here
    # ...

if __name__ == "__main__":
    main()
"""


class CodeEditor(QTextEdit):
    """Advanced Code Editor"""
    
    def __init__(self):
        super().__init__()
        self.setFont(QFont("Consolas", 11))
        self.setTabStopDistance(4 * self.fontMetrics().horizontalAdvance(' '))
        self.setStyleSheet("""
            QTextEdit {
                background: #1e1e2e;
                color: #cdd6f4;
                border: none;
                padding: 10px;
            }
        """)
        
        # Auto-indent
        self.setAcceptRichText(False)
    
    def keyPressEvent(self, event):
        """Handle key events for auto-indent"""
        if event.key() == Qt.Key.Key_Tab:
            self.insertPlainText("    ")
        elif event.key() == Qt.Key.Key_Return:
            # Auto-indent
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.MoveOperation.StartOfLine)
            line = cursor.block().text()
            indent = len(line) - len(line.lstrip())
            self.insertPlainText("\n" + " " * indent)
        else:
            super().keyPressEvent(event)


class OutputPanel(QTextEdit):
    """Code Execution Output Panel"""
    
    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        self.setFont(QFont("Consolas", 10))
        self.setStyleSheet("""
            QTextEdit {
                background: #0a0a14;
                color: #00ff88;
                border: none;
                padding: 10px;
            }
        """)
    
    def append_output(self, text, color="#00ff88"):
        self.setTextColor(QColor(color))
        self.append(text)


class FileExplorer(QTreeWidget):
    """File Explorer Widget"""
    
    def __init__(self):
        super().__init__()
        self.setHeaderLabel("PROJECT FILES")
        self.setStyleSheet("""
            QTreeWidget {
                background: #1a1a2e;
                color: #cdd6f4;
                border: none;
                font-size: 11px;
            }
            QTreeWidget::item {
                padding: 5px;
            }
            QTreeWidget::item:selected {
                background: rgba(0, 150, 255, 100);
            }
        """)
        self.setIndentation(20)
    
    def load_project(self, path):
        """Load project files"""
        self.clear()
        self._add_directory(path, self.invisibleRootItem())
    
    def _add_directory(self, path, parent):
        """Add directory recursively"""
        try:
            for item in sorted(os.listdir(path)):
                full_path = os.path.join(path, item)
                if os.path.isdir(full_path):
                    folder = QTreeWidgetItem([f"📁 {item}"])
                    folder.setForeground(0, QColor("#89b4fa"))
                    parent.addChild(folder)
                    self._add_directory(full_path, folder)
                else:
                    file = QTreeWidgetItem([f"📄 {item}"])
                    file.setForeground(0, QColor("#cdd6f4"))
                    file.setData(0, Qt.ItemDataRole.UserRole, full_path)
                    parent.addChild(file)
        except:
            pass


class AICodingIDE(QMainWindow):
    """Main AI Coding IDE Window"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. AI Coding IDE - DeepSeek Powered (FREE)")
        self.setGeometry(100, 100, 1600, 1000)
        self.setStyleSheet("""
            QMainWindow {
                background: #1e1e2e;
            }
        """)
        
        self.ai_coder = DeepSeekAICoder()
        self.current_file = None
        
        # Create UI
        self._create_menu()
        self._create_toolbar()
        self._create_main_ui()
        self._create_statusbar()
    
    def _create_menu(self):
        """Create menu bar"""
        menubar = self.menuBar()
        menubar.setStyleSheet("""
            QMenuBar {
                background: #181825;
                color: #cdd6f4;
                border-bottom: 1px solid #313244;
            }
            QMenu {
                background: #181825;
                color: #cdd6f4;
                border: 1px solid #313244;
            }
        """)
        
        # File menu
        file_menu = menubar.addMenu("File")
        new_action = file_menu.addAction("New")
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self._new_file)
        
        open_action = file_menu.addAction("Open...")
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self._open_file)
        
        save_action = file_menu.addAction("Save")
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self._save_file)
        
        file_menu.addAction("Save As...", self._save_as)
        file_menu.addSeparator()
        file_menu.addAction("Exit")
        
        # Edit menu
        edit_menu = menubar.addMenu("Edit")
        undo_action = edit_menu.addAction("Undo")
        undo_action.setShortcut(QKeySequence.StandardKey.Undo)
        
        redo_action = edit_menu.addAction("Redo")
        redo_action.setShortcut(QKeySequence.StandardKey.Redo)
        edit_menu.addSeparator()
        
        cut_action = edit_menu.addAction("Cut")
        cut_action.setShortcut(QKeySequence.StandardKey.Cut)
        
        copy_action = edit_menu.addAction("Copy")
        copy_action.setShortcut(QKeySequence.StandardKey.Copy)
        
        paste_action = edit_menu.addAction("Paste")
        paste_action.setShortcut(QKeySequence.StandardKey.Paste)
        edit_menu.addSeparator()
        
        find_action = edit_menu.addAction("Find & Replace")
        find_action.setShortcut(QKeySequence.StandardKey.Find)
        
        # AI menu
        ai_menu = menubar.addMenu("AI Assistant")
        ai_menu.addAction("Generate Code", self._ai_generate)
        ai_menu.addAction("Explain Code", self._ai_explain)
        ai_menu.addAction("Debug Code", self._ai_debug)
        ai_menu.addAction("Refactor Code", self._ai_refactor)
        ai_menu.addAction("Optimize Code", self._ai_optimize)
        ai_menu.addSeparator()
        ai_menu.addAction("AI Chat", self._ai_chat)
    
    def _create_toolbar(self):
        """Create toolbar"""
        toolbar = QToolBar("Main Toolbar")
        toolbar.setIconSize(QSize(24, 24))
        toolbar.setStyleSheet("""
            QToolBar {
                background: #181825;
                border-bottom: 1px solid #313244;
                padding: 5px;
            }
            QToolButton {
                background: transparent;
                color: #cdd6f4;
                padding: 5px;
                border: none;
            }
            QToolButton:hover {
                background: rgba(0, 150, 255, 50);
            }
        """)
        self.addToolBar(toolbar)
        
        # Run button
        run_btn = QPushButton("▶ RUN")
        run_btn.setStyleSheet("""
            QPushButton {
                background: #00ff88;
                color: #000000;
                padding: 8px 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background: #33ffaa;
            }
        """)
        run_btn.clicked.connect(self._run_code)
        toolbar.addWidget(run_btn)
        
        # Stop button
        stop_btn = QPushButton("■ STOP")
        stop_btn.setStyleSheet("""
            QPushButton {
                background: #ff3355;
                color: #ffffff;
                padding: 8px 20px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
        """)
        stop_btn.clicked.connect(self._stop_code)
        toolbar.addWidget(stop_btn)
        
        toolbar.addSeparator()
        
        # Language selector
        toolbar.addWidget(QLabel(" Language: "))
        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Python", "JavaScript", "C++", "Java", "HTML/CSS"])
        self.lang_combo.setStyleSheet("""
            QComboBox {
                background: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #313244;
                padding: 5px;
            }
        """)
        toolbar.addWidget(self.lang_combo)
    
    def _create_main_ui(self):
        """Create main UI layout"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setSpacing(5)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Left - File Explorer
        self.file_explorer = FileExplorer()
        self.file_explorer.setMaximumWidth(250)
        self.file_explorer.itemDoubleClicked.connect(self._open_selected_file)
        main_layout.addWidget(self.file_explorer)
        
        # Center - Editor + Output
        center_split = QSplitter(Qt.Orientation.Vertical)
        
        # Tab widget for editors
        self.editor_tabs = QTabWidget()
        self.editor_tabs.setTabsClosable(True)
        self.editor_tabs.tabCloseRequested.connect(self._close_tab)
        self.editor_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: none;
            }
            QTabBar::tab {
                background: #181825;
                color: #cdd6f4;
                padding: 8px 20px;
                border: none;
            }
            QTabBar::tab:selected {
                background: #1e1e2e;
            }
        """)
        center_split.addWidget(self.editor_tabs)
        
        # Output panel
        output_label = QLabel("OUTPUT")
        output_label.setStyleSheet("background: #181825; color: #cdd6f4; padding: 5px; font-weight: bold;")
        
        self.output_panel = OutputPanel()
        
        output_widget = QWidget()
        output_layout = QVBoxLayout(output_widget)
        output_layout.setSpacing(0)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.addWidget(output_label)
        output_layout.addWidget(self.output_panel)
        
        center_split.addWidget(output_widget)
        center_split.setSizes([600, 300])
        
        main_layout.addWidget(center_split, 3)
        
        # Right - AI Assistant
        ai_split = QSplitter(Qt.Orientation.Vertical)
        ai_split.setMaximumWidth(350)
        
        # AI Generate panel
        ai_gen_group = QFrame()
        ai_gen_group.setStyleSheet("""
            QFrame {
                background: #181825;
                border-left: 1px solid #313244;
            }
        """)
        ai_gen_layout = QVBoxLayout(ai_gen_group)
        
        ai_title = QLabel("🤖 DEEPSEEK AI CODER")
        ai_title.setStyleSheet("color: #00ff88; font-size: 14px; font-weight: bold; padding: 10px;")
        ai_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ai_gen_layout.addWidget(ai_title)
        
        # Prompt
        prompt_label = QLabel("Describe what to code:")
        prompt_label.setStyleSheet("color: #cdd6f4; padding: 5px;")
        ai_gen_layout.addWidget(prompt_label)
        
        self.ai_prompt = QTextEdit()
        self.ai_prompt.setMaximumHeight(100)
        self.ai_prompt.setPlaceholderText("e.g., Create a web scraper that extracts data from websites...")
        self.ai_prompt.setStyleSheet("""
            QTextEdit {
                background: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #313244;
                padding: 8px;
            }
        """)
        ai_gen_layout.addWidget(self.ai_prompt)
        
        # Generate button
        gen_btn = QPushButton("GENERATE CODE")
        gen_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #00ff88, stop:1 #00cc66);
                color: #000000;
                padding: 12px;
                font-weight: bold;
                border: none;
                border-radius: 5px;
                font-size: 12px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #33ffaa, stop:1 #00ff88);
            }
        """)
        gen_btn.clicked.connect(self._ai_generate)
        ai_gen_layout.addWidget(gen_btn)
        
        # Quick templates
        template_label = QLabel("Quick Templates:")
        template_label.setStyleSheet("color: #cdd6f4; padding: 5px;")
        ai_gen_layout.addWidget(template_label)
        
        templates = [
            "Web Scraper", "REST API", "GUI App", 
            "Database CRUD", "File Parser", "Game"
        ]
        
        for template in templates:
            btn = QPushButton(template)
            btn.setStyleSheet("""
                QPushButton {
                    background: #1e1e2e;
                    color: #cdd6f4;
                    padding: 8px;
                    border: 1px solid #313244;
                    border-radius: 3px;
                }
                QPushButton:hover {
                    background: #313244;
                }
            """)
            btn.clicked.connect(lambda checked, t=template: self._use_template(t))
            ai_gen_layout.addWidget(btn)
        
        ai_split.addWidget(ai_gen_group)
        
        # AI Chat panel
        ai_chat_group = QFrame()
        ai_chat_group.setStyleSheet("""
            QFrame {
                background: #181825;
                border-left: 1px solid #313244;
            }
        """)
        ai_chat_layout = QVBoxLayout(ai_chat_group)
        
        chat_title = QLabel("💬 AI CHAT")
        chat_title.setStyleSheet("color: #89b4fa; font-size: 14px; font-weight: bold; padding: 10px;")
        chat_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ai_chat_layout.addWidget(chat_title)
        
        self.ai_chat_display = QTextEdit()
        self.ai_chat_display.setReadOnly(True)
        self.ai_chat_display.setStyleSheet("""
            QTextEdit {
                background: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #313244;
                padding: 8px;
            }
        """)
        ai_chat_layout.addWidget(self.ai_chat_display)
        
        self.ai_chat_input = QLineEdit()
        self.ai_chat_input.setPlaceholderText("Ask AI anything about code...")
        self.ai_chat_input.returnPressed.connect(self._ai_chat_send)
        self.ai_chat_input.setStyleSheet("""
            QLineEdit {
                background: #1e1e2e;
                color: #cdd6f4;
                border: 1px solid #313244;
                padding: 8px;
            }
        """)
        ai_chat_layout.addWidget(self.ai_chat_input)
        
        chat_send_btn = QPushButton("Send")
        chat_send_btn.clicked.connect(self._ai_chat_send)
        ai_chat_layout.addWidget(chat_send_btn)
        
        ai_split.addWidget(ai_chat_group)
        
        main_layout.addWidget(ai_split)
    
    def _create_statusbar(self):
        """Create status bar"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.setStyleSheet("background: #181825; color: #cdd6f4;")
        self.statusBar.showMessage("Ready | DeepSeek AI IDE | FREE")
    
    def _new_file(self):
        """Create new file"""
        editor = CodeEditor()
        tab_name = "Untitled"
        self.editor_tabs.addTab(editor, tab_name)
        self.editor_tabs.setCurrentWidget(editor)
    
    def _open_file(self):
        """Open file"""
        file_path, _ = QFileDialog.getOpenFileName(self, "Open File")
        if file_path:
            self._load_file(file_path)
    
    def _load_file(self, file_path):
        """Load file into editor"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            editor = CodeEditor()
            editor.setPlainText(content)
            
            tab_name = Path(file_path).name
            self.editor_tabs.addTab(editor, tab_name)
            self.editor_tabs.setCurrentWidget(editor)
            
            self.current_file = file_path
            self.statusBar.showMessage(f"Opened: {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to open file: {e}")
    
    def _open_selected_file(self, item):
        """Open selected file in explorer"""
        file_path = item.data(0, Qt.ItemDataRole.UserRole)
        if file_path and os.path.isfile(file_path):
            self._load_file(file_path)
    
    def _save_file(self):
        """Save current file"""
        if self.current_file:
            editor = self.editor_tabs.currentWidget()
            if isinstance(editor, QTextEdit):
                with open(self.current_file, 'w', encoding='utf-8') as f:
                    f.write(editor.toPlainText())
                self.statusBar.showMessage(f"Saved: {self.current_file}")
        else:
            self._save_as()
    
    def _save_as(self):
        """Save file as"""
        file_path, _ = QFileDialog.getSaveFileName(self, "Save File")
        if file_path:
            self.current_file = file_path
            self._save_file()
    
    def _close_tab(self, index):
        """Close tab"""
        self.editor_tabs.removeTab(index)
    
    def _run_code(self):
        """Run current code"""
        editor = self.editor_tabs.currentWidget()
        if not isinstance(editor, QTextEdit):
            return
        
        code = editor.toPlainText()
        language = self.lang_combo.currentText()
        
        self.output_panel.append_output(f"Running {language} code...", "#89b4fa")
        
        def run():
            try:
                if language == "Python":
                    result = subprocess.run(
                        [sys.executable, "-c", code],
                        capture_output=True,
                        text=True,
                        timeout=30
                    )
                    if result.stdout:
                        self.output_panel.append_output(result.stdout, "#00ff88")
                    if result.stderr:
                        self.output_panel.append_output(result.stderr, "#ff3355")
                else:
                    self.output_panel.append_output(f"{language} execution not implemented yet", "#ffcc00")
            except subprocess.TimeoutExpired:
                self.output_panel.append_output("Error: Code execution timed out", "#ff3355")
            except Exception as e:
                self.output_panel.append_output(f"Error: {e}", "#ff3355")
        
        threading.Thread(target=run, daemon=True).start()
    
    def _stop_code(self):
        """Stop code execution"""
        self.output_panel.append_output("Execution stopped", "#ff3355")
    
    def _ai_generate(self):
        """Generate code with AI"""
        prompt = self.ai_prompt.toPlainText().strip()
        if not prompt:
            QMessageBox.warning(self, "Warning", "Please describe what to code")
            return
        
        self.output_panel.append_output("🤖 AI generating code...", "#89b4fa")
        language = self.lang_combo.currentText().lower()
        
        def generate():
            code = self.ai_coder.generate_code(prompt, language)
            
            # Create new tab with generated code
            editor = CodeEditor()
            editor.setPlainText(code)
            self.editor_tabs.addTab(editor, "AI Generated")
            self.editor_tabs.setCurrentWidget(editor)
            
            self.output_panel.append_output("✅ Code generated successfully!", "#00ff88")
        
        threading.Thread(target=generate, daemon=True).start()
    
    def _ai_explain(self):
        """Explain current code"""
        editor = self.editor_tabs.currentWidget()
        if not isinstance(editor, QTextEdit):
            return
        
        code = editor.toPlainText()
        self.output_panel.append_output("🤖 AI analyzing code...", "#89b4fa")
        
        def explain():
            explanation = self.ai_coder.explain_code(code)
            self.ai_chat_display.append(f"**AI Explanation:**\n{explanation}\n")
        
        threading.Thread(target=explain, daemon=True).start()
    
    def _ai_debug(self):
        """Debug current code"""
        editor = self.editor_tabs.currentWidget()
        if not isinstance(editor, QTextEdit):
            return
        
        code = editor.toPlainText()
        self.output_panel.append_output("🤖 AI debugging code...", "#89b4fa")
        
        def debug():
            fixed = self.ai_coder.debug_code(code, "Error in code")
            editor = CodeEditor()
            editor.setPlainText(fixed)
            self.editor_tabs.addTab(editor, "Debugged")
            self.editor_tabs.setCurrentWidget(editor)
        
        threading.Thread(target=debug, daemon=True).start()
    
    def _ai_refactor(self):
        """Refactor current code"""
        editor = self.editor_tabs.currentWidget()
        if not isinstance(editor, QTextEdit):
            return
        
        code = editor.toPlainText()
        self.output_panel.append_output("🤖 AI refactoring code...", "#89b4fa")
        
        def refactor():
            refactored = self.ai_coder.refactor_code(code, "improve performance and readability")
            editor = CodeEditor()
            editor.setPlainText(refactored)
            self.editor_tabs.addTab(editor, "Refactored")
            self.editor_tabs.setCurrentWidget(editor)
        
        threading.Thread(target=refactor, daemon=True).start()
    
    def _ai_optimize(self):
        """Optimize current code"""
        self._ai_refactor()  # Similar functionality
    
    def _ai_chat(self):
        """Open AI chat"""
        self.ai_chat_input.setFocus()
    
    def _ai_chat_send(self):
        """Send message to AI chat"""
        message = self.ai_chat_input.text().strip()
        if not message:
            return
        
        self.ai_chat_input.clear()
        self.ai_chat_display.append(f"**You:** {message}\n")
        
        def chat():
            # Use AI to respond
            response = self.ai_coder.generate_code(f"Answer this question about programming: {message}", "text")
            self.ai_chat_display.append(f"**AI:** {response}\n")
        
        threading.Thread(target=chat, daemon=True).start()
    
    def _use_template(self, template):
        """Use code template"""
        templates = {
            "Web Scraper": "Create a web scraper using BeautifulSoup to extract product prices from e-commerce websites",
            "REST API": "Build a REST API using Flask with CRUD operations for a todo list application",
            "GUI App": "Create a GUI application using PyQt6 with buttons, labels, and text input",
            "Database CRUD": "Implement database CRUD operations using SQLite for a user management system",
            "File Parser": "Write a file parser that reads CSV files and converts them to JSON format",
            "Game": "Create a simple Snake game using pygame with scoring and high score tracking"
        }
        self.ai_prompt.setText(templates.get(template, ""))


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Consolas", 10))
    app.setStyle("Fusion")
    
    window = AICodingIDE()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
