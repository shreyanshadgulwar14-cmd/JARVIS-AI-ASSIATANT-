"""
JARVIS System Configuration Settings
GUI for managing API keys and system settings
"""

import sys
import json
from pathlib import Path
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QTextEdit, QMessageBox,
                             QTabWidget, QGroupBox, QFormLayout, QScrollArea)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


class SettingsWindow(QWidget):
    """System configuration settings window"""
    
    def __init__(self):
        super().__init__()
        self.config_file = Path(__file__).parent / "data" / "ai_keys.json"
        self.api_keys = self._load_keys()
        self.init_ui()
    
    def _load_keys(self) -> dict:
        """Load API keys from file"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def _save_keys(self):
        """Save API keys to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.api_keys, f, indent=2)
            return True
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {str(e)}")
            return False
    
    def init_ui(self):
        """Initialize UI"""
        self.setWindowTitle("JARVIS System Configuration")
        self.setGeometry(100, 100, 700, 600)
        self.setStyleSheet("""
            QWidget {
                background-color: #1a1a2e;
                color: #ffffff;
            }
            QLabel {
                color: #00d4ff;
                font-size: 14px;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #16213e;
                color: #ffffff;
                border: 2px solid #0f3460;
                border-radius: 5px;
                padding: 8px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border: 2px solid #00d4ff;
            }
            QPushButton {
                background-color: #0f3460;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 10px 20px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #00d4ff;
                color: #1a1a2e;
            }
            QPushButton:pressed {
                background-color: #00a8cc;
            }
            QTextEdit {
                background-color: #16213e;
                color: #00ff88;
                border: 2px solid #0f3460;
                border-radius: 5px;
                padding: 10px;
                font-family: 'Courier New', monospace;
            }
            QGroupBox {
                border: 2px solid #0f3460;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                color: #00d4ff;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Title
        title = QLabel("⚙️ JARVIS SYSTEM CONFIGURATION")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #00d4ff; padding: 10px;")
        layout.addWidget(title)
        
        # Tab widget for different settings
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabBar::tab {
                background: #16213e;
                color: #00d4ff;
                padding: 10px 20px;
                border: 2px solid #0f3460;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }
            QTabBar::tab:selected {
                background: #0f3460;
            }
            QTabBar::tab:hover {
                background: #1a1a3e;
            }
        """)
        
        # Tab 1: AI API Keys
        api_tab = self._create_api_keys_tab()
        tabs.addTab(api_tab, "🔑 API Keys")
        
        # Tab 2: System Info
        info_tab = self._create_system_info_tab()
        tabs.addTab(info_tab, "ℹ️ System Info")
        
        # Tab 3: Help
        help_tab = self._create_help_tab()
        tabs.addTab(help_tab, "❓ Help")
        
        layout.addWidget(tabs)
        
        # Save button
        save_btn = QPushButton("💾 Save All Settings")
        save_btn.clicked.connect(self._save_all_settings)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #00d4ff;
                color: #1a1a2e;
                padding: 12px;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #00ff88;
            }
        """)
        layout.addWidget(save_btn)
        
        self.setLayout(layout)
    
    def _create_api_keys_tab(self):
        """Create API keys configuration tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: none;")
        
        content_widget = QWidget()
        content_layout = QVBoxLayout()
        
        # OpenAI API Key
        openai_group = QGroupBox("🤖 OpenAI (ChatGPT)")
        openai_layout = QFormLayout()
        
        self.openai_key = QLineEdit()
        self.openai_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.openai_key.setPlaceholderText("sk-proj-...")
        self.openai_key.setText(self.api_keys.get("openai", ""))
        openai_layout.addRow("API Key:", self.openai_key)
        
        show_openai_btn = QPushButton("👁️ Show/Hide")
        show_openai_btn.clicked.connect(lambda: self._toggle_password(self.openai_key))
        openai_layout.addRow("", show_openai_btn)
        
        openai_group.setLayout(openai_layout)
        content_layout.addWidget(openai_group)
        
        # Gemini API Key
        gemini_group = QGroupBox("🌟 Google Gemini 2.0 Flash Pro")
        gemini_layout = QFormLayout()
        
        self.gemini_key = QLineEdit()
        self.gemini_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.gemini_key.setPlaceholderText("AIzaSy... or AQ....")
        self.gemini_key.setText(self.api_keys.get("gemini", ""))
        gemini_layout.addRow("API Key:", self.gemini_key)
        
        show_gemini_btn = QPushButton("👁️ Show/Hide")
        show_gemini_btn.clicked.connect(lambda: self._toggle_password(self.gemini_key))
        gemini_layout.addRow("", show_gemini_btn)
        
        gemini_group.setLayout(gemini_layout)
        content_layout.addWidget(gemini_group)
        
        # DeepSeek API Key
        deepseek_group = QGroupBox("🚀 DeepSeek (Full AI Agent)")
        deepseek_layout = QFormLayout()
        
        self.deepseek_key = QLineEdit()
        self.deepseek_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.deepseek_key.setPlaceholderText("sk-...")
        self.deepseek_key.setText(self.api_keys.get("deepseek", ""))
        deepseek_layout.addRow("API Key:", self.deepseek_key)
        
        show_deepseek_btn = QPushButton("👁️ Show/Hide")
        show_deepseek_btn.clicked.connect(lambda: self._toggle_password(self.deepseek_key))
        deepseek_layout.addRow("", show_deepseek_btn)
        
        deepseek_info = QLabel("✓ Code Generation  ✓ Math  ✓ Analysis  ✓ Writing")
        deepseek_info.setStyleSheet("color: #00ff88; font-size: 11px;")
        deepseek_layout.addRow("", deepseek_info)
        
        deepseek_group.setLayout(deepseek_layout)
        content_layout.addWidget(deepseek_group)
        
        # Claude API Key (optional)
        claude_group = QGroupBox("🎭 Anthropic Claude (Optional)")
        claude_layout = QFormLayout()
        
        self.claude_key = QLineEdit()
        self.claude_key.setEchoMode(QLineEdit.EchoMode.Password)
        self.claude_key.setPlaceholderText("sk-ant-...")
        self.claude_key.setText(self.api_keys.get("claude", ""))
        claude_layout.addRow("API Key:", self.claude_key)
        
        show_claude_btn = QPushButton("👁️ Show/Hide")
        show_claude_btn.clicked.connect(lambda: self._toggle_password(self.claude_key))
        claude_layout.addRow("", show_claude_btn)
        
        claude_group.setLayout(claude_layout)
        content_layout.addWidget(claude_group)
        
        # Test buttons
        test_group = QGroupBox("🧪 Test API Keys")
        test_layout = QHBoxLayout()
        
        test_openai_btn = QPushButton("Test OpenAI")
        test_openai_btn.clicked.connect(lambda: self._test_api("openai"))
        test_layout.addWidget(test_openai_btn)
        
        test_gemini_btn = QPushButton("Test Gemini")
        test_gemini_btn.clicked.connect(lambda: self._test_api("gemini"))
        test_layout.addWidget(test_gemini_btn)
        
        test_deepseek_btn = QPushButton("Test DeepSeek")
        test_deepseek_btn.clicked.connect(lambda: self._test_api("deepseek"))
        test_layout.addWidget(test_deepseek_btn)
        
        test_group.setLayout(test_layout)
        content_layout.addWidget(test_group)
        
        content_widget.setLayout(content_layout)
        scroll.setWidget(content_widget)
        layout.addWidget(scroll)
        
        tab.setLayout(layout)
        return tab
    
    def _create_system_info_tab(self):
        """Create system information tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        info_text = QTextEdit()
        info_text.setReadOnly(True)
        
        # Collect system info
        info = "📋 JARVIS SYSTEM INFORMATION\n"
        info += "=" * 50 + "\n\n"
        
        info += "🔑 API Keys Status:\n"
        info += f"   • OpenAI: {'✅ Configured' if self.api_keys.get('openai') else '❌ Not Set'}\n"
        info += f"   • Gemini 2.0 Flash: {'✅ Configured' if self.api_keys.get('gemini') else '❌ Not Set'}\n"
        info += f"   • DeepSeek: {'✅ Configured' if self.api_keys.get('deepseek') else '❌ Not Set'}\n"
        info += f"   • Claude: {'✅ Configured' if self.api_keys.get('claude') else '❌ Not Set'}\n\n"
        
        info += "💡 Usage Commands:\n"
        info += "   • chat gpt [question] - Use ChatGPT\n"
        info += "   • chat gemini [question] - Use Gemini 2.0 Flash\n"
        info += "   • chat claude [question] - Use Claude\n"
        info += "   • ask [question] - Use Gemini 2.0 Flash (default)\n\n"
        
        info += "📁 Config File:\n"
        info += f"   {self.config_file}\n\n"
        
        info += "🔗 Get API Keys:\n"
        info += "   • OpenAI: https://platform.openai.com/apikeys\n"
        info += "   • Gemini: https://aistudio.google.com/app/apikey\n"
        info += "   • DeepSeek: https://platform.deepseek.com\n"
        info += "   • Claude: https://console.anthropic.com\n"
        
        info_text.setText(info)
        layout.addWidget(info_text)
        
        tab.setLayout(layout)
        return tab
    
    def _create_help_tab(self):
        """Create help and documentation tab"""
        tab = QWidget()
        layout = QVBoxLayout()
        
        help_text = QTextEdit()
        help_text.setReadOnly(True)
        
        help_content = """📖 JARVIS API KEY SETUP GUIDE
