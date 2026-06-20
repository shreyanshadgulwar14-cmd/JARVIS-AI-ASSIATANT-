import os
import sys
import time
import math
import random
import threading
import tkinter as tk
from tkinter import simpledialog
import psutil

# Import the core engine and utilities from jarvis_ultimate
from jarvis_ultimate import CommandEngine, speak, HAS_SPEECH, ContinuousListener, DATA_DIR, save_json, C

class JarvisVideoGUI:
    def __init__(self):
        print(f"  {C.CYAN}Initializing Ultimate Omni-Holographic Engine...{C.RESET}")
        self.engine = CommandEngine()
        self.root = tk.Tk()
        self.root.title("J.A.R.V.I.S. - ULTIMATE OMNI HUD")
        self.root.configure(bg="#000205")
        
        self.root.attributes("-fullscreen", True)
        self.root.bind("<Escape>", lambda e: self.root.attributes("-fullscreen", False))
        
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.W, self.H = sw, sh
        self.FACE_SZ = min(int(sh * 0.45), 450)
        self.FCX = sw // 2
        self.FCY = int(sh * 0.45)
        
        self.tick = 0; self.speaking = False; self.muted = False; self.thinking = False; self.listening = False
        
        # Arc Reactor & Aesthetics State
        self.scan_angle = 0.0; self.scan2_angle = 180.0
        self.rings_spin = [0.0, 120.0, 240.0, 45.0, 290.0, 15.0, 310.0]
        self.pulse_r = [0.0, self.FACE_SZ * 0.26, self.FACE_SZ * 0.52]
        self.status_blink = True
        self.data_cascade = [random.randint(0, sh) for _ in range(12)] # Reduced for performance
        
        # System data state
        self.cpu_history = [0]*40
        self.ram_history = [0]*40
        self.net_history = [0]*40
        
        # Tabs state
        self.tabs = ["CORE", "SYS CONTROL", "NETWORK & WEB", "APPS & MEDIA", "AI & VISION", "SMART & SHOPPING"]
        self.active_tab = "CORE"
        self.tab_rects = []
        self.active_buttons = []
        
        # HUD Colors
        self.J_CYAN = "#00f3ff"
        self.J_BLUE = "#0066cc"
        self.J_DARK = "#000814"
        self.J_GLOW = "#00e5ff"
        self.J_ORANGE = "#ff5500" 

        self._build_ui()
        self._animate()

    def _build_ui(self):
        W, H = self.W, self.H
        self.bg = tk.Canvas(self.root, width=W, height=H, bg="#000205", highlightthickness=0)
        self.bg.place(x=0, y=0)
        self.bg.bind("<Button-1>", self._on_canvas_click)
        
        # Original JARVIS Titles
        self.bg.create_text(W//2, 40, text="J . A . R . V . I . S .   O P E R A T I N G   S Y S T E M", fill=self.J_CYAN, font=("Consolas", 18, "bold", "italic"), tags="title")
        self.bg.create_text(W//2, 70, text="MARK V - ULTIMATE OMNI HUD ACTIVE", fill=self.J_BLUE, font=("Consolas", 10), tags="subtitle")
        self.bg.create_line(W//2 - 300, 85, W//2 + 300, 85, fill=self.J_BLUE, width=1, dash=(4,4), tags="line1")

        # Log Terminal
        LW = int(W * 0.4); LH = 120; LOG_Y = H - LH - 80
        self.log_frame = tk.Frame(self.root, bg=self.J_DARK, highlightbackground=self.J_CYAN, highlightthickness=1)
        self.log_frame.place(x=(W-LW)//2, y=LOG_Y, width=LW, height=LH)
        self.log_text = tk.Text(self.log_frame, fg=self.J_CYAN, bg=self.J_DARK, insertbackground=self.J_CYAN,
                                borderwidth=0, wrap="word", font=("Consolas", 10), padx=10, pady=5)
        self.log_text.pack(fill="both", expand=True)
        self.log_text.configure(state="disabled")
        self.log_text.tag_config("you", foreground="#ffffff")
        self.log_text.tag_config("ai", foreground=self.J_CYAN)
        self.log_text.tag_config("sys", foreground=self.J_BLUE)
        
        # Input Field
        INPUT_Y = LOG_Y + LH + 5; BTN_W = 100; INP_W = LW - BTN_W - 5; x0 = (W - LW) // 2
        self._input_var = tk.StringVar()
        self._input_entry = tk.Entry(self.root, textvariable=self._input_var, fg=self.J_CYAN, bg="#000510",
                                     insertbackground=self.J_CYAN, borderwidth=0, font=("Consolas", 12),
                                     highlightthickness=1, highlightbackground=self.J_BLUE)
        self._input_entry.place(x=x0, y=INPUT_Y, width=INP_W, height=36)
        self._input_entry.bind("<Return>", self._on_submit)
        
        self._send_btn = tk.Button(self.root, text="TRANSMIT", command=self._on_submit,
                                   fg="#000000", bg=self.J_CYAN, activeforeground="#000000",
                                   activebackground=self.J_GLOW, font=("Consolas", 10, "bold"), borderwidth=0)
        self._send_btn.place(x=x0+INP_W+5, y=INPUT_Y, width=BTN_W, height=36)
        
        # Mic Online/Offline Box
        self._mute_canvas = tk.Canvas(self.root, width=120, height=36, bg="#000205", highlightthickness=0, cursor="hand2")
        self._mute_canvas.place(x=40, y=H-100)
        self._mute_canvas.bind("<Button-1>", lambda e: self._toggle_mute())
        self._draw_mute()

        # Traditional Corner Controls
        btn_y = H - 50
        tk.Button(self.root, text="VOICE SYSTEM", command=self._toggle_voice, fg=self.J_CYAN, bg="#000510", font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN).place(x=W-130, y=btn_y, width=110, height=30)
        tk.Button(self.root, text="KEYS", command=self._set_api_key, fg=self.J_CYAN, bg="#000510", font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN).place(x=W-250, y=btn_y, width=110, height=30)
        tk.Button(self.root, text="CONTINUOUS", command=self._start_continuous, fg=self.J_CYAN, bg="#000510", font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN).place(x=20, y=btn_y, width=100, height=30)
        tk.Button(self.root, text="CONVERSATION", command=self._start_conversation, fg=self.J_CYAN, bg="#000510", font=("Consolas", 9), borderwidth=1, highlightthickness=1, highlightbackground=self.J_CYAN).place(x=130, y=btn_y, width=110, height=30)

        self.root.bind("<F4>", lambda e: self._toggle_mute())
        self.root.bind("<F5>", lambda e: self._toggle_voice())

    def _draw_mute(self):
        c = self._mute_canvas; c.delete("all")
        if self.muted:
            c.create_rectangle(1,1,119,35,outline="#ff0044",fill="#1a0008",width=1)
            c.create_text(60,18,text="MIC OFFLINE",fill="#ff0044",font=("Consolas",10,"bold"))
        else:
            c.create_rectangle(1,1,119,35,outline=self.J_CYAN,fill=self.J_DARK,width=1)
            c.create_text(60,18,text="MIC ONLINE",fill=self.J_CYAN,font=("Consolas",10,"bold"))

    def _on_canvas_click(self, event):
        x, y = event.x, event.y
        for (x1, y1, x2, y2, tab_name) in self.tab_rects:
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.active_tab = tab_name
                return
        for (x1, y1, x2, y2, cmd) in self.active_buttons:
            if x1 <= x <= x2 and y1 <= y <= y2:
                self.write_log(f"You: [UI CLICK] {cmd}")
                threading.Thread(target=self._process_cmd, args=(cmd,), daemon=True).start()
                self.bg.create_rectangle(x1, y1, x2, y2, fill=self.J_CYAN, stipple="gray50")
                return

    def _animate(self):
        self.tick += 1; t = self.tick
        self.scan_angle = (self.scan_angle + 2.5) % 360
        self.scan2_angle = (self.scan2_angle - 1.5) % 360
        
        speeds = [1.2, -0.8, 2.5, -1.5, 0.5, -2.0, 1.0]
        for i in range(len(self.rings_spin)):
            self.rings_spin[i] = (self.rings_spin[i] + speeds[i]) % 360
        
        new_p = []
        for pr in self.pulse_r:
            pr += 2.0 if self.speaking else 0.8
            if pr > self.FACE_SZ: pr = 0
            new_p.append(pr)
        self.pulse_r = new_p
        
        # Data Cascade
        for i in range(len(self.data_cascade)):
            self.data_cascade[i] = (self.data_cascade[i] + random.randint(5, 15)) % self.H

        if t % 20 == 0: self.status_blink = not self.status_blink
        if t % 10 == 0:
            self.cpu_history.pop(0); self.cpu_history.append(psutil.cpu_percent())
            self.ram_history.pop(0); self.ram_history.append(psutil.virtual_memory().percent)
            self.net_history.pop(0); self.net_history.append(random.randint(10, 100))
            
        self._draw()
        self.root.after(80, self._animate) # 12.5 FPS for significant performance boost

    def _create_btn(self, c, x, y, w, h, text, cmd, is_alert=False):
        color = "#ff0044" if is_alert else self.J_CYAN
        bg_col = "#220011" if is_alert else self.J_DARK
        c.create_rectangle(x, y, x+w, y+h, outline=color, fill=bg_col, width=1)
        c.create_text(x+w//2, y+h//2, text=text, fill=color, font=("Consolas", 9, "bold"))
        self.active_buttons.append((x, y, x+w, y+h, cmd))

    def _draw_hud_frame(self, c, x, y, w, h, title):
        c.create_rectangle(x, y, x+w, y+h, outline=self.J_BLUE, width=1)
        c.create_line(x, y+20, x, y, x+20, y, fill=self.J_CYAN, width=2)
        c.create_line(x+w-20, y, x+w, y, x+w, y+20, fill=self.J_CYAN, width=2)
        c.create_line(x, y+h-20, x, y+h, x+20, y+h, fill=self.J_CYAN, width=2)
        c.create_line(x+w-20, y+h, x+w, y+h, x+w, y+h-20, fill=self.J_CYAN, width=2)
        c.create_rectangle(x, y-25, x+150, y, fill=self.J_BLUE, outline="")
        c.create_text(x+10, y-12, text=title, fill="#000000", font=("Consolas", 10, "bold"), anchor="w")

    def _draw_waveform(self, c, x, y, w, h, data, color):
        c.create_rectangle(x, y, x+w, y+h, outline="#003355", width=1)
        if not data: return
        max_val = max(100, max(data))
        points = []
        step = w / (len(data) - 1)
        for i, val in enumerate(data):
            points.extend([x + i * step, y + h - (val / max_val * h)])
        if len(points) >= 4:
            c.create_line(*points, fill=color, width=2, smooth=True)

    def _draw_video1_aesthetics(self, c, W, H, t):
        # Data Cascade edges
        for i, dy in enumerate(self.data_cascade[:6]):
            x = 10 + i * 15
            c.create_text(x, dy, text=str(random.randint(0, 9)), fill=self.J_BLUE, font=("Consolas", 8))
        for i, dy in enumerate(self.data_cascade[6:]):
            x = W - 10 - i * 15
            c.create_text(x, dy, text=str(random.randint(0, 9)), fill=self.J_BLUE, font=("Consolas", 8))
            
        # Static Hex Grids (Drawn once to save massive CPU)
        if len(self.bg.find_withtag("static_hex")) == 0:
            hx_y = 120; h_rad = 15
            for col in range(4):
                for row in range(5):
                    hx = 60 + col * (h_rad * 1.5); hy = hx_y + row * (h_rad * 1.7) + (col % 2) * h_rad * 0.8
                    pts = []
                    for i in range(6): pts.extend([hx + h_rad * math.cos(i*math.pi/3), hy + h_rad * math.sin(i*math.pi/3)])
                    if random.random() > 0.3: self.bg.create_polygon(*pts, outline=self.J_BLUE, fill="", width=1, tags=("static_hex", "static_bg"))
                    
                    rx = W - 60 - col * (h_rad * 1.5)
                    pts_r = []
                    for i in range(6): pts_r.extend([rx + h_rad * math.cos(i*math.pi/3), hy + h_rad * math.sin(i*math.pi/3)])
                    if random.random() > 0.3: self.bg.create_polygon(*pts_r, outline=self.J_BLUE, fill="", width=1, tags=("static_hex", "static_bg"))
                    
        # Spinning mini-arcs corners
        for cx, cy in [(120, H-200), (W-120, H-200)]:
            c.create_oval(cx-30, cy-30, cx+30, cy+30, outline=self.J_DARK, width=2)
            c.create_arc(cx-40, cy-40, cx+40, cy+40, start=self.rings_spin[2], extent=120, outline=self.J_CYAN, width=3, style="arc")
            c.create_arc(cx-50, cy-50, cx+50, cy+50, start=-self.rings_spin[3], extent=60, outline=self.J_BLUE, width=1, style="arc")

    def _draw_pure_arc_reactor(self, c, CX, CY, SZ, t):
        base_color = self.J_CYAN if not self.speaking else self.J_ORANGE
        core_color = self.J_GLOW if not self.speaking else "#ffaa00"
        
        bg_r = SZ * 0.95
        c.create_oval(CX-bg_r, CY-bg_r, CX+bg_r, CY+bg_r, outline="#001122", width=1)
        
        outer_r = SZ * 0.85
        for s in range(0, 360, 15):
            start = (s + self.rings_spin[0]) % 360
            c.create_arc(CX-outer_r, CY-outer_r, CX+outer_r, CY+outer_r, start=start, extent=10, outline=self.J_BLUE, width=4, style="arc")
            
        mesh_r = SZ * 0.75
        c.create_oval(CX-mesh_r, CY-mesh_r, CX+mesh_r, CY+mesh_r, outline=self.J_CYAN, width=1, dash=(2, 4))
        
        shield_r = SZ * 0.65
        for s in range(0, 360, 120):
            start = (s + self.rings_spin[1]) % 360
            c.create_arc(CX-shield_r, CY-shield_r, CX+shield_r, CY+shield_r, start=start, extent=80, outline=base_color, width=8, style="arc")
            c.create_arc(CX-shield_r+8, CY-shield_r+8, CX+shield_r-8, CY+shield_r-8, start=start+10, extent=60, outline=self.J_BLUE, width=3, style="arc")

        spoke_r1 = SZ * 0.45; spoke_r2 = SZ * 0.60
        num_spokes = 8
        spoke_offset = math.radians(self.rings_spin[2])
        for i in range(num_spokes):
            angle = spoke_offset + (i * 2 * math.pi / num_spokes)
            x1 = CX + spoke_r1 * math.cos(angle); y1 = CY + spoke_r1 * math.sin(angle)
            x2 = CX + spoke_r2 * math.cos(angle); y2 = CY + spoke_r2 * math.sin(angle)
            c.create_line(x1, y1, x2, y2, fill=self.J_CYAN, width=3)
            cx = CX + (spoke_r2+5) * math.cos(angle); cy = CY + (spoke_r2+5) * math.sin(angle)
            c.create_oval(cx-3, cy-3, cx+3, cy+3, fill=core_color, outline="")

        inner_r = SZ * 0.35
        for s in range(0, 360, 45):
            start = (s + self.rings_spin[3]) % 360
            c.create_arc(CX-inner_r, CY-inner_r, CX+inner_r, CY+inner_r, start=start, extent=30, outline=self.J_BLUE, width=12, style="arc")
            
        tri_r = SZ * 0.20
        tri_pts = []
        tri_angle = math.radians(self.rings_spin[4])
        for i in range(3):
            a = tri_angle + (i * 2 * math.pi / 3)
            tri_pts.extend([CX + tri_r * math.cos(a), CY + tri_r * math.sin(a)])
        c.create_polygon(*tri_pts, outline=core_color, fill="", width=3)
        c.create_polygon(*tri_pts, outline=self.J_CYAN, fill="", width=1) 
        
        pulse = int(50 + 40 * math.sin(t * 0.2))
        pulse_r = SZ * 0.10 + (math.sin(t * 0.4) * 10 if self.speaking else math.sin(t * 0.1) * 3)
        c.create_oval(CX-pulse_r, CY-pulse_r, CX+pulse_r, CY+pulse_r, outline=core_color, fill=f"#00{pulse:02x}{pulse:02x}", width=2)
        c.create_oval(CX-pulse_r/2, CY-pulse_r/2, CX+pulse_r/2, CY+pulse_r/2, fill="#ffffff", outline="")

        sr = SZ * 0.90
        c.create_arc(CX-sr, CY-sr, CX+sr, CY+sr, start=self.scan_angle, extent=45, outline=self.J_CYAN, width=2, style="arc")
        c.create_arc(CX-sr, CY-sr, CX+sr, CY+sr, start=self.scan2_angle, extent=30, outline=self.J_BLUE, width=4, style="arc")
        
        br = SZ * 0.98; b_len = 30
        for dx, dy in [(-1,-1), (1,-1), (-1,1), (1,1)]:
            bx = CX + dx * br; by = CY + dy * br
            c.create_line(bx, by, bx - dx * b_len, by, fill=self.J_CYAN, width=2)
            c.create_line(bx, by, bx, by - dy * b_len, fill=self.J_CYAN, width=2)

    def _draw(self):
        c = self.bg; W, H, t = self.W, self.H, self.tick
        FCX, FCY, FW = self.FCX, self.FCY, self.FACE_SZ
        
        # We only delete items not tagged 'title', 'subtitle', 'line1' to save performance on static elements if possible
        # Actually for simplicity just delete non-statics, or simply clear all but we recreate title in _build_ui... wait!
        # _build_ui creates them, so if we delete("all") they disappear!
        # We must use tags to delete only dynamic things.
        c.delete("dynamic")
        self.active_buttons.clear()

        # Helper override for create calls to auto-tag
        def create_rect(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_rectangle(*args, **kwargs)
        def create_text(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_text(*args, **kwargs)
        def create_line(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_line(*args, **kwargs)
        def create_poly(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_polygon(*args, **kwargs)
        def create_arc(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_arc(*args, **kwargs)
        def create_oval(*args, **kwargs): kwargs['tags'] = "dynamic"; return self.bg.create_oval(*args, **kwargs)

        # 0. AESTHETICS FROM VIDEO 1
        self._draw_video1_aesthetics(c, W, H, t)

        # 1. PROGRAMMATIC ARC REACTOR
        self._draw_pure_arc_reactor(c, FCX, FCY, FW, t)

        # 2. TABS
        tab_w = 160; tab_h = 30; start_x = W//2 - (len(self.tabs)*tab_w)//2; tab_y = 100
        self.tab_rects.clear()
        for i, tab in enumerate(self.tabs):
            tx1 = start_x + i * tab_w; tx2 = tx1 + tab_w - 5; ty1 = tab_y; ty2 = tab_y + tab_h
            self.tab_rects.append((tx1, ty1, tx2, ty2, tab))
            is_active = (self.active_tab == tab)
            bg_color = self.J_CYAN if is_active else "#001122"
            fg_color = "#000000" if is_active else self.J_CYAN
            create_poly(tx1+10, ty1, tx2, ty1, tx2-10, ty2, tx1, ty2, fill=bg_color, outline=self.J_CYAN)
            create_text(tx1 + tab_w//2, ty1 + 15, text=f"{tab}", fill=fg_color, font=("Consolas", 9, "bold"))

        # 3. FLOATING WINDOWS
        PW = 340; PH = 480
        LY = H//2 - PH//2; RY = H//2 - PH//2
        LX = 100; RX = W - PW - 100  # Shifted inwards to make room for aesthetics
        
        # ─── CORE ───
        if self.active_tab == "CORE":
            self._draw_hud_frame(c, LX, LY, PW, PH, "SYS.CORE.DIAGNOSTICS")
            create_text(LX+20, LY+20, text=f"CPU LOAD: {self.cpu_history[-1]}%", fill=self.J_CYAN, font=("Consolas", 10), anchor="w")
            self._draw_waveform(c, LX+20, LY+40, PW-40, 60, self.cpu_history, self.J_GLOW)
            create_text(LX+20, LY+120, text=f"RAM ALLOCATION: {self.ram_history[-1]}%", fill=self.J_CYAN, font=("Consolas", 10), anchor="w")
            self._draw_waveform(c, LX+20, LY+140, PW-40, 60, self.ram_history, self.J_BLUE)
            
            create_text(LX+20, LY+230, text="COMMAND OVERRIDES:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, LX+20, LY+250, 140, 30, "SYSTEM SNAPSHOT", "system snapshot")
            self._create_btn(c, LX+170, LY+250, 140, 30, "CLEAR MEMORY", "clear memory")
            self._create_btn(c, LX+20, LY+290, 140, 30, "HISTORY RECENT", "recent")
            self._create_btn(c, LX+170, LY+290, 140, 30, "REBOOT SYSTEM", "restart pc", is_alert=True)
            self._create_btn(c, LX+20, LY+330, 290, 40, "CRITICAL: LOCK WORKSTATION", "lock screen", is_alert=True)

            self._draw_hud_frame(c, RX, RY, PW, PH, "AI.CORTEX")
            create_text(RX+20, RY+30, text="NEURAL ENGINE: GEMINI 2.5 PRO", fill=self.J_GLOW, font=("Consolas", 12, "bold"), anchor="w")
            create_text(RX+20, RY+60, text=f"PROVIDER STATUS: ONLINE", fill=self.J_CYAN, font=("Consolas", 10), anchor="w")
            self._create_btn(c, RX+20, LY+100, 140, 30, "SWITCH PROVIDER", "providers")
            self._create_btn(c, RX+170, LY+100, 140, 30, "AGENT BUILDER", "open agent builder")
            self._create_btn(c, RX+20, LY+140, 290, 30, "OPEN CLAUDE DEV", "open claude")
            
            rad_cx, rad_cy, rad_r = RX + PW//2, RY + 280, 80
            create_oval(rad_cx-rad_r, rad_cy-rad_r, rad_cx+rad_r, rad_cy+rad_r, outline=self.J_BLUE, width=1)
            create_oval(rad_cx-rad_r//2, rad_cy-rad_r//2, rad_cx+rad_r//2, rad_cy+rad_r//2, outline=self.J_BLUE, width=1)
            sweep_rad = math.radians(t * 4)
            create_line(rad_cx, rad_cy, rad_cx + rad_r * math.cos(sweep_rad), rad_cy + rad_r * math.sin(sweep_rad), fill=self.J_GLOW, width=2)
            
        # ─── SYS CONTROL ───
        elif self.active_tab == "SYS CONTROL":
            self._draw_hud_frame(c, LX, LY, PW, PH, "OS.CONTROLS")
            create_text(LX+20, LY+20, text="DESKTOP ENVIRONMENT:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, LX+20, LY+50, 140, 30, "TASK MANAGER", "open task manager")
            self._create_btn(c, LX+170, LY+50, 140, 30, "EXPLORER", "open explorer")
            self._create_btn(c, LX+20, LY+90, 140, 30, "CMD PROMPT", "open cmd")
            self._create_btn(c, LX+170, LY+90, 140, 30, "DESKTOP ICONS", "desktop icons")
            self._create_btn(c, LX+20, LY+130, 290, 30, "ORGANIZE DESKTOP", "organize desktop")
            
            create_text(LX+20, LY+180, text="AUDIO SUBSYSTEM:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, LX+20, LY+210, 90, 30, "VOL UP", "volume up")
            self._create_btn(c, LX+120, LY+210, 90, 30, "VOL DOWN", "volume down")
            self._create_btn(c, LX+220, LY+210, 90, 30, "MUTE", "mute", is_alert=True)
            
            self._draw_hud_frame(c, RX, RY, PW, PH, "HW.CONTROLS")
            self._create_btn(c, RX+20, LY+50, 290, 30, "INCREASE BRIGHTNESS", "brightness up")
            self._create_btn(c, RX+20, LY+90, 290, 30, "DECREASE BRIGHTNESS", "brightness down")
            self._create_btn(c, RX+20, LY+130, 290, 30, "BLUETOOTH PANEL", "bluetooth")
            self._create_btn(c, RX+20, LY+170, 290, 30, "SYSTEM SETTINGS", "open settings")

        # ─── NETWORK & WEB ───
        elif self.active_tab == "NETWORK & WEB":
            self._draw_hud_frame(c, LX, LY, PW, PH, "NET.LINK.WEB")
            create_text(LX+20, LY+20, text=f"TRAFFIC: {self.net_history[-1]} MB/s", fill=self.J_CYAN, font=("Consolas", 10), anchor="w")
            self._draw_waveform(c, LX+20, LY+40, PW-40, 60, self.net_history, "#ffaa00")
            create_text(LX+20, LY+130, text="BROWSER INJECTION:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, LX+20, LY+160, 140, 30, "OPEN CHROME", "open chrome")
            self._create_btn(c, LX+170, LY+160, 140, 30, "OPEN BRAVE", "open brave")
            self._create_btn(c, LX+20, LY+200, 290, 30, "SEARCH GOOGLE", "search google for latest news")
            
            self._draw_hud_frame(c, RX, RY, PW, PH, "MAPS.UPLINK")
            self._create_btn(c, RX+20, RY+40, 140, 30, "GOOGLE MAPS", "open maps")
            self._create_btn(c, RX+170, RY+40, 140, 30, "TRAFFIC MAP", "traffic map")
            self._create_btn(c, RX+20, RY+80, 290, 30, "MY LOCATION", "where am i")
            
            for i in range(10):
                create_line(RX+20, RY+140+i*20, RX+PW-20, RY+140+i*20, fill="#002244")
                create_line(RX+20+i*30, RY+140, RX+20+i*30, RY+330, fill="#002244")
            create_oval(RX+PW//2-5, RY+240-5, RX+PW//2+5, RY+240+5, fill=self.J_GLOW)
            create_oval(RX+PW//2-15, RY+240-15, RX+PW//2+15, RY+240+15, outline=self.J_GLOW)

        # ─── APPS & MEDIA ───
        elif self.active_tab == "APPS & MEDIA":
            self._draw_hud_frame(c, LX, LY, PW, PH, "SOFTWARE.SUITE")
            apps = [("NOTEPAD", "open notepad"), ("CALCULATOR", "open calculator"), 
                    ("PAINT", "open paint"), ("VS CODE", "open vscode"),
                    ("WORD", "open word"), ("EXCEL", "open excel")]
            for i, (name, cmd) in enumerate(apps):
                x_off = 20 if i%2==0 else 170
                y_off = 40 + (i//2)*40
                self._create_btn(c, LX+x_off, LY+y_off, 140, 30, name, cmd)

            self._draw_hud_frame(c, RX, RY, PW, PH, "MEDIA.DECK")
            self._create_btn(c, RX+20, RY+40, 140, 30, "SPOTIFY", "open spotify")
            self._create_btn(c, RX+170, RY+40, 140, 30, "VLC PLAYER", "open vlc")
            self._create_btn(c, RX+20, RY+80, 140, 30, "PREVIOUS", "previous")
            self._create_btn(c, RX+170, RY+80, 140, 30, "NEXT TRACK", "next")
            self._create_btn(c, RX+20, RY+120, 290, 40, "PLAY / PAUSE", "play pause")

        # ─── AI & VISION ───
        elif self.active_tab == "AI & VISION":
            self._draw_hud_frame(c, LX, LY, PW, PH, "OPTICS.VISION")
            self._create_btn(c, LX+20, LY+40, 290, 40, "ANALYZE SCREEN", "read my screen")
            self._create_btn(c, LX+20, LY+90, 290, 30, "TAKE SCREENSHOT", "take screenshot")
            self._create_btn(c, LX+20, LY+130, 290, 30, "OPEN CAMERA", "open camera")
            self._create_btn(c, LX+20, LY+170, 290, 30, "CAMERA PICTURE", "take a picture")
            self._create_btn(c, LX+20, LY+210, 290, 40, "JARVIS 3D VIEWER", "open 3d viewer", is_alert=True)
            
            self._draw_hud_frame(c, RX, RY, PW, PH, "MARK 39 AUTOMATION")
            create_text(RX+20, RY+40, text="ADVANCED MARK 39 CAPABILITIES:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, RX+20, RY+70, 140, 30, "FLIGHT FINDER", "find flights")
            self._create_btn(c, RX+170, RY+70, 140, 30, "WEATHER RADAR", "weather report")
            self._create_btn(c, RX+20, RY+110, 290, 30, "GAME UPDATER & LAUNCHER", "update games")
            self._create_btn(c, RX+20, RY+150, 290, 30, "DEV AGENT ASSISTANT", "dev agent")
            self._create_btn(c, RX+20, RY+190, 290, 30, "CODE HELPER", "code helper")
            self._create_btn(c, RX+20, RY+230, 290, 30, "SEND MESSAGES", "send message")

        # ─── SMART & SHOPPING ───
        elif self.active_tab == "SMART & SHOPPING":
            self._draw_hud_frame(c, LX, LY, PW, PH, "COMMERCE.LINK")
            create_text(LX+20, LY+40, text="QUICK ORDERS:", fill=self.J_CYAN, font=("Consolas", 10, "bold"), anchor="w")
            self._create_btn(c, LX+20, LY+70, 140, 30, "ORDER SWIGGY", "order food from swiggy")
            self._create_btn(c, LX+170, LY+70, 140, 30, "ORDER ZOMATO", "order pizza from zomato")
            self._create_btn(c, LX+20, LY+110, 140, 30, "AMAZON SEARCH", "search laptops on amazon")
            self._create_btn(c, LX+170, LY+110, 140, 30, "FLIPKART", "open flipkart")
            self._create_btn(c, LX+20, LY+150, 290, 30, "TRACK MY ORDER", "track order")
            
            self._draw_hud_frame(c, RX, RY, PW, PH, "SMART.HOME.MOBILE")
            self._create_btn(c, RX+20, RY+50, 290, 30, "MOBILE BATTERY", "phone battery")
            self._create_btn(c, RX+20, RY+90, 290, 30, "MOBILE VOLUME UP", "phone volume up")
            self._create_btn(c, RX+20, RY+130, 290, 30, "MOBILE SYNC", "phone files")
            create_text(RX+20, RY+180, text="IoT LINK OFFLINE", fill="#ff0044", font=("Consolas", 10, "bold"), anchor="w")

        if self.thinking: create_text(FCX, FCY+FW+20, text="SPEECH RECOGNITION: THINKING...", fill=self.J_CYAN, font=("Consolas", 14, "bold"))
        elif self.speaking: create_text(FCX, FCY+FW+20, text="SPEECH RECOGNITION: PROCESSING COMMAND...", fill=self.J_GLOW, font=("Consolas", 14, "bold"))
        elif self.listening: create_text(FCX, FCY+FW+20, text="SPEECH RECOGNITION: LISTENING...", fill="#00ff00", font=("Consolas", 14, "bold"))
        elif self.status_blink: create_text(FCX, FCY+FW+20, text="SYSTEM ONLINE", fill=self.J_BLUE, font=("Consolas", 10))

    def _toggle_mute(self):
        self.muted = not self.muted; self._draw_mute()
        self.write_log("SYS: " + ("Microphone muted" if self.muted else "Microphone active"))

    def _toggle_voice(self):
        self.engine.config["voice_enabled"] = not self.engine.config.get("voice_enabled", False)
        save_json(DATA_DIR/"config.json", self.engine.config)
        self.write_log(f"SYS: Voice {'ON' if self.engine.config['voice_enabled'] else 'OFF'}")

    def _set_api_key(self):
        provider = simpledialog.askstring("AI Provider", "Enter provider (deepseek, openai, anthropic, gemini)", initialvalue=self.engine.ai.provider, parent=self.root)
        if not provider or provider.strip().lower() not in self.engine.ai.provider_models: return
        key = simpledialog.askstring(f"API Key", f"Enter key:", parent=self.root)
        if key and key.strip():
            self.engine.ai.save_key(key.strip(), provider.strip().lower())
            self.write_log(f"SYS: Key saved for {provider}.")

    def _start_continuous(self):
        listener = ContinuousListener(self.engine); listener.set_voice_callback(self._update_voice_state); listener.start_continuous()
        self.write_log("SYS: Continuous listening activated. Say 'Hello Jarvis'.")

    def _start_conversation(self):
        listener = ContinuousListener(self.engine); listener.set_voice_callback(self._update_voice_state)
        threading.Thread(target=listener.start_conversation, daemon=True).start()
        self.write_log("SYS: Conversation mode activated.")

    def _update_voice_state(self, state):
        def _set():
            if state == "SPEAKING": self.speaking = True; self.thinking = False; self.listening = False
            elif state == "THINKING": self.speaking = False; self.thinking = True; self.listening = False
            elif state == "LISTENING": self.speaking = False; self.thinking = False; self.listening = True
        self.root.after(0, _set)

    def _on_submit(self, event=None):
        text = self._input_var.get().strip()
        if not text: return
        self._input_var.set("")
        self.write_log(f"You: {text}")
        threading.Thread(target=self._process_cmd, args=(text,), daemon=True).start()

    def _process_cmd(self, text):
        self.root.after(0, lambda: setattr(self, 'thinking', True))
        result = self.engine.process(text, speak_callback=speak)
        self.root.after(0, lambda: setattr(self, 'thinking', False))
        if result == "__EXIT__":
            self.engine.save_all(); self.root.after(100, lambda: os._exit(0)); return
        if result is None: result = "I'm not sure I understand, sir. Type 'help'."
        self.engine.log(text, result)
        self.write_log(f"J.A.R.V.I.S.: {result}")
        if self.engine.config.get("speak_enabled", False):
            self.root.after(0, lambda: setattr(self, 'speaking', True))
            speak(result, on_done=lambda: self.root.after(0, lambda: setattr(self, 'speaking', False)))

    def write_log(self, text):
        def _update():
            self.log_text.configure(state="normal")
            tag = "you" if text.startswith("You:") else "ai" if "J.A.R.V.I.S." in text else "err" if "error" in text.lower() else "sys"
            self.log_text.insert(tk.END, text + "\n", tag)
            self.log_text.see(tk.END)
            self.log_text.configure(state="disabled")
        self.root.after(0, _update)

if __name__ == "__main__":
    app = JarvisVideoGUI()
    app.root.mainloop()
