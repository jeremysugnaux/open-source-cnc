(!!! NON ESSAYE SUR LA MACHINE : premier passage a vide, broche coupee, fraise 20 mm au-dessus !!!)
(Met X0 Y0 de G54 au coin de la piece, station D, arriere milieu)
(AVANT : origine machine faite. La fraise monte en haut puis va au-dessus du coin)
(Z reste a regler sur la piece, comme d'habitude)
G21 G90 G17 G94
M5
G53 G0 Z-5
G58
G0 X0 Y0
G4 P0.1
G10 L20 P1 X0 Y0
G54
M30
