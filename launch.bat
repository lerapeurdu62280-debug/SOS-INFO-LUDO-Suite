@echo off
title SOS INFO LUDO — Windows Optimizer
color 0B

echo  ⚡ Lancement de SOS INFO LUDO - Windows Optimizer...
echo.

:: Verifier Python
python --version >nul 2>&1
if errorlevel 1 (
    echo  ❌ Python n'est pas installe ou pas dans le PATH.
    echo     Telecharge Python sur https://python.org
    pause
    exit /b 1
)

:: Lancer en admin si possible
net session >nul 2>&1
if errorlevel 1 (
    echo  ⚠️  Relancement en administrateur...
    powershell -Command "Start-Process python -ArgumentList 'main.py' -Verb RunAs"
) else (
    python main.py
)
