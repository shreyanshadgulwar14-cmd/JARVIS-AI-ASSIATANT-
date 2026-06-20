"""
J.A.R.V.I.S. ADVANCED GUI v3.0 - Iron Man Style Interface
Arc Reactor Animation, HUD Display, Advanced Visual Effects
"""

import os, sys, math, time, json, threading, itertools
from pathlib import Path
from datetime import datetime

if sys.platform == "win32":
    try:
        os.system("chcp 65001 >nul 2>&1")
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except: pass

try:
    import psutil; HAS_PSUTIL = True
except: HAS_PSUTIL = False

# ═══════════════════════════════════════════════════════════════
# TERMINAL CONTROL
# ═══════════════════════════════════════════════════════════════
class T:
    CYAN    = "\033[36m"; BCYAN   = "\033[96m"
    GREEN   = "\033[32m"; BGREEN  = "\033[92m"
    YELLOW  = "\033[33m"; BYELLOW = "\033[93m"
    RED     = "\033[31m"; BRED    = "\033[91m"
    BLUE    = "\033[34m"; BBLUE   = "\033[94m"
    MAGENTA = "\033[35m"; BMAGENTA= "\033[95m"
    WHITE   = "\033[37m"; BWHITE  = "\033[97m"
    DIM     = "\033[2m";  BOLD    = "\033[1m"
    RESET   = "\033[0m";  CLEAR   = "\033[2J\033[H"
    HIDE    = "\033[?25l"; SHOW = "\033[?25h"

    @staticmethod
    def pos(r, c): sys.stdout.write(f"\033[{r};{c}H")
    @staticmethod
    def clr(): sys.stdout.write("\033[2K")
    @staticmethod
    def flush(): sys.stdout.flush()

