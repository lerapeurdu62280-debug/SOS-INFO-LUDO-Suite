"""
╔══════════════════════════════════════════════════════════════════════╗
║  SOS INFO LUDO — TECHNICIEN v1.0                                    ║
║  Boîte à outils professionnelle pour techniciens informatique       ║
║  Inspiré MediCat — Version moderne Python                           ║
║  Fichier unique — Windows 10/11 — Droits Admin requis               ║
╚══════════════════════════════════════════════════════════════════════╝
"""
import sys, os, ctypes, threading, time, subprocess, socket, shutil
import tempfile, platform, winreg, math, json, hashlib
import tkinter as tk
import tkinter.ttk as ttk
import tkinter.filedialog as filedialog
from tkinter import messagebox
from datetime import datetime
import urllib.request

import customtkinter as ctk

try:    import psutil;  HAS_PSUTIL = True
except: HAS_PSUTIL = False
try:    import GPUtil;  HAS_GPU = True
except: HAS_GPU = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ══════════════════════════════════════════════════════════════════
#  PALETTE — THÈME "WORKSHOP" TECHNICIEN
# ══════════════════════════════════════════════════════════════════
BG      = "#06080A"
PANEL   = "#09100E"
CARD    = "#0C1410"
CARD2   = "#101A14"
HOVER   = "#162018"
ACCENT  = "#00FFB2"   # Vert néon technicien
ACCENT2 = "#FF6B00"   # Orange outil
ACCENT3 = "#00AAFF"   # Bleu info
RED     = "#FF2244"
WARN    = "#FFB800"
GOLD    = "#FFD700"
FG      = "#E8F8F0"
FG2     = "#88AA99"
FG3     = "#2A4A38"
BORDER  = "#1A2E22"
NAV     = "#040A06"
NAV_ACT = "#0A2018"
NAV_FG  = "#446655"
NAV_AFG = "#00FFB2"

# POLICES
T_TITLE  = ("Segoe UI", 22, "bold")
T_HEAD   = ("Segoe UI", 16, "bold")
T_SUB    = ("Segoe UI", 13, "bold")
T_BODY   = ("Segoe UI", 12)
T_SMALL  = ("Segoe UI", 11)
T_MICRO  = ("Segoe UI", 10)
T_NAV    = ("Segoe UI", 12, "bold")
T_LOGO   = ("Segoe UI", 14, "bold")
T_METRIC = ("Segoe UI", 28, "bold")
T_MONO   = ("Consolas", 11)
T_MONO_S = ("Consolas", 10)
T_BIG    = ("Segoe UI", 18, "bold")

def is_admin():
    try:    return ctypes.windll.shell32.IsUserAnAdmin()
    except: return False

def run_cmd(args, timeout=30, encoding="cp850"):
    try:
        r = subprocess.run(args, capture_output=True, text=True,
                           timeout=timeout, encoding=encoding)
        return (r.stdout + r.stderr).strip()
    except Exception as e: return f"Erreur: {e}"

def reg_set(path, name, val, typ=winreg.REG_DWORD, hive=winreg.HKEY_LOCAL_MACHINE):
    try:
        k = winreg.CreateKey(hive, path)
        winreg.SetValueEx(k, name, 0, typ, val)
        winreg.CloseKey(k); return True
    except: return False

# ══════════════════════════════════════════════════════════════════
#  WIDGETS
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
        kw.setdefault("text_color", BG if color in (ACCENT,) else FG)
        kw.setdefault("font", T_SUB)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("height", 42)
        super().__init__(p, text=text, **kw)

class DBtn(ctk.CTkButton):
    def __init__(self, p, text="", **kw):
        kw.setdefault("fg_color", RED)
        kw.setdefault("hover_color", "#AA0022")
        kw.setdefault("text_color", FG)
        kw.setdefault("font", T_SUB)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("height", 42)
        super().__init__(p, text=text, **kw)

class SecTitle(ctk.CTkFrame):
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
        kw.setdefault("fg_color", "#020804")
        kw.setdefault("text_color", ACCENT)
        kw.setdefault("font", T_MONO)
        kw.setdefault("corner_radius", 10)
        kw.setdefault("border_width", 1)
        kw.setdefault("border_color", BORDER)
        super().__init__(p, **kw)
        self.configure(state="disabled")

    def write(self, txt, color=None):
        self.configure(state="normal")
        ts = datetime.now().strftime("%H:%M:%S")
        self.insert("end", f"[{ts}]  {txt}\n")
        self.see("end")
        self.configure(state="disabled")

    def clear(self):
        self.configure(state="normal")
        self.delete("1.0", "end")
        self.configure(state="disabled")

    def write_sep(self):
        self.write("─" * 55)

class CircleGauge(tk.Canvas):
    def __init__(self, p, label="", color=ACCENT, size=120, thickness=12, **kw):
        kw.setdefault("bg", BG)
        kw.setdefault("highlightthickness", 0)
        super().__init__(p, width=size, height=size+28, **kw)
        self.color = color; self.size = size
        self.thick = thickness; self.label = label
        self._pct = 0; self._target = 0; self._val = "--"
        self._draw()

    def _draw(self):
        self.delete("all")
        s = self.size; m = 10
        self.create_arc(m,m,s-m,s-m, start=0, extent=360,
                        outline=BORDER, width=self.thick, style="arc")
        if self._pct > 0:
            extent = (self._pct / 100) * 270
            self.create_arc(m,m,s-m,s-m, start=135, extent=-extent,
                            outline=self.color, width=self.thick, style="arc")
            angle_rad = math.radians(135 - extent)
            cx = cy = s/2
            r = (s-2*m)/2
            px = cx + r * math.cos(angle_rad)
            py = cy - r * math.sin(angle_rad)
            dot = self.thick//2 + 2
            self.create_oval(px-dot,py-dot,px+dot,py+dot,
                             fill=self.color, outline="white", width=1)
        self.create_text(s//2, s//2-8, text=self._val,
                         font=("Segoe UI",15,"bold"), fill=self.color)
        self.create_text(s//2, s//2+12, text=self.label,
                         font=("Segoe UI",9), fill=FG2)
        self.create_text(s//2, s+14, text=self.label,
                         font=("Segoe UI",10,"bold"), fill=FG)

    def set_value(self, pct, val_str=""):
        self._target = max(0, min(100, pct))
        self._val = val_str or f"{pct:.0f}%"
        self._anim()

    def _anim(self):
        diff = self._target - self._pct
        if abs(diff) > 0.5:
            self._pct += diff * 0.2
            self._draw()
            try: self.after(16, self._anim)
            except: pass
        else:
            self._pct = self._target; self._draw()

def style_tree():
    s = ttk.Style()
    try: s.theme_use("default")
    except: pass
    s.configure("T.Treeview", background=CARD, foreground=FG,
                fieldbackground=CARD, rowheight=26, font=T_MONO_S)
    s.configure("T.Treeview.Heading", background=NAV,
                foreground=ACCENT, font=T_SMALL)
    s.map("T.Treeview", background=[("selected", NAV_ACT)])

class Page(ctk.CTkScrollableFrame):
    def __init__(self, p, app, **kw):
        kw.setdefault("fg_color", BG)
        kw.setdefault("scrollbar_fg_color", NAV)
        kw.setdefault("scrollbar_button_color", BORDER)
        super().__init__(p, **kw)
        self.app = app
    def on_show(self): pass

