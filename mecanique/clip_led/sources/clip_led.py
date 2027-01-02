"""Clip de bande LED pour la rainure 6 des profilés JLCMC (TXCJ), pièce unique à imprimer.

Usage : python3 clip_led.py <dossier de sortie>
Coupe dessinée dans le plan (y, z) : y = 0 face du profilé, y > 0 vers l'intérieur de la
machine, z = 0 axe de la rainure. Extrusion le long de la rainure (= hauteur d'impression).
"""
import json, math, os, sys
import cadquery as cq

ANGLE = 20.0      # inclinaison vers le bas (degrés)
BANDE = 10.0      # largeur de la bande
EPAISSEUR = 5.0   # épaisseur de la bande avec sa gaine
JEU_L, JEU_E = 0.3, 0.6
LONGUEUR = 10.0   # longueur du clip le long du profilé
FOND = 1.6        # fond du logement, au plus mince
LANGUETTE, CRAN = 1.0, 0.6     # les 2 languettes souples et leur cran
# pied quart de tour : cotes du clip de câble déjà essayé dans la machine
PIED_X = 5.6
COL = 2.975
PIED = [(COL, 2.05), (5.19, 2.05), (5.19, 3.0), (2.45, 5.8)]   # (demi-largeur, profondeur)
R_COL = 3.0

a = math.radians(ANGLE)
n = (math.cos(a), -math.sin(a))      # sortie de la lumière
t = (math.sin(a), math.cos(a))       # vers le haut, le long de la largeur
W, E = BANDE + JEU_L, EPAISSEUR + JEU_E
Z0 = 0.35                            # recentre la tête sur la rainure
# milieu du fond : le bord bas du fond est à FOND de la face
O = (FOND + W / 2 * t[0], Z0 - 0.5)


def P(u, v):
    """u = le long de la largeur (haut +), v = profondeur depuis le fond vers la lumière."""
    return (round(O[0] + u * t[0] + v * n[0], 4), round(O[1] + u * t[1] + v * n[1], 4))


def coupe_tete():
    h, b, g, c = W / 2, -W / 2, LANGUETTE, CRAN
    return [
        (0, P(h + g, 0)[1]), P(h + g, 0), P(h + g, E + 2.0), P(h + 0.3, E + 2.0),      # languette du haut
        P(h - c, E + 0.9), P(h - c, E + 0.6), P(h, E), P(h, 0),                        # cran
        P(b, 0), P(b, E), P(b + c, E + 0.6), P(b + c, E + 0.9),                        # cran du bas
        P(b - 0.3, E + 2.0), P(b - g, E + 2.0), P(b - g, -0.3),                        # languette du bas
        (0, P(b - g, 0)[1] - 0.2),
    ]


def coupe_pied():
    g = [(-d, -w) for w, d in PIED]
    return [(0.5, -COL), (-PIED[0][1], -COL)] + g[1:] + [(-d, w) for w, d in reversed(PIED[1:])] + [(-PIED[0][1], COL), (0.5, COL)]


def extr(pts, L):
    return cq.Workplane("YZ").polyline(pts).close().extrude(L)


def clip():
    tete = extr(coupe_tete(), LONGUEUR)
    pied = extr(coupe_pied(), PIED_X)
    # 2 coins opposés arrondis pour passer, 2 coins vifs = butée à 90°
    cx = PIED_X / 2

    def garde(prof, y0, y1):
        # solide de révolution autour de l'axe de la rainure, prof = [(rayon, y)]
        g = cq.Workplane("XY").polyline([(0, y0)] + prof + [(0, y1)]).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((cx, 0, 0))
        for sx, sz in ((1, 1), (-1, -1)):
            g = g.union(cq.Workplane("XY").box(8, y1 - y0, 8).translate((cx + 4 * sx, (y0 + y1) / 2, 4 * sz)))
        return g
    col = pied.intersect(garde([(R_COL, -PIED[0][1]), (R_COL, 0)], -PIED[0][1], 0))
    bas = pied.intersect(garde([(w, -d) for w, d in reversed(PIED[1:])], -PIED[-1][1], -PIED[0][1]))
    return tete.union(col).union(bas)


def bande():
    b = -W / 2
    return extr([P(b, 0.02), P(b + BANDE, 0.02), P(b + BANDE, EPAISSEUR), P(b, EPAISSEUR)], 60).translate((-25, 0, 0))


if __name__ == "__main__":
    out = sys.argv[1]
    c = clip()
    assert c.solids().size() == 1 and c.val().isValid()
    bb = c.val().BoundingBox()
    print("encombrement x %.1f  y %.1f..%.1f  z %.1f..%.1f  volume %.2f cm3" % (bb.xlen, bb.ymin, bb.ymax, bb.zmin, bb.zmax, c.val().Volume() / 1000))
    cq.exporters.export(c, os.path.join(out, "clip_led.step"))
    # STL posé sur le plateau : extrusion vers le haut, pied à plat côté plateau
    imp = c.rotate((0, 0, 0), (0, 1, 0), -90)
    b2 = imp.val().BoundingBox()
    imp = imp.translate((-(b2.xmin + b2.xmax) / 2, -(b2.ymin + b2.ymax) / 2, -b2.zmin))
    cq.exporters.export(imp, os.path.join(out, "clip_led.stl"), tolerance=0.02, angularTolerance=0.1)