# ═══════════════════════════════════════════════════════════════
# ARC REACTOR ANIMATION - ADVANCED
# ═══════════════════════════════════════════════════════════════
class ArcReactor:
    """Advanced Arc Reactor with rotating rings and pulse effects."""

    def __init__(self):
        self.frame = 0
        self.running = False
        self.power_level = 100
        self.color_scheme = "cyan"  # cyan, blue, green, orange

    def get_colors(self):
        schemes = {
            "cyan": (T.CYAN, T.BCYAN, T.WHITE),
            "blue": (T.BLUE, T.BBLUE, T.WHITE),
            "green": (T.GREEN, T.BGREEN, T.WHITE),
            "orange": (T.YELLOW, T.RED, T.WHITE),
        }
        return schemes.get(self.color_scheme, schemes["cyan"])

    def render_frame(self, frame_num):
        """Render a single arc reactor frame."""
        c1, c2, c3 = self.get_colors()
        f = frame_num % 16

        # Rotating outer ring characters
        outer_chars = ["╔", "╗", "╚", "╝", "═", "║", "╠", "╣", "╦", "╩"]
        rotate_pattern = [
            "        ╔═══════════════════╗        ",
            "       ╔╝   ◌ ◌ ◌ ◌ ◌ ◌   ╚╗       ",
            "      ╔╝  ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌  ╚╗      ",
            "     ╔╝  ◌ ◌ ◉ ◉ ◉ ◉ ◌ ◌  ╚╗     ",
            "     ║  ◌ ◉ ◉ ◉ ◉ ◉ ◉ ◉ ◌  ║     ",
            "     ║  ◉ ◉ ◉ ◉ ◉ ◉ ◉ ◉ ◉  ║     ",
            "     ║  ◌ ◉ ◉ ◉ ◉ ◉ ◉ ◉ ◌  ║     ",
            "     ╚╗  ◌ ◌ ◉ ◉ ◉ ◉ ◌ ◌  ╔╝     ",
            "      ╚╗  ◌ ◌ ◌ ◌ ◌ ◌ ◌ ◌  ╔╝      ",
            "       ╚╗   ◌ ◌ ◌ ◌ ◌ ◌   ╔╝       ",
            "        ╚═══════════════════╝        ",
        ]

        # Core glow effect
        glow_intensity = (math.sin(frame_num * 0.5) + 1) / 2
        if glow_intensity > 0.8:
            core_char = "◆"
            core_color = c3  # White
        elif glow_intensity > 0.5:
            core_char = "●"
            core_color = c2  # Bright
        else:
            core_char = "○"
            core_color = c1  # Dim

        # Rotating rays
        ray_positions = [(f + i * 4) % 16 for i in range(4)]
        ray_chars = ["│", "─", "│", "─"]

        # Build frame
        lines = []
        lines.append(f"  {c2}          ╔═══════════════════════╗          {T.RESET}")
        lines.append(f"  {c1}         ╔╝  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c1}╚╗         {T.RESET}")
        lines.append(f"  {c1}        ╔╝  {c2}◌{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◌{c1}  ╚╗        {T.RESET}")
        lines.append(f"  {c1}       ╔╝  {c2}◌{c1}  {c2}◉{c1}  {core_color}{core_char}{c1}  {core_color}{core_char}{c1}  {core_color}{core_char}{c1}  {c2}◉{c1}  {c2}◌{c1}  ╚╗       {T.RESET}")
        lines.append(f"  {c1}       ║  {c2}◌{c1}  {c2}◉{c1}  {core_color}{core_char}{c1}  {c3}★{c1}  {core_color}{core_char}{c1}  {c2}◉{c1}  {c2}◌{c1}  ║       {T.RESET}")
        lines.append(f"  {c1}       ║  {c2}◉{c1}  {c2}◉{c1}  {core_color}{core_char}{c1}  {c3}★{c1}  {core_color}{core_char}{c1}  {c2}◉{c1}  {c2}◉{c1}  ║       {T.RESET}")
        lines.append(f"  {c1}       ║  {c2}◌{c1}  {c2}◉{c1}  {core_color}{core_char}{c1}  {c3}★{c1}  {core_color}{core_char}{c1}  {c2}◉{c1}  {c2}◌{c1}  ║       {T.RESET}")
        lines.append(f"  {c1}       ╚╗  {c2}◌{c1}  {c2}◉{c1}  {core_color}{core_char}{c1}  {core_color}{core_char}{c1}  {core_color}{core_char}{c1}  {c2}◉{c1}  {c2}◌{c1}  ╔╝       {T.RESET}")
        lines.append(f"  {c1}        ╚╗  {c2}◌{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◉{c1}  {c2}◌{c1}  ╔╝        {T.RESET}")
        lines.append(f"  {c1}         ╚╗  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  {c2}◌{c1}  ╔╝         {T.RESET}")
        lines.append(f"  {c2}          ╚═══════════════════════╝          {T.RESET}")

        # Power indicator
        power_bar_len = 20
        filled = int(power_bar_len * self.power_level / 100)
        power_bar = f"{'█' * filled}{'░' * (power_bar_len - filled)}"
        lines.append(f"  {T.DIM}  POWER [{c2}{power_bar}{T.DIM}] {self.power_level}%{T.RESET}")

        return lines

    def render_rotating(self, frame_num):
        """Render with rotation effect."""
        rotation_chars = ["●", "◉", "◆", "◇", "○", "◌"]
        c1, c2, c3 = self.get_colors()
        f = frame_num % 60

        # Calculate rotation angle
        angle = (f * 6) % 360
        rad = math.radians(angle)

        lines = []
        lines.append(f"  {c2}          ╔═══════════════════════════╗          {T.RESET}")

        # Rotating outer ring
        ring = ""
        for i in range(36):
            a = math.radians(i * 10)
            if (i * 10 - angle) % 360 < 30:
                ring += f"{c2}◆"
            elif (i * 10 - angle) % 360 < 60:
                ring += f"{c1}◇"
            else:
                ring += f"{T.DIM}·"
        lines.append(f"  {c1}         ╱{ring[:35]}╲         {T.RESET}")

        # Middle ring with moving dots
        mid_ring = ""
        for i in range(32):
            if (i * 11 + f * 2) % 32 == 0:
                mid_ring += f"{c2}●"
            elif (i * 11 + f * 2) % 32 < 4:
                mid_ring += f"{c1}◉"
            else:
                mid_ring += f"{c1}○"
        lines.append(f"  {c1}       ╱  {mid_ring[:32]}  ╲       {T.RESET}")

        # Core with pulse
        pulse = (math.sin(f * 0.2) + 1) / 2
        if pulse > 0.7:
            core = f"{c3}★ {c2}◆{c3} ★"
        elif pulse > 0.4:
            core = f"{c2}● {c1}◉ {c2}●"
        else:
            core = f"{c1}○ {T.DIM}◌{c1} ○"
        lines.append(f"  {c1}      │    {core}    │      {T.RESET}")

        # Bottom rings
        lines.append(f"  {c1}       ╲  {mid_ring[:32]}  ╱       {T.RESET}")
        lines.append(f"  {c1}         ╲{ring[:35]}╱         {T.RESET}")

        lines.append(f"  {c2}          ╚═══════════════════════════╝          {T.RESET}")

        return lines


