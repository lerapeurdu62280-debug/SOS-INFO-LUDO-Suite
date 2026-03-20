"""
BUILD SCRIPT — SOS INFO LUDO TECHNICIEN v1.0
Compile technicien.py en .exe avec PyInstaller
Utilise python -m PyInstaller (evite l'erreur WinError 2)
"""
import subprocess, sys, os

APP  = "SOS_TECHNICIEN_v1"
MAIN = "technicien.py"

def build():
    print("=" * 62)
    print("  SOS INFO LUDO — Build TECHNICIEN .exe")
    print("=" * 62)

    # 1. Dependances
    print("\n[1/3] Installation dependances...")
    for pkg in ["customtkinter", "psutil", "Pillow", "pyinstaller"]:
        subprocess.run([sys.executable, "-m", "pip", "install", pkg, "-q"], check=False)
    print("      OK")

    # 2. Verif PyInstaller
    r = subprocess.run([sys.executable, "-m", "PyInstaller", "--version"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("ERREUR: PyInstaller introuvable.")
        input("Entree pour quitter..."); return
    print(f"      PyInstaller {r.stdout.strip()} OK")

    # 3. Chemin customtkinter
    try:
        import customtkinter
        ctk_path = os.path.dirname(customtkinter.__file__)
        print(f"      customtkinter : {ctk_path}")
    except: ctk_path = None

    # 4. Compilation
    print("\n[2/3] Compilation en cours (2-5 min)...\n")

    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--onefile",
        "--windowed",
        f"--name={APP}",
        "--clean",
        "--noconfirm",
        "--hidden-import", "customtkinter",
        "--hidden-import", "psutil",
        "--hidden-import", "PIL",
        "--hidden-import", "PIL._tkinter_finder",
        "--hidden-import", "winreg",
        "--hidden-import", "tkinter",
        "--hidden-import", "tkinter.ttk",
        "--hidden-import", "tkinter.filedialog",
        "--hidden-import", "urllib.request",
        "--hidden-import", "hashlib",
        "--hidden-import", "json",
        "--hidden-import", "math",
    ]

    if ctk_path and os.path.isdir(ctk_path):
        cmd += ["--add-data", f"{ctk_path};customtkinter/"]

    cmd.append(MAIN)

    os.chdir(os.path.dirname(os.path.abspath(MAIN)))
    result = subprocess.run(cmd)

    # 5. Resultat
    print("\n" + "=" * 62)
    exe = os.path.join("dist", f"{APP}.exe")

    if result.returncode == 0 and os.path.exists(exe):
        mb = os.path.getsize(exe) / 1024**2
        print(f"[3/3]  SUCCES !")
        print(f"\n  Fichier : {os.path.abspath(exe)}")
        print(f"  Taille  : {mb:.1f} Mo")
        print(f"\n  Lancez TOUJOURS en ADMINISTRATEUR")
        os.startfile(os.path.abspath("dist"))
    else:
        print("[3/3]  ECHEC. Causes frequentes :")
        print("  - Python 3.14 -> utilisez Python 3.11/3.12")
        print("  - Antivirus   -> desactivez temporairement")

    print("=" * 62)
    input("\nEntree pour quitter...")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    build()
