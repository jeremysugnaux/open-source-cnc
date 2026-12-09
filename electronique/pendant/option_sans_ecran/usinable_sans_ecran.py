"""Boîtier du pendant sans écran, version USINÉE sur la CNC de jéjé (alu ou bois massif huilé), rév. B, 9 déc. 2026.
usage : python3 usinable_sans_ecran.py <dossier_sortie> [alu|bois|les_deux]      (pip install cadquery)

Principe : empilage de plaques, tout se fait en 3 axes, à plat, sans perçage sur les côtés :
  face avant (trous + gravures, poches d'allègement au dos)  +  2 cadres identiques  +  dos (presse-étoupe, PCB, aimants)
Vis M3 traversantes depuis le dos jusque dans la face (alu : taraudée M3 ; bois : inserts à visser M3).
Machine : course 700 × 520 × 100 -> les plaques (95 × 180) et les épaisseurs (≤ 22 mm) passent largement.
Fraise ronde : tous les angles intérieurs ont un rayon ≥ 4 mm (fraise Ø 6 ou moins) ; trous < 6 mm au foret.
Même repère que boitier_sans_ecran.py : X largeur centrée, Y longueur (0 = bas), Z épaisseur (0 = dos).
"""
import os, sys, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boitier_sans_ecran import (W, L, R, MPG_Y, MPG_DECOUPE, MPG_PCD, MPG_TROU, SEL_Y, SEL_X, SEL_D, SEL_ERGOT_R,
                                SEL_ERGOT_D, SEL_REPERES, BTN_Y, BTN_X, BTN_D, LED_Y, LED_X, LED_D, CARTE, CARTE_TROUS)

R_INT = 4.0                      # rayon des angles intérieurs (fraise Ø 6)
MATIERES = {
    # face, cadre (×2), dos, paroi des cadres, épaisseur laissée autour des sélecteurs/boutons (lamage au dos)
    "alu":  dict(face=5.0, cadre=20.0, dos=4.0, paroi=5.0, lamage=3.0, gravure=0.3),
    "bois": dict(face=8.0, cadre=22.0, dos=6.0, paroi=7.0, lamage=3.5, gravure=0.8),
}
VIS = [(-W / 2 + 8, 8), (W / 2 - 8, 8), (-W / 2 + 8, L - 8), (W / 2 - 8, L - 8)]   # mêmes que la version imprimée
PE = (0.0, 82.0, 16.3)           # presse-étoupe M16 dans le DOS, entre le PCB et le volant (pas de perçage latéral en 3 axes)
AIMANTS = [(-30, 30), (30, 30), (-30, 150), (30, 150)]


def plaque(ep, z0):
    return cq.Workplane("XY").workplane(offset=z0).center(0, L / 2).rect(W, L).extrude(ep).edges("|Z").fillet(R)