# ══════════════════════════════════════════════════════════════════
#  SPLASH — DÉMARRAGE TECHNICIEN
# ══════════════════════════════════════════════════════════════════
class SplashTech(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.confirmed = False
        self._step = 0
        self._build()
        self._animate()

    def _build(self):
        self.title("")
        w, h = 620, 440
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
        self.resizable(False, False)
        self.configure(fg_color=BG)
        self.overrideredirect(True)

        # Canvas fond
        self.cv = tk.Canvas(self, width=w, height=h, bg=BG, highlightthickness=0)
        self.cv.place(x=0, y=0)
        # Grille
        for x in range(0, 621, 30):
            for y in range(0, 441, 30):
                self.cv.create_oval(x-1,y-1,x+1,y+1, fill=FG3, outline="")
        # Cercles déco
        for r_, col_ in [(240,ACCENT2),(180,ACCENT),(120,ACCENT3)]:
            self.cv.create_oval(310-r_,220-r_,310+r_,220+r_,
                                outline=col_, width=1, fill="")

        # Logo
        self.logo = ctk.CTkLabel(self, text="🔧",
            font=("Segoe UI",70), text_color=ACCENT2)
        self.logo.place(relx=0.5, rely=0.20, anchor="center")

        ctk.CTkLabel(self, text="SOS INFO LUDO",
            font=("Segoe UI",32,"bold"), text_color=FG
        ).place(relx=0.5, rely=0.36, anchor="center")

        ctk.CTkLabel(self, text="TECHNICIEN  v1.0",
            font=("Segoe UI",14,"bold"), text_color=ACCENT
        ).place(relx=0.5, rely=0.45, anchor="center")

        # Séparateur
        tk.Canvas(self, width=300, height=2, bg=ACCENT2,
                  highlightthickness=0).place(relx=0.5, rely=0.52, anchor="center")

        ctk.CTkLabel(self,
            text="⚠️  Outil professionnel réservé aux techniciens\n"
                 "Certaines opérations sont irréversibles",
            font=("Segoe UI",11), text_color=WARN, justify="center"
        ).place(relx=0.5, rely=0.61, anchor="center")

        GBtn(self, "🔧  Accéder à l'espace technicien",
             color=ACCENT2,
             font=("Segoe UI",13,"bold"),
             width=280, height=52, corner_radius=14,
             command=self._enter
        ).place(relx=0.5, rely=0.76, anchor="center")

        ctk.CTkButton(self, text="✕", width=30, height=30,
            fg_color="transparent", hover_color=RED,
            text_color=FG3, font=("Segoe UI",14),
            command=self.destroy
        ).place(x=580, y=10)

        ctk.CTkLabel(self, text="© 2025 SOS INFO LUDO  |  06.59.59.05.15",
            font=("Segoe UI",9), text_color=FG3
        ).place(relx=0.5, rely=0.94, anchor="center")

        self.cv.bind("<ButtonPress-1>", lambda e: setattr(self,'_dx',e.x) or setattr(self,'_dy',e.y))
        self.cv.bind("<B1-Motion>", lambda e: self.geometry(
            f"+{self.winfo_x()+e.x-self._dx}+{self.winfo_y()+e.y-self._dy}"))

    def _animate(self):
        self._step += 0.1
        try:
            self.logo.configure(font=("Segoe UI", int(70+math.sin(self._step)*6)))
            self.after(50, self._animate)
        except: pass

    def _enter(self):
        self.confirmed = True
        self.destroy()

# ══════════════════════════════════════════════════════════════════
#  PAGE 1 : CLÉ USB BOOTABLE
# ══════════════════════════════════════════════════════════════════
class USBPage(Page):
    """Création de clé USB bootable — détection auto des clés USB, ISO, Rufus"""

    # ISOs populaires avec liens officiels
    ISO_CATALOG = [
        {"name": "Windows 11 (23H2)",     "size": "5.4 Go",  "type": "win",
         "url": "https://www.microsoft.com/fr-fr/software-download/windows11",
         "note": "Téléchargement via site Microsoft officiel"},
        {"name": "Windows 10 (22H2)",     "size": "4.7 Go",  "type": "win",
         "url": "https://www.microsoft.com/fr-fr/software-download/windows10",
         "note": "Téléchargement via site Microsoft officiel"},
        {"name": "Hiren's Boot CD PE",    "size": "2.8 Go",  "type": "rescue",
         "url": "https://www.hirensbootcd.org/download/",
         "note": "Outil de rescue — recommandé techniciens"},
        {"name": "Ubuntu 22.04 LTS",      "size": "1.4 Go",  "type": "linux",
         "url": "https://releases.ubuntu.com/22.04/ubuntu-22.04.3-desktop-amd64.iso",
         "note": "Linux stable — diagnostic & récupération"},
        {"name": "GParted Live",          "size": "650 Mo",  "type": "tool",
         "url": "https://gparted.org/download.php",
         "note": "Gestionnaire de partitions avancé"},
        {"name": "Clonezilla Live",       "size": "350 Mo",  "type": "tool",
         "url": "https://clonezilla.org/downloads.php",
         "note": "Clonage et sauvegarde de disques"},
        {"name": "Memtest86+",            "size": "10 Mo",   "type": "diag",
         "url": "https://www.memtest.org/download/v7.00/mt86plus_7.00_64.grub.iso.zip",
         "note": "Test mémoire RAM — outil incontournable"},
        {"name": "SystemRescue",          "size": "900 Mo",  "type": "rescue",
         "url": "https://www.system-rescue.org/Download/",
         "note": "Rescue Linux complet — réparation avancée"},
    ]

    RUFUS_URL = "https://github.com/pbatard/rufus/releases/download/v4.4/rufus-4.4.exe"
    RUFUS_EXE = "rufus-4.4.exe"

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._selected_iso = None
        self._usb_drives = []
        self._dl_running = False
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Création Clé USB Bootable", "💿", color=ACCENT2).pack(side="left", fill="x", expand=True)
        GBtn(hdr, "🔄  Actualiser clés USB", command=self._scan_usb,
             color=CARD2).pack(side="right", padx=4)

        cols = ctk.CTkFrame(self, fg_color="transparent")
        cols.pack(fill="x", padx=26, pady=6)
        cols.columnconfigure(0, weight=1); cols.columnconfigure(1, weight=1)

        # ── Colonne gauche : sélection ISO ────────────────────────
        left = Card(cols); left.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(left, text="📀  Sélectionnez une ISO",
                     font=T_SUB, text_color=ACCENT2).pack(anchor="w", padx=16, pady=(14,8))

        # Onglets type d'ISO
        self.iso_tabs = ctk.CTkTabview(left, fg_color=CARD2,
            segmented_button_fg_color=NAV,
            segmented_button_selected_color=ACCENT2,
            segmented_button_unselected_color=NAV,
            text_color=FG2, border_width=1,
            border_color=BORDER, corner_radius=10, height=260)
        self.iso_tabs.pack(fill="x", padx=10, pady=(0,10))

        for tab_name in ["💿 Catalogue", "📁 Fichier local"]:
            self.iso_tabs.add(tab_name)

        # Catalogue
        cat_tab = self.iso_tabs.tab("💿 Catalogue")
        colors_map = {"win":ACCENT3,"rescue":ACCENT2,"linux":ACCENT,"tool":WARN,"diag":RED}
        for iso in self.ISO_CATALOG:
            col = colors_map.get(iso["type"], ACCENT)
            f = ctk.CTkFrame(cat_tab, fg_color=HOVER, corner_radius=8)
            f.pack(fill="x", padx=6, pady=2)
            left_f = ctk.CTkFrame(f, fg_color="transparent")
            left_f.pack(side="left", fill="both", expand=True, padx=10, pady=6)
            ctk.CTkLabel(left_f, text=iso["name"], font=T_SUB,
                         text_color=FG, anchor="w").pack(anchor="w")
            ctk.CTkLabel(left_f, text=f"  {iso['size']}  —  {iso['note']}",
                         font=T_MICRO, text_color=FG2, anchor="w").pack(anchor="w")
            GBtn(f, "📥", color=col, width=38, height=32,
                 command=lambda i=iso: self._open_iso_url(i)
                 ).pack(side="right", padx=8)
            GBtn(f, "✅", color=col, width=38, height=32,
                 command=lambda i=iso: self._select_catalog_iso(i)
                 ).pack(side="right", padx=2)

        # Fichier local
        loc_tab = self.iso_tabs.tab("📁 Fichier local")
        ctk.CTkLabel(loc_tab, text="Sélectionnez une ISO sur votre disque",
                     font=T_BODY, text_color=FG2).pack(pady=20)
        GBtn(loc_tab, "📂  Parcourir...", command=self._browse_iso,
             width=240, height=46).pack()
        self._local_lbl = ctk.CTkLabel(loc_tab, text="Aucun fichier sélectionné",
                                        font=T_SMALL, text_color=FG3)
        self._local_lbl.pack(pady=10)

        # ── Colonne droite : clé USB + actions ───────────────────
        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, padx=6, sticky="nsew")

        usb_card = Card(right); usb_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(usb_card, text="🔌  Clés USB détectées",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,8))
        self._usb_frame = ctk.CTkFrame(usb_card, fg_color="transparent")
        self._usb_frame.pack(fill="x", padx=10, pady=(0,12))
        self._usb_var = ctk.StringVar()

        # Sélection ISO actuelle
        sel_card = Card(right); sel_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(sel_card, text="✅  ISO sélectionnée",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,6))
        self._sel_lbl = ctk.CTkLabel(sel_card, text="— Aucune —",
            font=T_BODY, text_color=FG2)
        self._sel_lbl.pack(anchor="w", padx=16, pady=(0,12))

        # Rufus
        rufus_card = Card(right); rufus_card.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(rufus_card, text="🛠️  Outil de gravure — Rufus",
                     font=T_SUB, text_color=ACCENT2).pack(anchor="w", padx=16, pady=(14,6))
        ctk.CTkLabel(rufus_card,
            text="Rufus est l'outil de référence pour créer des clés USB bootables.\n"
                 "Détecte automatiquement la clé et l'ISO sélectionnées.",
            font=T_SMALL, text_color=FG2, justify="left").pack(anchor="w", padx=16, pady=(0,8))

        self._rufus_prog = ctk.CTkProgressBar(rufus_card, height=8,
                                               fg_color=BORDER, progress_color=ACCENT2)
        self._rufus_lbl = ctk.CTkLabel(rufus_card, text="", font=T_MICRO, text_color=FG2)

        btns = ctk.CTkFrame(rufus_card, fg_color="transparent")
        btns.pack(fill="x", padx=10, pady=(0,12))
        GBtn(btns, "🚀  Lancer Rufus", color=ACCENT2,
             command=self._launch_rufus, width=180).pack(side="left", padx=4)
        GBtn(btns, "⬇️  Télécharger Rufus", color=CARD2,
             command=self._download_rufus, width=180).pack(side="left", padx=4)

        # Terminal
        self._con = Terminal(self, height=200)
        self._con.pack(fill="x", padx=26, pady=(8,26))
        self._con.write("💿 Prêt — Sélectionnez une ISO et une clé USB")

        self._scan_usb()

    def _scan_usb(self):
        self._usb_drives = []
        for w in self._usb_frame.winfo_children(): w.destroy()
        if HAS_PSUTIL:
            try:
                for disk in psutil.disk_partitions():
                    if 'removable' in disk.opts.lower() or (
                        os.name == 'nt' and len(disk.device) == 3 and
                        disk.device[0] not in ('C','D') and disk.fstype):
                        try:
                            u = psutil.disk_usage(disk.mountpoint)
                            label = f"  {disk.device}  [{disk.fstype}]  {u.total/1024**3:.1f} Go"
                            self._usb_drives.append(disk.device)
                            ctk.CTkRadioButton(
                                self._usb_frame, text=label,
                                value=disk.device, variable=self._usb_var,
                                font=T_BODY, text_color=FG,
                                fg_color=ACCENT, hover_color=ACCENT2
                            ).pack(anchor="w", padx=10, pady=4)
                        except: pass
            except: pass
        if not self._usb_drives:
            ctk.CTkLabel(self._usb_frame,
                text="⚠️  Aucune clé USB détectée\nInsérez une clé USB et cliquez sur Actualiser",
                font=T_BODY, text_color=WARN, justify="left").pack(padx=10, pady=8)
        self._con.write(f"🔌 {len(self._usb_drives)} clé(s) USB détectée(s)")

    def _browse_iso(self):
        path = filedialog.askopenfilename(
            title="Sélectionnez une image ISO",
            filetypes=[("Fichiers ISO","*.iso *.img"),("Tous","*.*")])
        if path:
            self._selected_iso = path
            self._local_lbl.configure(text=os.path.basename(path), text_color=ACCENT)
            self._sel_lbl.configure(text=os.path.basename(path), text_color=ACCENT)
            self._con.write(f"✅ ISO sélectionnée : {os.path.basename(path)}")

    def _select_catalog_iso(self, iso):
        self._selected_iso = iso["name"]
        self._sel_lbl.configure(text=f"{iso['name']}  ({iso['size']})", text_color=ACCENT)
        self._con.write(f"✅ ISO sélectionnée : {iso['name']}")
        messagebox.showinfo("ISO sélectionnée",
            f"{iso['name']}\n\nPour télécharger cette ISO, cliquez sur 📥\n{iso['note']}")

    def _open_iso_url(self, iso):
        os.startfile(iso["url"])
        self._con.write(f"🌐 Ouverture : {iso['url']}")

    def _find_rufus(self):
        paths = [
            os.path.join(tempfile.gettempdir(), self.RUFUS_EXE),
            os.path.join(os.path.expanduser("~"), "Downloads", self.RUFUS_EXE),
            os.path.join(os.path.expanduser("~"), "Downloads", "rufus.exe"),
            "C:\\Program Files\\Rufus\\rufus.exe",
        ]
        for p in paths:
            if os.path.isfile(p): return p
        return None

    def _launch_rufus(self):
        threading.Thread(target=self._do_launch_rufus, daemon=True).start()

    def _do_launch_rufus(self):
        self._con.write("🔍 Recherche de Rufus...")
        exe = self._find_rufus()
        if exe:
            self._con.write(f"▶  Lancement : {exe}")
            try:
                # Passer l'ISO et la clé USB si sélectionnées
                args = [exe]
                if self._selected_iso and os.path.isfile(self._selected_iso):
                    args += [f"--iso={self._selected_iso}"]
                usb = self._usb_var.get()
                if usb:
                    usb_letter = usb.replace(':\\', '')
                    args += [f"--drive={usb_letter}"]
                subprocess.Popen(args)
                self._con.write("✅ Rufus lancé !")
            except Exception as e:
                self._con.write(f"❌ Erreur: {e}")
        else:
            self._con.write("⚠️  Rufus non trouvé — téléchargement en cours...")
            self._download_rufus_run()

    def _download_rufus(self):
        threading.Thread(target=self._download_rufus_run, daemon=True).start()

    def _download_rufus_run(self, launch=False):
        if self._dl_running: return
        self._dl_running = True
        dest = os.path.join(tempfile.gettempdir(), self.RUFUS_EXE)
        self.after(0, lambda: (
            self._rufus_prog.pack(fill="x", padx=10, pady=2),
            self._rufus_lbl.pack(anchor="w", padx=10),
            self._rufus_prog.set(0)))
        try:
            self._con.write(f"⬇️  Téléchargement de Rufus v4.4...")
            def on_dl(b, bs, tot):
                if tot > 0:
                    pct = min(1.0, b*bs/tot)
                    self.after(0, lambda p=pct: (
                        self._rufus_prog.set(p),
                        self._rufus_lbl.configure(text=f"⬇️  Rufus  {p*100:.0f}%")))
            urllib.request.urlretrieve(self.RUFUS_URL, dest, reporthook=on_dl)
            self.after(0, lambda: (
                self._rufus_prog.set(1),
                self._rufus_lbl.configure(text="✅  Rufus téléchargé !", text_color=ACCENT)))
            self._con.write(f"✅ Rufus téléchargé : {dest}")
            if launch:
                time.sleep(0.5)
                subprocess.Popen([dest])
            else:
                subprocess.Popen(["explorer", "/select,", dest])
            time.sleep(2)
            self.after(0, lambda: (
                self._rufus_prog.pack_forget(),
                self._rufus_lbl.pack_forget()))
        except Exception as e:
            self._con.write(f"❌ Erreur téléchargement Rufus: {e}")
        finally:
            self._dl_running = False

