# Armoire électrique en 3D (10 déc. 2026, mis à jour le 17 déc. pour le coffret 700 × 500)

Modèle 3D de l'armoire selon le **plan d'implantation rév. E** (coffret Schneider Spacial S3D **NSYS3D7525P**,
H 700 × L 500 × P 250, plaque mesurée 450 × 650) et le **schéma rév. F**, câbles compris.

| Fichier | Contenu |
|---|---|
| `armoire_CNC_assemblage.step` | Assemblage complet en couleurs, porte fermée (s'ouvre dans FreeCAD, Fusion, SolidWorks…) |
| `rendus/vue_porte_ouverte.png` | Vue d'ensemble, porte ouverte à 110° |
| `rendus/vue_face_cablage.png` | Vue de face sans porte ni couvercles de goulottes, repères et câbles |
| `rendus/vue_iso_cablage.png` | Câblage dans les goulottes, vue de trois quarts |
| `rendus/vue_eclatee.png` | Plaque équipée sortie, appareils des flancs et presse-étoupes écartés |
| `rendus/vue_flanc_droit.png` | Flanc droit : grille E2, Q0, S2 Arrêt, S1 Marche, S3 sélecteur broche, embase C14, RJ45 (+ AU déporté pour l'échelle) |
| `rendus/vue_dessous.png` | Plaque passe-câbles : 1 × M20 laiton (broche) + 14 × M16 |
| `controle_armoire_3d.txt` | Collisions, dégagements d'aération, profondeur libre devant chaque appareil, longueurs de fil |
| `assemblage_armoire.py` | Générateur (CadQuery + pyvista) |
| `step_constructeur/` | Emplacement pour les STEP fabricant (voir `LISEZMOI.md`) |

Régénérer : `pip install cadquery pyvista` puis `xvfb-run -a python3 electronique/armoire_3d/assemblage_armoire.py electronique/armoire_3d` (≈ 40 s).

## Ce qui est modélisé

- **Coffret** acier 1,5 mm, porte à charnières à gauche avec joint, goujons M8, découpes des flancs et du toit, plaque passe-câbles.
- **Plaque de montage**, 4 **rails DIN** 35 × 7,5 (profil chapeau), 4 **goulottes** 30 × 30 à fentes + couvercles (GT1, GT2, GV, GT3).
- **Rail 1** : butées, G1 XDR-240E-36 (40 × 124,2 × 116 ✓), G2 HDR-60-24 (52,5 × 90 × 54,5 ✓), F1 C10 1P+N (36 × 85 × 70, estimé), K1 Finder 22.32 (17,5 × 84 × 60,8 ✓) + bloc 022.33, G3 DDR-15G-5 (17,5 × 93 × 56 ✓).
- **Rail 2** : PiBot dans son boîtier (≈ 160 × 100 × 45, estimé). **Rail 4** : Raspberry Pi 4 en boîtier DIN (≈ 105 × 90 × 60, estimé).
- **Rail 3** coupé en deux par la goulotte verticale GV (qui descend jusqu'à GT3) : X1 (13) à gauche ; X3 (21), X2 (10) et 6 PE blindages à droite, en 5,2 mm, couleurs gris / bleu / vert-jaune, plaques d'extrémité et butées.
- **U1 VFD** Vevor 2,2 kW 125 × 186 × 126 (photo vendeur, entraxe des trous à mesurer), clavier et afficheur.
- **Flancs** : E1 ventilateur LV 80 (gauche), E2 grille GV 80, Q0, S2, S1, S3, X0 embase C14, X4 RJ45 (droit), tous à 150 du fond. **Toit** : antenne Wi-Fi SMA.
- **Presse-étoupes** : M20 laiton (broche) + 14 × M16. **S0 AU Pizzato** : déporté sur la machine, posé à côté du coffret pour l'échelle.
- **Câbles** (tubes au diamètre réel) : brun / bleu / vert-jaune 1,5 mm² (230 V), rouge / noir 0,75 mm² (24 V), orange (+36 V),
  ÖLFLEX FD 810 2 × 1 (moteurs), UNITRONIC FD CY 4 × 0,25 (signaux, W1 vers le VFD), ÖLFLEX CHAIN 809 CY 4G1 (broche), USB, Ethernet, coax antenne.
  Le 230 V passe par GT2 / GV / le couloir du flanc droit, la TBT par GT1 / GV, les câbles machine par GT3 vers le fond.
  C'est **un fil par liaison principale** du schéma : les ponts de borniers et chaque fil de bouton ne sont pas tous tracés.

✓ = cote lue sur une fiche (voir `../dimensions_composants.md`). Le reste est estimé : mesurer à réception avant de percer.

## Résultat des contrôles (voir `controle_armoire_3d.txt`)

- **Aucune collision**, porte fermée, entre appareils, rails, goulottes, coffret et presse-étoupes.
- **Dégagements respectés** : 40 mm au-dessus / 20 mm en dessous des alims Mean Well, 5 mm entre G1 et G2,
  50 mm au-dessus et en dessous du VFD, 40 mm devant son clavier.
- **Profondeur** : le VFD est l'appareil le plus profond, ≈ 50 mm libres devant lui jusqu'au joint de porte (avec 170 mm de profondeur estimée).
  G1 laisse ≈ 99 mm, tout le reste plus de 130 mm.
- **Longueurs de fil modélisées** (+10 % de mou) : ≈ 3,9 m de brun, 3,9 m de bleu, 2,6 m de vert-jaune 1,5 mm², 6,6 m de rouge et 6,1 m de noir 0,75 mm².
  Les rouleaux de 10 m de la liste v2 suffisent, avec de la réserve pour les ponts et les fils non tracés.

## Limites

- Composants en volumes simplifiés : les STEP constructeur (Schneider, Mean Well, Finder) n'ont pas pu être téléchargés depuis le cloud.
  Le script les utilise automatiquement s'ils sont déposés dans `step_constructeur/`.
- Cotes du coffret intérieur, de la plaque (450 × 650 mesurée), de la plaque passe-câbles (≈ 445 × 130), du VFD, du boîtier PiBot et du boîtier du Pi : estimées.
- Le tracé des câbles est indicatif (chemins dans les goulottes, pas un plan de câblage) ; les collisions des câbles ne sont pas contrôlées.
