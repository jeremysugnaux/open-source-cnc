# Raspberry Pi (CNCjs) dans l'armoire

> **Plus utilisé depuis le 24 déc. 2026** (schéma rév. N) : FigUI est dans la PiBot, en Wi-Fi. S4 est devenu le bouton Play et S5 le bouton Pause, branchés sur la PiBot (folio 10 du schéma). Gardé pour mémoire, **ne pas câbler d'après cette page**.

Étude du 10 déc. 2026. Rien n'est commandé. Plan à jour : [`implantation_armoire_CNC.png`](implantation_armoire_CNC.png) rév. C (repères **A2** Pi, **G3** alim 5 V, **X4** traversée RJ45).

Légende : ✅ lu sur une fiche ou la page du fabricant · 🟡 page revendeur · 🔴 estimé.

## 1. USB du Pi vers la PiBot, et le pendant sur le RJ12

**Les deux marchent en même temps, rien à changer au pendant.**

- La PiBot V5.88 Ultra a **deux USB-C** : un passe par un convertisseur **CP2102** (port série « normal » et flashage), l'autre est l'USB natif de l'ESP32-S3 ✅ (page pibot.com). Le Pi se branche sur le port **CP2102** : c'est l'UART0, la console FluidNC.
- Le RJ12 (« pendant/UART ») est une autre UART de l'ESP32-S3. Le pendant y est déclaré en `uart1` + `uart_channel1` (voir `pendant/firmware/config_fluidnc_pendant.yaml`, PR #21/#22). FluidNC gère plusieurs canaux à la fois : USB, RJ12 et Wi-Fi reçoivent chacun l'état de la machine.
- Usage : CNCjs envoie le G-code, le pendant fait les jogs et le zéro. FluidNC refuse un jog pendant l'usinage (état Run), donc pas de conflit. Pause/reprise marchent depuis les deux.
- Pas besoin de brancher le pendant sur le Pi.
- Câble USB-A → USB-C court (≈ 0,5 m), avec ferrite, rangé dans GT1 (basse tension), loin du 230 V et du câble broche.
- Masse : l'alim 5 V proposée (DDR-15G-5) est isolée, donc la seule liaison entre Pi et PiBot passe par le câble USB. Pas de boucle de masse.

## 2. Antenne commandée avec la PiBot

**Elle ne sert pas au Raspberry Pi.** C'est l'antenne de l'ESP32 de la PiBot : le module ESP32-S3-WROOM-1**U** a une prise **IPEX (u.FL)**, et l'option vendue est une antenne IPEX ou un câble IPEX → SMA ✅ (pibot.com). Garde-la pour la PiBot, sortie au toit du coffret (trou Ø 6,5, déjà au plan).

Le Raspberry Pi 4 et le Pi 5 n'ont **aucune prise d'antenne** (antenne gravée sur la carte ; seuls les Compute Modules CM4/CM5 ont une u.FL). Dans un coffret acier fermé, leur Wi-Fi ne passe presque pas.

