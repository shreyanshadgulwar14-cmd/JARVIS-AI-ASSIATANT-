"""
J.A.R.V.I.S. ULTIMATE GUI v5.0 - Iron Man Mark LXXXV Interface
Arc Reactor Animation | HUD Panels | Particle Effects | Glassmorphism
Voice Visualization | System Metrics | Typewriter Log | Dark Theme
"""

import math, os, sys, time, json, random, threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from PyQt6.QtCore import (
        QEasingCurve, QRectF, QSize, Qt, QTimer, QPointF, pyqtSignal,
        QPropertyAnimation, QParallelAnimationGroup, QSequentialAnimationGroup,
    )
    from PyQt6.QtGui import (
        QBrush, QColor, QFont, QIcon, QLinearGradient, QPainter, QPen, QPixmap,
        QRadialGradient, QConicalGradient, QPainterPath, QFontMetrics,
        QShortcut, QKeySequence,
    )
    from PyQt6.QtWidgets import (
        QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit,
        QMainWindow, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
        QVBoxLayout, QWidget, QProgressBar, QFileDialog, QComboBox,
        QSplashScreen, QGraphicsDropShadowEffect, QStackedWidget,
    )
    from PyQt6.QtCore import QMetaObject
    HAS_PYQT6 = True
except ImportError:
    HAS_PYQT6 = False
    print("PyQt6 not installed. Run: pip install PyQt6")
    sys.exit(1)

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

try:
    import speech_recognition as sr
    HAS_SPEECH = True
except:
    HAS_SPEECH = False

# Mark XL Voice System
try:
    from jarvis_mark_xl_voice import MarkXLVoice, StreamingTTS, OfflineTTS, HAS_EDGE_TTS
    HAS_MARK_XL = True
except:
    HAS_MARK_XL = False

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

_tts_lock = threading.Lock()
_main_thread_callbacks = []

# ═══════════════════════════════════════════════════════════════
# TTS ENGINE - FIXED FOR CONTINUOUS SPEAKING
# ═══════════════════════════════════════════════════════════════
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
                    # CRITICAL: Dispatch callback to main thread via QTimer
                    QTimer.singleShot(0, on_done)
                except Exception:
                    pass
    thread = threading.Thread(target=_speak_thread, daemon=True)
    thread.start()

# ═══════════════════════════════════════════════════════════════
# COLOR THEME - Iron Man Mark LXXXV
# ═══════════════════════════════════════════════════════════════
class C:
    BG        = "#00060a"
    BG_DARK   = "#000305"
    PANEL     = "#010d14"
    PANEL2    = "#010f18"
    PANEL_GLASS = "#0a1a24"
    BORDER    = "#0d3347"
    BORDER_B  = "#1a5c7a"
    BORDER_A  = "#0f4060"
    PRI       = "#00d4ff"
    PRI_DIM   = "#007a99"
    PRI_GHO   = "#001f2e"
    PRI_BRIGHT = "#40e8ff"
    ACC       = "#ff6b00"
    ACC2      = "#ffcc00"
    ACC_GLOW  = "#ff8c33"
    GREEN     = "#00ff88"
    GREEN_D   = "#00aa55"
    GREEN_GLOW = "#33ffaa"
    RED       = "#ff3355"
    RED_GLOW  = "#ff5577"
    MUTED_C   = "#ff3366"
    CYAN      = "#00ffff"
    TEXT      = "#8ffcff"
    TEXT_DIM  = "#3a8a9a"
    TEXT_MED  = "#5ab8cc"
    WHITE     = "#d8f8ff"
    DARK      = "#000d14"
    BAR_BG    = "#011520"
    ARC_CORE  = "#00aaff"
    ARC_MID   = "#0066cc"
    ARC_OUTER = "#003366"
    PARTICLE1 = "#00d4ff"
    PARTICLE2 = "#ff6b00"
    PARTICLE3 = "#00ff88"


def qcol(h: str, a: int = 255) -> QColor:
    c = QColor(h)
    c.setAlpha(a)
    return c


def build_jarvis_logo_pixmap(size: int = 256) -> QPixmap:
    """Create a compact Jarvis logo for the app icon and desktop watermark."""
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)

    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.TextAntialiasing)

    cx = cy = size / 2
    outer = size * 0.45
    inner = size * 0.31

    glow = QRadialGradient(cx, cy, outer)
    glow.setColorAt(0.0, qcol(C.PRI_BRIGHT, 220))
    glow.setColorAt(0.45, qcol(C.PRI, 120))
    glow.setColorAt(0.75, qcol(C.ACC, 60))
    glow.setColorAt(1.0, qcol(C.BG, 0))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QBrush(glow))
    p.drawEllipse(QRectF(cx - outer, cy - outer, outer * 2, outer * 2))

    # Arc ring
    p.setBrush(Qt.BrushStyle.NoBrush)
    p.setPen(QPen(qcol(C.PRI_BRIGHT, 220), max(2.0, size * 0.028)))
    p.drawEllipse(QRectF(cx - inner, cy - inner, inner * 2, inner * 2))

    # Reactor core
    core = QRadialGradient(cx, cy, size * 0.12)
    core.setColorAt(0.0, qcol("#ffffff", 255))
    core.setColorAt(0.35, qcol(C.PRI_BRIGHT, 255))
    core.setColorAt(1.0, qcol(C.PRI, 0))
    p.setBrush(QBrush(core))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QRectF(cx - size * 0.11, cy - size * 0.11, size * 0.22, size * 0.22))

    # Stylized JARVIS mark
    p.setPen(QPen(qcol(C.ACC2, 240), max(1.0, size * 0.01)))
    font = QFont("Consolas", max(14, int(size * 0.10)), QFont.Weight.Bold)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 2)
    p.setFont(font)
    p.drawText(QRectF(0, size * 0.62, size, size * 0.18), Qt.AlignmentFlag.AlignCenter, "JARVIS")
    p.end()
    return pix


# ═══════════════════════════════════════════════════════════════
# SYSTEM METRICS
# ═══════════════════════════════════════════════════════════════
class SysMetrics:
    def __init__(self):
        self.cpu = 0.0
        self.mem = 0.0
        self.net = 0.0
        self.disk = 0.0
        self.battery = 0
        self.bat_plugged = False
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
        disk = psutil.disk_usage('/').percent if sys.platform != 'win32' else psutil.disk_usage('C:\\').percent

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

        bat = psutil.sensors_battery()
        bat_pct = bat.percent if bat else 0
        bat_plugged = bat.power_plugged if bat else False

        with self._lock:
            self.cpu = cpu
            self.mem = mem
            self.net = net
            self.disk = disk
            self.battery = bat_pct
            self.bat_plugged = bat_plugged

    def snapshot(self):
        with self._lock:
            return {"cpu": self.cpu, "mem": self.mem, "net": self.net,
                    "disk": self.disk, "battery": self.battery, "bat_plugged": self.bat_plugged}


_metrics = SysMetrics()