# ═══════════════════════════════════════════════════════════════
# HUD DISPLAY - ADVANCED
# ═══════════════════════════════════════════════════════════════
class JarvisHUD:
    """Advanced HUD (Heads-Up Display) interface."""

    def __init__(self):
        self.systems = {
            "AI Core": 100, "Voice Module": 100, "Neural Net": 100,
            "Security": 100, "Network": 100, "Memory": 100,
        }
        self.alerts = []
        self.scan_progress = 0
        self.status = "ONLINE"

    def render_header(self):
        """Render the main header."""
        return [
            f"  {T.BCYAN}{T.BOLD}╔══════════════════════════════════════════════════════════════════════════════╗{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD} ██╗ █████╗ ██████╗ ██╗   ██╗██╗███████╗{T.RESET}  {T.DIM}J.A.R.V.I.S. ADVANCED AI{T.RESET}       {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD} ██║██╔══██╗██╔══██╗██║   ██║██║██╔════╝{T.RESET}  {T.DIM}Version 3.0 - Iron Man{T.RESET}           {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD} ██║███████║██████╔╝██║   ██║██║███████╗{T.RESET}  {T.GREEN}● SYSTEMS ACTIVE{T.RESET}                {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD}███║██╔══██║██╔══██╗╚██╗ ██╔╝██║╚════██║{T.RESET}  {T.DIM}Stark Industries Protocol{T.RESET}       {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD}██║██║  ██║██║  ██║ ╚████╔╝ ██║███████║{T.RESET}                                  {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}║{T.RESET}  {T.BCYAN}{T.BOLD}╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝╚══════╝{T.RESET}  {T.DIM}Just A Rather Very Intelligent System{T.RESET} {T.BCYAN}{T.BOLD}║{T.RESET}",
            f"  {T.BCYAN}{T.BOLD}╚══════════════════════════════════════════════════════════════════════════════╝{T.RESET}",
        ]

    def render_system_status(self):
        """Render system status panel."""
        lines = []
        lines.append(f"  {T.CYAN}┌────────────────────────────────────────────────────────────────────────────┐{T.RESET}")
        lines.append(f"  {T.CYAN}│{T.RESET}  {T.BOLD}SYSTEM STATUS{T.RESET}  {T.DIM}─────────────────────────────────────────────────{T.RESET}  {T.CYAN}│{T.RESET}")

        for sys_name, level in self.systems.items():
            bar_len = 15
            filled = int(bar_len * level / 100)
            bar = f"{'█' * filled}{'░' * (bar_len - filled)}"
            color = T.GREEN if level > 80 else T.YELLOW if level > 50 else T.RED
            status = "●" if level > 50 else "○"
            lines.append(f"  {T.CYAN}│{T.RESET}  {status} {sys_name:<12} {color}{bar}{T.RESET} {level:>3}%  {T.CYAN}│{T.RESET}")

        lines.append(f"  {T.CYAN}└────────────────────────────────────────────────────────────────────────────┘{T.RESET}")
        return lines

    def render_scan_line(self, progress):
        """Render scanning animation."""
        scan_len = 60
        filled = int(scan_len * progress / 100)
        scan_bar = f"{'▓' * filled}{'░' * (scan_len - filled)}"

        return [
            f"  {T.YELLOW}┌────────────────────────────────────────────────────────────────────────────┐{T.RESET}",
            f"  {T.YELLOW}│{T.RESET}  {T.BOLD}SCANNING{T.RESET}  [{T.BCYAN}{scan_bar}{T.RESET}] {progress:.0f}%  {T.YELLOW}│{T.RESET}",
            f"  {T.YELLOW}└────────────────────────────────────────────────────────────────────────────┘{T.RESET}",
        ]

    def render_info_panel(self):
        """Render information panel."""
        now = datetime.now()
        lines = []
        lines.append(f"  {T.GREEN}┌────────────────────────────────────────────────────────────────────────────┐{T.RESET}")
        lines.append(f"  {T.GREEN}│{T.RESET}  {T.BOLD}INFORMATION{T.RESET}  {T.DIM}───────────────────────────────────────────────{T.RESET}  {T.GREEN}│{T.RESET}")
        lines.append(f"  {T.GREEN}│{T.RESET}  {T.DIM}Date:{T.RESET} {now.strftime('%A, %B %d, %Y')}  {T.DIM}Time:{T.RESET} {now.strftime('%H:%M:%S')}  {T.GREEN}│{T.RESET}")

        if HAS_PSUTIL:
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory()
            lines.append(f"  {T.GREEN}│{T.RESET}  {T.DIM}CPU:{T.RESET} {cpu:.1f}%  {T.DIM}RAM:{T.RESET} {mem.percent:.1f}%  {T.DIM}Available:{T.RESET} {mem.available // (1024**3):.1f} GB  {T.GREEN}│{T.RESET}")

            bat = psutil.sensors_battery()
            if bat:
                bat_color = T.GREEN if bat.percent > 50 else T.YELLOW
                lines.append(f"  {T.GREEN}│{T.RESET}  {T.DIM}Battery:{T.RESET} {bat_color}{bat.percent:.0f}%{T.RESET}  {T.DIM}Status:{T.RESET} {'Charging' if bat.power_plugged else 'Discharging'}  {T.GREEN}│{T.RESET}")

        lines.append(f"  {T.GREEN}└────────────────────────────────────────────────────────────────────────────┘{T.RESET}")
        return lines

    def render_alerts(self):
        """Render alerts panel."""
        lines = []
        lines.append(f"  {T.RED}┌────────────────────────────────────────────────────────────────────────────┐{T.RESET}")
        lines.append(f"  {T.RED}│{T.RESET}  {T.BOLD}ALERTS{T.RESET}  {T.DIM}───────────────────────────────────────────────────{T.RESET}  {T.RED}│{T.RESET}")

        if self.alerts:
            for alert in self.alerts[-3:]:
                lines.append(f"  {T.RED}│{T.RESET}  ⚠ {alert}  {T.RED}│{T.RESET}")
        else:
            lines.append(f"  {T.RED}│{T.RESET}  {T.GREEN}✓ No active alerts{T.RESET}  {T.RED}│{T.RESET}")

        lines.append(f"  {T.RED}└────────────────────────────────────────────────────────────────────────────┘{T.RESET}")
        return lines

    def render_command_input(self):
        """Render command input area."""
        return [
            f"  {T.BCYAN}╔══════════════════════════════════════════════════════════════════════════════╗{T.RESET}",
            f"  {T.BCYAN}║{T.RESET}  {T.BOLD}COMMAND>{T.RESET} {T.BCYAN}█{T.RESET}                                                         {T.BCYAN}║{T.RESET}",
            f"  {T.BCYAN}╚══════════════════════════════════════════════════════════════════════════════╝{T.RESET}",
        ]


