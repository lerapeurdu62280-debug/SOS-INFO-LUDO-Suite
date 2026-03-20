"""
Build script corrigé — SOS INFO LUDO
Utilise 'python -m PyInstaller' → pas d'erreur WinError 2
Fichier unique → pas d'erreur 'No module named pages'
"""
import subprocess, sys, os

APP  = "SOS_INFO_LUDO_Optimizer"
MAIN = "main.py"

def build():
    print("="*62)
    print("  ⚡ SOS INFO LUDO — Build .exe (fichier unique)")
    print("="*62)

    # 1. Dépendances
    print("\n[1/3] Installation dépendances...")
    for pkg in ["customtkinter","psutil","Pillow","pyinstaller"]:
        subprocess.run([sys.executable,"-m","pip","install",pkg,"-q"],check=False)
    print("      ✅ OK")

    # 2. Vérif PyInstaller
    r=subprocess.run([sys.executable,"-m","PyInstaller","--version"],
                     capture_output=True,text=True)
    if r.returncode!=0:
        print("❌ PyInstaller introuvable. Essayez: pip install pyinstaller")
        input("Entrée pour quitter..."); return
    print(f"      PyInstaller {r.stdout.strip()} ✅")

    # 3. Chemin customtkinter
    try:
        import customtkinter
        ctk_path=os.path.dirname(customtkinter.__file__)
    except: ctk_path=None

    # 4. Commande (FICHIER UNIQUE — pas de dossier pages/)
    print("\n[2/3] Compilation...")
    cmd=[sys.executable,"-m","PyInstaller",
         "--onefile","--windowed",
         f"--name={APP}","--clean","--noconfirm",
         "--hidden-import","customtkinter",
         "--hidden-import","psutil",
         "--hidden-import","PIL",
         "--hidden-import","PIL._tkinter_finder",
         "--hidden-import","winreg",
    ]
    if ctk_path and os.path.isdir(ctk_path):
        cmd+=["--add-data",f"{ctk_path};customtkinter/"]
    cmd.append(MAIN)

    os.chdir(os.path.dirname(os.path.abspath(MAIN)))
    result=subprocess.run(cmd)

    # 5. Résultat
    print("\n"+"="*62)
    exe=os.path.join("dist",f"{APP}.exe")
    if result.returncode==0 and os.path.exists(exe):
        mb=os.path.getsize(exe)/1024**2
        print(f"[3/3] ✅ SUCCÈS !")
        print(f"  📦 {os.path.abspath(exe)}")
        print(f"  📏 {mb:.1f} Mo")
        print("\n  💡 Lancez le .exe en ADMINISTRATEUR")
        os.startfile(os.path.abspath("dist"))
    else:
        print("[3/3] ❌ Erreur. Causes fréquentes:")
        print("  • Python 3.14 → utilisez Python 3.11/3.12")
        print("  • Anti-virus → désactivez temporairement")
    print("="*62)
    input("\nEntrée pour quitter...")

if __name__=="__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    build()
