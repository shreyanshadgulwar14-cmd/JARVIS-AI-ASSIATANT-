"""
J.A.R.V.I.S. Advanced System Monitor
Real-time graphs for CPU, RAM, Network, Disk
"""

import sys
import time
import threading
from pathlib import Path
from collections import deque
from PyQt6.QtCore import Qt, QTimer, QRectF, QPointF, pyqtSignal
from PyQt6.QtGui import (
    QColor, QFont, QPainter, QPen, QLinearGradient, 
    QBrush, QPainterPath
)
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QProgressBar, QPushButton
)

sys.path.insert(0, str(Path(__file__).parent))

try:
    import psutil
    HAS_PSUTIL = True
except:
    HAS_PSUTIL = False


class MonColors:
    BG = "#010d14"
    BG_LIGHT = "#0a1a24"
    BORDER = "#0d3347"
    PRIMARY = "#00d4ff"
    PRIMARY_DIM = "#007a99"
    GREEN = "#00ff88"
    GREEN_DIM = "#00aa55"
    ACCENT = "#ff6b00"
    RED = "#ff3355"
    TEXT = "#8ffcff"
    TEXT_DIM = "#3a8a9a"
    WHITE = "#d8f8ff"


class GraphWidget(QWidget):
    """Real-time graph widget"""
    
    def __init__(self, title: str, color: str, parent=None):
        super().__init__(parent)
        self.title = title
        self.color = color
        self.data = deque(maxlen=60)  # Last 60 data points
        self.current_value = 0.0
        self.setFixedHeight(120)
        
        # Fill with zeros initially
        for _ in range(60):
            self.data.append(0.0)
    
    def add_data(self, value: float):
        """Add new data point"""
        self.current_value = value
        self.data.append(value)
        self.update()
    
    def paintEvent(self, event):
        """Paint the graph"""
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        w = self.width()
        h = self.height()
        
        # Background
        p.fillRect(self.rect(), QColor(MonColors.BG_LIGHT))
        
        # Border
        p.setPen(QPen(QColor(MonColors.BORDER), 1))
        p.drawRect(0, 0, w - 1, h - 1)
        
        # Title
        p.setPen(QColor(self.color))
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p.drawText(10, 20, f"{self.title}: {self.current_value:.1f}%")
        
        # Grid lines
        p.setPen(QPen(QColor(MonColors.BORDER), 0.5))
        for i in range(1, 4):
            y = int(h * 0.3 + (h * 0.7) * i / 4)
            p.drawLine(0, y, w, y)
        
        # Graph line
        if len(self.data) > 1:
            path = QPainterPath()
            points = []
            
            for i, value in enumerate(self.data):
                x = int(w * i / 59)
                y = int(h - (h * 0.7) * (value / 100.0))
                points.append(QPointF(x, y))
            
            if points:
                path.moveTo(points[0])
                for point in points[1:]:
                    path.lineTo(point)
            
            # Draw line
            pen = QPen(QColor(self.color), 2)
            p.setPen(pen)
            p.drawPath(path)
            
            # Draw gradient fill
            gradient_path = QPainterPath()
            gradient_path.addPath(path)
            gradient_path.lineTo(w, h)
            gradient_path.lineTo(0, h)
            gradient_path.closeSubpath()
            
            gradient = QLinearGradient(0, 0, 0, h)
            gradient.setColorAt(0, QColor(self.color, 80))
            gradient.setColorAt(1, QColor(self.color, 10))
            p.fillPath(gradient_path, QBrush(gradient))


