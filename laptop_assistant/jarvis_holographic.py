"""
JARVIS Holographic UI System
Animated holographic effects, floating panels, glowing borders, particle effects
"""

import sys
import math
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QFrame, QPushButton, QGraphicsOpacityEffect
)
from PyQt6.QtCore import (
    Qt, QTimer, QPropertyAnimation, QEasingCurve,
    QRectF, QPointF, pyqtSignal, QParallelAnimationGroup
)
from PyQt6.QtGui import (
    QPainter, QColor, QFont, QLinearGradient, 
    QRadialGradient, QPen, QPainterPath, QBrush,
    QConicalGradient, QFontDatabase
)


class HolographicColors:
    """Holographic color scheme"""
    # Primary hologram colors
    CYAN = QColor(0, 212, 255)
    BLUE = QColor(0, 150, 255)
    PURPLE = QColor(150, 100, 255)
    GREEN = QColor(0, 255, 136)
    
    # Gradients
    HOLO_GRADIENT_1 = [CYAN, BLUE, PURPLE]
    HOLO_GRADIENT_2 = [GREEN, CYAN, BLUE]
    
    # Backgrounds
    BG_DARK = QColor(5, 10, 20)
    BG_PANEL = QColor(10, 20, 40, 180)
    
    # Effects
    GLOW_CYAN = QColor(0, 212, 255, 100)
    GLOW_BLUE = QColor(0, 150, 255, 80)
    WHITE = QColor(255, 255, 255)


class HolographicRing(QWidget):
    """Animated holographic ring widget"""
    
    def __init__(self, size=150, parent=None):
        super().__init__(parent)
        self.size = size
        self.rotation = 0
        self.setFixedSize(size, size)
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.animate)
        self.timer.start(50)  # 20 FPS
    
    def animate(self):
        """Rotate the ring"""
        self.rotation = (self.rotation + 3) % 360
        self.update()
    
    def paintEvent(self, event):
        """Paint holographic ring"""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        center = QPointF(self.size / 2, self.size / 2)
        radius = self.size / 2 - 10
        
        # Outer ring
        p.save()
        p.translate(center)
        p.rotate(self.rotation)
        
        gradient = QConicalGradient(0, 0, 0)
        gradient.setColorAt(0, HolographicColors.CYAN)
        gradient.setColorAt(0.5, HolographicColors.BLUE)
        gradient.setColorAt(1, HolographicColors.PURPLE)
        
        pen = QPen(gradient, 3)
        p.setPen(pen)
        
        # Draw arc segments
        for i in range(4):
            angle = i * 90
            p.drawArc(
                QRectF(-radius, -radius, radius * 2, radius * 2),
                angle * 16,
                60 * 16
            )
        
        p.restore()
        
        # Inner ring (reverse rotation)
        p.save()
        p.translate(center)
        p.rotate(-self.rotation * 0.7)
        
        gradient2 = QConicalGradient(0, 0, 0)
        gradient2.setColorAt(0, HolographicColors.GREEN)
        gradient2.setColorAt(1, HolographicColors.CYAN)
        
        pen2 = QPen(gradient2, 2)
        p.setPen(pen2)
        
        for i in range(3):
            angle = i * 120
            p.drawArc(
                QRectF(-radius * 0.7, -radius * 0.7, radius * 1.4, radius * 1.4),
                angle * 16,
                80 * 16
            )
        
        p.restore()
        
        # Center glow
        radial = QRadialGradient(center, radius * 0.3)
        radial.setColorAt(0, QColor(0, 212, 255, 50))
        radial.setColorAt(1, Qt.GlobalColor.transparent)
        p.setBrush(radial)
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(center, radius * 0.3, radius * 0.3)


class HolographicPanel(QFrame):
    """Glowing holographic panel with animated borders"""
    
    def __init__(self, title="", parent=None):
        super().__init__(parent)
        self.title = title
        self.animation_phase = 0
        self.setup_ui()
        
        # Animation timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_animation)
        self.timer.start(100)
    
    def setup_ui(self):
        """Setup panel UI"""
        self.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba(10, 20, 40, 200),
                    stop:1 rgba(5, 10, 20, 220));
                border: 2px solid rgba(0, 212, 255, 100);
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 15)
        
        # Title
        if self.title:
            title_label = QLabel(self.title)
            title_label.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
            title_label.setStyleSheet("""
                color: #00d4ff;
                background: transparent;
                padding: 5px;
            """)
            layout.addWidget(title_label)
    
    def update_animation(self):
        """Update border glow animation"""
        self.animation_phase = (self.animation_phase + 1) % 360
        # Could update border colors here if needed
    
    def paintEvent(self, event):
        """Paint glowing border"""
        super().paintEvent(event)
        
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Animated glow effect on border
        glow_intensity = int(80 + 40 * math.sin(math.radians(self.animation_phase * 2)))
        glow_color = QColor(0, 212, 255, glow_intensity)
        
        pen = QPen(glow_color, 2)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        
        rect = self.rect().adjusted(1, 1, -1, -1)
        p.drawRoundedRect(rect, 8, 8)


