"""Support de câble emboîté sur 2 têtes de vis M6 (DIN 912) voisines des plaques du bâti, entraxe 20.

Repère : z = 0 sur la plaque, longueur le long de x, têtes en x = ±10. STL posé dessus vers le plateau.
Usage : python3 clip_vis.py [dossier]
"""
import sys
import cadquery as cq

ENTRAXE = 20.0
D_TETE, H_TETE, E_RONDELLE = 10.0, 6.0, 1.6       # DIN 912 M6 + rondelle 12 x 1,6
D_ALESAGE = 10.7
D_NERVURES = 9.9       # 6 nervures qui s'écrasent sur la tête ; plus petit = plus serré
LARG, LONG = 14.4, 34.4
Z0, Z_TETE, Z1 = 1.9, E_RONDELLE + H_TETE + 0.1, 10.4
COL_L, COL_H = 4.0, 2.0                           # passage du collier


def clip():
    p = cq.Workplane("XY").workplane(offset=Z0).slot2D(LONG, LARG).extrude(Z1 - Z0).faces(">Z").edges().chamfer(0.6)
    for s in (-1, 1):
        x = s * ENTRAXE / 2
        h = Z_TETE - Z0
        trou = cq.Workplane("XY", origin=(x, 0, Z0)).circle(D_ALESAGE / 2).extrude(h)
        for k in range(6):
            nerv = (cq.Workplane("XY", origin=(D_NERVURES / 2 + 0.5, 0, Z0 + 0.8)).circle(0.5).extrude(h)
                    .union(cq.Workplane("XY", origin=(D_NERVURES / 2 + 1, 0, Z0 + 0.8)).rect(1, 1).extrude(h)))
            trou = trou.cut(nerv.rotate((0, 0, 0), (0, 0, 1), 30 + 60 * k).translate((x, 0, 0)))
        p = p.cut(trou)
    p = p.cut(cq.Workplane("XY", origin=(0, 0, Z1 - 1.3 - COL_H - 1.0)).box(COL_L, 40, COL_H, centered=(True, True, False)))
    # V peu profond où le câble se cale
    v = cq.Workplane("YZ").polyline([(-2.3, Z1 + 1), (-2.3, Z1), (-1, Z1 - 1.3), (1, Z1 - 1.3), (2.3, Z1), (2.3, Z1 + 1)])
    return p.cut(v.close().extrude(30, both=True))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    p = clip()
    assert p.val().isValid() and p.solids().size() == 1
    cq.exporters.export(p.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, 0, Z1)), out + "/clip_cable_2_vis.stl", tolerance=0.02)
    # contrôle sur MP-003 : 2 positions possibles autour de la vis en bas à droite
    vis = [(x, y) for x in (10, 30) for y in (-30, -10, 10)] + [(50, -30), (50, -10)]
    for nom, c, a in (("verticale", (10, -20), 90), ("horizontale", (20, -30), 0)):
        q = p.rotate((0, 0, 0), (0, 0, 1), a).translate((c[0], c[1], 0))
        for x, y in vis:
            t = (cq.Workplane("XY", origin=(x, y, 0)).circle(6).extrude(E_RONDELLE)
                 .union(cq.Workplane("XY", origin=(x, y, E_RONDELLE)).circle(D_TETE / 2).extrude(H_TETE)))
            i = q.intersect(t)
            v = i.val().Volume() if i.solids().size() else 0
            if v > 0.001:
                print(nom, (x, y), "serrage nervures", round(v, 2), "mm3")