# ══════════════════════════════════════════════════════════════════
#  PAGE 2 : DIAGNOSTIC & RÉPARATION WINDOWS
# ══════════════════════════════════════════════════════════════════
class DiagPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._running = False
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Diagnostic & Réparation Windows", "🔍", color=ACCENT3).pack(side="left")

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV,
            segmented_button_selected_color=ACCENT3,
            segmented_button_unselected_color=NAV,
            text_color=FG2, border_width=1,
            border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))
        for t in ["🔍 Diagnostic rapide","🛠️ Réparation Windows",
                  "💾 Santé des disques","🧠 Mémoire RAM","🔑 Informations système"]:
            self.tabs.add(t)

        self._tab_diag()
        self._tab_repair()
        self._tab_disk_health()
        self._tab_ram()
        self._tab_sysinfo()

    def _terminal(self, parent, h=300):
        t = Terminal(parent, height=h)
        t.pack(fill="both", expand=True, padx=12, pady=12)
        return t

    def _btn_row(self, parent):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.pack(fill="x", padx=12, pady=8)
        return f

    # ── Diagnostic rapide ─────────────────────────────────────────
    def _tab_diag(self):
        tab = self.tabs.tab("🔍 Diagnostic rapide")
        ctk.CTkLabel(tab, text="Lance une série de diagnostics automatiques",
                     font=T_BODY, text_color=FG2).pack(anchor="w", padx=12, pady=(10,4))

        # Jauges résultats
        gauge_row = ctk.CTkFrame(tab, fg_color=CARD, corner_radius=12,
                                 border_width=1, border_color=BORDER)
        gauge_row.pack(fill="x", padx=12, pady=8)
        self._diag_gauges = {}
        gauge_row_inner = ctk.CTkFrame(gauge_row, fg_color="transparent")
        gauge_row_inner.pack(fill="x", padx=10, pady=14)
        for i,(k,lbl,col) in enumerate([
            ("cpu","CPU",ACCENT), ("ram","RAM",ACCENT2),
            ("disk","Disque",ACCENT3), ("health","Santé",ACCENT)
        ]):
            g = CircleGauge(gauge_row_inner, label=lbl, color=col, size=110, thickness=11)
            g.grid(row=0, column=i, padx=14, pady=8)
            gauge_row_inner.columnconfigure(i, weight=1)
            self._diag_gauges[k] = g

        bf = self._btn_row(tab)
        GBtn(bf, "⚡  Diagnostic complet", command=self._full_diag,
             width=220, color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "📋  Rapport système",   command=self._sys_report,
             width=180, color=CARD2).pack(side="left", padx=4)

        self._diag_con = self._terminal(tab, h=240)

    def _full_diag(self):
        if self._running: return
        self._running = True
        self._diag_con.clear()
        self._diag_con.write("🔍 Démarrage du diagnostic complet...")
        threading.Thread(target=self._do_full_diag, daemon=True).start()

    def _do_full_diag(self):
        results = {}
        # CPU
        self._diag_con.write("\n── PROCESSEUR ──")
        if HAS_PSUTIL:
            cpu = psutil.cpu_percent(interval=2)
            freq = psutil.cpu_freq()
            self._diag_con.write(f"  Usage      : {cpu:.1f}%")
            if freq: self._diag_con.write(f"  Fréquence  : {freq.current:.0f} / {freq.max:.0f} MHz")
            self._diag_con.write(f"  Cœurs      : {psutil.cpu_count(logical=False)}P / {psutil.cpu_count()}L")
            score_cpu = max(0, 100-cpu)
            self.after(0, lambda: self._diag_gauges["cpu"].set_value(score_cpu, f"{score_cpu:.0f}"))
            status = "✅ OK" if cpu < 80 else "⚠️ CHARGE ÉLEVÉE"
            self._diag_con.write(f"  Statut     : {status}")
            results["cpu"] = cpu

        # RAM
        self._diag_con.write("\n── MÉMOIRE RAM ──")
        if HAS_PSUTIL:
            vm = psutil.virtual_memory()
            def f(b): return f"{b/1024**3:.2f} Go"
            self._diag_con.write(f"  Total      : {f(vm.total)}")
            self._diag_con.write(f"  Utilisée   : {f(vm.used)} ({vm.percent:.1f}%)")
            self._diag_con.write(f"  Disponible : {f(vm.available)}")
            score_ram = max(0, 100-vm.percent)
            self.after(0, lambda: self._diag_gauges["ram"].set_value(score_ram, f"{score_ram:.0f}"))
            status = "✅ OK" if vm.percent < 80 else "⚠️ MÉMOIRE SATURÉE"
            self._diag_con.write(f"  Statut     : {status}")
            results["ram"] = vm.percent

        # Disque
        self._diag_con.write("\n── DISQUES ──")
        disk_health = 100
        if HAS_PSUTIL:
            for part in psutil.disk_partitions():
                try:
                    u = psutil.disk_usage(part.mountpoint)
                    status = "✅ OK" if u.percent < 85 else "⚠️ PRESQUE PLEIN"
                    self._diag_con.write(f"  {part.device:<6} {u.percent:.0f}% utilisé  [{status}]")
                    if u.percent > 85: disk_health -= 20
                except: pass
        self.after(0, lambda: self._diag_gauges["disk"].set_value(disk_health, f"{disk_health:.0f}"))

        # Santé globale
        if HAS_PSUTIL:
            global_score = int((max(0,100-results.get("cpu",50)) +
                                max(0,100-results.get("ram",50)) + disk_health) / 3)
            self.after(0, lambda: self._diag_gauges["health"].set_value(global_score, f"{global_score:.0f}"))

        # Réseau
        self._diag_con.write("\n── RÉSEAU ──")
        try:
            socket.setdefaulttimeout(3)
            socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect(("8.8.8.8", 53))
            self._diag_con.write("  Internet   : ✅ Connecté")
        except: self._diag_con.write("  Internet   : ❌ Non connecté")

        self._diag_con.write_sep()
        self._diag_con.write("✅ Diagnostic terminé !")
        self._running = False

    def _sys_report(self):
        threading.Thread(target=lambda: self._diag_con.write(
            run_cmd(["systeminfo"], timeout=30)[:2000]), daemon=True).start()

    # ── Réparation Windows ────────────────────────────────────────
    def _tab_repair(self):
        tab = self.tabs.tab("🛠️ Réparation Windows")
        c = Terminal(tab, height=220)
        c.pack(fill="x", padx=12, pady=(8,0))

        repairs = [
            ("🔧 SFC /scannow",           "Répare les fichiers système corrompus",
             ["sfc","/scannow"], 300),
            ("🔧 DISM RestoreHealth",      "Répare l'image Windows via WU",
             ["DISM","/Online","/Cleanup-Image","/RestoreHealth"], 900),
            ("🔧 DISM ScanHealth",         "Vérifie l'intégrité de l'image Windows",
             ["DISM","/Online","/Cleanup-Image","/ScanHealth"], 300),
            ("🌐 Netsh winsock reset",     "Réinitialise la pile réseau Winsock",
             ["netsh","winsock","reset"], 15),
            ("🌐 Netsh int ip reset",      "Réinitialise la pile TCP/IP",
             ["netsh","int","ip","reset"], 15),
            ("💾 CHKDSK C: /f /r",        "Vérifie et répare le disque C:",
             ["chkdsk","C:","/f","/r"], 60),
            ("🔄 Réinit. Windows Update",  "Réinitialise les services Windows Update",
             None, 0),
            ("🔑 Réinit. stratégies groupe","Reset des GPO locales",
             ["secedit","/configure","/cfg",
              "%windir%\\inf\\defltbase.inf","/db","defltbase.sdb","/verbose"], 30),
        ]

        grid = ctk.CTkFrame(tab, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=8)
        grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1)

        for i,(lbl,desc,cmd,timeout) in enumerate(repairs):
            f = ctk.CTkFrame(grid, fg_color=HOVER, corner_radius=10)
            f.grid(row=i//2, column=i%2, padx=4, pady=4, sticky="ew")
            lf = ctk.CTkFrame(f, fg_color="transparent")
            lf.pack(side="left", fill="both", expand=True, padx=10, pady=8)
            ctk.CTkLabel(lf, text=lbl, font=T_SUB, text_color=FG).pack(anchor="w")
            ctk.CTkLabel(lf, text=desc, font=T_MICRO, text_color=FG2).pack(anchor="w")
            def make_cmd(c_=cmd, t_=timeout, l_=lbl, con_=c):
                def _fn():
                    if c_ is None:
                        self._reset_wu(con_)
                    else:
                        con_.write(f"▶ {l_}")
                        threading.Thread(target=lambda:
                            con_.write(run_cmd(c_, timeout=t_)[-400:]),
                            daemon=True).start()
                return _fn
            GBtn(f, "▶", color=ACCENT3, width=42, height=34,
                 command=make_cmd()).pack(side="right", padx=8)

    def _reset_wu(self, con):
        con.write("▶ Réinitialisation Windows Update...")
        def _do():
            cmds = [
                ["net","stop","wuauserv"],["net","stop","cryptSvc"],
                ["net","stop","bits"],["net","stop","msiserver"],
                ["rd","/s","/q","C:\\Windows\\SoftwareDistribution"],
                ["net","start","wuauserv"],["net","start","cryptSvc"],
                ["net","start","bits"],["net","start","msiserver"],
            ]
            for cmd in cmds:
                subprocess.run(cmd, capture_output=True)
                time.sleep(0.3)
            con.write("✅ Windows Update réinitialisé !")
        threading.Thread(target=_do, daemon=True).start()

    # ── Santé des disques ─────────────────────────────────────────
    def _tab_disk_health(self):
        tab = self.tabs.tab("💾 Santé des disques")
        bf = ctk.CTkFrame(tab, fg_color="transparent")
        bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "🔍  Analyser S.M.A.R.T.",
             command=self._smart_scan, color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "📊  WMI DiskDrive info",
             command=self._wmi_disk, color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🔧  Gestionnaire disques",
             command=lambda: subprocess.Popen(["diskmgmt.msc"]),
             color=CARD2).pack(side="left", padx=4)
        self._disk_con = Terminal(tab, height=400)
        self._disk_con.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _smart_scan(self):
        self._disk_con.clear()
        self._disk_con.write("🔍 Analyse S.M.A.R.T. via WMI...")
        threading.Thread(target=self._do_smart, daemon=True).start()

    def _do_smart(self):
        # Via wmic
        out = run_cmd(["wmic","diskdrive","get",
                       "Model,MediaType,Status,Size,InterfaceType,Partitions"],
                      timeout=15)
        self._disk_con.write(out[:1500] if out else "Impossible de lire les infos disque")
        if HAS_PSUTIL:
            self._disk_con.write_sep()
            self._disk_con.write("I/O STATISTIQUES:")
            io = psutil.disk_io_counters(pernic=False)
            if io:
                def mb(b): return f"{b/1024**2:.0f} Mo"
                self._disk_con.write(f"  Lectures : {mb(io.read_bytes)} ({io.read_count:,} ops)")
                self._disk_con.write(f"  Écritures: {mb(io.write_bytes)} ({io.write_count:,} ops)")
                self._disk_con.write(f"  Temps lect: {io.read_time} ms")
                self._disk_con.write(f"  Temps écr : {io.write_time} ms")

    def _wmi_disk(self):
        self._disk_con.clear()
        out = run_cmd(["wmic","diskdrive","list","full"], timeout=15)
        self._disk_con.write(out[:2000] if out else "WMI non disponible")

    # ── Test RAM ──────────────────────────────────────────────────
    def _tab_ram(self):
        tab = self.tabs.tab("🧠 Mémoire RAM")
        info_card = Card(tab); info_card.pack(fill="x", padx=12, pady=10)
        ctk.CTkLabel(info_card, text="🧠  Informations mémoire détaillées",
                     font=T_SUB, text_color=ACCENT3).pack(anchor="w", padx=16, pady=(12,6))
        self._ram_tb = ctk.CTkTextbox(info_card, height=160, fg_color="#020804",
                                       text_color=ACCENT, font=T_MONO, corner_radius=8)
        self._ram_tb.pack(fill="x", padx=12, pady=(0,12))
        self._ram_tb.configure(state="disabled")

        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=4)
        GBtn(bf, "📊  Analyser RAM",
             command=self._analyze_ram, color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "🧪  Lancer Memtest86+",
             command=lambda: os.startfile("https://www.memtest.org/"),
             color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🔧  Windows Memory Diagnostic",
             command=lambda: subprocess.Popen(["mdsched.exe"]),
             color=WARN).pack(side="left", padx=4)

        self._ram_diag_con = Terminal(tab, height=200)
        self._ram_diag_con.pack(fill="x", padx=12, pady=(0,12))
        self._analyze_ram()

    def _analyze_ram(self):
        if not HAS_PSUTIL: return
        vm = psutil.virtual_memory()
        sw = psutil.swap_memory()
        def f(b): return f"{b/1024**3:.2f} Go"
        txt = "\n".join([
            f"  RAM Totale         : {f(vm.total)}",
            f"  RAM Utilisée       : {f(vm.used)} ({vm.percent:.1f}%)",
            f"  RAM Disponible     : {f(vm.available)}",
            f"  RAM Cache/Buffers  : {f(getattr(vm,'cached',0) + getattr(vm,'buffers',0))}",
            f"  Swap Total         : {f(sw.total)}",
            f"  Swap Utilisé       : {f(sw.used)} ({sw.percent:.1f}%)",
        ])
        self._ram_tb.configure(state="normal")
        self._ram_tb.delete("1.0","end")
        self._ram_tb.insert("end", txt)
        self._ram_tb.configure(state="disabled")
        # Slots RAM via WMI
        threading.Thread(target=self._do_ram_wmi, daemon=True).start()

    def _do_ram_wmi(self):
        out = run_cmd(["wmic","memorychip","get",
                       "Capacity,Speed,Manufacturer,MemoryType,DeviceLocator"],
                      timeout=10)
        self._ram_diag_con.write("BARRETTES RAM (WMI):")
        self._ram_diag_con.write(out[:800] if out else "Info non disponible")

    # ── Infos système ─────────────────────────────────────────────
    def _tab_sysinfo(self):
        tab = self.tabs.tab("🔑 Informations système")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "🔑  Clé produit Windows",
             command=self._get_product_key, color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "📋  Rapport complet",
             command=self._sys_report_full, color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🖥️  msinfo32",
             command=lambda: subprocess.Popen(["msinfo32"]),
             color=CARD2).pack(side="left", padx=4)
        self._sysinfo_con = Terminal(tab, height=420)
        self._sysinfo_con.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _get_product_key(self):
        self._sysinfo_con.write("🔑 Lecture de la clé produit OEM...")
        def _do():
            # Méthode PowerShell standard
            ps_cmd = r"""(Get-WmiObject -query 'select * from SoftwareLicensingService').OA3xOriginalProductKey"""
            out = run_cmd(["PowerShell","-Command", ps_cmd], timeout=15)
            if out and len(out) >= 10:
                self._sysinfo_con.write(f"  Clé OEM BIOS : {out}")
            else:
                # Méthode 2 : registre
                key = reg_get(r"SOFTWARE\Microsoft\Windows NT\CurrentVersion",
                              "DigitalProductId")
                if key:
                    self._sysinfo_con.write(f"  Clé registre  : {key[:29] if isinstance(key,str) else 'Voir registre'}")
                else:
                    self._sysinfo_con.write("  ⚠️  Clé non lisible (OEM embarquée ou clé MAK)")
            # Informations licence
            out2 = run_cmd(["cscript","//NoLogo",
                            "C:\\Windows\\System32\\slmgr.vbs","/dli"], timeout=15)
            if out2: self._sysinfo_con.write("\n" + out2[:500])
        threading.Thread(target=_do, daemon=True).start()

    def _sys_report_full(self):
        self._sysinfo_con.clear()
        self._sysinfo_con.write("📋 Génération du rapport système complet...")
        threading.Thread(target=lambda:
            self._sysinfo_con.write(
                run_cmd(["systeminfo"], timeout=30)[:3000]),
            daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE 3 : RÉCUPÉRATION DE DONNÉES
# ══════════════════════════════════════════════════════════════════
class RecoveryPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Récupération de Données", "💾", color=WARN).pack(side="left")

        # Avertissement
        warn = ctk.CTkFrame(self, fg_color="#1A1000", corner_radius=10,
                            border_width=1, border_color=WARN)
        warn.pack(fill="x", padx=26, pady=(0,12))
        ctk.CTkLabel(warn,
            text="⚠️  NE PAS écrire de nouvelles données sur le disque à récupérer — "
                 "cela réduit les chances de récupération !",
            font=T_BODY, text_color=WARN).pack(pady=10, padx=16)

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV,
            segmented_button_selected_color=WARN,
            segmented_button_unselected_color=NAV,
            text_color=FG2, border_width=1,
            border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))
        for t in ["🔧 Outils récupération","🗑️ Fichiers supprimés","💽 Partitions perdues","🔄 Corbeille & Shadow"]:
            self.tabs.add(t)
        self._tab_tools()
        self._tab_deleted()
        self._tab_partitions()
        self._tab_shadow()

    def _terminal(self, parent, h=250):
        t = Terminal(parent, height=h)
        t.pack(fill="both", expand=True, padx=12, pady=8)
        return t

    def _tab_tools(self):
        tab = self.tabs.tab("🔧 Outils récupération")
        ctk.CTkLabel(tab,
            text="Outils professionnels de récupération — téléchargez et installez selon le cas",
            font=T_BODY, text_color=FG2).pack(anchor="w", padx=12, pady=(10,8))

        tools = [
            {
                "name": "Recuva",
                "icon": "🗑️",
                "color": WARN,
                "desc": "Récupération de fichiers supprimés — gratuit, simple, efficace",
                "url":  "https://www.ccleaner.com/recuva/download",
                "use":  "Fichiers supprimés accidentellement, corbeille vidée",
            },
            {
                "name": "PhotoRec / TestDisk",
                "icon": "📷",
                "color": ACCENT,
                "desc": "Open source — récupération avancée, tous types de fichiers",
                "url":  "https://www.cgsecurity.org/wiki/TestDisk_Download",
                "use":  "Partitions perdues, récupération photos/vidéos, NAS",
            },
            {
                "name": "Disk Drill",
                "icon": "🔩",
                "color": ACCENT3,
                "desc": "Interface graphique moderne — 500 Mo gratuit en version free",
                "url":  "https://www.cleverfiles.com/disk-drill-windows.html",
                "use":  "Usage général, bonne interface pour débutants",
            },
            {
                "name": "MiniTool Power Data Recovery",
                "icon": "⚡",
                "color": ACCENT2,
                "desc": "Professionnel — 1 Go gratuit, très efficace",
                "url":  "https://www.minitool.com/data-recovery-software/free-for-windows.html",
                "use":  "SSD, HDD, clés USB, cartes SD",
            },
            {
                "name": "Autopsy (Forensics)",
                "icon": "🔬",
                "color": RED,
                "desc": "Outil forensique professionnel — analyse complète de disque",
                "url":  "https://www.autopsy.com/download/",
                "use":  "Investigations judiciaires, analyse forensique avancée",
            },
            {
                "name": "R-Studio",
                "icon": "🏆",
                "color": GOLD,
                "desc": "Le meilleur outil pro (payant) — récupération RAID inclus",
                "url":  "https://www.r-studio.com/data_recovery_software/",
                "use":  "RAID, NAS, Linux/Mac, cas complexes — version trial",
            },
        ]

        grid = ctk.CTkFrame(tab, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=6)
        grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1); grid.columnconfigure(2,weight=1)

        for i, tool in enumerate(tools):
            c = ctk.CTkFrame(grid, fg_color=CARD, corner_radius=12,
                             border_width=1, border_color=BORDER)
            c.grid(row=i//3, column=i%3, padx=5, pady=5, sticky="nsew")
            ctk.CTkFrame(c, height=3, fg_color=tool["color"], corner_radius=0).pack(fill="x")
            body = ctk.CTkFrame(c, fg_color="transparent")
            body.pack(fill="both", padx=12, pady=10)
            ctk.CTkLabel(body, text=f"{tool['icon']}  {tool['name']}",
                         font=T_SUB, text_color=tool["color"]).pack(anchor="w")
            ctk.CTkLabel(body, text=tool["desc"], font=T_SMALL,
                         text_color=FG2, wraplength=200, justify="left").pack(anchor="w", pady=3)
            ctk.CTkLabel(body, text=f"💡 {tool['use']}", font=T_MICRO,
                         text_color=FG3, wraplength=200, justify="left").pack(anchor="w", pady=2)
            GBtn(body, "🌐  Télécharger", color=tool["color"],
                 command=lambda u=tool["url"]: os.startfile(u),
                 height=34, width=160).pack(anchor="w", pady=(6,0))

    def _tab_deleted(self):
        tab = self.tabs.tab("🗑️ Fichiers supprimés")
        ctk.CTkLabel(tab,
            text="Windows conserve parfois des fichiers supprimés récemment",
            font=T_BODY, text_color=FG2).pack(anchor="w", padx=12, pady=(10,4))
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=4)
        GBtn(bf, "🗑️  Scanner les fichiers récents",
             command=self._scan_recent, color=WARN).pack(side="left", padx=4)
        GBtn(bf, "📂  Ouvrir la Corbeille",
             command=lambda: subprocess.Popen(["explorer","shell:RecycleBinFolder"]),
             color=CARD2).pack(side="left", padx=4)
        self._del_con = self._terminal(tab, h=340)

    def _scan_recent(self):
        self._del_con.clear()
        self._del_con.write("🔍 Recherche des fichiers supprimés récemment...")
        def _do():
            recycle = os.path.expandvars(r"%SystemDrive%\$Recycle.Bin")
            count = 0
            if os.path.isdir(recycle):
                for root, dirs, files in os.walk(recycle):
                    for f in files:
                        if not f.startswith("$I"):
                            count += 1
                            fp = os.path.join(root, f)
                            try:
                                sz = os.path.getsize(fp)
                                self._del_con.write(f"  {f:<40} {sz/1024:.0f} Ko")
                            except: pass
                            if count > 30:
                                self._del_con.write("  ... (limité à 30 entrées)")
                                return
            if count == 0:
                self._del_con.write("  Corbeille vide ou inaccessible")
            self._del_con.write(f"\nTotal: {count} fichier(s) dans la corbeille")
        threading.Thread(target=_do, daemon=True).start()

    def _tab_partitions(self):
        tab = self.tabs.tab("💽 Partitions perdues")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "📊  Liste des partitions (diskpart)",
             command=self._list_partitions, color=WARN).pack(side="left", padx=4)
        GBtn(bf, "💾  Gestion des disques",
             command=lambda: subprocess.Popen(["diskmgmt.msc"]),
             color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "📥  TestDisk (récup partition)",
             command=lambda: os.startfile("https://www.cgsecurity.org/wiki/TestDisk_Download"),
             color=CARD2).pack(side="left", padx=4)
        self._part_con = self._terminal(tab, h=360)

    def _list_partitions(self):
        self._part_con.clear()
        def _do():
            # diskpart list disk
            script = "list disk\nlist volume\nexit\n"
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
                f.write(script); tmp = f.name
            out = run_cmd(["diskpart","/s",tmp], timeout=15)
            try: os.remove(tmp)
            except: pass
            self._part_con.write(out[:2000] if out else "Diskpart non disponible")
        threading.Thread(target=_do, daemon=True).start()

    def _tab_shadow(self):
        tab = self.tabs.tab("🔄 Corbeille & Shadow")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "📸  Lister les Shadow Copies",
             command=self._list_shadow, color=WARN).pack(side="left", padx=4)
        GBtn(bf, "🔄  Versions précédentes (VSS)",
             command=lambda: subprocess.Popen(["explorer","shell:::{F6B6E965-E9B2-444B-9286-10C9152EDBC5}"]),
             color=CARD2).pack(side="left", padx=4)
        ctk.CTkLabel(tab,
            text="Les Shadow Copies (VSS) peuvent contenir des versions antérieures de fichiers.",
            font=T_BODY, text_color=FG2).pack(anchor="w", padx=12, pady=4)
        self._shadow_con = self._terminal(tab, h=320)

    def _list_shadow(self):
        self._shadow_con.clear()
        def _do():
            out = run_cmd(["vssadmin","list","shadows"], timeout=15)
            self._shadow_con.write(out[:2000] if out else "Aucune shadow copy trouvée")
        threading.Thread(target=_do, daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE 4 : DRIVERS & MISES À JOUR
# ══════════════════════════════════════════════════════════════════
class DriversPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Drivers & Mises à jour", "🔌", color=ACCENT2).pack(side="left", fill="x", expand=True)
        GBtn(hdr, "🔄  Actualiser", command=self.on_show, color=CARD2).pack(side="right")

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV,
            segmented_button_selected_color=ACCENT2,
            segmented_button_unselected_color=NAV,
            text_color=FG2, border_width=1,
            border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))
        for t in ["🔌 Pilotes installés","🔄 Windows Update","📦 Outils drivers","⚙️ Services"]:
            self.tabs.add(t)
        self._tab_drivers()
        self._tab_wu()
        self._tab_tools()
        self._tab_services()
        self.on_show()

    def on_show(self):
        threading.Thread(target=self._scan_drivers, daemon=True).start()

    def _tab_drivers(self):
        tab = self.tabs.tab("🔌 Pilotes installés")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "🔍  Scanner les pilotes",
             command=self._scan_drivers, color=ACCENT2).pack(side="left", padx=4)
        GBtn(bf, "📋  Exporter la liste",
             command=self._export_drivers, color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🔌  Gestionnaire de périphériques",
             command=lambda: subprocess.Popen(["devmgmt.msc"]),
             color=CARD2).pack(side="left", padx=4)

        style_tree()
        fr = ctk.CTkFrame(tab, fg_color=CARD, corner_radius=10,
                          border_width=1, border_color=BORDER)
        fr.pack(fill="both", expand=True, padx=12, pady=(0,12))
        self._drv_tree = ttk.Treeview(fr, style="T.Treeview",
            columns=("name","provider","version","date","status"),
            show="headings", selectmode="browse")
        for col, w, lbl in [("name",220,"Nom"),("provider",140,"Éditeur"),
                            ("version",100,"Version"),("date",90,"Date"),("status",80,"Statut")]:
            self._drv_tree.heading(col, text=lbl)
            self._drv_tree.column(col, width=w)
        sb = ctk.CTkScrollbar(fr, command=self._drv_tree.yview)
        sb.pack(side="right", fill="y")
        self._drv_tree.configure(yscrollcommand=sb.set)
        self._drv_tree.pack(fill="both", expand=True, padx=2, pady=2)

    def _scan_drivers(self):
        threading.Thread(target=self._do_scan_drivers, daemon=True).start()

    def _do_scan_drivers(self):
        try:
            out = run_cmd(["driverquery","/v","/fo","CSV"], timeout=20)
            lines = [l for l in out.split("\n") if l.strip() and "," in l]
            rows = []
            for line in lines[1:50]:
                parts = [p.strip('"') for p in line.split('","')]
                if len(parts) >= 5:
                    rows.append((parts[0][:35], parts[2][:25],
                                 parts[4][:15] if len(parts)>4 else "?",
                                 parts[5][:12] if len(parts)>5 else "?",
                                 "OK"))
            self.after(0, lambda r=rows: self._fill_drivers(r))
        except Exception as e:
            print(f"driver scan error: {e}")

    def _fill_drivers(self, rows):
        for i in self._drv_tree.get_children(): self._drv_tree.delete(i)
        for r in rows: self._drv_tree.insert("", "end", values=r)

    def _export_drivers(self):
        dest = os.path.join(os.path.expanduser("~"), "Desktop", "drivers_list.txt")
        threading.Thread(target=lambda: (
            open(dest,"w",encoding="utf-8").write(
                run_cmd(["driverquery","/v","/fo","LIST"], timeout=20)),
            messagebox.showinfo("Export", f"Exporté vers :\n{dest}")
        ), daemon=True).start()

    def _tab_wu(self):
        tab = self.tabs.tab("🔄 Windows Update")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "🔄  Vérifier les MàJ",
             command=lambda: subprocess.Popen(["ms-settings:windowsupdate"],shell=True),
             color=ACCENT2).pack(side="left", padx=4)
        GBtn(bf, "📜  Historique MàJ",
             command=self._wu_history, color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🚫  Désactiver MàJ auto",
             command=self._disable_wu, color=RED).pack(side="left", padx=4)
        GBtn(bf, "✅  Réactiver MàJ auto",
             command=self._enable_wu, color=ACCENT).pack(side="left", padx=4)
        self._wu_con = Terminal(tab, height=380)
        self._wu_con.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _wu_history(self):
        self._wu_con.clear()
        def _do():
            ps = r"""Get-WmiObject -Class Win32_QuickFixEngineering | Select-Object HotFixID,InstalledOn,Description | Sort-Object InstalledOn -Descending | Select-Object -First 30 | Format-Table -AutoSize"""
            out = run_cmd(["PowerShell","-Command",ps], timeout=20)
            self._wu_con.write("HISTORIQUE DES MISES À JOUR (30 dernières):")
            self._wu_con.write(out[:2000] if out else "Non disponible")
        threading.Thread(target=_do, daemon=True).start()

    def _disable_wu(self):
        def _do():
            subprocess.run(["sc","stop","wuauserv"],capture_output=True)
            subprocess.run(["sc","config","wuauserv","start=disabled"],capture_output=True)
            self._wu_con.write("✅ Windows Update désactivé")
        threading.Thread(target=_do, daemon=True).start()

    def _enable_wu(self):
        def _do():
            subprocess.run(["sc","config","wuauserv","start=auto"],capture_output=True)
            subprocess.run(["sc","start","wuauserv"],capture_output=True)
            self._wu_con.write("✅ Windows Update réactivé")
        threading.Thread(target=_do, daemon=True).start()

    def _tab_tools(self):
        tab = self.tabs.tab("📦 Outils drivers")
        ctk.CTkLabel(tab,
            text="Outils recommandés pour la gestion des pilotes",
            font=T_BODY, text_color=FG2).pack(anchor="w", padx=12, pady=(10,8))

        tools = [
            ("Snappy Driver Installer Origin","🏆",GOLD,
             "Téléchargement offline de tous les drivers — référence absolue techniciens",
             "https://www.snappy-driver-installer.org/"),
            ("Driver Booster (IObit)","⚡",ACCENT2,
             "Mise à jour automatique des drivers — version gratuite disponible",
             "https://www.iobit.com/en/driver-booster.php"),
            ("DDU (Display Driver Uninstaller)","🗑️",RED,
             "Désinstallation propre des drivers GPU (NVIDIA/AMD/Intel)",
             "https://www.guru3d.com/download/display-driver-uninstaller-download/"),
            ("NVCleanstall","🎮",ACCENT,
             "Installation optimisée des drivers NVIDIA sans bloatware",
             "https://www.techpowerup.com/nvcleanstall/"),
            ("HWiNFO","🔍",ACCENT3,
             "Informations matériel & monitoring complet — référence diagnostic",
             "https://www.hwinfo.com/download/"),
            ("CPU-Z","🖥️",WARN,
             "Informations détaillées CPU, RAM, carte mère, GPU",
             "https://www.cpuid.com/softwares/cpu-z.html"),
        ]
        grid = ctk.CTkFrame(tab, fg_color="transparent")
        grid.pack(fill="x", padx=12, pady=6)
        grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1)
        for i, (name,icon,col,desc,url) in enumerate(tools):
            f = ctk.CTkFrame(grid, fg_color=HOVER, corner_radius=10)
            f.grid(row=i//2, column=i%2, padx=4, pady=4, sticky="ew")
            lf = ctk.CTkFrame(f, fg_color="transparent")
            lf.pack(side="left", fill="both", expand=True, padx=12, pady=10)
            ctk.CTkLabel(lf, text=f"{icon}  {name}", font=T_SUB,
                         text_color=col).pack(anchor="w")
            ctk.CTkLabel(lf, text=desc, font=T_SMALL,
                         text_color=FG2).pack(anchor="w")
            GBtn(f, "🌐", color=col, width=42, height=36,
                 command=lambda u=url: os.startfile(u)).pack(side="right", padx=10)

    def _tab_services(self):
        tab = self.tabs.tab("⚙️ Services")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "📋  Lister tous les services",
             command=self._list_services, color=ACCENT2).pack(side="left", padx=4)
        GBtn(bf, "⚙️  services.msc",
             command=lambda: subprocess.Popen(["services.msc"]),
             color=CARD2).pack(side="left", padx=4)
        self._svc_con = Terminal(tab, height=380)
        self._svc_con.pack(fill="both", expand=True, padx=12, pady=(0,12))

    def _list_services(self):
        self._svc_con.clear()
        def _do():
            out = run_cmd(["sc","query","type=all","state=all"], timeout=20)
            self._svc_con.write(out[:3000] if out else "Non disponible")
        threading.Thread(target=_do, daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE 5 : OUTILS RÉSEAU AVANCÉS
# ══════════════════════════════════════════════════════════════════
class NetToolsPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Outils Réseau Avancés", "🌐", color=ACCENT3).pack(side="left")

        self.tabs = ctk.CTkTabview(self, fg_color=PANEL,
            segmented_button_fg_color=NAV,
            segmented_button_selected_color=ACCENT3,
            segmented_button_unselected_color=NAV,
            text_color=FG2, border_width=1,
            border_color=BORDER, corner_radius=14)
        self.tabs.pack(fill="both", expand=True, padx=22, pady=(0,22))
        for t in ["📡 IP & DNS","🔧 Diagnostic réseau","🔒 Sécurité réseau","📶 WiFi"]:
            self.tabs.add(t)
        self._tab_ip(); self._tab_diag(); self._tab_sec(); self._tab_wifi()

    def _terminal(self, parent, h=350):
        t = Terminal(parent, height=h)
        t.pack(fill="both", expand=True, padx=12, pady=8)
        return t

    def _tab_ip(self):
        tab = self.tabs.tab("📡 IP & DNS")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        for lbl, cmd in [
            ("ipconfig /all", ["ipconfig","/all"]),
            ("Flush DNS",     ["ipconfig","/flushdns"]),
            ("nslookup",      ["nslookup","google.com"]),
        ]:
            GBtn(bf, lbl, color=ACCENT3, height=38,
                 command=lambda c=cmd,l=lbl: (
                     self._ip_con.write(f"$ {l}"),
                     threading.Thread(target=lambda c_=c: self._ip_con.write(
                         run_cmd(c_,timeout=15)[:1500]),daemon=True).start())
                 ).pack(side="left", padx=3)
        self._ip_con = self._terminal(tab)

    def _tab_diag(self):
        tab = self.tabs.tab("🔧 Diagnostic réseau")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        tools = [
            ("Ping 8.8.8.8",        ["ping","-n","10","8.8.8.8"]),
            ("Traceroute",          ["tracert","-h","12","8.8.8.8"]),
            ("Netstat -an",         ["netstat","-an"]),
            ("Route print",         ["route","print"]),
            ("ARP -a",              ["arp","-a"]),
            ("Netsh wlan show",     ["netsh","wlan","show","networks"]),
        ]
        grid = ctk.CTkFrame(tab, fg_color="transparent"); grid.pack(fill="x", padx=12, pady=4)
        grid.columnconfigure(0,weight=1); grid.columnconfigure(1,weight=1); grid.columnconfigure(2,weight=1)
        self._net_diag_con = self._terminal(tab, h=320)
        for i,(lbl,cmd) in enumerate(tools):
            GBtn(grid, lbl, color=CARD2, height=38,
                 command=lambda c=cmd,l=lbl: (
                     self._net_diag_con.write(f"$ {l}"),
                     threading.Thread(target=lambda c_=c:
                         self._net_diag_con.write(run_cmd(c_,timeout=25)[:1200]),
                         daemon=True).start())
                 ).grid(row=i//3,column=i%3,padx=3,pady=3,sticky="ew")

    def _tab_sec(self):
        tab = self.tabs.tab("🔒 Sécurité réseau")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "🛡️  État pare-feu",
             command=lambda: threading.Thread(target=lambda:
                 self._sec_con.write(run_cmd(["netsh","advfirewall","show","allprofiles"],timeout=8)),
                 daemon=True).start(), color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "🔓  Activer pare-feu",
             command=lambda: subprocess.run(["netsh","advfirewall","set","allprofiles","state","on"],capture_output=True),
             color=ACCENT).pack(side="left", padx=4)
        GBtn(bf, "🔌  Ports ouverts",
             command=self._scan_ports, color=CARD2).pack(side="left", padx=4)
        GBtn(bf, "🔒  wf.msc",
             command=lambda: subprocess.Popen(["wf.msc"]),
             color=CARD2).pack(side="left", padx=4)
        self._sec_con = self._terminal(tab, h=360)

    def _scan_ports(self):
        self._sec_con.write("🔍 Scan des ports locaux ouverts...")
        def _do():
            if HAS_PSUTIL:
                lines = ["  Port    Statut           Processus"]; seen=set()
                for c in psutil.net_connections(kind="inet"):
                    if c.laddr and c.status in ("LISTEN","ESTABLISHED") and c.laddr.port not in seen:
                        seen.add(c.laddr.port)
                        try: proc = psutil.Process(c.pid).name() if c.pid else "?"
                        except: proc = "?"
                        lines.append(f"  {c.laddr.port:5d}   {c.status:<16} {proc}")
                self._sec_con.write("\n".join(lines[:50]))
        threading.Thread(target=_do, daemon=True).start()

    def _tab_wifi(self):
        tab = self.tabs.tab("📶 WiFi")
        bf = ctk.CTkFrame(tab, fg_color="transparent"); bf.pack(fill="x", padx=12, pady=8)
        GBtn(bf, "📶  Réseaux WiFi",
             command=lambda: threading.Thread(target=lambda:
                 self._wifi_con.write(run_cmd(["netsh","wlan","show","networks","mode=bssid"],timeout=10)),
                 daemon=True).start(), color=ACCENT3).pack(side="left", padx=4)
        GBtn(bf, "🔑  Profils & mots de passe",
             command=self._show_wifi_passwords,
             color=WARN).pack(side="left", padx=4)
        GBtn(bf, "📊  Interfaces WiFi",
             command=lambda: threading.Thread(target=lambda:
                 self._wifi_con.write(run_cmd(["netsh","wlan","show","interfaces"],timeout=10)),
                 daemon=True).start(), color=CARD2).pack(side="left", padx=4)
        self._wifi_con = self._terminal(tab, h=360)

    def _show_wifi_passwords(self):
        self._wifi_con.write("🔑 Récupération des profils WiFi...")
        def _do():
            profiles_out = run_cmd(["netsh","wlan","show","profiles"], timeout=10)
            import re
            profiles = re.findall(r"Profil Tous les utilisateurs\s*:\s*(.+)", profiles_out)
            if not profiles:
                profiles = re.findall(r"All User Profile\s*:\s*(.+)", profiles_out)
            if not profiles:
                self._wifi_con.write("  Aucun profil WiFi trouvé")
                return
            for p in profiles[:15]:
                p = p.strip()
                out = run_cmd(["netsh","wlan","show","profile",
                               f"name={p}","key=clear"], timeout=8)
                import re as re2
                pwd = re2.search(r"Contenu de la clé\s*:\s*(.+)", out)
                if not pwd: pwd = re2.search(r"Key Content\s*:\s*(.+)", out)
                pwd_str = pwd.group(1).strip() if pwd else "Non disponible"
                self._wifi_con.write(f"  📶 {p:<30} 🔑 {pwd_str}")
        threading.Thread(target=_do, daemon=True).start()

# ══════════════════════════════════════════════════════════════════
#  PAGE À PROPOS TECHNICIEN
# ══════════════════════════════════════════════════════════════════
class AboutTechPage(Page):
    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._build()

    def _build(self):
        ctk.CTkFrame(self, fg_color="transparent", height=20).pack()
        c = Card(self, accent=True); c.pack(padx=60, pady=10)

        h = ctk.CTkFrame(c, fg_color=CARD2, corner_radius=12)
        h.pack(fill="x", padx=14, pady=(14,0))

        gauge_row = ctk.CTkFrame(h, fg_color="transparent")
        gauge_row.pack(pady=(14,0))
        for lbl, col, val in [("USB",ACCENT2,100),("DIAG",ACCENT3,100),
                               ("REC",WARN,100),("DRV",ACCENT,100)]:
            g = CircleGauge(gauge_row, label=lbl, color=col, size=88, thickness=9)
            g.pack(side="left", padx=10)
            g.set_value(val, str(val))

        ctk.CTkLabel(h, text="SOS INFO LUDO",
                     font=("Segoe UI",28,"bold"), text_color=FG).pack(pady=(10,2))
        ctk.CTkLabel(h, text="TECHNICIEN v1.0  —  Boîte à outils professionnelle",
                     font=T_BODY, text_color=ACCENT).pack(pady=(0,14))

        ctk.CTkFrame(c, height=1, fg_color=BORDER).pack(fill="x", padx=20, pady=10)

        for k, v, col in [
            ("👤  Développeur",   "SOS INFO LUDO",                  ACCENT),
            ("📞  Contact",       "06.59.59.05.15",                     ACCENT2),
            ("🐙  GitHub",        "github.com/lerapeurdu62280-debug", ACCENT3),
            ("🛠️  Modules",      "USB • Diagnostic • Récupération • Drivers • Réseau", FG),
            ("💻  Compatible",    "Windows 10 / 11  (Admin requis)", FG),
            ("📦  Version",       "1.0.0  —  TECHNICIEN EDITION",   GOLD),
            ("🎯  Inspiré de",    "MediCat USB — Version modernisée Python", FG2),
        ]:
            f = ctk.CTkFrame(c, fg_color="transparent"); f.pack(fill="x", padx=26, pady=4)
            ctk.CTkLabel(f, text=k, width=200, font=T_BODY,
                         text_color=FG2, anchor="w").pack(side="left")
            ctk.CTkLabel(f, text=v, font=T_SUB,
                         text_color=col, anchor="w").pack(side="left")

        ctk.CTkFrame(c, height=1, fg_color=BORDER).pack(fill="x", padx=20, pady=10)
        ctk.CTkLabel(c, text="🔧  L'outil du technicien moderne — rapide, précis, professionnel",
                     font=("Segoe UI",11,"italic"), text_color=FG3).pack(pady=(0,18))

        bf = ctk.CTkFrame(self, fg_color="transparent"); bf.pack(pady=14)
        GBtn(bf, "🐙  GitHub",
             command=lambda: os.startfile("https://github.com/lerapeurdu62280-debug"),
             width=180, height=46).pack(side="left", padx=8)
        GBtn(bf, "🔗  Version Client",
             command=lambda: messagebox.showinfo("Version Client",
                "Lancez SOS_INFO_LUDO_Optimizer.py\npour l'application client."),
             color=ACCENT2, width=200, height=46).pack(side="left", padx=8)

# ══════════════════════════════════════════════════════════════════
#  MODULE : RAPPORT CLIENT PDF (TECHNICIEN)
# ══════════════════════════════════════════════════════════════════
class TechReportPage(Page):
    """Rapport d'intervention professionnel — PDF avec logo SOS INFO LUDO"""

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._pc_data = {}
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Rapport Client PDF", "📄", color=ACCENT2).pack(
            side="left", fill="x", expand=True)
        GBtn(hdr, "🔍  Scanner le PC",
             command=self._scan_pc, color=ACCENT3).pack(side="right", padx=4)

        cols = ctk.CTkFrame(self, fg_color="transparent")
        cols.pack(fill="x", padx=26, pady=6)
        cols.columnconfigure(0, weight=1)
        cols.columnconfigure(1, weight=1)

        # ── Gauche : formulaire ───────────────────────────────────
        left = Card(cols)
        left.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(left, text="📝  Fiche d'intervention",
                     font=T_SUB, text_color=ACCENT2
                     ).pack(anchor="w", padx=16, pady=(14,8))

        self._tf = {}
        for attr, lbl, ph, multiline in [
            ("_t_client",   "Nom du client",        "Ex: Dupont Jean",       False),
            ("_t_email",    "Email client",          "client@email.com",      False),
            ("_t_phone",    "Téléphone",             "06 XX XX XX XX",        False),
            ("_t_device",   "Appareil / Modèle",     "Ex: Dell Inspiron 15",  False),
            ("_t_sn",       "N° de série",           "SN ou IMEI",            False),
            ("_t_problem",  "Problème signalé",      "Description...",        True),
            ("_t_diag",     "Diagnostic posé",       "Ce qui a été trouvé...",True),
            ("_t_action",   "Actions effectuées",    "Nettoyage, réparation...",True),
            ("_t_result",   "Résultat / Conclusion", "PC opérationnel...",    False),
            ("_t_price",    "Tarif facturé",         "Ex: 60.00 €",           False),
        ]:
            ctk.CTkLabel(left, text=lbl, font=T_SMALL,
                         text_color=FG2).pack(anchor="w", padx=16, pady=(4,0))
            if multiline:
                w = ctk.CTkTextbox(left, height=52, font=T_BODY,
                                   fg_color=CARD2, border_width=1,
                                   border_color=BORDER, corner_radius=8)
                w.pack(fill="x", padx=16, pady=(2,4))
            else:
                w = ctk.CTkEntry(left, placeholder_text=ph, font=T_BODY,
                                 height=36, fg_color=CARD2, border_color=BORDER)
                w.pack(fill="x", padx=16, pady=(2,4))
            self._tf[attr] = w

        # ── Droite : prévia + export ──────────────────────────────
        right = ctk.CTkFrame(cols, fg_color="transparent")
        right.grid(row=0, column=1, padx=6, sticky="nsew")

        pr = Card(right); pr.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(pr, text="👁️  Aperçu du rapport",
                     font=T_SUB, text_color=ACCENT2).pack(
                     anchor="w", padx=16, pady=(14,6))
        self._preview = ctk.CTkTextbox(pr, height=320,
                                        fg_color="#020804",
                                        text_color=ACCENT,
                                        font=T_MONO, corner_radius=8)
        self._preview.pack(fill="x", padx=12, pady=(0,12))
        self._preview.configure(state="disabled")

        # Boutons
        ec = Card(right); ec.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(ec, text="📤  Générer & Exporter",
                     font=T_SUB, text_color=ACCENT2
                     ).pack(anchor="w", padx=16, pady=(14,8))
        row1 = ctk.CTkFrame(ec, fg_color="transparent")
        row1.pack(fill="x", padx=12, pady=(0,4))
        GBtn(row1, "📄  TXT", command=self._export_txt,
             color=ACCENT3, height=40).pack(side="left", padx=3, fill="x", expand=True)
        GBtn(row1, "🖨️  PDF", command=self._export_pdf,
             color=ACCENT2, height=40).pack(side="left", padx=3, fill="x", expand=True)
        row2 = ctk.CTkFrame(ec, fg_color="transparent")
        row2.pack(fill="x", padx=12, pady=(0,12))
        GBtn(row2, "📋  Copier", command=self._copy,
             color=CARD2, height=38).pack(side="left", padx=3, fill="x", expand=True)
        GBtn(row2, "🔄  Aperçu", command=self._update_preview,
             color=CARD2, height=38).pack(side="left", padx=3, fill="x", expand=True)

        self._status = ctk.CTkLabel(right, text="", font=T_SMALL, text_color=FG2)
        self._status.pack(anchor="w", pady=4)

    def _read(self, key):
        w = self._tf.get(key)
        if not w: return ""
        if isinstance(w, ctk.CTkTextbox):
            return w.get("1.0","end").strip()
        return w.get().strip()

    def _scan_pc(self):
        self._status.configure(text="⏳ Scan en cours...", text_color=WARN)
        threading.Thread(target=self._do_scan, daemon=True).start()

    def _do_scan(self):
        d = {}
        try:
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            d["os"] = winreg.QueryValueEx(k,"ProductName")[0]
            d["build"] = winreg.QueryValueEx(k,"CurrentBuildNumber")[0]
            winreg.CloseKey(k)
        except: d["os"] = platform.system(); d["build"] = "?"
        d["host"] = platform.node()
        d["cpu"]  = platform.processor()[:48]
        d["date"] = datetime.now().strftime("%d/%m/%Y %H:%M")
        if HAS_PSUTIL:
            try:
                vm   = psutil.virtual_memory()
                disk = psutil.disk_usage("C:\\")
                d["ram"]  = f"{vm.total/1024**3:.1f} Go ({vm.percent:.0f}% utilisé)"
                d["disk"] = f"{disk.total/1024**3:.1f} Go — {disk.free/1024**3:.1f} Go libre"
                d["cpu_usage"] = f"{psutil.cpu_percent(interval=1):.1f}%"
                d["cores"] = f"{psutil.cpu_count(logical=False)}P/{psutil.cpu_count()}L"
            except: pass
        if HAS_GPU:
            try:
                gpus = GPUtil.getGPUs()
                if gpus: d["gpu"] = f"{gpus[0].name} ({gpus[0].memoryTotal:.0f} Mo)"
            except: pass
        self._pc_data = d
        self.after(0, lambda: (
            self._update_preview(),
            self._status.configure(text="✅ Scan terminé !", text_color=ACCENT)))

    def _build_text(self):
        d  = self._pc_data
        ts = datetime.now().strftime("%d/%m/%Y  %H:%M")
        sep = "═" * 55
        lines = [
            sep,
            "   FICHE D'INTERVENTION — SOS INFO LUDO  TECHNICIEN",
            sep,
            f"  Date            : {ts}",
            f"  Technicien      : SOS INFO LUDO  |  06.59.59.05.15",
            "",
            "──── CLIENT ────────────────────────────────────────",
            f"  Nom             : {self._read('_t_client') or '—'}",
            f"  Email           : {self._read('_t_email') or '—'}",
            f"  Téléphone       : {self._read('_t_phone') or '—'}",
            "",
            "──── APPAREIL ──────────────────────────────────────",
            f"  Modèle          : {self._read('_t_device') or d.get('host','—')}",
            f"  N° de série     : {self._read('_t_sn') or '—'}",
            "",
            "──── CONFIGURATION ─────────────────────────────────",
            f"  OS              : {d.get('os','N/A')} (Build {d.get('build','?')})",
            f"  CPU             : {d.get('cpu','N/A')}",
            f"  Cœurs           : {d.get('cores','N/A')}",
            f"  RAM             : {d.get('ram','N/A')}",
            f"  Disque C:       : {d.get('disk','N/A')}",
            f"  GPU             : {d.get('gpu','N/A')}",
            "",
            "──── DIAGNOSTIC ────────────────────────────────────",
            f"  Problème        : {self._read('_t_problem') or '—'}",
            f"  Diagnostic      : {self._read('_t_diag') or '—'}",
            "",
            "──── INTERVENTION ──────────────────────────────────",
            f"  Actions         : {self._read('_t_action') or '—'}",
            f"  Résultat        : {self._read('_t_result') or '—'}",
            "",
            "──── FACTURATION ───────────────────────────────────",
            f"  Montant         : {self._read('_t_price') or '—'}",
            "",
            sep,
            "  Merci de votre confiance !",
            "  SOS INFO LUDO  |  06.59.59.05.15",
            sep,
        ]
        return "\n".join(lines)

    def _update_preview(self):
        txt = self._build_text()
        self._preview.configure(state="normal")
        self._preview.delete("1.0","end")
        self._preview.insert("end", txt)
        self._preview.configure(state="disabled")

    def _export_txt(self):
        self._update_preview()
        import tkinter.filedialog as fd
        client = self._read("_t_client") or "client"
        path = fd.asksaveasfilename(
            title="Enregistrer le rapport",
            defaultextension=".txt",
            initialfile=f"intervention_{client}_{datetime.now().strftime('%Y%m%d')}.txt",
            filetypes=[("Texte","*.txt")])
        if not path: return
        try:
            with open(path,"w",encoding="utf-8") as f:
                f.write(self._build_text())
            self._status.configure(
                text=f"✅ Sauvegardé : {os.path.basename(path)}", text_color=ACCENT)
            os.startfile(path)
        except Exception as e:
            self._status.configure(text=f"❌ {e}", text_color=RED)

    def _export_pdf(self):
        self._update_preview()
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import mm
            from reportlab.lib import colors as rl_colors
            from reportlab.platypus import (SimpleDocTemplate, Paragraph,
                                             Spacer, HRFlowable, Table, TableStyle)
            import tkinter.filedialog as fd
            client = self._read("_t_client") or "client"
            path = fd.asksaveasfilename(
                title="Enregistrer le rapport PDF",
                defaultextension=".pdf",
                initialfile=f"intervention_{client}_{datetime.now().strftime('%Y%m%d')}.pdf",
                filetypes=[("PDF","*.pdf")])
            if not path: return
            d  = self._pc_data
            ts = datetime.now().strftime("%d/%m/%Y  %H:%M")
            doc = SimpleDocTemplate(path, pagesize=A4,
                topMargin=15*mm, bottomMargin=15*mm,
                leftMargin=20*mm, rightMargin=20*mm)
            styles = getSampleStyleSheet()
            CIAN = rl_colors.HexColor("#00FFB2")
            DARK = rl_colors.HexColor("#0C1410")
            GRAY = rl_colors.HexColor("#888888")
            ORG  = rl_colors.HexColor("#FF6B00")
            h1 = ParagraphStyle("h1", parent=styles["Heading1"],
                fontSize=18, textColor=DARK, spaceAfter=3)
            h2 = ParagraphStyle("h2", parent=styles["Heading2"],
                fontSize=11, textColor=ORG, spaceAfter=3)
            b  = ParagraphStyle("b", parent=styles["Normal"],
                fontSize=10, textColor=DARK, spaceAfter=2)
            sm = ParagraphStyle("sm", parent=styles["Normal"],
                fontSize=8, textColor=GRAY, spaceAfter=2)

            def tbl(data, cols=(55, 115)):
                t = Table(data, colWidths=[c*mm for c in cols])
                t.setStyle(TableStyle([
                    ('FONTNAME',(0,0),(-1,-1),'Helvetica'),
                    ('FONTSIZE',(0,0),(-1,-1),9),
                    ('FONTNAME',(0,0),(0,-1),'Helvetica-Bold'),
                    ('TEXTCOLOR',(0,0),(0,-1),ORG),
                    ('ROWBACKGROUNDS',(0,0),(-1,-1),[rl_colors.whitesmoke,rl_colors.white]),
                    ('GRID',(0,0),(-1,-1),0.5,rl_colors.lightgrey),
                    ('PADDING',(0,0),(-1,-1),5),
                ]))
                return t

            story = []
            story.append(Paragraph("FICHE D'INTERVENTION TECHNICIEN", h1))
            story.append(Paragraph("SOS INFO LUDO  |  06.59.59.05.15  |  Technicien certifié", sm))
            story.append(HRFlowable(width="100%",thickness=2,color=CIAN))
            story.append(Spacer(1,4*mm))

            story.append(Paragraph("INFORMATIONS CLIENT", h2))
            story.append(tbl([
                ["Date intervention", ts],
                ["Client", self._read("_t_client") or "—"],
                ["Email",  self._read("_t_email") or "—"],
                ["Tél.",   self._read("_t_phone") or "—"],
            ]))
            story.append(Spacer(1,4*mm))

            story.append(Paragraph("APPAREIL", h2))
            story.append(tbl([
                ["Modèle",      self._read("_t_device") or d.get("host","—")],
                ["N° série",    self._read("_t_sn") or "—"],
                ["OS",          f"{d.get('os','N/A')} Build {d.get('build','?')}"],
                ["CPU",         d.get("cpu","N/A")[:55]],
                ["RAM",         d.get("ram","N/A")],
                ["Disque C:",   d.get("disk","N/A")],
                ["GPU",         d.get("gpu","N/A")[:55]],
            ]))
            story.append(Spacer(1,4*mm))

            story.append(Paragraph("DIAGNOSTIC ET INTERVENTION", h2))
            story.append(Paragraph(f"<b>Problème signalé :</b> {self._read('_t_problem') or '—'}", b))
            story.append(Paragraph(f"<b>Diagnostic :</b> {self._read('_t_diag') or '—'}", b))
            story.append(Paragraph(f"<b>Actions effectuées :</b> {self._read('_t_action') or '—'}", b))
            story.append(Paragraph(f"<b>Résultat :</b> {self._read('_t_result') or '—'}", b))
            story.append(Spacer(1,4*mm))

            if self._read("_t_price"):
                story.append(Paragraph("FACTURATION", h2))
                story.append(Paragraph(
                    f"<b>Montant de l'intervention : {self._read('_t_price')}</b>", b))
                story.append(Spacer(1,3*mm))

            story.append(HRFlowable(width="100%",thickness=1,color=CIAN))
            story.append(Spacer(1,3*mm))
            story.append(Paragraph(
                "Merci de votre confiance ! — SOS INFO LUDO | 06.59.59.05.15", sm))
            doc.build(story)
            self._status.configure(
                text=f"✅ PDF : {os.path.basename(path)}", text_color=ACCENT)
            os.startfile(path)
        except ImportError:
            if messagebox.askyesno("reportlab requis",
                "Installer reportlab pour générer des PDF ?\n(pip install reportlab)"):
                def _i():
                    subprocess.run([sys.executable,"-m","pip","install","reportlab","-q"])
                    self.after(0,lambda:messagebox.showinfo("OK","reportlab installé ! Réessayez."))
                threading.Thread(target=_i,daemon=True).start()
            else: self._export_txt()
        except Exception as e:
            self._status.configure(text=f"❌ {e}", text_color=RED)

    def _copy(self):
        self._update_preview()
        try:
            r=tk.Tk(); r.withdraw()
            r.clipboard_clear(); r.clipboard_append(self._build_text()); r.destroy()
            self._status.configure(text="✅ Copié !", text_color=ACCENT)
        except Exception as e:
            self._status.configure(text=f"❌ {e}", text_color=RED)


