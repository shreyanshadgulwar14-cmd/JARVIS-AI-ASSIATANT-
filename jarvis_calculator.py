"""
J.A.R.V.I.S. Cyberpunk Calculator
Scientific calculator with holographic theme
"""

import sys
import math
from pathlib import Path
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QPushButton, QLineEdit, QLabel, QFrame
)

sys.path.insert(0, str(Path(__file__).parent))


class CalcColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    DISPLAY_BG = "#000a0f"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    PRIMARY_DIM = "#007a99"
    GREEN = "#00ff88"
    ACCENT = "#ff6b00"
    ACCENT2 = "#ffcc00"
    RED = "#ff3355"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class CyberCalculator(QWidget):
    """Cyberpunk-themed calculator"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS Calculator")
        self.setFixedSize(360, 520)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.expression = ""
        self.result = ""
        self.memory = 0
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup calculator interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(36)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {CalcColors.BG_LIGHT},
                    stop:1 {CalcColors.BORDER});
                border: 1px solid {CalcColors.BORDER};
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 2, 10, 2)
        
        title = QLabel("🧮 J.A.R.V.I.S. CALCULATOR")
        title.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {CalcColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(24, 24)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {CalcColors.RED};
                border: 1px solid {CalcColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {CalcColors.RED};
                color: {CalcColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Display
        display_frame = QFrame()
        display_frame.setStyleSheet(f"""
            QFrame {{
                background: {CalcColors.DISPLAY_BG};
                border: 1px solid {CalcColors.BORDER};
            }}
        """)
        display_layout = QVBoxLayout(display_frame)
        display_layout.setContentsMargins(12, 10, 12, 10)
        
        # Expression line
        self.expr_display = QLineEdit()
        self.expr_display.setReadOnly(True)
        self.expr_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.expr_display.setFont(QFont("Consolas", 12))
        self.expr_display.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                color: {CalcColors.TEXT_DIM};
                border: none;
                padding: 4px;
            }}
        """)
        display_layout.addWidget(self.expr_display)
        
        # Result line
        self.result_display = QLineEdit()
        self.result_display.setReadOnly(True)
        self.result_display.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.result_display.setFont(QFont("Consolas", 24, QFont.Weight.Bold))
        self.result_display.setStyleSheet(f"""
            QLineEdit {{
                background: transparent;
                color: {CalcColors.PRIMARY};
                border: none;
                padding: 8px 4px;
            }}
        """)
        display_layout.addWidget(self.result_display)
        
        main_layout.addWidget(display_frame)
        
        # Button grid
        button_frame = QFrame()
        button_frame.setStyleSheet(f"""
            QFrame {{
                background: {CalcColors.BG};
                border: 1px solid {CalcColors.BORDER};
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }}
        """)
        button_layout = QGridLayout(button_frame)
        button_layout.setContentsMargins(8, 8, 8, 8)
        button_layout.setSpacing(4)
        
        # Calculator buttons
        buttons = [
            # Row 1: Scientific functions
            ("sin", CalcColors.ACCENT2, "func"),
            ("cos", CalcColors.ACCENT2, "func"),
            ("tan", CalcColors.ACCENT2, "func"),
            ("log", CalcColors.ACCENT2, "func"),
            ("ln", CalcColors.ACCENT2, "func"),
            
            # Row 2: More functions + clear
            ("√", CalcColors.ACCENT2, "func"),
            ("x²", CalcColors.ACCENT2, "func"),
            ("π", CalcColors.ACCENT2, "func"),
            ("C", CalcColors.RED, "clear"),
            ("⌫", CalcColors.RED, "backspace"),
            
            # Row 3: Numbers 7-9 + divide
            ("7", CalcColors.BG_LIGHT, "number"),
            ("8", CalcColors.BG_LIGHT, "number"),
            ("9", CalcColors.BG_LIGHT, "number"),
            ("÷", CalcColors.PRIMARY_DIM, "operator"),
            ("%", CalcColors.PRIMARY_DIM, "operator"),
            
            # Row 4: Numbers 4-6 + multiply
            ("4", CalcColors.BG_LIGHT, "number"),
            ("5", CalcColors.BG_LIGHT, "number"),
            ("6", CalcColors.BG_LIGHT, "number"),
            ("×", CalcColors.PRIMARY_DIM, "operator"),
            ("1/x", CalcColors.ACCENT2, "func"),
            
            # Row 5: Numbers 1-3 + subtract
            ("1", CalcColors.BG_LIGHT, "number"),
            ("2", CalcColors.BG_LIGHT, "number"),
            ("3", CalcColors.BG_LIGHT, "number"),
            ("-", CalcColors.PRIMARY_DIM, "operator"),
            ("=", CalcColors.GREEN, "equals"),
            
            # Row 6: 0, decimal, add
            ("0", CalcColors.BG_LIGHT, "number"),
            (".", CalcColors.BG_LIGHT, "number"),
            ("+", CalcColors.PRIMARY_DIM, "operator"),
            ("(", CalcColors.TEXT_DIM, "paren"),
            (")", CalcColors.TEXT_DIM, "paren"),
        ]
        
        row, col = 0, 0
        for text, color, btn_type in buttons:
            btn = self.create_button(text, color, btn_type)
            btn.clicked.connect(lambda checked, t=text, bt=btn_type: self.on_button_click(t, bt))
            button_layout.addWidget(btn, row, col)
            
            col += 1
            if col >= 5:
                col = 0
                row += 1
        
        main_layout.addWidget(button_frame)
    
    def create_button(self, text: str, color: str, btn_type: str) -> QPushButton:
        """Create a calculator button"""
        btn = QPushButton(text)
        btn.setFixedSize(60, 45)
        btn.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        
        if btn_type == "equals":
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    color: {CalcColors.BG};
                    border: 2px solid {color};
                    border-radius: 6px;
                    font-weight: bold;
                }}
                QPushButton:hover {{
                    background: #33ffaa;
                    border: 2px solid #33ffaa;
                }}
                QPushButton:pressed {{
                    background: {CalcColors.BG};
                    color: {color};
                }}
            """)
        elif btn_type in ["clear", "backspace"]:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    color: {CalcColors.WHITE};
                    border: 1px solid {color};
                    border-radius: 6px;
                }}
                QPushButton:hover {{
                    background: #ff5577;
                }}
            """)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background: {color};
                    color: {CalcColors.TEXT};
                    border: 1px solid {CalcColors.BORDER};
                    border-radius: 6px;
                }}
                QPushButton:hover {{
                    background: {CalcColors.PRIMARY_DIM};
                    border: 1px solid {CalcColors.PRIMARY};
                    color: {CalcColors.WHITE};
                }}
                QPushButton:pressed {{
                    background: {CalcColors.PRIMARY};
                    color: {CalcColors.BG};
                }}
            """)
        
        return btn
    
    def on_button_click(self, text: str, btn_type: str):
        """Handle button clicks"""
        if btn_type == "clear":
            self.clear()
        elif btn_type == "backspace":
            self.backspace()
        elif btn_type == "equals":
            self.calculate()
        elif btn_type == "number":
            self.expression += text
            self.update_display()
        elif btn_type == "operator":
            self.add_operator(text)
        elif btn_type == "func":
            self.add_function(text)
        elif btn_type == "paren":
            self.expression += text
            self.update_display()
    
    def add_operator(self, op: str):
        """Add operator to expression"""
        op_map = {"÷": "/", "×": "*"}
        self.expression += op_map.get(op, op)
        self.update_display()
    
    def add_function(self, func: str):
        """Add mathematical function"""
        func_map = {
            "sin": "math.sin(",
            "cos": "math.cos(",
            "tan": "math.tan(",
            "log": "math.log10(",
            "ln": "math.log(",
            "√": "math.sqrt(",
            "x²": "**2",
            "π": str(math.pi),
            "1/x": "1/"
        }
        self.expression += func_map.get(func, func + "(")
        self.update_display()
    
    def calculate(self):
        """Calculate the result"""
        try:
            self.expr_display.setText(self.expression)
            result = eval(self.expression)
            
            # Format result
            if isinstance(result, float):
                if result == int(result):
                    self.result = str(int(result))
                else:
                    self.result = f"{result:.6f}".rstrip('0').rstrip('.')
            else:
                self.result = str(result)
            
            self.result_display.setText(self.result)
        except ZeroDivisionError:
            self.result_display.setText("Error: ÷ by 0")
        except Exception as e:
            self.result_display.setText("Error")
    
    def clear(self):
        """Clear calculator"""
        self.expression = ""
        self.result = ""
        self.expr_display.clear()
        self.result_display.setText("0")
    
    def backspace(self):
        """Remove last character"""
        self.expression = self.expression[:-1]
        self.update_display()
    
    def update_display(self):
        """Update display"""
        self.result_display.setText(self.expression if self.expression else "0")