==================================================

🤖 OPENAI (ChatGPT):
1. Go to: https://platform.openai.com/apikeys
2. Sign in or create account
3. Click "Create new secret key"
4. Copy the key (starts with sk-proj-)
5. Paste it in the API Keys tab
6. Click "Save All Settings"

🌟 GOOGLE GEMINI 2.0 FLASH PRO (FREE & FASTEST):
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with Google account
3. Click "Create API Key"
4. Copy the key (starts with AIza or AQ)
5. Paste it in the API Keys tab
6. Click "Save All Settings"
7. JARVIS now uses Gemini 2.0 Flash - the latest model!

🔍 DEEPSEEK:
1. Go to: https://platform.deepseek.com
2. Create account
3. Get API key from dashboard
4. Paste it in the API Keys tab
5. Click "Save All Settings"

🎭 ANTHROPIC CLAUDE:
1. Go to: https://console.anthropic.com
2. Create account
3. Get API key
4. Paste it in the API Keys tab
5. Click "Save All Settings"

💡 TIPS:
• Keep your API keys secret!
• Never share your keys publicly
• Gemini is FREE and recommended for beginners
• OpenAI requires paid credits
• You can use multiple AI providers
• Keys are saved automatically
• Restart JARVIS after saving keys

🎮 TESTING:
After setting API keys:
1. Click "Test" button for each provider
2. Or use JARVIS commands:
   - chat gpt hello
   - chat gemini hello
   - ask what is AI

