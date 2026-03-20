@echo off
title SOS TECHNICIEN — Build .exe
color 0A
cd /d "%~dp0"

echo.
echo  ============================================================
echo   SOS INFO LUDO TECHNICIEN — Compilation .exe
echo  ============================================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo  ERREUR : Python non installe.
    echo  Telechargez Python 3.11 sur https://python.org
    pause & exit /b 1
)

echo  Python detecte :
python --version
echo.

echo [1/5] Nettoyage des anciens fichiers...
if exist build      rmdir /s /q build
if exist dist       rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
if exist "*.spec"   del /q *.spec
echo       OK

echo [2/5] Installation dependances...
python -m pip install customtkinter psutil Pillow pyinstaller -q
echo       OK

echo [3/5] Verification PyInstaller...
python -m PyInstaller --version
if errorlevel 1 (echo ERREUR PyInstaller & pause & exit /b 1)

echo [4/5] Recherche customtkinter...
for /f "delims=" %%i in ('python -c "import customtkinter,os;print(os.path.dirname(customtkinter.__file__))"') do set CTK=%%i
echo       customtkinter : %CTK%

echo [5/5] Compilation...
echo.

python -m PyInstaller ^
  --onefile ^
  --windowed ^
  --name=SOS_TECHNICIEN_v1 ^
  --clean --noconfirm ^
  --add-data "%CTK%;customtkinter/" ^
  --hidden-import customtkinter ^
  --hidden-import psutil ^
  --hidden-import PIL ^
  --hidden-import PIL._tkinter_finder ^
  --hidden-import winreg ^
  --hidden-import tkinter ^
  --hidden-import tkinter.ttk ^
  --hidden-import tkinter.filedialog ^
  --hidden-import urllib.request ^
  --hidden-import math ^
  technicien.py

echo.
echo  ============================================================
if exist "dist\SOS_TECHNICIEN_v1.exe" (
    echo   SUCCES !
    echo   dist\SOS_TECHNICIEN_v1.exe
    explorer dist
) else (
    echo   ECHEC — verifiez les erreurs ci-dessus
    echo   Conseil : utilisez Python 3.11 ou 3.12
)
echo  ============================================================
echo.
pause
