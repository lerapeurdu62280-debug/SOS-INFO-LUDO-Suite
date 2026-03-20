@echo off
title SOS INFO LUDO — TECHNICIEN v1.0
color 0A
echo.
echo  ============================================================
echo   SOS INFO LUDO — TECHNICIEN v1.0
echo   Outil professionnel pour techniciens informatique
echo  ============================================================
echo.
python --version >nul 2>&1
if errorlevel 1 (echo Python non installe. & pause & exit)
echo  Installation des dependances...
python -m pip install customtkinter psutil -q
echo  Lancement en cours...
python technicien.py
