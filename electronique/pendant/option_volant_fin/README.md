# Pendant « volant fin » : volant 60 mm, sélecteur d'axe, carte soudée par JLCPCB (rév. C, 26 déc. 2026)

Version fine du pendant sans écran. Un **vrai volant 60 mm** (100 crans), un **vrai sélecteur d'axe rotatif**,
3 boutons (PAS, ZÉRO, PAUSE) et 3 LED de pas. Tout est sur **un seul PCB vissé sous la face**, que **JLCPCB livre
entièrement soudé** (sélecteur compris). On enfiche dessus une petite carte **ESP32-S3-Zero** achetée à part.
Un seul câble va à la prise **RJ12 de la PiBot** : il porte le 5 V et les données.

![carte 3D](moderne/sortie/vue_carte_revC.png)

**Ce qui a changé par rapport à la rév. A (matin du 26 déc.)** :
- le module ESP32 soudé est remplacé par une carte **Waveshare ESP32-S3-Zero-M** enfichée : JLCPCB ne soude les modules
  ESP32-S3 qu'en assemblage « Standard » (≈ 35–40 USD de plus) ;
- le bouton AXE et ses 4 LED sont remplacés par un **sélecteur rotatif Legion MFR01** (soudé par JLCPCB) ;
- plus de convertisseur 24 V, de régulateur ni d'USB-C sur la carte : le **5 V vient de la PiBot** (contact 3 du RJ12)
  et la carte Zero a son propre régulateur 3,3 V et son USB-C ;
- le boîtier passe de 37 à **≈ 42 mm** (le sélecteur mesure Ø 32 × 14 mm). Il est redessiné dans Fusion.

Les anciens Gerber/BOM/CPL de la rév. A sont remplacés : utiliser seulement ceux de `pcb/fabrication/` de cette version.

## Fichiers

| Fichier | Contenu |
|---|---|
| `pcb/fabrication/gerber_jlcpcb_v3.zip` | Gerber + perçages pour JLCPCB (rév. C3 : sélecteur avec détrompeur, 6 trous au lieu de 10) |
| `pcb/fabrication/bom_jlcpcb.csv` | Composants avec références LCSC (pour l'assemblage) |
| `pcb/fabrication/cpl_jlcpcb_v2.csv` | Position de chaque composant (tous sur le dessus ; traversants au centre des pastilles, rotations JLCPCB) |
| `pcb/fabrication/drc.txt` | Contrôle KiCad : 0 erreur, 0 liaison manquante (seulement des avertissements de sérigraphie) |
| `pcb/kicad/` | Projet KiCad 7 (schéma + PCB) |
| `pcb/schema_pcb.pdf/.png`, `pcb/pcb_face_composants.png`, `pcb/pcb_dessous.png` | Schéma et vues du PCB |
| `pcb/sources/` | Générateurs Python (`parts.py` = liste unique des composants) ; `build.sh` refait tout, `fab.sh` les fichiers JLCPCB |
| `moderne/sortie/carte_pendant_revC.step` | **Carte complète en 3D** (sélecteur, poussoirs, prises, ESP32-S3-Zero enfichée) pour Fusion |
| `moderne/sortie/pieces/` | Pièces seules en STEP : sélecteur, ESP32-S3-Zero, volant, poussoir, capuchon, presse-étoupe |
| `moderne/cotes_boitier_revC.md` | Cotes de la carte pour dessiner le boîtier |
| `pendant_volant_fin.ino` | Programme de l'ESP32-S3 (IDE Arduino). **Compile** (26 déc.), pas encore testé sur le matériel. **Mise à jour par Wi-Fi** : PAUSE maintenu au branchement (mode d'emploi en tête du fichier) |
| `pcb/sources/verif_brochage.py` | Contrôle broche par broche de l'ESP32-S3-Zero (doc Waveshare) contre la carte : tout OK |

## 1. La carte (78 × 80 mm)

![PCB](pcb/pcb_face_composants.png)

