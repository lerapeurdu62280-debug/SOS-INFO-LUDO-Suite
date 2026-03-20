@echo off
title SOS INFO LUDO — Publication GitHub
color 0B
cd /d "%~dp0"

echo.
echo  ================================================================
echo   SOS INFO LUDO — Publication automatique sur GitHub
echo  ================================================================
echo.
echo  Ce script va publier vos fichiers sur GitHub.
echo  Assurez-vous d'avoir suivi le GUIDE_GITHUB.txt d'abord !
echo.

:: Verifier Git
git --version >nul 2>&1
if errorlevel 1 (
    echo  ERREUR : Git non installe.
    echo  Telechargez Git sur https://git-scm.com/download/win
    pause & exit /b 1
)
echo  Git detecte OK
echo.

:: Configurer l'identite Git (a faire une seule fois)
echo  [1/6] Configuration de votre identite Git...
git config --global user.name "SOS INFO LUDO"
git config --global user.email "votre-email@gmail.com"
echo       OK

echo.
echo  [2/6] Initialisation du depot Git local...
git init
echo       OK

echo.
echo  [3/6] Ajout de tous les fichiers...
git add .
echo       OK

echo.
echo  [4/6] Premier commit...
git commit -m "feat: SOS INFO LUDO Optimizer v3.0 + Technicien v1.0 - Publication initiale"
echo       OK

echo.
echo  [5/6] Connexion au depot GitHub distant...
echo  REMPLACEZ l'URL ci-dessous par l'URL de VOTRE depot GitHub !
echo  Format : https://github.com/lerapeurdu62280-debug/NOM-DU-DEPOT.git
echo.
set /p REPO_URL="Collez l'URL de votre depot GitHub : "
git remote add origin %REPO_URL%
echo       OK

echo.
echo  [6/6] Publication sur GitHub...
git branch -M main
git push -u origin main

echo.
echo  ================================================================
if %errorlevel% == 0 (
    echo   SUCCES ! Vos fichiers sont sur GitHub !
    echo   Visitez votre depot pour verifier.
) else (
    echo   Erreur lors du push.
    echo   Verifiez votre token GitHub dans le GUIDE_GITHUB.txt
)
echo  ================================================================
echo.
pause