class SystemMonitor(QWidget):
    """System monitor with graphs"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("JARVIS System Monitor")
        self.setMinimumSize(500, 650)
        self.resize(550, 700)
        self.setWindowFlags(
            Qt.WindowType.Window |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        self.setup_ui()
        
        # Update timer
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_metrics)
        self.update_timer.start(1000)
    
    def setup_ui(self):
        """Setup system monitor UI"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setFixedHeight(42)
        header.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 {MonColors.BG_LIGHT},
                    stop:1 {MonColors.BORDER});
                border: 1px solid {MonColors.BORDER};
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
            }}
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(10, 4, 10, 4)
        
        title = QLabel("📊 SYSTEM MONITOR")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {MonColors.PRIMARY}; background: transparent;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(26, 26)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {MonColors.RED};
                border: 1px solid {MonColors.RED};
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background: {MonColors.RED};
                color: {MonColors.BG};
            }}
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        main_layout.addWidget(header)
        
        # Graphs container
        graphs_frame = QFrame()
        graphs_frame.setStyleSheet(f"""
            QFrame {{
                background: {MonColors.BG};
                border: 1px solid {MonColors.BORDER};
            }}
        """)
        graphs_layout = QVBoxLayout(graphs_frame)
        graphs_layout.setContentsMargins(8, 8, 8, 8)
        graphs_layout.setSpacing(8)
        
        # CPU Graph
        self.cpu_graph = GraphWidget("CPU", MonColors.PRIMARY)
        graphs_layout.addWidget(self.cpu_graph)
        
        # Memory Graph
        self.mem_graph = GraphWidget("RAM", MonColors.GREEN)
        graphs_layout.addWidget(self.mem_graph)
        
        # Network Graph
        self.net_graph = GraphWidget("NET", MonColors.ACCENT)
        graphs_layout.addWidget(self.net_graph)
        
        # Disk Graph
        self.disk_graph = GraphWidget("DISK", MonColors.RED)
        graphs_layout.addWidget(self.disk_graph)
        
        main_layout.addWidget(graphs_frame)
        
        # Stats panel
        stats_frame = QFrame()
        stats_frame.setStyleSheet(f"""
            QFrame {{
                background: {MonColors.BG_LIGHT};
                border: 1px solid {MonColors.BORDER};
            }}
        """)
        stats_layout = QVBoxLayout(stats_frame)
        stats_layout.setContentsMargins(10, 10, 10, 10)
        
        # CPU Stats
        self.cpu_label = self.create_stat_label("CPU Usage", "0%", MonColors.PRIMARY)
        stats_layout.addWidget(self.cpu_label)
        
        # Memory Stats
        self.mem_label = self.create_stat_label("Memory", "0%", MonColors.GREEN)
        stats_layout.addWidget(self.mem_label)
        
        # Network Stats
        self.net_label = self.create_stat_label("Network", "0 MB/s", MonColors.ACCENT)
        stats_layout.addWidget(self.net_label)
        
        # Disk Stats
        self.disk_label = self.create_stat_label("Disk", "0%", MonColors.RED)
        stats_layout.addWidget(self.disk_label)
        
        # Battery Stats
        self.bat_label = self.create_stat_label("Battery", "0%", MonColors.TEXT)
        stats_layout.addWidget(self.bat_label)
        
        main_layout.addWidget(stats_frame)
    
    def create_stat_label(self, title: str, value: str, color: str):
        """Create a statistics label"""
        label = QLabel(f"{title}: {value}")
        label.setFont(QFont("Consolas", 10))
        label.setStyleSheet(f"""
            color: {color};
            background: transparent;
            padding: 4px;
        """)
        return label
    
    def update_metrics(self):
        """Update system metrics"""
        if not HAS_PSUTIL:
            return
        
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_graph.add_data(cpu_percent)
            self.cpu_label.setText(f"CPU Usage: {cpu_percent:.1f}%")
            
            # Memory
            mem = psutil.virtual_memory()
            mem_percent = mem.percent
            self.mem_graph.add_data(mem_percent)
            self.mem_label.setText(f"Memory: {mem_percent:.1f}% ({mem.used // (1024**3)}/{mem.total // (1024**3)} GB)")
            
            # Network
            net = psutil.net_io_counters()
            net_speed = (net.bytes_sent + net.bytes_recv) / (1024 * 1024)
            net_percent = min(100, net_speed * 10)
            self.net_graph.add_data(net_percent)
            self.net_label.setText(f"Network: ↑{net.bytes_sent // 1024} KB  ↓{net.bytes_recv // 1024} KB")
            
            # Disk
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            self.disk_graph.add_data(disk_percent)
            self.disk_label.setText(f"Disk: {disk_percent:.1f}% ({disk.used // (1024**3)}/{disk.total // (1024**3)} GB)")
            
            # Battery
            try:
                battery = psutil.sensors_battery()
                if battery:
                    bat_percent = battery.percent
                    bat_status = "⚡" if battery.power_plugged else "🔋"
                    self.bat_label.setText(f"Battery: {bat_status} {bat_percent}%")
            except:
                self.bat_label.setText("Battery: N/A")
                
        except Exception as e:
            pass
