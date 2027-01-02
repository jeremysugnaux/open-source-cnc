"""Clip de bande LED pour la rainure 6 des profilés JLCMC (TXCJ), pièce unique à imprimer.

Usage : python3 clip_led.py <dossier de sortie>
Coupe dessinée dans le plan (y, z) : y = 0 face du profilé, y > 0 vers l'intérieur de la
machine, z = 0 axe de la rainure. Extrusion le long de la rainure (= hauteur d'impression).
"""
import json, math, os, sys
import cadquery as cq

ANGLE = 15.0      # inclinaison vers le bas (degrés)
BANDE = 10.0      # largeur de la base plate de la bande
BORD = 0.3        # petit bord droit de la base, avant le demi-rond
EPAISSEUR = 5.0   # hauteur au sommet du demi-rond
JEU = 0.15        # jeu autour de la bande
LONGUEUR = 10.0   # longueur du clip le long du profilé
FOND = 0.8        # fond du logement, au plus mince (en bas)
BAS, V_BAS = 1.2, 2.9         # lèvre fixe du bas : épaisseur, hauteur de prise sur le rond
HAUT, V_HAUT = 0.9, 2.6       # languette souple du haut
FENTE, RACINE = 0.8, 0.9      # fente derrière la languette : largeur, matière laissée au fond
# pied quart de tour : cotes du clip de câble déjà essayé dans la machine
PIED_X = 5.6
COL = 2.975
PIED = [(COL, 2.05), (5.19, 2.05), (5.19, 3.0), (2.45, 5.8)]   # (demi-largeur, profondeur)
R_COL = 3.0

a = math.radians(ANGLE)
n = (math.cos(a), -math.sin(a))      # sortie de la lumière
t = (math.sin(a), math.cos(a))       # vers le haut, le long de la largeur
W = BANDE + 2 * JEU
# milieu du fond : le bord bas du fond est à FOND de la face
O = (FOND + W / 2 * t[0], 0.0)


def P(u, v):
    """u = le long de la largeur (haut +), v = profondeur depuis le fond vers la lumière."""
    return (round(O[0] + u * t[0] + v * n[0], 4), round(O[1] + u * t[1] + v * n[1], 4))


def rond(v_max, n=10):
    """Contour du demi-rond de la bande + JEU, de la base jusqu'à la hauteur v_max : [(demi-largeur, v)]."""
    f = EPAISSEUR - BORD
    r = ((BANDE / 2) ** 2 + f ** 2) / (2 * f)
    c = EPAISSEUR - r
    v0 = BORD
    return [(math.sqrt((r + JEU) ** 2 - (v - c) ** 2), v) for v in (v0 + (v_max - v0) * i / n for i in range(n + 1))]


def coupe_tete():
    h, b = W / 2, -W / 2
    creux = -(P(h, 0)[0] - RACINE) / math.cos(a)      # profondeur de la fente
    up, lo = rond(V_HAUT), rond(V_BAS)
    return ([(0, P(h + HAUT, creux)[1]), P(h + HAUT, creux), P(h + HAUT, V_HAUT + 0.7), P(h + 0.2, V_HAUT + 0.9)]   # languette
            + [P(u, v) for u, v in reversed(up)]
            + [P(h, creux), P(h - FENTE, creux), P(h - FENTE, 0), P(b, 0)]                                        # fente, fond
            + [P(-u, v) for u, v in lo]                                                                          # lèvre fixe
            + [P(b + 0.1, V_BAS + 0.6), P(b - BAS + 0.5, V_BAS + 0.4), P(b - BAS, V_BAS - 0.3), P(b - BAS, 0), (0, P(b - BAS, 0)[1])])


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


def bande(L=60, x0=-25):
    """Bande bombée : base plate, bord droit de BORD, arc jusqu'à EPAISSEUR."""
    b = -W / 2
    g, d, m = b + JEU, b + JEU + BANDE, 0
    return (cq.Workplane("YZ").moveTo(*P(g, 0.02)).lineTo(*P(d, 0.02)).lineTo(*P(d, BORD))
            .threePointArc(P(m, EPAISSEUR), P(g, BORD)).close().extrude(L).translate((x0, 0, 0)))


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