# ═══════════════════════════════════════════════════════════════
# ANIMATION ENGINE - ADVANCED
# ═══════════════════════════════════════════════════════════════
class AdvancedAnimator:
    """Advanced animation engine with multiple simultaneous effects."""

    def __init__(self):
        self.running = False
        self.thread = None
        self.mode = "idle"
        self.arc_reactor = ArcReactor()
        self.hud = JarvisHUD()
        self.frame = 0
        self.speed = 0.1

    def start(self, mode="idle"):
        self.mode = mode
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._animate, daemon=True)
            self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=0.5)

    def set_mode(self, mode):
        self.mode = mode

    def _animate(self):
        while self.running:
            self.frame += 1
            self._render_frame()
            time.sleep(self.speed)

    def _render_frame(self):
        """Render the current animation frame."""
        if self.mode == "arc_reactor":
            self._render_arc_reactor()
        elif self.mode == "hud":
            self._render_hud()
        elif self.mode == "boot":
            self._render_boot()
        elif self.mode == "thinking":
            self._render_thinking()
        elif self.mode == "speaking":
            self._render_speaking()
        elif self.mode == "listening":
            self._render_listening()
        elif self.mode == "scanning":
            self._render_scanning()
        elif self.mode == "wave":
            self._render_wave()
        elif self.mode == "pulse":
            self._render_pulse()
        else:
            self._render_idle()

    def _render_arc_reactor(self):
        """Render arc reactor animation."""
        T.pos(1, 1)
        lines = self.arc_reactor.render_frame(self.frame)
        for line in lines:
            T.clr()
            sys.stdout.write(f"\r{line}\n")
            T.flush()

    def _render_hud(self):
        """Render full HUD display."""
        T.pos(1, 1)
        lines = []
        lines.extend(self.hud.render_header())
        lines.extend(self.arc_reactor.render_frame(self.frame))
        lines.extend(self.hud.render_system_status())
        lines.extend(self.hud.render_info_panel())
        lines.extend(self.hud.render_alerts())
        for line in lines:
            T.clr()
            sys.stdout.write(f"\r{line}\n")
            T.flush()

    def _render_boot(self):
        """Render boot sequence."""
        boot_frames = [
            f"  {T.BCYAN}{T.BOLD}Initializing J.A.R.V.I.S. Systems...{T.RESET}",
            f"  {T.GREEN}✓ Neural Network Online{T.RESET}",
            f"  {T.GREEN}✓ Voice Module Active{T.RESET}",
            f"  {T.GREEN}✓ Arc Reactor Power: 100%{T.RESET}",
            f"  {T.GREEN}✓ All Systems Operational{T.RESET}",
        ]
        idx = self.frame % len(boot_frames)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r{boot_frames[idx]}")
        T.flush()

    def _render_thinking(self):
        """Render thinking animation."""
        dots = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        idx = self.frame % len(dots)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r  {T.YELLOW}{T.BOLD}{dots[idx]}{T.RESET}  {T.YELLOW}Processing your request...{T.RESET}")
        T.flush()

    def _render_speaking(self):
        """Render speaking animation with audio bars."""
        bars = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█"]
        pattern = []
        for i in range(8):
            idx = (self.frame + i) % len(bars)
            pattern.append(bars[idx])

        bar_str = "".join(pattern)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r  {T.BCYAN}♪ {T.GREEN}{bar_str}{T.RESET}  {T.GREEN}Speaking...{T.RESET}")
        T.flush()

    def _render_listening(self):
        """Render listening animation."""
        wave_frames = [
            f"  {T.GREEN}( ( ( {T.BGREEN}●{T.GREEN} ) ) )  Listening...",
            f"  {T.GREEN}( ( (  {T.BGREEN}●{T.GREEN}  ) ) )  Listening...",
            f"  {T.GREEN}( ( (   {T.BGREEN}●{T.GREEN}   ) ) )  Listening...",
            f"  {T.GREEN}( ( (    {T.BGREEN}●{T.GREEN}    ) ) )  Listening...",
            f"  {T.GREEN}( ( (   {T.BGREEN}●{T.GREEN}   ) ) )  Listening...",
            f"  {T.GREEN}( ( (  {T.BGREEN}●{T.GREEN}  ) ) )  Listening...",
        ]
        idx = self.frame % len(wave_frames)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r{wave_frames[idx]}")
        T.flush()

    def _render_scanning(self):
        """Render scanning animation."""
        scan_len = 40
        pos = self.frame % (scan_len * 2)
        if pos > scan_len:
            pos = scan_len * 2 - pos

        bar = " " * pos + "▓▓▓" + " " * (scan_len - pos - 3)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r  {T.BCYAN}▶ {bar} ◀{T.RESET}  {T.CYAN}Scanning...{T.RESET}")
        T.flush()

    def _render_wave(self):
        """Render wave animation."""
        wave_frames = [
            f"  {T.CYAN}        .       *       .{T.RESET}",
            f"  {T.CYAN}      .   *   .   .   *{T.RESET}",
            f"  {T.CYAN}    *   .   *   .   *   .{T.RESET}",
            f"  {T.CYAN}  .   *   .   *   .   *{T.RESET}",
            f"  {T.CYAN}*   .   *   .   *   .   *{T.RESET}",
            f"  {T.CYAN}  .   *   .   *   .   *{T.RESET}",
            f"  {T.CYAN}    *   .   *   .   *   .{T.RESET}",
            f"  {T.CYAN}      .   *   .   .   *{T.RESET}",
        ]
        idx = self.frame % len(wave_frames)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r{wave_frames[idx]}")
        T.flush()

    def _render_pulse(self):
        """Render pulse animation."""
        pulse_frames = [
            f"  {T.RED}     ◉{T.RESET}",
            f"  {T.RED}    ◉◉{T.RESET}",
            f"  {T.RED}   ◉◉◉{T.RESET}",
            f"  {T.RED}  ◉◉◉◉{T.RESET}",
            f"  {T.RED} ◉◉◉◉◉{T.RESET}",
            f"  {T.RED}◉◉◉◉◉◉{T.RESET}",
            f"  {T.RED} ◉◉◉◉◉{T.RESET}",
            f"  {T.RED}  ◉◉◉◉{T.RESET}",
            f"  {T.RED}   ◉◉◉{T.RESET}",
            f"  {T.RED}    ◉◉{T.RESET}",
            f"  {T.RED}     ◉{T.RESET}",
        ]
        idx = self.frame % len(pulse_frames)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r{pulse_frames[idx]}")
        T.flush()

    def _render_idle(self):
        """Render idle animation."""
        idle_frames = [
            f"  {T.DIM}{T.CYAN}        ╔══════════════════════════╗{T.RESET}",
            f"  {T.DIM}{T.CYAN}        ║   {T.BCYAN}J.A.R.V.I.S.{T.DIM}{T.CYAN}   ║{T.RESET}",
            f"  {T.DIM}{T.CYAN}        ╚══════════════════════════╝{T.RESET}",
        ]
        idx = self.frame % len(idle_frames)
        T.pos(1, 1)
        T.clr()
        sys.stdout.write(f"\r{idle_frames[idx]}")
        T.flush()