# ══════════════════════════════════════════════════════════════════
#  MODULE : JOURNAL D'INTERVENTION
# ══════════════════════════════════════════════════════════════════
class NotesPage(Page):
    """Journal d'interventions — notes persistantes par client"""
    _FILE = os.path.join(os.path.expanduser("~"), "AppData",
                         "Local", "SOS_TECHNICIEN", "notes.json")

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._notes = []
        self._selected_idx = None
        self._build()

    def _load(self):
        try:
            if os.path.isfile(self._FILE):
                with open(self._FILE, encoding="utf-8") as f:
                    self._notes = json.load(f)
        except: self._notes = []

    def _save(self):
        os.makedirs(os.path.dirname(self._FILE), exist_ok=True)
        try:
            with open(self._FILE,"w",encoding="utf-8") as f:
                json.dump(self._notes, f, ensure_ascii=False, indent=2)
        except: pass

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Journal d'interventions", "📓", color=ACCENT3).pack(
            side="left", fill="x", expand=True)

        main_cols = ctk.CTkFrame(self, fg_color="transparent")
        main_cols.pack(fill="both", expand=True, padx=26, pady=6)
        main_cols.columnconfigure(0, weight=1)
        main_cols.columnconfigure(1, weight=2)

        # ── Liste des interventions ───────────────────────────────
        list_card = Card(main_cols)
        list_card.grid(row=0, column=0, padx=6, sticky="nsew")
        ctk.CTkLabel(list_card, text="📋  Interventions",
                     font=T_SUB, text_color=ACCENT3).pack(anchor="w", padx=14, pady=(12,6))

        # Recherche
        self._search_v = ctk.StringVar()
        self._search_v.trace("w", lambda *a: self._refresh_list())
        ctk.CTkEntry(list_card, textvariable=self._search_v,
                     placeholder_text="🔍 Rechercher...",
                     font=T_BODY, height=34, fg_color=CARD2,
                     border_color=BORDER).pack(fill="x", padx=10, pady=(0,6))

        # Liste scrollable
        self._list_frame = ctk.CTkScrollableFrame(list_card, height=400,
            fg_color=CARD2, scrollbar_fg_color=NAV)
        self._list_frame.pack(fill="both", expand=True, padx=8, pady=(0,8))

        # Bouton nouvelle note
        GBtn(list_card, "➕  Nouvelle intervention",
             command=self._new_note, color=ACCENT3, height=38
             ).pack(fill="x", padx=10, pady=(0,12))

        # ── Éditeur ───────────────────────────────────────────────
        edit_card = Card(main_cols)
        edit_card.grid(row=0, column=1, padx=6, sticky="nsew")
        ctk.CTkLabel(edit_card, text="✏️  Détails de l'intervention",
                     font=T_SUB, text_color=ACCENT3).pack(anchor="w", padx=14, pady=(12,6))

        fields_row = ctk.CTkFrame(edit_card, fg_color="transparent")
        fields_row.pack(fill="x", padx=12, pady=4)
        fields_row.columnconfigure(0,weight=1); fields_row.columnconfigure(1,weight=1)

        self._n_client = ctk.CTkEntry(fields_row, placeholder_text="Nom du client",
            font=T_BODY, height=38, fg_color=CARD2, border_color=BORDER)
        self._n_client.grid(row=0,column=0,padx=4,pady=4,sticky="ew")

        self._n_date = ctk.CTkEntry(fields_row, placeholder_text="Date",
            font=T_BODY, height=38, fg_color=CARD2, border_color=BORDER)
        self._n_date.grid(row=0,column=1,padx=4,pady=4,sticky="ew")
        self._n_date.insert(0, datetime.now().strftime("%d/%m/%Y"))

        self._n_device = ctk.CTkEntry(edit_card, placeholder_text="Appareil / Modèle",
            font=T_BODY, height=38, fg_color=CARD2, border_color=BORDER)
        self._n_device.pack(fill="x", padx=12, pady=4)

        ctk.CTkLabel(edit_card, text="📝  Notes d'intervention :",
                     font=T_SMALL, text_color=FG2).pack(anchor="w", padx=14, pady=(4,0))
        self._n_text = ctk.CTkTextbox(edit_card, height=200, font=T_MONO,
                                       fg_color=CARD2, border_width=1,
                                       border_color=BORDER, corner_radius=8)
        self._n_text.pack(fill="both", expand=True, padx=12, pady=(4,8))

        # Statut
        status_row = ctk.CTkFrame(edit_card, fg_color="transparent")
        status_row.pack(fill="x", padx=12, pady=(0,4))
        ctk.CTkLabel(status_row, text="Statut :",
                     font=T_SMALL, text_color=FG2).pack(side="left", padx=4)
        self._n_status = ctk.CTkOptionMenu(status_row,
            values=["✅ Terminée","⏳ En cours","🔄 Suivi nécessaire","❌ Annulée"],
            font=T_BODY, width=200, height=34,
            fg_color=CARD2, button_color=ACCENT3)
        self._n_status.pack(side="left", padx=4)

        # Prix
        self._n_price = ctk.CTkEntry(status_row, placeholder_text="Montant €",
            font=T_BODY, height=34, width=120, fg_color=CARD2, border_color=BORDER)
        self._n_price.pack(side="left", padx=6)

        # Boutons sauvegarde
        btn_row = ctk.CTkFrame(edit_card, fg_color="transparent")
        btn_row.pack(fill="x", padx=12, pady=(4,12))
        GBtn(btn_row, "💾  Sauvegarder",
             command=self._save_note, color=ACCENT3, height=40
             ).pack(side="left", padx=4, fill="x", expand=True)
        GBtn(btn_row, "🗑️  Supprimer",
             command=self._delete_note, color=RED, height=40
             ).pack(side="left", padx=4)
        GBtn(btn_row, "📤  Exporter TXT",
             command=self._export_note, color=CARD2, height=40
             ).pack(side="left", padx=4)

        self._load()
        self._refresh_list()

    def _refresh_list(self):
        for w in self._list_frame.winfo_children(): w.destroy()
        q = self._search_v.get().lower()
        for i, note in enumerate(self._notes):
            if q and q not in note.get("client","").lower() and q not in note.get("text","").lower():
                continue
            status = note.get("status","")
            color = ACCENT if "Terminée" in status else WARN if "cours" in status else ACCENT3
            f = ctk.CTkFrame(self._list_frame, fg_color=HOVER, corner_radius=8)
            f.pack(fill="x", pady=2)
            ctk.CTkLabel(f, text=note.get("client","—"),
                         font=T_SUB, text_color=color, anchor="w"
                         ).pack(anchor="w", padx=10, pady=(6,0))
            ctk.CTkLabel(f,
                text=f"{note.get('date','?')}  •  {note.get('device','?')}  •  {status}",
                font=T_MICRO, text_color=FG3, anchor="w"
                ).pack(anchor="w", padx=10, pady=(0,6))
            f.bind("<Button-1>", lambda e, idx=i: self._select(idx))
            for child in f.winfo_children():
                child.bind("<Button-1>", lambda e, idx=i: self._select(idx))

    def _select(self, idx):
        self._selected_idx = idx
        note = self._notes[idx]
        # Remplir les champs
        for widget, key in [
            (self._n_client, "client"),
            (self._n_date,   "date"),
            (self._n_device, "device"),
            (self._n_price,  "price"),
        ]:
            widget.delete(0, "end")
            widget.insert(0, note.get(key, ""))
        self._n_text.delete("1.0","end")
        self._n_text.insert("end", note.get("text",""))
        if note.get("status"):
            self._n_status.set(note["status"])

    def _new_note(self):
        self._selected_idx = None
        for w in [self._n_client, self._n_date, self._n_device, self._n_price]:
            w.delete(0, "end")
        self._n_date.insert(0, datetime.now().strftime("%d/%m/%Y"))
        self._n_text.delete("1.0","end")
        self._n_status.set("⏳ En cours")

    def _save_note(self):
        note = {
            "client": self._n_client.get().strip() or "Client inconnu",
            "date":   self._n_date.get().strip() or datetime.now().strftime("%d/%m/%Y"),
            "device": self._n_device.get().strip(),
            "text":   self._n_text.get("1.0","end").strip(),
            "status": self._n_status.get(),
            "price":  self._n_price.get().strip(),
            "saved":  datetime.now().strftime("%d/%m/%Y %H:%M"),
        }
        if self._selected_idx is not None:
            self._notes[self._selected_idx] = note
        else:
            self._notes.insert(0, note)
        self._save(); self._refresh_list()
        messagebox.showinfo("Sauvegardé", "Intervention sauvegardée !")

    def _delete_note(self):
        if self._selected_idx is None: return
        if not messagebox.askyesno("Supprimer","Supprimer cette intervention ?"): return
        self._notes.pop(self._selected_idx)
        self._selected_idx = None
        self._save(); self._refresh_list(); self._new_note()

    def _export_note(self):
        if self._selected_idx is None:
            messagebox.showinfo("Info","Sélectionnez d'abord une intervention")
            return
        note = self._notes[self._selected_idx]
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(
            title="Exporter",
            defaultextension=".txt",
            initialfile=f"note_{note.get('client','client')}_{note.get('date','').replace('/','')}.txt",
            filetypes=[("Texte","*.txt")])
        if not path: return
        with open(path,"w",encoding="utf-8") as f:
            f.write(f"CLIENT   : {note.get('client','')}\n")
            f.write(f"DATE     : {note.get('date','')}\n")
            f.write(f"APPAREIL : {note.get('device','')}\n")
            f.write(f"STATUT   : {note.get('status','')}\n")
            f.write(f"MONTANT  : {note.get('price','')}\n")
            f.write(f"\nNOTES :\n{note.get('text','')}\n")
        os.startfile(path)

    def on_show(self):
        self._load(); self._refresh_list()


