(TEST gSender - ESSAI A VIDE air cut, Z +20 mm)
(Zero piece : X0 Y0 coin avant-gauche, Z0 dessus de la piece)
(Fraise plate D6 - brut >= 160 x 110 mm - profondeur maxi 1.0 mm)
(ESSAI A VIDE : toutes les cotes Z sont relevees de 20 mm)
(la fraise ne descend jamais sous Z19, pas de contact)
G21 G90 G17 G94 G54
G0 Z45 (depart : monte avant tout deplacement XY)
G0 X0 Y0
M3 S10000
G4 P3 (attente montee en vitesse broche)
G0 Z30
(1 - Carre 40 x 40 a coins chanfreines, 2 passes de 0.5 mm)
G0 X15 Y10
G0 Z21
G1 Z19.5 F150
G1 X45 Y10 F600
G1 X50 Y15 F600
G1 X50 Y45 F600
G1 X45 Y50 F600
G1 X15 Y50 F600
G1 X10 Y45 F600
G1 X10 Y15 F600
G1 X15 Y10 F600
G1 Z19 F150
G1 X45 Y10 F600
G1 X50 Y15 F600
G1 X50 Y45 F600
G1 X45 Y50 F600
G1 X15 Y50 F600
G1 X10 Y45 F600
G1 X10 Y15 F600
G1 X15 Y10 F600
G0 Z30
(2 - Cercle D30 : passe G2 a -0.5 puis passe G3 a -1.0)
G0 X70 Y30
G0 Z21
G1 Z19.5 F150
G2 X70 Y30 I15 J0 F600
G1 Z19 F150
G3 X70 Y30 I15 J0 F600
G0 Z30
(3 - Helice D16 rayon 8 : descente 2 tours jusqu a -1.0 + tour de finition)
G0 X136 Y30
G0 Z21
G1 Z20 F150
G3 X136 Y30 Z19.5 I-8 J0 F600
G3 X136 Y30 Z19 I-8 J0 F600
G3 X136 Y30 I-8 J0 F600
G0 Z30
(4 - Rampe : descente progressive 0 -> -0.8 sur 50 mm puis remontee)
G0 X10 Y65
G0 Z21
G1 Z20 F150
G1 X60 Y65 Z19.2 F600
G1 X10 Y72 Z20 F600
G0 Z30
(5 - Texte CNC grave a 0.3 mm, hauteur 20 mm)
G0 X92.071 Y87.071
G0 Z21
G1 Z19.7 F150
G3 X92.071 Y72.929 I-7.071 J-7.071 F600
G0 Z30
G0 X98 Y70
G0 Z21
G1 Z19.7 F150
G1 X98 Y90 F600
G1 X112 Y70 F600
G1 X112 Y90 F600
G0 Z30
G0 X137.071 Y87.071
G0 Z21
G1 Z19.7 F150
G3 X137.071 Y72.929 I-7.071 J-7.071 F600
G0 Z30
(Fin : relevage, arret broche, retour au-dessus du zero)
G0 Z45
M5
G0 X0 Y0
M30
