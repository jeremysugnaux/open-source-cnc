"""Support du tuyau d'aspiration, vissé dans la rainure latérale du chariot X (profilé 20x40 de gauche).

Repère de la pièce : u en travers, w en s'éloignant du profilé (w = 0 contre l'alu), z le long du tuyau.
Le V accepte un tuyau de 30 à 50 mm sans rien changer, tenu par 2 colliers.
Usage : python3 support_tuyau.py [dossier]
"""
import sys
import cadquery as cq

HAUT = 60.0            # longueur le long du tuyau
PIED = 32.0            # largeur contre le profilé (face de 40)
FOND = 4.0             # plastique sous la rondelle : vis M5x10 -> 5 mm dans la rainure
W_V = 10.5             # fond du V (tête + rondelle noyées dessous)
V_PLAT = 12.0          # largeur du fond du V
V_HAUT, EP = 19.0, 5.0 # hauteur des ailes, épaisseur
Z_VIS = (17.0, 43.0)   # entraxe 26
Z_COLLIER = (6.0, 54.0)
COL_L, COL_H = 5.6, 2.6   # collier jusqu'à 4,8 mm


def support():
    a, b = PIED / 2, V_PLAT / 2
    e = EP * 2 ** 0.5
    prof = [(-a, 0), (a, 0), (a, a - b + W_V - e), (b + V_HAUT + e / 2, W_V + V_HAUT - e / 2), (b + V_HAUT, W_V + V_HAUT),
            (b, W_V), (-b, W_V), (-b - V_HAUT, W_V + V_HAUT), (-b - V_HAUT - e / 2, W_V + V_HAUT - e / 2), (-a, a - b + W_V - e)]
    p = cq.Workplane("XY").polyline(prof).close().extrude(HAUT)
    for z in Z_VIS:
        trou = cq.Workplane("XZ", origin=(0, 0, z)).circle(2.75).extrude(-60)
        tete = cq.Workplane("XZ", origin=(0, FOND, z)).circle(5.75).extrude(-60)
        p = p.cut(trou).cut(tete)
    for z in Z_COLLIER:
        p = p.cut(cq.Workplane("XY", origin=(0, 5.5, z)).box(80, COL_H, COL_L))
    return p


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    p = support()
    assert p.val().isValid() and p.solids().size() == 1
    cq.exporters.export(p, out + "/support_tuyau.stl", tolerance=0.03)
    cq.exporters.export(p, out + "/support_tuyau.step")
    bb = p.val().BoundingBox()
    print("encombrement", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), "volume cm3", round(p.val().Volume() / 1000, 1))