# ══════════════════════════════════════════════════════════════════
#  MODULE : TEST DE VITESSE RÉSEAU
# ══════════════════════════════════════════════════════════════════
class SpeedTestPage(Page):
    """Test de vitesse réseau — download, upload, ping, jitter"""

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._running = False
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Test de Vitesse Réseau", "📶", color=ACCENT).pack(side="left")

        # ── Jauges ────────────────────────────────────────────────
        gauge_card = Card(self); gauge_card.pack(fill="x", padx=26, pady=6)
        ctk.CTkLabel(gauge_card, text="📊  Résultats en temps réel",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(14,8))
        g_row = ctk.CTkFrame(gauge_card, fg_color="transparent")
        g_row.pack(fill="x", padx=10, pady=(0,16))
        g_row.columnconfigure(0,weight=1); g_row.columnconfigure(1,weight=1)
        g_row.columnconfigure(2,weight=1); g_row.columnconfigure(3,weight=1)

        self._g_down  = CircleGauge(g_row, label="Download", color=ACCENT,  size=130, thickness=13)
        self._g_up    = CircleGauge(g_row, label="Upload",   color=ACCENT3, size=130, thickness=13)
        self._g_ping  = CircleGauge(g_row, label="Ping (ms)",color=GREEN,   size=130, thickness=13)
        self._g_jitter= CircleGauge(g_row, label="Jitter",   color=WARN,    size=130, thickness=13)
        for i, g in enumerate([self._g_down,self._g_up,self._g_ping,self._g_jitter]):
            g.grid(row=0, column=i, padx=12, pady=8)

        # Résultats chiffrés
        res_card = Card(self); res_card.pack(fill="x", padx=26, pady=6)
        res_row = ctk.CTkFrame(res_card, fg_color="transparent")
        res_row.pack(fill="x", padx=16, pady=14)
        self._lbl_down  = self._big_result(res_row, "⬇️  Download", ACCENT,  0)
        self._lbl_up    = self._big_result(res_row, "⬆️  Upload",   ACCENT3, 1)
        self._lbl_ping  = self._big_result(res_row, "🏓  Ping",     GREEN,   2)
        self._lbl_jitter= self._big_result(res_row, "〰️  Jitter",   WARN,    3)
        for i in range(4): res_row.columnconfigure(i, weight=1)

        # Bouton lancer
        btn_card = Card(self); btn_card.pack(fill="x", padx=26, pady=6)
        btn_inner = ctk.CTkFrame(btn_card, fg_color="transparent")
        btn_inner.pack(fill="x", padx=16, pady=14)

        self._btn_start = GBtn(btn_inner, "🚀  Lancer le test de vitesse",
                                command=self._start_test,
                                color=ACCENT, width=280, height=52)
        self._btn_start.configure(font=("Segoe UI",14,"bold"))
        self._btn_start.pack(side="left", padx=8)

        GBtn(btn_inner, "🌐  Speedtest.net",
             command=lambda: os.startfile("https://www.speedtest.net"),
             color=CARD2, width=180, height=52).pack(side="left", padx=8)

        GBtn(btn_inner, "🌐  Fast.com",
             command=lambda: os.startfile("https://fast.com"),
             color=CARD2, width=180, height=52).pack(side="left", padx=8)

        # Barre progression + statut
        self._prog = ctk.CTkProgressBar(self, height=10, fg_color=BORDER,
                                         progress_color=ACCENT, corner_radius=5)
        self._prog.pack(fill="x", padx=26, pady=4)
        self._prog.set(0)
        self._status_lbl = ctk.CTkLabel(self, text="Prêt — Cliquez sur Lancer le test",
                                         font=T_BODY, text_color=FG2)
        self._status_lbl.pack(pady=4)

        # Log terminal
        self._con = Terminal(self, height=220)
        self._con.pack(fill="x", padx=26, pady=(8,26))
        self._con.write("📶 Prêt pour le test de vitesse réseau")
        self._con.write("   Méthode : téléchargement de fichiers tests vers des serveurs publics")

    def _big_result(self, parent, label, color, col):
        f = ctk.CTkFrame(parent, fg_color=CARD2, corner_radius=12)
        f.grid(row=0, column=col, padx=6, sticky="ew", ipady=10)
        ctk.CTkLabel(f, text=label, font=T_SMALL, text_color=FG2).pack()
        lbl = ctk.CTkLabel(f, text="-- Mbps", font=("Segoe UI",20,"bold"),
                           text_color=color)
        lbl.pack()
        return lbl

    def _start_test(self):
        if self._running: return
        self._running = True
        self._btn_start.configure(text="⏳  Test en cours...", state="disabled")
        # Reset gauges
        for g in [self._g_down,self._g_up,self._g_ping,self._g_jitter]:
            g.set_value(0,"--")
        for lbl in [self._lbl_down,self._lbl_up,self._lbl_ping,self._lbl_jitter]:
            lbl.configure(text="...")
        self._prog.set(0)
        threading.Thread(target=self._do_test, daemon=True).start()

    def _do_test(self):
        self._status("🔍 Vérification de la connexion internet...")
        self._prog_set(0.05)

        # Test ping vers plusieurs serveurs
        ping_results = []
        servers = [("8.8.8.8","Google DNS"),("1.1.1.1","Cloudflare"),("9.9.9.9","Quad9")]
        for ip, name in servers:
            t0 = time.time()
            try:
                socket.setdefaulttimeout(3)
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.connect((ip, 80)); s.close()
                ms = (time.time()-t0)*1000
                ping_results.append(ms)
                self._con.write(f"  Ping {name}: {ms:.0f} ms")
            except: self._con.write(f"  Ping {name}: TIMEOUT")
        self._prog_set(0.2)

        avg_ping = sum(ping_results)/len(ping_results) if ping_results else 999
        jitter   = max(ping_results)-min(ping_results) if len(ping_results)>1 else 0

        # Score ping (0ms=100, 200ms=0)
        ping_score = max(0, 100 - avg_ping/2)
        self.after(0, lambda: (
            self._g_ping.set_value(ping_score, f"{avg_ping:.0f}"),
            self._g_jitter.set_value(max(0,100-jitter*2), f"{jitter:.0f}"),
            self._lbl_ping.configure(text=f"{avg_ping:.0f} ms"),
            self._lbl_jitter.configure(text=f"{jitter:.0f} ms")))

        self._status("⬇️  Test Download...")
        self._prog_set(0.3)

        # Test download — télécharge un fichier test depuis des CDN publics
        dl_speed = self._test_download()
        dl_score = min(100, dl_speed/10*100)  # 1000 Mbps = 100%
        self.after(0, lambda: (
            self._g_down.set_value(dl_score, f"{dl_speed:.1f}"),
            self._lbl_down.configure(text=f"{dl_speed:.1f} Mbps")))
        self._prog_set(0.65)

        self._status("⬆️  Test Upload...")

        # Estimation upload (simulée via envoi de données)
        up_speed = self._test_upload()
        up_score = min(100, up_speed/10*100)
        self.after(0, lambda: (
            self._g_up.set_value(up_score, f"{up_speed:.1f}"),
            self._lbl_up.configure(text=f"{up_speed:.1f} Mbps")))
        self._prog_set(1.0)

        self._status(
            f"✅  Test terminé — ⬇️{dl_speed:.1f} Mbps  ⬆️{up_speed:.1f} Mbps  🏓{avg_ping:.0f}ms")
        self._con.write_sep()
        self._con.write(f"RÉSULTATS FINAUX:")
        self._con.write(f"  Download : {dl_speed:.2f} Mbps")
        self._con.write(f"  Upload   : {up_speed:.2f} Mbps")
        self._con.write(f"  Ping     : {avg_ping:.0f} ms")
        self._con.write(f"  Jitter   : {jitter:.0f} ms")

        # Appréciation
        if dl_speed > 100: note = "🏆 Excellente connexion !"
        elif dl_speed > 30: note = "✅ Bonne connexion"
        elif dl_speed > 10: note = "⚠️ Connexion correcte"
        else: note = "❌ Connexion lente — vérifiez votre réseau"
        self._con.write(f"  Note     : {note}")

        self.after(0, lambda: self._btn_start.configure(
            text="🚀  Lancer le test de vitesse", state="normal"))
        self._running = False

    def _test_download(self):
        """Mesure la vitesse de download en téléchargeant depuis CDN publics"""
        test_urls = [
            "http://speedtest.ftp.otenet.gr/files/test10Mb.db",
            "http://ipv4.download.thinkbroadband.com/5MB.zip",
            "http://download.thinkbroadband.com/1MB.zip",
        ]
        for url in test_urls:
            try:
                t0 = time.time()
                req = urllib.request.urlopen(url, timeout=10)
                data = req.read(5*1024*1024)  # Max 5 Mo
                elapsed = time.time()-t0
                if elapsed > 0.1 and len(data) > 0:
                    mbps = (len(data)*8/1024/1024) / elapsed
                    self._con.write(f"  Download test: {len(data)/1024:.0f} Ko en {elapsed:.2f}s = {mbps:.2f} Mbps")
                    return mbps
            except Exception as e:
                self._con.write(f"  Serveur non accessible: {e}")
                continue
        # Fallback: test simple avec un petit fichier
        try:
            t0 = time.time()
            urllib.request.urlopen("https://www.google.com", timeout=5)
            elapsed = time.time()-t0
            return max(1.0, 100.0/(elapsed*1000))
        except: return 0.0

    def _test_upload(self):
        """Estimation upload via envoi HTTP POST"""
        try:
            import urllib.request as ur
            data = os.urandom(512*1024)  # 512 Ko de données aléatoires
            t0 = time.time()
            req = ur.Request("https://httpbin.org/post",
                             data=data, method="POST")
            req.add_header("Content-Type", "application/octet-stream")
            ur.urlopen(req, timeout=10)
            elapsed = time.time()-t0
            if elapsed > 0.1:
                mbps = (len(data)*8/1024/1024) / elapsed
                self._con.write(f"  Upload test: 512 Ko en {elapsed:.2f}s = {mbps:.2f} Mbps")
                return mbps
        except Exception as e:
            self._con.write(f"  Upload test: estimation uniquement ({e})")
            return 0.0
        return 0.0

    def _status(self, msg):
        self.after(0, lambda: self._status_lbl.configure(text=msg))
    def _prog_set(self, v):
        self.after(0, lambda: self._prog.set(v))