# ═══════════════════════════════════════════════════════════════
# ARC REACTOR CANVAS - Iron Man Mark LXXXV Style
# ═══════════════════════════════════════════════════════════════
class ArcReactorCanvas(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.setMinimumSize(320, 320)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        self.speaking = False
        self.thinking = False
        self.listening = False
        self.muted = False
        self.state = "ONLINE"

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
        self._outer_ring_angle = 0.0
        self._energy_level = 100.0
        self._breath = 0.0

        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(16)  # ~60fps

    def _step(self):
        self._tick += 1
        now = time.time()
        dt = now - self._last_t
        self._last_t = now
        self._breath = (self._breath + dt * 1.5) % (2 * math.pi)

        if self.speaking:
            self._tgt_scale = random.uniform(1.06, 1.16)
            self._tgt_halo = random.uniform(160, 210)
        elif self.thinking:
            self._tgt_scale = random.uniform(1.02, 1.08)
            self._tgt_halo = random.uniform(100, 140)
        elif self.listening:
            self._tgt_scale = random.uniform(1.001, 1.01)
            self._tgt_halo = random.uniform(70, 100)
        elif self.muted:
            self._tgt_scale = random.uniform(0.998, 1.002)
            self._tgt_halo = random.uniform(15, 28)
        else:
            self._tgt_scale = random.uniform(1.001, 1.008)
            self._tgt_halo = random.uniform(48, 68)

        sp = 0.38 if self.speaking else 0.15
        self._scale += (self._tgt_scale - self._scale) * sp
        self._halo += (self._tgt_halo - self._halo) * sp

        speeds = [1.5, -1.0, 2.2] if self.speaking else [0.6, -0.4, 1.0]
        for i, spd in enumerate(speeds):
            self._rings[i] = (self._rings[i] + spd) % 360

        self._scan = (self._scan + (3.5 if self.speaking else 1.5)) % 360
        self._scan2 = (self._scan2 + (-2.5 if self.speaking else -0.8)) % 360
        self._outer_ring_angle = (self._outer_ring_angle + (2.0 if self.speaking else 0.5)) % 360

        fw = min(self.width(), self.height())
        lim = fw * 0.74
        spd = 4.5 if self.speaking else 2.2
        self._pulses = [r + spd for r in self._pulses if r + spd < lim]
        if len(self._pulses) < 4 and random.random() < (0.08 if self.speaking else 0.03):
            self._pulses.append(0.0)

        if self.speaking and random.random() < 0.35:
            cx, cy = self.width() / 2, self.height() / 2
            ang = random.uniform(0, 2 * math.pi)
            r_s = fw * 0.28
            color = random.choice([C.PARTICLE1, C.PARTICLE2, C.PARTICLE3])
            self._particles.append([
                cx + math.cos(ang) * r_s, cy + math.sin(ang) * r_s,
                math.cos(ang) * random.uniform(1.0, 2.8),
                math.sin(ang) * random.uniform(1.0, 2.8) - 0.5, 1.0, color,
            ])
        self._particles = [
            [p[0] + p[2], p[1] + p[3], p[2] * 0.97, p[3] * 0.97, p[4] - 0.025, p[5]]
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
        p.fillRect(self.rect(), qcol(C.BG))

        W, H = self.width(), self.height()
        cx, cy = W / 2, H / 2
        fw = min(W, H)

        # Background grid dots
        p.setPen(QPen(qcol(C.PRI_GHO, 60), 1))
        for x in range(0, W, 50):
            for y in range(0, H, 50):
                p.drawPoint(x, y)

        # Background radial gradient
        bg_grad = QRadialGradient(cx, cy, fw * 0.6)
        bg_grad.setColorAt(0, qcol(C.PRI_GHO, 30))
        bg_grad.setColorAt(0.5, qcol(C.BG_DARK, 15))
        bg_grad.setColorAt(1, qcol(C.BG, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(bg_grad))
        p.drawEllipse(QRectF(cx - fw * 0.6, cy - fw * 0.6, fw * 1.2, fw * 1.2))

        r_face = fw * 0.31

        # Outer decorative ring
        outer_r = fw * 0.49
        p.setPen(QPen(qcol(C.BORDER_B, 100), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for deg in range(0, 360, 6):
            rad = math.radians(deg + self._outer_ring_angle)
            inner = outer_r - 8
            outer = outer_r
            p.drawLine(
                QPointF(cx + inner * math.cos(rad), cy - inner * math.sin(rad)),
                QPointF(cx + outer * math.cos(rad), cy - outer * math.sin(rad)),
            )

        # Halo glow
        for i in range(12):
            r = r_face * (1.9 - i * 0.07)
            frc = 1.0 - i / 12
            a = max(0, min(255, int(self._halo * 0.09 * frc)))
            col = qcol(C.MUTED_C if self.muted else C.PRI, a)
            p.setPen(QPen(col, 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - r, cy - r, r * 2, r * 2))

        # Pulse rings
        for pr in self._pulses:
            a = max(0, int(240 * (1.0 - pr / (fw * 0.74))))
            col = qcol(C.MUTED_C if self.muted else C.PRI, a)
            p.setPen(QPen(col, 1.8))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - pr, cy - pr, pr * 2, pr * 2))

        # Spinning arc rings
        ring_configs = [
            (0.48, 3, 120, 72),
            (0.40, 2.5, 80, 52),
            (0.32, 1.8, 58, 38),
            (0.25, 1, 40, 30),
        ]
        for idx, (r_frac, w_r, arc_l, gap) in enumerate(ring_configs):
            ring_r = fw * r_frac
            base = self._rings[idx % len(self._rings)]
            a_val = max(0, min(255, int(self._halo * (1.0 - idx * 0.15))))
            col = qcol(C.MUTED_C if self.muted else C.PRI, a_val)
            p.setPen(QPen(col, w_r))
            p.setBrush(Qt.BrushStyle.NoBrush)
            angle = base
            rect = QRectF(cx - ring_r, cy - ring_r, ring_r * 2, ring_r * 2)
            while angle < base + 360:
                p.drawArc(rect, int(angle * 16), int(arc_l * 16))
                angle += arc_l + gap

        # Scanners
        sr = fw * 0.50
        sa = min(255, int(self._halo * 1.6))
        ex = 80 if self.speaking else 48
        p.setPen(QPen(qcol(C.MUTED_C if self.muted else C.PRI, sa), 2.8))
        p.setBrush(Qt.BrushStyle.NoBrush)
        srect = QRectF(cx - sr, cy - sr, sr * 2, sr * 2)
        p.drawArc(srect, int(self._scan * 16), int(ex * 16))
        p.setPen(QPen(qcol(C.ACC, sa // 2), 1.8))
        p.drawArc(srect, int(self._scan2 * 16), int(ex * 16))

        # Tick marks
        t_out, t_in = fw * 0.497, fw * 0.474
        p.setPen(QPen(qcol(C.PRI, 150), 1))
        for deg in range(0, 360, 10):
            rad = math.radians(deg)
            inn = t_in if deg % 30 == 0 else t_in + 6
            p.drawLine(
                QPointF(cx + t_out * math.cos(rad), cy - t_out * math.sin(rad)),
                QPointF(cx + inn * math.cos(rad), cy - inn * math.sin(rad)),
            )

        # Crosshair
        ch_r, gap_h = fw * 0.51, fw * 0.16
        p.setPen(QPen(qcol(C.PRI, int(self._halo * 0.5)), 1))
        p.drawLine(QPointF(cx - ch_r, cy), QPointF(cx - gap_h, cy))
        p.drawLine(QPointF(cx + gap_h, cy), QPointF(cx + ch_r, cy))
        p.drawLine(QPointF(cx, cy - ch_r), QPointF(cx, cy - gap_h))
        p.drawLine(QPointF(cx, cy + gap_h), QPointF(cx, cy + ch_r))

        # Corner brackets
        bl = 28
        bc = qcol(C.PRI, 220)
        hl, hr = cx - fw // 2, cx + fw // 2
        ht, hb = cy - fw // 2, cy + fw // 2
        p.setPen(QPen(bc, 2.5))
        for bx, by, dx, dy in [(hl, ht, 1, 1), (hr, ht, -1, 1), (hl, hb, 1, -1), (hr, hb, -1, -1)]:
            p.drawLine(QPointF(bx, by), QPointF(bx + dx * bl, by))
            p.drawLine(QPointF(bx, by), QPointF(bx, by + dy * bl))

        # Arc Reactor Core - multi-layered orb
        orb_r = int(fw * 0.27 * self._scale)

        # Core glow layers
        for i in range(10, 0, -1):
            r2 = int(orb_r * i / 10)
            frc = i / 10
            a = max(0, min(255, int(self._halo * 1.2 * frc)))
            if self.muted:
                r_val = int(200 * frc)
                col = QColor(r_val, 0, 50, a)
            else:
                r_val = int(0 * frc)
                g_val = int(80 * frc)
                b_val = int(150 * frc)
                col = QColor(r_val, g_val, b_val, a)
            p.setBrush(QBrush(col))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QRectF(cx - r2, cy - r2, r2 * 2, r2 * 2))

        # Core bright center
        core_r = int(orb_r * 0.35)
        breath_mod = 1.0 + 0.08 * math.sin(self._breath)
        core_r = int(core_r * breath_mod)
        core_grad = QRadialGradient(cx, cy, core_r)
        core_color = qcol(C.PRI_BRIGHT) if not self.muted else qcol(C.RED)
        core_grad.setColorAt(0, qcol("#ffffff" if not self.muted else "#ff6666", 240))
        core_grad.setColorAt(0.3, core_color)
        core_grad.setColorAt(1, qcol(C.PRI, 0) if not self.muted else qcol(C.RED, 0))
        p.setBrush(QBrush(core_grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(cx - core_r, cy - core_r, core_r * 2, core_r * 2))

        # JARVIS text in center
        p.setPen(QPen(qcol(C.PRI, min(255, int(self._halo * 2.2))), 1))
        p.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        p.drawText(QRectF(cx - 90, cy - 16, 180, 32),
                   Qt.AlignmentFlag.AlignCenter, "J.A.R.V.I.S")

        # Particles
        for pt in self._particles:
            a = max(0, min(255, int(pt[4] * 260)))
            p.setPen(Qt.PenStyle.NoPen)
            color = pt[5] if len(pt) > 5 else C.PARTICLE1
            p.setBrush(QBrush(qcol(color, a)))
            p.drawEllipse(QPointF(pt[0], pt[1]), 3.0, 3.0)

        # Status text
        sy = cy + fw * 0.40
        if self.muted:
            txt, col = "MUTED", qcol(C.MUTED_C)
        elif self.speaking:
            txt, col = "SPEAKING", qcol(C.ACC)
        elif self.thinking:
            sym = "X" if self._blink else "O"
            txt, col = f"{sym} THINKING", qcol(C.ACC2)
        elif self.listening:
            sym = "*" if self._blink else "o"
            txt, col = f"{sym} LISTENING", qcol(C.GREEN)
        else:
            sym = "*" if self._blink else "o"
            txt, col = f"{sym} {self.state}", qcol(C.PRI)

        p.setPen(QPen(col, 1))
        p.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        p.drawText(QRectF(0, sy, W, 26), Qt.AlignmentFlag.AlignCenter, txt)

        # Waveform visualization
        wy = sy + 34
        N, bw = 42, 7
        wx0 = (W - N * bw) / 2
        for i in range(N):
            if self.muted:
                hgt, cl = 2, qcol(C.MUTED_C)
            elif self.speaking:
                hgt = random.randint(3, 24)
                cl = qcol(C.PRI) if hgt > 14 else qcol(C.PRI_DIM)
            elif self.listening:
                hgt = int(3 + 4 * math.sin(self._tick * 0.12 + i * 0.5))
                cl = qcol(C.GREEN_D)
            else:
                hgt = int(3 + 2 * math.sin(self._tick * 0.09 + i * 0.6))
                cl = qcol(C.BORDER_B)
        p.fillRect(QRectF(wx0 + i * bw, wy + 22 - hgt, bw - 1, hgt), cl)


class DesktopBackdrop(QWidget):
    """Background surface for the floating virtual desktop."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._tick = 0
        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(33)

    def _step(self):
        self._tick += 1
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()

        # Deep glass background
        grad = QLinearGradient(0, 0, W, H)
        grad.setColorAt(0.0, qcol("#00070d"))
        grad.setColorAt(0.5, qcol("#000d14"))
        grad.setColorAt(1.0, qcol("#00131d"))
        p.fillRect(self.rect(), QBrush(grad))

        # Grid and glow accents
        p.setPen(QPen(qcol(C.PRI_GHO, 55), 1))
        for x in range(0, W, 52):
            p.drawLine(x, 0, x, H)
        for y in range(0, H, 52):
            p.drawLine(0, y, W, y)

        glow = QRadialGradient(W * 0.25, H * 0.25, min(W, H) * 0.8)
        glow.setColorAt(0.0, qcol(C.PRI, 70))
        glow.setColorAt(0.4, qcol(C.ACC, 25))
        glow.setColorAt(1.0, qcol(C.BG, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(glow))
        p.drawEllipse(QRectF(W * 0.05, H * 0.02, W * 0.9, H * 0.9))

        # Watermark logo
        logo = build_jarvis_logo_pixmap(min(W, H) // 3)
        logo_x = W - logo.width() - 40
        logo_y = H - logo.height() - 40
        p.setOpacity(0.14)
        p.drawPixmap(int(logo_x), int(logo_y), logo)
        p.setOpacity(1.0)

        # Title watermark
        p.setPen(QPen(qcol(C.PRI_BRIGHT, 90), 1))
        p.setFont(QFont("Consolas", 42, QFont.Weight.Bold))
        p.drawText(QRectF(30, 26, W - 60, 60), Qt.AlignmentFlag.AlignLeft, "J.A.R.V.I.S. DESKTOP")
        p.setFont(QFont("Consolas", 12))
        p.setPen(QPen(qcol(C.TEXT_DIM, 140), 1))
        p.drawText(QRectF(32, 70, W - 60, 28), Qt.AlignmentFlag.AlignLeft,
                   "Floating virtual operating system shell")
        p.end()


class FloatingDesktopWindow(QMainWindow):
    """Floating virtual desktop mode with quick-launch cards and assistant controls."""
    def __init__(self, engine, parent=None):
        super().__init__(parent)
        self.engine = engine
        self._drag_pos = None
        self.setWindowTitle("J.A.R.V.I.S. Virtual Desktop")
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
        self.setMinimumSize(1100, 700)
        self.resize(1400, 860)
        self.setWindowIcon(QIcon(build_jarvis_logo_pixmap(128)))

        if parent is not None:
            geo = parent.geometry()
            self.setGeometry(geo.x() + 24, geo.y() + 24, max(980, geo.width() - 48), max(640, geo.height() - 48))

        root = QWidget()
        self.setCentralWidget(root)
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(10, 10, 10, 10)
        root_layout.setSpacing(8)

        # Header bar
        header = QFrame()
        header.setObjectName("desktopHeader")
        header.setFixedHeight(62)
        header.setStyleSheet("""
            QFrame#desktopHeader {
                background: rgba(0, 8, 12, 210);
                border: 1px solid rgba(0, 212, 255, 60);
                border-radius: 14px;
            }
        """)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(14, 8, 14, 8)
        header_layout.setSpacing(10)

        logo = QLabel()
        logo.setPixmap(build_jarvis_logo_pixmap(64))
        logo.setFixedSize(64, 64)
        header_layout.addWidget(logo)

        title_box = QVBoxLayout()
        title = QLabel("J.A.R.V.I.S. VIRTUAL DESKTOP")
        title.setFont(QFont("Consolas", 16, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {C.PRI_BRIGHT}; background: transparent;")
        subtitle = QLabel("Floating operating shell with quick launch, assistant, weather, timer, and file tools")
        subtitle.setFont(QFont("Consolas", 9))
        subtitle.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        title_box.addWidget(title)
        title_box.addWidget(subtitle)
        header_layout.addLayout(title_box, stretch=1)

        self.back_btn = JarvisButton("COCKPIT", C.ACC2)
        self.back_btn.clicked.connect(self.hide)
        header_layout.addWidget(self.back_btn)

        self.pin_btn = JarvisButton("PIN", C.GREEN)
        self.pin_btn.clicked.connect(self._toggle_pin)
        header_layout.addWidget(self.pin_btn)

        root_layout.addWidget(header)

        content = QHBoxLayout()
        content.setSpacing(10)

        # Left dock
        dock = QFrame()
        dock.setFixedWidth(250)
        dock.setStyleSheet("""
            QFrame {
                background: rgba(0, 10, 16, 200);
                border: 1px solid rgba(0, 212, 255, 50);
                border-radius: 14px;
            }
        """)
        dock_layout = QVBoxLayout(dock)
        dock_layout.setContentsMargins(12, 12, 12, 12)
        dock_layout.setSpacing(8)

        dock_title = QLabel("QUICK LAUNCH")
        dock_title.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        dock_title.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        dock_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dock_layout.addWidget(dock_title)

        self.quick_actions = [
            ("Assistant", self._run_assistant),
            ("Files", lambda: self._run_command("folder summary")),
            ("Weather", lambda: self._run_command("weather info")),
            ("Timer", lambda: self._run_command("set timer 10 min focus")),
            ("Alarm", lambda: self._run_command("set alarm 7:30 am wake up")),
            ("YouTube", lambda: self._run_command("youtube")),
            ("Browser", lambda: self._run_command("open browser")),
            ("Settings", self._toggle_pin),
        ]
        for label, handler in self.quick_actions:
            btn = JarvisButton(label, C.PRI if label != "Settings" else C.ACC)
            btn.setMinimumHeight(34)
            btn.clicked.connect(handler)
            dock_layout.addWidget(btn)

        dock_layout.addStretch(1)

        status = QLabel("SYSTEM STATUS: ONLINE")
        status.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        status.setStyleSheet(f"color: {C.GREEN}; background: transparent;")
        status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dock_layout.addWidget(status)

        content.addWidget(dock)

        # Center stage
        stage = QFrame()
        stage.setStyleSheet("""
            QFrame {
                background: rgba(0, 8, 12, 175);
                border: 1px solid rgba(255, 107, 0, 45);
                border-radius: 18px;
            }
        """)
        stage_layout = QVBoxLayout(stage)
        stage_layout.setContentsMargins(14, 14, 14, 14)
        stage_layout.setSpacing(10)

        self.backdrop = DesktopBackdrop()
        self.backdrop.setMinimumHeight(320)
        self.backdrop.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        stage_layout.addWidget(self.backdrop, stretch=1)

        # Control strip
        strip = QHBoxLayout()
        strip.setSpacing(6)
        self.voice_btn = JarvisButton("VOICE", C.GREEN)
        self.voice_btn.clicked.connect(self._toggle_voice)
        strip.addWidget(self.voice_btn)

        self.speak_btn = JarvisButton("SPEAK", C.PRI)
        self.speak_btn.clicked.connect(self._toggle_speak)
        strip.addWidget(self.speak_btn)

        self.mute_btn = JarvisButton("MUTE", C.MUTED_C)
        self.mute_btn.clicked.connect(self._toggle_mute)
        strip.addWidget(self.mute_btn)

        self.home_btn = JarvisButton("HOME", C.ACC2)
        self.home_btn.clicked.connect(self.hide)
        strip.addWidget(self.home_btn)

        self.holo_btn = JarvisButton("3D HOLO", C.CYAN)
        self.holo_btn.clicked.connect(self._open_holographic_viewer)
        strip.addWidget(self.holo_btn)

        self.builder_btn = JarvisButton("3D BUILDER", C.GREEN)
        self.builder_btn.clicked.connect(self._open_3d_builder)
        strip.addWidget(self.builder_btn)

        self.ide_btn = JarvisButton("AI IDE", C.ACC)
        self.ide_btn.clicked.connect(self._open_ai_ide)
        strip.addWidget(self.ide_btn)

        stage_layout.addLayout(strip)
        content.addWidget(stage, stretch=1)

        # Right status panel
        info = QFrame()
        info.setFixedWidth(300)
        info.setStyleSheet("""
            QFrame {
                background: rgba(0, 10, 16, 200);
                border: 1px solid rgba(0, 212, 255, 50);
                border-radius: 14px;
            }
        """)
        info_layout = QVBoxLayout(info)
        info_layout.setContentsMargins(12, 12, 12, 12)
        info_layout.setSpacing(8)

        info_title = QLabel("DESKTOP STATUS")
        info_title.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        info_title.setStyleSheet(f"color: {C.PRI_BRIGHT}; background: transparent;")
        info_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(info_title)

        self.clock_label = QLabel(time.strftime("%I:%M %p"))
        self.clock_label.setFont(QFont("Consolas", 24, QFont.Weight.Bold))
        self.clock_label.setStyleSheet(f"color: {C.ACC2}; background: transparent;")
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(self.clock_label)

        self.date_label = QLabel(time.strftime("%A, %B %d, %Y"))
        self.date_label.setFont(QFont("Consolas", 10))
        self.date_label.setStyleSheet(f"color: {C.TEXT}; background: transparent;")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_layout.addWidget(self.date_label)

        self.reactor = ArcReactorCanvas()
        self.reactor.setMinimumHeight(280)
        info_layout.addWidget(self.reactor, stretch=1)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFont(QFont("Consolas", 9))
        self.log.setStyleSheet("""
            QTextEdit {
                background: rgba(0, 5, 8, 190);
                color: #8ffcff;
                border: 1px solid rgba(0, 212, 255, 35);
                border-radius: 10px;
                padding: 8px;
            }
        """)
        info_layout.addWidget(self.log, stretch=1)

        self.input_entry = QLineEdit()
        self.input_entry.setPlaceholderText("Type a command...")
        self.input_entry.setFont(QFont("Consolas", 10))
        self.input_entry.returnPressed.connect(self._submit)
        info_layout.addWidget(self.input_entry)

        send_row = QHBoxLayout()
        self.send_btn = JarvisButton("SEND", C.ACC)
        self.send_btn.clicked.connect(self._submit)
        send_row.addWidget(self.send_btn)
        self.help_btn = JarvisButton("HELP", C.ACC2)
        self.help_btn.clicked.connect(self._help)
        send_row.addWidget(self.help_btn)
        info_layout.addLayout(send_row)

        content.addWidget(info)
        root_layout.addLayout(content, stretch=1)

        self._clock_tmr = QTimer(self)
        self._clock_tmr.timeout.connect(self._update_clock)
        self._clock_tmr.start(1000)
        self._state_tmr = QTimer(self)
        self._state_tmr.timeout.connect(self._sync_state)
        self._state_tmr.start(500)

        self.log.append("J.A.R.V.I.S.: Virtual desktop ready, sir.")
        self.log.append("SYS: Use the quick launch dock or type a command.")

    def _toggle_pin(self):
        flags = self.windowFlags()
        pinned = bool(flags & Qt.WindowType.WindowStaysOnTopHint)
        if pinned:
            self.setWindowFlags(flags & ~Qt.WindowType.WindowStaysOnTopHint)
            self.pin_btn.setText("UNPIN")
            self.log.append("SYS: Desktop unpinned.")
        else:
            self.setWindowFlags(flags | Qt.WindowType.WindowStaysOnTopHint)
            self.pin_btn.setText("PIN")
            self.log.append("SYS: Desktop pinned on top.")
        self.show()

    def _update_clock(self):
        self.clock_label.setText(time.strftime("%I:%M %p"))
        self.date_label.setText(time.strftime("%A, %B %d, %Y"))

    def _sync_state(self):
        try:
            if hasattr(self.reactor, "speaking"):
                self.reactor.speaking = bool(getattr(self.engine, "config", {}).get("speak_enabled", False))
        except Exception:
            pass

    def _append_result(self, text):
        self.log.append(text)

    def _run_command(self, text):
        self.input_entry.setText(text)
        self._submit()

    def _run_assistant(self):
        self._run_command("help")

    def _toggle_voice(self):
        """Actually start voice recognition in the desktop window."""
        self._append_result("SYS: Listening... Speak now!")
        self.reactor.listening = True
        self.voice_btn.setText("LISTENING...")
        self.voice_btn.setEnabled(False)

        def _listen_thread():
            text = None
            try:
                if HAS_SPEECH:
                    recognizer = sr.Recognizer()
                    recognizer.energy_threshold = 1500
                    recognizer.dynamic_energy_threshold = True
                    recognizer.pause_threshold = 1.0
                    with sr.Microphone() as source:
                        recognizer.adjust_for_ambient_noise(source, duration=0.5)
                        audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
                        text = recognizer.recognize_google(audio)
            except Exception:
                text = None
            QTimer.singleShot(0, lambda: self._on_voice_done(text or ""))

        threading.Thread(target=_listen_thread, daemon=True).start()

    def _on_voice_done(self, text):
        """Handle voice result in desktop window."""
        self.reactor.listening = False
        self.voice_btn.setText("VOICE")
        self.voice_btn.setEnabled(True)

        if not text:
            self._append_result("SYS: Could not understand. Try again.")
            return

        self._append_result(f"You (voice): {text}")
        self.input_entry.setText(text)
        self._submit()

    def _toggle_speak(self):
        if hasattr(self.engine, "config"):
            self.engine.config["speak_enabled"] = not self.engine.config.get("speak_enabled", False)
            self._append_result(f"SYS: Speak {'ON' if self.engine.config['speak_enabled'] else 'OFF'}")
        else:
            self._append_result("SYS: Speak toggle unavailable.")

    def _toggle_mute(self):
        self.reactor.muted = not self.reactor.muted
        self._append_result(f"SYS: Microphone {'muted' if self.reactor.muted else 'active'}")

    def _help(self):
        self._append_result("Commands: weather info, set timer 10 min focus, set alarm 7:30 am wake up, ai providers, folder summary")
    
    def _open_holographic_viewer(self):
        """Open the 3D Holographic Viewer"""
        try:
            from jarvis_holographic_3d_viewer import HolographicViewer3DWindow
            self.holo_viewer = HolographicViewer3DWindow()
            self.holo_viewer.show()
            self._append_result("SYS: 3D Holographic Viewer opened")
        except Exception as e:
            self._append_result(f"Error opening 3D Viewer: {e}")
    
    def _open_3d_builder(self):
        """Open the 3D Model Builder with DeepSeek AI"""
        try:
            from jarvis_3d_model_builder import ModelBuilder3DWindow
            self.builder = ModelBuilder3DWindow()
            self.builder.show()
            self._append_result("SYS: 3D Model Builder opened (400+ tools + DeepSeek AI)")
        except Exception as e:
            self._append_result(f"Error opening 3D Builder: {e}")
    
    def _open_ai_ide(self):
        """Open the AI Coding IDE with DeepSeek"""
        try:
            from jarvis_ai_coding_ide import AICodingIDE
            self.ai_ide = AICodingIDE()
            self.ai_ide.show()
            self._append_result("SYS: AI Coding IDE opened (DeepSeek powered, FREE)")
        except Exception as e:
            self._append_result(f"Error opening AI IDE: {e}")

    def _submit(self):
        text = self.input_entry.text().strip()
        if not text:
            return
        self.input_entry.clear()
        self._append_result(f"You: {text}")
        self.reactor.thinking = True

        def _run():
            try:
                if self.engine:
                    result = self.engine.process(text, speak_callback=speak)
                else:
                    result = "Command engine unavailable."
                if result == "__EXIT__":
                    result = "Shutting down."
                    QMetaObject.invokeMethod(self, "hide", Qt.ConnectionType.QueuedConnection)
                elif result is None:
                    result = "I'm not sure I understand, sir."
                self._append_result(f"J.A.R.V.I.S.: {result}")
                if self.engine and getattr(self.engine, "config", {}).get("speak_enabled", False):
                    speak(result)
            except Exception as e:
                error_msg = f"Error: {e}"
                self._append_result(error_msg)
                speak(error_msg)
            finally:
                self.reactor.thinking = False

        threading.Thread(target=_run, daemon=True).start()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._drag_pos and event.buttons() & Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        event.accept()


# ═══════════════════════════════════════════════════════════════
# METRIC BAR
# ═══════════════════════════════════════════════════════════════
class MetricBar(QWidget):
    def __init__(self, label: str, color: str = C.PRI, parent=None):
        super().__init__(parent)
        self._label = label
        self._color = color
        self._value = 0.0
        self._text = "--"
        self.setFixedHeight(40)
        self.setMinimumWidth(80)

    def set_value(self, pct: float, text: str):
        self._value = max(0.0, min(100.0, pct))
        self._text = text
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()

        # Background
        p.setBrush(QBrush(qcol(C.PANEL2)))
        p.setPen(QPen(qcol(C.BORDER_A), 1))
        p.drawRoundedRect(QRectF(1, 1, W - 2, H - 2), 5, 5)

        # Bar background
        bar_h = 4
        bar_y = H - bar_h - 6
        bar_w = W - 14
        bar_x = 7
        fill_w = int(bar_w * self._value / 100)

        p.setBrush(QBrush(qcol(C.BAR_BG)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 2, 2)

        # Bar fill
        if self._value > 85:
            bar_col = qcol(C.RED)
        elif self._value > 65:
            bar_col = qcol(C.ACC)
        else:
            bar_col = qcol(self._color)

        if fill_w > 0:
            bar_grad = QLinearGradient(bar_x, bar_y, bar_x + fill_w, bar_y)
            bar_grad.setColorAt(0, bar_col)
            bar_grad.setColorAt(1, qcol(self._color, 180))
            p.setBrush(QBrush(bar_grad))
            p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 2, 2)

        # Label
        p.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        p.setPen(QPen(qcol(C.TEXT_DIM), 1))
        p.drawText(QRectF(8, 5, 60, 14),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                   self._label)

        # Value
        p.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        p.setPen(QPen(bar_col if self._text != "--" else qcol(C.TEXT_DIM), 1))
        p.drawText(QRectF(0, 4, W - 8, 16),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   self._text)


# ═══════════════════════════════════════════════════════════════
# LOG WIDGET - Typewriter Effect
# ═══════════════════════════════════════════════════════════════
class LogWidget(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setFont(QFont("Consolas", 9))
        self.setStyleSheet(f"""
            QTextEdit {{
                background: {C.PANEL};
                color: {C.TEXT};
                border: 1px solid {C.BORDER};
                border-radius: 6px;
                padding: 8px;
                selection-background-color: {C.PRI_GHO};
            }}
            QScrollBar:vertical {{
                background: {C.BG};
                width: 8px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background: {C.BORDER_B};
                border-radius: 4px;
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
        """)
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
        elif tl.startswith("jarvis:") or tl.startswith("j.a.r.v.i.s"):
            self._tag = "ai"
        elif "err" in tl or "fail" in tl:
            self._tag = "err"
        else:
            self._tag = "sys"
        self._tmr.start(5)

    def _step(self):
        if self._pos < len(self._text):
            ch = self._text[self._pos]
            cur = self.textCursor()
            fmt = cur.charFormat()
            col = {
                "you": qcol(C.WHITE),
                "ai": qcol(C.PRI),
                "err": qcol(C.RED),
                "sys": qcol(C.ACC2),
            }.get(self._tag, qcol(C.TEXT))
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
            QTimer.singleShot(15, self._next)


# ═══════════════════════════════════════════════════════════════
# SYSTEM STATUS PANEL
# ═══════════════════════════════════════════════════════════════
class SystemStatusPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(180)
        self.setStyleSheet(f"""
            QWidget {{
                background: {C.PANEL};
                border: 1px solid {C.BORDER};
                border-radius: 8px;
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 12, 10, 12)
        layout.setSpacing(6)

        # Title
        title = QLabel("SYSTEMS")
        title.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {C.BORDER};")
        layout.addWidget(sep)

        # Metric bars
        self.cpu_bar = MetricBar("CPU", C.PRI)
        self.mem_bar = MetricBar("MEM", C.GREEN)
        self.net_bar = MetricBar("NET", C.ACC2)
        self.disk_bar = MetricBar("DISK", C.ACC)
        self.bat_bar = MetricBar("BAT", C.GREEN)

        layout.addWidget(self.cpu_bar)
        layout.addWidget(self.mem_bar)
        layout.addWidget(self.net_bar)
        layout.addWidget(self.disk_bar)
        layout.addWidget(self.bat_bar)

        layout.addStretch()

        # Status indicator
        self.status_label = QLabel("ALL SYSTEMS ONLINE")
        self.status_label.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        self.status_label.setStyleSheet(f"color: {C.GREEN}; background: transparent;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        # Time display
        self.time_label = QLabel(time.strftime("%H:%M:%S"))
        self.time_label.setFont(QFont("Consolas", 11, QFont.Weight.Bold))
        self.time_label.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.time_label)

        # Date display
        self.date_label = QLabel(time.strftime("%a, %b %d"))
        self.date_label.setFont(QFont("Consolas", 7))
        self.date_label.setStyleSheet(f"color: {C.TEXT_DIM}; background: transparent;")
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.date_label)


# ═══════════════════════════════════════════════════════════════
# FILE DROP ZONE
# ═══════════════════════════════════════════════════════════════
class FileDropZone(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(80)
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
        pad = 6
        rect = QRectF(pad, pad, W - pad * 2, H - pad * 2)

        bg_col = qcol("#001a24" if self._drag_over else ("#001218" if self._hovering else C.PANEL))
        p.setBrush(QBrush(bg_col))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(rect, 8, 8)

        if self._current_file:
            border_col = qcol(C.GREEN, 200)
        elif self._drag_over:
            border_col = qcol(C.PRI, 230)
        elif self._hovering:
            border_col = qcol(C.BORDER_B, 200)
        else:
            border_col = qcol(C.BORDER, 160)

        pen = QPen(border_col, 1.5, Qt.PenStyle.DashLine)
        pen.setDashOffset(self._dash_offset)
        p.setPen(pen)
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(rect, 8, 8)

        cx, cy = W / 2, H / 2
        if self._current_file:
            path = Path(self._current_file)
            p.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
            p.setPen(QPen(qcol(C.WHITE), 1))
            name = path.name if len(path.name) <= 30 else path.name[:27] + "..."
            p.drawText(QRectF(10, cy - 15, W - 20, 16),
                       Qt.AlignmentFlag.AlignCenter, name)
            p.setFont(QFont("Consolas", 7))
            p.setPen(QPen(qcol(C.TEXT_DIM), 1))
            p.drawText(QRectF(10, cy + 5, W - 20, 14),
                       Qt.AlignmentFlag.AlignCenter, path.suffix.upper())
        else:
            col = qcol(C.PRI_DIM if not self._hovering else C.PRI)
            p.setPen(QPen(col, 2))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawLine(QPointF(cx, cy - 14), QPointF(cx, cy + 4))
            p.drawLine(QPointF(cx - 8, cy - 6), QPointF(cx, cy - 14))
            p.drawLine(QPointF(cx + 8, cy - 6), QPointF(cx, cy - 14))
            p.drawLine(QPointF(cx - 14, cy + 4), QPointF(cx + 14, cy + 4))
            p.setFont(QFont("Consolas", 8))
            p.setPen(QPen(qcol(C.PRI_DIM if not self._hovering else C.TEXT), 1))
            p.drawText(QRectF(0, cy + 8, W, 16), Qt.AlignmentFlag.AlignCenter,
                       "Drop file here or Click to Browse")


# ═══════════════════════════════════════════════════════════════
# CONTROL BUTTON
# ═══════════════════════════════════════════════════════════════
class JarvisButton(QPushButton):
    def __init__(self, text, color=C.PRI, parent=None):
        super().__init__(text, parent)
        self.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        self.setFixedHeight(30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._color = color
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {color};
                border: 1px solid {color};
                border-radius: 4px;
                padding: 0 14px;
            }}
            QPushButton:hover {{
                background: {C.PRI_GHO};
                border: 1px solid {color};
            }}
            QPushButton:pressed {{
                background: {color};
                color: {C.BG};
            }}
        """)


# ═══════════════════════════════════════════════════════════════
# MAIN WINDOW - JARVIS ULTIMATE HUD
# ═══════════════════════════════════════════════════════════════
class JarvisUltimateMainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("J.A.R.V.I.S. - VIRTUAL OS")
        self.setMinimumSize(1000, 700)
        self.resize(1200, 800)
        self.setStyleSheet(f"background: {C.BG};")
        self.setWindowIcon(QIcon(build_jarvis_logo_pixmap(128)))
        self.desktop_window = None
        self.file_manager_window = None
        self.taskbar_window = None
        self.desktop_icons_window = None
        self.sticky_notes_manager = None
        self.calculator_window = None
        self.system_monitor_window = None
        self.notification_manager = None
        self.clipboard_window = None
        self.todo_window = None
        self.weather_window = None
        self.appstore_window = None
        self.browser_window = None
        self.holographic_window = None
        
        # Wake word detector
        self.wake_detector = None
        self.wake_word_active = False

        # Initialize CommandEngine
        self.engine = None
        self.has_engine = False
        try:
            from jarvis_ultimate import CommandEngine
            self.engine = CommandEngine()
            self.has_engine = True
        except Exception as e:
            print(f"CommandEngine not available: {e}")

        # Initialize Mark XL Voice System
        self.mark_xl_voice = None
        if HAS_MARK_XL:
            try:
                self.mark_xl_voice = MarkXLVoice()
                self.mark_xl_voice.set_log(lambda msg: self.log.append_log(msg) if hasattr(self, 'log') else None)
            except Exception as e:
                print(f"Mark XL Voice not available: {e}")

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(8, 8, 8, 8)
        main_layout.setSpacing(8)

        # ── LEFT PANEL - System Status ──
        self.sys_panel = SystemStatusPanel()
        main_layout.addWidget(self.sys_panel)

        # ── CENTER - Arc Reactor + Controls ──
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(6)

        # Arc Reactor
        self.arc_reactor = ArcReactorCanvas()
        center_layout.addWidget(self.arc_reactor, stretch=1)

        # Quick action buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(4)

        self.voice_btn = JarvisButton("VOICE", C.GREEN)
        self.voice_btn.clicked.connect(self._toggle_voice)
        btn_row.addWidget(self.voice_btn)

        self.speak_btn = JarvisButton("SPEAK", C.PRI)
        self.speak_btn.clicked.connect(self._toggle_speak)
        btn_row.addWidget(self.speak_btn)

        self.mute_btn = JarvisButton("MUTE", C.MUTED_C)
        self.mute_btn.clicked.connect(self._toggle_mute)
        btn_row.addWidget(self.mute_btn)

        self.scan_btn = JarvisButton("SCAN", C.ACC2)
        self.scan_btn.clicked.connect(self._run_scan)
        btn_row.addWidget(self.scan_btn)

        self.boot_btn = JarvisButton("BOOT", C.ACC)
        self.boot_btn.clicked.connect(self._run_boot)
        btn_row.addWidget(self.boot_btn)

        self.desktop_btn = JarvisButton("DESKTOP", C.ACC2)
        self.desktop_btn.clicked.connect(self._toggle_desktop)
        btn_row.addWidget(self.desktop_btn)

        self.file_mgr_btn = JarvisButton("FILES", C.GREEN)
        self.file_mgr_btn.clicked.connect(self._toggle_file_manager)
        btn_row.addWidget(self.file_mgr_btn)

        # Second row of buttons for new features
        btn_row2 = QHBoxLayout()
        btn_row2.setSpacing(4)

        self.monitor_btn = JarvisButton("MONITOR", C.PRI)
        self.monitor_btn.clicked.connect(self._toggle_system_monitor)
        btn_row2.addWidget(self.monitor_btn)

        self.todo_btn = JarvisButton("TASKS", C.GREEN)
        self.todo_btn.clicked.connect(self._toggle_todo)
        btn_row2.addWidget(self.todo_btn)

        self.notes_btn = JarvisButton("NOTES", C.ACC2)
        self.notes_btn.clicked.connect(self._toggle_sticky_notes)
        btn_row2.addWidget(self.notes_btn)

        self.calc_btn = JarvisButton("CALC", C.ACC)
        self.calc_btn.clicked.connect(self._toggle_calculator)
        btn_row2.addWidget(self.calc_btn)

        self.clipboard_btn = JarvisButton("CLIP", C.PRI)
        self.clipboard_btn.clicked.connect(self._toggle_clipboard)
        btn_row2.addWidget(self.clipboard_btn)

        self.weather_btn = JarvisButton("WEATHER", C.ACC2)
        self.weather_btn.clicked.connect(self._toggle_weather)
        btn_row2.addWidget(self.weather_btn)

        self.appstore_btn = JarvisButton("APPS", C.GREEN)
        self.appstore_btn.clicked.connect(self._toggle_appstore)
        btn_row2.addWidget(self.appstore_btn)

        self.browser_btn = JarvisButton("BROWSER", C.PRI)
        self.browser_btn.clicked.connect(self._toggle_browser)
        btn_row2.addWidget(self.browser_btn)

        self.holo_btn = JarvisButton("HOLO", C.PRI)
        self.holo_btn.clicked.connect(self._toggle_holographic)
        btn_row2.addWidget(self.holo_btn)
        
        # Row 3 - Wake word, AI and Settings controls
        btn_row3 = QHBoxLayout()
        btn_row3.setSpacing(4)
        
        self.wakeword_btn = JarvisButton("WAKE", C.GREEN)
        self.wakeword_btn.clicked.connect(self._toggle_wake_word)
        btn_row3.addWidget(self.wakeword_btn)
        
        self.settings_btn = JarvisButton("SETTINGS", C.ACC)
        self.settings_btn.clicked.connect(self._open_settings)
        btn_row3.addWidget(self.settings_btn)
        
        self.settings_window = None
        
        center_layout.addLayout(btn_row)
        center_layout.addLayout(btn_row2)
        center_layout.addLayout(btn_row3)

        main_layout.addWidget(center_widget, stretch=1)

        # ── RIGHT PANEL - Log + Input ──
        right_panel = QWidget()
        right_panel.setFixedWidth(340)
        right_panel.setStyleSheet(f"""
            QWidget {{
                background: {C.PANEL};
                border: 1px solid {C.BORDER};
                border-radius: 8px;
            }}
        """)
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(10, 12, 10, 10)
        right_layout.setSpacing(6)

        # Title
        right_title = QLabel("J.A.R.V.I.S. LOG")
        right_title.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        right_title.setStyleSheet(f"color: {C.PRI}; background: transparent;")
        right_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(right_title)

        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.HLine)
        sep2.setStyleSheet(f"color: {C.BORDER};")
        right_layout.addWidget(sep2)

        # Log widget
        self.log = LogWidget()
        right_layout.addWidget(self.log, stretch=1)

        # File drop zone
        self.file_drop = FileDropZone()
        right_layout.addWidget(self.file_drop)

        # Input area
        input_row = QHBoxLayout()
        input_row.setSpacing(4)

        self.input_entry = QLineEdit()
        self.input_entry.setPlaceholderText("Type your command...")
        self.input_entry.setFont(QFont("Consolas", 9))
        self.input_entry.setStyleSheet(f"""
            QLineEdit {{
                background: #000d12;
                color: {C.TEXT};
                border: 1px solid {C.BORDER};
                border-radius: 4px;
                padding: 6px 10px;
            }}
            QLineEdit:focus {{
                border: 1px solid {C.PRI};
            }}
        """)
        self.input_entry.returnPressed.connect(self._on_submit)
        input_row.addWidget(self.input_entry, stretch=1)

        self.send_btn = JarvisButton("SEND", C.PRI)
        self.send_btn.setFixedHeight(30)
        self.send_btn.clicked.connect(self._on_submit)
        input_row.addWidget(self.send_btn)

        right_layout.addLayout(input_row)

        # Control buttons row
        ctrl_row = QHBoxLayout()
        ctrl_row.setSpacing(4)

        self.listening_btn = JarvisButton("LISTEN", C.GREEN)
        self.listening_btn.clicked.connect(self._start_listening)
        ctrl_row.addWidget(self.listening_btn)

        self.help_btn = JarvisButton("HELP", C.ACC2)
        self.help_btn.clicked.connect(self._show_help)
        ctrl_row.addWidget(self.help_btn)

        self.clear_btn = JarvisButton("CLEAR", C.RED)
        self.clear_btn.clicked.connect(self._clear_log)
        ctrl_row.addWidget(self.clear_btn)

        right_layout.addLayout(ctrl_row)

        main_layout.addWidget(right_panel)

        # ── Timers ──
        self._metrics_tmr = QTimer(self)
        self._metrics_tmr.timeout.connect(self._update_metrics)
        self._metrics_tmr.start(2000)

        self._clock_tmr = QTimer(self)
        self._clock_tmr.timeout.connect(self._update_clock)
        self._clock_tmr.start(1000)

        # ── Keyboard Shortcuts (Mark XL style) ──
        self._f4_shortcut = QShortcut(QKeySequence("F4"), self)
        self._f4_shortcut.activated.connect(self._toggle_mute)

        # Auto voice listening flag
        self.auto_voice_active = False
        self._voice_processing = False

        # Initial log
        self.log.append_log("SYS: J.A.R.V.I.S. Virtual OS initialized")
        self.log.append_log("SYS: All systems operational, sir")
        if self.mark_xl_voice and self.mark_xl_voice.has_tts:
            status = self.mark_xl_voice.get_status()
            self.log.append_log("SYS: ═══ MARK XL VOICE SYSTEM ONLINE ═══")
            self.log.append_log(f"SYS: TTS Engine: {status['tts_engine']} ({status['tts_voice']})")
            self.log.append_log(f"SYS: STT Engine: {status['stt_engine']} | Has SR: {status['has_sr']}")
            self.log.append_log(f"SYS: Streaming TTS: Active | Whisper: {status['has_whisper']}")
            self.log.append_log("SYS: Full voice cycle: Listen → Process → Speak → Done sir → Listen")
        else:
            self.log.append_log("SYS: Voice system: standard mode (pyttsx3)")
            if not HAS_MARK_XL:
                self.log.append_log("SYS: ⚠ Mark XL Voice module not loaded")
            elif self.mark_xl_voice and not self.mark_xl_voice.has_tts:
                self.log.append_log("SYS: ⚠ TTS engine unavailable (install edge-tts or pyttsx3)")
        self.log.append_log("SYS: Auto voice starting in 2 seconds...")
        self.log.append_log("J.A.R.V.I.S.: Good evening, sir. How may I assist you?")
        self.log.append_log("SYS: Press F4 to mute/unmute microphone")

        # Auto-start continuous listening after 2 seconds
        QTimer.singleShot(2000, self._start_auto_voice)

    def _update_metrics(self):
        m = _metrics.snapshot()
        self.sys_panel.cpu_bar.set_value(m["cpu"], f"{m['cpu']:.1f}%")
        self.sys_panel.mem_bar.set_value(m["mem"], f"{m['mem']:.1f}%")
        self.sys_panel.net_bar.set_value(min(100, m["net"] * 10), f"{m['net']:.1f} MB/s")
        self.sys_panel.disk_bar.set_value(m["disk"], f"{m['disk']:.1f}%")
        bat_color = C.GREEN if m["battery"] > 50 else C.ACC if m["battery"] > 20 else C.RED
        self.sys_panel.bat_bar._color = bat_color
        self.sys_panel.bat_bar.set_value(m["battery"], f"{m['battery']:.0f}%")

    def _update_clock(self):
        self.sys_panel.time_label.setText(time.strftime("%H:%M:%S"))
        self.sys_panel.date_label.setText(time.strftime("%a, %b %d"))

    def _toggle_voice(self):
        self.log.append_log("SYS: Voice input toggled")
        self.arc_reactor.listening = True
        QTimer.singleShot(3000, lambda: setattr(self.arc_reactor, 'listening', False))

    def _toggle_speak(self):
        self.log.append_log("SYS: Speech output toggled")

    def _run_scan(self):
        self.log.append_log("J.A.R.V.I.S.: Initiating system scan, sir.")
        self.arc_reactor.thinking = True
        QTimer.singleShot(3000, lambda: self._finish_scan())

    def _finish_scan(self):
        self.arc_reactor.thinking = False
        m = _metrics.snapshot()
        self.log.append_log(f"J.A.R.V.I.S.: Scan complete. CPU: {m['cpu']:.1f}%, RAM: {m['mem']:.1f}%, Battery: {m['battery']:.0f}%")

    def _run_boot(self):
        self.log.append_log("J.A.R.V.I.S.: Boot sequence initiated, sir.")
        self.arc_reactor.thinking = True
        QTimer.singleShot(2000, lambda: self._finish_boot())

    def _finish_boot(self):
        self.arc_reactor.thinking = False
        self.log.append_log("J.A.R.V.I.S.: All systems online and operational, sir.")

    def _toggle_desktop(self):
        if self.desktop_window and self.desktop_window.isVisible():
            self.desktop_window.hide()
            self.log.append_log("SYS: Virtual desktop hidden.")
            return
        if self.desktop_window is None:
            self.desktop_window = FloatingDesktopWindow(self.engine, parent=self)
        self.desktop_window.show()
        self.desktop_window.raise_()
        self.desktop_window.activateWindow()
        self.log.append_log("SYS: Virtual desktop opened.")

    def _toggle_file_manager(self):
        """Toggle the hacker file manager window."""
        if self.file_manager_window and self.file_manager_window.isVisible():
            self.file_manager_window.hide()
            self.log.append_log("SYS: File Manager hidden.")
            return
        if self.file_manager_window is None:
            try:
                from jarvis_file_manager import HackerFileManager
                self.file_manager_window = HackerFileManager()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading File Manager: {e}")
                return
        self.file_manager_window.show()
        self.file_manager_window.raise_()
        self.file_manager_window.activateWindow()
        self.log.append_log("SYS: File Manager opened.")

    def _toggle_system_monitor(self):
        """Toggle system monitor window."""
        if self.system_monitor_window and self.system_monitor_window.isVisible():
            self.system_monitor_window.hide()
            self.log.append_log("SYS: System Monitor hidden.")
            return
        if self.system_monitor_window is None:
            try:
                from jarvis_system_monitor import SystemMonitor
                self.system_monitor_window = SystemMonitor()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading System Monitor: {e}")
                return
        self.system_monitor_window.show()
        self.system_monitor_window.raise_()
        self.system_monitor_window.activateWindow()
        self.log.append_log("SYS: System Monitor opened.")

    def _toggle_todo(self):
        """Toggle todo manager window."""
        if self.todo_window and self.todo_window.isVisible():
            self.todo_window.hide()
            self.log.append_log("SYS: Task Manager hidden.")
            return
        if self.todo_window is None:
            try:
                from jarvis_todo import TaskManager
                self.todo_window = TaskManager()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Task Manager: {e}")
                return
        self.todo_window.show()
        self.todo_window.raise_()
        self.todo_window.activateWindow()
        self.log.append_log("SYS: Task Manager opened.")

    def _toggle_sticky_notes(self):
        """Toggle sticky notes."""
        if self.sticky_notes_manager is None:
            try:
                from jarvis_sticky_notes import StickyNotesManager
                self.sticky_notes_manager = StickyNotesManager()
                self.log.append_log("SYS: Sticky Notes initialized.")
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Sticky Notes: {e}")
                return
        
        # Create a new note
        note = self.sticky_notes_manager.create_note()
        self.log.append_log("SYS: New sticky note created.")

    def _toggle_calculator(self):
        """Toggle calculator window."""
        if self.calculator_window and self.calculator_window.isVisible():
            self.calculator_window.hide()
            self.log.append_log("SYS: Calculator hidden.")
            return
        if self.calculator_window is None:
            try:
                from jarvis_calculator import CyberCalculator
                self.calculator_window = CyberCalculator()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Calculator: {e}")
                return
        self.calculator_window.show()
        self.calculator_window.raise_()
        self.calculator_window.activateWindow()
        self.log.append_log("SYS: Calculator opened.")

    def _toggle_clipboard(self):
        """Toggle clipboard manager window."""
        if self.clipboard_window and self.clipboard_window.isVisible():
            self.clipboard_window.hide()
            self.log.append_log("SYS: Clipboard Manager hidden.")
            return
        if self.clipboard_window is None:
            try:
                from jarvis_clipboard import ClipboardManager
                self.clipboard_window = ClipboardManager()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Clipboard Manager: {e}")
                return
        self.clipboard_window.show()
        self.clipboard_window.raise_()
        self.clipboard_window.activateWindow()
        self.log.append_log("SYS: Clipboard Manager opened.")

    def _toggle_weather(self):
        """Toggle weather widget."""
        if self.weather_window and self.weather_window.isVisible():
            self.weather_window.hide()
            self.log.append_log("SYS: Weather hidden.")
            return
        if self.weather_window is None:
            try:
                from jarvis_weather import WeatherWidget
                self.weather_window = WeatherWidget()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Weather: {e}")
                return
        self.weather_window.show()
        self.weather_window.raise_()
        self.weather_window.activateWindow()
        self.log.append_log("SYS: Weather opened.")

    def _toggle_appstore(self):
        """Toggle app store window."""
        if self.appstore_window and self.appstore_window.isVisible():
            self.appstore_window.hide()
            self.log.append_log("SYS: App Store hidden.")
            return
        if self.appstore_window is None:
            try:
                from jarvis_appstore import AppStoreWindow
                self.appstore_window = AppStoreWindow()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading App Store: {e}")
                return
        self.appstore_window.show()
        self.appstore_window.raise_()
        self.appstore_window.activateWindow()
        self.log.append_log("SYS: App Store opened.")

    def _toggle_browser(self):
        """Toggle browser window."""
        if self.browser_window and self.browser_window.isVisible():
            self.browser_window.hide()
            self.log.append_log("SYS: Browser hidden.")
            return
        if self.browser_window is None:
            try:
                from jarvis_browser import JarvisBrowser
                self.browser_window = JarvisBrowser()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Browser: {e}")
                return
        self.browser_window.show()
        self.browser_window.raise_()
        self.browser_window.activateWindow()
        self.log.append_log("SYS: Browser opened.")

    def _toggle_holographic(self):
        """Toggle holographic UI window."""
        if self.holographic_window and self.holographic_window.isVisible():
            self.holographic_window.hide()
            self.log.append_log("SYS: Holographic UI hidden.")
            return
        if self.holographic_window is None:
            try:
                from jarvis_holographic import HolographicWindow
                self.holographic_window = HolographicWindow()
            except Exception as e:
                self.log.append_log(f"SYS: Error loading Holographic UI: {e}")
                return
        self.holographic_window.show()
        self.holographic_window.raise_()
        self.holographic_window.activateWindow()
        self.log.append_log("SYS: Holographic UI opened.")
    
    def _open_settings(self):
        """Open system configuration settings window."""
        if self.settings_window and self.settings_window.isVisible():
            self.settings_window.raise_()
            self.settings_window.activateWindow()
            self.log.append_log("SYS: Settings already open.")
            return
        
        try:
            from jarvis_settings import SettingsWindow
            self.settings_window = SettingsWindow()
            self.settings_window.show()
            self.log.append_log("SYS: Settings window opened.")
        except Exception as e:
            self.log.append_log(f"SYS: Error loading Settings: {e}")

    def _toggle_wake_word(self):
        """Toggle wake word detection (Hey JARVIS)"""
        if self.wake_word_active:
            # Stop wake word detection
            if self.wake_detector:
                self.wake_detector.stop()
            self.wake_word_active = False
            self.wakeword_btn.setText("WAKE")
            self.wakeword_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {C.GREEN};
                    border: 1px solid {C.GREEN};
                    border-radius: 4px;
                    padding: 0 14px;
                }}
                QPushButton:hover {{
                    background: {C.PRI_GHO};
                    border: 1px solid {C.GREEN};
                }}
                QPushButton:pressed {{
                    background: {C.GREEN};
                    color: {C.BG};
                }}
            """)
            self.log.append_log("SYS: Wake word detection stopped.")
        else:
            # Turn OFF continuous listening first to avoid mic sharing conflict
            if self.auto_voice_active:
                self.auto_voice_active = False
                self._voice_processing = False
                self.arc_reactor.listening = False
                self.listening_btn.setText("LISTEN")
                self.listening_btn.setEnabled(True)
                if self.mark_xl_voice:
                    self.mark_xl_voice.stop_auto_listen()
                self.log.append_log("SYS: Continuous listening deactivated (Wake Word mode enabled)")

            # Start wake word detection
            try:
                from jarvis_wakeword import WakeWordDetector
                
                def on_wake_detected(text):
                    """Called when wake word is detected"""
                    self._on_wake_word_activated(text)
                
                self.wake_detector = WakeWordDetector(callback=on_wake_detected)
                self.wake_detector.start()
                self.wake_word_active = True
                self.wakeword_btn.setText("LISTENING")
                # Update button style to show active
                self.wakeword_btn.setStyleSheet(f"""
                    QPushButton {{
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #00ff88, stop:1 #00aa55);
                        border: 2px solid #00ff88;
                        border-radius: 4px;
                        padding: 4px 12px;
                        color: #00060a;
                        font-family: 'Consolas';
                        font-size: 10px;
                        font-weight: bold;
                    }}
                    QPushButton:hover {{
                        background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                            stop:0 #33ffaa, stop:1 #00cc66);
                    }}
                """)
                self.log.append_log("SYS: Wake word detection started. Say 'Hey JARVIS'")
            except Exception as e:
                self.log.append_log(f"SYS: Error starting wake word: {e}")
                return
    
    def _on_wake_word_activated(self, wake_text):
        """Handle wake word activation"""
        self.log.append_log(f"WAKE: Detected '{wake_text}'")
        self.log.append_log("SYS: JARVIS activated! Listening for command...")
        
        # Flash the arc reactor
        self.arc_reactor.listening = True
        self.wakeword_btn.setText("LISTENING...")
        
        # Pause the wake word detector to free the microphone
        if self.wake_detector:
            self.wake_detector.pause()
        
        # Temporarily enable auto_voice_active and start a single listen cycle
        self.auto_voice_active = True
        self._voice_processing = False
        self._auto_listen_cycle()
        
    def _resume_wake_word(self):
        """Resume wake word detection after processing command"""
        if self.wake_word_active and self.wake_detector:
            self.wake_detector.resume()
            self.wakeword_btn.setText("LISTENING")
            self.log.append_log("SYS: Wake word detection resumed")

    def _start_auto_voice(self):
        """Start the automatic continuous voice listening system (Mark XL style)."""
        if not HAS_SPEECH and not (self.mark_xl_voice and self.mark_xl_voice.has_stt):
            self.log.append_log("SYS: Speech recognition not available. Install SpeechRecognition + PyAudio.")
            return
        self.auto_voice_active = True
        self._voice_processing = False
        if self.mark_xl_voice and self.mark_xl_voice.has_tts:
            self.log.append_log("SYS: ═══ MARK XL VOICE SYSTEM ACTIVATED ═══")
            self.log.append_log("SYS: Streaming TTS: EdgeTTS online")
            self.log.append_log("SYS: STT: Real-time speech recognition online")
            self.log.append_log("SYS: Speak naturally - JARVIS hears, thinks, responds, says 'Done sir'")
        else:
            self.log.append_log("SYS: Auto voice mode activated - listening continuously!")
            self.log.append_log("SYS: Just speak naturally - JARVIS will hear, process, and respond")
        self._auto_listen_cycle()

    def _auto_listen_cycle(self):
        """Continuously listen for voice input, process, speak, say done, repeat."""
        if not self.auto_voice_active:
            return
        if self._voice_processing:
            QTimer.singleShot(1500, self._auto_listen_cycle)
            return

        self.arc_reactor.listening = True
        self.listening_btn.setText("🎤 LISTENING...")
        self.listening_btn.setEnabled(False)
        self.log.append_log("SYS: 🎤 Listening... speak your command")

        def _listen_thread():
            text = None
            error_msg = None
            try:
                # Use Mark XL voice listener if available, else raw SR
                if self.mark_xl_voice and self.mark_xl_voice.has_stt:
                    text = self.mark_xl_voice.listen_once()
                    if not text:
                        error_msg = "unknown"
                else:
                    recognizer = sr.Recognizer()
                    recognizer.energy_threshold = 1000
                    recognizer.dynamic_energy_threshold = True
                    recognizer.pause_threshold = 1.0
                    with sr.Microphone() as source:
                        recognizer.adjust_for_ambient_noise(source, duration=0.5)
                        audio = recognizer.listen(source, timeout=10, phrase_time_limit=20)
                        text = recognizer.recognize_google(audio)
            except sr.WaitTimeoutError:
                error_msg = "timeout"
            except sr.UnknownValueError:
                error_msg = "unknown"
            except sr.RequestError as e:
                error_msg = f"net:{e}"
            except Exception as e:
                error_msg = f"err:{e}"

            # ALWAYS dispatch result to main thread
            QTimer.singleShot(0, lambda: self._auto_voice_result(text, error_msg))

        self._voice_processing = True
        threading.Thread(target=_listen_thread, daemon=True).start()

    def _auto_voice_result(self, text=None, error=None):
        """Process auto-detected voice input. Runs on Qt main thread."""
        self.arc_reactor.listening = False
        self.listening_btn.setText("LISTEN")
        self.listening_btn.setEnabled(True)

        if not text:
            if error and error.startswith("net:"):
                self.log.append_log(f"SYS: ⚠ Network error: {error}")
                self._voice_processing = False
                if self.auto_voice_active:
                    QTimer.singleShot(3000, self._auto_listen_cycle)
                return
            # Timeout/unknown - just listen again silently
            self._voice_processing = False
            if self.auto_voice_active:
                QTimer.singleShot(500, self._auto_listen_cycle)
            return

        self.log.append_log(f"🗣 You said: {text}")
        self.arc_reactor.thinking = True
        self.arc_reactor.speaking = False
        self.listening_btn.setText("⚡ THINKING...")

        def _process():
            result = None
            try:
                if self.has_engine and self.engine:
                    result = self.engine.process(text, speak_callback=speak)
                else:
                    result = f"I heard you say: {text}. Command engine unavailable."

                if result == "__EXIT__":
                    result = "Shutting down. Goodbye sir."
                    QTimer.singleShot(0, self.close)
                elif result is None or not str(result).strip():
                    result = "I'm not sure I understand that, sir."

                def _update_and_speak():
                    self.arc_reactor.thinking = False
                    self.arc_reactor.speaking = True
                    self.listening_btn.setText("🔊 SPEAKING...")
                    self.log.append_log(f"🤖 J.A.R.V.I.S.: {result}")
                    self._speak_response(str(result))

                QTimer.singleShot(0, _update_and_speak)

            except Exception as e:
                import traceback
                tb = traceback.format_exc()
                def _on_err():
                    self.arc_reactor.thinking = False
                    self.log.append_log(f"SYS: ❌ Command error: {e}")
                    print(f"JARVIS command error:\n{tb}")
                    # Try to speak error, then continue cycle
                    self._speak_response(f"Sorry sir, I encountered an error: {e}")
                QTimer.singleShot(0, _on_err)

        threading.Thread(target=_process, daemon=True).start()

    def _speak_response(self, text):
        """Speak response using Mark XL streaming TTS or fallback pyttsx3."""
        try:
            if self.mark_xl_voice and self.mark_xl_voice.has_tts:
                # Mark XL streaming TTS - speaks sentence by sentence
                # on_done callbacks are now dispatched to Qt main thread automatically
                self.mark_xl_voice.speak(text, on_done=self._after_response_done)
            elif HAS_TTS:
                # Fallback to pyttsx3
                speak(text, on_done=self._after_response_done)
            else:
                self.log.append_log("SYS: ⚠ No TTS engine available!")
                self._after_response_done()
        except Exception as speak_err:
            self.log.append_log(f"SYS: ❌ TTS error: {speak_err}")
            self._after_response_done()

    def _after_response_done(self):
        """Called after JARVIS finishes speaking - say 'Done sir' then restart."""
        self.arc_reactor.speaking = False
        try:
            if self.mark_xl_voice and self.mark_xl_voice.has_tts:
                self.mark_xl_voice.speak("Done, sir.", on_done=self._after_done_sir)
            elif HAS_TTS:
                speak("Done, sir.", on_done=self._after_done_sir)
            else:
                self._after_done_sir()
        except Exception:
            self._after_done_sir()

    def _after_done_sir(self):
        """Called after 'Done sir' finishes - restart listening."""
        self.arc_reactor.speaking = False
        self._voice_processing = False
        self.listening_btn.setText("LISTEN")
        self.listening_btn.setEnabled(True)
        self.log.append_log("SYS: ✅ Done sir. Listening for next command...")
        
        if self.wake_word_active:
            # Return to wake word mode and stop continuous listening loop
            self.auto_voice_active = False
            self._resume_wake_word()
        elif self.auto_voice_active:
            QTimer.singleShot(1000, self._auto_listen_cycle)

    def _toggle_mute(self):
        """Toggle microphone mute (F4 style)."""
        self.arc_reactor.muted = not self.arc_reactor.muted
        if self.mark_xl_voice:
            self.mark_xl_voice.muted = self.arc_reactor.muted
        state = "🔇 MUTED" if self.arc_reactor.muted else "🎤 ACTIVE"
        self.log.append_log(f"SYS: Microphone {state}")

    def _start_listening(self):
        """Toggle auto voice listening on/off."""
        if self.auto_voice_active:
            self.auto_voice_active = False
            self._voice_processing = False
            self.arc_reactor.listening = False
            self.listening_btn.setText("LISTEN")
            self.listening_btn.setEnabled(True)
            self.log.append_log("SYS: Auto voice mode deactivated")
            if self.mark_xl_voice:
                self.mark_xl_voice.stop_auto_listen()
            return
            
        # If wake word is active, deactivate it to prevent microphone conflict
        if self.wake_word_active:
            self.wake_word_active = False
            if self.wake_detector:
                self.wake_detector.stop()
            self.wakeword_btn.setText("WAKE")
            self.wakeword_btn.setStyleSheet(f"""
                QPushButton {{
                    background: transparent;
                    color: {C.GREEN};
                    border: 1px solid {C.GREEN};
                    border-radius: 4px;
                    padding: 0 14px;
                }}
                QPushButton:hover {{
                    background: {C.PRI_GHO};
                    border: 1px solid {C.GREEN};
                }}
                QPushButton:pressed {{
                    background: {C.GREEN};
                    color: {C.BG};
                }}
            """)
            self.log.append_log("SYS: Wake word detection stopped (continuous listening active)")
            
        self._start_auto_voice()

    def _show_help(self):
        self.log.append_log("J.A.R.V.I.S.: Available commands - time, date, help, hello, status, open, close, search, battery, screenshot, shutdown, restart, and more.")

    def _clear_log(self):
        self.log.clear()
        self.log.append_log("SYS: Log cleared")

    def _on_submit(self):
        text = self.input_entry.text().strip()
        if not text:
            return
        self.input_entry.clear()
        self.log.append_log(f"You: {text}")
        self.arc_reactor.thinking = True
        QTimer.singleShot(800, lambda: self._process_command(text))

    def _process_command(self, text):
        self.arc_reactor.thinking = False
        
        tl = text.lower()
        
        # ═══════════════════════════════════════════════════════════
        # AI CHAT COMMANDS - HYPER AI AGENT (MOST ADVANCED)
        # ═══════════════════════════════════════════════════════════
        if tl.startswith("ask") or tl.startswith("chat") or tl.startswith("ai "):
            try:
                # Use HYPER AI Agent for maximum quantum-level intelligence
                from jarvis_hyper_ai import HyperAIAgent
                if not hasattr(self, 'hyper_ai'):
                    self.hyper_ai = HyperAIAgent()
                else:
                    # Reload API keys
                    self.hyper_ai.api_keys = self.hyper_ai._load_api_keys()
                
                # Handle HYPER-specific commands
                if tl.startswith("ask stats") or tl.startswith("chat stats"):
                    response = self.hyper_ai.get_hyper_stats()
                    self.arc_reactor.thinking = False
                    self.log.append_log(f"J.A.R.V.I.S.: {response}")
                    return
                
                elif tl.startswith("ask swarm") or tl.startswith("chat swarm"):
                    response = self.hyper_ai.get_swarm_status()
                    self.arc_reactor.thinking = False
                    self.log.append_log(f"J.A.R.V.I.S.: {response}")
                    return
                
                elif tl.startswith("ask experts") or tl.startswith("chat experts"):
                    response = self.hyper_ai.get_expert_directory()
                    self.arc_reactor.thinking = False
                    self.log.append_log(f"J.A.R.V.I.S.: {response}")
                    return
                
                # Extract question
                question = text.lower()
                if question.startswith("ask "):
                    question = question[4:].strip()  # Remove "ask "
                elif question.startswith("chat "):
                    question = question[5:].strip()  # Remove "chat "
                    # Handle "chat gpt [question]", "chat chatgpt", "chat openai", etc.
                    if (question.startswith("gpt ") or question.startswith("gpt3") or question.startswith("gpt4") or
                        question.startswith("chatgpt ") or question.startswith("chatgpt") or
                        question.startswith("openai ") or question.startswith("openai")):
                        # Remove the provider name
                        if " " in question:
                            question = question.split(" ", 1)[1]  # Get everything after provider
                        else:
                            question = ""
                        self.engine.ai.set_provider("openai")
                    elif (question.startswith("gemini") or question.startswith("google") or
                          question.startswith("bard")):
                        if " " in question:
                            question = question.split(" ", 1)[1]
                        else:
                            question = ""
                        self.engine.ai.set_provider("gemini")
                    elif question.startswith("claude"):
                        if " " in question:
                            question = question.split(" ", 1)[1]
                        else:
                            question = ""
                        self.engine.ai.set_provider("claude")
                    elif question.startswith("deepseek"):
                        if " " in question:
                            question = question.split(" ", 1)[1]
                        else:
                            question = ""
                        self.engine.ai.set_provider("deepseek")
                elif question.startswith("ai "):
                    question = question[3:].strip()  # Remove "ai "
                
                if not question:
                    response = "What would you like me to help with? I'm powered by HYPER AI with swarm intelligence, 50+ expert modules, neural networks, predictive analytics, and meta-learning!"
                else:
                    # Set provider based on request
                    if 'gpt' in question.lower() or 'openai' in question.lower():
                        self.hyper_ai.set_provider('openai')
                    elif 'gemini' in question.lower() or 'google' in question.lower():
                        self.hyper_ai.set_provider('gemini')
                    elif 'claude' in question.lower():
                        self.hyper_ai.set_provider('claude')
                    elif 'deepseek' in question.lower():
                        self.hyper_ai.set_provider('deepseek')
                    
                    # Use HYPER AI agent for quantum-level intelligence
                    response = self.hyper_ai.hyper_chat(question)
            except Exception as e:
                response = f"AI Chat Error: {str(e)}"
        
        # ═══════════════════════════════════════════════════════════
        # SMART HOME COMMANDS
        # ═══════════════════════════════════════════════════════════
        elif any(cmd in tl for cmd in ["turn on", "turn off", "switch on", "switch off", 
                                        "light", "fan", "ac", "temperature",
                                        "smart home", "all off", "all on"]):
            try:
                from jarvis_smart_home import SmartHomeController
                if not hasattr(self, 'smart_home'):
                    self.smart_home = SmartHomeController()
                
                response = self.smart_home.execute_command(text)
            except Exception as e:
                response = f"Smart Home Error: {str(e)}"
        
        # ═══════════════════════════════════════════════════════════
        # MOBILE PHONE CONTROL COMMANDS
        # ═══════════════════════════════════════════════════════════
        elif any(cmd in tl for cmd in ["phone", "mobile", "android", "connect phone",
                                        "battery", "screenshot", "apps", "sms",
                                        "wifi", "bluetooth", "volume", "brightness",
                                        "reboot phone", "phone status"]):
            try:
                from jarvis_mobile_controller import MobileController
                if not hasattr(self, 'mobile_ctrl'):
                    self.mobile_ctrl = MobileController()
                
                response = self.mobile_ctrl.execute_command(text)
            except Exception as e:
                response = f"Mobile Control Error: {str(e)}"
        
        # ═══════════════════════════════════════════════════════════
        # SHOPPING/ORDER COMMANDS
        # ═══════════════════════════════════════════════════════════
        elif any(cmd in tl for cmd in ["order", "buy", "purchase", "add to cart", 
                                        "view cart", "checkout", "amazon", "flipkart",
                                        "meesho", "mcdonald", "swiggy", "zomato",
                                        "blinkit", "myntra", "ajio", "domino", "kfc",
                                        "search", "compare price", "track order",
                                        "my orders", "open amazon", "open flipkart"]):
            try:
                from jarvis_realtime_orders import RealTimeOrderAssistant
                if not hasattr(self, 'realtime_orders'):
                    self.realtime_orders = RealTimeOrderAssistant()
                
                response = self.realtime_orders.execute_order_command(text)
            except Exception as e:
                response = f"Order Assistant Error: {str(e)}"
        
        # ═══════════════════════════════════════════════════════════
        # PHYSICAL DEVICE COMMANDS
        # ═══════════════════════════════════════════════════════════
        elif any(cmd in tl for cmd in ["led", "servo", "motor", "relay", "buzzer",
                                        "arduino", "sensor", "temperature sensor",
                                        "humidity", "distance sensor"]):
            try:
                from jarvis_device_control import PhysicalDeviceController
                if not hasattr(self, 'device_ctrl'):
                    self.device_ctrl = PhysicalDeviceController()
                
                response = self.device_ctrl.execute_device_command(text)
            except Exception as e:
                response = f"Device Control Error: {str(e)}"
        
        # ═══════════════════════════════════════════════════════════
        # EXISTING COMMANDS
        # ═══════════════════════════════════════════════════════════
        elif self.has_engine and self.engine:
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
                response = f"Error processing command: {str(e)}"
        else:
            if "hello" in tl or "hi" in tl:
                response = "Hello sir. How may I assist you today?"
            elif "time" in tl:
                response = f"The current time is {time.strftime('%H:%M:%S')}"
            elif "date" in tl:
                response = f"Today's date is {time.strftime('%B %d, %Y')}"
            elif "help" in tl:
                response = """Available commands:
- AI Chat: 'ask [question]' or 'chat [question]'
- AI Providers: 'chat gpt [question]', 'chat gemini [question]', 'chat deepseek [question]'
- AI Sessions: 'new session', 'list sessions', 'switch session [num]', 'search [keyword]'
- AI Modes: 'set mode expert', 'set mode creative', 'set mode friendly'
- Smart Home: 'turn on lights', 'set AC to 22', 'status all'
- Mobile Control: 'connect phone', 'battery', 'screenshot', 'phone status'
- Mobile Apps: 'list apps', 'volume up/down', 'wifi on/off', 'brightness max'
- Orders: 'order iPhone from Amazon', 'search pizza on Swiggy'
- Shopping: 'compare prices for laptop', 'track order', 'checkout'
- Apps: Amazon, Flipkart, Blinkit, Myntra, Swiggy, Zomato, McDonald's
- Devices: 'led on', 'servo 90', 'read temperature'
- Basic: time, date, status, exit"""
            elif "status" in tl:
                m = _metrics.snapshot()
                response = f"CPU: {m['cpu']:.1f}%, Memory: {m['mem']:.1f}%, Network: {m['net']:.1f} MB/s"
            elif "exit" in tl or "quit" in tl:
                response = "Shutting down. Goodbye sir."
                QTimer.singleShot(1000, self.close)
            else:
                response = f"I understand you said: {text}. Type 'help' for all commands."

        self.log.append_log(f"J.A.R.V.I.S.: {response}")
        self.arc_reactor.speaking = True
        speak(response, on_done=self._stop_speaking)

    def _stop_speaking(self):
        self.arc_reactor.speaking = False
        self.arc_reactor.listening = False

    def closeEvent(self, event):
        """Close all child windows on exit"""
        windows_to_close = [
            'desktop_window', 'file_manager_window', 'system_monitor_window',
            'todo_window', 'calculator_window', 'clipboard_window', 'weather_window',
            'appstore_window', 'browser_window', 'holographic_window'
        ]
        for window_name in windows_to_close:
            try:
                window = getattr(self, window_name, None)
                if window:
                    window.close()
            except Exception:
                pass
        
        # Stop wake word detector
        if self.wake_detector and self.wake_word_active:
            try:
                self.wake_detector.stop()
            except Exception:
                pass
        
        super().closeEvent(event)


# ═══════════════════════════════════════════════════════════════
# BOOT SPLASH SCREEN
# ═══════════════════════════════════════════════════════════════
class JarvisSplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(600, 400)
        self._tick = 0
        self._progress = 0.0
        self._phase = 0  # 0=init, 1=loading, 2=done
        self._texts = [
            "INITIALIZING NEURAL NETWORK...",
            "LOADING COMBAT PROTOCOLS...",
            "CALIBRATING HUD SYSTEMS...",
            "CONNECTING TO STARK SERVERS...",
            "LOADING VOICE MODULE...",
            "SYNCING DATABASES...",
            "ACTIVATING ARC REACTOR...",
            "ALL SYSTEMS OPERATIONAL",
        ]
        self._current_text = self._texts[0]
        self._text_idx = 0

        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(30)

    def _step(self):
        self._tick += 1
        self._progress = min(100, self._progress + 0.8)

        idx = int(self._progress / 100 * len(self._texts))
        if idx < len(self._texts):
            self._text_idx = idx
            self._current_text = self._texts[idx]

        self.update()

        if self._progress >= 100:
            self._phase = 2
            if self._tick % 50 == 0:
                self.close()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()
        cx, cy = W / 2, H / 2

        # Background
        p.fillRect(self.rect(), qcol(C.BG))

        # Arc reactor (small)
        r = 60
        breath = 1.0 + 0.05 * math.sin(self._tick * 0.1)
        core_r = int(r * 0.3 * breath)

        # Halo
        for i in range(8):
            hr = r * (1.5 - i * 0.08)
            a = max(0, min(255, int(60 * (1 - i / 8))))
            p.setPen(QPen(qcol(C.PRI, a), 1.5))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawEllipse(QRectF(cx - hr, cy - hr - 30, hr * 2, hr * 2))

        # Core
        core_grad = QRadialGradient(cx, cy - 30, core_r)
        core_grad.setColorAt(0, qcol(C.WHITE, 240))
        core_grad.setColorAt(0.4, qcol(C.PRI))
        core_grad.setColorAt(1, qcol(C.PRI, 0))
        p.setBrush(QBrush(core_grad))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(QRectF(cx - core_r, cy - 30 - core_r, core_r * 2, core_r * 2))

        # JARVIS text
        p.setPen(QPen(qcol(C.PRI), 1))
        p.setFont(QFont("Consolas", 22, QFont.Weight.Bold))
        p.drawText(QRectF(0, cy + 50, W, 30), Qt.AlignmentFlag.AlignCenter, "J.A.R.V.I.S.")

        # Version
        p.setFont(QFont("Consolas", 9))
        p.setPen(QPen(qcol(C.TEXT_DIM), 1))
        p.drawText(QRectF(0, cy + 80, W, 20), Qt.AlignmentFlag.AlignCenter, "VIRTUAL OS v6.0")

        # Loading bar
        bar_w = 300
        bar_h = 4
        bar_x = (W - bar_w) / 2
        bar_y = cy + 120

        p.setBrush(QBrush(qcol(C.BAR_BG)))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRoundedRect(QRectF(bar_x, bar_y, bar_w, bar_h), 2, 2)

        fill_w = int(bar_w * self._progress / 100)
        if fill_w > 0:
            grad = QLinearGradient(bar_x, bar_y, bar_x + fill_w, bar_y)
            grad.setColorAt(0, qcol(C.PRI))
            grad.setColorAt(1, qcol(C.PRI_BRIGHT))
            p.setBrush(QBrush(grad))
            p.drawRoundedRect(QRectF(bar_x, bar_y, fill_w, bar_h), 2, 2)

        # Status text
        p.setFont(QFont("Consolas", 8))
        p.setPen(QPen(qcol(C.TEXT_DIM), 1))
        p.drawText(QRectF(0, bar_y + 12, W, 16), Qt.AlignmentFlag.AlignCenter, self._current_text)

        # Percentage
        p.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        p.setPen(QPen(qcol(C.PRI), 1))
        p.drawText(QRectF(0, bar_y + 30, W, 16), Qt.AlignmentFlag.AlignCenter, f"{self._progress:.0f}%")


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setWindowIcon(QIcon(build_jarvis_logo_pixmap(128)))

    # Show splash screen
    splash = JarvisSplashScreen()
    splash.show()
    app.processEvents()

    # Wait for splash to finish
    start_time = time.time()
    while time.time() - start_time < 3.5:
        app.processEvents()
        time.sleep(0.01)

    splash.close()

    # Show main window
    window = JarvisUltimateMainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