- **Câble PiBot :** prise JST XH J1 (1 = +5 V, 2 = 0 V, 3 = TX du pendant, 4 = RX du pendant). Le 5 V passe par une diode
  Schottky vers la carte Zero (protection si on branche aussi l'USB).
- **ESP32-S3-Zero-M** enfichée **sur** la carte (même face que le reste) dans 2 barrettes femelles 1 × 9 (J4, J5), USB-C
  vers le câble. L'assemblage Economic de JLCPCB ne monte qu'**une seule face** (CMS et traversants) : tout est donc dessus.
- **Volant :** prise JST XH J2 (+5 V, 0 V, A, B). Diode Schottky + résistance de tirage 4,7 kΩ vers 3,3 V sur chaque voie :
  l'ESP32 ne voit jamais le 5 V.
- **Sélecteur d'axe** Legion MFR01, 6 positions : 0 ARRÊT, 1 X, 2 Y, 3 Z, 4 A, 5 ARRÊT. Avec 3 axes (`NB_AXES = 3`), la position A vaut ARRÊT.
- **3 poussoirs 12 × 12 × 12 mm** (PAS, ZÉRO, PAUSE) et **3 LED CMS** (0,01 / 0,1 / 1 mm). La lumière monte dans la face
  par une **tige acrylique Ø 3 mm**.

**Prise RJ12 de la PiBot V5.88** (schéma officiel rév. 2026-08-26, repère RJ1) : 1 = GND, 2 = VMOT (24 V), 3 = +5 V,
4 = TX PiBot (GPIO0), 5 = RX PiBot (GPIO35), 6 = GND. Niveaux 3,3 V. Câble à faire (fiche RJ12 6P6C côté PiBot) :

| J1 pendant | fil | RJ12 PiBot |
|---|---|---|
| 1 +5 V | rouge | **3** +5 V |
| 2 0 V | noir | 1 et/ou 6 GND |
| 3 TX (sortie du pendant) | jaune | 5 RX PiBot |
| 4 RX (entrée du pendant) | vert | 4 TX PiBot |

Le contact 2 (24 V) reste **libre** : surtout ne pas le relier au pendant. **Avant de brancher :** repérer le contact 1 sur
la prise de la carte et vérifier au multimètre, PiBot sous tension et pendant débranché : ≈ 5 V entre 3 et 1, ≈ 3,3 V
entre 4 et 1. Config FluidNC : `uart2` + `uart_channel2`, 1 000 000 bauds (`../firmware/config_fluidnc_pendant.yaml`).

## 2. Commander la carte soudée chez JLCPCB (≈ 45–50 USD pour 2 cartes, port 15 USD compris)

1. Sur jlcpcb.com, « Order now », charger **`gerber_jlcpcb_v3.zip`** (rév. C3, pas l'ancien `gerber_jlcpcb.zip`). 2 couches, 1,6 mm, quantité 5.
2. Activer **« PCB Assembly »** : type **Economic**, quantité **2**, « Confirm Parts Placement » coché.
3. Charger **`bom_jlcpcb.csv`** puis **`cpl_jlcpcb_v2.csv`** (pas l'ancien `cpl_jlcpcb.csv`). Chaque ligne doit trouver sa pièce LCSC en stock
   (le sélecteur C312620 avait 90 pièces en stock le 26 déc.).
4. Dans l'aperçu, **regarder** les LED, les prises JST (ouvertures vers les bords), les 2 barrettes et le sélecteur.
   JLCPCB corrige les rotations si besoin à la confirmation.
5. Les pièces traversantes (sélecteur, 3 poussoirs, 2 prises JST, 2 barrettes) sont soudées à la main par JLCPCB.

| Poste (estimation déc. 2026) | ≈ USD |
|---|---|
| 5 PCB nus 78 × 80 | 2–5 |
| Mise en route assemblage Economic + pochoir | 9,7 |
| Pièces « étendues » (4 × 3,07 : sélecteur, poussoirs, JST, barrettes) | 12,3 |
| Soudure manuelle des traversants | ≈ 5 |
| Composants pour 2 cartes | ≈ 4 |
| Port vers la Suisse | 15 |
| **Total** | **≈ 48–51 USD ≈ 43–46 CHF** |

## 3. À acheter à côté

| Pièce | Remarque | ≈ CHF |
|---|---|---|
| **Waveshare ESP32-S3-Zero-M** (version avec broches soudées) | https://www.waveshare.com/esp32-s3-zero.htm ou AliExpress | 6–8 |
| Volant MPG 60 mm 100 PPR 5 V | annonce AliExpress 1005006353440150, 4 fils : +5 V, 0 V, A, B | 10–15 |
| 2 câbles JST XH 4 broches femelle déjà sertis | volant + câble PiBot | 2 |
| Bouton de sélecteur pour axe Ø 6 à méplat | | 2–4 |
| Tige acrylique Ø 3 mm, 3 capuchons pour poussoir 12 × 12, presse-étoupe M12 | | 5 |
| Câble 4 fils souple ≈ 0,14–0,25 mm² + fiche RJ12 6P6C (pince RJ11/RJ12) | | 3–5 |

**Total du pendant :** ≈ 75–90 CHF (2 cartes soudées comprises), plus le bois ou l'alu du boîtier.

## 4. Le boîtier (≈ 42 mm)

Redessiné directement dans Fusion 360 à partir de `moderne/sortie/carte_pendant_revC.step` et des cotes de
`moderne/cotes_boitier_revC.md`. Points clés : la face est amincie à ≤ 3 mm sur Ø 34 autour du sélecteur (écrou M10 dessus),
l'ESP32 enfichée monte à 15,2 mm au-dessus de la carte : la face est creusée par l'intérieur à cet endroit
(il reste ≈ 2,5 mm de bois sous l'USB-C). L'USB-C n'est pas accessible couvercle ouvert : programmer la Zero avant le
montage ; pour une mise à jour, dévisser la carte (4 vis) et déficher la Zero.
Les boîtiers 37 mm de la rév. A (`boitier/` en bois et `moderne/` « rév. B ») ne conviennent plus à cette carte.

## 5. Montage et utilisation

1. Charger le programme dans la carte Zero par son USB-C **avant le montage** (voir l'en-tête de `pendant_volant_fin.ino`), régler `NB_AXES`.
   Ensuite, les mises à jour se font **par Wi-Fi** : maintenir PAUSE en branchant le pendant, se connecter au Wi-Fi
   « Pendant-CNC » et ouvrir http://192.168.4.1/update (ou choisir le port réseau « pendant-cnc » dans l'IDE Arduino).
2. Enficher la Zero sur la carte (USB-C du côté du câble, rangée 5V du côté des poussoirs de droite), tester sur la table avec le câble PiBot.
3. Coller les 3 tiges acryliques, visser le volant, le sélecteur (écrou M10) et la carte, brancher les 2 fiches JST.

**SÉLECTEUR** : ARRÊT / X / Y / Z / A. **PAS** : 0,01 → 0,1 → 1 mm. **ZÉRO** (appui 1 s) : zéro de l'axe choisi.
**PAUSE** : pause / reprise. LED : chenillard lent = FluidNC ne répond pas ; les 3 clignotent vite = alarme ;
la LED du pas clignote = pause.

## 6. Points ouverts (?)

- Cotes exactes de la carte ESP32-S3-Zero (18 × 23,5, rangées à 15,24 mm d'après une source tierce) : vérifier à réception
  **avant de commander** si possible, sinon les barrettes laissent un peu de jeu.
- Cotes réelles du volant (corps, bornier, entraxe des vis) à mesurer à réception.
- Repérer physiquement le contact 1 de la prise RJ12 de la PiBot.
- Programme compilé mais pas testé ; stocks LCSC vérifiés seulement au moment du devis.