# ═══════════════════════════════════════════════════════════════
# BOOT SEQUENCE - ADVANCED
# ═══════════════════════════════════════════════════════════════
def advanced_boot_sequence():
    """Advanced boot sequence with arc reactor animation."""
    print(T.CLEAR)
    print(T.HIDE)

    arc = ArcReactor()

    # Phase 1: Arc Reactor Power Up
    print(f"\n  {T.BCYAN}{T.BOLD}ACTIVATING ARC REACTOR...{T.RESET}\n")
    time.sleep(0.5)

    for i in range(20):
        arc.power_level = i * 5
        lines = arc.render_frame(i)
        T.pos(3, 1)
        for line in lines:
            T.clr()
            sys.stdout.write(f"\r{line}\n")
        T.flush()
        time.sleep(0.1)

    print(f"\n  {T.GREEN}{T.BOLD}✓ ARC REACTOR ONLINE - POWER: 100%{T.RESET}\n")
    time.sleep(0.3)

    # Phase 2: System Initialization
    systems = [
        ("Initializing Neural Networks", 0.8),
        ("Loading AI Core Modules", 0.6),
        ("Calibrating Voice Recognition", 0.5),
        ("Connecting to Global Network", 0.7),
        ("Loading Security Protocols", 0.4),
        ("Syncing Memory Banks", 0.5),
        ("Activating HUD Systems", 0.6),
        ("Running Diagnostics", 0.4),
    ]

    print(f"  {T.BCYAN}{T.BOLD}SYSTEM INITIALIZATION{T.RESET}\n")

    for label, dur in systems:
        bar_len = 40
        for i in range(bar_len + 1):
            pct = i / bar_len
            filled = int(bar_len * pct)
            bar = f"{'█' * filled}{'░' * (bar_len - filled)}"
            color = T.GREEN if pct < 0.6 else T.YELLOW if pct < 0.85 else T.BCYAN
            sys.stdout.write(f"\r  {T.DIM}{label}:{T.RESET} {color}[{bar}] {T.WHITE}{int(pct*100):>3}%{T.RESET}")
            T.flush()
            time.sleep(dur / bar_len)
        print(f"  {T.GREEN}✓{T.RESET}")

    print()

    # Phase 3: Final Status
    print(f"  {T.BCYAN}{'═'*60}{T.RESET}")
    print(f"  {T.BCYAN}║{T.RESET}  {T.BCYAN}{T.BOLD}J.A.R.V.I.S. ADVANCED AI SYSTEM v3.0{T.RESET}  {T.BCYAN}║{T.RESET}")
    print(f"  {T.BCYAN}{'═'*60}{T.RESET}")
    print()
    print(f"  {T.GREEN}{T.BOLD}  ✓ All Systems Operational{T.RESET}")
    print(f"  {T.GREEN}{T.BOLD}  ✓ Arc Reactor: 100% Power{T.RESET}")
    print(f"  {T.GREEN}{T.BOLD}  ✓ AI Core: Online{T.RESET}")
    print(f"  {T.GREEN}{T.BOLD}  ✓ Voice Module: Active{T.RESET}")
    print(f"  {T.GREEN}{T.BOLD}  ✓ Security: Enabled{T.RESET}")
    print()
    print(f"  {T.DIM}  Type 'help' for available commands{T.RESET}")
    print(f"  {T.DIM}  Say 'Hello Jarvis' to activate voice{T.RESET}")
    print()

    time.sleep(1)


