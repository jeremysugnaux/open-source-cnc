"""Buse venturi maison pour micro-brouillard (rév. A, 14 déc 2026).

Deux pièces en alu (6082 ou 2017) : bloc venturi 36 × 20 × 18 et bras de fixation 100 × 20 × 6.
Usage : python3 buse_venturi.py <dossier_sortie>
Repère du bloc : X = axe du jet (0 = arrière, entrée d'air), Y = largeur (0 au milieu),
Z = hauteur (0 = face de fixation). Axe du jet à Z = 9.
"""
import sys, os
import cadquery as cq
from cadquery import exporters

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
L, W, H, ZJ = 36.0, 20.0, 18.0, 9.0
COL = 22.0          # début du col (fin du cône d'entrée)
COL_L = 3.0         # longueur du col
D_COL = 0.8         # Ø du col (venturi)
D_AIR = 2.5         # Ø des passages d'air amont et aval
D_HUILE = 0.6       # Ø du trou d'aspiration d'huile, débouche au milieu du col
X_HUILE = COL + COL_L / 2

blk = cq.Workplane("XY").box(L, W, H, centered=(False, True, False)).edges("|X").fillet(1.5)

def cyl(d, length, origin, direction):
    return cq.Solid.makeCylinder(d / 2, length, cq.Vector(*origin), cq.Vector(*direction))

def cone(d, origin, direction):
    # pointe de foret 118° : hauteur = d/2 / tan(59°)
    h = (d / 2) / 1.664
    return cq.Solid.makeCone(d / 2, 0, h, cq.Vector(*origin), cq.Vector(*direction))

cuts = []
# entrée d'air M5 (avant-trou 4,2 prof. 7) à l'arrière, puis Ø2,5 jusqu'au col (cône 118°)
cuts.append(cyl(4.2, 7, (0, 0, ZJ), (1, 0, 0)))
cuts.append(cyl(D_AIR, COL - 7, (7, 0, ZJ), (1, 0, 0)))
cuts.append(cone(D_AIR, (COL, 0, ZJ), (1, 0, 0)))
# col Ø0,8
cuts.append(cyl(D_COL, COL_L + 1.0, (COL - 0.5, 0, ZJ), (1, 0, 0)))
# diffuseur : Ø2,5 depuis l'avant jusqu'à la fin du col (cône vers l'arrière)
x_diff = COL + COL_L + (D_AIR / 2) / 1.664
cuts.append(cyl(D_AIR, L - x_diff, (x_diff, 0, ZJ), (1, 0, 0)))
cuts.append(cone(D_AIR, (x_diff, 0, ZJ), (-1, 0, 0)))
# sortie M6 (avant-trou 5, prof. 7) pour raccord M6 → tube Ø4 ou buse droite
cuts.append(cyl(5.0, 7, (L, 0, ZJ), (-1, 0, 0)))
# huile : M5 sur le flanc +Y (avant-trou 4,2 prof. 6), puis Ø0,6 jusqu'au col
cuts.append(cyl(4.2, 6, (X_HUILE, W / 2, ZJ), (0, -1, 0)))
cuts.append(cyl(D_HUILE, W / 2 - 6 + 0.5, (X_HUILE, W / 2 - 6, ZJ), (0, -1, 0)))
# fixation : 2 × M4 (avant-trou 3,3 prof. 6) dessous
for x in (8.0, 30.0):
    cuts.append(cyl(3.3, 6, (x, 0, 0), (0, 0, 1)))
for c in cuts:
    blk = blk.cut(cq.Workplane().add(c))

# bras de fixation 100 × 20 × 6 : trou de pivot Ø6,5 + lumière 4,5 × 50 pour les 2 vis M4 du bloc
bras = (cq.Workplane("XY").box(100, 20, 6, centered=(False, True, False)).edges("|Z").fillet(4)
        .faces(">Z").workplane().pushPoints([(10 - 50, 0)]).hole(6.5)
        .faces(">Z").workplane().center(60 - 50, 0).slot2D(50 + 4.5, 4.5, 0).cutThruAll())

exporters.export(blk, os.path.join(OUT, "buse_venturi_bloc.step"))
exporters.export(blk, os.path.join(OUT, "buse_venturi_bloc.stl"))
exporters.export(bras, os.path.join(OUT, "buse_venturi_bras.step"))
exporters.export(bras, os.path.join(OUT, "buse_venturi_bras.stl"))
# assemblage : bloc posé sur le bras (vis M4 dans la lumière)
asm = cq.Assembly()
asm.add(bras, name="bras", color=cq.Color(0.7, 0.72, 0.75))
asm.add(blk, name="bloc", loc=cq.Location(cq.Vector(60 - 19, 0, 6)), color=cq.Color(0.55, 0.65, 0.8))
asm.save(os.path.join(OUT, "buse_venturi_assemblage.step"))
print("volume bloc", round(blk.val().Volume()), "mm3")
