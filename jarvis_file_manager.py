"""
J.A.R.V.I.S. HACKER FILE MANAGER - Cyberpunk Windows Explorer
Matrix-style grid | Glowing borders | Animated scan lines | Terminal aesthetics
Full file operations | Directory tree | File preview | Encryption | Integrated with JARVIS
"""

import os, sys, time, json, hashlib, shutil, threading, platform, subprocess
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

try:
    from PyQt6.QtCore import (
        QEasingCurve, QRectF, QSize, Qt, QTimer, QPointF, pyqtSignal,
        QPropertyAnimation, QSortFilterProxyModel, QElapsedTimer,
    )
    from PyQt6.QtGui import (
        QBrush, QColor, QFont, QIcon, QLinearGradient, QPainter, QPen, QPixmap,
        QRadialGradient, QConicalGradient, QPainterPath, QFontMetrics,
        QAction, QKeySequence, QFileSystemModel, QShortcut, QKeySequence,
    )
    from PyQt6.QtWidgets import (
        QApplication, QFrame, QHBoxLayout, QLabel, QLineEdit,
        QMainWindow, QPushButton, QScrollArea, QSizePolicy, QTextEdit,
        QVBoxLayout, QWidget, QProgressBar, QFileDialog, QComboBox,
        QSplashScreen, QGraphicsDropShadowEffect, QStackedWidget,
        QTreeWidget, QTreeWidgetItem, QTableWidget, QTableWidgetItem,
        QHeaderView, QAbstractItemView, QMenu, QToolBar, QSplitter,
        QInputDialog, QMessageBox, QToolButton, QSizePolicy as QSP,
    )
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

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


# ═══════════════════════════════════════════════════════════════
# COLOR THEME - Hacker Cyberpunk
# ═══════════════════════════════════════════════════════════════
class HC:
    BG          = "#000a0e"
    BG_DARK     = "#000507"
    PANEL       = "#010d14"
    PANEL2      = "#011520"
    PANEL_GLASS = "#0a1a24"
    BORDER      = "#0d3347"
    BORDER_B    = "#1a5c7a"
    BORDER_A    = "#0f4060"
    PRI         = "#00d4ff"
    PRI_DIM     = "#007a99"
    PRI_GHO     = "#001f2e"
    PRI_BRIGHT  = "#40e8ff"
    ACC         = "#ff6b00"
    ACC2        = "#ffcc00"
    ACC_GLOW    = "#ff8c33"
    GREEN       = "#00ff88"
    GREEN_D     = "#00aa55"
    GREEN_GLOW  = "#33ffaa"
    RED         = "#ff3355"
    RED_GLOW    = "#ff5577"
    MUTED_C     = "#ff3366"
    TEXT        = "#8ffcff"
    TEXT_DIM    = "#3a8a9a"
    TEXT_MED    = "#5ab8cc"
    WHITE       = "#d8f8ff"
    DARK        = "#000d14"
    BAR_BG      = "#011520"
    MATRIX      = "#00ff41"
    MATRIX_DIM  = "#005500"
    HACKER_BG   = "#000c10"
    SCAN_LINE   = "#00d4ff"
    TERMINAL_BG = "#000a0f"
    TERMINAL_FG = "#00ff88"
    DANGER      = "#ff0040"


def qcol(h: str, a: int = 255) -> QColor:
    c = QColor(h)
    c.setAlpha(a)
    return c


# ═══════════════════════════════════════════════════════════════
# FILE TYPE ICON GENERATOR - Draw cyberpunk style icons
# ═══════════════════════════════════════════════════════════════
FILE_TYPE_COLORS = {
    "folder":   HC.PRI,
    "py":       HC.GREEN,
    "js":       HC.ACC2,
    "ts":       HC.PRI,
    "html":     HC.ACC,
    "css":      HC.MUTED_C,
    "json":     HC.ACC2,
    "xml":      HC.ACC,
    "txt":      HC.TEXT_DIM,
    "md":       HC.TEXT_MED,
    "pdf":      HC.RED,
    "doc":      HC.PRI,
    "docx":     HC.PRI,
    "xls":      HC.GREEN,
    "xlsx":     HC.GREEN,
    "ppt":      HC.ACC,
    "pptx":     HC.ACC,
    "jpg":      HC.ACC_GLOW,
    "jpeg":     HC.ACC_GLOW,
    "png":      HC.ACC_GLOW,
    "gif":      HC.ACC,
    "bmp":      HC.ACC,
    "svg":      HC.ACC2,
    "mp3":      HC.MUTED_C,
    "wav":      HC.MUTED_C,
    "mp4":      HC.ACC2,
    "avi":      HC.ACC2,
    "mkv":      HC.ACC2,
    "mov":      HC.ACC2,
    "zip":      HC.TEXT_MED,
    "rar":      HC.TEXT_MED,
    "7z":       HC.TEXT_MED,
    "tar":      HC.TEXT_MED,
    "gz":       HC.TEXT_MED,
    "exe":      HC.RED,
    "msi":      HC.RED,
    "bat":      HC.RED,
    "cmd":      HC.RED,
    "ps1":      HC.PRI_BRIGHT,
    "sh":       HC.GREEN,
    "sql":      HC.PRI,
    "db":       HC.PRI,
    "log":      HC.TEXT_DIM,
    "cfg":      HC.TEXT_MED,
    "ini":      HC.TEXT_MED,
    "yaml":     HC.TEXT_MED,
    "yml":      HC.TEXT_MED,
    "toml":     HC.TEXT_MED,
    "env":      HC.GREEN,
    "key":      HC.ACC2,
    "pem":      HC.ACC2,
    "crt":      HC.ACC2,
    "dll":      HC.RED,
    "sys":      HC.RED,
    "iso":      HC.ACC,
    "img":      HC.ACC,
    "vmdk":     HC.ACC,
    "default":  HC.PRI_DIM,
}


def get_file_type_color(path: Path) -> str:
    if path.is_dir():
        return FILE_TYPE_COLORS["folder"]
    return FILE_TYPE_COLORS.get(path.suffix.lstrip(".").lower(), FILE_TYPE_COLORS["default"])


