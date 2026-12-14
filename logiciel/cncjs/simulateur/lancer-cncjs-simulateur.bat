@echo off
rem Lance CNCjs avec le port virtuel SIMULATEUR (aucune machine reelle).
rem Prerequis : Node.js LTS et "npm install -g cncjs".
title CNCjs + simulateur FluidNC
set "NODE_OPTIONS=--require "%~dp0hook-simulateur.cjs""
start "" cmd /c "timeout /t 5 /nobreak >nul & start http://localhost:8000"
echo CNCjs demarre... le navigateur va s'ouvrir sur http://localhost:8000
echo Dans CNCjs : onglet Grbl, port SIMULATEUR, 115200, Open.
echo Fermer cette fenetre pour arreter CNCjs.
call cncjs --port 8000 %*
pause
