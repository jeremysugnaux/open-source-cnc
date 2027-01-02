(4 - PALIERS DE VITESSE Z. 50 mm libres au-dessus)
(SANS BROCHE. Zero X Y = axes au milieu, zero Z = stylo au contact)
G21 G17 G90 G94
G54
M5
G1 Z5 F300
G1 X0 Y0 F1500
(palier 1000)
G1 Z35 F1000
G1 Z5
G1 Z35 F1000
G1 Z5
G1 Z35 F1000
G1 Z5
G1 Z35 F1000
G1 Z5
G1 Z35 F1000
G1 Z5
(MSG, Palier Z 1500 mm/min. Continuer si le precedent etait propre)
M0
(palier 1500)
G1 Z35 F1500
G1 Z5
G1 Z35 F1500
G1 Z5
G1 Z35 F1500
G1 Z5
G1 Z35 F1500
G1 Z5
G1 Z35 F1500
G1 Z5
(MSG, Palier Z 2000 mm/min. Continuer si le precedent etait propre)
M0
(palier 2000)
G1 Z35 F2000
G1 Z5
G1 Z35 F2000
G1 Z5
G1 Z35 F2000
G1 Z5
G1 Z35 F2000
G1 Z5
G1 Z35 F2000
G1 Z5
(MSG, Palier Z 2500 mm/min. Continuer si le precedent etait propre)
M0
(palier 2500)
G1 Z35 F2500
G1 Z5
G1 Z35 F2500
G1 Z5
G1 Z35 F2500
G1 Z5
G1 Z35 F2500
G1 Z5
G1 Z35 F2500
G1 Z5
G1 Z1 F300
G1 Z0 F60
(MSG, Le stylo doit juste toucher, comme au depart)
M0
G1 X0 Y0 F1500
G1 Z20 F300
M30
