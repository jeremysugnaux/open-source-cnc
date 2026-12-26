# Pendant rév. C – cotes pour le boîtier Fusion (26 déc. 2026)

Repère boîtier : X centré, Y = 0 côté câble, Z = 0 au dos. Repère du STEP `sortie/carte_pendant_revC.step` (= KiCad) :
X_boîtier = X_step − 139, Y_boîtier = Y_step + 190, Z_step = 0 sous le PCB.

## Carte
- PCB 78 × 80 × 1,6 : X −39…39, Y 10…90. Coins haut R3 ; encoches bas R5,5 centrées (±37 ; 10,5).
- 4 trous M2,5 (Ø2,7) : (−35,5 ; 86,5) (35,5 ; 86,5) (−33 ; 20) (33 ; 20).
- Hauteur proposée pour un boîtier de 41 : dessus PCB Z 24 (dessous 22,4).

## Dessus de la carte
- Sélecteur d'axe Legion MFR01 (C312620), axe (−20 ; 64) : corps Ø32 × 14 posé sur le PCB, canon M10 × 5,5, axe Ø6 qui dépasse de 14 au-dessus du corps (méplat sur 6,5). 2 ergots Ø4 × 1,5 en (−20 ; 75) et (−20 ; 53). Découpe panneau : Ø10 + 2 × Ø4,1 à 22 d'entraxe. Face ≤ 3 mm d'épaisseur sur Ø34 (poche par l'intérieur) + écrou M10.
- Poussoirs 12 × 12, hauteur 12 au-dessus du PCB (tige carrée ≈3,8) : PAS (12 ; 70), ZÉRO (−22 ; 33), PAUSE (22 ; 33).
- 3 LED 0805 pour guides de lumière Ø3 : .01 (2 ; 57), .1 (12 ; 57), 1 (22 ; 57).
- J1 câble PiBot, JST XH 4 coudée : X −6,2…6,2, Y 15…26,5, haut 6,1, ouverture vers −Y. Le câble a la fiche RJ12 à l'autre bout (côté PiBot) et passe dans le presse-étoupe.
- J2 volant, JST XH 4 coudée : X 19,05…31,45, Y 77,5…89, ouverture vers +Y.

## Dessous de la carte
- ESP32-S3-Zero-M enfichée, centre (3 ; 44), 18 × 23,5, USB-C côté −Y. Hauteur totale ≈15,2 sous le PCB (barrettes 8,5 + entretoise 2,5 + carte 1 + USB 3,2).
- Broches du sélecteur : ≈2,9 sous le PCB.