# ══════════════════════════════════════════════════════════════════
#  MODULE : GESTIONNAIRE MOTS DE PASSE WIFI
# ══════════════════════════════════════════════════════════════════
class WifiPage(Page):
    """Affiche et gère tous les profils WiFi et leurs mots de passe"""

    def __init__(self, p, app, **kw):
        super().__init__(p, app, **kw)
        self._profiles = []
        self._build()

    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.pack(fill="x", padx=26, pady=(18,14))
        SecTitle(hdr, "Gestionnaire WiFi", "📶", color=ACCENT).pack(
            side="left", fill="x", expand=True)
        GBtn(hdr, "🔄  Scanner les profils",
             command=self.on_show).pack(side="right", padx=4)
        GBtn(hdr, "📤  Tout exporter",
             command=self._export_all, color=ACCENT2).pack(side="right", padx=4)

        # Avertissement
        warn = ctk.CTkFrame(self, fg_color="#0A1000", corner_radius=10,
                            border_width=1, border_color=ACCENT)
        warn.pack(fill="x", padx=26, pady=(0,10))
        ctk.CTkLabel(warn,
            text="ℹ️  Ces informations sont celles de VOTRE PC — usage légitime uniquement (récupération de vos propres mots de passe)",
            font=T_SMALL, text_color=ACCENT).pack(pady=8, padx=14)

        # Réseau actuel
        curr = Card(self); curr.pack(fill="x", padx=26, pady=(0,8))
        ctk.CTkLabel(curr, text="📡  Connexion actuelle",
                     font=T_SUB, text_color=ACCENT).pack(anchor="w", padx=16, pady=(12,6))
        self._curr_lbl = ctk.CTkLabel(curr, text="Chargement...",
                                       font=T_BODY, text_color=FG2)
        self._curr_lbl.pack(anchor="w", padx=16, pady=(0,12))

        # Grille des profils
        ctk.CTkLabel(self, text="📋  Tous les profils WiFi enregistrés",
                     font=T_SUB, text_color=FG2).pack(anchor="w", padx=26, pady=(6,4))
        self._grid = ctk.CTkScrollableFrame(self, height=380,
                                             fg_color=CARD, corner_radius=12,
                                             border_width=1, border_color=BORDER,
                                             scrollbar_fg_color=NAV)
        self._grid.pack(fill="x", padx=26, pady=(0,20))

        self.on_show()

    def on_show(self):
        threading.Thread(target=self._scan, daemon=True).start()

    def _scan(self):
        # Réseau actuel
        try:
            out = run_cmd(["netsh","wlan","show","interfaces"], timeout=8)
            import re
            ssid = re.search(r"SSID\s+:\s+(.+)", out)
            signal = re.search(r"Signal\s+:\s+(.+)", out)
            curr = f"📶  {ssid.group(1).strip()}" if ssid else "Non connecté"
            if signal: curr += f"  —  Signal : {signal.group(1).strip()}"
            self.after(0, lambda: self._curr_lbl.configure(text=curr))
        except: pass

        # Tous les profils
        try:
            out = run_cmd(["netsh","wlan","show","profiles"], timeout=10)
            import re
            profiles = re.findall(r"Profil Tous les utilisateurs\s*:\s*(.+)", out)
            if not profiles:
                profiles = re.findall(r"All User Profile\s*:\s*(.+)", out)
            self._profiles = []
            for name in profiles:
                name = name.strip()
                details = run_cmd(["netsh","wlan","show","profile",
                                   f"name={name}","key=clear"], timeout=8)
                pwd_match = re.search(r"Contenu de la clé\s*:\s*(.+)", details)
                if not pwd_match:
                    pwd_match = re.search(r"Key Content\s*:\s*(.+)", details)
                pwd = pwd_match.group(1).strip() if pwd_match else None

                auth_match = re.search(r"Authentification\s*:\s*(.+)", details)
                auth = auth_match.group(1).strip() if auth_match else "?"

                self._profiles.append({
                    "name": name, "password": pwd, "auth": auth
                })
            self.after(0, self._fill_grid)
        except Exception as e:
            self.after(0, lambda: self._fill_error(str(e)))

    def _fill_grid(self):
        for w in self._grid.winfo_children(): w.destroy()
        if not self._profiles:
            ctk.CTkLabel(self._grid, text="Aucun profil WiFi trouvé",
                         font=T_BODY, text_color=FG3).pack(pady=20)
            return
        self._grid.columnconfigure(0,weight=1); self._grid.columnconfigure(1,weight=1)
        for i, profile in enumerate(self._profiles):
            card = ctk.CTkFrame(self._grid, fg_color=CARD2, corner_radius=10)
            card.grid(row=i//2, column=i%2, padx=6, pady=4, sticky="ew")
            self._grid.columnconfigure(i%2, weight=1)

            # En-tête WiFi
            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=12, pady=(10,4))
            ctk.CTkLabel(top, text="📶", font=("Segoe UI",22),
                         text_color=ACCENT).pack(side="left")
            ctk.CTkLabel(top, text=profile["name"],
                         font=T_SUB, text_color=FG,
                         anchor="w").pack(side="left", padx=8, fill="x", expand=True)

            # Auth
            ctk.CTkLabel(card, text=f"Authentification : {profile['auth']}",
                         font=T_MICRO, text_color=FG3).pack(anchor="w", padx=14)

            # Mot de passe
            pwd_frame = ctk.CTkFrame(card, fg_color=HOVER, corner_radius=8)
            pwd_frame.pack(fill="x", padx=12, pady=(6,4))

            if profile["password"]:
                # Entrée avec mot de passe masqué/visible
                pwd_var = ctk.StringVar(value=profile["password"])
                show_var = ctk.BooleanVar(value=False)
                pwd_entry = ctk.CTkEntry(pwd_frame, textvariable=pwd_var,
                                          show="●", font=T_MONO, height=32,
                                          fg_color="transparent", border_width=0,
                                          state="readonly")
                pwd_entry.pack(side="left", fill="x", expand=True, padx=8)

                def toggle_show(e=pwd_entry, sv=show_var, pv=pwd_var):
                    sv.set(not sv.get())
                    e.configure(show="" if sv.get() else "●")
                ctk.CTkButton(pwd_frame, text="👁️", width=32, height=28,
                              fg_color="transparent", hover_color=BORDER,
                              command=toggle_show).pack(side="right", padx=4)

                def copy_pwd(p=profile["password"]):
                    try:
                        r=tk.Tk(); r.withdraw()
                        r.clipboard_clear(); r.clipboard_append(p); r.destroy()
                    except: pass
                ctk.CTkButton(pwd_frame, text="📋", width=32, height=28,
                              fg_color="transparent", hover_color=BORDER,
                              command=copy_pwd).pack(side="right", padx=2)
            else:
                ctk.CTkLabel(pwd_frame, text="🔒  Pas de mot de passe (réseau ouvert ou protégé)",
                             font=T_SMALL, text_color=FG3).pack(padx=8, pady=6)

            ctk.CTkFrame(card, fg_color="transparent", height=4).pack()

    def _fill_error(self, err):
        for w in self._grid.winfo_children(): w.destroy()
        ctk.CTkLabel(self._grid,
            text=f"❌  Erreur : {err}\n\nVérifiez que vous avez les droits administrateur.",
            font=T_BODY, text_color=RED).pack(pady=20)

    def _export_all(self):
        if not self._profiles:
            messagebox.showinfo("Vide","Aucun profil à exporter"); return
        import tkinter.filedialog as fd
        path = fd.asksaveasfilename(
            title="Exporter les profils WiFi",
            defaultextension=".txt",
            initialfile=f"wifi_profiles_{datetime.now().strftime('%Y%m%d')}.txt",
            filetypes=[("Texte","*.txt")])
        if not path: return
        with open(path,"w",encoding="utf-8") as f:
            f.write("PROFILS WIFI — SOS INFO LUDO TECHNICIEN\n")
            f.write(f"Exporté le : {datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
            f.write("="*50+"\n\n")
            for p in self._profiles:
                f.write(f"SSID       : {p['name']}\n")
                f.write(f"Auth       : {p['auth']}\n")
                f.write(f"Password   : {p['password'] or 'Aucun'}\n")
                f.write("-"*40+"\n")
        messagebox.showinfo("Exporté",f"Sauvegardé :\n{path}")
        os.startfile(path)


# ══════════════════════════════════════════════════════════════════
#  APPLICATION PRINCIPALE TECHNICIEN
# ══════════════════════════════════════════════════════════════════
class TechApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.admin    = is_admin()
        self._pages   = {}
        self._navbtns = {}
        self._live    = True
        self.cur_page = "usb"
        self._setup()
        self._layout()
        self._build_pages()
        self._show("usb")
        threading.Thread(target=self._live_loop, daemon=True).start()

    def _setup(self):
        self.title("🔧 SOS INFO LUDO — TECHNICIEN v1.0")
        self.geometry("1440x920"); self.minsize(1100, 720)
        self.configure(fg_color=BG)
        self.protocol("WM_DELETE_WINDOW", self._quit)

    def _layout(self):
        self.sb = ctk.CTkFrame(self, width=262, fg_color=NAV, corner_radius=0)
        self.sb.pack(side="left", fill="y"); self.sb.pack_propagate(False)
        self._sidebar()
        right = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        right.pack(side="left", fill="both", expand=True)
        self._header(right)
        self.content = ctk.CTkFrame(right, fg_color=BG, corner_radius=0)
        self.content.pack(fill="both", expand=True)
        self._statusbar(right)

    def _sidebar(self):
        logo = ctk.CTkFrame(self.sb, fg_color=CARD, corner_radius=16,
                            border_width=1, border_color=ACCENT2)
        logo.pack(fill="x", padx=16, pady=(22,10))
        ctk.CTkLabel(logo, text="🔧", font=("Segoe UI",34),
                     text_color=ACCENT2).pack(pady=(14,2))
        ctk.CTkLabel(logo, text="SOS INFO LUDO", font=T_LOGO, text_color=FG).pack()
        ctk.CTkLabel(logo, text="TECHNICIEN  v1.0",
                     font=T_MICRO, text_color=ACCENT2).pack(pady=(0,12))

        bc = ACCENT if self.admin else WARN
        bt = "🔓  Administrateur" if self.admin else "🔒  Mode limité"
        ctk.CTkLabel(self.sb, text=bt, font=T_SMALL, text_color=bc).pack(pady=6)
        ctk.CTkFrame(self.sb, height=1, fg_color=BORDER).pack(fill="x", padx=18, pady=10)

        nav = [
            ("usb",      "💿", "Clé USB Bootable"),
            ("diag",     "🔍", "Diagnostic & Réparation"),
            ("recovery", "💾", "Récupération données"),
            ("drivers",  "🔌", "Drivers & MàJ"),
            ("nettools", "🌐", "Réseau avancé"),
            ("report",   "📄", "Rapport client PDF"),
            ("notes",    "📓", "Journal interventions"),
            ("speedtest","📶", "Test de vitesse"),
            ("wifi",     "🔑", "Profils WiFi"),
            ("about",    "ℹ️", "À propos"),
        ]
        for pid, icon, lbl in nav:
            btn = ctk.CTkButton(self.sb, text=f"  {icon}  {lbl}",
                font=T_NAV, anchor="w", height=46,
                fg_color="transparent", text_color=NAV_FG,
                hover_color=NAV_ACT, corner_radius=10,
                command=lambda p=pid: self._show(p))
            btn.pack(fill="x", padx=12, pady=2)
            self._navbtns[pid] = btn

        ctk.CTkFrame(self.sb, fg_color="transparent").pack(fill="both", expand=True)
        ctk.CTkFrame(self.sb, height=1, fg_color=BORDER).pack(fill="x", padx=18, pady=8)
        ctk.CTkLabel(self.sb, text="SOS INFO LUDO  ©  2025  |  TECH",
                     font=T_MICRO, text_color=FG3).pack(pady=(0,16))

    def _header(self, parent):
        hdr = ctk.CTkFrame(parent, height=64, fg_color=PANEL, corner_radius=0)
        hdr.pack(fill="x"); hdr.pack_propagate(False)
        ctk.CTkFrame(hdr, height=4, fg_color=ACCENT2, corner_radius=0).pack(side="bottom", fill="x")
        self.hdr_title = ctk.CTkLabel(hdr, text="", font=T_TITLE, text_color=FG)
        self.hdr_title.pack(side="left", padx=28)
        stats_f = ctk.CTkFrame(hdr, fg_color="transparent")
        stats_f.pack(side="right", padx=20)
        self.hdr_clock = ctk.CTkLabel(stats_f, text="", font=T_MONO, text_color=FG2)
        self.hdr_clock.pack(anchor="e")
        self.hdr_host = ctk.CTkLabel(stats_f, text="", font=T_MONO_S, text_color=FG3)
        self.hdr_host.pack(anchor="e")
        self._tick()

    def _tick(self):
        self.hdr_clock.configure(text="🕐  "+datetime.now().strftime("%d/%m/%Y   %H:%M:%S"))
        self.hdr_host.configure(text=f"🖥️  {platform.node()}  |  {'Admin ✅' if self.admin else 'Limité ⚠️'}")
        self.after(1000, self._tick)

    def _statusbar(self, parent):
        sb = ctk.CTkFrame(parent, height=32, fg_color=NAV, corner_radius=0)
        sb.pack(side="bottom", fill="x"); sb.pack_propagate(False)
        self.status_lbl = ctk.CTkLabel(sb, text="  ✅  Prêt",
                                        font=T_SMALL, text_color=FG2)
        self.status_lbl.pack(side="left", padx=12)
        ctk.CTkLabel(sb, text="SOS INFO LUDO  ©  2025  |  TECHNICIEN v1.0",
                     font=T_MICRO, text_color=FG3).pack(side="right", padx=16)
        self.mini_ram = ctk.CTkLabel(sb, text="RAM: --%", font=T_MONO_S, text_color=FG3)
        self.mini_ram.pack(side="right", padx=10)
        self.mini_cpu = ctk.CTkLabel(sb, text="CPU: --%", font=T_MONO_S, text_color=FG3)
        self.mini_cpu.pack(side="right", padx=8)

    def set_status(self, msg, kind="ok"):
        m = {"ok":("✅",ACCENT),"run":("⏳",WARN),"err":("❌",RED)}
        ico, col = m.get(kind, ("✅", FG2))
        self.status_lbl.configure(text=f"  {ico}  {msg}", text_color=col)

    def _build_pages(self):
        for pid, Cls in [
            ("usb",       USBPage),
            ("diag",      DiagPage),
            ("recovery",  RecoveryPage),
            ("drivers",   DriversPage),
            ("nettools",  NetToolsPage),
            ("report",    TechReportPage),
            ("notes",     NotesPage),
            ("speedtest", SpeedTestPage),
            ("wifi",      WifiPage),
            ("about",     AboutTechPage),
        ]:
            try:
                frm = Cls(self.content, app=self, fg_color=BG)
                self._pages[pid] = frm
            except Exception as e:
                frm = ctk.CTkFrame(self.content, fg_color=BG)
                ctk.CTkLabel(frm, text=f"⚠️  Erreur '{pid}':\n{e}",
                             font=T_BODY, text_color=RED).pack(pady=60)
                self._pages[pid] = frm

    def _show(self, pid):
        for p in self._pages.values(): p.pack_forget()
        for b in self._navbtns.values(): b.configure(fg_color="transparent", text_color=NAV_FG)
        if pid in self._pages: self._pages[pid].pack(fill="both", expand=True)
        if pid in self._navbtns:
            self._navbtns[pid].configure(fg_color=NAV_ACT, text_color=NAV_AFG)
        self.cur_page = pid
        titles = {
            "usb":       "💿  Création Clé USB Bootable",
            "diag":      "🔍  Diagnostic & Réparation Windows",
            "recovery":  "💾  Récupération de Données",
            "drivers":   "🔌  Drivers & Mises à jour",
            "nettools":  "🌐  Outils Réseau Avancés",
            "report":    "📄  Rapport Client PDF",
            "notes":     "📓  Journal d'Interventions",
            "speedtest": "📶  Test de Vitesse Réseau",
            "wifi":      "🔑  Gestionnaire Profils WiFi",
            "about":     "ℹ️   À propos — TECHNICIEN",
        }
        self.hdr_title.configure(text=titles.get(pid, pid))
        try:
            if hasattr(self._pages.get(pid), "on_show"):
                self._pages[pid].on_show()
        except: pass

    def _live_loop(self):
        while self._live:
            try:
                if HAS_PSUTIL:
                    cpu = psutil.cpu_percent(interval=1)
                    ram = psutil.virtual_memory().percent
                    def col(v): return ACCENT if v<50 else WARN if v<80 else RED
                    self.after(0, lambda c=cpu, r=ram: (
                        self.mini_cpu.configure(text=f"CPU: {c:.0f}%", text_color=col(c)),
                        self.mini_ram.configure(text=f"RAM: {r:.0f}%", text_color=col(r))))
                else: time.sleep(2)
            except: time.sleep(2)

    def _quit(self):
        self._live = False; self.destroy()

# ══════════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ══════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # Splash d'accès technicien
    splash = SplashTech()
    splash.mainloop()

    if not splash.confirmed:
        sys.exit(0)

    # Demander les droits admin
    if not is_admin():
        try:
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable,
                " ".join([f'"{a}"' for a in sys.argv]), None, 1)
            sys.exit(0)
        except: pass

    app = TechApp()
    app.mainloop()
