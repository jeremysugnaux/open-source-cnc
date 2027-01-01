#!/usr/bin/env python3
"""G-code de controle au stylo, A4 paysage. Chaque trait est aborde depuis la gauche et l'avant :
le jeu du stylo et des vis decale alors tous les traits pareil et ne fausse pas les cotes."""
from pathlib import Path
X0, Y0, X1, Y1 = 50, 30, 250, 180      # rectangle 200 x 150, diagonales 250
D = 5                                  # depassement aux coins, et recul avant chaque trait
TRACE, LEVE, FIN, F, FZ, FD = -2, 5, 20, 800, 300, 1500   # F trace, FZ hauteur, FD deplacement
g = ["(CONTROLE EQUERRAGE - STYLO SUR FEUILLE A4 EN PAYSAGE)",
     "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
     "(Zero Z = pointe du stylo qui touche juste le papier)",
     "(Trace a Z-2, leve a Z5, fin a Z20)",
     "(Vitesses : trace F800, deplacement F1500, hauteur F300. Aucun G0)",
     "G21 G17 G90 G94", "G54", f"G1 Z{LEVE} F{FZ}"]

def trait(pts, recul=(-D, -D)):
    x, y = pts[0]
    g.append(f"G1 X{x+recul[0]:g} Y{y+recul[1]:g} F{FD}")
    g.append(f"G1 X{x:g} Y{y:g} F{FD}")
    g.append(f"G1 Z{TRACE} F{FZ}")
    for i, (a, b) in enumerate(pts[1:]):
        g.append(f"G1 X{a:g} Y{b:g}" + (f" F{F}" if i == 0 else ""))
    g.append(f"G1 Z{LEVE} F{FZ}")

def signe(c, x, y):                    # 5 x 8 mm
    t = {"1": [[(1, 6), (3, 8), (3, 0)]],
         "2": [[(0, 8), (5, 8), (5, 4), (0, 4), (0, 0), (5, 0)]],
         "3": [[(0, 8), (5, 8), (5, 0), (0, 0)], [(1, 4), (5, 4)]],
         "4": [[(4, 0), (4, 8), (0, 3), (5, 3)]],
         "X": [[(0, 0), (5, 8)], [(0, 8), (5, 0)]],
         "Y": [[(0, 8), (2.5, 4), (5, 8)], [(2.5, 4), (2.5, 0)]]}[c]
    for l in t: trait([(x+a, y+b) for a, b in l])

g.append("(1. Rectangle 200 x 150)")
trait([(X0-D, Y0), (X1+D, Y0)]); trait([(X0-D, Y1), (X1+D, Y1)])
trait([(X0, Y0-D), (X0, Y1+D)]); trait([(X1, Y0-D), (X1, Y1+D)])
g.append("(2. Numeros des coins)")
signe("1", 35, 15); signe("2", 260, 15); signe("3", 260, 187); signe("4", 35, 187)
g.append("(3. Cercle diametre 100)")
g += [f"G1 X95 Y100 F{FD}", f"G1 X100 Y105 F{FD}", f"G1 Z{TRACE} F{FZ}",
      f"G3 X200 Y105 I50 J0 F{F}", "G3 X100 Y105 I-50 J0", f"G1 Z{LEVE} F{FZ}"]
g.append("(4. Jeu en X : bas aborde par la gauche, haut par la droite)")
trait([(125, 85), (125, 105)], (-10, 0)); trait([(125, 105), (125, 125)], (10, 0))
signe("X", 112, 101)
g.append("(5. Jeu en Y : gauche aborde par l'avant, droite par l'arriere)")
trait([(140, 105), (160, 105)], (0, -10)); trait([(160, 105), (180, 105)], (0, 10))
signe("Y", 157, 112)
g.append("(6. Retour sur le coin 1 : doit retomber sur le meme trait)")
trait([(X0-D, Y0), (X0+15, Y0)]); trait([(X0, Y0-D), (X0, Y0+15)])
g += [f"G1 Z{FIN} F{FZ}", f"G1 X0 Y0 F{FD}", "M30"]
(Path(__file__).parent.parent / "controle_equerrage_A4.nc").write_text("\n".join(g) + "\n", "ascii")

# Variante G0 : stylo leve a la vitesse maxi du yaml ; descente et trace restent en G1
import re
g0 = []
for l in g:
    if l.startswith("G1") and (l.endswith(f"F{FD}") or l in (f"G1 Z{LEVE} F{FZ}", f"G1 Z{FIN} F{FZ}")):
        l = re.sub(r" F\d+$", "", "G0" + l[2:])
    g0.append(l.replace("deplacement F1500, hauteur F300. Aucun G0", "descente F300, stylo leve en G0"))
(Path(__file__).parent.parent / "controle_equerrage_A4_G0.nc").write_text("\n".join(g0) + "\n", "ascii")
