@echo off
title SOS INFO LUDO — Installation
color 0B
echo.
echo  ============================================================
echo   SOS INFO LUDO — Windows Optimizer v2.0
echo   Installation des dependances
echo  ============================================================
echo.

:: Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ERREUR : Python n'est pas installe ou pas dans le PATH.
    echo  Telechargez Python 3.11 ou 3.12 sur https://python.org
    echo  IMPORTANT : Cochez "Add Python to PATH" lors de l'install !
    pause
    exit /b 1
)

echo  Python detecte :
python --version
echo.

echo [1/5] Mise a jour de pip...
python -m pip install --upgrade pip -q
echo       OK

echo [2/5] Installation de customtkinter...
python -m pip install customtkinter -q
echo       OK

echo [3/5] Installation de psutil...
python -m pip install psutil -q
echo       OK

echo [4/5] Installation de Pillow et GPUtil...
python -m pip install Pillow GPUtil -q
echo       OK

echo [5/5] Installation de PyInstaller...
python -m pip install pyinstaller -q
echo       OK

echo.
echo  ============================================================
echo   Installation terminee !
echo  ============================================================
echo.
echo  Pour lancer l'application :
echo    double-cliquez sur launch.bat
echo    ou : python main.py
echo.
echo  Pour compiler en .exe :
echo    python build_exe.py
echo.
echo  NOTE : Python 3.11 ou 3.12 recommande.
echo         Python 3.14 peut causer des problemes avec PyInstaller.
echo.
pause
