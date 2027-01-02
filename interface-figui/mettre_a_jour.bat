@echo off
REM Double-clic pour recuperer les nouveautes de FigUI, puis reconstruire
cd /d "%~dp0"
if not exist figui\package.json (echo Lance d'abord demarrer.bat & pause & exit /b 1)
set VITE_FIGUI_LOCALE=fr
cd figui
git remote get-url upstream >nul 2>nul || git remote add upstream https://github.com/figamore/FigUI.git
git fetch upstream || goto echec
REM Nos corrections de textes sont retirees avant la fusion, puis remises
git checkout -- locales/fr.json || goto echec
for /f %%i in ('git rev-parse HEAD') do set AVANT=%%i
git merge --no-edit upstream/main
if errorlevel 1 (
  git merge --abort
  node ..\corrections-figui\appliquer.mjs
  echo.
  echo Conflit entre nos changements et ceux de FigUI : rien n'a ete modifie.
  pause
  exit /b 1
)
node ..\corrections-figui\appliquer.mjs || goto echec
call npm ci || goto echec
call npm run build || goto echec
echo.
echo FigUI est a jour. Essaie d'abord sur le simulateur.
echo Pour revenir en arriere : git reset --hard %AVANT%, puis npm ci, node ..\corrections-figui\appliquer.mjs et npm run build (dossier figui)
pause
exit /b 0

:echec
echo.
echo Une etape a echoue : lis le message juste au-dessus.
pause
exit /b 1
