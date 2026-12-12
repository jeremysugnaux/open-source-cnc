# CNCjs sur le PC (Windows) + simulateur de CNC

But : tester CNCjs et modifier son interface **avant d'avoir la machine**. Rien ici ne touche une vraie machine :
le simulateur est un faux FluidNC qui tourne dans CNCjs lui-même (pas de pilote, pas de port COM).

Vérifié le 12 déc. 2026 avec CNCjs **1.14.2** (dernière version npm) et Node.js **26.15 LTS**.
CNCjs 1.14 exige Node.js 24.22+ ou 26.12+ : un Node plus ancien refusera de l'installer.

![CNCjs relié au simulateur, programme d'exemple en cours](capture_cncjs_simulateur.png)

## 1. Installer (10 minutes)

1. Installer **Node.js LTS** (bouton « LTS ») : <https://nodejs.org/fr/download>. Garder les options par défaut.
2. Ouvrir **PowerShell** (touche Windows, taper `powershell`) et vérifier :
   ```powershell
   node -v      # doit afficher v26.x (ou v24.22+)
   ```
3. Installer CNCjs :
   ```powershell
   npm install -g cncjs
   ```
4. Lancer CNCjs seul (sans simulateur) pour voir l'interface :
   ```powershell
   cncjs
   ```
   puis ouvrir <http://localhost:8000> dans le navigateur. `Ctrl+C` dans PowerShell pour arrêter.

Si PowerShell refuse `npm` ou `cncjs` (« l'exécution de scripts est désactivée ») :
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, puis réessayer.

> Il existe aussi une application de bureau CNCjs (installateur `.exe` sur la page *Releases* de
> github.com/cncjs/cncjs). Elle marche, mais **le simulateur ne s'y branche pas** : utiliser la version npm ci-dessus.

## 2. Lancer CNCjs avec le simulateur

1. Copier le dossier [`simulateur/`](simulateur/) sur le PC (ou cloner ce dépôt).
2. Double-cliquer **`simulateur\lancer-cncjs-simulateur.bat`**. Le navigateur s'ouvre sur <http://localhost:8000>.
3. Dans le panneau **Connection** : onglet **Grbl**, port **SIMULATEUR**, 115200, **Open**.
4. Jouer : boutons de jog, **Unlock**, **Homing**, MDI (`G0 X100 Y50`), **Upload G-code** avec
   [`simulateur/exemple_simulateur.nc`](simulateur/exemple_simulateur.nc), puis ▶.

Équivalent en ligne de commande (PowerShell) :
```powershell
$env:NODE_OPTIONS = '--require C:\chemin\vers\simulateur\hook-simulateur.cjs'
cncjs
```

### Ce que le simulateur imite

| Élément | Comportement |
|---|---|
| Machine | 700 × 520 × 100 mm (courses du projet), MPos X 0→700, Y 0→520, Z −100→0 |
| Bannière | `Grbl 3.9 [FluidNC v3.9.5 (simulateur) …]` : CNCjs le voit comme Grbl, comme la vraie PiBot sous FluidNC |
| Mouvements | G0 (5000 mm/min XY, 2000 Z), G1, G2/G3 (arcs en vrais segments), G4, avance réelle en temps réel |
| Repères | G54–G59, G10 L2/L20 (boutons « zéro » de CNCjs), G92, G28/G30, G53, G43.1 |
| Temps réel | `?` état, `!` pause, `~` reprise, Ctrl-X reset (ALARM:3 si en mouvement), annulation de jog, surcharges avance / rapide / broche |
| `$` | `$$`, `$#`, `$G`, `$I`, `$X`, `$H` (prise d'origine animée), `$J=` (jog, refusé hors course : `error:15`), `$C`, `$SD/List` |
| Broche / arrosage | M3/M4/M5 S…, M7/M8/M9 : visibles dans l'état (`A:S`, `FS:…`) |
| Palpage | G38.2/G38.3 : contact virtuel à **Z machine −60** (réglable) → `[PRB:…:1]`. Sans contact : ALARM:5 |
| Après `$H` | limites logicielles actives (dépassement → ALARM:2) |

Options (variables d'environnement, à mettre avant de lancer) :
- `set SIM_ALARME=1` : démarre en Alarm comme une machine qui exige `$H` (prise d'origine) ;
- `set SIM_PALPEUR_Z=-45` : hauteur du contact du palpeur ;
- `set SIM_PORT_NAME=FAUX_PORT` : autre nom de port.

Limites : pas d'accélérations, pas de fins de course ni de VFD, carte SD factice.
Le simulateur sert à tester l'interface, pas à valider un programme d'usinage.

Comment ça marche : `hook-simulateur.cjs` est chargé avant CNCjs (`NODE_OPTIONS=--require`). Il remplace la
classe `SerialPort` de CNCjs par une version qui, pour le port `SIMULATEUR` seulement, parle à un port en mémoire
relié à `fluidnc-sim.cjs`. Les vrais ports COM restent visibles et utilisables.

## 3. Modifier l'interface (vibe coding)

Trois niveaux, du plus simple au plus profond :

| Niveau | Ce qu'on change | Comment | Sur le Pi plus tard |
|---|---|---|---|
| A. Réglages | ordre et choix des widgets, macros, langue (Français) | dans l'interface (Manage Widgets, ⚙ Settings) ou `%USERPROFILE%\.cncrc` | copier `.cncrc` sur le Pi |
| B. Widget maison | un panneau en plus dans CNCjs (ex. gros DRO, boutons macros du projet, état PiBot) | une page HTML/JS dans un dossier, montée avec `cncjs --mount /widget:C:\…\mon-widget`, puis widget « Custom Widget » | copier le dossier sur le Pi, même option `--mount` |
| C. Interface entière | n'importe quoi (couleurs, disposition, nouveaux boutons) | fork de github.com/cncjs/cncjs, voir ci-dessous | installer son fork sur le Pi |

Pour le niveau C (à faire une fois, dans PowerShell) :
```powershell
npm install -g corepack     # Node 25+ n'inclut plus corepack
corepack enable             # active yarn 4, utilisé par CNCjs
git clone https://github.com/cncjs/cncjs.git
cd cncjs
yarn install                # quelques minutes
$env:NODE_OPTIONS = '--require C:\chemin\vers\simulateur\hook-simulateur.cjs'
yarn win-dev                # serveur de développement, recharge à chaque modification
```
puis ouvrir <http://localhost:8000>. Le code de l'interface est dans `src/app/` (React).

Conseil : commencer par A ou B. Ils survivent aux mises à jour de CNCjs, alors qu'un fork (C) doit être
remis à jour à la main.