def cyl(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def interieur(m, z0, h):
    p = m["paroi"]
    return (cq.Workplane("XY").workplane(offset=z0).center(0, L / 2).rect(W - 2 * p, L - 2 * p).extrude(h)
            .edges("|Z").fillet(max(R - p, R_INT)))


def coins_vis(z0, h, d=11.0):
    return [cyl(x, y, d, z0, h) for x, y in VIS]


def cadre(m, z0):
    c = plaque(m["cadre"], z0).cut(interieur(m, z0 - 0.1, m["cadre"] + 0.2))
    for b in coins_vis(z0, m["cadre"]):          # bossages de vis dans les angles (raccordés à la paroi)
        c = c.union(b)
    for x, y in VIS:
        c = c.cut(cyl(x, y, 3.4, z0 - 0.1, m["cadre"] + 0.2))
    return c


def face(m, z0):
    ep = m["face"]; zf = z0 + ep
    f = plaque(ep, z0)
    # lamages au dos : la tôle/le bois ne garde que m["lamage"] autour des sélecteurs, boutons, LED (canon court)
    lam = ep - m["lamage"]
    if lam > 0.05:
        for x in SEL_X:
            f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(x, SEL_Y).circle(15).extrude(lam + 0.1))
        f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(0, BTN_Y).slot2D(2 * abs(BTN_X[0]) + 18, 18)
                  .extrude(lam + 0.1))
    for x, y in VIS:   # alu : taraudage M3 (avant-trou 2,5) ; bois : insert à visser M3 (avant-trou 4,0)
        f = f.cut(cyl(x, y, 2.5 if m is MATIERES["alu"] else 4.0, z0 - 0.1, ep - 1.0))
    f = f.cut(cyl(0, MPG_Y, MPG_DECOUPE, z0 - 0.1, ep + 0.2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        f = f.cut(cyl(MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a), MPG_TROU, z0 - 0.1, ep + 0.2))
    for x in BTN_X:
        f = f.cut(cyl(x, BTN_Y, BTN_D, z0 - 0.1, ep + 0.2))
    for x in LED_X:
        f = f.cut(cyl(x, LED_Y, LED_D, z0 - 0.1, ep + 0.2))
    zl = z0 + max(lam, 0)
    for x, reps in zip(SEL_X, SEL_REPERES):
        f = f.cut(cyl(x, SEL_Y, SEL_D, z0 - 0.1, ep + 0.2))
        f = f.cut(cyl(x, SEL_Y + SEL_ERGOT_R, SEL_ERGOT_D, zl - 0.1, 1.6))   # poche d'ergot au fond du lamage
        a0 = -30 * (len(reps) - 1) / 2
        for k, t in enumerate(reps):
            a = math.radians(90 - (a0 + 30 * k))
            f = f.cut(cq.Workplane("XY").workplane(offset=zf - m["gravure"]).center(x + 15 * math.cos(a), SEL_Y + 15 * math.sin(a))
                      .text(t, 4.0, 1.0, halign="center", valign="center"))
    for x, t in zip(BTN_X, ("ZERO", "PAUSE")):
        f = f.cut(cq.Workplane("XY").workplane(offset=zf - m["gravure"]).center(x, BTN_Y - 11)
                  .text(t, 4.0, 1.0, halign="center", valign="center"))
    return f


def dos(m):
    ep = m["dos"]
    d = plaque(ep, 0.0)
    for x, y in VIS:   # passage vis M3 + fraisure (vis tête fraisée M3)
        d = d.cut(cyl(x, y, 3.4, -0.1, ep + 0.2))
        d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(3.6).workplane(offset=1.9).circle(1.7).loft())
    x, y, dpe = PE
    d = d.cut(cyl(x, y, dpe, -0.1, ep + 0.2))
    cy = CARTE[2]
    for dx, dy in CARTE_TROUS:   # entretoises M2,5 × 6 pour le PCB (vis par l'extérieur, tête fraisée)
        d = d.cut(cyl(dx, cy + dy, 2.7, -0.1, ep + 0.2))
    for x, y in AIMANTS:
        d = d.cut(cyl(x, y, 10.2, -0.1, min(3.2, ep - 1.0)))   # aimants Ø10 × 3 collés par l'extérieur
    d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, L - 18).slot2D(14, 6, 90).extrude(ep + 0.2))  # suspension
    return d


def boitier(nom):
    m = MATIERES[nom]
    z = 0.0
    out = {}
    out["dos"] = dos(m); z += m["dos"]
    out["cadre_1"] = cadre(m, z); z += m["cadre"]
    out["cadre_2"] = cadre(m, z); z += m["cadre"]
    out["face"] = face(m, z); z += m["face"]
    return out, z


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    quoi = sys.argv[2] if len(sys.argv) > 2 else "les_deux"
    os.makedirs(OUT, exist_ok=True)
    for nom in (["alu", "bois"] if quoi == "les_deux" else [quoi]):
        pieces, D = boitier(nom)
        print(nom, "épaisseur totale", D, "mm")
        for k, p in pieces.items():
            if k == "cadre_2": continue          # identique au cadre 1 : en faire 2
            f = os.path.join(OUT, "usine_%s_%s" % (nom, k.replace("cadre_1", "cadre_x2")))
            cq.exporters.export(p, f + ".step")
            cq.exporters.export(p, f + ".stl", tolerance=0.05, angularTolerance=0.2)
            print(" ", k, round(p.val().Volume() / 1000, 1), "cm3")