# ═══════════════════════════════════════════════════════════════
# EFFECTS & UTILITIES
# ═══════════════════════════════════════════════════════════════
def typing_effect(text, delay=0.03):
    """Typewriter effect for text."""
    for char in text:
        sys.stdout.write(char)
        T.flush()
        time.sleep(delay)
    print()

def matrix_rain(duration=3):
    """Matrix-style falling characters."""
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789@#$%^&*()"
    end_time = time.time() + duration
    while time.time() < end_time:
        line = "".join([chars[int(time.time() * 100 + i) % len(chars)] for i in range(60)])
        print(f"  {T.GREEN}{line}{T.RESET}")
        time.sleep(0.05)

def hologram_effect(text):
    """Hologram-style text display."""
    frames = [
        f"  {T.DIM}{T.CYAN}┌{'─' * (len(text) + 4)}┐{T.RESET}",
        f"  {T.CYAN}│{T.RESET}  {T.CYAN}{text}{T.RESET}  {T.CYAN}│{T.RESET}",
        f"  {T.DIM}{T.CYAN}└{'─' * (len(text) + 4)}┘{T.RESET}",
    ]
    for frame in frames:
        print(frame)
        time.sleep(0.1)

def progress_animation(label, duration=2):
    """Advanced progress animation."""
    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    end_time = time.time() + duration
    idx = 0
    while time.time() < end_time:
        for s in spinner:
            sys.stdout.write(f"\r  {T.CYAN}{s} {label}...{T.RESET}")
            T.flush()
            time.sleep(0.1)
            idx += 1

