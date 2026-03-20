@echo off
title SOS INFO LUDO — Nettoyage + Rebuild
color 0B
cd /d "%~dp0"

echo.
echo ============================================================
echo   SOS INFO LUDO — Rebuild propre
echo ============================================================
echo.

:: Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERREUR: Python non installe. https://python.org
    pause & exit /b 1
)
echo Python OK: 
python --version

echo.
echo [1/5] Suppression des anciens fichiers de compilation...
if exist build    rmdir /s /q build
if exist dist     rmdir /s /q dist
if exist __pycache__ rmdir /s /q __pycache__
if exist "*.spec" del /q *.spec
echo       OK

echo.
echo [2/5] Suppression des anciens fichiers Python en conflit...
:: Supprimer TOUT sauf main.py et build_exe.py
if exist constants.py    del /q constants.py
if exist translations.py del /q translations.py
if exist widgets.py      del /q widgets.py
if exist system_info.py  del /q system_info.py
if exist cleaner.py      del /q cleaner.py
if exist optimizer.py    del /q optimizer.py
if exist network_tools.py del /q network_tools.py
if exist tweaks.py       del /q tweaks.py
if exist ui_components.py del /q ui_components.py
:: Supprimer le dossier pages s'il existe encore
if exist pages rmdir /s /q pages
echo       OK

echo.
echo [3/5] Installation des dependances...
python -m pip install customtkinter psutil Pillow pyinstaller --quiet
echo       OK

echo.
echo [4/5] Verification PyInstaller...
python -m PyInstaller --version
if errorlevel 1 (
    echo ERREUR: PyInstaller introuvable
    pause & exit /b 1
)

echo.
echo [5/5] Compilation (peut prendre 2-5 min)...
echo.

:: Trouver le chemin customtkinter
for /f "delims=" %%i in ('python -c "import customtkinter,os;print(os.path.dirname(customtkinter.__file__))"') do set CTK_PATH=%%i
echo       customtkinter: %CTK_PATH%

python -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name=SOS_INFO_LUDO_Optimizer ^
    --clean ^
    --noconfirm ^
    --add-data "%CTK_PATH%;customtkinter/" ^
    --hidden-import customtkinter ^
    --hidden-import psutil ^
    --hidden-import PIL ^
    --hidden-import PIL._tkinter_finder ^
    --hidden-import winreg ^
    main.py

echo.
echo ============================================================
if exist "dist\SOS_INFO_LUDO_Optimizer.exe" (
    echo   SUCCES !
    echo   Le .exe est dans : dist\SOS_INFO_LUDO_Optimizer.exe
    explorer dist
) else (
    echo   ECHEC — verifiez les erreurs ci-dessus
    echo   Si Python 3.14: installez Python 3.11 depuis python.org
)
echo ============================================================
echo.
pause
