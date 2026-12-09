# Option : pendant sans écran — volant 60 mm + 2 boutons + ESP32 (9 déc. 2026, idée de jéjé)

Le plus simple et le moins cher : un **volant MPG 60 mm** (« MPG handwheel ») sur la face, **2 boutons** (un pour
l'axe, un pour le pas), **6 LED** pour voir l'axe et le pas choisis, et un **ESP32 DevKit** dans le boîtier qui
envoie les ordres de jog à la PiBot par son port RJ12. Positions, zéros fins, fichiers : interface web FluidNC
(téléphone / PC). Rien à dessiner en KiCad : **une plaque à pastilles suffit**.

![boîtier](boitier/vue_iso.png)

## Article proposé

[AliExpress 1005006353440150](https://de.aliexpress.com/item/1005006353440150.html) : volant **GTRIC 60 mm**
à encastrer (photo de la fiche), ≈ **10.29 CHF** (prix affiché le 9 déc.). La page a demandé une vérification
anti-robot : variantes, port et nombre d'impulsions non lus. **À choisir : 5 V, 100 PPR, 4 bornes
(+5V, 0V, A, B)** ; une version 6 bornes (A, B, /A, /B) marche aussi en ignorant /A et /B.

## Fonctionnement (programme `pendant_sans_ecran.ino`, non testé)

| Commande | Effet |
|---|---|
| bouton AXE (court) | X → Y → Z → aucun (volant inactif) ; LED X/Y/Z |
| bouton PAS (court) | 0,01 → 0,1 → 1 mm par cran ; LED 0,01/0,1/1 |
| AXE appui long (1 s) | zéro de travail de l'axe choisi (`G10 L20 P0 X0`) |
| PAS appui long (1 s) | pause / reprise (`!` / `~`) |
| volant | jog `$J=G91 …` ; arrêt net quand on le lâche (Jog Cancel) |

## Câblage (plaque à pastilles 70 × 50)

```
câble 4 fils (reste du LiYCY 4×0,25 de l'armoire) : +24 V · 0 V · TX · RX
  +24 V ─ module buck Mini-360 / MP1584 réglé à 5,0 V ─ 5V de l'ESP32 + volant
  TX ESP32 (GPIO17) → RX PiBot   RX ESP32 (GPIO16) ← TX PiBot   GND commun (0 V)
volant A, B → GPIO 34, 35 : pull-up 4,7 k vers 3,3 V + diode BAT85 (cathode côté volant)
bouton AXE → GPIO 25 / GND      bouton PAS → GPIO 26 / GND
LED X, Y, Z → GPIO 18, 19, 21     LED 0,01 / 0,1 / 1 → GPIO 22, 23, 27   (330 Ω chacune)
```

Dans l'armoire : TX/RX/GND sur une fiche RJ12 (câble RJ12 coupé + bornier) vers la PiBot, +24 V / 0 V sur X3.
FluidNC : `../firmware/config_fluidnc_pendant.yaml` (broches du RJ12 à reprendre de la doc PiBot).

**PCB sur mesure (ajouté le 9 déc.) : `pcb/`.** Carte 70 × 50 aux mêmes trous que la plaque, même brochage :
borniers à vis pour le câble, le volant, les boutons et les LED, ESP32 sur barrettes, régulateur 24→5 V, entrées
du volant protégées, barrette de réserve. Gerber prêts pour JLCPCB (≈ 11 CHF les 5, port compris) et projet KiCad
à importer dans EasyEDA Pro. Liste d'achat détaillée avec liens dans `pcb/README.md`.

## Boîtier imprimé (`boitier/`, généré par `boitier_sans_ecran.py`)

95 × 165 × 50 mm, PETG ≈ 160 cm³ de volume (≈ 60–80 g imprimé). Face avant : découpe Ø 62 + 3 trous M4 pour
le volant (?), 2 boutons Ø 12, 6 LED Ø 5 avec clip. Coque arrière : 4 plots pour la plaque, 4 aimants Ø 10
facultatifs, trou de suspension, presse-étoupe M16 en bas. 4 vis M3 × 35 dans inserts à chaud.

## Prix (CHF, AliExpress sauf mention)

| Article | Prix |
|---|---|
| Volant GTRIC 60 mm (lien ci-dessus) | 10.29 (lu) + port ? |
| ESP32 DevKit WROOM-32 (USB-C) | 4–6 |
| 2 poussoirs Ø 12 momentanés | 2–3 |
| 6 LED 5 mm + clips + résistances, 2 BAT85, 2 × 4,7 k | 2 |
| Module buck Mini-360 (lot) | 1–2 |
| Plaque à pastilles + barrettes femelles + bornier | 2 |
| Câble RJ12 à couper | 3 |
| Câble 4 fils : reste du LiYCY 4 × 0,25 de l'armoire | 0 |
| Presse-étoupe M16 (lot de l'armoire) | ≈ 1 |
| PETG + vis M3 + inserts (+ aimants facultatifs 4) | 5 (+ 4) |
| **Total** | **≈ 30–35 + port** (≈ 35–45 livré) |

## Comparaison des options

| Option | Prix livré | Volant | Écran |
|---|---|---|---|
| **Sans écran, volant 60 mm + 2 boutons (ici)** | **≈ 35–45** | 100 crans, axe/pas par boutons + LED | non (web FluidNC) |
| Volant à main AliExpress + ESP32 (`../option_mpg_aliexpress/`) | ≈ 45–50 | 100 crans, sélecteurs rotatifs, câble spiralé | non |
| Écran 4,3" version éco (rév. B) | ≈ 50–65 | encodeur EC11 20 crans | oui, 4,3" tactile |
| Écran 4,3" rév. B complète | ≈ 115–160 | 100 crans | oui |

On peut ajouter l'écran plus tard : le même volant et la même liaison servent.
