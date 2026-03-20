"""
╔══════════════════════════════════════════════════════════════════════╗
║  SOS INFO LUDO — Windows Optimizer v3.0  ÉDITION ULTIME            ║
║  Splash screen multilingue + Jauges canvas animées + Design premium ║
║  Fichier unique — Python 3.9+ — Windows 10/11                      ║
╚══════════════════════════════════════════════════════════════════════╝
"""
import sys, os, ctypes, threading, time, subprocess, socket, shutil
import tempfile, platform, winreg, math, json
import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as filedialog
from tkinter import messagebox
from datetime import datetime

import customtkinter as ctk

try:    import psutil;  HAS_PSUTIL = True
except: HAS_PSUTIL = False
try:    import GPUtil;  HAS_GPU = True
except: HAS_GPU = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ══════════════════════════════════════════════════════════════════
#  TRADUCTIONS
# ══════════════════════════════════════════════════════════════════
TR = {
    "fr": {
        "splash_title": "SOS INFO LUDO",
        "splash_sub":   "Windows Optimizer v3.0",
        "splash_choose":"Choisissez votre langue",
        "splash_btn":   "Continuer",
        "nav_dash":  "Tableau de bord",
        "nav_hw":    "Matériel",
        "nav_clean": "Nettoyage",
        "nav_perf":  "Performances",
        "nav_net":   "Réseau",
        "nav_tweak": "Tweaks",
        "nav_proc":  "Processus",
        "nav_start": "Démarrage",
        "nav_disk":  "Disques",
        "nav_sec":   "Sécurité",
        "nav_tools": "Outils système",
        "nav_about": "À propos",
        "refresh":   "Actualiser",
        "apply":     "Appliquer",
        "cancel":    "Annuler",
        "analyze":   "Analyser",
        "clean":     "Nettoyer",
        "kill":      "Terminer",
        "disable":   "Désactiver",
        "enable":    "Activer",
        "admin_ok":  "🔓  Administrateur",
        "admin_no":  "🔒  Mode limité",
        "ready":     "Prêt",
        "running":   "En cours...",
        "done":      "Terminé !",
        "confirm":   "Confirmer l'action ?",
        "cpu":  "Processeur", "ram": "Mémoire RAM",
        "disk": "Disque C:",  "net": "Réseau",
        "gpu":  "GPU",        "bat": "Batterie",
        "uptime":"Uptime",    "procs":"Processus",
        "score":"Score système",
        "os_info": "Système d'exploitation",
        "cpu_info": "Processeur",
    },
    "en": {
        "splash_title": "SOS INFO LUDO",
        "splash_sub":   "Windows Optimizer v3.0",
        "splash_choose":"Choose your language",
        "splash_btn":   "Continue",
        "nav_dash":  "Dashboard",
        "nav_hw":    "Hardware",
        "nav_clean": "Cleanup",
        "nav_perf":  "Performance",
        "nav_net":   "Network",
        "nav_tweak": "Tweaks",
        "nav_proc":  "Processes",
        "nav_start": "Startup",
        "nav_disk":  "Disks",
        "nav_sec":   "Security",
        "nav_tools": "System Tools",
        "nav_about": "About",
        "refresh":   "Refresh",
        "apply":     "Apply",
        "cancel":    "Cancel",
        "analyze":   "Analyze",
        "clean":     "Clean",
        "kill":      "Kill",
        "disable":   "Disable",
        "enable":    "Enable",
        "admin_ok":  "🔓  Administrator",
        "admin_no":  "🔒  Limited mode",
        "ready":     "Ready",
        "running":   "Running...",
        "done":      "Done!",
        "confirm":   "Confirm action?",
        "cpu":  "Processor",  "ram": "RAM Memory",
        "disk": "Drive C:",   "net": "Network",
        "gpu":  "GPU",        "bat": "Battery",
        "uptime":"Uptime",    "procs":"Processes",
        "score":"System score",
        "os_info": "Operating System",
        "cpu_info": "Processor",
    }
}

LANG = "fr"
def t(k): return TR[LANG].get(k, k)

# ══════════════════════════════════════════════════════════════════
#  PALETTE CYBERPUNK-INDUSTRIAL
# ══════════════════════════════════════════════════════════════════
BG      = "#07070F"
PANEL   = "#0A0A18"
CARD    = "#0D0D22"
CARD2   = "#111130"
HOVER   = "#161640"
ACCENT  = "#00E5FF"
ACCENT2 = "#6C1FFF"
ACCENT3 = "#FF1F6C"
GREEN   = "#00FFB2"
WARN    = "#FFB800"
RED     = "#FF2244"
GOLD    = "#FFD700"
FG      = "#E8E8FF"
FG2     = "#8888CC"
FG3     = "#3A3A6A"
BORDER  = "#1A1A3A"
NAV     = "#050510"
NAV_ACT = "#0A1A28"
NAV_FG  = "#555580"
NAV_AFG = "#00E5FF"

# POLICES GRANDE TAILLE
T_TITLE   = ("Segoe UI", 22, "bold")
T_HEAD    = ("Segoe UI", 16, "bold")
T_SUB     = ("Segoe UI", 13, "bold")
T_BODY    = ("Segoe UI", 12)
T_SMALL   = ("Segoe UI", 11)
T_MICRO   = ("Segoe UI", 10)
T_NAV     = ("Segoe UI", 12, "bold")
T_LOGO    = ("Segoe UI", 14, "bold")
T_METRIC  = ("Segoe UI", 28, "bold")
T_MONO    = ("Consolas", 11)
T_MONO_S  = ("Consolas", 10)

def is_admin():
    try:    return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def run_cmd(args, timeout=10):
    try:
        r = subprocess.run(args, capture_output=True, text=True,
                           timeout=timeout, encoding="cp850")
        return (r.stdout + r.stderr).strip()
    except Exception as e: return f"Erreur: {e}"

def reg_set(path, name, val, typ=winreg.REG_DWORD, hive=winreg.HKEY_LOCAL_MACHINE):
    try:
        k = winreg.CreateKey(hive, path)
        winreg.SetValueEx(k, name, 0, typ, val)
        winreg.CloseKey(k); return True
    except: return False

def reg_get(path, name, hive=winreg.HKEY_LOCAL_MACHINE):
    try:
        k = winreg.OpenKey(hive, path)
        v = winreg.QueryValueEx(k, name)[0]
        winreg.CloseKey(k); return v
    except: return None

# ══════════════════════════════════════════════════════════════════
#  SPLASH SCREEN — SÉLECTION DE LANGUE
# ══════════════════════════════════════════════════════════════════
class SplashLang(ctk.CTk):
    """Fenêtre de démarrage avec sélection de langue et animation"""

    def __init__(self):
        super().__init__()
        self.chosen = None
        self._anim_step = 0
        self._build()
        self._animate()

    def _build(self):
        self.title("")
        w, h = 600, 480
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self.overrideredirect(True)

        # Canvas pour les effets de fond animé
        self.canvas = tk.Canvas(self, width=w, height=h,
                                bg=BG, highlightthickness=0)
        self.canvas.place(x=0, y=0)

        # Cercles décoratifs (jauges de fond)
        self._draw_bg()

        # Logo ⚡
        self.logo_lbl = ctk.CTkLabel(self, text="⚡",
            font=("Segoe UI", 72), text_color=ACCENT)
        self.logo_lbl.place(relx=0.5, rely=0.22, anchor="center")

        # Titre
        ctk.CTkLabel(self, text="SOS INFO LUDO",
            font=("Segoe UI", 34, "bold"), text_color=FG
        ).place(relx=0.5, rely=0.38, anchor="center")

        ctk.CTkLabel(self, text="Windows Optimizer v3.0",
            font=("Segoe UI", 14), text_color=ACCENT
        ).place(relx=0.5, rely=0.47, anchor="center")

        # Séparateur
        sep = tk.Canvas(self, width=280, height=2, bg=ACCENT,
                        highlightthickness=0)
        sep.place(relx=0.5, rely=0.53, anchor="center")

        # Texte choix
        ctk.CTkLabel(self, text="Choisissez votre langue  /  Choose your language",
            font=("Segoe UI", 12), text_color=FG2
        ).place(relx=0.5, rely=0.60, anchor="center")

        # Boutons langue — grands et stylés
        btn_fr = ctk.CTkButton(self,
            text="🇫🇷   Français",
            font=("Segoe UI", 14, "bold"),
            width=200, height=52,
            fg_color=ACCENT2, hover_color=ACCENT,
            text_color=FG, corner_radius=14,
            command=lambda: self._choose("fr"))
        btn_fr.place(relx=0.30, rely=0.74, anchor="center")

        btn_en = ctk.CTkButton(self,
            text="🇬🇧   English",
            font=("Segoe UI", 14, "bold"),
            width=200, height=52,
            fg_color=CARD2, hover_color=ACCENT,
            text_color=FG, corner_radius=14,
            border_width=1, border_color=ACCENT,
            command=lambda: self._choose("en"))
        btn_en.place(relx=0.70, rely=0.74, anchor="center")

        # Barre de version
        ctk.CTkLabel(self, text="© 2025 SOS INFO LUDO  |  06.59.59.05.15",
            font=("Segoe UI", 9), text_color=FG3
        ).place(relx=0.5, rely=0.94, anchor="center")

        # Bouton fermer
        ctk.CTkButton(self, text="✕", width=30, height=30,
            fg_color="transparent", hover_color=RED,
            text_color=FG3, font=("Segoe UI", 14),
            command=self.destroy
        ).place(x=560, y=10)

        # Drag
        self.canvas.bind("<ButtonPress-1>", self._drag_start)
        self.canvas.bind("<B1-Motion>", self._drag_move)
        self._drag_x = self._drag_y = 0

    def _drag_start(self, e):
        self._drag_x = e.x; self._drag_y = e.y
    def _drag_move(self, e):
        x = self.winfo_x() + e.x - self._drag_x
        y = self.winfo_y() + e.y - self._drag_y
        self.geometry(f"+{x}+{y}")

    def _draw_bg(self):
        c = self.canvas
        # Grille de points
        for x in range(0, 601, 30):
            for y in range(0, 481, 30):
                c.create_oval(x-1,y-1,x+1,y+1, fill=FG3, outline="")
        # Cercles décoratifs
        for r, col, w in [(240,ACCENT2,1),(180,ACCENT,1),(120,ACCENT2,1)]:
            c.create_oval(300-r,240-r,300+r,240+r,
                          outline=col, width=w, fill="")

    def _animate(self):
        # Pulsation du logo
        self._anim_step += 0.08
        pulse = int(abs(math.sin(self._anim_step)) * 10)
        try:
            size = 72 + pulse
            self.logo_lbl.configure(font=("Segoe UI", size))
            self.after(50, self._animate)
        except: pass

    def _choose(self, lang):
        self.chosen = lang
        self.destroy()

# ══════════════════════════════════════════════════════════════════
#  JAUGE CIRCULAIRE CANVAS (arc animé)
# ══════════════════════════════════════════════════════════════════
class CircleGauge(tk.Canvas):
    """Jauge circulaire animée sur canvas tkinter"""

    def __init__(self, parent, label="", color=ACCENT,
                 size=130, thickness=12, **kw):
        kw.setdefault("bg", BG)
        kw.setdefault("highlightthickness", 0)
        super().__init__(parent, width=size, height=size+30, **kw)
        self.color = color
        self.size  = size
        self.thick = thickness
        self.label = label
        self._pct  = 0
        self._target = 0
        self._val_str = "--"
        self._draw()

    def _draw(self):
        self.delete("all")
        s = self.size
        m = 10  # margin
        # Fond de l'arc
        self.create_arc(m, m, s-m, s-m,
                        start=0, extent=360,
                        outline=BORDER, width=self.thick,
                        style="arc")
        # Arc de valeur
        if self._pct > 0:
            extent = (self._pct / 100) * 270
            self.create_arc(m, m, s-m, s-m,
                            start=135, extent=-extent,
                            outline=self.color, width=self.thick,
                            style="arc")
            # Point terminal lumineux
            angle_rad = math.radians(135 - extent)
            cx = (s-2*m)/2 + m
            cy = (s-2*m)/2 + m
            r  = (s-2*m)/2
            px = cx + r * math.cos(angle_rad)
            py = cy - r * math.sin(angle_rad)
            dot = self.thick // 2 + 2
            self.create_oval(px-dot, py-dot, px+dot, py+dot,
                             fill=self.color, outline="white", width=1)

        # Valeur centrale
        self.create_text(s//2, s//2 - 8,
                         text=self._val_str,
                         font=("Segoe UI", 16, "bold"),
                         fill=self.color)
        # Label
        self.create_text(s//2, s//2 + 14,
                         text=self.label,
                         font=("Segoe UI", 9),
                         fill=FG2)
        # Label bas
        self.create_text(s//2, s + 14,
                         text=self.label,
                         font=("Segoe UI", 10, "bold"),
                         fill=FG)

    def set_value(self, pct, val_str=""):
        self._target  = max(0, min(100, pct))
        self._val_str = val_str or f"{pct:.0f}%"
        self._animate()

    def _animate(self):
        diff = self._target - self._pct
        if abs(diff) > 0.5:
            self._pct += diff * 0.18
            self._draw()
            try: self.after(16, self._animate)
            except: pass
        else:
            self._pct = self._target
            self._draw()

# ══════════════════════════════════════════════════════════════════
#  COMPOSANTS UI
# ══════════════════════════════════════════════════════════════════
class Card(ctk.CTkFrame):
    def __init__(self, p, accent=False, **kw):
        kw.setdefault("fg_color", CARD)
        kw.setdefault("corner_radius", 14)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", ACCENT if accent else BORDER)
        super().__init__(p, **kw)

class GBtn(ctk.CTkButton):
    def __init__(self, p, text="", color=None, **kw):
        color = color or ACCENT
        kw.setdefault("fg_color", color)
        kw.setdefault("hover_color", ACCENT2)
        kw.setdefault("text_color", BG if color in (ACCENT,GREEN,WARN) else FG)
        kw.setdefault("font", T_SUB)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("height", 40)
        super().__init__(p, text=text, **kw)

class DBtn(ctk.CTkButton):
    def __init__(self, p, text="", **kw):
        kw.setdefault("fg_color", RED)
        kw.setdefault("hover_color", "#AA0022")
        kw.setdefault("text_color", FG)
        kw.setdefault("font", T_SUB)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("height", 40)
        super().__init__(p, text=text, **kw)

class SectionTitle(ctk.CTkFrame):
    def __init__(self, p, text, icon="", color=None, **kw):
        kw.setdefault("fg_color", "transparent")
        super().__init__(p, **kw)
        color = color or ACCENT
        ctk.CTkLabel(self, text=f"{icon}  {text}" if icon else text,
                     font=T_HEAD, text_color=color).pack(side="left")
        ctk.CTkFrame(self, height=2, fg_color=BORDER
                     ).pack(side="left", fill="x", expand=True, padx=14, pady=10)

