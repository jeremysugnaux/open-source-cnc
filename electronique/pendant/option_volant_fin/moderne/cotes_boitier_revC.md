# Pendant rév. C2 – cotes pour le boîtier Fusion (26 déc. 2026, 17 h)

Repère boîtier : X centré, Y = 0 côté câble, Z = 0 au dos. Repère du STEP `sortie/carte_pendant_revC.step` (= KiCad) :
X_boîtier = X_step − 139, Y_boîtier = Y_step + 190, Z_step = 0 sous le PCB.

**Rév. C2 :** tout est sur le dessus du PCB (JLCPCB Economic ne monte qu'une face), ESP32-S3-Zero comprise.

## Carte
- PCB 78 × 80 × 1,6 : X −39…39, Y 10…90. Coins haut R3 ; encoches bas R5,5 centrées (±37 ; 10,5).
- 4 trous M2,5 (Ø2,7) : (−35,5 ; 86,5) (35,5 ; 86,5) (−33 ; 20) (33 ; 20).

## Dessus de la carte (hauteurs depuis le dessus du PCB)
- Sélecteur d'axe Legion MFR01 (C312620), axe (−20 ; 64) : corps Ø32 × 14 posé sur le PCB, **canon M10 Ø10 × 5,5
  directement sur le corps (pas d'embase à six pans : fiche Legion)**, axe Ø6 qui dépasse de 14 au-dessus du corps (méplat
  sur 6,5). 2 ergots Ø4 × 1,5 en (−20 ; 75) et (−20 ; 53) → 2 trous Ø4,1 dans la face. Découpe : Ø10 + 2 × Ø4,1 à 22.
  Face ≤ 3 mm sur Ø34 + écrou M10 dessus.
- Poussoirs 12 × 12, hauteur 12 (tige carrée ≈3,8) : PAS (12 ; 70), ZÉRO (−22 ; 33), PAUSE (22 ; 33).
- 3 LED 0805 pour tiges Ø3 : **.01 (2 ; 59,5), .1 (12 ; 59,5), 1 (22 ; 59,5)** (déplacées de Y 57 à 59,5).
- **ESP32-S3-Zero-M enfichée DESSUS**, centre (4 ; 44), carte X −5…13, Y 32,25…55,75, USB-C côté −Y (dépasse jusqu'à Y 31,6).
  Barrettes 0…8,5, carte Zero 11…12, composants jusqu'à 13,2, **USB-C 12…15,2** en X −0,5…8,5, Y 31,6…38,9.
  → poche dans la face par l'intérieur : X −5,5…13,5, Y 31…56,5 jusqu'à 13,7 au-dessus du PCB, et sous l'USB-C
  X −1…9, Y 31…39,5 jusqu'à 15,7 (avec 12,2 libres et une face de 6 mm : il reste 4,5 et 2,5 mm de bois).
  L'USB-C n'est pas accessible couvercle ouvert : programmer avant le montage, ou dévisser la carte (4 vis) et
  déficher la Zero.
- J1 câble PiBot, JST XH 4 coudée : X −6,2…6,2, Y 15…26,5, haut 6,1, ouverture vers −Y.
- **J2 volant, JST XH 4 coudée : X 17,45…29,85** (décalée de 1,6 vers −X, plus de jeu avec le plot de vis), Y 77,5…89, ouverture vers +Y.

## Dessous de la carte
- Plus rien d'enfiché : seulement les queues des traversants, ≈2,9 mm au plus (broches du sélecteur).
