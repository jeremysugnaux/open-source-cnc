"""Raccourcit le pied du clip Printables 6593 pour la rainure 6 JLCMC (chambre de 11 mm).

Usage : python3 raccourcir_pied.py 2020-ziptie-clip.stl clip_cable_pied_court.stl
La tête et le passage du collier ne changent pas. Contrôle la rotation dans la rainure.
"""
import sys
import numpy as np
import trimesh
from trimesh.transformations import rotation_matrix as rot
from shapely.geometry import Polygon

RETRAIT = 0.78      # à chaque bout : pied 11,95 -> 10,4
FOND = 0.2          # dégagement en plus sous le pied
R_COL = 3.0         # arrondi des 2 coins du col qui passent dans l'ouverture de 6,2
Y_PIED = 7.975      # dessus du pied dans le STL d'origine
Y_FACE = 10.025     # dessous de la tête = face du profilé
inter = trimesh.boolean.intersection
m = trimesh.load(sys.argv[1])


def bloc(y0, y1):
    return trimesh.creation.box(bounds=[[-20, y0, -5], [20, y1, 15]])


pied = inter([m, bloc(0, Y_PIED)])
reste = inter([m, bloc(Y_PIED - 0.5, 30)])        # tête + col, recouvre un peu le pied
reste = trimesh.boolean.union([inter([m, bloc(Y_PIED, 30)]),
                               inter([reste, trimesh.creation.box(bounds=[[-2, 0, 0.5], [2, 9, 5]])])])
g, d = pied.copy(), pied.copy()
g.apply_translation([-RETRAIT, 0, 0])
d.apply_translation([RETRAIT, 0, 0])
court = inter([g, d, bloc(pied.bounds[0][1] + 0.25 + FOND, 9)])
# col : 2 coins opposés arrondis pour tourner, 2 coins vifs gardés (butée à 90°)
cyl = trimesh.creation.cylinder(R_COL, 30, sections=180)
cyl.apply_transform(rot(np.pi / 2, [1, 0, 0]))
cyl.apply_translation([0, 9, 2.8])
butee = [trimesh.creation.box(bounds=[[min(0, x), 0, min(2.8, z)], [max(0, x), 20, max(2.8, z)]])
         for x, z in ((2.975, -1), (-2.975, 7))]
garde = trimesh.boolean.union([cyl] + butee)
reste = trimesh.boolean.union([inter([reste, bloc(Y_FACE, 30)]), inter([reste, garde, bloc(0, Y_FACE)])])
n = trimesh.boolean.union([reste, court])
assert n.is_watertight and n.body_count == 1
n.export(sys.argv[2])
print("pied", round(pied.extents[0], 2), "->", round(court.extents[0], 2), "| hors tout", n.extents.round(2))
# la tête est identique
ha, hb = (inter([x, bloc(Y_FACE + 0.01, 30)]) for x in (m, n))
assert trimesh.boolean.difference([ha, hb]).volume < 1e-3 and trimesh.boolean.difference([hb, ha]).volume < 1e-3

# rotation dans les deux variantes de rainure du plan JLCMC (lèvre, chambre, parois droites)
for nom, l, h, p in (("lèvre 2,0", 2.0, 4.1, 1.55), ("lèvre 1,8", 1.8, 4.5, 1.7)):
    f = 5.5 - (h - p)
    sec = Polygon([(-10, 0), (-3.1, 0), (-3.1, -l), (-5.5, -l), (-5.5, -l - p), (-f, -l - h), (f, -l - h),
                   (5.5, -l - p), (5.5, -l), (3.1, -l), (3.1, 0), (10, 0), (10, -10), (-10, -10)])
    R = trimesh.creation.extrude_polygon(sec, 40)
    R.apply_translation([0, 0, -20])
    for qui, x in (("origine", m), ("raccourci", n)):
        x = x.copy()
        x.apply_translation([0, -Y_FACE, -2.8])
        res = {}
        for ang in (90, 75, 60, 45, 30, 15, 0, -10, -20):
            vals = []
            for s in (1, -1):                       # les deux sens de rotation
                y = x.copy()
                y.apply_transform(rot(np.radians(s * ang), [0, 1, 0]))
                i = inter([y, R])
                vals.append(round(float(i.volume), 2) if len(i.faces) else 0)
            res[ang] = vals
        print(nom, qui, res)