class Terminal(ctk.CTkTextbox):
    def __init__(self, p, **kw):
        kw.setdefault("fg_color", "#03030A")
        kw.setdefault("text_color", GREEN)
        kw.setdefault("font", T_MONO)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", BORDER)
        super().__init__(p, **kw)
        self.configure(state="disabled")
    def write(self, t):
        self.configure(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        self.insert("end", f"[{ts}]  {t}\n")
        self.see("end"); self.configure(state="disabled")
    def clear(self):
        self.configure(state="normal"); self.delete("1.0","end")
        self.configure(state="disabled")

class TweakRow(ctk.CTkFrame):
    def __init__(self, p, lbl, desc, fn_on, fn_off=None, con=None, **kw):
        kw.setdefault("fg_color", HOVER)
        kw.setdefault("corner_radius", 10)
        super().__init__(p, **kw)
        left = ctk.CTkFrame(self, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=14, pady=10)
        ctk.CTkLabel(left, text=lbl,  font=T_SUB,  text_color=FG).pack(anchor="w")
        ctk.CTkLabel(left, text=desc, font=T_SMALL, text_color=FG2).pack(anchor="w")
        right = ctk.CTkFrame(self, fg_color="transparent")
        right.pack(side="right", padx=12)
        def _wrap(fn):
            def _do():
                try: fn()
                except Exception as e:
                    if con: con.after(0, lambda: con.write(f"❌ {e}"))
            return lambda: threading.Thread(target=_do, daemon=True).start()
        GBtn(right, "✅  " + t("apply"), command=_wrap(fn_on),
             width=130, height=34).pack(side="left", padx=3)
        if fn_off:
            GBtn(right, "↩️  " + t("cancel"), command=_wrap(fn_off),
                 color=FG3, width=120, height=34).pack(side="left", padx=3)

def setup_tree_style():
    s = ttk.Style()
    try: s.theme_use("default")
    except: pass
    s.configure("X.Treeview", background=CARD, foreground=FG,
                fieldbackground=CARD, rowheight=28, font=T_MONO_S)
    s.configure("X.Treeview.Heading", background=NAV,
                foreground=ACCENT, font=T_SMALL)
    s.map("X.Treeview", background=[("selected", NAV_ACT)])

class Page(ctk.CTkScrollableFrame):
    def __init__(self, p, app, **kw):
        kw.setdefault("fg_color", BG)
        kw.setdefault("scrollbar_fg_color", NAV)
        kw.setdefault("scrollbar_button_color", BORDER)
        super().__init__(p, **kw)
        self.app = app
    def on_show(self): pass

# ══════════════════════════════════════════════════════════════════
#  PAGE : DASHBOARD — jauges circulaires animées
# ══════════════════════════════════════════════════════════════════
class DashPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._gauges = {}
        self._build()

    def _build(self):
        if not self.app.admin:
            w = ctk.CTkFrame(self, fg_color="#1A0800", corner_radius=10,
                             border_width=1, border_color=WARN)
            w.pack(fill="x", padx=26, pady=(18,6))
            ctk.CTkLabel(w, text="⚠️   Relancez en Administrateur pour toutes les fonctions",
                         font=T_BODY, text_color=WARN).pack(pady=10, padx=16)

        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, t("nav_dash"), "🏠").pack(side="left", fill="x", expand=True)
        GBtn(hdr, f"🔄  {t('refresh')}", command=self._refresh).pack(side="right")

        # ── JAUGES CIRCULAIRES ────────────────────────────────────
        gauge_card = Card(self)
        gauge_card.pack(fill="x", padx=26, pady=6)
        ctk.CTkLabel(gauge_card, text="⬡  MÉTRIQUES EN TEMPS RÉEL",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,10))

        gframe = ctk.CTkFrame(gauge_card, fg_color="transparent")
        gframe.pack(fill="x", padx=10, pady=(0,16))

        gauge_defs = [
            ("cpu",    t("cpu"),    ACCENT,  0),
            ("ram",    t("ram"),    ACCENT2, 1),
            ("disk",   t("disk"),   ACCENT3, 2),
            ("net",    "Réseau",    GREEN,   3),
            ("gpu",    t("gpu"),    GOLD,    4),
            ("bat",    t("bat"),    "#00FFB3",5),
        ]
        for key, label, color, col in gauge_defs:
            g = CircleGauge(gframe, label=label, color=color, size=130, thickness=13)
            g.grid(row=0, column=col, padx=12, pady=8)
            gframe.columnconfigure(col, weight=1)
            self._gauges[key] = g

        # ── BARRES SCORE ──────────────────────────────────────────
        score_card = Card(self)
        score_card.pack(fill="x", padx=26, pady=6)
        ctk.CTkLabel(score_card, text="🏆  SCORE DE PERFORMANCE",
                     font=T_SUB, text_color=GOLD).pack(anchor="w", padx=16, pady=(14,8))
        self._sbars = {}
        for lbl, col in [("CPU",ACCENT),("RAM",ACCENT2),("Disque",ACCENT3),
                          ("Réseau",GREEN),("Global",GOLD)]:
            row = ctk.CTkFrame(score_card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=4)
            ctk.CTkLabel(row, text=lbl, width=80, font=T_BODY,
                         text_color=FG2).pack(side="left")
            bar = ctk.CTkProgressBar(row, height=14, fg_color=BORDER,
                                     progress_color=col, corner_radius=7)
            bar.pack(side="left", fill="x", expand=True, padx=10)
            bar.set(0)
            lv = ctk.CTkLabel(row, text="--", width=55, font=T_MONO,
                              text_color=col)
            lv.pack(side="left")
            self._sbars[lbl] = (bar, lv)
        ctk.CTkFrame(score_card, fg_color="transparent", height=10).pack()

        # ── INFOS SYSTÈME ─────────────────────────────────────────
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(fill="x", padx=26, pady=6)
        bottom.columnconfigure(0, weight=1); bottom.columnconfigure(1, weight=1)

        for ci, (title, attr) in enumerate([
            (f"💻  {t('os_info')}", "_os_tb"),
            (f"⚙️  {t('cpu_info')}", "_cpu_tb"),
        ]):
            c = Card(bottom); c.grid(row=0, column=ci, padx=6, sticky="nsew")
            ctk.CTkLabel(c, text=title, font=T_SUB,
                         text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,6))
            tb = ctk.CTkTextbox(c, height=170, fg_color="#03030A",
                                text_color=GREEN, font=T_MONO, corner_radius=8)
            tb.pack(fill="x", padx=12, pady=(0,12))
            tb.configure(state="disabled")
            setattr(self, attr, tb)

        # ── UPTIME + PROCESSUS ────────────────────────────────────
        info_row = ctk.CTkFrame(self, fg_color="transparent")
        info_row.pack(fill="x", padx=26, pady=(6,26))
        info_row.columnconfigure(0, weight=1); info_row.columnconfigure(1, weight=1)
        info_row.columnconfigure(2, weight=1)

        self._info_cards = {}
        for ci, (key, lbl, icon, col) in enumerate([
            ("uptime",  t("uptime"), "⏱️", ACCENT),
            ("procs",   t("procs"),  "📊", GREEN),
            ("threads", "Threads",   "🔗", ACCENT2),
        ]):
            c = Card(info_row); c.grid(row=0, column=ci, padx=6, sticky="nsew")
            ctk.CTkLabel(c, text=f"{icon}  {lbl}", font=T_SUB,
                         text_color=FG2).pack(anchor="w", padx=14, pady=(12,4))
            lbl_w = ctk.CTkLabel(c, text="--", font=("Segoe UI",24,"bold"),
                                 text_color=col)
            lbl_w.pack(anchor="w", padx=14, pady=(0,14))
            self._info_cards[key] = lbl_w

        self._refresh()

    def _set_tb(self, tb, txt):
        def _do():
            tb.configure(state="normal"); tb.delete("1.0","end")
            tb.insert("end", txt); tb.configure(state="disabled")
        self.after(0, _do)

    def _refresh(self):
        threading.Thread(target=self._do_refresh, daemon=True).start()

    def _do_refresh(self):
        # OS
        try:
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            name  = winreg.QueryValueEx(k,"ProductName")[0]
            build = winreg.QueryValueEx(k,"CurrentBuildNumber")[0]
            winreg.CloseKey(k)
        except: name, build = platform.system(), "?"
        self._set_tb(self._os_tb, "\n".join([
            f"  OS          : {name}",
            f"  Build       : {build}",
            f"  Architecture: {platform.machine()}",
            f"  Hostname    : {platform.node()}",
            f"  Utilisateur : {os.environ.get('USERNAME','?')}",
            f"  Python      : {platform.python_version()}",
            f"  Heure       : {datetime.now().strftime('%H:%M:%S')}",
        ]))
        # CPU
        cpu_l = [f"  Modèle : {platform.processor()[:45]}"]
        if HAS_PSUTIL:
            try:
                freq = psutil.cpu_freq()
                cpu_l += [
                    f"  Cœurs  : {psutil.cpu_count(logical=False)}P / {psutil.cpu_count()}L",
                    f"  Fréq.  : {freq.current:.0f} / {freq.max:.0f} MHz" if freq else "  Fréq. : N/A",
                    f"  Usage  : {psutil.cpu_percent(interval=0.3):.1f}%\n",
                ]
                per = psutil.cpu_percent(percpu=True, interval=0.1)
                for i, p in enumerate(per[:6]):
                    bar = "█"*int(p/5)+"░"*(20-int(p/5))
                    cpu_l.append(f"  Core{i:<2} [{bar}] {p:.0f}%")
            except: pass
        self._set_tb(self._cpu_tb, "\n".join(cpu_l))

        if not HAS_PSUTIL: return
        try:
            cpu  = psutil.cpu_percent(interval=0.3)
            vm   = psutil.virtual_memory()
            disk = psutil.disk_usage("C:\\")
            ni   = psutil.net_io_counters()
            kb   = (ni.bytes_sent + ni.bytes_recv) / 1024

            def g(k, pct, vs): self.after(0, lambda: self._gauges[k].set_value(pct, vs))
            g("cpu",  cpu,          f"{cpu:.0f}%")
            g("ram",  vm.percent,   f"{vm.percent:.0f}%")
            g("disk", disk.percent, f"{disk.percent:.0f}%")
            g("net",  min(100,kb/500*100), f"{kb:.0f}")

            if HAS_GPU:
                try:
                    gpus = GPUtil.getGPUs()
                    if gpus: g("gpu", gpus[0].load*100, f"{gpus[0].load*100:.0f}%")
                except: pass

            bat = psutil.sensors_battery()
            if bat: g("bat", bat.percent, f"{bat.percent:.0f}%")
            else:   g("bat", 0, "N/A")

            # Infos bottom
            uh = (time.time()-psutil.boot_time())/3600
            np_ = len(psutil.pids())
            nt  = sum(p.num_threads() for p in psutil.process_iter(["num_threads"]) if p.info["num_threads"])
            def si(k, v): self.after(0, lambda: self._info_cards[k].configure(text=v))
            si("uptime", f"{int(uh)}h {int((uh%1)*60):02d}m")
            si("procs",  str(np_))
            si("threads",str(nt))

            # Scores
            def sc(v): return max(0,100-v)
            scores = {"CPU":sc(cpu),"RAM":sc(vm.percent),"Disque":sc(disk.percent),
                      "Réseau":75,"Global":int((sc(cpu)+sc(vm.percent)+sc(disk.percent))/3)}
            self.after(0, lambda s=scores: [
                (bar.set(s.get(k,0)/100), lv.configure(text=f"{s.get(k,0):.0f}/100"))
                for k,(bar,lv) in self._sbars.items()])
        except Exception as e: print(f"dash err: {e}")

    def live_update(self, cpu, ram):
        if "cpu" in self._gauges: self._gauges["cpu"].set_value(cpu, f"{cpu:.0f}%")
        if "ram" in self._gauges: self._gauges["ram"].set_value(ram, f"{ram:.0f}%")

