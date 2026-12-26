# Pendant FluidNC maison (télécommande à main) — rév. B

Étude du 9 déc. 2026 pour la CNC (PiBot V5.88 Ultra sous FluidNC). Rien n'est encore commandé ni testé.
**Rév. B** (même jour, demande de jéjé) : plus simple, **sans arrêt d'urgence**, avec un **écran tactile de bonne
qualité** et une **interface personnalisée**. La rév. A (CYD 2,8" + FluidDial + boutons + AU) est dans l'historique git.

| Fichier | Contenu |
|---|---|
| `schema_pendant.svg/.png` | Schéma de principe : écran, petite carte PND-B (24→5 V, volant, UART), câble, raccordement armoire |
| `plans_pendant.svg/.png` | Face avant cotée (130 × 210) + implantation de la carte 60 × 45 |
| `nomenclature.md` | Liste d'achat avec prix CHF (vérifiés / estimés) |
| `boitier/` | STEP + STL : version imprimée (face + coque) et version alu (face 5, 2 cadres 15, dos 4, insert d'antenne) ; `vues_iso_boitier.png` |
| `firmware/interface_custom.md` | Interface personnalisée : ESP3D-X pour tester, puis firmware LVGL maison (écrans, protocole FluidNC) |
| `firmware/config_fluidnc_pendant.yaml` | Extrait `config.yaml` FluidNC (uart2 / uart_channel2 = prise RJ12, 1 000 000 bauds) |
| `option_sans_ecran/` | **Option la plus simple (≈ 50–60 CHF)** : volant 60 mm + sélecteurs rotatifs axe / pas + bouton zéro + ESP32 DevKit, boîtier imprimé (STEP/STL), programme `pendant_sans_ecran.ino` ; **PCB sur mesure dans `option_sans_ecran/pcb/`** (Gerber JLCPCB, import EasyEDA, liste d'achat) |
| `option_volant_fin/` | **Version fine (26 déc., rév. C) : ≈ 42 mm**, vrai volant 60 mm + **sélecteur d'axe rotatif** + 3 boutons + 3 LED, **PCB unique livré entièrement soudé par JLCPCB** (Gerber, BOM, CPL), ESP32-S3-Zero enfichée, 5 V par le RJ12, carte 3D STEP pour Fusion, programme `pendant_volant_fin.ino` (compile) ; ≈ 75–90 CHF |
| `option_mpg_aliexpress/` | Option la moins chère (≈ 45–50 CHF) : volant MPG à main AliExpress (sélecteurs d'axe et de pas) + ESP32 qui envoie le jog à la PiBot ; croquis Arduino `mpg_fluidnc.ino`, sans écran |
| `sources/` | Générateurs : `schema_pendant.py`, `plans_pendant.py` (SVG), `boitier_pendant.py` (CadQuery, paramètres en tête) |

![schéma](schema_pendant.png)

## 1. Le pendant officiel PiBot, pour comparer

D'après la doc ESP3D-X du « PiBot Pendant V1 » et le code de FluidDial : un **ESP32 classique** (ESP32-WROOM,
4 ou 8 Mo de flash, pas un S3), un écran **3,2" TFT 320 × 240** avec tactile capacitif (FT6336U), un volant,
3 boutons, un sélecteur 4 positions, un potentiomètre, un buzzer, une carte micro-SD et un 18650. Liaison RJ12
(UART) ou Bluetooth/Wi-Fi. Firmware : **ESP3D-X** (conseillé par PiBot) ou **FluidDial**. 79.99 USD.
C'est donc la même famille que les écrans « CYD » : correct, mais petit et en 320 × 240.

## 2. Choix rév. B : écran 4,3" IPS 800 × 480

**ESP32-8048S043C** (Sunton / Guition / Makerfabs) : ESP32-S3, 16 Mo flash, 8 Mo PSRAM, écran **IPS 4,3"
800 × 480** (6 fois plus de pixels que le pendant PiBot, bons angles de vue), tactile **capacitif GT911**
multipoint, USB-C, carte SD. ≈ 30–40 CHF. Il est dans la liste des cartes gérées par ESP3D-X, et LVGL tourne
bien dessus grâce à la PSRAM. Les modèles 5" et 7" de la même famille marchent pareil si on veut plus grand
(boîtier à agrandir).

Écarté : Waveshare ESP32-S3-Touch-LCD-4.3B (belle carte, alim 7–36 V, mais pas d'UART libre, seulement RS485/CAN).

**Commandes physiques :** seulement le **volant MPG 60 mm** (sur IO17/IO18, les 2 GPIO libres de la carte).
Tout le reste (axe, pas, zéro, pause, départ cycle, fichiers) se fait sur l'écran. Pas d'arrêt d'urgence sur le
pendant : l'AU fixe XALK178F près du poste reste la coupure d'urgence (chaîne K1 inchangée).

## 3. Interface personnalisée

Détails dans `firmware/interface_custom.md`. En bref :
1. **ESP3D-X** (GPL-3, LVGL) pour valider l'écran et la liaison sans écrire de code ; thème, icônes et langue
   modifiables depuis la carte SD.
2. **Firmware maison** : PlatformIO + **LVGL 9**, écrans dessinés dans **EEZ Studio** (gratuit) ou SquareLine,
   volant lu par le compteur matériel PCNT, échanges texte avec FluidNC (`$J=` pour le jog, `!` `~` pour pause /
   reprise, `G10 L20` pour les zéros, `$SD/Run` pour les fichiers). Écrans proposés : DRO, jog, zéros / palpage,
   fichiers, réglages avance / broche, macros.

## 4. Liaison vers la PiBot

- **UART 3,3 V filaire** sur le port RJ12 de la PiBot (`uart2` + `uart_channel2`, TX GPIO0 / RX GPIO35), **1 000 000 bauds** comme le YAML de test PiBot (mis à jour le 26 déc.).
- **Alimentation** par le **24 V de G2** (bornier X3, avant K1), abaissé à 5 V dans le pendant (Traco TSR 1-2450).
  L'écran 4,3" consomme ≈ 400 mA sous 5 V : trop pour compter sur le 5 V du RJ12.
- **Câble fixe** PUR highflex 8 × 0,14 (Ø 4,1) avec presse-étoupe aux deux bouts : 1 +24 V · 2 0 V ·
  3 TX pendant → RX PiBot · 4 RX pendant ← TX PiBot · 5 GND · 6–8 réserve.
- **Wi-Fi** possible plus tard (ESP3D-X le gère ; le firmware maison peut aussi), mais il faudrait une batterie.
- **Brochage RJ12 V5.88 (schéma officiel, 26 déc.) :** 1 GND, 2 VMOT (24 V), 3 +5 V, 4 TX PiBot, 5 RX PiBot, 6 GND, niveau 3,3 V (détail : `option_volant_fin/README.md`). **À vérifier :** brochage des connecteurs
  de l'écran (UART P1 et extension IO17/IO18) sur la sérigraphie de la carte reçue.

## 5. Petite carte PND-B (KiCad → JLCPCB)

60 × 45 mm, une dizaine de composants : protection + 24→5 V, mise à niveau 5 V → 3,3 V du volant
(74LVC2G17), protection ESD de l'UART. Liaison à l'écran par les câbles livrés (barrettes 2,54).
Bon premier projet KiCad. **Encore plus simple** : pas de PCB, un convertisseur 24→5 V tout fait et deux
diviseurs de tension sur plaque à pastilles.

## 6. Boîtier

![vues](boitier/vues_iso_boitier.png)

130 × 210 × 40 mm : écran en haut (fenêtre 97 × 56 chanfreinée), volant en bas, presse-étoupe M16 sur la tranche
du bas, 4 aimants au dos pour le poser sur le portique.

- **Impression 3D** (PETG/ASA) : face avant (inserts à chaud M3) + coque arrière, 4 vis M3 × 25.
- **Alu sur la CNC** : face 5 mm (2D, premier usinage facile), **2 cadres de 15 mm** (poche traversante, fraise Ø 6),
  dos 4 mm avec **fenêtre d'antenne** fermée par un insert imprimé (utile en Wi-Fi). 6 vis M3 × 35.
- Paramètres en tête de `sources/boitier_pendant.py` : **mesurer l'écran et le volant reçus**, corriger les cotes
  marquées (?) et relancer `python3 boitier_pendant.py ../boitier`.

## 7. Difficulté et étapes

| # | Étape | Difficulté |
|---|---|---|
| 1 | Commander écran + volant (AliExpress, 2–3 semaines) | facile |
| 2 | Flasher ESP3D-X, essai en USB puis sur le RJ12 de la PiBot (`config.yaml`) | facile |
| 3 | Câbler le volant + 24→5 V (plaque à pastilles ou carte PND-B dans KiCad) | facile à moyen |
| 4 | Boîtier imprimé, câble 8 conducteurs vers l'armoire | facile |
| 5 | Interface maison LVGL : DRO → jog au volant → fichiers / macros | moyen à difficile |
| 6 | Boîtier alu quand la CNC est réglée | moyen |

**Coût :** ≈ 115–160 CHF en version imprimée, ou **≈ 50–65 CHF en version économique** (même écran, encodeur EC11 + gros bouton au lieu du volant MPG, câble LiYCY de l'armoire, module buck, plaque à pastilles) : détail ligne par ligne dans `nomenclature.md`.
