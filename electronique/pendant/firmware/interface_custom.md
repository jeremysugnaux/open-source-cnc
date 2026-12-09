# Interface personnalisée du pendant (rév. B)

Matériel visé : écran **ESP32-8048S043C** (ESP32-S3, 16 Mo flash, 8 Mo PSRAM, 4,3" IPS 800×480,
tactile capacitif GT911), relié à la PiBot par UART (115 200 bauds) et à un volant MPG (IO17/IO18).

## Deux chemins, dans cet ordre

### 1. Tester le matériel avec ESP3D-X (sans coder)

[ESP3D-X](https://github.com/luc-github/ESP3D-X) (GPL-3, ESP-IDF + LVGL) est le firmware conseillé par PiBot
pour son propre pendant. Il gère FluidNC (série, Bluetooth ou Wi-Fi TCP) et sa liste de cartes compatibles
comprend l'**ESP32-8048S043C** (et les 5" / 7" de la même famille). On peut changer le thème, les couleurs,
les icônes, les polices et la langue depuis la carte SD (outil « UI Studio »).
→ Permet de valider l'écran, la liaison UART et le `config.yaml` en une soirée.
À vérifier : prise en charge d'un volant sur cette carte (prévue sur le pendant PiBot, pas forcément ici).

### 2. Écrire sa propre interface (le vrai « custom »)

| Brique | Choix | Pourquoi |
|---|---|---|
| Projet | PlatformIO (VS Code), framework Arduino ou ESP-IDF | habituel, bien documenté |
| Pilote écran + tactile | `esp32_display_panel` (Espressif) ou LovyanGFX | gèrent l'écran RGB 800×480 et le GT911 |
| Interface | **LVGL 9** (licence MIT) | standard des écrans ESP32, rapide avec la PSRAM |
| Dessin des écrans | **EEZ Studio** (gratuit, open source) ou SquareLine Studio | glisser-déposer, génère le code LVGL |
| Volant | compteur matériel **PCNT** de l'ESP32-S3 sur IO17/IO18 | pas d'impulsion perdue |
| Protocole FluidNC | texte ligne par ligne ; s'inspirer du `GrblParser` de FluidDial | déjà éprouvé |

**Échanges avec FluidNC** (même protocole que Grbl) :

- état reçu automatiquement (grâce à `report_interval_ms`) : `<Idle|MPos:…|WCO:…|FS:…|Ov:…>` → DRO, état, avances ;
- jog : `$J=G91 G21 X0.10 F1000`, arrêt du jog : octet `0x85` ;
- pause `!`, reprise `~`, reset `0x18`, déverrouillage `$X`, homing `$H` ;
- mise à zéro : `G10 L20 P0 X0` (ou Y0 / Z0) ;
- fichiers de la carte SD de la PiBot : `$SD/List`, lancement `$SD/Run=/fichier.nc`.

**Écrans proposés** (800×480 laisse de la place pour de grosses touches utilisables avec des gants) :

1. **DRO** : X / Y / Z en gros (travail et machine), état (Idle / Run / Hold / Alarm), avance et vitesse broche.
2. **Jog** : choix de l'axe, pas 0,01 / 0,1 / 1 mm, vitesse ; le volant déplace l'axe choisi.
3. **Zéros et palpage** : zéro X / Y / Z, palpage Z avec la touchplate.
4. **Fichiers** : liste de la SD, lancement, pause / reprise.
5. **Réglages en cours d'usinage** : avance et broche en %.
6. **Macros** : boutons programmables (changement d'outil, parking…).

Difficulté : **moyenne à difficile** (programmation C/C++ et LVGL), mais progressive : commencer par l'écran
DRO seul, puis ajouter le jog au volant, puis le reste.