# ══════════════════════════════════════════════════════════════════
#  PAGE : MATÉRIEL
# ══════════════════════════════════════════════════════════════════
class HwPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._tbs = {}; self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, t("nav_hw"), "🖥️").pack(side="left", fill="x", expand=True)
        GBtn(hdr, f"🔄  {t('refresh')}", command=self.on_show).pack(side="right")

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV, segmented_button_selected_color=ACCENT,
            segmented_button_unselected_color=NAV, text_color=FG2,
            border_width=1, border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))

        for tab_name in ["🖥️ CPU","💾 RAM","📀 Disques","🎮 GPU","🌐 Réseau","🔋 Batterie","🌡️ Températures"]:
            self.tabs.add(tab_name)
            tb = ctk.CTkTextbox(self.tabs.tab(tab_name), fg_color="#03030A",
                text_color=GREEN, font=T_MONO, corner_radius=10,
                border_width=1, border_color=BORDER)
            tb.pack(fill="both", expand=True, padx=12, pady=12)
            tb.configure(state="disabled")
            self._tbs[tab_name] = tb
        self.on_show()

    def _set(self, key, txt):
        def _do():
            tb = self._tbs[key]; tb.configure(state="normal")
            tb.delete("1.0","end"); tb.insert("end",txt); tb.configure(state="disabled")
        self.after(0, _do)

    def on_show(self):
        threading.Thread(target=self._all, daemon=True).start()

    def _all(self):
        self._cpu(); self._ram(); self._disk()
        self._gpu(); self._net(); self._bat(); self._temps()

    def _cpu(self):
        L=["═══ PROCESSEUR ═══\n"]
        if HAS_PSUTIL:
            try:
                L+=[f"  Modèle      : {platform.processor()[:50]}",
                    f"  Physiques   : {psutil.cpu_count(logical=False)}",
                    f"  Logiques    : {psutil.cpu_count(logical=True)}"]
                f_=psutil.cpu_freq()
                if f_: L.append(f"  Fréquence   : {f_.current:.0f} / {f_.max:.0f} MHz")
                L.append(f"  Usage global: {psutil.cpu_percent(interval=0.3):.1f}%\n")
                per=psutil.cpu_percent(percpu=True)
                for i,p in enumerate(per):
                    b="█"*int(p/5)+"░"*(20-int(p/5))
                    L.append(f"  Core {i:2d}  [{b}]  {p:.1f}%")
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("🖥️ CPU","\n".join(L))

    def _ram(self):
        L=["═══ MÉMOIRE RAM ═══\n"]
        if HAS_PSUTIL:
            try:
                v=psutil.virtual_memory(); s=psutil.swap_memory()
                def f(b): return f"{b/1024**3:.2f} Go"
                p=int(v.percent/5)
                L+=[f"  Total     : {f(v.total)}",
                    f"  Utilisée  : {f(v.used)} ({v.percent:.1f}%)",
                    f"  Disponible: {f(v.available)}",
                    f"\n  [{'█'*p+'░'*(20-p)}] {v.percent:.1f}%",
                    f"\n  Swap Total : {f(s.total)}",
                    f"  Swap Utilisé: {f(s.used)} ({s.percent:.1f}%)"]
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("💾 RAM","\n".join(L))

    def _disk(self):
        L=["═══ DISQUES ═══\n"]
        if HAS_PSUTIL:
            try:
                for part in psutil.disk_partitions():
                    try:
                        u=psutil.disk_usage(part.mountpoint)
                        def f(b): return f"{b/1024**3:.1f} Go"
                        p=int(u.percent/5)
                        L+=[f"\n  {part.device} → {part.mountpoint}  [{part.fstype}]",
                            f"  Total: {f(u.total)}   Libre: {f(u.free)}",
                            f"  [{'█'*p+'░'*(20-p)}] {u.percent:.1f}%","  "+"─"*50]
                    except: pass
                io=psutil.disk_io_counters()
                if io:
                    def mb(b): return f"{b/1024**2:.0f} Mo"
                    L+=[f"\n  Lectures : {mb(io.read_bytes)}  ({io.read_count:,} ops)",
                        f"  Écritures: {mb(io.write_bytes)}  ({io.write_count:,} ops)"]
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("📀 Disques","\n".join(L))

    def _gpu(self):
        L=["═══ CARTE GRAPHIQUE ═══\n"]
        if HAS_GPU:
            try:
                for i,g in enumerate(GPUtil.getGPUs()):
                    L+=[f"  GPU #{i}    : {g.name}",
                        f"  Load     : {g.load*100:.1f}%",
                        f"  VRAM     : {g.memoryUsed:.0f} / {g.memoryTotal:.0f} Mo",
                        f"  Temp°    : {g.temperature:.0f}°C",
                        f"  Driver   : {g.driver}",""]
            except Exception as e: L.append(f"  GPUtil erreur: {e}")
        else:
            L.append(run_cmd(["wmic","path","win32_VideoController",
                              "get","Name,AdapterRAM,DriverVersion"]))
        self._set("🎮 GPU","\n".join(L))

    def _net(self):
        L=["═══ INTERFACES RÉSEAU ═══\n"]
        if HAS_PSUTIL:
            try:
                stats=psutil.net_if_stats()
                for name,addrs in psutil.net_if_addrs().items():
                    st=stats.get(name)
                    up="🟢" if st and st.isup else "🔴"
                    spd=f"{st.speed} Mbps" if st and st.speed else "?"
                    L+=[f"\n  {up} {name}  ({spd})"]
                    for a in addrs:
                        fam=str(a.family).split(".")[-1]
                        L.append(f"    {fam:<22}: {a.address}")
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("🌐 Réseau","\n".join(L))

    def _bat(self):
        L=["═══ BATTERIE ═══\n"]
        if HAS_PSUTIL:
            try:
                b=psutil.sensors_battery()
                if b:
                    st="🔌 Branché" if b.power_plugged else "🔋 Sur batterie"
                    s=b.secsleft
                    if s==psutil.POWER_TIME_UNLIMITED: r="Illimité"
                    elif s==psutil.POWER_TIME_UNKNOWN: r="Inconnu"
                    else: h,m=divmod(s//60,60); r=f"{h}h {m:02d}min"
                    p=int(b.percent/5)
                    L+=[f"  Niveau  : {b.percent:.0f}%",
                        f"  [{'█'*p+'░'*(20-p)}]",
                        f"  Statut  : {st}", f"  Restant : {r}"]
                else: L.append("  Aucune batterie détectée (PC de bureau ?)")
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("🔋 Batterie","\n".join(L))

    def _temps(self):
        L=["═══ TEMPÉRATURES SYSTÈME ═══\n"]
        if HAS_PSUTIL:
            try:
                temps=psutil.sensors_temperatures()
                if temps:
                    for name,entries in temps.items():
                        L.append(f"\n  {name}:")
                        for e in entries:
                            warn="⚠️" if e.current>80 else "✅"
                            L.append(f"    {warn} {e.label or 'N/A':<20}: {e.current:.0f}°C")
                else:
                    L.append("  Températures non disponibles sur ce système.")
                    L.append("\n  Données GPU (si disponible):")
                    if HAS_GPU:
                        for g in GPUtil.getGPUs():
                            L.append(f"    GPU {g.name}: {g.temperature:.0f}°C")
            except Exception as e: L.append(f"  Erreur: {e}")
        self._set("🌡️ Températures","\n".join(L))

# ══════════════════════════════════════════════════════════════════
#  PAGE : NETTOYAGE
# ══════════════════════════════════════════════════════════════════
class CleanPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._chk = {}; self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, t("nav_clean"), "🧹").pack(side="left", fill="x", expand=True)
        GBtn(hdr, f"🔍  {t('analyze')}", command=self._analyze, color=ACCENT2).pack(side="right", padx=4)
        GBtn(hdr, f"🧹  {t('clean')}", command=self._clean).pack(side="right", padx=4)

        cols = ctk.CTkFrame(self, fg_color="transparent")
        cols.pack(fill="both", expand=True, padx=26, pady=6)
        cols.columnconfigure(0, weight=1); cols.columnconfigure(1, weight=1)

        left = Card(cols); left.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(left, text="📋  Éléments à nettoyer",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(16,10))

        items = [
            ("temp",     "🗑️  Fichiers temporaires",   "Windows\\Temp + %TEMP%"),
            ("recycle",  "♻️  Corbeille",              "Toutes les corbeilles"),
            ("prefetch", "⚡  Prefetch Windows",       "Windows\\Prefetch"),
            ("logs",     "📜  Journaux d'événements", "Event Logs Windows"),
            ("dns",      "🌐  Cache DNS",              "Résolution DNS"),
            ("thumbs",   "🖼️  Miniatures",             "Explorer thumbnails"),
            ("update",   "🔄  Cache Windows Update",  "SoftwareDistribution"),
            ("browser",  "🌍  Cache navigateurs",     "Chrome + Edge + Firefox"),
            ("crash",    "💥  Fichiers crash",         "Windows\\Minidump"),
            ("recent",   "📂  Fichiers récents",      "Historique fichiers"),
            ("clipboard","📋  Presse-papiers",         "Vider le presse-papier"),
            ("shader",   "🎮  Cache shaders GPU",     "DirectX shader cache"),
        ]
        for k, lbl, desc in items:
            var = ctk.BooleanVar(value=True)
            row_ = ctk.CTkFrame(left, fg_color="transparent")
            row_.pack(fill="x", padx=12, pady=2)
            ctk.CTkCheckBox(row_, text=lbl, variable=var, font=T_BODY,
                            text_color=FG, fg_color=ACCENT, hover_color=ACCENT2,
                            checkmark_color=BG).pack(side="left", padx=8, pady=4)
            ctk.CTkLabel(row_, text=desc, font=T_MICRO, text_color=FG3).pack(side="left")
            self._chk[k] = var

        bf = ctk.CTkFrame(left, fg_color="transparent")
        bf.pack(fill="x", padx=12, pady=12)
        GBtn(bf, "✅ Tout", color=GREEN,
             command=lambda: [v.set(True) for v in self._chk.values()]).pack(side="left", padx=4)
        GBtn(bf, "❌ Rien", color=RED,
             command=lambda: [v.set(False) for v in self._chk.values()]).pack(side="left", padx=4)

        # Droite
        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, padx=6, sticky="nsew")

        sc = Card(right); sc.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(sc, text="📊  Résultats", font=T_SUB,
                     text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,6))
        self._sz = ctk.CTkLabel(sc, text="→ Cliquez sur Analyser",
                                font=T_BODY, text_color=FG2)
        self._sz.pack(pady=(0,6))

        # Jauge circulaire pour le nettoyage
        self._clean_gauge = CircleGauge(sc, label="Progression",
                                        color=GREEN, size=100, thickness=10)
        self._clean_gauge.pack(pady=(0,12))

        pc = Card(right); pc.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(pc, text="🔄  Progression détaillée", font=T_MICRO,
                     text_color=FG2).pack(anchor="w", padx=16, pady=(10,4))
        self._prog = ctk.CTkProgressBar(pc, height=14, fg_color=BORDER,
                                         progress_color=GREEN, corner_radius=7)
        self._prog.pack(fill="x", padx=16, pady=(0,4)); self._prog.set(0)
        self._prog_lbl = ctk.CTkLabel(pc, text="0%", font=T_MICRO, text_color=FG3)
        self._prog_lbl.pack(anchor="e", padx=16, pady=(0,10))

        self._con = Terminal(right, height=320)
        self._con.pack(fill="both", expand=True)

    def _analyze(self):
        self._con.clear()
        threading.Thread(target=self._do_analyze, daemon=True).start()

    def _do_analyze(self):
        total = 0
        for k, dirs in [
            ("temp",    [tempfile.gettempdir(),
                         os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"Temp")]),
            ("prefetch",[os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"Prefetch")]),
            ("thumbs",  [os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Explorer")]),
            ("update",  [os.path.join(os.environ.get("SystemRoot","C:\\Windows"),
                         "SoftwareDistribution","Download")]),
        ]:
            sz = 0
            for d in dirs:
                if os.path.isdir(d):
                    for r,_,fs in os.walk(d):
                        for f in fs:
                            try: sz += os.path.getsize(os.path.join(r,f))
                            except: pass
            total += sz
            self.after(0, lambda k=k,m=sz/1024**2: self._con.write(f"{k:<14}: {m:.1f} Mo"))
        self.after(0, lambda t_=total: (
            self._sz.configure(text=f"{t_/1024**2:.0f} Mo récupérables", text_color=GREEN),
            self._con.write(f"TOTAL : {t_/1024**2:.0f} Mo récupérables")))

    def _clean(self):
        if not messagebox.askyesno("Confirmation", "Lancer le nettoyage ?"): return
        self._con.clear(); self._prog.set(0); self._clean_gauge.set_value(0,"0%")
        self.app.set_status(t("running"), "run")
        threading.Thread(target=self._do_clean, daemon=True).start()

    def _cdir(self, path, label):
        freed = 0
        if not os.path.isdir(path):
            self.after(0, lambda l=label: self._con.write(f"⚠️  {l}: introuvable")); return 0
        for f in os.listdir(path):
            fp = os.path.join(path, f)
            try:
                if os.path.isfile(fp): freed += os.path.getsize(fp); os.remove(fp)
                elif os.path.isdir(fp):
                    for r,_,fs in os.walk(fp):
                        for ff in fs:
                            try: freed += os.path.getsize(os.path.join(r,ff))
                            except: pass
                    shutil.rmtree(fp, ignore_errors=True)
            except: pass
        self.after(0, lambda l=label,m=freed/1024**2: self._con.write(f"✅  {l}: {m:.1f} Mo"))
        return freed

    def _do_clean(self):
        total = 0
        tasks = [
            ("temp",     lambda: self._cdir(tempfile.gettempdir(),"Temp user") +
                                 self._cdir(os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"Temp"),"Temp Win")),
            ("recycle",  self._c_recycle),
            ("prefetch", lambda: self._cdir(os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"Prefetch"),"Prefetch")),
            ("logs",     self._c_logs),
            ("dns",      self._c_dns),
            ("thumbs",   self._c_thumbs),
            ("update",   lambda: self._cdir(os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"SoftwareDistribution","Download"),"WU")),
            ("browser",  self._c_browser),
            ("crash",    lambda: self._cdir(os.path.join(os.environ.get("SystemRoot","C:\\Windows"),"Minidump"),"Crash")),
            ("recent",   lambda: self._cdir(os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Recent"),"Récents")),
            ("clipboard",self._c_clip),
            ("shader",   self._c_shader),
        ]
        for i,(k,fn) in enumerate(tasks):
            p = (i+1)/len(tasks)
            if self._chk.get(k) and self._chk[k].get():
                try: total += fn()
                except: pass
            self.after(0, lambda p=p,i=i,n=len(tasks):
                (self._prog.set(p), self._prog_lbl.configure(text=f"{i+1}/{n}"),
                 self._clean_gauge.set_value(p*100, f"{int(p*100)}%")))
        mb = total/1024**2
        self.after(0, lambda m=mb: (
            self._sz.configure(text=f"{m:.0f} Mo libérés ✅", text_color=GREEN),
            self._prog.set(1), self._prog_lbl.configure(text="✅ 100%"),
            self._clean_gauge.set_value(100,"100%"),
            self._con.write(f"{'═'*40}"),
            self._con.write(f"TOTAL LIBÉRÉ : {m:.0f} Mo"),
            self.app.set_status(f"Nettoyage terminé — {m:.0f} Mo libérés","ok")))

    def _c_recycle(self):
        subprocess.run(["PowerShell","-Command","Clear-RecycleBin -Confirm:$false -EA SilentlyContinue"],capture_output=True)
        self.after(0,lambda:self._con.write("✅  Corbeille vidée")); return 0
    def _c_logs(self):
        subprocess.run(["PowerShell","-Command","Get-EventLog -List | % { Clear-EventLog $_.Log -EA SilentlyContinue }"],capture_output=True)
        self.after(0,lambda:self._con.write("✅  Journaux effacés")); return 0
    def _c_dns(self):
        subprocess.run(["ipconfig","/flushdns"],capture_output=True)
        self.after(0,lambda:self._con.write("✅  Cache DNS vidé")); return 0
    def _c_thumbs(self):
        path=os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\Explorer")
        freed=0
        if os.path.isdir(path):
            for f in os.listdir(path):
                if f.startswith("thumbcache"):
                    fp=os.path.join(path,f)
                    try: freed+=os.path.getsize(fp); os.remove(fp)
                    except: pass
        self.after(0,lambda m=freed/1024**2:self._con.write(f"✅  Thumbnails: {m:.1f} Mo")); return freed
    def _c_browser(self):
        freed=0
        for p,n in [(os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\User Data\Default\Cache"),"Chrome"),
                    (os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\User Data\Default\Cache"),"Edge")]:
            if os.path.isdir(p): freed+=self._cdir(p,n)
        return freed
    def _c_clip(self):
        try: r_=tk.Tk(); r_.withdraw(); r_.clipboard_clear(); r_.destroy()
        except: pass
        self.after(0,lambda:self._con.write("✅  Presse-papiers vidé")); return 0
    def _c_shader(self):
        path=os.path.expandvars(r"%LOCALAPPDATA%\D3DSCache")
        if os.path.isdir(path): return self._cdir(path,"Shader cache")
        self.after(0,lambda:self._con.write("  Shader cache: introuvable")); return 0

# ══════════════════════════════════════════════════════════════════
#  PAGE : PERFORMANCES
# ══════════════════════════════════════════════════════════════════
class PerfPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, t("nav_perf"), "⚡").pack(side="left")

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV, segmented_button_selected_color=ACCENT,
            segmented_button_unselected_color=NAV, text_color=FG2,
            border_width=1, border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))
        for tb_ in ["🚀 RAM","⚡ Alimentation","🎨 Effets visuels","📋 Processus"]:
            self.tabs.add(tb_)
        self._tab_ram(); self._tab_power(); self._tab_fx(); self._tab_proc()
        self.on_show()

    def _tab_ram(self):
        tab = self.tabs.tab("🚀 RAM")

        # Jauge RAM + infos
        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=10)
        top.columnconfigure(0, weight=0); top.columnconfigure(1, weight=1)

        self._ram_gauge = CircleGauge(top, label="RAM", color=ACCENT2, size=140, thickness=14)
        self._ram_gauge.grid(row=0, column=0, padx=14, pady=10)

        info_f = Card(top); info_f.grid(row=0, column=1, padx=6, sticky="nsew")
        ctk.CTkLabel(info_f, text="💾  Détails mémoire", font=T_SUB,
                     text_color=ACCENT).pack(anchor="w", padx=14, pady=(12,6))
        self._ram_lbl = ctk.CTkLabel(info_f, text="...", font=T_BODY, text_color=FG2)
        self._ram_lbl.pack(anchor="w", padx=14)
        self._ram_bar = ctk.CTkProgressBar(info_f, height=14, fg_color=BORDER,
                                           progress_color=ACCENT2, corner_radius=7)
        self._ram_bar.pack(fill="x", padx=14, pady=8); self._ram_bar.set(0)

        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=4)
        GBtn(bf,"🧹  Libérer la RAM",command=self._free_ram).pack(side="left",padx=4)
        GBtn(bf,"🔄  Actualiser",command=self.on_show,color=FG3).pack(side="left",padx=4)
        self._ram_con=Terminal(tab,height=160); self._ram_con.pack(fill="x",padx=12,pady=8)

    def _tab_power(self):
        tab = self.tabs.tab("⚡ Alimentation")
        sc = Card(tab); sc.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(sc, text="⚡  Plans d'alimentation Windows", font=T_SUB,
                     text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,10))
        self._pow = ctk.StringVar(value="balanced")
        for val,lbl,desc,col in [
            ("balanced","⚖️  Équilibré",     "Recommandé — performance et économie",    FG2),
            ("high",    "🚀  Haute perf.",   "Maximum de puissance — plus de consommation", ACCENT),
            ("saver",   "🔋  Économie",      "Prolonge l'autonomie de la batterie",      GREEN),
            ("ultimate","⚡  Plan Ultime",   "Plan caché Windows — puissance absolue",   GOLD),
        ]:
            f_=ctk.CTkFrame(sc,fg_color=HOVER,corner_radius=10); f_.pack(fill="x",padx=12,pady=3)
            ctk.CTkRadioButton(f_,text=lbl,value=val,variable=self._pow,
                               font=T_SUB,text_color=FG,fg_color=ACCENT,
                               hover_color=ACCENT2).pack(side="left",padx=14,pady=12)
            ctk.CTkLabel(f_,text=desc,font=T_SMALL,text_color=col).pack(side="left",padx=6)
        bf=ctk.CTkFrame(sc,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=10)
        GBtn(bf,"✅  Appliquer",command=self._apply_power).pack(side="left",padx=4)
        GBtn(bf,"⚡  Activer Plan Ultime",command=self._ultimate,color=GOLD).pack(side="left",padx=4)
        self._pow_con=Terminal(sc,height=110); self._pow_con.pack(fill="x",padx=12,pady=6)

    def _tab_fx(self):
        tab = self.tabs.tab("🎨 Effets visuels")
        sc = Card(tab); sc.pack(fill="both", expand=True, padx=12, pady=12)
        ctk.CTkLabel(sc, text="🎨  Effets visuels Windows", font=T_SUB,
                     text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,10))
        self._fx = {}
        for k,lbl,dft in [
            ("anim",  "✨  Animations des fenêtres",         True),
            ("shadow","🌑  Ombres portées",                  True),
            ("transp","🪟  Transparence Aero",               True),
            ("font",  "🔤  Lissage ClearType des polices",  True),
            ("task",  "📋  Aperçus de la barre des tâches", True),
            ("slide", "📜  Défilement des listes",          False),
        ]:
            f_=ctk.CTkFrame(sc,fg_color=HOVER,corner_radius=10); f_.pack(fill="x",padx=12,pady=3)
            var=ctk.BooleanVar(value=dft); self._fx[k]=var
            ctk.CTkCheckBox(f_,text=lbl,variable=var,font=T_BODY,
                            text_color=FG,fg_color=ACCENT,
                            checkmark_color=BG).pack(side="left",padx=14,pady=10)
        bf=ctk.CTkFrame(sc,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=10)
        GBtn(bf,"💨  Tout OFF (+ rapide)",command=self._fx_off,color=WARN).pack(side="left",padx=4)
        GBtn(bf,"✨  Tout ON",command=self._fx_on).pack(side="left",padx=4)

    def _tab_proc(self):
        tab = self.tabs.tab("📋 Processus")
        setup_tree_style()
        bf=ctk.CTkFrame(tab,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=8)
        GBtn(bf,"🔄  Actualiser",command=self._ref_proc).pack(side="left",padx=4)
        DBtn(bf,"☠️  Terminer",command=self._kill_proc).pack(side="left",padx=4)
        fr=ctk.CTkFrame(tab,fg_color=CARD,corner_radius=10,border_width=1,border_color=BORDER)
        fr.pack(fill="both",expand=True,padx=12,pady=(0,12))
        self._ptree=ttk.Treeview(fr,style="X.Treeview",
            columns=("pid","name","cpu","ram","status"),show="headings",selectmode="browse")
        for col,w,lbl in [("pid",60,"PID"),("name",210,"Processus"),
                          ("cpu",70,"CPU%"),("ram",85,"RAM Mo"),("status",100,"Statut")]:
            self._ptree.heading(col,text=lbl); self._ptree.column(col,width=w)
        sb=ctk.CTkScrollbar(fr,command=self._ptree.yview); sb.pack(side="right",fill="y")
        self._ptree.configure(yscrollcommand=sb.set)
        self._ptree.pack(fill="both",expand=True,padx=2,pady=2)
        self._ref_proc()

    def on_show(self):
        if not HAS_PSUTIL: return
        vm=psutil.virtual_memory()
        def f(b): return f"{b/1024**3:.2f} Go"
        self._ram_lbl.configure(
            text=f"Total: {f(vm.total)}   Utilisé: {f(vm.used)} ({vm.percent:.0f}%)   Libre: {f(vm.available)}")
        self._ram_bar.set(vm.percent/100)
        self._ram_gauge.set_value(vm.percent, f"{vm.percent:.0f}%")

    def _free_ram(self):
        self._ram_con.write("🔄 Libération mémoire...")
        threading.Thread(target=lambda:(
            subprocess.run(["PowerShell","-Command",
                "[System.GC]::Collect();[System.GC]::WaitForPendingFinalizers()"],
                capture_output=True),
            self.after(0,lambda:(self._ram_con.write("✅ RAM libérée !"),self.on_show()))),
            daemon=True).start()

    def _apply_power(self):
        plans={"balanced":"SCHEME_BALANCED","high":"SCHEME_MIN","saver":"SCHEME_MAX"}
        v=self._pow.get()
        if v=="ultimate": self._pow_con.write("⚠️ Cliquez sur 'Activer Plan Ultime'"); return
        threading.Thread(target=lambda:(
            subprocess.run(["powercfg","/setactive",plans[v]],capture_output=True),
            self.after(0,lambda:self._pow_con.write(f"✅ Plan '{v}' appliqué"))),
            daemon=True).start()

    def _ultimate(self):
        def _do():
            r=subprocess.run(["powercfg","/duplicatescheme",
                "e9a42b02-d5df-448d-aa00-03f14749eb61"],capture_output=True,text=True)
            if r.returncode==0:
                guid=r.stdout.strip().split()[-1]
                subprocess.run(["powercfg","/setactive",guid],capture_output=True)
                self.after(0,lambda:self._pow_con.write("✅ Performances Ultimes activées !"))
            else: self.after(0,lambda:self._pow_con.write("❌ Admin requis"))
        threading.Thread(target=_do,daemon=True).start()

    def _fx_off(self):
        for v in self._fx.values(): v.set(False)
        reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects","VisualFXSetting",2)
        messagebox.showinfo("OK","Effets désactivés ! Redémarrez l'Explorateur.")
    def _fx_on(self):
        for v in self._fx.values(): v.set(True)
        reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects","VisualFXSetting",1)

    def _ref_proc(self):
        threading.Thread(target=self._do_ref_proc,daemon=True).start()
    def _do_ref_proc(self):
        if not HAS_PSUTIL: return
        rows=[]
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_info","status"]):
            try:
                rows.append((str(p.info["pid"]),p.info["name"] or "?",
                    f"{p.info['cpu_percent'] or 0:.1f}",
                    f"{(p.info['memory_info'].rss or 0)/1024**2:.1f}",
                    p.info["status"] or "?"))
            except: pass
        rows.sort(key=lambda r:float(r[2]),reverse=True)
        self.after(0,lambda r=rows:(
            [self._ptree.delete(i) for i in self._ptree.get_children()],
            [self._ptree.insert("","end",values=row) for row in r[:100]]))
    def _kill_proc(self):
        sel=self._ptree.selection()
        if not sel: return
        vals=self._ptree.item(sel[0])["values"]
        pid,name=int(vals[0]),vals[1]
        if not messagebox.askyesno("Terminer",f"Terminer '{name}' (PID {pid}) ?"): return
        try: psutil.Process(pid).kill(); self._ref_proc()
        except Exception as e: messagebox.showerror("Erreur",str(e))

