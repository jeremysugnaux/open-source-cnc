"""Carte complète du pendant rév. C en STEP : carte KiCad (export_pcb_step.sh) + ESP32-S3-Zero enfichée dessus.
usage : python3 carte_complete.py <pcb_kicad.step> <sortie.step>
Repère du STEP = repère KiCad : X = kx, Y = -ky, Z = 0 sous le PCB (dessus du PCB à Z = 1,6).
Repère boîtier : X_boitier = X - 139, Y_boitier = Y + 190.
"""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import pieces_reelles as P
from step_xcaf import Assemblage
ZERO_C = (4.0, 44.0)                       # centre de la carte Zero dans le repère boîtier (comme gen_pcb.py)
a = Assemblage("carte_pendant_rev_C")
a.step("carte_PCB", sys.argv[1])
# la Zero est enfichée SUR le dessus (rév. C2) : le modèle (fait pour pendre sous le PCB) est retourné autour de Y
Z = {n: (wp.rotate((0, 0, 0), (0, 1, 0), 180), c) for n, (wp, c) in P.esp32_s3_zero().items()}
a.groupe("ESP32-S3-Zero-M", Z, ZERO_C[0] + 139.0, ZERO_C[1] - 190.0, 1.6)
a.ecrire(sys.argv[2])
print("ok", sys.argv[2])
