@echo off
REM Double-clic pour lancer l'interface CNC (installe les modules la premiere fois)
cd /d "%~dp0"
if not exist node_modules\three (
  echo Installation des modules, une seule fois...
  call npm install
)
start "" http://localhost:8000
node --disable-warning=ExperimentalWarning server.js
pause