# ══════════════════════════════════════════════════════════════════
#  PAGE : RÉSEAU
# ══════════════════════════════════════════════════════════════════
class NetPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_net"),"🌐").pack(side="left")

        self.tabs=ctk.CTkTabview(self,fg_color=PANEL,
            segmented_button_fg_color=NAV,segmented_button_selected_color=ACCENT,
            segmented_button_unselected_color=NAV,text_color=FG2,
            border_width=1,border_color=BORDER,corner_radius=14)
        self.tabs.pack(fill="both",expand=True,padx=22,pady=(0,22))
        for tb_ in ["📡 IP","🔧 Outils","🌐 Ping","🔒 Sécurité","📊 Trafic"]:
            self.tabs.add(tb_)
        self._t_ip(); self._t_tools(); self._t_ping(); self._t_sec(); self._t_traffic()
        self.on_show()

    def _tb(self,parent,h=350):
        tb=ctk.CTkTextbox(parent,height=h,fg_color="#03030A",text_color=GREEN,
                          font=T_MONO,corner_radius=10,border_width=1,border_color=BORDER)
        tb.pack(fill="both",expand=True,padx=12,pady=12)
        tb.configure(state="disabled"); return tb

    def _set(self,tb,txt):
        def _do():
            tb.configure(state="normal"); tb.delete("1.0","end")
            tb.insert("end",txt); tb.configure(state="disabled")
        self.after(0,_do)

    def _t_ip(self):
        tab=self.tabs.tab("📡 IP")
        bf=ctk.CTkFrame(tab,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=8)
        GBtn(bf,"🔄  Actualiser",command=self._ip).pack(side="left")
        self._ip_tb=self._tb(tab)

    def _ip(self):
        threading.Thread(target=self._do_ip,daemon=True).start()
    def _do_ip(self):
        L=["═══ INFORMATIONS RÉSEAU ═══\n"]
        try:
            h=socket.gethostname(); ip=socket.gethostbyname(h)
            L+=[f"  Hostname   : {h}",f"  IP locale  : {ip}"]
            try:
                import urllib.request
                pub=urllib.request.urlopen("https://api.ipify.org",timeout=3).read().decode()
                L.append(f"  IP publique: {pub}")
            except: L.append("  IP publique: (non disponible)")
            L+=["",run_cmd(["ipconfig"],timeout=6)[:2000]]
        except Exception as e: L.append(f"  Erreur: {e}")
        self._set(self._ip_tb,"\n".join(L))

    def _t_tools(self):
        tab=self.tabs.tab("🔧 Outils")
        tools=[
            ("🌐  Vider DNS",          ["ipconfig","/flushdns"]),
            ("🔄  Réinit TCP/IP",      ["netsh","int","ip","reset"]),
            ("📡  Renouveler IP",      ["ipconfig","/release"]),
            ("📋  Netstat",            ["netstat","-an"]),
            ("🔍  Traceroute 8.8.8.8", ["tracert","-h","8","8.8.8.8"]),
            ("🧹  Winsock reset",      ["netsh","winsock","reset"]),
            ("🔒  Activer pare-feu",   ["netsh","advfirewall","set","allprofiles","state","on"]),
            ("📊  Stats interfaces",   ["netstat","-e"]),
        ]
        g=ctk.CTkFrame(tab,fg_color="transparent"); g.pack(fill="x",padx=12,pady=8)
        g.columnconfigure(0,weight=1); g.columnconfigure(1,weight=1)
        for i,(lbl,cmd) in enumerate(tools):
            GBtn(g,lbl,command=lambda c=cmd,l=lbl:self._run_tool(c,l),
                 width=220).grid(row=i//2,column=i%2,padx=5,pady=4,sticky="ew")
        self._tc=Terminal(tab,height=260); self._tc.pack(fill="both",expand=True,padx=12,pady=6)

    def _run_tool(self,cmd,label):
        self._tc.write(f"▶  {label}...")
        threading.Thread(target=lambda:self.after(0,lambda:self._tc.write(
            run_cmd(cmd,timeout=20)[:600])),daemon=True).start()

    def _t_ping(self):
        tab=self.tabs.tab("🌐 Ping")
        bf=ctk.CTkFrame(tab,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=8)
        ctk.CTkLabel(bf,text="Hôte :",font=T_BODY,text_color=FG2).pack(side="left",padx=6)
        self._ph=ctk.CTkEntry(bf,width=210,font=T_MONO,height=40,fg_color=CARD,border_color=BORDER)
        self._ph.insert(0,"8.8.8.8"); self._ph.pack(side="left",padx=6)
        ctk.CTkLabel(bf,text="Paquets :",font=T_SMALL,text_color=FG3).pack(side="left",padx=4)
        self._pn=ctk.CTkEntry(bf,width=55,font=T_MONO,height=40,fg_color=CARD,border_color=BORDER)
        self._pn.insert(0,"10"); self._pn.pack(side="left",padx=4)
        GBtn(bf,"📡  Lancer",command=self._do_ping).pack(side="left",padx=10)
        self._ping_tb=self._tb(tab,h=360)

    def _do_ping(self):
        h=self._ph.get().strip() or "8.8.8.8"; n=self._pn.get().strip() or "10"
        threading.Thread(target=lambda:self._set(self._ping_tb,
            run_cmd(["ping","-n",n,h],timeout=30)),daemon=True).start()

    def _t_sec(self):
        tab=self.tabs.tab("🔒 Sécurité")
        bf=ctk.CTkFrame(tab,fg_color="transparent"); bf.pack(fill="x",padx=12,pady=8)
        GBtn(bf,"🛡️  État pare-feu",command=self._fw).pack(side="left",padx=4)
        GBtn(bf,"🔍  Ports ouverts",command=self._ports,color=ACCENT2).pack(side="left",padx=4)
        self._st=self._tb(tab,h=360)

    def _fw(self):
        threading.Thread(target=lambda:self._set(self._st,
            run_cmd(["netsh","advfirewall","show","allprofiles"],timeout=8)),daemon=True).start()
    def _ports(self):
        self._set(self._st,"🔍 Scan ports locaux...")
        def _do():
            if not HAS_PSUTIL: self._set(self._st,"psutil requis"); return
            L=["  Port    Statut           Processus\n"]; seen=set()
            for c in psutil.net_connections(kind="inet"):
                if c.laddr and c.status in ("LISTEN","ESTABLISHED") and c.laddr.port not in seen:
                    seen.add(c.laddr.port)
                    try: proc=psutil.Process(c.pid).name() if c.pid else "?"
                    except: proc="?"
                    L.append(f"  {c.laddr.port:5d}   {c.status:<16} {proc}")
            self._set(self._st,"\n".join(L))
        threading.Thread(target=_do,daemon=True).start()

    def _t_traffic(self):
        tab=self.tabs.tab("📊 Trafic")
        hdr_=ctk.CTkFrame(tab,fg_color="transparent"); hdr_.pack(fill="x",padx=12,pady=8)
        GBtn(hdr_,"🔄  Actualiser",command=self._ref_traffic).pack(side="left")
        self._traf_tb=self._tb(tab,h=360)
        self._ref_traffic()

    def _ref_traffic(self):
        threading.Thread(target=self._do_traffic,daemon=True).start()
    def _do_traffic(self):
        if not HAS_PSUTIL: return
        net=psutil.net_io_counters(pernic=True)
        def mb(b): return f"{b/1024**2:.1f} Mo"
        L=["  Interface" + " "*22 + "Envoyé          Reçu\n"]
        for name,s in net.items():
            L.append(f"  {name:<30}  {mb(s.bytes_sent):<14}  {mb(s.bytes_recv)}")
        self._set(self._traf_tb,"\n".join(L))

    def on_show(self): self._ip()

# ══════════════════════════════════════════════════════════════════
#  PAGE : TWEAKS
# ══════════════════════════════════════════════════════════════════
class TweaksPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_tweak"),"🔧").pack(side="left",fill="x",expand=True)
        GBtn(hdr,"⚡  Tout optimiser",command=self._all,color=ACCENT3).pack(side="right")

        self.tabs=ctk.CTkTabview(self,fg_color=PANEL,
            segmented_button_fg_color=NAV,segmented_button_selected_color=ACCENT,
            segmented_button_unselected_color=NAV,text_color=FG2,
            border_width=1,border_color=BORDER,corner_radius=14)
        self.tabs.pack(fill="both",expand=True,padx=22,pady=(0,22))
        for tb_ in ["🔒 Vie privée","🚀 Performances","🎮 Gaming","🖥️ Interface","⚙️ Système","🔧 Registre"]:
            self.tabs.add(tb_)

        def con(parent):
            c=Terminal(parent,height=110); c.pack(fill="x",padx=12,pady=(4,8)); return c

        # VIE PRIVÉE
        t_=self.tabs.tab("🔒 Vie privée"); c=con(t_)
        for lbl,desc,fn,rfn in [
            ("Télémétrie OFF","Bloque l'envoi de données à Microsoft",
             lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\DataCollection","AllowTelemetry",0),
             lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\DataCollection","AllowTelemetry",1)),
            ("Cortana OFF","Désactive l'assistant vocal Cortana",
             lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\Windows Search","AllowCortana",0),None),
            ("Publicités OFF","Supprime l'ID publicitaire Windows",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo","Enabled",0,hive=winreg.HKEY_CURRENT_USER),None),
            ("Bing Start OFF","Supprime les résultats web dans Start",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Search","BingSearchEnabled",0,hive=winreg.HKEY_CURRENT_USER),None),
            ("Localisation OFF","Empêche les apps d'accéder à votre position",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\CapabilityAccessManager\ConsentStore\location","Value","Deny",winreg.REG_SZ),None),
            ("Historique OFF","Désactive la timeline Windows",
             lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\System","EnableActivityFeed",0),None),
            ("CEIP OFF","Désactive le programme d'amélioration",
             lambda:reg_set(r"SOFTWARE\Microsoft\SQMClient\Windows","CEIPEnable",0),None),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

        # PERFORMANCES
        t_=self.tabs.tab("🚀 Performances"); c=con(t_)
        for lbl,desc,fn,rfn in [
            ("Démarrage rapide ON","Boot plus rapide via hibernation partielle",
             lambda:reg_set(r"SYSTEM\CurrentControlSet\Control\Session Manager\Power","HiberbootEnabled",1),None),
            ("Défrag auto OFF","Pour SSD — désactive la défragmentation",
             lambda:subprocess.run(["schtasks","/Change","/TN",r"\Microsoft\Windows\Defrag\ScheduledDefrag","/Disable"],capture_output=True),None),
            ("TRIM SSD ON","Maintient les performances du SSD",
             lambda:subprocess.run(["fsutil","behavior","set","disabledeletenotify","0"],capture_output=True),None),
            ("SysMain OFF","Libère RAM sur petites configs",
             lambda:(subprocess.run(["sc","stop","SysMain"],capture_output=True),
                     subprocess.run(["sc","config","SysMain","start=disabled"],capture_output=True)),None),
            ("Priorité Win32","Optimise la priorité des processus",
             lambda:reg_set(r"SYSTEM\CurrentControlSet\Control\PriorityControl","Win32PrioritySeparation",38),None),
            ("Indexation OFF","Réduit l'activité disque",
             lambda:(subprocess.run(["sc","stop","WSearch"],capture_output=True),
                     subprocess.run(["sc","config","WSearch","start=disabled"],capture_output=True)),None),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

        # GAMING
        t_=self.tabs.tab("🎮 Gaming"); c=con(t_)
        for lbl,desc,fn,rfn in [
            ("Game Mode ON","Alloue plus de ressources aux jeux",
             lambda:reg_set(r"SOFTWARE\Microsoft\GameBar","AutoGameModeEnabled",1,hive=winreg.HKEY_CURRENT_USER),
             lambda:reg_set(r"SOFTWARE\Microsoft\GameBar","AutoGameModeEnabled",0,hive=winreg.HKEY_CURRENT_USER)),
            ("Game Bar OFF","Désactive la barre Xbox (gain de ressources)",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\GameDVR","AppCaptureEnabled",0,hive=winreg.HKEY_CURRENT_USER),None),
            ("GPU HW Scheduling","Améliore les perfs GPU (Win10 2004+)",
             lambda:reg_set(r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers","HwSchMode",2),None),
            ("Xbox services OFF","Désactive les services Xbox",
             lambda:(subprocess.run(["sc","stop","XblAuthManager"],capture_output=True),
                     subprocess.run(["sc","config","XblAuthManager","start=disabled"],capture_output=True)),None),
            ("Priorité GPU jeux","Augmente la priorité GPU pour les jeux",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games","GPU Priority",8),None),
            ("Fullscreen Opt.","Active les optimisations plein écran",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games","Scheduling Category","High",winreg.REG_SZ),None),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

        # INTERFACE
        t_=self.tabs.tab("🖥️ Interface"); c=con(t_)
        for lbl,desc,fn,rfn in [
            ("Mode sombre","Active le thème sombre Windows + apps",
             lambda:(reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize","AppsUseLightTheme",0,hive=winreg.HKEY_CURRENT_USER),
                     reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize","SystemUsesLightTheme",0,hive=winreg.HKEY_CURRENT_USER)),
             lambda:(reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize","AppsUseLightTheme",1,hive=winreg.HKEY_CURRENT_USER),
                     reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize","SystemUsesLightTheme",1,hive=winreg.HKEY_CURRENT_USER))),
            ("Extensions visibles","Affiche .exe .jpg .pdf",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced","HideFileExt",0,hive=winreg.HKEY_CURRENT_USER),None),
            ("Fichiers cachés","Montre les fichiers système cachés",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced","Hidden",1,hive=winreg.HKEY_CURRENT_USER),None),
            ("Start à gauche (Win11)","Aligne le bouton Start à gauche",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced","TaskbarAl",0,hive=winreg.HKEY_CURRENT_USER),
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced","TaskbarAl",1,hive=winreg.HKEY_CURRENT_USER)),
            ("Notifications OFF","Désactive les notifications toast",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\PushNotifications","ToastEnabled",0,hive=winreg.HKEY_CURRENT_USER),None),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

        # SYSTÈME
        t_=self.tabs.tab("⚙️ Système"); c=con(t_)
        for lbl,desc,fn,rfn in [
            ("UAC OFF ⚠️","Supprime les confirmations admin (risqué)",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System","EnableLUA",0),
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System","EnableLUA",1)),
            ("OneDrive OFF","Retire OneDrive du démarrage",
             lambda:(subprocess.run(["taskkill","/f","/im","OneDrive.exe"],capture_output=True),
                     reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run","OneDrive","",winreg.REG_SZ,hive=winreg.HKEY_CURRENT_USER)),None),
            ("SFC /scannow","Répare les fichiers système corrompus",
             lambda:threading.Thread(target=lambda:self.after(0,lambda:c.write(run_cmd(["sfc","/scannow"],timeout=300)[-300:])),daemon=True).start(),None),
            ("DISM RestoreHealth","Répare l'image Windows",
             lambda:threading.Thread(target=lambda:self.after(0,lambda:c.write(run_cmd(["DISM","/Online","/Cleanup-Image","/RestoreHealth"],timeout=900)[-300:])),daemon=True).start(),None),
            ("MàJ auto OFF","Désactive Windows Update automatique",
             lambda:(subprocess.run(["sc","stop","wuauserv"],capture_output=True),
                     subprocess.run(["sc","config","wuauserv","start=disabled"],capture_output=True)),
             lambda:(subprocess.run(["sc","config","wuauserv","start=auto"],capture_output=True),
                     subprocess.run(["sc","start","wuauserv"],capture_output=True))),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

        # REGISTRE
        t_=self.tabs.tab("🔧 Registre"); c=con(t_)
        GBtn(t_,"📂  Ouvrir l'éditeur de registre",
             command=lambda:subprocess.Popen(["regedit"]),
             color=ACCENT2).pack(padx=12,pady=8,anchor="w")
        for lbl,desc,fn,rfn in [
            ("Menu contextuel classique (Win11)","Restaure l'ancien menu clic droit",
             lambda:reg_set(r"SOFTWARE\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}\InprocServer32","","",winreg.REG_SZ,hive=winreg.HKEY_CURRENT_USER),None),
            ("Délai menu réduit","Rend les menus plus réactifs (MenuShowDelay=0)",
             lambda:reg_set(r"Control Panel\Desktop","MenuShowDelay","0",winreg.REG_SZ,hive=winreg.HKEY_CURRENT_USER),
             lambda:reg_set(r"Control Panel\Desktop","MenuShowDelay","400",winreg.REG_SZ,hive=winreg.HKEY_CURRENT_USER)),
            ("Désactiver SmartScreen","Désactive le filtre SmartScreen",
             lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer","SmartScreenEnabled","Off",winreg.REG_SZ),None),
        ]:
            TweakRow(t_,lbl,desc,fn,rfn,c).pack(fill="x",padx=12,pady=3)

    def _all(self):
        if not messagebox.askyesno("⚡ Optimisation MAX",
            "Appliquer tous les tweaks performance + vie privée ?\n\nRedémarrage recommandé."): return
        def _do():
            for fn in [
                lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\DataCollection","AllowTelemetry",0),
                lambda:reg_set(r"SOFTWARE\Policies\Microsoft\Windows\Windows Search","AllowCortana",0),
                lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo","Enabled",0,hive=winreg.HKEY_CURRENT_USER),
                lambda:reg_set(r"SOFTWARE\Microsoft\GameBar","AutoGameModeEnabled",1,hive=winreg.HKEY_CURRENT_USER),
                lambda:reg_set(r"SYSTEM\CurrentControlSet\Control\PriorityControl","Win32PrioritySeparation",38),
                lambda:reg_set(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize","AppsUseLightTheme",0,hive=winreg.HKEY_CURRENT_USER),
            ]:
                try: fn()
                except: pass
            self.after(0,lambda:messagebox.showinfo("✅ Terminé","Tweaks appliqués !\nRedémarrez Windows."))
        threading.Thread(target=_do,daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE : PROCESSUS
# ══════════════════════════════════════════════════════════════════
class ProcsPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._all_rows=[]; self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_proc"),"📊").pack(side="left",fill="x",expand=True)
        GBtn(hdr,"🔄",command=self.on_show).pack(side="right",padx=4)
        DBtn(hdr,"☠️  Terminer",command=self._kill).pack(side="right",padx=4)
        GBtn(hdr,"ℹ️  Détails",command=self._details,color=ACCENT2).pack(side="right",padx=4)

        frow=ctk.CTkFrame(self,fg_color="transparent"); frow.pack(fill="x",padx=26,pady=4)
        ctk.CTkLabel(frow,text="🔍  Filtrer :",font=T_BODY,text_color=FG2).pack(side="left",padx=6)
        self._fv=ctk.StringVar(); self._fv.trace("w",lambda *a:self._filter())
        ctk.CTkEntry(frow,textvariable=self._fv,width=280,font=T_MONO,height=40,
                     fg_color=CARD,border_color=BORDER,
                     placeholder_text="Nom du processus...").pack(side="left",padx=8)

        setup_tree_style()
        fr=ctk.CTkFrame(self,fg_color=CARD,corner_radius=12,border_width=1,border_color=BORDER)
        fr.pack(fill="both",expand=True,padx=26,pady=(6,26))
        self._tree=ttk.Treeview(fr,style="X.Treeview",
            columns=("pid","name","cpu","ram","status","user"),show="headings",selectmode="browse")
        for col,w,lbl in [("pid",65,"PID"),("name",220,"Processus"),
                          ("cpu",75,"CPU%"),("ram",90,"RAM Mo"),
                          ("status",100,"Statut"),("user",140,"Utilisateur")]:
            self._tree.heading(col,text=lbl); self._tree.column(col,width=w)
        sb=ctk.CTkScrollbar(fr,command=self._tree.yview); sb.pack(side="right",fill="y")
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(fill="both",expand=True,padx=2,pady=2)
        self.on_show()

    def on_show(self):
        threading.Thread(target=self._fetch,daemon=True).start()
    def _fetch(self):
        if not HAS_PSUTIL: return
        rows=[]
        for p in psutil.process_iter(["pid","name","cpu_percent","memory_info","status","username"]):
            try:
                rows.append((str(p.info["pid"]),p.info["name"] or "?",
                    f"{p.info['cpu_percent'] or 0:.1f}",
                    f"{(p.info['memory_info'].rss or 0)/1024**2:.1f}",
                    p.info["status"] or "?",
                    (p.info["username"] or "?").split("\\")[-1]))
            except: pass
        rows.sort(key=lambda r:float(r[2]),reverse=True)
        self._all_rows=rows; self.after(0,self._filter)
    def _filter(self):
        q=self._fv.get().lower()
        for i in self._tree.get_children(): self._tree.delete(i)
        for r in self._all_rows:
            if not q or q in r[1].lower(): self._tree.insert("","end",values=r)
    def _kill(self):
        sel=self._tree.selection()
        if not sel: return
        vals=self._tree.item(sel[0])["values"]
        pid,name=int(vals[0]),vals[1]
        if not messagebox.askyesno("Terminer",f"Terminer '{name}' ?"): return
        try: psutil.Process(pid).kill(); self.on_show()
        except Exception as e: messagebox.showerror("Erreur",str(e))
    def _details(self):
        sel=self._tree.selection()
        if not sel: return
        vals=self._tree.item(sel[0])["values"]; pid=int(vals[0])
        try:
            p=psutil.Process(pid)
            info=f"PID: {pid}\nNom: {p.name()}\nExe: {p.exe()}\n" \
                 f"Status: {p.status()}\nRAM: {p.memory_info().rss/1024**2:.1f} Mo\n" \
                 f"Threads: {p.num_threads()}"
            messagebox.showinfo(f"Détails — {p.name()}",info)
        except Exception as e: messagebox.showerror("Erreur",str(e))

# ══════════════════════════════════════════════════════════════════
#  PAGE : DÉMARRAGE
# ══════════════════════════════════════════════════════════════════
class StartupPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_start"),"🚀").pack(side="left",fill="x",expand=True)
        GBtn(hdr,"🔄  Actualiser",command=self.on_show).pack(side="right",padx=4)
        DBtn(hdr,"🚫  Désactiver",command=self._disable).pack(side="right",padx=4)
        GBtn(hdr,"📂  Regedit",command=lambda:subprocess.Popen(["regedit"]),color=ACCENT2).pack(side="right",padx=4)
        setup_tree_style()
        fr=ctk.CTkFrame(self,fg_color=CARD,corner_radius=12,border_width=1,border_color=BORDER)
        fr.pack(fill="both",expand=True,padx=26,pady=(6,26))
        self._tree=ttk.Treeview(fr,style="X.Treeview",
            columns=("name","path","src"),show="headings",selectmode="browse")
        for col,w,lbl in [("name",210,"Nom"),("path",440,"Chemin"),("src",90,"Source")]:
            self._tree.heading(col,text=lbl); self._tree.column(col,width=w)
        sb=ctk.CTkScrollbar(fr,command=self._tree.yview); sb.pack(side="right",fill="y")
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(fill="both",expand=True,padx=2,pady=2)
        self.on_show()

    def on_show(self):
        threading.Thread(target=self._fetch,daemon=True).start()
    def _fetch(self):
        items=[]
        for hive,path,src in [
            (winreg.HKEY_LOCAL_MACHINE,r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run","HKLM"),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run","HKCU"),
        ]:
            try:
                k=winreg.OpenKey(hive,path); i=0
                while True:
                    try: n,v,_=winreg.EnumValue(k,i); items.append((n,v[:80],src)); i+=1
                    except: break
                winreg.CloseKey(k)
            except: pass
        self.after(0,lambda r=items:(
            [self._tree.delete(i) for i in self._tree.get_children()],
            [self._tree.insert("","end",values=row) for row in r]))
    def _disable(self):
        sel=self._tree.selection()
        if not sel: return
        vals=self._tree.item(sel[0])["values"]; name,src=vals[0],vals[2]
        hive=winreg.HKEY_LOCAL_MACHINE if src=="HKLM" else winreg.HKEY_CURRENT_USER
        if not messagebox.askyesno("Désactiver",f"Retirer '{name}' du démarrage ?"): return
        try:
            k=winreg.OpenKey(hive,r"SOFTWARE\Microsoft\Windows\CurrentVersion\Run",
                             0,winreg.KEY_SET_VALUE)
            winreg.DeleteValue(k,name); winreg.CloseKey(k)
            self.on_show(); self.app.set_status(f"'{name}' retiré","ok")
        except Exception as e: messagebox.showerror("Erreur",str(e))

# ══════════════════════════════════════════════════════════════════
#  PAGE : DISQUES
# ══════════════════════════════════════════════════════════════════
class DiskPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_disk"),"💾").pack(side="left",fill="x",expand=True)
        GBtn(hdr,"🔄",command=self.on_show).pack(side="right")

        # Jauges disques
        self._dg=ctk.CTkFrame(self,fg_color="transparent")
        self._dg.pack(fill="x",padx=26,pady=6)

        # Jauges circulaires pour chaque partition
        self._disk_gauge_frame=ctk.CTkFrame(self,fg_color=CARD,corner_radius=14,
                                            border_width=1,border_color=BORDER)
        self._disk_gauge_frame.pack(fill="x",padx=26,pady=6)
        ctk.CTkLabel(self._disk_gauge_frame,text="💾  PARTITIONS — JAUGES D'OCCUPATION",
                     font=T_SUB,text_color=ACCENT).pack(anchor="w",padx=16,pady=(14,4))
        self._gauge_row=ctk.CTkFrame(self._disk_gauge_frame,fg_color="transparent")
        self._gauge_row.pack(fill="x",padx=10,pady=(0,16))

        bf=ctk.CTkFrame(self,fg_color="transparent"); bf.pack(fill="x",padx=26,pady=6)
        GBtn(bf,"🔧  Défragmenter C:",command=lambda:self._run("Défrag",["defrag","C:","/U","/V"])).pack(side="left",padx=4)
        GBtn(bf,"✅  TRIM SSD",command=lambda:self._run("TRIM",["fsutil","behavior","set","disabledeletenotify","0"]),color=GREEN).pack(side="left",padx=4)
        GBtn(bf,"🔍  CHKDSK C:",command=lambda:self._run("CHKDSK",["chkdsk","C:"]),color=WARN).pack(side="left",padx=4)
        GBtn(bf,"📊  Gros fichiers (>100 Mo)",command=self._find_large,color=ACCENT2).pack(side="left",padx=4)

        self._con=Terminal(self,height=240); self._con.pack(fill="x",padx=26,pady=6)
        self.on_show()

    def on_show(self):
        threading.Thread(target=self._fetch,daemon=True).start()
    def _fetch(self):
        if not HAS_PSUTIL: return
        rows=[]
        for p in psutil.disk_partitions():
            try: rows.append((p.device,p.mountpoint,p.fstype,psutil.disk_usage(p.mountpoint)))
            except: pass
        self.after(0,lambda r=rows:self._fill(r))
    def _fill(self,rows):
        # Cartes
        for w in self._dg.winfo_children(): w.destroy()
        # Jauges circulaires
        for w in self._gauge_row.winfo_children(): w.destroy()

        colors=[ACCENT,GREEN,ACCENT3,WARN,ACCENT2,GOLD]
        for i,(dev,mnt,fs,u) in enumerate(rows):
            self._dg.columnconfigure(i,weight=1)
            c=Card(self._dg); c.grid(row=0,column=i,padx=6,pady=4,sticky="nsew")
            def fmt(b): return f"{b/1024**3:.1f} Go"
            col=colors[i%len(colors)]
            col_v=GREEN if u.percent<70 else WARN if u.percent<90 else RED
            ctk.CTkLabel(c,text=dev,font=T_SUB,text_color=ACCENT).pack(anchor="w",padx=14,pady=(14,2))
            ctk.CTkLabel(c,text=f"{mnt} [{fs}]",font=T_SMALL,text_color=FG2).pack(anchor="w",padx=14)
            b_=ctk.CTkProgressBar(c,height=12,fg_color=BORDER,progress_color=col_v,corner_radius=6)
            b_.pack(fill="x",padx=14,pady=6); b_.set(u.percent/100)
            ctk.CTkLabel(c,text=f"{fmt(u.used)} / {fmt(u.total)}  ({u.percent:.0f}%)",
                         font=T_BODY,text_color=col_v).pack(anchor="w",padx=14,pady=(0,14))

            # Jauge circulaire
            g=CircleGauge(self._gauge_row,label=dev.replace(":\\",""),
                          color=col,size=110,thickness=11)
            g.grid(row=0,column=i,padx=10,pady=8)
            self._gauge_row.columnconfigure(i,weight=1)
            g.set_value(u.percent,f"{u.percent:.0f}%")

    def _run(self,label,cmd):
        self._con.write(f"▶  {label}...")
        threading.Thread(target=lambda:self.after(0,lambda:self._con.write(
            run_cmd(cmd,timeout=60)[:500])),daemon=True).start()
    def _find_large(self):
        self._con.write("🔍 Recherche fichiers > 100 Mo...")
        def _do():
            results=[]
            for root,_,files in os.walk(os.path.expanduser("~")):
                for f in files:
                    try:
                        fp=os.path.join(root,f); sz=os.path.getsize(fp)
                        if sz>100*1024**2: results.append((sz,fp))
                    except: pass
            results.sort(reverse=True)
            lines=[f"  {sz/1024**2:6.0f} Mo   {fp}" for sz,fp in results[:25]]
            self.after(0,lambda:self._con.write("\n".join(lines) if results else "  Aucun fichier > 100 Mo"))
        threading.Thread(target=_do,daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE : SÉCURITÉ
# ══════════════════════════════════════════════════════════════════
class SecPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_sec"),"🛡️").pack(side="left",fill="x",expand=True)
        GBtn(hdr,"🔄  Analyser",command=self.on_show).pack(side="right")

        # Score avec jauge circulaire
        sc=Card(self); sc.pack(fill="x",padx=26,pady=6)
        sc_row=ctk.CTkFrame(sc,fg_color="transparent")
        sc_row.pack(fill="x",padx=16,pady=16)
        sc_row.columnconfigure(0,weight=0); sc_row.columnconfigure(1,weight=1)

        self._sec_gauge=CircleGauge(sc_row,label="Sécurité",color=GREEN,size=150,thickness=15)
        self._sec_gauge.grid(row=0,column=0,padx=14,pady=10)

        right_=ctk.CTkFrame(sc_row,fg_color="transparent")
        right_.grid(row=0,column=1,padx=10,sticky="nsew")
        self._score_lbl=ctk.CTkLabel(right_,text="Score: -- / 100",
            font=("Segoe UI",26,"bold"),text_color=GREEN)
        self._score_lbl.pack(anchor="w",pady=(20,6))
        self._score_bar=ctk.CTkProgressBar(right_,height=18,fg_color=BORDER,
                                           progress_color=GREEN,corner_radius=9)
        self._score_bar.pack(fill="x",pady=(0,10)); self._score_bar.set(0)

        self._cf=ctk.CTkFrame(self,fg_color="transparent"); self._cf.pack(fill="x",padx=26,pady=6)
        self._con=Terminal(self,height=160); self._con.pack(fill="x",padx=26,pady=8)
        self.on_show()

    def on_show(self):
        threading.Thread(target=self._check,daemon=True).start()
    def _check(self):
        results=[]
        out=run_cmd(["netsh","advfirewall","show","allprofiles"],timeout=6)
        results.append(("🛡️  Pare-feu Windows","ON" in out.upper() or "Activé" in out))
        v=reg_get(r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System","EnableLUA")
        results.append(("🔐  UAC activé",v==1 or v is None))
        out2=run_cmd(["sc","query","WinDefend"],timeout=5)
        results.append(("🦠  Windows Defender","RUNNING" in out2))
        v2=reg_get(r"SYSTEM\CurrentControlSet\Control\Terminal Server","fDenyTSConnections")
        results.append(("🖥️  Bureau à distance désactivé",v2==1))
        out3=run_cmd(["sc","query","wuauserv"],timeout=5)
        results.append(("🔄  Windows Update actif","RUNNING" in out3 or "STOPPED" in out3))
        score=int(sum(1 for _,ok in results if ok)/len(results)*100)
        self.after(0,lambda s=score,r=results:self._show(s,r))
    def _show(self,score,results):
        col=GREEN if score>=80 else WARN if score>=50 else RED
        self._score_lbl.configure(text=f"Score sécurité : {score} / 100",text_color=col)
        self._score_bar.configure(progress_color=col); self._score_bar.set(score/100)
        self._sec_gauge.set_value(score,f"{score}")
        for w in self._cf.winfo_children(): w.destroy()
        for lbl,ok in results:
            f_=ctk.CTkFrame(self._cf,fg_color=CARD,corner_radius=10,height=50)
            f_.pack(fill="x",padx=4,pady=3); f_.pack_propagate(False)
            c2=GREEN if ok else RED; ico="✅" if ok else "❌"
            ctk.CTkLabel(f_,text=f"  {ico}  {lbl}",font=T_BODY,text_color=c2).pack(side="left",padx=14)
            ctk.CTkLabel(f_,text="Protégé" if ok else "⚠️ Vérifier",
                         font=T_SMALL,text_color=c2).pack(side="right",padx=14)

# ══════════════════════════════════════════════════════════════════
#  PAGE : OUTILS SYSTÈME
# ══════════════════════════════════════════════════════════════════
class ToolsPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        hdr=ctk.CTkFrame(self,fg_color="transparent")
        hdr.pack(fill="x",padx=26,pady=(18,14))
        SectionTitle(hdr,t("nav_tools"),"🛠️").pack(side="left")

        # Grille d'outils Windows
        grid=ctk.CTkFrame(self,fg_color="transparent")
        grid.pack(fill="x",padx=26,pady=6)

        tools=[
            ("🔧 Gestionnaire de tâches",    ["taskmgr"]),
            ("💾 Gestion des disques",        ["diskmgmt.msc"]),
            ("🖥️ Informations système",       ["msinfo32"]),
            ("🔌 Gestionnaire périphériques", ["devmgmt.msc"]),
            ("🌐 Connexions réseau",          ["ncpa.cpl"]),
            ("🔑 Éditeur de registre",        ["regedit"]),
            ("⚡ Performances système",       ["perfmon"]),
            ("🛡️ Windows Defender",           ["windowsdefender:"]),
            ("🔄 Services Windows",           ["services.msc"]),
            ("📋 Planificateur de tâches",    ["taskschd.msc"]),
            ("🔒 Stratégie de sécurité",      ["secpol.msc"]),
            ("💽 Nettoyage de disque",        ["cleanmgr"]),
            ("🔧 Config système (msconfig)",  ["msconfig"]),
            ("📊 Moniteur de ressources",     ["resmon"]),
            ("🌐 Options Internet",           ["inetcpl.cpl"]),
            ("🖨️ Imprimantes et scanners",    ["ms-settings:printers"]),
        ]
        for i,(lbl,cmd) in enumerate(tools):
            grid.columnconfigure(i%4,weight=1)
            btn=ctk.CTkButton(grid,text=lbl,font=T_BODY,
                fg_color=CARD,hover_color=HOVER,text_color=FG,
                corner_radius=10,height=52,border_width=1,border_color=BORDER,
                command=lambda c=cmd:threading.Thread(
                    target=lambda:subprocess.Popen(c,shell=True),daemon=True).start())
            btn.grid(row=i//4,column=i%4,padx=5,pady=5,sticky="ew")

        # Informations système rapides
        ctk.CTkFrame(self,height=1,fg_color=BORDER).pack(fill="x",padx=26,pady=14)
        SectionTitle(self,"Commandes rapides","⌨️").pack(fill="x",padx=26,pady=(6,10))

        cmd_frame=ctk.CTkFrame(self,fg_color="transparent")
        cmd_frame.pack(fill="x",padx=26,pady=4)

        entry_row=ctk.CTkFrame(cmd_frame,fg_color="transparent")
        entry_row.pack(fill="x",pady=6)
        ctk.CTkLabel(entry_row,text="Commande :",font=T_BODY,text_color=FG2).pack(side="left",padx=6)
        self._cmd_entry=ctk.CTkEntry(entry_row,width=400,font=T_MONO,height=40,
                                     fg_color=CARD,border_color=BORDER,
                                     placeholder_text="ipconfig /all, netstat -an, etc.")
        self._cmd_entry.pack(side="left",padx=8)
        GBtn(entry_row,"▶  Exécuter",command=self._run_cmd_).pack(side="left",padx=6)

        self._cmd_con=Terminal(cmd_frame,height=250)
        self._cmd_con.pack(fill="x",pady=6)

    def _run_cmd_(self):
        cmd=self._cmd_entry.get().strip()
        if not cmd: return
        self._cmd_con.write(f"$ {cmd}")
        threading.Thread(target=lambda:self.after(0,lambda:
            self._cmd_con.write(run_cmd(cmd.split(),timeout=15)[:800])),
            daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE : À PROPOS
# ══════════════════════════════════════════════════════════════════
class AboutPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw); self._build()

    def _build(self):
        ctk.CTkFrame(self,fg_color="transparent",height=30).pack()
        c=Card(self,accent=True); c.pack(padx=80,pady=10)

        h=ctk.CTkFrame(c,fg_color=CARD2,corner_radius=12)
        h.pack(fill="x",padx=16,pady=(16,0))

        # Jauge décorative
        gauge_row=ctk.CTkFrame(h,fg_color="transparent")
        gauge_row.pack(pady=(16,0))
        for lbl,col,val in [("SYS",ACCENT,92),("NET",GREEN,78),("SEC",GOLD,85)]:
            g=CircleGauge(gauge_row,label=lbl,color=col,size=90,thickness=9)
            g.pack(side="left",padx=14)
            g.set_value(val,str(val))

        ctk.CTkLabel(h,text="SOS INFO LUDO",font=("Segoe UI",30,"bold"),
                     text_color=FG).pack(pady=(12,2))
        ctk.CTkLabel(h,text="Windows Optimizer v3.0  —  Édition Ultime",
                     font=T_BODY,text_color=ACCENT).pack(pady=(0,16))

        ctk.CTkFrame(c,height=1,fg_color=BORDER).pack(fill="x",padx=24,pady=10)
        for k,v,col in [
            ("👤  Développeur",  "SOS INFO LUDO",                   ACCENT),
            ("📞  Contact",      "06.59.59.05.15",                      GREEN),
            ("🐙  GitHub",       "github.com/lerapeurdu62280-debug", ACCENT2),
            ("🛠️  Langages",    "Python 3  +  CustomTkinter  +  Canvas",FG),
            ("💻  Compatible",   "Windows 10 / 11  (64-bit)",        FG),
            ("📦  Version",      "3.0.0  —  Édition Ultime",         GOLD),
            ("🌐  Langues",      "Français  /  English",             ACCENT3),
        ]:
            f_=ctk.CTkFrame(c,fg_color="transparent"); f_.pack(fill="x",padx=30,pady=5)
            ctk.CTkLabel(f_,text=k,width=200,font=T_BODY,text_color=FG2,anchor="w").pack(side="left")
            ctk.CTkLabel(f_,text=v,font=T_SUB,text_color=col,anchor="w").pack(side="left")

        ctk.CTkFrame(c,height=1,fg_color=BORDER).pack(fill="x",padx=24,pady=12)
        ctk.CTkLabel(c,text="🚀  Optimisez votre Windows comme jamais auparavant !",
                     font=("Segoe UI",12,"italic"),text_color=FG3).pack(pady=(0,22))

        bf=ctk.CTkFrame(self,fg_color="transparent"); bf.pack(pady=16)
        GBtn(bf,"🐙  GitHub",
             command=lambda:os.startfile("https://github.com/lerapeurdu62280-debug"),
             width=180,height=46).pack(side="left",padx=10)
        GBtn(bf,"🔄  Relancer en Admin",
             command=lambda:(os.execv(sys.executable,[sys.executable]+sys.argv) if is_admin()
                            else ctypes.windll.shell32.ShellExecuteW(None,"runas",sys.executable,
                                " ".join([f'"{a}"' for a in sys.argv]),None,1)),
             color=ACCENT2,width=200,height=46).pack(side="left",padx=10)

# ══════════════════════════════════════════════════════════════════
#  PAGE : ACCÈS DISTANT — ANYDESK (simplifié pour les clients)
# ══════════════════════════════════════════════════════════════════
class RemotePage(Page):
    """Page AnyDesk — simple, claire, pour vos clients non-techniciens"""

    ANYDESK_URL = "https://download.anydesk.com/AnyDesk.exe"
    ANYDESK_EXE = "AnyDesk.exe"
    ANYDESK_PATHS = [
        "C:\\Program Files (x86)\\AnyDesk\\AnyDesk.exe",
        "C:\\Program Files\\AnyDesk\\AnyDesk.exe",
        os.path.join(os.path.expanduser("~"), "Downloads", "AnyDesk.exe"),
        os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "AnyDesk", "AnyDesk.exe"),
    ]

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._dl_running = False
        self._build()

    def _build(self):
        # ── En-tête ──────────────────────────────────────────────
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, "Accès à Distance", "📡").pack(side="left")

        # ── Hero card AnyDesk ─────────────────────────────────────
        hero = ctk.CTkFrame(self, fg_color="#1A0A08", corner_radius=18,
                            border_width=2, border_color="#E8423F")
        hero.pack(fill="x", padx=26, pady=(0,16))

        # Barre rouge en haut
        ctk.CTkFrame(hero, height=5, fg_color="#E8423F",
                     corner_radius=0).pack(fill="x")

        inner = ctk.CTkFrame(hero, fg_color="transparent")
        inner.pack(fill="both", padx=24, pady=20)
        inner.columnconfigure(0, weight=0)
        inner.columnconfigure(1, weight=1)

        # Colonne gauche — logo + bouton
        left_col = ctk.CTkFrame(inner, fg_color="transparent")
        left_col.grid(row=0, column=0, padx=(0,30), sticky="nsew")

        ctk.CTkLabel(left_col, text="🖥️",
                     font=("Segoe UI", 72),
                     text_color="#E8423F").pack(pady=(0,6))
        ctk.CTkLabel(left_col, text="AnyDesk",
                     font=("Segoe UI", 26, "bold"),
                     text_color=FG).pack()
        ctk.CTkLabel(left_col, text="Accès à distance",
                     font=T_SMALL, text_color=FG2).pack(pady=(2,16))

        # Bouton principal GRAND
        self._btn_launch = ctk.CTkButton(
            left_col,
            text="🚀  Lancer AnyDesk",
            font=("Segoe UI", 14, "bold"),
            width=220, height=56,
            fg_color="#E8423F",
            hover_color="#AA2020",
            text_color="white",
            corner_radius=14,
            command=self._launch_anydesk)
        self._btn_launch.pack(pady=(0,8))

        GBtn(left_col, "⬇️  Télécharger seulement",
             color=CARD2, width=220, height=38,
             command=self._download_only).pack()

        # Barre de progression
        self._prog = ctk.CTkProgressBar(left_col, width=220, height=10,
                                         fg_color=BORDER, progress_color="#E8423F",
                                         corner_radius=5)
        self._prog_lbl = ctk.CTkLabel(left_col, text="", font=T_MICRO, text_color=FG2)

        # Colonne droite — infos
        right_col = ctk.CTkFrame(inner, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew")

        ctk.CTkLabel(right_col, text="Pourquoi AnyDesk ?",
                     font=("Segoe UI", 15, "bold"),
                     text_color="#E8423F").pack(anchor="w", pady=(0,12))

        feats = [
            ("⚡", "Ultra rapide",          "Connexion fluide même sur réseau lent"),
            ("🔒", "Sécurisé",              "Chiffrement AES-256 bout-en-bout"),
            ("💼", "Portable",              "Aucune installation requise"),
            ("🆓", "Gratuit",               "Usage personnel 100% gratuit"),
            ("🖱️", "Contrôle complet",      "Le technicien voit et contrôle votre écran"),
            ("📁", "Transfert fichiers",    "Envoi de fichiers pendant la session"),
        ]
        for icon, title, desc in feats:
            row_ = ctk.CTkFrame(right_col, fg_color=HOVER, corner_radius=10)
            row_.pack(fill="x", pady=3)
            ctk.CTkLabel(row_, text=icon, font=("Segoe UI",20),
                         text_color="#E8423F", width=36).pack(side="left", padx=(10,6), pady=8)
            txt = ctk.CTkFrame(row_, fg_color="transparent")
            txt.pack(side="left", fill="both", expand=True, pady=8)
            ctk.CTkLabel(txt, text=title, font=T_SUB, text_color=FG, anchor="w").pack(anchor="w")
            ctk.CTkLabel(txt, text=desc, font=T_MICRO, text_color=FG2, anchor="w").pack(anchor="w")

        # ── Guide client étape par étape ──────────────────────────
        ctk.CTkFrame(self, height=2, fg_color=BORDER).pack(fill="x", padx=26, pady=12)

        guide_title = ctk.CTkFrame(self, fg_color="transparent")
        guide_title.pack(fill="x", padx=26, pady=(0,10))
        ctk.CTkLabel(guide_title,
                     text="📖  Comment ça marche ? Guide en 4 étapes simples",
                     font=T_HEAD, text_color=ACCENT).pack(anchor="w")

        steps_frame = ctk.CTkFrame(self, fg_color="transparent")
        steps_frame.pack(fill="x", padx=26, pady=(0,10))
        steps_frame.columnconfigure(0,weight=1); steps_frame.columnconfigure(1,weight=1)
        steps_frame.columnconfigure(2,weight=1); steps_frame.columnconfigure(3,weight=1)

        steps = [
            ("1", "#E8423F",
             "Cliquez\n🚀 Lancer AnyDesk",
             "Ci-dessus.\nAnyDesk démarre\nautomatiquement."),
            ("2", ACCENT,
             "Notez votre ID",
             "Un numéro à 9 chiffres\ns'affiche dans\nla fenêtre AnyDesk."),
            ("3", GREEN,
             "Appelez votre\ntechnicien",
             "SOS INFO LUDO\n06.59.59.05.15\nCommuniquez votre ID."),
            ("4", GOLD,
             "Acceptez\nla connexion",
             "Cliquez Accepter\nquand la demande\napparaît à l'écran."),
        ]
        for i, (num, col, title, desc) in enumerate(steps):
            card = ctk.CTkFrame(steps_frame, fg_color=CARD, corner_radius=14,
                                border_width=1, border_color=col)
            card.grid(row=0, column=i, padx=6, pady=6, sticky="nsew")
            ctk.CTkFrame(card, height=4, fg_color=col, corner_radius=0).pack(fill="x")
            ctk.CTkLabel(card, text=num, font=("Segoe UI",32,"bold"),
                         text_color=col).pack(pady=(12,4))
            ctk.CTkLabel(card, text=title, font=T_SUB,
                         text_color=FG, justify="center").pack(pady=(0,6))
            ctk.CTkLabel(card, text=desc, font=T_SMALL,
                         text_color=FG2, justify="center").pack(pady=(0,14), padx=10)

        # ── Bandeau contact ───────────────────────────────────────
        contact = ctk.CTkFrame(self, fg_color="#0A0A20", corner_radius=12,
                               border_width=1, border_color=ACCENT)
        contact.pack(fill="x", padx=26, pady=(8,26))
        ctk.CTkLabel(contact,
            text="📞  Besoin d\'aide ?  Appelez SOS INFO LUDO :  06.59.59.05.15",
            font=("Segoe UI", 14, "bold"), text_color=ACCENT).pack(pady=14)

    # ── Logique installation / lancement ──────────────────────────
    def _find_anydesk(self):
        for path in self.ANYDESK_PATHS:
            if os.path.isfile(path): return path
        import shutil as sh_
        found = sh_.which(self.ANYDESK_EXE)
        return found

    def _launch_anydesk(self):
        if self._dl_running: return
        threading.Thread(target=self._do_launch, daemon=True).start()

    def _do_launch(self):
        self.after(0, lambda: self._btn_launch.configure(
            text="⏳  Vérification...", state="disabled"))

        # Déjà installé ?
        exe = self._find_anydesk()
        if exe:
            self.after(0, lambda: self._btn_launch.configure(
                text="▶  Lancement...", fg_color="#E8423F"))
            try:
                subprocess.Popen([exe])
                self.after(1500, lambda: self._btn_launch.configure(
                    text="✅  AnyDesk ouvert !", state="normal"))
            except Exception as e:
                self.after(0, lambda: self._btn_launch.configure(
                    text=f"❌  Erreur", state="normal"))
            return

        # Téléchargement
        self._dl_running = True
        dest = os.path.join(tempfile.gettempdir(), self.ANYDESK_EXE)
        self.after(0, lambda: (
            self._prog.pack(pady=(10,2)), self._prog.set(0),
            self._prog_lbl.pack(), self._btn_launch.configure(text="⬇️  Téléchargement...")))
        try:
            import urllib.request
            def on_progress(block, bsize, total):
                if total > 0:
                    pct = min(1.0, block * bsize / total)
                    self.after(0, lambda p=pct: (
                        self._prog.set(p),
                        self._prog_lbl.configure(
                            text=f"⬇️  AnyDesk  {p*100:.0f}%  ({block*bsize/1024:.0f} Ko)"),
                        self._btn_launch.configure(text=f"⬇️  {p*100:.0f}%")))
            urllib.request.urlretrieve(self.ANYDESK_URL, dest, reporthook=on_progress)
            self.after(0, lambda: (self._prog.set(1),
                self._prog_lbl.configure(text="✅  Téléchargé ! Lancement..."),
                self._btn_launch.configure(text="▶  Lancement...")))
            time.sleep(0.5)
            subprocess.Popen([dest])
            self.after(1500, lambda: (
                self._btn_launch.configure(text="✅  AnyDesk ouvert !", state="normal"),
                self._prog.pack_forget(), self._prog_lbl.pack_forget()))
        except Exception as e:
            self.after(0, lambda: (
                self._btn_launch.configure(text="❌  Réessayer", state="normal"),
                self._prog_lbl.configure(text=f"Erreur: {e}", text_color=RED),
                self._prog.pack_forget()))
        finally:
            self._dl_running = False

    def _download_only(self):
        if self._dl_running: return
        threading.Thread(target=self._do_dl_only, daemon=True).start()

    def _do_dl_only(self):
        dest = os.path.join(os.path.expanduser("~"), "Downloads", self.ANYDESK_EXE)
        self._dl_running = True
        self.after(0, lambda: (
            self._prog.pack(pady=(10,2)), self._prog.set(0), self._prog_lbl.pack()))
        try:
            import urllib.request
            def on_progress(block, bsize, total):
                if total > 0:
                    pct = min(1.0, block * bsize / total)
                    self.after(0, lambda p=pct: (
                        self._prog.set(p),
                        self._prog_lbl.configure(text=f"⬇️  {p*100:.0f}%")))
            urllib.request.urlretrieve(self.ANYDESK_URL, dest, reporthook=on_progress)
            self.after(0, lambda: (
                self._prog.set(1),
                self._prog_lbl.configure(text=f"✅  Sauvegardé dans Téléchargements", text_color=GREEN)))
            time.sleep(1)
            subprocess.Popen(["explorer", "/select,", dest])
            self.after(2000, lambda: (self._prog.pack_forget(), self._prog_lbl.pack_forget()))
        except Exception as e:
            self.after(0, lambda: self._prog_lbl.configure(text=f"❌  {e}", text_color=RED))
        finally:
            self._dl_running = False

# ══════════════════════════════════════════════════════════════════
#  PAGE : RAPPORT PDF DU PC
# ══════════════════════════════════════════════════════════════════
class ReportPage(Page):
    """Génère un rapport complet du PC en PDF ou TXT — envoyable au client"""

    HISTORY_FILE = os.path.join(os.path.expanduser("~"), "AppData", "Local",
                                "SOS_INFO_LUDO", "history.json")

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._report_data = {}
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, "Rapport du PC", "📄").pack(side="left", fill="x", expand=True)
        GBtn(hdr, "🔍  Analyser le PC", command=self._analyze,
             color=ACCENT2).pack(side="right", padx=4)

        cols = ctk.CTkFrame(self, fg_color="transparent")
        cols.pack(fill="x", padx=26, pady=6)
        cols.columnconfigure(0, weight=1)
        cols.columnconfigure(1, weight=1)

        # ── Colonne gauche : infos client + options ───────────────
        left = Card(cols)
        left.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(left, text="👤  Informations client",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,8))

        fields = [
            ("_f_name",    "Nom du client",        "Ex: Dupont Jean"),
            ("_f_email",   "Email",                "client@email.com"),
            ("_f_phone",   "Téléphone",            "06 XX XX XX XX"),
            ("_f_problem", "Problème signalé",     "Décrivez le problème..."),
            ("_f_action",  "Actions effectuées",   "Nettoyage, réparation..."),
            ("_f_price",   "Montant intervention", "Ex: 45.00 €"),
        ]
        self._fields = {}
        for attr, lbl, placeholder in fields:
            ctk.CTkLabel(left, text=lbl, font=T_SMALL,
                         text_color=FG2).pack(anchor="w", padx=16, pady=(4,0))
            if attr in ("_f_problem", "_f_action"):
                entry = ctk.CTkTextbox(left, height=55, font=T_BODY,
                                       fg_color=CARD2, border_width=1,
                                       border_color=BORDER, corner_radius=8)
                entry.pack(fill="x", padx=16, pady=(2,4))
            else:
                entry = ctk.CTkEntry(left, placeholder_text=placeholder,
                                     font=T_BODY, height=36,
                                     fg_color=CARD2, border_color=BORDER)
                entry.pack(fill="x", padx=16, pady=(2,4))
            self._fields[attr] = entry

        # Note / avertissement
        ctk.CTkLabel(left, text="📋  Note additionnelle",
                     font=T_SMALL, text_color=FG2).pack(anchor="w", padx=16, pady=(4,0))
        self._f_note = ctk.CTkTextbox(left, height=60, font=T_BODY,
                                       fg_color=CARD2, border_width=1,
                                       border_color=BORDER, corner_radius=8)
        self._f_note.pack(fill="x", padx=16, pady=(2,12))

        # ── Colonne droite : prévisualisation + export ────────────
        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, padx=6, sticky="nsew")

        prev_card = Card(right); prev_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(prev_card, text="👁️  Prévisualisation",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,6))
        self._preview = ctk.CTkTextbox(prev_card, height=280,
                                        fg_color="#04040E",
                                        text_color=ACCENT,
                                        font=T_MONO, corner_radius=8)
        self._preview.pack(fill="x", padx=12, pady=(0,12))
        self._preview.configure(state="disabled")

        # Boutons export
        exp_card = Card(right); exp_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(exp_card, text="📤  Exporter le rapport",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,8))
        btns = ctk.CTkFrame(exp_card, fg_color="transparent")
        btns.pack(fill="x", padx=12, pady=(0,12))
        GBtn(btns, "📄  Exporter en TXT",
             command=self._export_txt, color=ACCENT2, height=40).pack(
             side="left", padx=4, fill="x", expand=True)
        GBtn(btns, "🖨️  Exporter en PDF",
             command=self._export_pdf, color=ACCENT3, height=40).pack(
             side="left", padx=4, fill="x", expand=True)
        GBtn(btns, "📋  Copier rapport",
             command=self._copy_report, color=CARD2, height=40).pack(
             side="left", padx=4, fill="x", expand=True)

        # Statut
        self._report_status = ctk.CTkLabel(right, text="",
            font=T_SMALL, text_color=FG2)
        self._report_status.pack(anchor="w", pady=4)

    def _get_client_fields(self):
        def _read(f):
            if isinstance(f, ctk.CTkTextbox):
                return f.get("1.0", "end").strip()
            return f.get().strip()
        return {k: _read(v) for k, v in self._fields.items()}

    def _analyze(self):
        self.app.set_status("Analyse du PC en cours...", "run")
        threading.Thread(target=self._do_analyze, daemon=True).start()

    def _do_analyze(self):
        data = {}
        try:
            # OS
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            data["os_name"]  = winreg.QueryValueEx(k, "ProductName")[0]
            data["os_build"] = winreg.QueryValueEx(k, "CurrentBuildNumber")[0]
            winreg.CloseKey(k)
        except:
            data["os_name"] = platform.system()
            data["os_build"] = "?"

        data["hostname"] = platform.node()
        data["arch"]     = platform.machine()
        data["username"] = os.environ.get("USERNAME", "?")
        data["cpu"]      = platform.processor()[:50]
        data["date"]     = datetime.now().strftime("%d/%m/%Y %H:%M")

        if HAS_PSUTIL:
            try:
                vm   = psutil.virtual_memory()
                disk = psutil.disk_usage("C:\\")
                freq = psutil.cpu_freq()
                data["ram_total"]   = f"{vm.total/1024**3:.1f} Go"
                data["ram_used"]    = f"{vm.used/1024**3:.1f} Go ({vm.percent:.0f}%)"
                data["disk_total"]  = f"{disk.total/1024**3:.1f} Go"
                data["disk_free"]   = f"{disk.free/1024**3:.1f} Go"
                data["disk_pct"]    = f"{disk.percent:.0f}%"
                data["cpu_cores"]   = f"{psutil.cpu_count(logical=False)}P / {psutil.cpu_count()}L"
                data["cpu_freq"]    = f"{freq.current:.0f} MHz" if freq else "N/A"
                data["cpu_usage"]   = f"{psutil.cpu_percent(interval=1):.1f}%"
                data["boot_time"]   = datetime.fromtimestamp(
                    psutil.boot_time()).strftime("%d/%m/%Y %H:%M")
                bat = psutil.sensors_battery()
                data["battery"]     = f"{bat.percent:.0f}%" if bat else "N/A (fixe)"
            except: pass

        if HAS_GPU:
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    data["gpu"] = f"{gpus[0].name} — {gpus[0].memoryTotal:.0f} Mo VRAM"
            except: pass

        # IP
        try:
            data["ip_local"] = socket.gethostbyname(socket.gethostname())
        except: data["ip_local"] = "N/A"

        self._report_data = data
        self.after(0, self._update_preview)
        self.after(0, lambda: self.app.set_status("Analyse terminée !", "ok"))

    def _build_report_text(self):
        f = self._get_client_fields()
        d = self._report_data
        ts = datetime.now().strftime("%d/%m/%Y  %H:%M")
        sep = "═" * 55

        lines = [
            sep,
            "   RAPPORT D'INTERVENTION — SOS INFO LUDO",
            sep,
            f"  Date rapport    : {ts}",
            f"  Technicien      : SOS INFO LUDO  |  06.59.59.05.15",
            "",
            "──── CLIENT ────────────────────────────────────────",
            f"  Nom             : {f.get('_f_name','') or '—'}",
            f"  Email           : {f.get('_f_email','') or '—'}",
            f"  Téléphone       : {f.get('_f_phone','') or '—'}",
            "",
            "──── PROBLÈME SIGNALÉ ──────────────────────────────",
            f"  {f.get('_f_problem','') or '—'}",
            "",
            "──── ACTIONS EFFECTUÉES ────────────────────────────",
            f"  {f.get('_f_action','') or '—'}",
            "",
            "──── CONFIGURATION MATÉRIELLE ──────────────────────",
            f"  Système         : {d.get('os_name','N/A')} (Build {d.get('os_build','?')})",
            f"  Architecture    : {d.get('arch','N/A')}",
            f"  Nom machine     : {d.get('hostname','N/A')}",
            f"  Utilisateur     : {d.get('username','N/A')}",
            f"  Dernier boot    : {d.get('boot_time','N/A')}",
            "",
            f"  Processeur      : {d.get('cpu','N/A')}",
            f"  Cœurs           : {d.get('cpu_cores','N/A')}",
            f"  Fréquence       : {d.get('cpu_freq','N/A')}",
            f"  Usage CPU       : {d.get('cpu_usage','N/A')}",
            "",
            f"  RAM Totale      : {d.get('ram_total','N/A')}",
            f"  RAM Utilisée    : {d.get('ram_used','N/A')}",
            "",
            f"  Disque C: Total : {d.get('disk_total','N/A')}",
            f"  Disque C: Libre : {d.get('disk_free','N/A')}",
            f"  Disque C: Utilisé: {d.get('disk_pct','N/A')}",
            "",
            f"  GPU             : {d.get('gpu','N/A')}",
            f"  Batterie        : {d.get('battery','N/A')}",
            f"  IP locale       : {d.get('ip_local','N/A')}",
            "",
        ]
        if f.get("_f_price"):
            lines += [
                "──── FACTURATION ───────────────────────────────────",
                f"  Montant         : {f.get('_f_price','')}",
                "",
            ]
        note = self._f_note.get("1.0","end").strip()
        if note:
            lines += [
                "──── NOTE ADDITIONNELLE ────────────────────────────",
                f"  {note}",
                "",
            ]
        lines += [
            sep,
            "  Merci de votre confiance !",
            "  SOS INFO LUDO  |  06.59.59.05.15",
            "  github.com/lerapeurdu62280-debug",
            sep,
        ]
        return "\n".join(lines)

    def _update_preview(self):
        txt = self._build_report_text()
        self._preview.configure(state="normal")
        self._preview.delete("1.0", "end")
        self._preview.insert("end", txt)
        self._preview.configure(state="disabled")

    def _export_txt(self):
        if not self._report_data:
            messagebox.showwarning("Rapport vide",
                "Cliquez d'abord sur 'Analyser le PC'")
            return
        import tkinter.filedialog as fd
        client = self._fields["_f_name"].get().strip() or "client"
        default = f"rapport_{client}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
        path = fd.asksaveasfilename(
            title="Enregistrer le rapport",
            defaultextension=".txt",
            initialfile=default,
            filetypes=[("Fichier texte","*.txt"),("Tous","*.*")])
        if not path: return
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self._build_report_text())
            self._report_status.configure(
                text=f"✅ Rapport sauvegardé : {os.path.basename(path)}",
                text_color=GREEN)
            os.startfile(path)
            # Sauvegarder dans l'historique
            self._save_to_history("Export TXT rapport", f"Fichier: {path}")
        except Exception as e:
            self._report_status.configure(text=f"❌ Erreur: {e}", text_color=RED)

    def _export_pdf(self):
        """Export PDF via reportlab si disponible, sinon via print vers PDF"""
        if not self._report_data:
            messagebox.showwarning("Rapport vide",
                "Cliquez d'abord sur 'Analyser le PC'")
            return
        # Essayer reportlab
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                             Spacer, HRFlowable, Table, TableStyle)
            import tkinter.filedialog as fd
            client = self._fields["_f_name"].get().strip() or "client"
            default = f"rapport_{client}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
            path = fd.asksaveasfilename(
                title="Enregistrer le rapport PDF",
                defaultextension=".pdf",
                initialfile=default,
                filetypes=[("PDF","*.pdf")])
            if not path: return
            self._build_pdf(path)
            self._report_status.configure(
                text=f"✅ PDF sauvegardé : {os.path.basename(path)}",
                text_color=GREEN)
            os.startfile(path)
            self._save_to_history("Export PDF rapport", f"Fichier: {path}")
        except ImportError:
            # Proposer d'installer reportlab
            if messagebox.askyesno("reportlab requis",
                "La génération PDF nécessite reportlab.\n\n"
                "Voulez-vous l'installer maintenant ?\n"
                "(pip install reportlab)"):
                def _install():
                    subprocess.run([sys.executable, "-m", "pip",
                                    "install", "reportlab", "-q"])
                    self.after(0, lambda: messagebox.showinfo(
                        "Installé", "reportlab installé ! Réessayez."))
                threading.Thread(target=_install, daemon=True).start()
            else:
                # Fallback TXT
                self._export_txt()

    def _build_pdf(self, path):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.lib import colors
        from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                         Spacer, HRFlowable, Table, TableStyle)

        doc = SimpleDocTemplate(path, pagesize=A4,
                                topMargin=15*mm, bottomMargin=15*mm,
                                leftMargin=20*mm, rightMargin=20*mm)
        styles = getSampleStyleSheet()
        CYAN  = colors.HexColor("#00D4FF")
        DARK  = colors.HexColor("#0A0A0F")
        GRAY  = colors.HexColor("#888888")

        title_style = ParagraphStyle("title", parent=styles["Heading1"],
            fontSize=20, textColor=DARK, spaceAfter=4)
        head_style  = ParagraphStyle("head", parent=styles["Heading2"],
            fontSize=12, textColor=colors.HexColor("#00AACC"), spaceAfter=4)
        body_style  = ParagraphStyle("body", parent=styles["Normal"],
            fontSize=10, textColor=DARK, spaceAfter=2)
        small_style = ParagraphStyle("small", parent=styles["Normal"],
            fontSize=8, textColor=GRAY, spaceAfter=2)

        f = self._get_client_fields()
        d = self._report_data
        ts = datetime.now().strftime("%d/%m/%Y  %H:%M")

        story = []
        story.append(Paragraph("RAPPORT D'INTERVENTION", title_style))
        story.append(Paragraph("SOS INFO LUDO  |  06.59.59.05.15", small_style))
        story.append(HRFlowable(width="100%", thickness=2,
                                lineCap='round', color=CYAN))
        story.append(Spacer(1, 4*mm))

        # Client
        story.append(Paragraph("INFORMATIONS CLIENT", head_style))
        client_data = [
            ["Date du rapport", ts],
            ["Nom du client",   f.get("_f_name","") or "—"],
            ["Email",           f.get("_f_email","") or "—"],
            ["Téléphone",       f.get("_f_phone","") or "—"],
        ]
        t = Table(client_data, colWidths=[60*mm, 110*mm])
        t.setStyle(TableStyle([
            ('FONTNAME',    (0,0),(-1,-1), 'Helvetica'),
            ('FONTSIZE',    (0,0),(-1,-1), 10),
            ('FONTNAME',    (0,0),(0,-1),  'Helvetica-Bold'),
            ('TEXTCOLOR',   (0,0),(0,-1),  colors.HexColor("#00AACC")),
            ('ROWBACKGROUNDS',(0,0),(-1,-1), [colors.whitesmoke, colors.white]),
            ('GRID',        (0,0),(-1,-1), 0.5, colors.lightgrey),
            ('PADDING',     (0,0),(-1,-1), 6),
        ]))
        story.append(t); story.append(Spacer(1, 4*mm))

        # Problème / Actions
        story.append(Paragraph("PROBLÈME SIGNALÉ", head_style))
        story.append(Paragraph(f.get("_f_problem","") or "—", body_style))
        story.append(Spacer(1, 3*mm))
        story.append(Paragraph("ACTIONS EFFECTUÉES", head_style))
        story.append(Paragraph(f.get("_f_action","") or "—", body_style))
        story.append(Spacer(1, 4*mm))

        # Config matérielle
        story.append(Paragraph("CONFIGURATION MATÉRIELLE", head_style))
        hw_data = [
            ["Système",      f"{d.get('os_name','N/A')} (Build {d.get('os_build','?')})"],
            ["Machine",      d.get('hostname','N/A')],
            ["Processeur",   d.get('cpu','N/A')[:55]],
            ["Cœurs",        d.get('cpu_cores','N/A')],
            ["RAM",          f"{d.get('ram_total','N/A')} (utilisé: {d.get('ram_used','N/A')})"],
            ["Disque C:",    f"Total: {d.get('disk_total','N/A')} — Libre: {d.get('disk_free','N/A')} ({d.get('disk_pct','N/A')} utilisé)"],
            ["GPU",          d.get('gpu','N/A')[:55]],
            ["Batterie",     d.get('battery','N/A')],
        ]
        t2 = Table(hw_data, colWidths=[50*mm, 120*mm])
        t2.setStyle(TableStyle([
            ('FONTNAME',    (0,0),(-1,-1), 'Helvetica'),
            ('FONTSIZE',    (0,0),(-1,-1), 9),
            ('FONTNAME',    (0,0),(0,-1),  'Helvetica-Bold'),
            ('TEXTCOLOR',   (0,0),(0,-1),  colors.HexColor("#00AACC")),
            ('ROWBACKGROUNDS',(0,0),(-1,-1),[colors.whitesmoke, colors.white]),
            ('GRID',        (0,0),(-1,-1), 0.5, colors.lightgrey),
            ('PADDING',     (0,0),(-1,-1), 5),
        ]))
        story.append(t2); story.append(Spacer(1, 4*mm))

        # Prix
        if f.get("_f_price"):
            story.append(Paragraph("FACTURATION", head_style))
            story.append(Paragraph(
                f"<b>Montant de l'intervention : {f['_f_price']}</b>", body_style))
            story.append(Spacer(1, 3*mm))

        # Note
        note = self._f_note.get("1.0","end").strip()
        if note:
            story.append(Paragraph("NOTE ADDITIONNELLE", head_style))
            story.append(Paragraph(note, body_style))
            story.append(Spacer(1, 3*mm))

        story.append(HRFlowable(width="100%", thickness=1,
                                lineCap='round', color=CYAN))
        story.append(Spacer(1, 3*mm))
        story.append(Paragraph(
            "Merci de votre confiance ! — SOS INFO LUDO | 06.59.59.05.15 | github.com/lerapeurdu62280-debug",
            small_style))
        doc.build(story)

    def _copy_report(self):
        txt = self._build_report_text()
        try:
            r = tk.Tk(); r.withdraw()
            r.clipboard_clear(); r.clipboard_append(txt); r.destroy()
            self._report_status.configure(text="✅ Rapport copié dans le presse-papiers !",
                                           text_color=GREEN)
        except Exception as e:
            self._report_status.configure(text=f"❌ {e}", text_color=RED)

    def _save_to_history(self, action, detail=""):
        HistoryManager.add(action, detail)


# ══════════════════════════════════════════════════════════════════
#  HISTORIQUE DES ACTIONS
# ══════════════════════════════════════════════════════════════════
class HistoryManager:
    """Gestionnaire d'historique persistant en JSON"""
    _file = os.path.join(os.path.expanduser("~"), "AppData", "Local",
                         "SOS_INFO_LUDO", "history.json")
    @classmethod
    def _ensure_dir(cls):
        os.makedirs(os.path.dirname(cls._file), exist_ok=True)

    @classmethod
    def add(cls, action, detail=""):
        cls._ensure_dir()
        entries = cls.load()
        entries.insert(0, {
            "date":   datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "action": action,
            "detail": detail,
            "user":   os.environ.get("USERNAME","?"),
        })
        entries = entries[:500]  # Garder 500 entrées max
        try:
            with open(cls._file, "w", encoding="utf-8") as f:
                json.dump(entries, f, ensure_ascii=False, indent=2)
        except: pass

    @classmethod
    def load(cls):
        try:
            if os.path.isfile(cls._file):
                with open(cls._file, encoding="utf-8") as f:
                    return json.load(f)
        except: pass
        return []

    @classmethod
    def clear(cls):
        try:
            if os.path.isfile(cls._file):
                os.remove(cls._file)
        except: pass


class HistoryPage(Page):
    """Page historique des actions — persistant entre les sessions"""

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SectionTitle(hdr, "Historique des actions", "📋").pack(
            side="left", fill="x", expand=True)
        GBtn(hdr, "🔄  Actualiser",
             command=self.on_show).pack(side="right", padx=4)
        GBtn(hdr, "🗑️  Effacer tout",
             command=self._clear, color=RED).pack(side="right", padx=4)
        GBtn(hdr, "📤  Exporter",
             command=self._export, color=ACCENT2).pack(side="right", padx=4)

        # Filtre
        frow = ctk.CTkFrame(self, fg_color="transparent")
        frow.pack(fill="x", padx=26, pady=4)
        ctk.CTkLabel(frow, text="🔍  Filtrer :", font=T_BODY,
                     text_color=FG2).pack(side="left", padx=6)
        self._fv = ctk.StringVar()
        self._fv.trace("w", lambda *a: self._filter())
        ctk.CTkEntry(frow, textvariable=self._fv, width=280,
                     font=T_MONO, height=38,
                     fg_color=CARD, border_color=BORDER,
                     placeholder_text="Rechercher dans l'historique..."
                     ).pack(side="left", padx=8)

        # Compteur
        self._count_lbl = ctk.CTkLabel(frow, text="",
            font=T_SMALL, text_color=FG2)
        self._count_lbl.pack(side="right", padx=12)

        # Tableau
        style_tree()
        fr = ctk.CTkFrame(self, fg_color=CARD, corner_radius=12,
                          border_width=1, border_color=BORDER)
        fr.pack(fill="both", expand=True, padx=26, pady=(4,26))

        self._tree = ttk.Treeview(fr, style="X.Treeview",
            columns=("date","action","detail","user"),
            show="headings", selectmode="browse")
        for col, w, lbl in [
            ("date",    130, "Date & Heure"),
            ("action",  220, "Action"),
            ("detail",  300, "Détail"),
            ("user",    100, "Utilisateur"),
        ]:
            self._tree.heading(col, text=lbl)
            self._tree.column(col, width=w)

        sb = ctk.CTkScrollbar(fr, command=self._tree.yview)
        sb.pack(side="right", fill="y")
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(fill="both", expand=True, padx=2, pady=2)

        self._all_entries = []
        self.on_show()

    def on_show(self):
        self._all_entries = HistoryManager.load()
        self._filter()

    def _filter(self):
        q = self._fv.get().lower()
        for i in self._tree.get_children():
            self._tree.delete(i)
        shown = 0
        for e in self._all_entries:
            if not q or q in e.get("action","").lower() or q in e.get("detail","").lower():
                self._tree.insert("", "end", values=(
                    e.get("date",""),
                    e.get("action",""),
                    e.get("detail","")[:60],
                    e.get("user",""),
                ))
                shown += 1
        total = len(self._all_entries)
        self._count_lbl.configure(
            text=f"{shown} / {total} entrée(s)")

    def _clear(self):
        if not messagebox.askyesno("Effacer",
            "Effacer tout l'historique ?\nCette action est irréversible."):
            return
        HistoryManager.clear()
        self.on_show()
        self.app.set_status("Historique effacé", "ok")

    def _export(self):
        entries = HistoryManager.load()
        if not entries:
            messagebox.showinfo("Vide", "Aucun historique à exporter")
            return
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(
            title="Exporter l'historique",
            defaultextension=".txt",
            initialfile=f"historique_{datetime.now().strftime('%Y%m%d')}.txt",
            filetypes=[("Texte","*.txt")])
        if not path: return
        with open(path, "w", encoding="utf-8") as f:
            f.write("HISTORIQUE SOS INFO LUDO\n")
            f.write("=" * 60 + "\n")
            for e in entries:
                f.write(f"[{e.get('date','')}]  {e.get('action','')}  {e.get('detail','')}\n")
        messagebox.showinfo("Exporté", f"Historique sauvegardé :\n{path}")
        os.startfile(path)


# ══════════════════════════════════════════════════════════════════
#  APPLICATION PRINCIPALE
# ══════════════════════════════════════════════════════════════════
class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.admin=is_admin(); self._pages={}; self._navbtns={}
        self._live=True; self.cur_page="dashboard"
        self._setup(); self._layout(); self._build_pages(); self._show("dashboard")
        threading.Thread(target=self._live_loop,daemon=True).start()

    def _setup(self):
        self.title("⚡ SOS INFO LUDO — Windows Optimizer v3.0  |  Édition Ultime")
        self.geometry("1440x920"); self.minsize(1100,720)
        self.configure(fg_color=BG)
        self.protocol("WM_DELETE_WINDOW",self._quit)

    def _layout(self):
        self.sb=ctk.CTkFrame(self,width=262,fg_color=NAV,corner_radius=0)
        self.sb.pack(side="left",fill="y"); self.sb.pack_propagate(False)
        self._sidebar()
        right=ctk.CTkFrame(self,fg_color=BG,corner_radius=0)
        right.pack(side="left",fill="both",expand=True)
        self._header(right)
        self.content=ctk.CTkFrame(right,fg_color=BG,corner_radius=0)
        self.content.pack(fill="both",expand=True)
        self._statusbar(right)

    def _sidebar(self):
        # Logo
        logo=ctk.CTkFrame(self.sb,fg_color=CARD,corner_radius=16,
                          border_width=1,border_color=ACCENT)
        logo.pack(fill="x",padx=16,pady=(22,10))
        ctk.CTkLabel(logo,text="⚡",font=("Segoe UI",36),text_color=ACCENT).pack(pady=(16,2))
        ctk.CTkLabel(logo,text="SOS INFO LUDO",font=T_LOGO,text_color=FG).pack()
        ctk.CTkLabel(logo,text="Optimizer v3.0  ULTIME",font=T_MICRO,text_color=ACCENT2).pack(pady=(0,12))

        bc=GREEN if self.admin else WARN
        bt=t("admin_ok") if self.admin else t("admin_no")
        ctk.CTkLabel(self.sb,text=bt,font=T_SMALL,text_color=bc).pack(pady=6)
        ctk.CTkFrame(self.sb,height=1,fg_color=BORDER).pack(fill="x",padx=18,pady=10)

        nav=[
            ("dashboard","🏠",t("nav_dash")),
            ("hardware", "🖥️",t("nav_hw")),
            ("clean",    "🧹",t("nav_clean")),
            ("perf",     "⚡",t("nav_perf")),
            ("network",  "🌐",t("nav_net")),
            ("tweaks",   "🔧",t("nav_tweak")),
            ("procs",    "📊",t("nav_proc")),
            ("startup",  "🚀",t("nav_start")),
            ("disk",     "💾",t("nav_disk")),
            ("security", "🛡️",t("nav_sec")),
            ("remote",   "📡","Accès distant"),
            ("report",   "📄","Rapport PDF"),
            ("history",  "📋","Historique"),
            ("tools",    "🛠️",t("nav_tools")),
            ("about",    "ℹ️",t("nav_about")),
        ]
        for pid,icon,lbl in nav:
            btn=ctk.CTkButton(self.sb,text=f"  {icon}  {lbl}",
                font=T_NAV,anchor="w",height=44,
                fg_color="transparent",text_color=NAV_FG,
                hover_color=NAV_ACT,corner_radius=10,
                command=lambda p=pid:self._show(p))
            btn.pack(fill="x",padx=12,pady=2)
            self._navbtns[pid]=btn

        ctk.CTkFrame(self.sb,fg_color="transparent").pack(fill="both",expand=True)
        ctk.CTkFrame(self.sb,height=1,fg_color=BORDER).pack(fill="x",padx=18,pady=8)
        ctk.CTkLabel(self.sb,text="SOS INFO LUDO  ©  2025",font=T_MICRO,text_color=FG3).pack(pady=(0,16))

    def _header(self,parent):
        hdr=ctk.CTkFrame(parent,height=64,fg_color=PANEL,corner_radius=0)
        hdr.pack(fill="x"); hdr.pack_propagate(False)

        # Ligne accent dégradée (simulée)
        ctk.CTkFrame(hdr,height=3,fg_color=ACCENT,corner_radius=0).pack(side="bottom",fill="x")

        self.hdr_title=ctk.CTkLabel(hdr,text="",font=T_TITLE,text_color=FG)
        self.hdr_title.pack(side="left",padx=28)

        # Mini stats temps réel dans le header
        stats_f=ctk.CTkFrame(hdr,fg_color="transparent")
        stats_f.pack(side="right",padx=20)
        self.hdr_clock=ctk.CTkLabel(stats_f,text="",font=T_MONO,text_color=FG2)
        self.hdr_clock.pack(anchor="e")
        self.hdr_stats=ctk.CTkLabel(stats_f,text="",font=T_MONO_S,text_color=FG3)
        self.hdr_stats.pack(anchor="e")
        self._tick()

    def _tick(self):
        self.hdr_clock.configure(text="🕐  "+datetime.now().strftime("%d/%m/%Y   %H:%M:%S"))
        self.after(1000,self._tick)

    def _statusbar(self,parent):
        sb=ctk.CTkFrame(parent,height=32,fg_color=NAV,corner_radius=0)
        sb.pack(side="bottom",fill="x"); sb.pack_propagate(False)
        self.status_lbl=ctk.CTkLabel(sb,text=f"  ✅  {t('ready')}",font=T_SMALL,text_color=FG2)
        self.status_lbl.pack(side="left",padx=12)
        ctk.CTkLabel(sb,text="SOS INFO LUDO  ©  2025  |  Windows Optimizer v3.0  ÉDITION ULTIME",
                     font=T_MICRO,text_color=FG3).pack(side="right",padx=16)
        self.mini_ram=ctk.CTkLabel(sb,text="RAM: --%",font=T_MONO_S,text_color=FG3)
        self.mini_ram.pack(side="right",padx=10)
        self.mini_cpu=ctk.CTkLabel(sb,text="CPU: --%",font=T_MONO_S,text_color=FG3)
        self.mini_cpu.pack(side="right",padx=8)

    def set_status(self,msg,kind="ok"):
        m={"ok":("✅",GREEN),"run":("⏳",WARN),"err":("❌",RED)}
        ico,col=m.get(kind,("✅",FG2))
        self.status_lbl.configure(text=f"  {ico}  {msg}",text_color=col)

    def _build_pages(self):
        for pid,Cls in [
            ("dashboard",DashPage),("hardware",HwPage),("clean",CleanPage),
            ("perf",PerfPage),("network",NetPage),("tweaks",TweaksPage),
            ("procs",ProcsPage),("startup",StartupPage),("disk",DiskPage),
            ("security",SecPage),("remote",RemotePage),
            ("report",ReportPage),("history",HistoryPage),
            ("tools",ToolsPage),("about",AboutPage),
        ]:
            try:
                frm=Cls(self.content,app=self,fg_color=BG); self._pages[pid]=frm
            except Exception as e:
                frm=ctk.CTkFrame(self.content,fg_color=BG)
                ctk.CTkLabel(frm,text=f"⚠️  Erreur page '{pid}':\n{e}",
                             font=T_BODY,text_color=RED).pack(pady=60)
                self._pages[pid]=frm

    def _show(self,pid):
        for p in self._pages.values(): p.pack_forget()
        for b in self._navbtns.values(): b.configure(fg_color="transparent",text_color=NAV_FG)
        if pid in self._pages: self._pages[pid].pack(fill="both",expand=True)
        if pid in self._navbtns: self._navbtns[pid].configure(fg_color=NAV_ACT,text_color=NAV_AFG)
        self.cur_page=pid
        titles={
            "dashboard":t("nav_dash"),"hardware":t("nav_hw"),"clean":t("nav_clean"),
            "perf":t("nav_perf"),"network":t("nav_net"),"tweaks":t("nav_tweak"),
            "procs":t("nav_proc"),"startup":t("nav_start"),"disk":t("nav_disk"),
            "security":t("nav_sec"),"remote":"📡  Accès à Distance",
            "report":"📄  Rapport PDF du PC",
            "history":"📋  Historique des actions",
            "tools":t("nav_tools"),"about":t("nav_about"),
        }
        self.hdr_title.configure(text=titles.get(pid,pid))
        try:
            if hasattr(self._pages.get(pid),"on_show"): self._pages[pid].on_show()
        except: pass

    def _live_loop(self):
        while self._live:
            try:
                if HAS_PSUTIL:
                    cpu=psutil.cpu_percent(interval=1)
                    ram=psutil.virtual_memory().percent
                    def col(v): return GREEN if v<50 else WARN if v<80 else RED
                    self.after(0,lambda c=cpu,r=ram:(
                        self.mini_cpu.configure(text=f"CPU: {c:.0f}%",text_color=col(c)),
                        self.mini_ram.configure(text=f"RAM: {r:.0f}%",text_color=col(r)),
                        self.hdr_stats.configure(text=f"CPU {c:.0f}%  RAM {r:.0f}%  |  {platform.node()}")))
                    if self.cur_page=="dashboard" and "dashboard" in self._pages:
                        try: self.after(0,lambda c=cpu,r=ram:self._pages["dashboard"].live_update(c,r))
                        except: pass
                else: time.sleep(2)
            except: time.sleep(2)

    def _quit(self):
        self._live=False; self.destroy()

# ══════════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════
if __name__=="__main__":
    # 1. Splash screen de sélection de langue
    splash=SplashLang()
    splash.mainloop()

    chosen_lang=splash.chosen
    if chosen_lang is None:
        sys.exit(0)   # Fermé sans choisir

    # 2. Appliquer la langue choisie
    LANG=chosen_lang

    # 3. Demander les droits admin si besoin
    if not is_admin():
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None,"runas",sys.executable,
                " ".join([f'"{a}"' for a in sys.argv]),None,1)
            sys.exit(0)
        except: pass

    # 4. Lancer l'application principale
    app=App()
    app.mainloop()
