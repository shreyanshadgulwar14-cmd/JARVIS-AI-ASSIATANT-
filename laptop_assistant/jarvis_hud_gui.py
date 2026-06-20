"""
J.A.R.V.I.S. ARC CORE GUI - Advanced Clean Interface
PyQt6-based HUD with arc reactor, system metrics, clean placements
"""

import math, os, sys, time, json, random, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from PyQt6.QtCore import (
        QEasingCurve, QRectF, QSize, Qt, QTimer, QPointF, pyqtSignal,
    )
    from PyQt6.QtGui import (
        QBrush, QColor, QFont, QLinearGradient, QPainter, QPen, QPixmap,
        QRadialGradient,
    )
    from PyQt6.QtWidgets import (
        QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit,
        QMainWindow, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
        QVBoxLayout, QWidget, QProgressBar, QFileDialog, QComboBox,
    )
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False

try:
    import psutil
    HAS_PSUTIL = True
except:
    HAS_PSUTIL = False

try:
    import pyttsx3
    HAS_TTS = True
except:
    HAS_TTS = False

BASE_DIR = Path(__file__).parent
CONFIG_DIR = BASE_DIR / "data"
CONFIG_DIR.mkdir(exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# TTS ENGINE
# ═══════════════════════════════════════════════════════════════
_tts_engine = None
_tts_lock = threading.Lock()

def init_tts():
    global _tts_engine
    if HAS_TTS:
        try:
            _tts_engine = pyttsx3.init()
            voices = _tts_engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'male' in voice.name.lower() or 'david' in voice.name.lower() or 'guy' in voice.name.lower():
                        _tts_engine.setProperty('voice', voice.id)
                        break
            _tts_engine.setProperty('rate', 175)
            _tts_engine.setProperty('volume', 0.9)
            return True
        except:
            return False
    return False

def speak(text, force=False, on_done=None):
    if not HAS_TTS:
        if on_done:
            on_done()
        return
    def _speak_thread():
        engine = None
        try:
            engine = pyttsx3.init()
            voices = engine.getProperty('voices')
            if voices:
                for voice in voices:
                    if 'male' in voice.name.lower() or 'david' in voice.name.lower() or 'guy' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
            engine.setProperty('rate', 175)
            engine.setProperty('volume', 0.9)
            engine.say(text)
            engine.runAndWait()
        except Exception:
            pass
        finally:
            try:
                if engine:
                    engine.stop()
                    del engine
            except Exception:
                pass
            if on_done:
                try:
                    on_done()
                except Exception:
                    pass
    thread = threading.Thread(target=_speak_thread, daemon=True)
    thread.start()

# ═══════════════════════════════════════════════════════════════
# COLOR THEME - Arc Core
# ═══════════════════════════════════════════════════════════════
class Theme:
    BG          = "#00060a"
    PANEL       = "#000d14"
    PANEL_ALT   = "#001018"
    BORDER      = "#0a2a3a"
    BORDER_HI   = "#155a7a"
    ACCENT      = "#00d4ff"
    ACCENT_DIM  = "#007a99"
    ACCENT_GLOW = "#001a2e"
    ORANGE      = "#ff6b00"
    GOLD        = "#ffcc00"
    GREEN       = "#00ff88"
    GREEN_DIM   = "#00aa55"
    RED         = "#ff3355"
    TEXT        = "#8ffcff"
    TEXT_DIM    = "#3a7a8a"
    TEXT_MED    = "#5ab0c0"
    WHITE       = "#d8f8ff"
    BAR_BG      = "#011520"
    INPUT_BG    = "#000a10"

def qcol(hex_str: str, alpha: int = 255) -> QColor:
    c = QColor(hex_str)
    c.setAlpha(alpha)
    return c

# ═══════════════════════════════════════════════════════════════
# SYSTEM METRICS
# ═══════════════════════════════════════════════════════════════
class SysMetrics:
    def __init__(self):
        self.cpu = 0.0
        self.mem = 0.0
        self.net = 0.0
        self._lock = threading.Lock()
        self._last_net = None
        self._last_net_t = time.time()
        self._running = True
        if HAS_PSUTIL:
            self._last_net = psutil.net_io_counters()
            t = threading.Thread(target=self._loop, daemon=True)
            t.start()

    def _loop(self):
        while self._running:
            try:
                self._update()
            except:
                pass
            time.sleep(1.5)

    def _update(self):
        if not HAS_PSUTIL:
            return
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory().percent
        nc = psutil.net_io_counters()
        now = time.time()
        dt = now - self._last_net_t
        if dt > 0 and self._last_net:
            sent = (nc.bytes_sent - self._last_net.bytes_sent) / dt
            recv = (nc.bytes_recv - self._last_net.bytes_recv) / dt
            net = (sent + recv) / (1024 * 1024)
        else:
            net = 0.0
        self._last_net = nc
        self._last_net_t = now
        with self._lock:
            self.cpu = cpu
            self.mem = mem
            self.net = net

    def snapshot(self):
        with self._lock:
            return {"cpu": self.cpu, "mem": self.mem, "net": self.net}

_metrics = SysMetrics()

# ═══════════════════════════════════════════════════════════════
# STYLES
# ═══════════════════════════════════════════════════════════════
PANEL_STYLE = f"""
    QWidget {{
        background: {Theme.PANEL};
        border: 1px solid {Theme.BORDER};
        border-radius: 8px;
    }}
"""

SECTION_TITLE_STYLE = f"""
    QLabel {{
        color: {Theme.ACCENT};
        background: transparent;
        border: none;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 2px;
        padding: 0px;
    }}
"""

SEPARATOR_STYLE = f"""
    QFrame {{
        background: {Theme.BORDER};
        border: none;
        max-height: 1px;
    }}
"""

INPUT_STYLE = f"""
    QLineEdit {{
        background: {Theme.INPUT_BG};
        color: {Theme.TEXT};
        border: 1px solid {Theme.BORDER};
        border-radius: 6px;
        padding: 8px 12px;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 13px;
        selection-background-color: {Theme.ACCENT_GLOW};
    }}
    QLineEdit:focus {{
        border: 1px solid {Theme.ACCENT};
    }}
"""

BTN_PRIMARY_STYLE = f"""
    QPushButton {{
        background: transparent;
        color: {Theme.ACCENT};
        border: 1px solid {Theme.ACCENT_DIM};
        border-radius: 6px;
        padding: 8px 20px;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 11px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    QPushButton:hover {{
        background: {Theme.ACCENT_GLOW};
        border: 1px solid {Theme.ACCENT};
    }}
    QPushButton:pressed {{
        background: {Theme.ACCENT_DIM};
        color: {Theme.WHITE};
    }}
"""

BTN_GREEN_STYLE = f"""
    QPushButton {{
        background: transparent;
        color: {Theme.GREEN};
        border: 1px solid {Theme.GREEN_DIM};
        border-radius: 6px;
        padding: 6px 16px;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    QPushButton:hover {{
        background: #001a10;
        border: 1px solid {Theme.GREEN};
    }}
"""

BTN_ORANGE_STYLE = f"""
    QPushButton {{
        background: transparent;
        color: {Theme.ORANGE};
        border: 1px solid {Theme.ORANGE};
        border-radius: 6px;
        padding: 6px 16px;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    QPushButton:hover {{
        background: #1a0d00;
    }}
"""

BTN_RED_STYLE = f"""
    QPushButton {{
        background: transparent;
        color: {Theme.RED};
        border: 1px solid {Theme.RED};
        border-radius: 6px;
        padding: 6px 16px;
        font-family: 'Segoe UI', 'Consolas', monospace;
        font-size: 10px;
        font-weight: bold;
        letter-spacing: 1px;
    }}
    QPushButton:hover {{
        background: #1a0008;
    }}
"""

METRIC_BAR_STYLE = f"""
    QFrame {{
        background: {Theme.PANEL_ALT};
        border: 1px solid {Theme.BORDER};
        border-radius: 6px;
    }}
"""

LOG_STYLE = f"""
    QTextEdit {{
        background: {Theme.PANEL};
        color: {Theme.TEXT};
        border: 1px solid {Theme.BORDER};
        border-radius: 6px;
        padding: 8px;
        font-family: 'Cascadia Code', 'Consolas', monospace;
        font-size: 12px;
        selection-background-color: {Theme.ACCENT_GLOW};
    }}
    QScrollBar:vertical {{
        background: {Theme.BG};
        width: 6px;
        border: none;
        border-radius: 3px;
    }}
    QScrollBar::handle:vertical {{
        background: {Theme.BORDER_HI};
        border-radius: 3px;
        min-height: 20px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
"""

# ═══════════════════════════════════════════════════════════════
# HUD CANVAS - Arc Reactor Animation
# ═══════════════════════════════════════════════════════════════
class HudCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.setMinimumSize(300, 300)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.muted = False
        self.speaking = False
        self.state = "INITIALISING"

        self._tick = 0
        self._scale = 1.0
        self._tgt_scale = 1.0
        self._halo = 55.0
        self._tgt_halo = 55.0
        self._last_t = time.time()
        self._scan = 0.0
        self._scan2 = 180.0
        self._rings = [0.0, 120.0, 240.0]
        self._pulses = [0.0, 50.0, 100.0]
        self._blink = True
        self._blink_tick = 0
        self._particles = []

        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(16)

    def _step(self):
        self._tick += 1
        now = time.time()
        if now - self._last_t > (0.12 if self.speaking else 0.5):
            if self.speaking:
                self._tgt_scale = random.uniform(1.06, 1.14)
                self._tgt_halo = random.uniform(145, 190)
            elif self.muted:
                self._tgt_scale = random.uniform(0.998, 1.002)
                self._tgt_halo = random.uniform(15, 28)
            else:
                self._tgt_scale = random.uniform(1.001, 1.008)
                self._tgt_halo = random.uniform(48, 68)
            self._last_t = now

        sp = 0.38 if self.speaking else 0.15
        self._scale += (self._tgt_scale - self._scale) * sp
        self._halo += (self._tgt_halo - self._halo) * sp

        speeds = [1.3, -0.9, 2.0] if self.speaking else [0.55, -0.35, 0.9]
        for i, spd in enumerate(speeds):
            self._rings[i] = (self._rings[i] + spd) % 360

        self._scan = (self._scan + (3.0 if self.speaking else 1.3)) % 360
        self._scan2 = (self._scan2 + (-2.0 if self.speaking else -0.75)) % 360

        fw = min(self.width(), self.height())
        lim = fw * 0.74
        spd = 4.2 if self.speaking else 2.0
        self._pulses = [r + spd for r in self._pulses if r + spd < lim]
        if len(self._pulses) < 3 and random.random() < (0.07 if self.speaking else 0.025):
            self._pulses.append(0.0)

        if self.speaking and random.random() < 0.28:
            cx, cy = self.width() / 2, self.height() / 2
            ang = random.uniform(0, 2 * math.pi)
            r_s = fw * 0.28
            self._particles.append([
                cx + math.cos(ang) * r_s, cy + math.sin(ang) * r_s,
                math.cos(ang) * random.uniform(0.9, 2.4),
                math.sin(ang) * random.uniform(0.9, 2.4) - 0.4, 1.0,
            ])
        self._particles = [
            [p[0] + p[2], p[1] + p[3], p[2] * 0.97, p[3] * 0.97, p[4] - 0.028]
            for p in self._particles if p[4] > 0
        ]

        self._blink_tick += 1
        if self._blink_tick >= 38:
            self._blink = not self._blink
            self._blink_tick = 0
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), qcol(Theme.BG))

        W, H = self.width(), self.height()
        cx, cy = W / 2, H / 2
        fw = min(W, H)

        # Subtle grid
        p.setPen(QPen(qcol(Theme.ACCENT_GLOW), 1))
        for x in range(0, W, 48):
            for y in range(0, H, 48):
                p.drawPoint(x, y)

        r_face = fw * 0.31

        # Halo glow
        for i in range(10):
            r = r_face * (1.8 - i * 0.08)
            frc = 1.0 - i / 10
            a = max(0, min(255, int(self._halo * 0.085 * frc)))
            col = qcol(Theme.RED if self.muted else Theme.ACCENT, a)
            p.setPen(QPen(col, 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - r, cy - r, r * 2, r * 2))

        # Pulse rings
        for pr in self._pulses:
            a = max(0, int(230 * (1.0 - pr / (fw * 0.74))))
            col = qcol(Theme.RED if self.muted else Theme.ACCENT, a)
            p.setPen(QPen(col, 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - pr, cy - pr, pr * 2, pr * 2))

        # Spinning arc rings
        for idx, (r_frac, w_r, arc_l, gap) in enumerate(
            [(0.48, 3, 115, 78), (0.40, 2, 78, 55), (0.32, 1, 56, 40)]
        ):
            ring_r = fw * r_frac
            base = self._rings[idx]
            a_val = max(0, min(255, int(self._halo * (1.0 - idx * 0.18))))
            col = qcol(Theme.RED if self.muted else Theme.ACCENT, a_val)
            p.setPen(QPen(col, w_r))
            p.setBrush(Qt.BrushStyle.NoBrush)
            angle = base
            rect = QRectF(cx - ring_r, cy - ring_r, ring_r * 2, ring_r * 2)
            while angle < base + 360:
                p.drawArc(rect, int(angle * 16), int(arc_l * 16))
                angle += arc_l + gap

        # Scanners
        sr = fw * 0.50
        sa = min(255, int(self._halo * 1.5))
        ex = 75 if self.speaking else 44
        p.setPen(QPen(qcol(Theme.RED if self.muted else Theme.ACCENT, sa), 2.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        srect = QRectF(cx - sr, cy - sr, sr * 2, sr * 2)
        p.drawArc(srect, int(self._scan * 16), int(ex * 16))
        p.setPen(QPen(qcol(Theme.ORANGE, sa // 2), 1.5))
        p.drawArc(srect, int(self._scan2 * 16), int(ex * 16))

        # Tick marks
        t_out, t_in = fw * 0.497, fw * 0.474
        p.setPen(QPen(qcol(Theme.ACCENT, 140), 1))
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            inn = t_in if deg % 30 == 0 else t_in + 6
            p.drawLine(
                QPointF(cx + t_out * math.cos(rad), cy - t_out * math.sin(rad)),
                QPointF(cx + inn * math.cos(rad), cy - inn * math.sin(rad)),
            )

        # Crosshair
        ch_r, gap_h = fw * 0.51, fw * 0.16
        p.setPen(QPen(qcol(Theme.ACCENT, int(self._halo * 0.5)), 1))
        p.drawLine(QPointF(cx - ch_r, cy), QPointF(cx - gap_h, cy))
        p.drawLine(QPointF(cx + gap_h, cy), QPointF(cx + ch_r, cy))
        p.drawLine(QPointF(cx, cy - ch_r), QPointF(cx, cy - gap_h))
        p.drawLine(QPointF(cx, cy + gap_h), QPointF(cx, cy + ch_r))

        # Corner brackets
        bl = 24
        bc = qcol(Theme.ACCENT, 210)
        hl, hr = cx - fw // 2, cx + fw // 2
        ht, hb = cy - fw // 2, cy + fw // 2
        p.setPen(QPen(bc, 2))
        for bx, by, dx, dy in [(hl, ht, 1, 1), (hr, ht, -1, 1), (hl, hb, 1, -1), (hr, hb, -1, -1)]:
            p.drawLine(QPointF(bx, by), QPointF(bx + dx * bl, by))
            p.drawLine(QPointF(bx, by), QPointF(bx, by + dy * bl))

        # Arc Reactor Core
        orb_r = int(fw * 0.27 * self._scale)
        oc = (200, 0, 50) if self.muted else (0, 60, 110)
        for i in range(8, 0, -1):
            r2 = int(orb_r * i / 8)
            frc = i / 8
            a = max(0, min(255, int(self._halo * 1.1 * frc)))
            p.setBrush(QBrush(QColor(int(oc[0] * frc), int(oc[1] * frc), int(oc[2] * frc), a)))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(cx - r2, cy - r2, r2 * 2, r2 * 2))

        # JARVIS text in center
        p.setPen(QPen(qcol(Theme.ACCENT, min(255, int(self._halo * 2))), 1))
        p.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        p.drawText(QRectF(cx - 80, cy - 14, 160, 28),
                   Qt.AlignmentFlag.AlignCenter, "J.A.R.V.I.S")

        # Particles
        for pt in self._particles:
            a = max(0, min(255, int(pt[4] * 255)))
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QBrush(qcol(Theme.ACCENT, a)))
            p.drawEllipse(QPointF(pt[0], pt[1]), 2.5, 2.5)

        # Status text
        sy = cy + fw * 0.40
        if self.muted:
            txt, col = "MUTED", qcol(Theme.RED)
        elif self.speaking:
            txt, col = "SPEAKING", qcol(Theme.ORANGE)
        elif self.state == "THINKING":
            sym = "X" if self._blink else "O"
            txt, col = f"{sym} THINKING", qcol(Theme.GOLD)
        elif self.state == "PROCESSING":
            sym = ">" if self._blink else ">>"
            txt, col = f"{sym} PROCESSING", qcol(Theme.GOLD)
        elif self.state == "LISTENING":
            sym = "*" if self._blink else "o"
            txt, col = f"{sym} LISTENING", qcol(Theme.GREEN)
        else:
            sym = "*" if self._blink else "o"
            txt, col = f"{sym} {self.state}", qcol(Theme.ACCENT)

        p.setPen(QPen(col, 1))
        p.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        p.drawText(QRectF(0, sy, W, 26), Qt.AlignmentFlag.AlignCenter, txt)

        # Waveform
        wy = sy + 30
        N, bw = 36, 8
        wx0 = (W - N * bw) / 2
        for i in range(N):
            if self.muted:
                hgt, cl = 2, qcol(Theme.RED)
            elif self.speaking:
                hgt = random.randint(3, 20)
                cl = qcol(Theme.ACCENT) if hgt > 12 else qcol(Theme.ACCENT_DIM)
            else:
                hgt = int(3 + 2 * math.sin(self._tick * 0.09 + i * 0.6))
                cl = qcol(Theme.BORDER_HI)
            p.fillRect(QRectF(wx0 + i * bw, wy + 20 - hgt, bw - 1, hgt), cl)


# ═══════════════════════════════════════════════════════════════
# METRIC CARD
# ═══════════════════════════════════════════════════════════════
class MetricCard(QFrame):
    def __init__(self, label: str, color: str = Theme.ACCENT, parent=None):
        super().__init__(parent)
        self._label = label
        self._color = color
        self._value = 0.0
        self._text = "--"
        self.setStyleSheet(METRIC_BAR_STYLE)
        self.setFixedHeight(44)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 6, 10, 6)
        layout.setSpacing(8)

        # Icon/Label
        self.label_w = QLabel(label)
        self.label_w.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.label_w.setStyleSheet(f"color: {Theme.TEXT_DIM}; background: transparent; border: none;")
        self.label_w.setFixedWidth(36)
        layout.addWidget(self.label_w)

        # Bar container
        self.bar_frame = QFrame()
        self.bar_frame.setStyleSheet(f"""
            QFrame {{
                background: {Theme.BAR_BG};
                border: none;
                border-radius: 3px;
            }}
        """)
        self.bar_frame.setFixedHeight(8)
        layout.addWidget(self.bar_frame, stretch=1)

        # Value
        self.value_w = QLabel("--")
        self.value_w.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        self.value_w.setStyleSheet(f"color: {Theme.WHITE}; background: transparent; border: none;")
        self.value_w.setFixedWidth(50)
        self.value_w.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(self.value_w)

    def set_value(self, pct: float, text: str):
        self._value = max(0.0, min(100.0, pct))
        self._text = text
        self.value_w.setText(text)
        if pct > 85:
            self.value_w.setStyleSheet(f"color: {Theme.RED}; background: transparent; border: none;")
        elif pct > 65:
            self.value_w.setStyleSheet(f"color: {Theme.ORANGE}; background: transparent; border: none;")
        else:
            self.value_w.setStyleSheet(f"color: {self._color}; background: transparent; border: none;")

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        bar_rect = self.bar_frame.geometry()
        bar_w = bar_rect.width()
        bar_h = bar_rect.height()
        bar_x = bar_rect.x()
        bar_y = bar_rect.y()

        # Background
        p.setBrush(QBrush(qcol(Theme.BAR_BG)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 3, 3)

        # Fill
        fill_w = int(bar_w * self._value / 100)
        if fill_w > 0:
            if self._value > 85:
                col = qcol(Theme.RED)
            elif self._value > 65:
                col = qcol(Theme.ORANGE)
            else:
                col = qcol(self._color)
            p.setBrush(QBrush(col))
            p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 3, 3)


# ═══════════════════════════════════════════════════════════════
# LOG WIDGET
# ═══════════════════════════════════════════════════════════════
class LogWidget(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setStyleSheet(LOG_STYLE)
        self._queue = []
        self._typing = False
        self._text = ""
        self._pos = 0
        self._tag = "sys"
        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)

    def append_log(self, text: str):
        self._queue.append(text)
        if not self._typing:
            self._next()

    def _next(self):
        if not self._queue:
            self._typing = False
            return
        self._typing = True
        self._text = self._queue.pop(0)
        self._pos = 0
        tl = self._text.lower()
        if tl.startswith("you:"):
            self._tag = "you"
        elif tl.startswith("jarvis:") or tl.startswith("ai:"):
            self._tag = "ai"
        elif "err" in tl:
            self._tag = "err"
        else:
            self._tag = "sys"
        self._tmr.start(6)

    def _step(self):
        if self._pos < len(self._text):
            ch = self._text[self._pos]
            cur = self.textCursor()
            fmt = cur.charFormat()
            col = {
                "you": qcol(Theme.WHITE),
                "ai": qcol(Theme.ACCENT),
                "err": qcol(Theme.RED),
                "sys": qcol(Theme.GOLD),
            }.get(self._tag, qcol(Theme.TEXT))
            fmt.setForeground(QBrush(col))
            cur.movePosition(cur.MoveOperation.End)
            cur.insertText(ch, fmt)
            self.setTextCursor(cur)
            self.ensureCursorVisible()
            self._pos += 1
        else:
            self._tmr.stop()
            cur = self.textCursor()
            cur.movePosition(cur.MoveOperation.End)
            cur.insertText("\n")
            self.setTextCursor(cur)
            self.ensureCursorVisible()
            QTimer.singleShot(20, self._next)


# ═══════════════════════════════════════════════════════════════
# FILE DROP ZONE
# ═══════════════════════════════════════════════════════════════
class FileDropZone(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(72)
        self._current_file = None
        self._hovering = False
        self._drag_over = False
        self._dash_offset = 0.0
        self._anim_tmr = QTimer(self)
        self._anim_tmr.timeout.connect(self._animate)
        self._anim_tmr.start(40)

    def _animate(self):
        self._dash_offset = (self._dash_offset + 0.8) % 20
        self.update()

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()
            self._drag_over = True
            self.update()

    def dragLeaveEvent(self, e):
        self._drag_over = False
        self.update()

    def dropEvent(self, e):
        self._drag_over = False
        urls = e.mimeData().urls()
        if urls:
            path = urls[0].toLocalFile()
            if Path(path).is_file():
                self._current_file = path
        self.update()

    def mousePressEvent(self, e):
        if e.button() == Qt.MouseButton.LeftButton:
            path, _ = QFileDialog.getOpenFileName(
                self, "Select a file", str(Path.home()), "All Files (*.*)"
            )
            if path:
                self._current_file = path
                self.update()

    def enterEvent(self, e):
        self._hovering = True
        self.update()

    def leaveEvent(self, e):
        self._hovering = False
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        pad = 4
        rect = QRectF(pad, pad, W - pad * 2, H - pad * 2)

        bg_col = qcol("#001a24" if self._drag_over else ("#001218" if self._hovering else Theme.PANEL))
        p.setBrush(QBrush(bg_col))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(rect, 8, 8)

        if self._current_file:
            border_col = qcol(Theme.GREEN, 200)
        elif self._drag_over:
            border_col = qcol(Theme.ACCENT, 230)
        elif self._hovering:
            border_col = qcol(Theme.BORDER_HI, 200)
        else:
            border_col = qcol(Theme.BORDER, 160)

        pen = QPen(border_col, 1.5, Qt.PenStyle.DashLine)
        pen.setDashOffset(self._dash_offset)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(rect, 8, 8)

        cx, cy = W / 2, H / 2
        if self._current_file:
            path = Path(self._current_file)
            p.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            p.setPen(QPen(qcol(Theme.WHITE), 1))
            name = path.name if len(path.name) <= 32 else path.name[:29] + "..."
            p.drawText(QRectF(10, cy - 14, W - 20, 16),
                       Qt.AlignmentFlag.AlignCenter, name)
            p.setFont(QFont("Segoe UI", 8))
            p.setPen(QPen(qcol(Theme.TEXT_DIM), 1))
            p.drawText(QRectF(10, cy + 4, W - 20, 14),
                       Qt.AlignmentFlag.AlignCenter, path.suffix.upper())
        else:
            col = qcol(Theme.ACCENT_DIM if not self._hovering else Theme.ACCENT)
            p.setPen(QPen(col, 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawLine(QPointF(cx, cy - 12), QPointF(cx, cy + 2))
            p.drawLine(QPointF(cx - 7, cy - 5), QPointF(cx, cy - 12))
            p.drawLine(QPointF(cx + 7, cy - 5), QPointF(cx, cy - 12))
            p.drawLine(QPointF(cx - 12, cy + 2), QPointF(cx + 12, cy + 2))
            p.setFont(QFont("Segoe UI", 8))
            p.setPen(QPen(qcol(Theme.ACCENT_DIM if not self._hovering else Theme.TEXT), 1))
            p.drawText(QRectF(0, cy + 6, W, 16), Qt.AlignmentFlag.AlignCenter,
                       "Drop file or click to browse")


# ═══════════════════════════════════════════════════════════════
# MAIN WINDOW - Clean Arc Core Layout
# ═══════════════════════════════════════════════════════════════
class JarvisMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. - ARC CORE")
        self.setMinimumSize(960, 680)
        self.resize(1200, 780)
        self.setStyleSheet(f"background: {Theme.BG};")

        init_tts()

        try:
            from jarvis_ultimate import CommandEngine
            self.engine = CommandEngine()
            self.has_engine = True
        except:
            self.engine = None
            self.has_engine = False

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        # ─── LEFT SIDEBAR ───────────────────────────────────
        left = QWidget()
        left.setFixedWidth(180)
        left.setStyleSheet(PANEL_STYLE)
        left_lay = QVBoxLayout(left)
        left_lay.setContentsMargins(10, 12, 10, 12)
        left_lay.setSpacing(8)

        # System title
        sys_title = QLabel("SYSTEMS")
        sys_title.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        sys_title.setStyleSheet(SECTION_TITLE_STYLE)
        sys_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_lay.addWidget(sys_title)

        sep = QFrame()
        sep.setStyleSheet(SEPARATOR_STYLE)
        left_lay.addWidget(sep)

        # Metric cards
        self.cpu_card = MetricCard("CPU", Theme.ACCENT)
        self.mem_card = MetricCard("MEM", Theme.GREEN)
        self.net_card = MetricCard("NET", Theme.GOLD)
        self.gpu_card = MetricCard("GPU", Theme.ORANGE)
        self.tmp_card = MetricCard("TMP", Theme.RED)

        left_lay.addWidget(self.cpu_card)
        left_lay.addWidget(self.mem_card)
        left_lay.addWidget(self.net_card)
        left_lay.addWidget(self.gpu_card)
        left_lay.addWidget(self.tmp_card)

        left_lay.addStretch(1)

        sep2 = QFrame()
        sep2.setStyleSheet(SEPARATOR_STYLE)
        left_lay.addWidget(sep2)

        # Status
        self.status_label = QLabel("ALL SYSTEMS ONLINE")
        self.status_label.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        self.status_label.setStyleSheet(f"color: {Theme.GREEN}; background: transparent; border: none;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_lay.addWidget(self.status_label)

        # Time
        self.time_label = QLabel(time.strftime("%H:%M:%S"))
        self.time_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.time_label.setStyleSheet(f"color: {Theme.ACCENT}; background: transparent; border: none;")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_lay.addWidget(self.time_label)

        # Date
        self.date_label = QLabel(time.strftime("%b %d"))
        self.date_label.setFont(QFont("Segoe UI", 9))
        self.date_label.setStyleSheet(f"color: {Theme.TEXT_DIM}; background: transparent; border: none;")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        left_lay.addWidget(self.date_label)

        root.addWidget(left)

        # ─── CENTER - Arc Reactor ───────────────────────────
        center = QWidget()
        center.setStyleSheet(f"""
            QWidget {{
                background: transparent;
                border: none;
            }}
        """)
        center_lay = QVBoxLayout(center)
        center_lay.setContentsMargins(0, 0, 0, 0)

        self.hud = HudCanvas()
        center_lay.addWidget(self.hud)

        root.addWidget(center, stretch=1)

        # ─── RIGHT PANEL ────────────────────────────────────
        right = QWidget()
        right.setFixedWidth(340)
        right.setStyleSheet(PANEL_STYLE)
        right_lay = QVBoxLayout(right)
        right_lay.setContentsMargins(10, 12, 10, 12)
        right_lay.setSpacing(8)

        # Header
        header = QLabel("J.A.R.V.I.S. CONTROL")
        header.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        header.setStyleSheet(SECTION_TITLE_STYLE)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_lay.addWidget(header)

        sep3 = QFrame()
        sep3.setStyleSheet(SEPARATOR_STYLE)
        right_lay.addWidget(sep3)

        # Log
        self.log = LogWidget()
        right_lay.addWidget(self.log, stretch=1)

        # File drop
        self.file_drop = FileDropZone()
        right_lay.addWidget(self.file_drop)

        sep4 = QFrame()
        sep4.setStyleSheet(SEPARATOR_STYLE)
        right_lay.addWidget(sep4)

        # Input row
        input_lay = QHBoxLayout()
        input_lay.setSpacing(6)

        self.input_entry = QLineEdit()
        self.input_entry.setPlaceholderText("Enter command...")
        self.input_entry.setStyleSheet(INPUT_STYLE)
        self.input_entry.returnPressed.connect(self._on_submit)
        input_lay.addWidget(self.input_entry, stretch=1)

        self.send_btn = QPushButton("SEND")
        self.send_btn.setStyleSheet(BTN_PRIMARY_STYLE)
        self.send_btn.setFixedHeight(36)
        self.send_btn.clicked.connect(self._on_submit)
        input_lay.addWidget(self.send_btn)

        right_lay.addLayout(input_lay)

        # Control buttons row 1
        ctrl_lay1 = QHBoxLayout()
        ctrl_lay1.setSpacing(6)

        self.voice_btn = QPushButton("VOICE")
        self.voice_btn.setStyleSheet(BTN_GREEN_STYLE)
        self.voice_btn.setFixedHeight(30)
        ctrl_lay1.addWidget(self.voice_btn)

        self.mute_btn = QPushButton("MUTE")
        self.mute_btn.setStyleSheet(BTN_RED_STYLE)
        self.mute_btn.setFixedHeight(30)
        self.mute_btn.clicked.connect(self._toggle_mute)
        ctrl_lay1.addWidget(self.mute_btn)

        right_lay.addLayout(ctrl_lay1)

        # Control buttons row 2
        ctrl_lay2 = QHBoxLayout()
        ctrl_lay2.setSpacing(6)

        self.config_btn = QPushButton("CONFIG")
        self.config_btn.setStyleSheet(BTN_ORANGE_STYLE)
        self.config_btn.setFixedHeight(30)
        ctrl_lay2.addWidget(self.config_btn)

        self.help_btn = QPushButton("HELP")
        self.help_btn.setStyleSheet(BTN_PRIMARY_STYLE)
        self.help_btn.setFixedHeight(30)
        ctrl_lay2.addWidget(self.help_btn)

        right_lay.addLayout(ctrl_lay2)

        root.addWidget(right)

        # ─── TIMERS ─────────────────────────────────────────
        self._metrics_tmr = QTimer(self)
        self._metrics_tmr.timeout.connect(self._update_metrics)
        self._metrics_tmr.start(2000)

        self._clock_tmr = QTimer(self)
        self._clock_tmr.timeout.connect(self._update_clock)
        self._clock_tmr.start(1000)

        # Initial logs
        self.log.append_log("SYS: J.A.R.V.I.S. Arc Core initialized")
        self.log.append_log("SYS: All systems operational, sir")

    def _update_metrics(self):
        m = _metrics.snapshot()
        self.cpu_card.set_value(m["cpu"], f"{m['cpu']:.1f}%")
        self.mem_card.set_value(m["mem"], f"{m['mem']:.1f}%")
        self.net_card.set_value(min(100, m["net"] * 10), f"{m['net']:.1f} MB/s")
        self.gpu_card.set_value(0, "--")
        self.tmp_card.set_value(0, "--")

    def _update_clock(self):
        self.time_label.setText(time.strftime("%H:%M:%S"))
        self.date_label.setText(time.strftime("%b %d"))

    def _toggle_mute(self):
        self.hud.muted = not self.hud.muted
        state = "MUTED" if self.hud.muted else "ACTIVE"
        self.log.append_log(f"SYS: Microphone {state}")

    def _on_submit(self):
        text = self.input_entry.text().strip()
        if not text:
            return
        self.input_entry.clear()
        self.log.append_log(f"You: {text}")
        self.hud.state = "THINKING"
        QTimer.singleShot(1200, lambda: self._process_command(text))

    def _process_command(self, text):
        self.hud.state = "PROCESSING"

        if self.has_engine and self.engine:
            try:
                result = self.engine.process(text, speak_callback=speak)
                if result == "__EXIT__":
                    self.log.append_log("J.A.R.V.I.S.: Shutting down. Goodbye sir.")
                    QTimer.singleShot(1000, self.close)
                    return
                if result is None:
                    result = "I'm not sure I understand, sir. Type 'help' for commands."
                response = result
            except Exception as e:
                response = f"Error: {str(e)}"
        else:
            tl = text.lower()
            if "hello" in tl or "hi" in tl:
                response = "Hello sir. How may I assist you today?"
            elif "time" in tl:
                response = f"The current time is {time.strftime('%H:%M:%S')}"
            elif "date" in tl:
                response = f"Today's date is {time.strftime('%B %d, %Y')}"
            elif "help" in tl:
                response = "Available: time, date, help, hello, status, exit"
            elif "status" in tl:
                m = _metrics.snapshot()
                response = f"CPU: {m['cpu']:.1f}%, RAM: {m['mem']:.1f}%, Net: {m['net']:.1f} MB/s"
            elif "exit" in tl:
                response = "Shutting down. Goodbye sir."
                QTimer.singleShot(1000, self.close)
            else:
                response = f"I understand you said: {text}"

        self.log.append_log(f"J.A.R.V.I.S.: {response}")
        self.hud.speaking = True
        speak(response, on_done=self._stop_speaking)

    def _stop_speaking(self):
        self.hud.speaking = False
        self.hud.state = "LISTENING"


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    if not HAS_PYQT6:
        print("PyQt6 not installed. Run: pip install PyQt6")
        return

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 9))

    window = JarvisMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