Solution retenue : **Pi en Ethernet**, câble réseau jusqu'au routeur ou au PC, par une **traversée RJ45 IP67** sur le flanc droit (X4). C'est aussi le plus fiable pour envoyer du G-code. Si un câble réseau est impossible : clé Wi-Fi USB avec antenne RP-SMA au toit (attention SMA ≠ RP-SMA, l'antenne PiBot ne se visse pas forcément dessus).

## 3. Matériel proposé (Conrad, prix TTC lus le 10 déc.)

| Repère | Article | Conrad n° | Prix | Note |
|---|---|---|---|---|
| A2 | Raspberry Pi 4 B 2 Go | [2138863](https://www.conrad.ch/fr/p/2138863.html) | 69.95 | Largement suffisant pour CNCjs. Un Pi 5 demande 5 A sous 5 V pour être à l'aise. |
| A2 | Boîtier rail DIN Joy-it RB-CaseP4+07 (Pi 4) | [2159179](https://www.conrad.ch/fr/p/2159179.html) | 7.80 | Cotes non publiées : ≈ 105 × 90 × 60 🔴, à mesurer. Variante : support Joy-it RB-DIN-Rail [1380372](https://www.conrad.ch/fr/p/1380372.html) 4.60 |
| G3 | Mean Well **DDR-15G-5**, convertisseur rail DIN 9–36 V → 5 V 3 A, isolé | [2113497](https://www.conrad.ch/fr/p/2113497.html) | 25.95 (prix barré 27.95) | 17,5 mm de large. Pris sur le **24 V de G2** : pas de 230 V en plus. |
| — | Carte microSD 32 Go (A1/A2, marque connue) | — | ≈ 10 | Galaxus ou autre |
| — | Câble USB-A → USB-C 0,5 m + ferrite | — | ≈ 8 | |
| X4 | Traversée RJ45 Neutrik NE8FDX-P6 + patch Digitus 0,5 m (choisi le 14 déc) | 1419447, 3409838 | 21.60 | Trou Ø 24 + 2 × M3, capot SCDX + joint SCDP-FX (Thomann) |
| — | Petit câble 5 V : G3 → Pi (USB-C à souder ou bornier vers USB-C) | — | ≈ 5 | Fil 0,75 mm² rouge/noir déjà prévu |

**Total ≈ 145 CHF**, dont 103.70 lus chez Conrad.

Bilan 24 V (G2 HDR-60-24, 2,5 A) : ≈ 0,6 A déjà prévus + Pi par G3 ≈ 0,3 A en usage, 0,8 A au maximum → **≤ 1,4 A sur 2,5 A**. Chaleur en plus dans le coffret : ≈ 8 W.

Une alim 230 V → 5 V (HDR-30-5) marcherait aussi, mais ajoute du 230 V et 36 mm de rail ; le DC-DC sur le 24 V est plus simple.

## 4. Place : faut-il un coffret plus grand ?

Le Schneider **500 × 500** (plaque ≈ 450 × 450) n'avait déjà que ≈ 20 % de surface libre, et la seule réserve utilisable (≈ 84 × 90 à droite de la PiBot) est prévue pour la carte relais PiBot. Le Pi dans son boîtier DIN (≈ 105 × 90, plus ≈ 30 mm pour les câbles USB/RJ45) **ne rentre nulle part sans supprimer cette réserve**, et il ne resterait rien pour le 4e axe, le laser ou le palpeur.

**✅ Choisi par jéjé le 10 déc. : Schneider NSYS3D6525P, H 600 × L 500 × P 250, Conrad [2972386](https://www.conrad.ch/fr/p/2972386.html), 135.95 CHF** (+10 CHF par rapport au 5525P, livr. 12 janv.). Même largeur, même plaque passe-câbles et même profondeur : seule la hauteur gagne 100 mm. Aucune majoration « encombrant » affichée sur la page produit (contrairement au 600 × 600). Plaque fournie ≈ 450 × 550 🟡 (même série que la NSYMM55 450 × 450, à mesurer à réception).

| Coffret (H × L × P) | Conrad n° | Prix | Plaque | Verdict avec le Pi |
|---|---|---|---|---|
| NSYS3D5525P 500 × 500 × 250 (choix du 6 déc.) | 2972338 | 125.95 | ≈ 450 × 450 | Pi seulement à la place de la carte relais, plus aucune réserve |
| **NSYS3D6525P 600 × 500 × 250** | **2972386** | **135.95** | ≈ 550 × 450 🟡 | **Rail 4 pour le Pi + ≈ 100 × 90 de réserve, VFD à 175 mm dessous, ≈ 28 % libres** |
| NSYS3D6425P 600 × 400 × 250 | 2972370 | 117.95 | 550 × 350 | Trop étroit (largeur 350 : la colonne VFD + rails ne tient pas) |
| NSYS3D6625P 600 × 600 × 250 | 2972418 | 151.95 + 17 encombrant | ≈ 550 × 550 🔴 | Très confortable mais +43 CHF par rapport au 5525P, rien de plus utile que le 6525P |

Implantation rév. C (500 × 600) : rails 1 et 2 inchangés, G3 ajouté au bout du rail 1, **nouveau rail 4 (y 405) pour le Pi**, borniers descendus à y 485, goulotte verticale GV prolongée jusqu'à y 455, ventilateur du flanc gauche à y 400, traversée RJ45 X4 en bas du flanc droit (y 525). Il faut **2 rails DIN 1 m** au lieu d'un (≈ 1,19 m en tout) et ≈ 0,1 m de goulotte en plus.

## 5. Suite

- ✅ Liste d'achat v2 (10 déc.) : coffret 2972338 → 2972386 (+10.00), 2 rails DIN (+6.60). Total ferme 922.94 → 939.54 CHF + 102.25 USD.
- ✅ jéjé a déjà un Raspberry Pi : ajoutés à la liste seulement G3 DDR-15G-5 (25.95) et le support DIN universel Joy-it RB-DIN-Rail (4.60). Total ferme 970.09 CHF + 102.25 USD. Modèle du Pi à confirmer (un Pi 5 demande une alim 5 A).
- Schéma : A2 Pi, G3 DDR-15G-5 sur X3 (+24 / 0 V), liaison USB A2 → A1 (port CP2102), X4.
- FluidNC : rien à changer pour l'USB (console UART0 à 115 200 bauds). CNCjs : choisir le port `/dev/ttyUSB0` (CP2102), contrôleur Grbl.


## Mise à jour du 14 déc. 2026

Tout passe par le Pi : le laptop ouvre l'interface par le RJ45 X4, il ne se branche plus sur la PiBot. Options dessinées, à monter plus tard : bouton « Arrêt Pi » S4 lumineux (LED d'état par K2), traversée USB X5 vers le Pi. Voir [`raspberry_pi/LISEZMOI.md`](raspberry_pi/LISEZMOI.md) et le folio 10 du schéma QET.