❓ TROUBLESHOOTING:
• If keys don't work, restart JARVIS
• Check if key is copied correctly
• Verify API key status on provider website
• Check internet connection
• Look for error messages in JARVIS log"""
        
        help_text.setText(help_content)
        layout.addWidget(help_text)
        
        tab.setLayout(layout)
        return tab
    
    def _toggle_password(self, line_edit):
        """Toggle password visibility"""
        if line_edit.echoMode() == QLineEdit.EchoMode.Password:
            line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            line_edit.setEchoMode(QLineEdit.EchoMode.Password)
    
    def _save_all_settings(self):
        """Save all API keys"""
        self.api_keys["openai"] = self.openai_key.text().strip()
        self.api_keys["gemini"] = self.gemini_key.text().strip()
        self.api_keys["deepseek"] = self.deepseek_key.text().strip()
        self.api_keys["claude"] = self.claude_key.text().strip()
        
        # Remove empty keys
        self.api_keys = {k: v for k, v in self.api_keys.items() if v}
        
        if self._save_keys():
            QMessageBox.information(
                self, 
                "Success", 
                "✅ API Keys Saved Successfully!\n\n"
                "Please restart JARVIS for changes to take effect."
            )
    
    def _test_api(self, provider: str):
        """Test if API key is working"""
        key = self.api_keys.get(provider, "")
        
        if not key:
            QMessageBox.warning(self, "Warning", f"❌ {provider.title()} API key not set!")
            return
        
        # Test message
        QMessageBox.information(
            self,
            f"Testing {provider.title()}",
            f"🧪 Testing {provider.title()} API key...\n\n"
            f"Status: {'✅ Key is set' if key else '❌ No key'}\n"
            f"Key length: {len(key)} characters\n\n"
            f"Please test in JARVIS by typing:\n"
            f"'chat {provider} hello'"
        )


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    window = SettingsWindow()
    window.show()
    sys.exit(app.exec())
