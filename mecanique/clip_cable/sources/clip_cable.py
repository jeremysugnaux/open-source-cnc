"""Clip quart de tour pour colliers de serrage, rainure 6 JLCMC série 20 (TXCJ).

Repère : x le long de la rainure, y en travers, z vers l'extérieur (0 = face du profilé).
Pièce dessinée en position verrouillée. Imprimée couchée, x vers le haut, sans support.
Usage : python3 clip_cable.py [dossier de sortie]
"""
import sys
from pathlib import Path
import cadquery as cq

L_PIED = 5.6        # largeur du pied, passe dans l'ouverture de 6,2
D_COL = 5.7         # col rond, tourne dans l'ouverture
Z_TAPER = 3.4       # profondeur où la chambre commence à se rétrécir à 45°
Z_FOND = 5.3        # dessous du pied (fond de rainure à 6,1 au minimum)
TETE_Y, TETE_X, TETE_Z = 14.0, 8.0, 6.0
TUN_X, TUN_Z, TUN_Z0 = 5.0, 1.8, 1.8   # passage : colliers jusqu'à 4,8 mm de large

PIEDS = {"A": 10.5, "B": 9.6}                      # longueur du pied (chambre : 11)
JEUX = {"1": 1.8, "2": 2.0, "3": 2.2, "4": 2.4}    # espace tête-pied (lèvre : 1,8 ou 2,0)
ESSAI = ["A1", "A2", "A3", "A4", "B2", "B3"]


def clip(longueur, jeu, repere=None):
    r, w = longueur / 2, L_PIED / 2
    # pied : profil (y, z) avec flancs à 45°, extrudé le long de x
    b = r - (Z_FOND - Z_TAPER)
    pied = (cq.Workplane("YZ")
            .polyline([(-r, -jeu), (r, -jeu), (r, -Z_TAPER), (b, -Z_FOND), (-b, -Z_FOND), (-r, -Z_TAPER)])
            .close().extrude(L_PIED).translate((-w, 0, 0)))
    # rampe d'entrée sous la lèvre, de chaque côté
    for s in (1, -1):
        pied = pied.cut(cq.Workplane("XZ").polyline(
            [(s * w, -jeu), (s * (w - 1.2), -jeu), (s * w, -jeu - 0.5)]).close().extrude(20, both=True))
    # 2 coins opposés arrondis (ils passent en tournant), 2 coins vifs (butée après 90°)
    cone = (cq.Workplane("XZ").polyline([(0, 0), (r, 0), (r, -Z_TAPER), (b, -Z_FOND), (0, -Z_FOND)])
            .close().revolve(360, (0, 0, 0), (0, 1, 0)))
    vifs = (cq.Workplane("XY").box(10, 20, 20, centered=False).translate((-10, 0, -20))
            .union(cq.Workplane("XY").box(10, 20, 20, centered=False).translate((0, -20, -20))))
    pied = pied.intersect(cone.union(vifs))
    col = (cq.Workplane("XY").circle(D_COL / 2).extrude(-(jeu + 1)).translate((0, 0, 0.5))
           .intersect(cq.Workplane("XY").box(L_PIED, 20, 20)))
    # tête : même plan d'appui que le pied à l'impression (x = -w)
    c = 2.0
    y = TETE_Y / 2
    tete = (cq.Workplane("YZ")
            .polyline([(-y, 0), (y, 0), (y, TETE_Z - c), (y - c, TETE_Z), (-y + c, TETE_Z), (-y, TETE_Z - c)])
            .close().extrude(TETE_X).translate((-w, 0, 0)))
    tunnel = (cq.Workplane("XY").box(TUN_X, 40, TUN_Z, centered=(True, True, False))
              .translate((-w + TETE_X / 2, 0, TUN_Z0)))
    p = tete.cut(tunnel).union(col).union(pied)
    if repere:
        t = (cq.Workplane("YZ", origin=(-w + TETE_X, 0, 2.9)).text(repere, 5, -0.4, kind="bold"))
        p = p.cut(t)
    return p


def a_plat(p):
    """Position d'impression : couché, x vers le haut, posé à z = 0."""
    p = p.rotate((0, 0, 0), (0, 1, 0), -90)
    return p.translate((0, 0, -p.val().BoundingBox().zmin))


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    (out / "tailles").mkdir(parents=True, exist_ok=True)
    plateau = []
    for k, nom in enumerate(ESSAI):
        p = a_plat(clip(PIEDS[nom[0]], JEUX[nom[1]], nom))
        assert p.val().isValid() and p.solids().size() == 1
        cq.exporters.export(p, str(out / "tailles" / f"clip_{nom}.stl"), tolerance=0.02)
        plateau.append(p.val().translate(cq.Vector(k // 2 * 18, k % 2 * 20, 0)))
    cq.exporters.export(cq.Workplane(cq.Compound.makeCompound(plateau)), str(out / "essai_6_tailles.stl"), tolerance=0.02)
    cq.exporters.export(clip(PIEDS["A"], JEUX["2"]), str(out / "clip_A2.step"))
