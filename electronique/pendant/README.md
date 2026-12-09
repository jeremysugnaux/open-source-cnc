# Pendant FluidNC maison (télécommande à main) — rév. A

Étude du 9 déc. 2026 pour la CNC (PiBot V5.88 Ultra sous FluidNC). Rien n'est encore commandé ni testé.

| Fichier | Contenu |
|---|---|
| `schema_pendant.svg/.png` | Schéma de principe : CYD, carte porteuse (alim 24→5 V, volant, boutons, UART, AU), câble 8 conducteurs, raccordement armoire |
| `plans_pendant.svg/.png` | Face avant cotée (120 × 250) + implantation de la carte porteuse 90 × 80 |
| `nomenclature.md` | Liste d'achat avec prix CHF (vérifiés / estimés) |
| `boitier/` | STEP + STL : version imprimée (face avant + coque arrière) et version alu (face 5 mm, 2 cadres 20 mm, dos 4 mm, insert d'antenne) ; `vues_iso_boitier.png` |
| `firmware/` | Extrait `config.yaml` FluidNC (uart1 / uart_channel1) et `platformio.local.ini` pour FluidDial |
| `sources/` | Générateurs : `schema_pendant.py`, `plans_pendant.py` (SVG), `boitier_pendant.py` (CadQuery, tous les paramètres en tête de fichier) |

![schéma](schema_pendant.png)

## 1. Pendants FluidNC ouverts existants

| Projet | Matériel | Liaison | Ouvert ? | Verdict |
|---|---|---|---|---|
| **FluidDial** (Bart Dring, auteur de FluidNC) — [github.com/bdring/FluidDial](https://github.com/bdring/FluidDial) | M5Dial **ou** CYD (« Cheap Yellow Display » ESP32 + écran 2,8") + volant 60 mm + 3 boutons | **UART filaire (RJ12)**, Wi-Fi (WebSocket) ou ESP-NOW, choisi à l'écran | Firmware **GPL-3**, boîtier STL | **Retenu** comme base logicielle |
| PiBot CNC Pendant V4.0 | ESP32 + écran tactile, volant, 18650 | RJ12 (jusqu'à 1 Mbaud) ou Bluetooth | firmware ouvert, matériel non (STL seulement) | à acheter tout fait si on ne veut pas construire |
| Fluid-controller (gjkrediet) / FluidNC-Pendant (AC8L) | TTGO T-Display + encodeur + joystick + 18650 | Bluetooth / TCP | dépôt GitHub | joystick intéressant, mais projet d'un particulier, moins suivi |

FluidDial a déjà un mode « PiBot Pendant » dans son code (le pendant V4 de PiBot est un CYD) : la PiBot sait donc
parler à FluidDial par son port RJ12. FluidDial affiche les positions (DRO), fait le jog au volant (pas réglable),
le homing, le palpage Z, lance des fichiers de la carte SD et des macros.

**Choix rév. A :** firmware FluidDial **sans modification** (seulement un réglage de vitesse), sur un **CYD capacitif
Guition JC2432W328C**, et notre propre **carte porteuse** + **boîtier**. On profite d'un firmware maintenu et on
concentre le « fait maison » sur le matériel. Un firmware à soi (joystick, sélecteur d'axe physique) reste possible
plus tard en partant d'un fork de FluidDial (GPL-3 : le fork doit rester publié sous GPL-3).

Joystick : écarté en rév. A (FluidDial ne le gère pas ; pour positionner au 1/100 un volant est plus précis).

## 2. Liaison vers la PiBot : filaire UART (recommandé) plutôt que Wi-Fi

- **Filaire UART 3,3 V** sur le port RJ12 de la PiBot (section `uart1` + `uart_channel1` du `config.yaml`) :
  pas de latence, pas de batterie, le pendant est alimenté par le câble. Choisi.
- **Débit :** FluidDial tourne à 1 000 000 bauds par défaut ; pour 3–5 m de câble non différentiel, on passe à
  **115 200** des deux côtés (`-DFNC_BAUD=115200`, `baud: 115200`) : largement assez pour le DRO et le jog.
- **Alimentation :** pas le 5 V du RJ12 (courant inconnu, chute sur 5 m) mais le **24 V de G2** (bornier X3, avant
  K1) abaissé à 5 V dans le pendant (Traco TSR 1-2450). Le pendant reste allumé pendant un AU et montre l'alarme.
- **Wi-Fi** reste possible avec le même matériel (FluidDial bascule à l'écran) mais demande une batterie 18650 +
  chargeur dans le boîtier (prévu en rév. B via `J9`) et, en version alu, la fenêtre d'antenne au dos.

**Câble fixe** PUR highflex 8 × 0,14 mm² (Ø 4,1, souple) avec presse-étoupe aux deux bouts, pas de connecteur
fragile côté pendant. Conducteurs : 1 +24 V · 2 0 V · 3 TX pendant → RX PiBot · 4 RX pendant ← TX PiBot ·
5 GND signal · 6–7 AU · 8 réserve. Dans l'armoire : 3/4/5 sur une fiche RJ12 sertie (ou un câble RJ12 coupé +
bornier), 1/2 sur X3, 6/7 dans la chaîne AU.

**À vérifier avant de sertir :** brochage du RJ12 de la PiBot V5.88 et ses GPIO (doc / config PiBot ; non trouvés en
ligne le 9 déc.). Ne pas deviner : `firmware/config_fluidnc_pendant.yaml` contient des `gpio.XX` à remplacer.

## 3. Électronique

- **U1 CYD Guition JC2432W328C** (ESP32-WROOM-32, 2,8", tactile capacitif). Brochage FluidDial (build
  `cyd_buttons`, lu dans `src/Hardware2432.cpp/.hpp` le 9 déc.) : UART0 TX=IO1 / RX=IO3 (connecteur P1, avec
  VIN 5 V et GND), volant A=IO22 / B=IO21 (CN1), boutons rouge IO4, jaune (« dial ») IO17, vert IO16 (P6).
- **Volant MPG 60 mm 100 PPR 5 V** : alimenté en 5 V, sorties A/B remises à 3,3 V par un **74LVC2G17** (trigger de
  Schmitt aux entrées tolérantes 5 V, alimenté par le 3V3 du CYD), pull-ups 4,7 kΩ vers 5 V + filtre RC 100 Ω/1 nF :
  marche avec un volant à sorties NPN ou push-pull.
- **Boutons Ø 16** vers GND (pull-up interne de l'ESP32), 220 Ω série + 10 nF + diode ESD. Rouge = pause/reset,
  jaune = sélection, vert = départ cycle (fonctions FluidDial).
- **UART** : 100 Ω série + USBLC6-2SC6 (ESD) côté câble.
- **Alim** : PTC 200 mA, SS34 (inversion), TVS SMBJ33A, TSR 1-2450, LED 5 V. Conso ≈ 1,2 W.
- **Arrêt d'urgence S4 (XB5AS8442) sur la tranche du haut** : ses 2 fils passent par un bornier isolé (J8) et vont
  **en série** dans la chaîne AU 24 V de l'armoire (avec XALK178F et Arrêt XB5AA42, bobine K1). L'ESP32 n'intervient
  jamais dans l'AU. Il complète l'AU fixe du poste, il ne le remplace pas. Pendant débranché = chaîne ouverte = K1
  tombe : si on veut un jour travailler sans le pendant, prévoir un pont sur bornier à poser seulement câble retiré.
  Câblage à faire contrôler avec le reste de l'armoire.

### Carte porteuse PND-A (KiCad → JLCPCB)

90 × 80 mm, 2 couches, 4 trous M3 (entraxe 82 × 72), fixée au dos du boîtier. Une quinzaine de composants : bon
premier projet KiCad. Le plan `plans_pendant.png` donne le placement ; les liaisons vers le CYD se font avec les
câbles MX1.25 → Dupont livrés avec l'écran (barrettes 2,54 sur la carte). Démarche : schéma KiCad 8 (repères
du schéma de principe) → empreintes (bibliothèque JLC pour les CMS) → placement → routage → DRC aux règles
JLCPCB → Gerber + BOM/CPL. Les CMS peuvent être montés par JLC (PCBA économique) ou au fer (SOT-23-6 = le plus fin).

On peut aussi **sauter la carte** pour un premier essai : tout câbler « en l'air » sur une plaque à pastilles.

## 4. Boîtier

![vues](boitier/vues_iso_boitier.png)

Encombrement 120 × 250 × 50 mm (≈ télécommande de pendant industriel). De haut en bas : AU sur la tranche
supérieure, écran (fenêtre 46 × 61 chanfreinée), 3 boutons, volant ; presse-étoupe M16 en bas. 4 aimants Ø 10 au dos
pour le coller sur le portique, trou de suspension.

- **Impression 3D** (PETG ou ASA, 0,2 mm, 4 parois) : `impression3d_face_avant` (à imprimer face vers le plateau,
  inserts à chaud M3 dans les bossages) + `impression3d_coque_arriere` (dos sur le plateau, aimants posés à la pause
  ou collés), 4 vis M3 × 35.
- **Alu (sur la CNC)**, 4 pièces de 120 × 250 : face 5 mm (contour, perçages, chanfrein écran, lamage du CYD,
  taraudages M3 borgnes) ; **2 cadres de 20 mm** (contour + poche traversante, faisable avec une fraise Ø 6 de
  22 mm de coupe, au lieu d'une coque de 40 mm de creux) ; dos 4 mm avec **fenêtre d'antenne 40 × 22** fermée par un
  insert imprimé (PETG) — utile en Wi-Fi ou pour flasher en OTA. Assemblage par 6 vis M3 × 45 depuis le dos.
  L'AU (Ø 22,3) et le presse-étoupe (Ø 16,3) sont à cheval sur les 2 cadres : percer/fraiser les cadres vissés ensemble.
- Tout est paramétré en tête de `sources/boitier_pendant.py` : **mesurer le CYD et le volant reçus**, corriger
  les cotes marquées (?) et relancer `python3 boitier_pendant.py ../boitier`.

## 5. Difficulté et étapes

Niveau global : **moyen**. Le firmware existe ; la difficulté est le PCB (si première fois) et l'usinage alu.

| # | Étape | Difficulté | Durée |
|---|---|---|---|
| 1 | Commander CYD, volant, boutons (AliExpress ≈ 2–3 semaines) | facile | — |
| 2 | Flasher FluidDial avec le [FluidDial Installer](https://installer.fluidnc.com) (navigateur, sans outils) ; essai en Wi-Fi sur la PiBot | facile | 1 h |
| 3 | Maquette filaire : volant + boutons câblés en l'air, 5 V par USB, UART sur le RJ12 de la PiBot (`config.yaml`) ; recompiler avec `firmware/platformio.local.ini` (PlatformIO, env `cyd_jeje`, 115 200) | moyen | 1 soir |
| 4 | Carte porteuse dans KiCad, commande JLCPCB, soudure | moyen (premier PCB) | 2–3 soirs + 10 j de livraison |
| 5 | Boîtier imprimé, montage, câble 8 conducteurs, AU dans la chaîne K1 (contrôle électricien) | facile à moyen | 1–2 soirs |
| 6 | Quand la CNC est réglée : boîtier alu (face d'abord : simple 2D ; cadres ensuite : poches de 20 mm) | moyen à difficile | 2–4 demi-journées |
| 7 | Plus tard : fork FluidDial (sélecteur d'axe physique, joystick), batterie + Wi-Fi (rév. B) | difficile | — |

## Points ouverts

- Brochage du RJ12 et GPIO UART de la PiBot V5.88 (doc PiBot).
- Cotes exactes du CYD (trous, position écran, antenne) et du volant (découpe, entraxe des vis, profondeur).
- Câblage de l'AU du pendant dans la chaîne K1 : à reporter sur le schéma de l'armoire (rév. C) si retenu.