class ParticleEffect(QWidget):
    """Floating particle effects"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.particles = []
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
        # Create particles
        for _ in range(30):
            self.particles.append({
                'x': 0,
                'y': 0,
                'vx': 0,
                'vy': 0,
                'size': 0,
                'alpha': 0,
                'color': 0
            })
            self.reset_particle(_)
        
        # Animation
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_particles)
        self.timer.start(33)  # 30 FPS
    
    def reset_particle(self, index):
        """Reset a particle"""
        import random
        p = self.particles[index]
        p['x'] = random.randint(0, self.width() if self.width() > 0 else 800)
        p['y'] = self.height() + 10 if self.height() > 0 else 600
        p['vx'] = random.uniform(-0.5, 0.5)
        p['vy'] = random.uniform(-2, -0.5)
        p['size'] = random.uniform(1, 3)
        p['alpha'] = random.uniform(100, 255)
        p['color'] = random.choice([0, 1, 2])  # 0=cyan, 1=blue, 2=green
    
    def update_particles(self):
        """Update particle positions"""
        for i, p in enumerate(self.particles):
            p['x'] += p['vx']
            p['y'] += p['vy']
            
            # Reset if out of bounds
            if p['y'] < -10 or p['x'] < -10 or p['x'] > self.width() + 10:
                self.reset_particle(i)
        
        self.update()
    
    def paintEvent(self, event):
        """Paint particles"""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        colors = [
            HolographicColors.CYAN,
            HolographicColors.BLUE,
            HolographicColors.GREEN
        ]
        
        for particle in self.particles:
            color = colors[particle['color']]
            color.setAlpha(int(particle['alpha']))
            
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawEllipse(
                QPointF(particle['x'], particle['y']),
                particle['size'],
                particle['size']
            )


class HolographicButton(QPushButton):
    """Animated holographic button with glow effects"""
    
    def __init__(self, text, color=HolographicColors.CYAN, parent=None):
        super().__init__(text, parent)
        self.base_color = color
        self.glow_phase = 0
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        
        # Animation
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_glow)
        self.timer.start(100)
        
        self.setStyleSheet(self.get_style())
    
    def get_style(self):
        """Get button stylesheet"""
        r, g, b = self.base_color.red(), self.base_color.green(), self.base_color.blue()
        return f"""
            QPushButton {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba({r}, {g}, {b}, 60),
                    stop:1 rgba({r//2}, {g//2}, {b//2}, 80));
                border: 2px solid rgba({r}, {g}, {b}, 150);
                border-radius: 6px;
                padding: 10px 20px;
                color: rgb({r}, {g}, {b});
                font-family: 'Consolas';
                font-size: 11px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 rgba({r}, {g}, {b}, 100),
                    stop:1 rgba({r//2}, {g//2}, {b//2}, 120));
                border: 2px solid rgba({r}, {g}, {b}, 200);
            }}
            QPushButton:pressed {{
                background: rgba({r}, {g}, {b}, 150);
            }}
        """
    
    def update_glow(self):
        """Update glow animation"""
        self.glow_phase = (self.glow_phase + 1) % 360
        # Could dynamically update stylesheet for pulsing effect


class HolographicHUD(QWidget):
    """Complete holographic HUD display"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        """Setup holographic HUD"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Background
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #050a14,
                    stop:0.5 #0a1428,
                    stop:1 #050a14);
            }
        """)
        
        # Main content
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Left panel
        left_panel = QVBoxLayout()
        left_panel.setSpacing(15)
        
        # Title with holographic ring
        title_section = QHBoxLayout()
        
        ring = HolographicRing(100)
        title_section.addWidget(ring)
        
        title_layout = QVBoxLayout()
        title = QLabel("J.A.R.V.I.S.")
        title.setFont(QFont("Consolas", 32, QFont.Weight.Bold))
        title.setStyleSheet("""
            color: #00d4ff;
            background: transparent;
        """)
        title_layout.addWidget(title)
        
        subtitle = QLabel("JUST A RATHER VERY INTELLIGENT SYSTEM")
        subtitle.setFont(QFont("Consolas", 9))
        subtitle.setStyleSheet("""
            color: #3a8a9a;
            background: transparent;
        """)
        title_layout.addWidget(subtitle)
        
        title_section.addLayout(title_layout)
        title_section.addStretch()
        
        left_panel.addLayout(title_section)
        
        # Status panels
        status_panel = HolographicPanel("SYSTEM STATUS")
        status_layout = QVBoxLayout(status_panel)
        
        status_items = [
            ("AI Core", "ONLINE", HolographicColors.GREEN),
            ("Voice System", "ACTIVE", HolographicColors.GREEN),
            ("Neural Net", "PROCESSING", HolographicColors.CYAN),
            ("Holographic UI", "RENDERING", HolographicColors.CYAN)
        ]
        
        for label, status, color in status_items:
            row = QHBoxLayout()
            
            name = QLabel(label)
            name.setFont(QFont("Consolas", 10))
            name.setStyleSheet("color: #8ffcff; background: transparent;")
            row.addWidget(name)
            
            row.addStretch()
            
            value = QLabel(status)
            value.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
            r, g, b = color.red(), color.green(), color.blue()
            value.setStyleSheet(f"color: rgb({r}, {g}, {b}); background: transparent;")
            row.addWidget(value)
            
            status_layout.addLayout(row)
        
        left_panel.addWidget(status_panel)
        
        # Metrics panel
        metrics = HolographicPanel("METRICS")
        metrics_layout = QVBoxLayout(metrics)
        
        metric_data = [
            ("Processing Power", "94.7%"),
            ("Memory Usage", "2.4 GB"),
            ("Neural Threads", "128"),
            ("Response Time", "0.03s")
        ]
        
        for label, value in metric_data:
            row = QHBoxLayout()
            
            name = QLabel(label)
            name.setFont(QFont("Consolas", 9))
            name.setStyleSheet("color: #5a9aaf; background: transparent;")
            row.addWidget(name)
            
            row.addStretch()
            
            val = QLabel(value)
            val.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
            val.setStyleSheet("color: #00d4ff; background: transparent;")
            row.addWidget(val)
            
            metrics_layout.addLayout(row)
        
        left_panel.addWidget(metrics)
        
        main_layout.addLayout(left_panel, 1)
        
        # Center area (main display)
        center_layout = QVBoxLayout()
        center_layout.setSpacing(15)
        
        # Particle effect overlay
        center_widget = QWidget()
        center_widget.setStyleSheet("""
            QWidget {
                background: rgba(10, 20, 40, 100);
                border: 2px solid rgba(0, 212, 255, 80);
                border-radius: 12px;
            }
        """)
        center_layout.addWidget(center_widget, 1)
        
        # Action buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        buttons = [
            ("ACTIVATE", HolographicColors.CYAN),
            ("ANALYZE", HolographicColors.BLUE),
            ("DEPLOY", HolographicColors.GREEN),
            ("MONITOR", HolographicColors.PURPLE)
        ]
        
        for text, color in buttons:
            btn = HolographicButton(text, color)
            btn.setFixedHeight(45)
            button_layout.addWidget(btn)
        
        center_layout.addLayout(button_layout)
        
        main_layout.addLayout(center_layout, 2)
        
        # Right panel
        right_panel = QVBoxLayout()
        right_panel.setSpacing(15)
        
        # Time display
        time_panel = HolographicPanel("TIMESTAMP")
        time_layout = QVBoxLayout(time_panel)
        
        self.time_label = QLabel(datetime.now().strftime("%H:%M:%S"))
        self.time_label.setFont(QFont("Consolas", 24, QFont.Weight.Bold))
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setStyleSheet("""
            color: #00d4ff;
            background: transparent;
        """)
        time_layout.addWidget(self.time_label)
        
        self.date_label = QLabel(datetime.now().strftime("%Y-%m-%d"))
        self.date_label.setFont(QFont("Consolas", 11))
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setStyleSheet("""
            color: #3a8a9a;
            background: transparent;
        """)
        time_layout.addWidget(self.date_label)
        
        right_panel.addWidget(time_panel)
        
        # Activity log
        log_panel = HolographicPanel("ACTIVITY LOG")
        log_layout = QVBoxLayout(log_panel)
        
        self.log_label = QLabel("""[SYS] Holographic UI initialized
[AI] Neural network online
[VOICE] Listening mode active
[NET] Connection established""")
        self.log_label.setFont(QFont("Consolas", 8))
        self.log_label.setStyleSheet("""
            color: #00ff88;
            background: transparent;
        """)
        self.log_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.log_label.setWordWrap(True)
        log_layout.addWidget(self.log_label)
        
        right_panel.addWidget(log_panel)
        
        main_layout.addLayout(right_panel, 1)
        
        layout.addLayout(main_layout)
        
        # Update time every second
        self.time_timer = QTimer()
        self.time_timer.timeout.connect(self.update_time)
        self.time_timer.start(1000)
    
    def update_time(self):
        """Update time display"""
        now = datetime.now()
        self.time_label.setText(now.strftime("%H:%M:%S"))
        self.date_label.setText(now.strftime("%Y-%m-%d"))


class HolographicWindow(QMainWindow):
    """Main holographic window"""
    
    def __init__(self):
        super().__init__()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup main window"""
        self.setWindowTitle("J.A.R.V.I.S. - Holographic Interface")
        self.setGeometry(100, 100, 1200, 700)
        
        # Remove window frame for holographic effect
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        
        # Main widget
        self.hud = HolographicHUD()
        self.setCentralWidget(self.hud)


if __name__ == "__main__":
    from PyQt6.QtWidgets import QApplication
    
    app = QApplication(sys.argv)
    app.setFont(QFont("Consolas"))
    
    window = HolographicWindow()
    window.show()
    
    sys.exit(app.exec())
