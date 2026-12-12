(TEST gSender - usinage leger MDF, profondeur maxi 1 mm)
(Zero piece : X0 Y0 coin avant-gauche, Z0 dessus de la piece)
(Fraise plate D6 - brut >= 160 x 110 mm - profondeur maxi 1.0 mm)
G21 G90 G17 G94 G54
G0 Z25 (depart : monte avant tout deplacement XY)
G0 X0 Y0
M3 S10000
G4 P3 (attente montee en vitesse broche)
G0 Z10
(1 - Carre 40 x 40 a coins chanfreines, 2 passes de 0.5 mm)
G0 X15 Y10
G0 Z1
G1 Z-0.5 F150
G1 X45 Y10 F600
G1 X50 Y15 F600
G1 X50 Y45 F600
G1 X45 Y50 F600
G1 X15 Y50 F600
G1 X10 Y45 F600
G1 X10 Y15 F600
G1 X15 Y10 F600
G1 Z-1 F150
G1 X45 Y10 F600
G1 X50 Y15 F600
G1 X50 Y45 F600
G1 X45 Y50 F600
G1 X15 Y50 F600
G1 X10 Y45 F600
G1 X10 Y15 F600
G1 X15 Y10 F600
G0 Z10
(2 - Cercle D30 : passe G2 a -0.5 puis passe G3 a -1.0)
G0 X70 Y30
G0 Z1
G1 Z-0.5 F150
G2 X70 Y30 I15 J0 F600
G1 Z-1 F150
G3 X70 Y30 I15 J0 F600
G0 Z10
(3 - Helice D16 rayon 8 : descente 2 tours jusqu a -1.0 + tour de finition)
G0 X136 Y30
G0 Z1
G1 Z0 F150
G3 X136 Y30 Z-0.5 I-8 J0 F600
G3 X136 Y30 Z-1 I-8 J0 F600
G3 X136 Y30 I-8 J0 F600
G0 Z10
(4 - Rampe : descente progressive 0 -> -0.8 sur 50 mm puis remontee)
G0 X10 Y65
G0 Z1
G1 Z0 F150
G1 X60 Y65 Z-0.8 F600
G1 X10 Y72 Z0 F600
G0 Z10
(5 - Texte CNC grave a 0.3 mm, hauteur 20 mm)
G0 X92.071 Y87.071
G0 Z1
G1 Z-0.3 F150
G3 X92.071 Y72.929 I-7.071 J-7.071 F600
G0 Z10
G0 X98 Y70
G0 Z1
G1 Z-0.3 F150
G1 X98 Y90 F600
G1 X112 Y70 F600
G1 X112 Y90 F600
G0 Z10
G0 X137.071 Y87.071
G0 Z1
G1 Z-0.3 F150
G3 X137.071 Y72.929 I-7.071 J-7.071 F600
G0 Z10
(Fin : relevage, arret broche, retour au-dessus du zero)
G0 Z25
M5
G0 X0 Y0
M30
