@echo off
REM Double-clic pour lancer FigUI (installe tout la premiere fois : git et Node.js 22.13 ou plus)
cd /d "%~dp0"
where git >nul 2>nul || (echo Git manque : https://git-scm.com/download/win & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js manque : https://nodejs.org & pause & exit /b 1)
set VITE_FIGUI_LOCALE=fr
REM Adresse du depot FigUI : a remplacer par le fork quand il existe
set DEPOT_FIGUI=https://github.com/figamore/FigUI.git
REM Version de FigUI essayee avec notre passerelle
set VERSION_FIGUI=96861b1b2812517b55c70ff5977fc5cec99128e8

if not exist figui\package.json (
  echo Telechargement de FigUI, une seule fois...
  git clone %DEPOT_FIGUI% figui || goto echec
  git -C figui reset --hard %VERSION_FIGUI% || goto echec
)
if not exist figui\node_modules (
  echo Installation des modules de FigUI, une seule fois...
  pushd figui
  call npm ci || (popd & goto echec)
  popd
)
if not exist figui\dist\index.html (
  echo Construction de FigUI en francais...
  node corrections-figui\appliquer.mjs || goto echec
  pushd figui
  call npm run build || (popd & goto echec)
  popd
)
if not exist serveur\node_modules (
  pushd serveur
  call npm install || (popd & goto echec)
  popd
)
start "" http://localhost:8010
node serveur\server.js
pause
exit /b 0

:echec
echo.
echo Une etape a echoue : lis le message juste au-dessus.
pause
exit /b 1