def get_file_icon_pixmap(ext: str, is_dir: bool = False, size: int = 32) -> QPixmap:
    pix = QPixmap(size, size)
    pix.fill(Qt.GlobalColor.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    color = FILE_TYPE_COLORS.get("folder" if is_dir else ext.lstrip(".").lower(), FILE_TYPE_COLORS["default"])
    col = qcol(color)

    if is_dir:
        # Folder icon - cyberpunk style
        p.setPen(QPen(col, 1.5))
        p.setBrush(QBrush(qcol(color, 40)))
        p.drawRoundedRect(QRectF(2, 6, size-4, size-10), 2, 2)
        p.setBrush(QBrush(qcol(color, 70)))
        p.drawRect(QRectF(2, 4, size//2, 4))
        # Glow dot
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(qcol(color, 180)))
        p.drawEllipse(QPointF(size*0.7, size*0.55), 2, 2)
    else:
        # File icon - cyberpunk style
        p.setPen(QPen(col, 1.5))
        p.setBrush(QBrush(qcol(color, 25)))
        # Main rect with corner fold
        path = QPainterPath()
        w, h = size - 6, size - 6
        x, y = 3, 3
        fold = 7
        path.moveTo(x, y)
        path.lineTo(x + w - fold, y)
        path.lineTo(x + w, y + fold)
        path.lineTo(x + w, y + h)
        path.lineTo(x, y + h)
        path.closeSubpath()
        p.drawPath(path)
        # Corner fold
        p.setBrush(QBrush(qcol(color, 60)))
        p.setPen(QPen(col, 1))
        fold_path = QPainterPath()
        fold_path.moveTo(x + w - fold, y)
        fold_path.lineTo(x + w, y + fold)
        fold_path.lineTo(x + w - fold, y + fold)
        fold_path.closeSubpath()
        p.drawPath(fold_path)
        # Extension text
        if ext:
            p.setPen(QPen(col, 1))
            p.setFont(QFont("Consolas", max(5, size//7), QFont.Weight.Bold))
            txt = ext.lstrip(".")[:3].upper()
            p.drawText(QRectF(x+1, y + h*0.5, w-2, h*0.45), Qt.AlignmentFlag.AlignCenter, txt)

    p.end()
    return pix


# ═══════════════════════════════════════════════════════════════
# ANIMATED SCAN BACKGROUND
# ═══════════════════════════════════════════════════════════════
class HackerBackground(QWidget):
    """Animated cyberpunk background with grid, scan lines, and matrix rain."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self._tick = 0
        self._scan_y = 0.0
        self._matrix_cols = []
        self._tmr = QTimer(self)
        self._tmr.timeout.connect(self._step)
        self._tmr.start(50)

    def _step(self):
        self._tick += 1
        self._scan_y = (self._scan_y + 1.5) % max(1, self.height())
        if self._tick % 8 == 0 and len(self._matrix_cols) < 18:
            import random
            self._matrix_cols.append({
                "x": random.randint(0, max(1, self.width())),
                "y": -random.randint(0, 60),
                "speed": random.uniform(1.5, 5),
                "chars": "".join(random.choice("01アイウエオカキクケコ") for _ in range(random.randint(4, 14))),
                "alpha": random.randint(60, 160),
            })
        new_cols = []
        for c in self._matrix_cols:
            c["y"] += c["speed"]
            if c["y"] < self.height() + 100:
                new_cols.append(c)
        self._matrix_cols = new_cols[-18:]
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        W, H = self.width(), self.height()

        # Deep background
        grad = QLinearGradient(0, 0, 0, H)
        grad.setColorAt(0.0, qcol(HC.BG_DARK))
        grad.setColorAt(0.5, qcol(HC.HACKER_BG))
        grad.setColorAt(1.0, qcol(HC.BG_DARK))
        p.fillRect(self.rect(), QBrush(grad))

        # Grid
        p.setPen(QPen(qcol(HC.PRI_GHO, 30), 1))
        for x in range(0, W, 60):
            p.drawLine(x, 0, x, H)
        for y in range(0, H, 60):
            p.drawLine(0, y, W, y)

        # Matrix rain columns
        p.setFont(QFont("Consolas", 8))
        for c in self._matrix_cols:
            for i, ch in enumerate(c["chars"]):
                alpha = max(0, c["alpha"] - i * 12)
                p.setPen(QPen(qcol(HC.MATRIX, alpha), 1))
                p.drawText(int(c["x"]), int(c["y"] + i * 12), ch)

        # Scan line
        scan_grad = QLinearGradient(0, self._scan_y - 2, 0, self._scan_y + 2)
        scan_grad.setColorAt(0, qcol(HC.SCAN_LINE, 0))
        scan_grad.setColorAt(0.5, qcol(HC.SCAN_LINE, 35))
        scan_grad.setColorAt(1, qcol(HC.SCAN_LINE, 0))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(scan_grad))
        p.drawRect(0, int(self._scan_y) - 2, W, 4)

        # Corner hex decorations
        p.setPen(QPen(qcol(HC.PRI, 40), 1))
        p.setFont(QFont("Consolas", 7))
        p.drawText(6, 12, f"0x{self._tick:04X}")
        p.drawText(W - 70, 12, f"SYS:{platform.node()[:8]}")
        p.end()


# ═══════════════════════════════════════════════════════════════
# HACKER BUTTON
# ═══════════════════════════════════════════════════════════════
class HackerButton(QPushButton):
    def __init__(self, text, color=HC.PRI, parent=None):
        super().__init__(text, parent)
        self.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        self.setFixedHeight(28)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._color = color
        self.setStyleSheet(f"""
            QPushButton {{
                background: transparent;
                color: {color};
                border: 1px solid {color};
                border-radius: 3px;
                padding: 0 10px;
            }}
            QPushButton:hover {{
                background: {HC.PRI_GHO};
                border: 1px solid {color};
                color: {HC.WHITE};
            }}
            QPushButton:pressed {{
                background: {color};
                color: {HC.BG};
            }}
        """)


# ═══════════════════════════════════════════════════════════════
# CYBER PATH BAR - Breadcrumb-style navigation
# ═══════════════════════════════════════════════════════════════
class CyberPathBar(QWidget):
    pathChanged = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(38)
        self._path = str(Path.home())
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(4)

        # Icon
        icon_label = QLabel()
        icon_label.setPixmap(get_file_icon_pixmap("", is_dir=True, size=20))
        icon_label.setFixedSize(20, 20)
        layout.addWidget(icon_label)

        # Path display / editor
        self._display = QLabel()
        self._display.setFont(QFont("Consolas", 9))
        self._display.setStyleSheet(f"color: {HC.PRI_BRIGHT}; background: transparent;")
        self._display.setCursor(Qt.CursorShape.IBeamCursor)
        self._display.mousePressEvent = lambda e: self._start_edit() if e.button() == Qt.MouseButton.LeftButton else None
        layout.addWidget(self._display, stretch=1)

        self._editor = QLineEdit()
        self._editor.setFont(QFont("Consolas", 9))
        self._editor.setStyleSheet(f"""
            QLineEdit {{
                background: {HC.TERMINAL_BG};
                color: {HC.TERMINAL_FG};
                border: 1px solid {HC.BORDER_B};
                border-radius: 3px;
                padding: 4px 8px;
            }}
            QLineEdit:focus {{
                border: 1px solid {HC.PRI};
            }}
        """)
        self._editor.returnPressed.connect(self._submit_path)
        self._editor.hide()
        layout.addWidget(self._editor, stretch=1)

        self._go_btn = HackerButton("GO", HC.GREEN)
        self._go_btn.setFixedWidth(34)
        self._go_btn.clicked.connect(self._go_clicked)
        layout.addWidget(self._go_btn)

        self._up_btn = HackerButton("^", HC.ACC2)
        self._up_btn.setFixedWidth(28)
        self._up_btn.clicked.connect(self._go_up)
        layout.addWidget(self._up_btn)

        self._refresh_path_display()

    def path(self):
        return self._path

    def set_path(self, p):
        self._path = str(p)
        self._refresh_path_display()

    def _refresh_path_display(self):
        # Cyberpunk styled path with > separators
        parts = Path(self._path).parts
        if not parts:
            display = self._path
        else:
            display = " > ".join(parts)
        self._display.setText(f"  {display}")
        self._editor.setText(self._path)

    def _start_edit(self):
        self._display.hide()
        self._editor.show()
        self._editor.setFocus()
        self._editor.selectAll()

    def _submit_path(self):
        text = self._editor.text().strip()
        if text and Path(text).exists():
            self._path = text
            self._refresh_path_display()
            self.pathChanged.emit(self._path)
        self._editor.hide()
        self._display.show()

    def _go_clicked(self):
        self._start_edit()

    def _go_up(self):
        parent = str(Path(self._path).parent)
        if parent != self._path:
            self._path = parent
            self._refresh_path_display()
            self.pathChanged.emit(self._path)


# ═══════════════════════════════════════════════════════════════
# DIRECTORY TREE SIDEBAR
# ═══════════════════════════════════════════════════════════════
class DirectoryTree(QWidget):
    dirSelected = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(220)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(4)

        # Title
        title = QLabel("NAVIGATION")
        title.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {HC.ACC2}; background: transparent; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Quick access
        quick_frame = QFrame()
        quick_frame.setStyleSheet(f"""
            QFrame {{
                background: {HC.PANEL};
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        quick_layout = QVBoxLayout(quick_frame)
        quick_layout.setContentsMargins(6, 6, 6, 6)
        quick_layout.setSpacing(2)

        quick_title = QLabel("QUICK ACCESS")
        quick_title.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        quick_title.setStyleSheet(f"color: {HC.PRI}; background: transparent; border: none;")
        quick_layout.addWidget(quick_title)

        home = Path.home()
        quick_items = [
            ("Home", str(home)),
            ("Desktop", str(home / "Desktop")),
            ("Documents", str(home / "Documents")),
            ("Downloads", str(home / "Downloads")),
            ("Pictures", str(home / "Pictures")),
            ("Music", str(home / "Music")),
            ("Videos", str(home / "Videos")),
            ("C:\\", "C:\\"),
        ]
        for name, path in quick_items:
            if Path(path).exists() or name == "C:\\":
                btn = HackerButton(name, HC.PRI if name != "C:\\" else HC.ACC)
                btn.setStyleSheet(btn.styleSheet() + "QPushButton { text-align: left; padding-left: 12px; }")
                btn.clicked.connect(lambda checked, p=path: self.dirSelected.emit(p))
                quick_layout.addWidget(btn)

        layout.addWidget(quick_frame)

        # Drives
        drives_frame = QFrame()
        drives_frame.setStyleSheet(f"""
            QFrame {{
                background: {HC.PANEL};
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        drives_layout = QVBoxLayout(drives_frame)
        drives_layout.setContentsMargins(6, 6, 6, 6)
        drives_layout.setSpacing(2)

        drives_title = QLabel("DRIVES")
        drives_title.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        drives_title.setStyleSheet(f"color: {HC.ACC}; background: transparent; border: none;")
        drives_layout.addWidget(drives_title)

        if sys.platform == "win32":
            for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
                drive = f"{letter}:\\"
                if Path(drive).exists():
                    btn = HackerButton(f"[{letter}:]", HC.GREEN)
                    btn.setStyleSheet(btn.styleSheet() + "QPushButton { text-align: left; padding-left: 12px; }")
                    try:
                        usage = shutil.disk_usage(drive)
                        free_gb = usage.free // (1024**3)
                        total_gb = usage.total // (1024**3)
                        btn.setToolTip(f"{free_gb}GB free / {total_gb}GB")
                    except:
                        pass
                    btn.clicked.connect(lambda checked, d=drive: self.dirSelected.emit(d))
                    drives_layout.addWidget(btn)

        layout.addWidget(drives_frame)

        # JARVIS data
        jarvis_frame = QFrame()
        jarvis_frame.setStyleSheet(f"""
            QFrame {{
                background: {HC.PANEL};
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        jarvis_layout = QVBoxLayout(jarvis_frame)
        jarvis_layout.setContentsMargins(6, 6, 6, 6)
        jarvis_layout.setSpacing(2)

        jarvis_title = QLabel("J.A.R.V.I.S.")
        jarvis_title.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        jarvis_title.setStyleSheet(f"color: {HC.MUTED_C}; background: transparent; border: none;")
        jarvis_layout.addWidget(jarvis_title)

        data_dir = str(DATA_DIR)
        btn = HackerButton("Data Folder", HC.MUTED_C)
        btn.setStyleSheet(btn.styleSheet() + "QPushButton { text-align: left; padding-left: 12px; }")
        btn.clicked.connect(lambda checked, p=data_dir: self.dirSelected.emit(p))
        jarvis_layout.addWidget(btn)

        proj_dir = str(BASE_DIR)
        btn2 = HackerButton("Project Root", HC.ACC2)
        btn2.setStyleSheet(btn2.styleSheet() + "QPushButton { text-align: left; padding-left: 12px; }")
        btn2.clicked.connect(lambda checked, p=proj_dir: self.dirSelected.emit(p))
        jarvis_layout.addWidget(btn2)

        layout.addWidget(jarvis_frame)
        layout.addStretch(1)

        # System info
        sys_label = QLabel(f"OS: {platform.system()}\n{platform.machine()}")
        sys_label.setFont(QFont("Consolas", 7))
        sys_label.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent; border: none;")
        layout.addWidget(sys_label)


# ═══════════════════════════════════════════════════════════════
# FILE TABLE - Main file listing
# ═══════════════════════════════════════════════════════════════
class FileTable(QTableWidget):
    fileActivated = pyqtSignal(str)
    fileContextMenu = pyqtSignal(str, object)  # path, event

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(5)
        self.setHorizontalHeaderLabels(["", "NAME", "SIZE", "TYPE", "MODIFIED"])
        self.horizontalHeader().setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        self.horizontalHeader().setStyleSheet(f"""
            QHeaderView::section {{
                background: {HC.PANEL};
                color: {HC.PRI};
                border: 1px solid {HC.BORDER};
                padding: 4px;
                font-size: 8px;
            }}
        """)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(26)
        self.setShowGrid(False)
        self.setAlternatingRowColors(True)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)
        self.setStyleSheet(f"""
            QTableWidget {{
                background: {HC.TERMINAL_BG};
                color: {HC.TEXT};
                border: 1px solid {HC.BORDER};
                border-radius: 4px;
                gridline-color: {HC.BORDER};
                selection-background-color: {HC.PRI_GHO};
                selection-color: {HC.PRI_BRIGHT};
                alternate-background-color: {qcol(HC.PANEL, 200).name()};
            }}
            QTableWidget::item {{
                padding: 2px 6px;
                border-bottom: 1px solid {qcol(HC.BORDER, 80).name()};
            }}
            QTableWidget::item:hover {{
                background: {HC.PRI_GHO};
            }}
            QScrollBar:vertical {{
                background: {HC.BG};
                width: 8px;
                border: none;
            }}
            QScrollBar::handle:vertical {{
                background: {HC.BORDER_B};
                border-radius: 4px;
                min-height: 20px;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                background: {HC.BG};
                height: 8px;
                border: none;
            }}
            QScrollBar::handle:horizontal {{
                background: {HC.BORDER_B};
                border-radius: 4px;
                min-width: 20px;
            }}
        """)

        # Column widths
        self.setColumnWidth(0, 30)
        self.setColumnWidth(1, 300)
        self.setColumnWidth(2, 90)
        self.setColumnWidth(3, 80)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)

        self._current_dir = str(Path.home())
        self.cellDoubleClicked.connect(self._on_double_click)

    def current_dir(self):
        return self._current_dir

    def load_directory(self, dir_path):
        dir_path = str(dir_path)
        if not Path(dir_path).is_dir():
            return
        self._current_dir = dir_path
        self.setRowCount(0)

        path = Path(dir_path)
        entries = []

        # Parent dir entry
        parent = path.parent
        if parent != path:
            entries.append(("..", parent, True, 0, ""))

        try:
            items = sorted(path.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
        except PermissionError:
            items = []

        for item in items:
            try:
                is_dir = item.is_dir()
                size = 0
                mtime = ""
                ftype = "DIR" if is_dir else item.suffix.upper().lstrip(".") or "FILE"
                if not is_dir:
                    try:
                        size = item.stat().st_size
                        ts = datetime.fromtimestamp(item.stat().st_mtime)
                        mtime = ts.strftime("%Y-%m-%d %H:%M")
                    except:
                        mtime = "----"
                else:
                    try:
                        ts = datetime.fromtimestamp(item.stat().st_mtime)
                        mtime = ts.strftime("%Y-%m-%d %H:%M")
                    except:
                        mtime = "----"
                entries.append((item.name, str(item), is_dir, size, mtime, ftype))
            except:
                continue

        self.setRowCount(len(entries))
        for row, entry in enumerate(entries):
            if len(entry) == 5:
                name, full_path, is_dir, size, mtime = entry
                ftype = "DIR" if is_dir else Path(name).suffix.upper().lstrip(".") or "FILE"
            else:
                name, full_path, is_dir, size, mtime, ftype = entry

            # Icon column
            ext = Path(name).suffix if not is_dir else ""
            icon_item = QTableWidgetItem()
            icon_item.setIcon(QIcon(get_file_icon_pixmap(ext, is_dir, 20)))
            icon_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.setItem(row, 0, icon_item)

            # Name
            color = HC.PRI_BRIGHT if is_dir else get_file_type_color(Path(name))
            name_item = QTableWidgetItem(name)
            name_item.setFont(QFont("Consolas", 9))
            name_item.setForeground(QBrush(qcol(color)))
            name_item.setData(Qt.ItemDataRole.UserRole, full_path)
            name_item.setData(Qt.ItemDataRole.UserRole + 1, is_dir)
            self.setItem(row, 1, name_item)

            # Size
            size_text = "" if is_dir else self._format_size(size)
            size_item = QTableWidgetItem(size_text)
            size_item.setFont(QFont("Consolas", 8))
            size_item.setForeground(QBrush(qcol(HC.TEXT_DIM)))
            size_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.setItem(row, 2, size_item)

            # Type
            type_item = QTableWidgetItem(ftype)
            type_item.setFont(QFont("Consolas", 8))
            type_color = HC.PRI if is_dir else FILE_TYPE_COLORS.get(Path(name).suffix.lstrip(".").lower(), HC.TEXT_DIM)
            type_item.setForeground(QBrush(qcol(type_color)))
            self.setItem(row, 3, type_item)

            # Modified
            mod_item = QTableWidgetItem(mtime)
            mod_item.setFont(QFont("Consolas", 8))
            mod_item.setForeground(QBrush(qcol(HC.TEXT_DIM)))
            self.setItem(row, 4, mod_item)

    def _format_size(self, size):
        if size >= 1024**3:
            return f"{size/(1024**3):.1f} GB"
        elif size >= 1024**2:
            return f"{size/(1024**2):.1f} MB"
        elif size >= 1024:
            return f"{size/1024:.1f} KB"
        return f"{size} B"

    def _on_double_click(self, row, col):
        item = self.item(row, 1)
        if item:
            path = item.data(Qt.ItemDataRole.UserRole)
            is_dir = item.data(Qt.ItemDataRole.UserRole + 1)
            if is_dir:
                self.load_directory(path)
            else:
                self.fileActivated.emit(path)

    def _on_context_menu(self, pos):
        item = self.itemAt(pos)
        if item:
            row = item.row()
            name_item = self.item(row, 1)
            if name_item:
                path = name_item.data(Qt.ItemDataRole.UserRole)
                self.fileContextMenu.emit(path, self.viewport().mapToGlobal(pos))

    def get_selected_paths(self):
        paths = []
        for item in self.selectedItems():
            row = item.row()
            name_item = self.item(row, 1)
            if name_item:
                p = name_item.data(Qt.ItemDataRole.UserRole)
                if p:
                    paths.append(p)
        return list(set(paths))


# ═══════════════════════════════════════════════════════════════
# FILE PREVIEW PANEL
# ═══════════════════════════════════════════════════════════════
class FilePreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(280)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)

        # Title
        title = QLabel("PREVIEW")
        title.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {HC.ACC2}; background: transparent; border: none;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # File icon
        self._icon_label = QLabel()
        self._icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._icon_label.setPixmap(get_file_icon_pixmap("", is_dir=True, size=64))
        layout.addWidget(self._icon_label)

        # File info
        self._info_frame = QFrame()
        self._info_frame.setStyleSheet(f"""
            QFrame {{
                background: {HC.PANEL};
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        info_layout = QVBoxLayout(self._info_frame)
        info_layout.setContentsMargins(8, 8, 8, 8)
        info_layout.setSpacing(4)

        self._name_label = QLabel("No file selected")
        self._name_label.setFont(QFont("Consolas", 9, QFont.Weight.Bold))
        self._name_label.setStyleSheet(f"color: {HC.PRI_BRIGHT}; background: transparent; border: none;")
        self._name_label.setWordWrap(True)
        info_layout.addWidget(self._name_label)

        self._path_label = QLabel("")
        self._path_label.setFont(QFont("Consolas", 7))
        self._path_label.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent; border: none;")
        self._path_label.setWordWrap(True)
        info_layout.addWidget(self._path_label)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"color: {HC.BORDER};")
        info_layout.addWidget(sep)

        self._size_label = QLabel("")
        self._size_label.setFont(QFont("Consolas", 8))
        self._size_label.setStyleSheet(f"color: {HC.TEXT_MED}; background: transparent; border: none;")
        info_layout.addWidget(self._size_label)

        self._type_label = QLabel("")
        self._type_label.setFont(QFont("Consolas", 8))
        self._type_label.setStyleSheet(f"color: {HC.GREEN}; background: transparent; border: none;")
        info_layout.addWidget(self._type_label)

        self._modified_label = QLabel("")
        self._modified_label.setFont(QFont("Consolas", 8))
        self._modified_label.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent; border: none;")
        info_layout.addWidget(self._modified_label)

        self._hash_label = QLabel("")
        self._hash_label.setFont(QFont("Consolas", 7))
        self._hash_label.setStyleSheet(f"color: {HC.ACC2}; background: transparent; border: none;")
        self._hash_label.setWordWrap(True)
        info_layout.addWidget(self._hash_label)

        layout.addWidget(self._info_frame)

        # Text preview
        self._preview_title = QLabel("CONTENT")
        self._preview_title.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        self._preview_title.setStyleSheet(f"color: {HC.PRI}; background: transparent; border: none;")
        layout.addWidget(self._preview_title)

        self._preview_text = QTextEdit()
        self._preview_text.setReadOnly(True)
        self._preview_text.setFont(QFont("Consolas", 8))
        self._preview_text.setMaximumHeight(200)
        self._preview_text.setStyleSheet(f"""
            QTextEdit {{
                background: {HC.TERMINAL_BG};
                color: {HC.TERMINAL_FG};
                border: 1px solid {HC.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        layout.addWidget(self._preview_text, stretch=1)

        # Disk usage
        self._disk_frame = QFrame()
        self._disk_frame.setStyleSheet(f"""
            QFrame {{
                background: {HC.PANEL};
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        disk_layout = QVBoxLayout(self._disk_frame)
        disk_layout.setContentsMargins(6, 6, 6, 6)
        disk_layout.setSpacing(2)

        disk_title = QLabel("DISK USAGE")
        disk_title.setFont(QFont("Consolas", 7, QFont.Weight.Bold))
        disk_title.setStyleSheet(f"color: {HC.ACC}; background: transparent; border: none;")
        disk_layout.addWidget(disk_title)

        self._disk_label = QLabel("")
        self._disk_label.setFont(QFont("Consolas", 7))
        self._disk_label.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent; border: none;")
        disk_layout.addWidget(self._disk_label)

        self._disk_bar = QProgressBar()
        self._disk_bar.setFixedHeight(6)
        self._disk_bar.setTextVisible(False)
        self._disk_bar.setStyleSheet(f"""
            QProgressBar {{
                background: {HC.BAR_BG};
                border: 1px solid {HC.BORDER};
                border-radius: 3px;
            }}
            QProgressBar::chunk {{
                background: {HC.GREEN};
                border-radius: 2px;
            }}
        """)
        disk_layout.addWidget(self._disk_bar)

        layout.addWidget(self._disk_frame)

    def show_file(self, path_str):
        path = Path(path_str)
        if not path.exists():
            return

        is_dir = path.is_dir()
        ext = path.suffix if not is_dir else ""
        self._icon_label.setPixmap(get_file_icon_pixmap(ext, is_dir, 64))
        self._name_label.setText(path.name)

        try:
            self._path_label.setText(str(path.parent))
        except:
            self._path_label.setText("")

        if is_dir:
            try:
                count = sum(1 for _ in path.iterdir())
                self._size_label.setText(f"Items: {count}")
            except:
                self._size_label.setText("Access denied")
            self._type_label.setText("DIRECTORY")
            self._hash_label.setText("")
        else:
            try:
                stat = path.stat()
                self._size_label.setText(f"Size: {self._fmt_size(stat.st_size)}")
                self._type_label.setText(f"Type: {ext.upper().lstrip('.') or 'FILE'}")
                self._modified_label.setText(f"Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}")
                # Quick hash for small files
                if stat.st_size < 1024 * 100:  # < 100KB
                    self._compute_hash(path)
                else:
                    self._hash_label.setText(f"SHA256: [file too large]")
            except Exception as e:
                self._size_label.setText("Error reading file")
                self._type_label.setText("")
                self._hash_label.setText("")

        # Text preview for text files
        text_exts = {".txt", ".py", ".js", ".ts", ".html", ".css", ".json", ".xml",
                     ".md", ".yaml", ".yml", ".toml", ".cfg", ".ini", ".sh", ".bat",
                     ".cmd", ".ps1", ".log", ".csv", ".env", ".gitignore", ".sql",
                     ".c", ".cpp", ".h", ".hpp", ".java", ".rs", ".go", ".rb",
                     ".php", ".swift", ".kt", ".dart", ".lua", ".r", ".m"}
        if not is_dir and ext.lower() in text_exts:
            try:
                content = path.read_text(encoding="utf-8", errors="replace")[:3000]
                self._preview_text.setPlainText(content)
            except:
                self._preview_text.setPlainText("[Cannot read file]")
        else:
            self._preview_text.setPlainText("[No text preview available]" if not is_dir else "[Directory]")

        # Disk usage
        try:
            usage = shutil.disk_usage(path.anchor if sys.platform == "win32" else "/")
            free = usage.free // (1024**3)
            total = usage.total // (1024**3)
            used = usage.used // (1024**3)
            pct = int(usage.used * 100 / usage.total)
            self._disk_label.setText(f"{used}GB used / {total}GB total ({free}GB free)")
            self._disk_bar.setValue(pct)
            if pct > 90:
                self._disk_bar.setStyleSheet(f"""
                    QProgressBar {{ background: {HC.BAR_BG}; border: 1px solid {HC.BORDER}; border-radius: 3px; }}
                    QProgressBar::chunk {{ background: {HC.RED}; border-radius: 2px; }}
                """)
            elif pct > 70:
                self._disk_bar.setStyleSheet(f"""
                    QProgressBar {{ background: {HC.BAR_BG}; border: 1px solid {HC.BORDER}; border-radius: 3px; }}
                    QProgressBar::chunk {{ background: {HC.ACC}; border-radius: 2px; }}
                """)
            else:
                self._disk_bar.setStyleSheet(f"""
                    QProgressBar {{ background: {HC.BAR_BG}; border: 1px solid {HC.BORDER}; border-radius: 3px; }}
                    QProgressBar::chunk {{ background: {HC.GREEN}; border-radius: 2px; }}
                """)
        except:
            self._disk_label.setText("N/A")

    def _fmt_size(self, size):
        if size >= 1024**3: return f"{size/(1024**3):.1f} GB"
        elif size >= 1024**2: return f"{size/(1024**2):.1f} MB"
        elif size >= 1024: return f"{size/1024:.1f} KB"
        return f"{size} B"

    def _compute_hash(self, path):
        def _hash():
            try:
                h = hashlib.sha256(path.read_bytes()).hexdigest()
                self._hash_label.setText(f"SHA256: {h[:32]}...")
            except:
                self._hash_label.setText("SHA256: [error]")
        threading.Thread(target=_hash, daemon=True).start()


# ═══════════════════════════════════════════════════════════════
# TERMINAL PANEL - Embedded terminal output
# ═══════════════════════════════════════════════════════════════
class TerminalPanel(QWidget):
    commandEntered = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(140)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(4, 2, 4, 4)
        layout.setSpacing(2)

        header = QHBoxLayout()
        title = QLabel("TERMINAL")
        title.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {HC.GREEN}; background: transparent; border: none;")
        header.addWidget(title)

        header.addStretch(1)

        clear_btn = HackerButton("CLEAR", HC.RED)
        clear_btn.setFixedWidth(50)
        clear_btn.clicked.connect(self._clear)
        header.addWidget(clear_btn)
        layout.addLayout(header)

        self._output = QTextEdit()
        self._output.setReadOnly(True)
        self._output.setFont(QFont("Consolas", 8))
        self._output.setStyleSheet(f"""
            QTextEdit {{
                background: {HC.TERMINAL_BG};
                color: {HC.TERMINAL_FG};
                border: 1px solid {HC.BORDER};
                border-radius: 4px;
                padding: 4px;
            }}
        """)
        layout.addWidget(self._output, stretch=1)

        input_row = QHBoxLayout()
        prompt = QLabel(">")
        prompt.setFont(QFont("Consolas", 10, QFont.Weight.Bold))
        prompt.setStyleSheet(f"color: {HC.GREEN}; background: transparent; border: none;")
        input_row.addWidget(prompt)

        self._input = QLineEdit()
        self._input.setFont(QFont("Consolas", 9))
        self._input.setStyleSheet(f"""
            QLineEdit {{
                background: {HC.TERMINAL_BG};
                color: {HC.TERMINAL_FG};
                border: 1px solid {HC.BORDER_B};
                border-radius: 3px;
                padding: 3px 6px;
            }}
            QLineEdit:focus {{
                border: 1px solid {HC.GREEN};
            }}
        """)
        self._input.setPlaceholderText("Enter command...")
        self._input.returnPressed.connect(self._on_enter)
        input_row.addWidget(self._input)
        layout.addLayout(input_row)

        self._append("J.A.R.V.I.S. File Manager Terminal v1.0")
        self._append("Type 'help' for available commands.")

    def _append(self, text, color=HC.TERMINAL_FG):
        self._output.append(f'<span style="color:{color}">{text}</span>')

    def _clear(self):
        self._output.clear()

    def _on_enter(self):
        text = self._input.text().strip()
        if not text:
            return
        self._input.clear()
        self._append(f"> {text}", HC.PRI_BRIGHT)
        self.commandEntered.emit(text)

    def append_output(self, text, color=HC.TERMINAL_FG):
        self._append(text, color)


# ═══════════════════════════════════════════════════════════════
# MAIN FILE MANAGER WINDOW
# ═══════════════════════════════════════════════════════════════
class HackerFileManager(QMainWindow):
    def __init__(self, parent=None, engine=None):
        super().__init__(parent)
        self.engine = engine
        self._clip_paths = []
        self._clip_op = "copy"
        self._history = []
        self._hist_idx = -1
        self._search_active = False

        self.setWindowTitle("J.A.R.V.I.S. FILE MANAGER // Hacker Terminal Edition")
        self.setMinimumSize(1200, 750)
        self.resize(1400, 850)
        self.setStyleSheet(f"background: {HC.BG};")

        # Central widget with background
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(4, 4, 4, 4)
        main_layout.setSpacing(4)

        # Animated background
        self._bg = HackerBackground()
        self._bg.setGeometry(0, 0, self.width(), self.height())

        # ── HEADER ──
        header_frame = QFrame()
        header_frame.setFixedHeight(48)
        header_frame.setStyleSheet(f"""
            QFrame {{
                background: rgba(0, 8, 12, 220);
                border: 1px solid {HC.BORDER};
                border-radius: 6px;
            }}
        """)
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(8, 4, 8, 4)
        header_layout.setSpacing(6)

        # Logo
        logo_label = QLabel()
        logo_label.setPixmap(get_file_icon_pixmap("", is_dir=True, size=28))
        logo_label.setFixedSize(28, 28)
        header_layout.addWidget(logo_label)

        # Title
        title = QLabel("J.A.R.V.I.S. FILE MANAGER")
        title.setFont(QFont("Consolas", 12, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {HC.PRI_BRIGHT}; background: transparent;")
        header_layout.addWidget(title)

        # Version tag
        ver = QLabel("[v1.0]")
        ver.setFont(QFont("Consolas", 8))
        ver.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent;")
        header_layout.addWidget(ver)

        header_layout.addStretch(1)

        # Status
        self._status_label = QLabel("READY")
        self._status_label.setFont(QFont("Consolas", 8, QFont.Weight.Bold))
        self._status_label.setStyleSheet(f"color: {HC.GREEN}; background: transparent;")
        header_layout.addWidget(self._status_label)

        # Item count
        self._count_label = QLabel("0 items")
        self._count_label.setFont(QFont("Consolas", 8))
        self._count_label.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent;")
        header_layout.addWidget(self._count_label)

        # Close button
        close_btn = HackerButton("X", HC.RED)
        close_btn.setFixedWidth(28)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)

        main_layout.addWidget(header_frame)

        # ── TOOLBAR ──
        toolbar_frame = QFrame()
        toolbar_frame.setFixedHeight(36)
        toolbar_frame.setStyleSheet(f"""
            QFrame {{
                background: rgba(0, 10, 16, 200);
                border: 1px solid {HC.BORDER};
                border-radius: 4px;
            }}
        """)
        toolbar_layout = QHBoxLayout(toolbar_frame)
        toolbar_layout.setContentsMargins(6, 2, 6, 2)
        toolbar_layout.setSpacing(3)

        # Back/Forward
        self._back_btn = HackerButton("< BACK", HC.PRI)
        self._back_btn.clicked.connect(self._go_back)
        toolbar_layout.addWidget(self._back_btn)

        self._fwd_btn = HackerButton("FWD >", HC.PRI)
        self._fwd_btn.clicked.connect(self._go_forward)
        toolbar_layout.addWidget(self._fwd_btn)

        # Separator
        sep1 = QFrame()
        sep1.setFrameShape(QFrame.Shape.VLine)
        sep1.setStyleSheet(f"color: {HC.BORDER};")
        toolbar_layout.addWidget(sep1)

        # New folder / New file
        self._new_folder_btn = HackerButton("+DIR", HC.GREEN)
        self._new_folder_btn.clicked.connect(self._create_folder)
        toolbar_layout.addWidget(self._new_folder_btn)

        self._new_file_btn = HackerButton("+FILE", HC.GREEN)
        self._new_file_btn.clicked.connect(self._create_file)
        toolbar_layout.addWidget(self._new_file_btn)

        # Separator
        sep2 = QFrame()
        sep2.setFrameShape(QFrame.Shape.VLine)
        sep2.setStyleSheet(f"color: {HC.BORDER};")
        toolbar_layout.addWidget(sep2)

        # Copy / Cut / Paste / Delete
        self._copy_btn = HackerButton("COPY", HC.PRI)
        self._copy_btn.clicked.connect(self._copy_files)
        toolbar_layout.addWidget(self._copy_btn)

        self._cut_btn = HackerButton("CUT", HC.ACC)
        self._cut_btn.clicked.connect(self._cut_files)
        toolbar_layout.addWidget(self._cut_btn)

        self._paste_btn = HackerButton("PASTE", HC.GREEN)
        self._paste_btn.clicked.connect(self._paste_files)
        toolbar_layout.addWidget(self._paste_btn)

        self._delete_btn = HackerButton("DEL", HC.RED)
        self._delete_btn.clicked.connect(self._delete_files)
        toolbar_layout.addWidget(self._delete_btn)

        # Separator
        sep3 = QFrame()
        sep3.setFrameShape(QFrame.Shape.VLine)
        sep3.setStyleSheet(f"color: {HC.BORDER};")
        toolbar_layout.addWidget(sep3)

        # Rename / Encrypt / Properties
        self._rename_btn = HackerButton("RENAME", HC.ACC2)
        self._rename_btn.clicked.connect(self._rename_file)
        toolbar_layout.addWidget(self._rename_btn)

        self._encrypt_btn = HackerButton("LOCK", HC.MUTED_C)
        self._encrypt_btn.clicked.connect(self._encrypt_file)
        toolbar_layout.addWidget(self._encrypt_btn)

        self._decrypt_btn = HackerButton("UNLOCK", HC.GREEN)
        self._decrypt_btn.clicked.connect(self._decrypt_file)
        toolbar_layout.addWidget(self._decrypt_btn)

        # Separator
        sep4 = QFrame()
        sep4.setFrameShape(QFrame.Shape.VLine)
        sep4.setStyleSheet(f"color: {HC.BORDER};")
        toolbar_layout.addWidget(sep4)

        # Open in explorer / terminal
        self._explorer_btn = HackerButton("EXPLORER", HC.PRI_DIM)
        self._explorer_btn.clicked.connect(self._open_in_explorer)
        toolbar_layout.addWidget(self._explorer_btn)

        self._terminal_btn = HackerButton("TERMINAL", HC.GREEN_D)
        self._terminal_btn.clicked.connect(self._open_terminal)
        toolbar_layout.addWidget(self._terminal_btn)

        toolbar_layout.addStretch(1)

        # Search
        self._search_input = QLineEdit()
        self._search_input.setFont(QFont("Consolas", 8))
        self._search_input.setFixedWidth(180)
        self._search_input.setPlaceholderText("Search files...")
        self._search_input.setStyleSheet(f"""
            QLineEdit {{
                background: {HC.TERMINAL_BG};
                color: {HC.TEXT};
                border: 1px solid {HC.BORDER};
                border-radius: 3px;
                padding: 3px 8px;
            }}
            QLineEdit:focus {{
                border: 1px solid {HC.PRI};
            }}
        """)
        self._search_input.returnPressed.connect(self._search_files)
        toolbar_layout.addWidget(self._search_input)

        search_btn = HackerButton("SEARCH", HC.ACC)
        search_btn.clicked.connect(self._search_files)
        toolbar_layout.addWidget(search_btn)

        main_layout.addWidget(toolbar_frame)

        # ── PATH BAR ──
        self._path_bar = CyberPathBar()
        self._path_bar.pathChanged.connect(self._navigate_to)
        main_layout.addWidget(self._path_bar)

        # ── MAIN CONTENT ──
        content_splitter = QSplitter(Qt.Orientation.Horizontal)
        content_splitter.setStyleSheet(f"""
            QSplitter::handle {{
                background: {HC.BORDER};
                width: 2px;
            }}
        """)

        # Left: Directory tree
        self._dir_tree = DirectoryTree()
        self._dir_tree.dirSelected.connect(self._navigate_to)
        content_splitter.addWidget(self._dir_tree)

        # Center: File table
        center_widget = QWidget()
        center_layout = QVBoxLayout(center_widget)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(2)

        self._file_table = FileTable()
        self._file_table.fileActivated.connect(self._on_file_activated)
        self._file_table.fileContextMenu.connect(self._show_context_menu)
        self._file_table.itemSelectionChanged.connect(self._on_selection_changed)
        center_layout.addWidget(self._file_table, stretch=1)

        # Terminal panel
        self._terminal = TerminalPanel()
        self._terminal.commandEntered.connect(self._execute_terminal_command)
        center_layout.addWidget(self._terminal)

        content_splitter.addWidget(center_widget)

        # Right: Preview
        self._preview = FilePreviewPanel()
        content_splitter.addWidget(self._preview)

        content_splitter.setSizes([200, 700, 280])
        main_layout.addWidget(content_splitter, stretch=1)

        # ── STATUS BAR ──
        status_frame = QFrame()
        status_frame.setFixedHeight(24)
        status_frame.setStyleSheet(f"""
            QFrame {{
                background: rgba(0, 8, 12, 220);
                border: 1px solid {HC.BORDER};
                border-radius: 3px;
            }}
        """)
        status_layout = QHBoxLayout(status_frame)
        status_layout.setContentsMargins(8, 2, 8, 2)
        status_layout.setSpacing(8)

        self._status_path = QLabel("")
        self._status_path.setFont(QFont("Consolas", 7))
        self._status_path.setStyleSheet(f"color: {HC.TEXT_DIM}; background: transparent;")
        status_layout.addWidget(self._status_path, stretch=1)

        self._status_selection = QLabel("")
        self._status_selection.setFont(QFont("Consolas", 7))
        self._status_selection.setStyleSheet(f"color: {HC.GREEN}; background: transparent;")
        status_layout.addWidget(self._status_selection)

        self._status_clip = QLabel("")
        self._status_clip.setFont(QFont("Consolas", 7))
        self._status_clip.setStyleSheet(f"color: {HC.ACC2}; background: transparent;")
        status_layout.addWidget(self._status_clip)

        self._status_time = QLabel(time.strftime("%H:%M:%S"))
        self._status_time.setFont(QFont("Consolas", 7))
        self._status_time.setStyleSheet(f"color: {HC.PRI}; background: transparent;")
        status_layout.addWidget(self._status_time)

        main_layout.addWidget(status_frame)

        # Context menu
        self._setup_context_menu()

        # Keyboard shortcuts
        self._setup_shortcuts()

        # Timer for clock
        self._clock_tmr = QTimer(self)
        self._clock_tmr.timeout.connect(self._update_clock)
        self._clock_tmr.start(1000)

        # Navigate to home
        self._navigate_to(str(Path.home()))
        self._terminal.append_output(f"Ready. Current directory: {Path.home()}", HC.GREEN)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._bg.setGeometry(0, 0, self.width(), self.height())

    def _setup_context_menu(self):
        self._ctx_menu = QMenu(self)
        self._ctx_menu.setStyleSheet(f"""
            QMenu {{
                background: {HC.PANEL};
                color: {HC.TEXT};
                border: 1px solid {HC.BORDER_B};
                border-radius: 4px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 2px;
            }}
            QMenu::item:selected {{
                background: {HC.PRI_GHO};
                color: {HC.PRI_BRIGHT};
            }}
            QMenu::separator {{
                height: 1px;
                background: {HC.BORDER};
                margin: 4px 8px;
            }}
        """)

    def _setup_shortcuts(self):
        # Ctrl+C = Copy, Ctrl+X = Cut, Ctrl+V = Paste, Delete = Delete
        # F2 = Rename, F5 = Refresh
        pass  # Using keyPressEvent instead

    def keyPressEvent(self, event):
        key = event.key()
        mods = event.modifiers()

        if key == Qt.Key.Key_F5:
            self._refresh()
        elif key == Qt.Key.Key_F2:
            self._rename_file()
        elif key == Qt.Key.Key_Delete:
            self._delete_files()
        elif key == Qt.Key.Key_Backspace:
            self._go_up()
        elif mods & Qt.KeyboardModifier.ControlModifier:
            if key == Qt.Key.Key_C:
                self._copy_files()
            elif key == Qt.Key.Key_X:
                self._cut_files()
            elif key == Qt.Key.Key_V:
                self._paste_files()
            elif key == Qt.Key.Key_N:
                self._create_folder()
            elif key == Qt.Key.Key_F:
                self._search_input.setFocus()
        elif mods & Qt.KeyboardModifier.AltModifier:
            if key == Qt.Key.Key_Left:
                self._go_back()
            elif key == Qt.Key.Key_Right:
                self._go_forward()
        else:
            super().keyPressEvent(event)

    # ── NAVIGATION ──

    def _navigate_to(self, path):
        path = str(path)
        if not Path(path).is_dir():
            self._terminal.append_output(f"Error: Not a directory: {path}", HC.RED)
            return

        # Add to history
        if self._hist_idx < len(self._history) - 1:
            self._history = self._history[:self._hist_idx + 1]
        self._history.append(path)
        self._hist_idx = len(self._history) - 1

        self._load_dir(path)

    def _load_dir(self, path):
        self._status_label.setText("LOADING...")
        self._status_label.setStyleSheet(f"color: {HC.ACC2}; background: transparent;")

        try:
            self._file_table.load_directory(path)
            self._path_bar.set_path(path)
            self._status_path.setText(path)
            count = self._file_table.rowCount()
            self._count_label.setText(f"{count} items")
            self._status_label.setText("READY")
            self._status_label.setStyleSheet(f"color: {HC.GREEN}; background: transparent;")
            self._terminal.append_output(f"cd {path}", HC.PRI_DIM)
        except Exception as e:
            self._status_label.setText("ERROR")
            self._status_label.setStyleSheet(f"color: {HC.RED}; background: transparent;")
            self._terminal.append_output(f"Error: {e}", HC.RED)

    def _go_back(self):
        if self._hist_idx > 0:
            self._hist_idx -= 1
            self._load_dir(self._history[self._hist_idx])

    def _go_forward(self):
        if self._hist_idx < len(self._history) - 1:
            self._hist_idx += 1
            self._load_dir(self._history[self._hist_idx])

    def _go_up(self):
        current = self._file_table.current_dir()
        parent = str(Path(current).parent)
        if parent != current:
            self._navigate_to(parent)

    def _refresh(self):
        self._load_dir(self._file_table.current_dir())

    def _on_file_activated(self, path):
        path = Path(path)
        if path.is_dir():
            self._navigate_to(str(path))
        else:
            # Try to open with system default
            try:
                if sys.platform == "win32":
                    os.startfile(str(path))
                else:
                    subprocess.Popen(["xdg-open", str(path)])
                self._terminal.append_output(f"Opened: {path.name}", HC.GREEN)
            except Exception as e:
                self._terminal.append_output(f"Error opening: {e}", HC.RED)

    def _on_selection_changed(self):
        items = self._file_table.selectedItems()
        if items:
            row = items[0].row()
            name_item = self._file_table.item(row, 1)
            if name_item:
                path = name_item.data(Qt.ItemDataRole.UserRole)
                self._preview.show_file(path)

        sel = self._file_table.get_selected_paths()
        self._status_selection.setText(f"Selected: {len(sel)}" if sel else "")

    # ── FILE OPERATIONS ──

    def _create_folder(self):
        name, ok = QInputDialog.getText(self, "New Folder", "Folder name:",
                                        text="new_folder")
        if ok and name:
            path = Path(self._file_table.current_dir()) / name
            try:
                path.mkdir(parents=True, exist_ok=True)
                self._terminal.append_output(f"Created directory: {name}", HC.GREEN)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Error: {e}", HC.RED)

    def _create_file(self):
        name, ok = QInputDialog.getText(self, "New File", "File name:",
                                        text="new_file.txt")
        if ok and name:
            path = Path(self._file_table.current_dir()) / name
            try:
                path.touch(exist_ok=True)
                self._terminal.append_output(f"Created file: {name}", HC.GREEN)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Error: {e}", HC.RED)

    def _copy_files(self):
        self._clip_paths = self._file_table.get_selected_paths()
        self._clip_op = "copy"
        if self._clip_paths:
            self._status_clip.setText(f"Copy: {len(self._clip_paths)} items")
            self._terminal.append_output(f"Copied {len(self._clip_paths)} items to clipboard", HC.PRI)

    def _cut_files(self):
        self._clip_paths = self._file_table.get_selected_paths()
        self._clip_op = "cut"
        if self._clip_paths:
            self._status_clip.setText(f"Cut: {len(self._clip_paths)} items")
            self._terminal.append_output(f"Cut {len(self._clip_paths)} items to clipboard", HC.ACC)

    def _paste_files(self):
        if not self._clip_paths:
            self._terminal.append_output("Nothing to paste", HC.TEXT_DIM)
            return
        dest = self._file_table.current_dir()
        for src in self._clip_paths:
            src_path = Path(src)
            dest_path = Path(dest) / src_path.name
            try:
                if self._clip_op == "copy":
                    if src_path.is_dir():
                        shutil.copytree(str(src_path), str(dest_path), dirs_exist_ok=True)
                    else:
                        shutil.copy2(str(src_path), str(dest_path))
                    self._terminal.append_output(f"Copied: {src_path.name}", HC.GREEN)
                else:  # cut
                    shutil.move(str(src_path), str(dest_path))
                    self._terminal.append_output(f"Moved: {src_path.name}", HC.ACC)
            except Exception as e:
                self._terminal.append_output(f"Error: {e}", HC.RED)
        if self._clip_op == "cut":
            self._clip_paths = []
            self._status_clip.setText("")
        self._refresh()

    def _delete_files(self):
        paths = self._file_table.get_selected_paths()
        if not paths:
            return

        reply = QMessageBox.question(
            self, "Delete", f"Delete {len(paths)} item(s)?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            for p in paths:
                try:
                    path = Path(p)
                    if path.is_dir():
                        shutil.rmtree(str(path))
                    else:
                        path.unlink()
                    self._terminal.append_output(f"Deleted: {path.name}", HC.RED)
                except Exception as e:
                    self._terminal.append_output(f"Error deleting: {e}", HC.RED)
            self._refresh()

    def _rename_file(self):
        paths = self._file_table.get_selected_paths()
        if not paths:
            return
        old_path = Path(paths[0])
        new_name, ok = QInputDialog.getText(self, "Rename", "New name:",
                                            text=old_path.name)
        if ok and new_name and new_name != old_path.name:
            new_path = old_path.parent / new_name
            try:
                old_path.rename(new_path)
                self._terminal.append_output(f"Renamed: {old_path.name} -> {new_name}", HC.ACC2)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Error: {e}", HC.RED)

    def _encrypt_file(self):
        paths = self._file_table.get_selected_paths()
        if not paths:
            return
        path = Path(paths[0])
        if path.is_dir():
            self._terminal.append_output("Cannot encrypt directories", HC.RED)
            return
        password, ok = QInputDialog.getText(self, "Encrypt", "Password:",
                                            echo=QLineEdit.EchoMode.Password)
        if ok and password:
            try:
                data = path.read_bytes()
                key = hashlib.sha256(password.encode()).digest()
                enc = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
                enc_path = str(path) + ".enc"
                Path(enc_path).write_bytes(enc)
                self._terminal.append_output(f"Encrypted: {path.name} -> {path.name}.enc", HC.GREEN)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Encryption error: {e}", HC.RED)

    def _decrypt_file(self):
        paths = self._file_table.get_selected_paths()
        if not paths:
            return
        path = Path(paths[0])
        if not path.suffix == ".enc":
            self._terminal.append_output("File must have .enc extension", HC.RED)
            return
        password, ok = QInputDialog.getText(self, "Decrypt", "Password:",
                                            echo=QLineEdit.EchoMode.Password)
        if ok and password:
            try:
                data = path.read_bytes()
                key = hashlib.sha256(password.encode()).digest()
                dec = bytes(b ^ key[i % len(key)] for i, b in enumerate(data))
                out_path = str(path).replace(".enc", "")
                Path(out_path).write_bytes(dec)
                self._terminal.append_output(f"Decrypted: {path.name}", HC.GREEN)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Decryption error: {e}", HC.RED)

    def _open_in_explorer(self):
        try:
            if sys.platform == "win32":
                os.startfile(self._file_table.current_dir())
            else:
                subprocess.Popen(["xdg-open", self._file_table.current_dir()])
            self._terminal.append_output("Opened in system explorer", HC.PRI)
        except Exception as e:
            self._terminal.append_output(f"Error: {e}", HC.RED)

    def _open_terminal(self):
        try:
            if sys.platform == "win32":
                subprocess.Popen(f'cmd /k "cd /d {self._file_table.current_dir()}"', shell=True)
            else:
                subprocess.Popen(["xdg-terminal"], cwd=self._file_table.current_dir())
            self._terminal.append_output("Opened system terminal", HC.GREEN)
        except Exception as e:
            self._terminal.append_output(f"Error: {e}", HC.RED)

    def _search_files(self):
        query = self._search_input.text().strip()
        if not query:
            self._refresh()
            return

        self._status_label.setText("SEARCHING...")
        self._status_label.setStyleSheet(f"color: {HC.ACC2}; background: transparent;")
        self._terminal.append_output(f"Searching for: {query}...", HC.ACC)

        def _search():
            results = []
            try:
                for match in Path(self._file_table.current_dir()).rglob(f"*{query}*"):
                    results.append(match)
                    if len(results) >= 100:
                        break
            except PermissionError:
                pass

            # Update UI in main thread
            QTimer.singleShot(0, lambda: self._show_search_results(results, query))

        threading.Thread(target=_search, daemon=True).start()

    def _show_search_results(self, results, query):
        self._file_table.setRowCount(0)
        self._file_table.setRowCount(len(results))

        for row, item in enumerate(results):
            try:
                is_dir = item.is_dir()
                ext = item.suffix if not is_dir else ""

                icon_item = QTableWidgetItem()
                icon_item.setIcon(QIcon(get_file_icon_pixmap(ext, is_dir, 20)))
                icon_item.setFlags(Qt.ItemFlag.ItemIsEnabled)
                self._file_table.setItem(row, 0, icon_item)

                color = HC.PRI_BRIGHT if is_dir else get_file_type_color(item)
                name_item = QTableWidgetItem(item.name)
                name_item.setFont(QFont("Consolas", 9))
                name_item.setForeground(QBrush(qcol(color)))
                name_item.setData(Qt.ItemDataRole.UserRole, str(item))
                name_item.setData(Qt.ItemDataRole.UserRole + 1, is_dir)
                self._file_table.setItem(row, 1, name_item)

                size_text = "" if is_dir else self._file_table._format_size(item.stat().st_size) if not is_dir else ""
                size_item = QTableWidgetItem(size_text)
                size_item.setFont(QFont("Consolas", 8))
                size_item.setForeground(QBrush(qcol(HC.TEXT_DIM)))
                self._file_table.setItem(row, 2, size_item)

                ftype = "DIR" if is_dir else item.suffix.upper().lstrip(".") or "FILE"
                type_item = QTableWidgetItem(ftype)
                type_item.setFont(QFont("Consolas", 8))
                type_color = HC.PRI if is_dir else FILE_TYPE_COLORS.get(ext.lstrip(".").lower(), HC.TEXT_DIM)
                type_item.setForeground(QBrush(qcol(type_color)))
                self._file_table.setItem(row, 3, type_item)

                try:
                    mtime = datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
                except:
                    mtime = ""
                mod_item = QTableWidgetItem(mtime)
                mod_item.setFont(QFont("Consolas", 8))
                mod_item.setForeground(QBrush(qcol(HC.TEXT_DIM)))
                self._file_table.setItem(row, 4, mod_item)
            except:
                continue

        self._count_label.setText(f"{len(results)} results")
        self._status_label.setText("SEARCH RESULTS")
        self._status_label.setStyleSheet(f"color: {HC.ACC2}; background: transparent;")
        self._terminal.append_output(f"Found {len(results)} results for '{query}'", HC.GREEN)

    def _show_context_menu(self, path, global_pos):
        menu = QMenu(self)
        menu.setStyleSheet(f"""
            QMenu {{
                background: {HC.PANEL};
                color: {HC.TEXT};
                border: 1px solid {HC.BORDER_B};
                border-radius: 4px;
                padding: 4px;
            }}
            QMenu::item {{
                padding: 6px 24px;
                border-radius: 2px;
            }}
            QMenu::item:selected {{
                background: {HC.PRI_GHO};
                color: {HC.PRI_BRIGHT};
            }}
            QMenu::separator {{
                height: 1px;
                background: {HC.BORDER};
                margin: 4px 8px;
            }}
        """)

        p = Path(path)
        is_dir = p.is_dir()

        if is_dir:
            open_action = menu.addAction("[ Open Directory ]")
            open_action.triggered.connect(lambda: self._navigate_to(path))
        else:
            open_action = menu.addAction("[ Open File ]")
            open_action.triggered.connect(lambda: self._on_file_activated(path))

        menu.addSeparator()

        copy_action = menu.addAction("Copy")
        copy_action.triggered.connect(lambda: self._copy_single(path))

        cut_action = menu.addAction("Cut")
        cut_action.triggered.connect(lambda: self._cut_single(path))

        rename_action = menu.addAction("Rename")
        rename_action.triggered.connect(lambda: self._rename_single(path))

        menu.addSeparator()

        if not is_dir:
            encrypt_action = menu.addAction("Encrypt")
            encrypt_action.triggered.connect(lambda: self._encrypt_single(path))
            if p.suffix == ".enc":
                decrypt_action = menu.addAction("Decrypt")
                decrypt_action.triggered.connect(lambda: self._decrypt_single(path))

            hash_action = menu.addAction("SHA256 Hash")
            hash_action.triggered.connect(lambda: self._hash_single(path))

        menu.addSeparator()

        props_action = menu.addAction("Properties")
        props_action.triggered.connect(lambda: self._show_properties(path))

        delete_action = menu.addAction("Delete")
        delete_action.triggered.connect(lambda: self._delete_single(path))

        menu.exec(global_pos)

    def _copy_single(self, path):
        self._clip_paths = [path]
        self._clip_op = "copy"
        self._status_clip.setText(f"Copy: 1 item")
        self._terminal.append_output(f"Copied: {Path(path).name}", HC.PRI)

    def _cut_single(self, path):
        self._clip_paths = [path]
        self._clip_op = "cut"
        self._status_clip.setText(f"Cut: 1 item")
        self._terminal.append_output(f"Cut: {Path(path).name}", HC.ACC)

    def _rename_single(self, path):
        old_path = Path(path)
        new_name, ok = QInputDialog.getText(self, "Rename", "New name:", text=old_path.name)
        if ok and new_name and new_name != old_path.name:
            try:
                old_path.rename(old_path.parent / new_name)
                self._terminal.append_output(f"Renamed: {old_path.name} -> {new_name}", HC.ACC2)
                self._refresh()
            except Exception as e:
                self._terminal.append_output(f"Error: {e}", HC.RED)

    def _encrypt_single(self, path):
        self._clip_paths = [path]
        self._encrypt_file()

    def _decrypt_single(self, path):
        self._clip_paths = [path]
        self._decrypt_file()

    def _delete_single(self, path):
        self._clip_paths = [path]
        self._delete_files()

    def _hash_single(self, path):
        def _hash():
            try:
                h = hashlib.sha256(Path(path).read_bytes()).hexdigest()
                self._terminal.append_output(f"SHA256: {h}", HC.ACC2)
            except Exception as e:
                self._terminal.append_output(f"Hash error: {e}", HC.RED)
        threading.Thread(target=_hash, daemon=True).start()

    def _show_properties(self, path):
        p = Path(path)
        try:
            stat = p.stat()
            info = f"Name: {p.name}\n"
            info += f"Path: {p}\n"
            info += f"Type: {'Directory' if p.is_dir() else p.suffix.upper().lstrip('.') or 'File'}\n"
            if not p.is_dir():
                info += f"Size: {stat.st_size:,} bytes\n"
            info += f"Modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}\n"
            info += f"Created: {datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S')}\n"
            info += f"Permissions: {oct(stat.st_mode)[-3:]}\n"
            msg = QMessageBox(self)
            msg.setWindowTitle(f"Properties - {p.name}")
            msg.setText(info)
            msg.setStyleSheet(f"""
                QMessageBox {{
                    background: {HC.PANEL};
                    color: {HC.TEXT};
                }}
                QLabel {{
                    color: {HC.TEXT};
                    font-family: Consolas;
                    font-size: 9px;
                }}
                QPushButton {{
                    background: {HC.PANEL2};
                    color: {HC.PRI};
                    border: 1px solid {HC.BORDER_B};
                    border-radius: 4px;
                    padding: 6px 16px;
                    font-family: Consolas;
                }}
            """)
            msg.exec()
        except Exception as e:
            self._terminal.append_output(f"Properties error: {e}", HC.RED)

    # ── TERMINAL COMMANDS ──

    def _execute_terminal_command(self, text):
        parts = text.strip().split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd in ("help", "?"):
            self._terminal.append_output("Available commands:", HC.ACC2)
            self._terminal.append_output("  cd <path>     - Change directory", HC.TEXT)
            self._terminal.append_output("  ls / dir      - List files", HC.TEXT)
            self._terminal.append_output("  pwd           - Print working directory", HC.TEXT)
            self._terminal.append_output("  mkdir <name>  - Create directory", HC.TEXT)
            self._terminal.append_output("  touch <name>  - Create file", HC.TEXT)
            self._terminal.append_output("  rm <path>     - Delete file/dir", HC.TEXT)
            self._terminal.append_output("  mv <src> <dst>- Move/rename", HC.TEXT)
            self._terminal.append_output("  cp <src> <dst>- Copy", HC.TEXT)
            self._terminal.append_output("  cat <file>    - View file content", HC.TEXT)
            self._terminal.append_output("  hash <file>   - SHA256 hash", HC.TEXT)
            self._terminal.append_output("  tree          - Show directory tree", HC.TEXT)
            self._terminal.append_output("  du            - Disk usage", HC.TEXT)
            self._terminal.append_output("  clear / cls   - Clear terminal", HC.TEXT)
            self._terminal.append_output("  back / fwd    - Navigate history", HC.TEXT)
            self._terminal.append_output("  up            - Go to parent directory", HC.TEXT)
            self._terminal.append_output("  open <file>   - Open with system app", HC.TEXT)
            self._terminal.append_output("  find <name>   - Search files", HC.TEXT)
        elif cmd == "cd":
            if arg:
                target = Path(arg).expanduser()
                if not target.is_absolute():
                    target = Path(self._file_table.current_dir()) / target
                target = target.resolve()
                if target.is_dir():
                    self._navigate_to(str(target))
                else:
                    self._terminal.append_output(f"Not a directory: {arg}", HC.RED)
            else:
                self._terminal.append_output(self._file_table.current_dir(), HC.PRI)
        elif cmd in ("ls", "dir"):
            self._refresh()
        elif cmd == "pwd":
            self._terminal.append_output(self._file_table.current_dir(), HC.PRI)
        elif cmd == "mkdir":
            if arg:
                path = Path(self._file_table.current_dir()) / arg
                try:
                    path.mkdir(parents=True, exist_ok=True)
                    self._terminal.append_output(f"Created: {arg}", HC.GREEN)
                    self._refresh()
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: mkdir <name>", HC.TEXT_DIM)
        elif cmd == "touch":
            if arg:
                path = Path(self._file_table.current_dir()) / arg
                try:
                    path.touch(exist_ok=True)
                    self._terminal.append_output(f"Created: {arg}", HC.GREEN)
                    self._refresh()
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: touch <name>", HC.TEXT_DIM)
        elif cmd in ("rm", "del", "delete"):
            if arg:
                target = Path(arg).expanduser()
                if not target.is_absolute():
                    target = Path(self._file_table.current_dir()) / target
                try:
                    if target.is_dir():
                        shutil.rmtree(str(target))
                    else:
                        target.unlink()
                    self._terminal.append_output(f"Deleted: {target.name}", HC.RED)
                    self._refresh()
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: rm <path>", HC.TEXT_DIM)
        elif cmd == "cat":
            if arg:
                target = Path(arg).expanduser()
                if not target.is_absolute():
                    target = Path(self._file_table.current_dir()) / target
                try:
                    content = target.read_text(encoding="utf-8", errors="replace")[:5000]
                    for line in content.split("\n")[:50]:
                        self._terminal.append_output(line, HC.TEXT)
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: cat <file>", HC.TEXT_DIM)
        elif cmd == "hash":
            if arg:
                target = Path(arg).expanduser()
                if not target.is_absolute():
                    target = Path(self._file_table.current_dir()) / target
                self._hash_single(str(target))
            else:
                self._terminal.append_output("Usage: hash <file>", HC.TEXT_DIM)
        elif cmd in ("clear", "cls"):
            self._terminal._output.clear()
        elif cmd == "back":
            self._go_back()
        elif cmd == "fwd":
            self._go_forward()
        elif cmd == "up":
            self._go_up()
        elif cmd == "open":
            if arg:
                target = Path(arg).expanduser()
                if not target.is_absolute():
                    target = Path(self._file_table.current_dir()) / target
                try:
                    os.startfile(str(target))
                    self._terminal.append_output(f"Opened: {target.name}", HC.GREEN)
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
        elif cmd == "find":
            if arg:
                self._search_input.setText(arg)
                self._search_files()
            else:
                self._terminal.append_output("Usage: find <name>", HC.TEXT_DIM)
        elif cmd == "tree":
            self._show_tree()
        elif cmd == "du":
            self._show_disk_usage()
        elif cmd in ("mv", "move"):
            move_parts = arg.split(maxsplit=1)
            if len(move_parts) == 2:
                src = Path(move_parts[0]).expanduser()
                dst = Path(move_parts[1]).expanduser()
                if not src.is_absolute():
                    src = Path(self._file_table.current_dir()) / src
                if not dst.is_absolute():
                    dst = Path(self._file_table.current_dir()) / dst
                try:
                    shutil.move(str(src), str(dst))
                    self._terminal.append_output(f"Moved: {src.name} -> {dst}", HC.ACC2)
                    self._refresh()
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: mv <src> <dst>", HC.TEXT_DIM)
        elif cmd in ("cp", "copy"):
            cp_parts = arg.split(maxsplit=1)
            if len(cp_parts) == 2:
                src = Path(cp_parts[0]).expanduser()
                dst = Path(cp_parts[1]).expanduser()
                if not src.is_absolute():
                    src = Path(self._file_table.current_dir()) / src
                if not dst.is_absolute():
                    dst = Path(self._file_table.current_dir()) / dst
                try:
                    if src.is_dir():
                        shutil.copytree(str(src), str(dst), dirs_exist_ok=True)
                    else:
                        shutil.copy2(str(src), str(dst))
                    self._terminal.append_output(f"Copied: {src.name} -> {dst}", HC.GREEN)
                    self._refresh()
                except Exception as e:
                    self._terminal.append_output(f"Error: {e}", HC.RED)
            else:
                self._terminal.append_output("Usage: cp <src> <dst>", HC.TEXT_DIM)
        else:
            self._terminal.append_output(f"Unknown command: {cmd}. Type 'help' for commands.", HC.RED)

    def _show_tree(self):
        root = Path(self._file_table.current_dir())

        def _build():
            lines = [f"{root.name}/"]
            try:
                for i, item in enumerate(sorted(root.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))[:50]):
                    prefix = "├── " if i < min(49, len(list(root.iterdir())) - 1) else "└── "
                    color = HC.PRI_BRIGHT if item.is_dir() else HC.TEXT
                    lines.append(f"  {prefix}{item.name}")
                    if item.is_dir() and i < 10:
                        try:
                            for j, child in enumerate(sorted(item.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))[:5]):
                                cprefix = "│   ├── " if j < 4 else "│   └── "
                                lines.append(f"  {cprefix}{child.name}")
                        except:
                            pass
            except PermissionError:
                lines.append("  [Access Denied]")

            for line in lines:
                QTimer.singleShot(0, lambda l=line: self._terminal.append_output(l, HC.TEXT))

        threading.Thread(target=_build, daemon=True).start()

    def _show_disk_usage(self):
        try:
            path = self._file_table.current_dir()
            anchor = Path(path).anchor if sys.platform == "win32" else "/"
            usage = shutil.disk_usage(anchor)
            total_gb = usage.total / (1024**3)
            used_gb = usage.used / (1024**3)
            free_gb = usage.free / (1024**3)
            pct = usage.used * 100 / usage.total
            self._terminal.append_output(f"Drive: {anchor}", HC.ACC2)
            self._terminal.append_output(f"Total: {total_gb:.1f} GB", HC.TEXT)
            self._terminal.append_output(f"Used:  {used_gb:.1f} GB ({pct:.1f}%)", HC.ACC if pct > 70 else HC.GREEN)
            self._terminal.append_output(f"Free:  {free_gb:.1f} GB", HC.GREEN)
        except Exception as e:
            self._terminal.append_output(f"Error: {e}", HC.RED)

    def _update_clock(self):
        self._status_time.setText(time.strftime("%H:%M:%S"))


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")

    # Dark palette
    from PyQt6.QtGui import QPalette
    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(HC.BG))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(HC.TEXT))
    palette.setColor(QPalette.ColorRole.Base, QColor(HC.TERMINAL_BG))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(HC.PANEL))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(HC.PANEL))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(HC.TEXT))
    palette.setColor(QPalette.ColorRole.Text, QColor(HC.TEXT))
    palette.setColor(QPalette.ColorRole.Button, QColor(HC.PANEL))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(HC.PRI))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(HC.PRI_BRIGHT))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(HC.PRI_GHO))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(HC.PRI_BRIGHT))
    app.setPalette(palette)

    window = HackerFileManager()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