def flash_effect(text, times=3):
    """Flash text effect."""
    for _ in range(times):
        print(f"\r  {T.BWHITE}{text}{T.RESET}")
        time.sleep(0.1)
        print(f"\r  {T.DIM}{text}{T.RESET}")
        time.sleep(0.1)

def glitch_effect(text):
    """Glitch text effect."""
    glitch_chars = "!@#$%^&*()_+-=[]{}|;':\",./<>?`~"
    for _ in range(3):
        glitched = "".join([c if random.random() > 0.3 else random.choice(glitch_chars) for c in text])
        print(f"\r  {T.RED}{glitched}{T.RESET}")
        time.sleep(0.05)
    print(f"\r  {T.GREEN}{text}{T.RESET}")

def power_up_effect():
    """Power up animation."""
    frames = [
        f"  {T.DIM}○{T.RESET}",
        f"  {T.RED}◉{T.RESET}",
        f"  {T.YELLOW}◉◉{T.RESET}",
        f"  {T.GREEN}◉◉◉{T.RESET}",
        f"  {T.BCYAN}◉◉◉◉{T.RESET}",
        f"  {T.BWHITE}★ ◉ ◉ ◉ ★{T.RESET}",
    ]
    for frame in frames:
        print(f"\r{frame}")
        time.sleep(0.15)

import random  # Import for glitch effect

# ═══════════════════════════════════════════════════════════════
# MAIN INTERFACE
# ═══════════════════════════════════════════════════════════════
class JarvisAdvancedGUI:
    """Advanced JARVIS GUI with all effects."""

    def __init__(self):
        self.animator = AdvancedAnimator()
        self.arc_reactor = ArcReactor()
        self.hud = JarvisHUD()

    def show_arc_reactor(self, duration=5):
        """Show arc reactor animation."""
        self.animator.set_mode("arc_reactor")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_hud(self, duration=5):
        """Show full HUD display."""
        self.animator.set_mode("hud")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_boot(self):
        """Show boot sequence."""
        advanced_boot_sequence()

    def show_thinking(self, duration=3):
        """Show thinking animation."""
        self.animator.set_mode("thinking")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_speaking(self, duration=3):
        """Show speaking animation."""
        self.animator.set_mode("speaking")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_listening(self, duration=5):
        """Show listening animation."""
        self.animator.set_mode("listening")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_scanning(self, duration=3):
        """Show scanning animation."""
        self.animator.set_mode("scanning")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def show_wave(self, duration=3):
        """Show wave animation."""
        self.animator.set_mode("wave")
        self.animator.start()
        time.sleep(duration)
        self.animator.stop()

    def demo_all_effects(self):
        """Demo all available effects."""
        print(T.CLEAR)
        print(f"\n  {T.BCYAN}{T.BOLD}J.A.R.V.I.S. ADVANCED GUI - EFFECTS DEMO{T.RESET}\n")

        effects = [
            ("Arc Reactor", self.show_arc_reactor),
            ("HUD Display", self.show_hud),
            ("Thinking", self.show_thinking),
            ("Speaking", self.show_speaking),
            ("Listening", self.show_listening),
            ("Scanning", self.show_scanning),
            ("Wave", self.show_wave),
        ]

        for name, func in effects:
            print(f"\n  {T.YELLOW}▶ {name}:{T.RESET}")
            func(2)
            time.sleep(0.5)

        print(f"\n  {T.GREEN}{T.BOLD}✓ Demo Complete!{T.RESET}\n")


# ═══════════════════════════════════════════════════════════════
# EXPORT FOR JARVIS ULTIMATE
# ═══════════════════════════════════════════════════════════════
def create_advanced_gui():
    """Create and return advanced GUI instance."""
    return JarvisAdvancedGUI()


if __name__ == "__main__":
    gui = JarvisAdvancedGUI()
    gui.show_boot()
