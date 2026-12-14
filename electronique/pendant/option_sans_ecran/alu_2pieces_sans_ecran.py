"""Boîtier ALU en 2 PIÈCES du pendant sans écran (rév. B), 9 déc. 2026 : coque creusée dans la masse + couvercle plat.
usage : python3 alu_2pieces_sans_ecran.py <dossier_sortie> [D]      (pip install cadquery)

Principe (plus fin et plus beau que l'empilage de usinable_sans_ecran.py) :
  - COQUE : face avant + parois d'un seul bloc (aucun joint visible sur le dessus), poche usinée par l'arrière ;
  - COUVERCLE : plaque de 3 mm encastrée dans une feuillure à l'arrière, 4 vis M3 tête fraisée dans des bossages taraudés.
Pour gagner l'épaisseur :
  - l'ESP32 est soudé directement sur le PCB (sans barrettes femelles : −6 mm) ;
  - le PCB est monté tourné de 180° (régulateur + borniers sous les boutons ZÉRO/PAUSE, moins profonds que les sélecteurs) ;
  - entretoises M2,5 × 5, couvercle 3 mm.
Fraise ronde : angles intérieurs de la poche R ≥ 6 (fraise Ø 10 à longue coupe, poche de 36 à 38 mm de profondeur).
Même repère que boitier_sans_ecran.py : X largeur centrée, Y longueur (0 = bas), Z épaisseur (0 = dos, D = face).
"""
import os, sys, math
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from boitier_sans_ecran import (W, L, R, MPG_Y, MPG_DECOUPE, MPG_PCD, MPG_TROU, SEL_Y, SEL_X, SEL_D, SEL_ERGOT_R,
                                SEL_ERGOT_D, SEL_REPERES, BTN_Y, BTN_X, BTN_D, LED_Y, LED_X, LED_D, CARTE, CARTE_TROUS)

D = 43.0              # épaisseur totale : la plus fine sans collision avec 1 mm de marge (assemblage_sans_ecran.py)
FACE = 5.0            # épaisseur de la face
LAMAGE = 3.0          # épaisseur laissée autour des sélecteurs / boutons / LED (longueur filetée des canons)
PAROI = 5.0           # parois latérales
COUV = 3.0            # couvercle
FEUILLURE = 2.5       # largeur de la feuillure du couvercle (il reste 2,5 mm de paroi autour)
R_POCHE = 6.0         # rayon mini des angles intérieurs (fraise Ø 10)
ENTRETOISE = 5.0      # entretoises M2,5 du PCB
GRAVURE = 0.3
CHANFREIN = 1.0       # chanfrein de l'arête du dessus (fraise à chanfreiner 90°)
VIS2 = [(-W / 2 + 10, 10), (W / 2 - 10, 10), (-W / 2 + 10, L - 10), (W / 2 - 10, L - 10)]   # bossages Ø 11
BOSSAGE = 11.0
PE = (0.0, 82.0, 16.3)                                  # presse-étoupe M16 dans le couvercle
AIMANTS = [(-30, 30), (30, 30), (-30, 150), (30, 150)]  # aimants Ø 10 × 2 (couvercle de 3 mm)


def cyl(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def contour_poche():
    """Intérieur moins les bossages, puis 'ouverture' de rayon R_POCHE : seule la zone qu'une fraise Ø 10 peut atteindre."""
    rect = cq.Workplane("XY").center(0, L / 2).rect(W - 2 * PAROI, L - 2 * PAROI).extrude(1).edges("|Z").fillet(R_POCHE)
    for x, y in VIS2:
        rect = rect.cut(cyl(x, y, BOSSAGE, -1, 3))
    fil = rect.faces("<Z").wires().vals()[0]
    w = fil.offset2D(-R_POCHE, "arc")[0].offset2D(R_POCHE, "arc")[0]
    return w


def poche(z0, h):
    f = cq.Face.makeFromWires(contour_poche().translate(cq.Vector(0, 0, z0)))
    return cq.Workplane("XY").add(cq.Solid.extrudeLinear(f, cq.Vector(0, 0, h)))


def plaque_couvercle(z0, h, jeu=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(0, L / 2)
            .rect(W - 2 * PAROI + 2 * FEUILLURE - 2 * jeu, L - 2 * PAROI + 2 * FEUILLURE - 2 * jeu).extrude(h)
            .edges("|Z").fillet(R_POCHE + FEUILLURE - jeu))


def coque(d=D):
    c = cq.Workplane("XY").center(0, L / 2).rect(W, L).extrude(d).edges("|Z").fillet(R)
    c = c.faces(">Z").edges().chamfer(CHANFREIN).faces("<Z").edges().chamfer(0.5)
    c = c.cut(plaque_couvercle(-0.1, COUV + 0.1))                        # feuillure du couvercle
    c = c.cut(poche(COUV - 0.05, d - FACE - COUV + 0.05))                # poche principale
    zl = d - FACE
    for x in SEL_X:                                                      # lamages sous la face (ne garder que LAMAGE)
        c = c.cut(cyl(x, SEL_Y, 30, zl - 0.1, FACE - LAMAGE + 0.1))
    c = c.cut(cq.Workplane("XY").workplane(offset=zl - 0.1).center(0, BTN_Y).slot2D(2 * abs(BTN_X[0]) + 18, 18)
              .extrude(FACE - LAMAGE + 0.1))
    for x, y in VIS2:                                                    # taraudage M3 (avant-trou 2,5 × 10)
        c = c.cut(cyl(x, y, 2.5, COUV - 0.1, 10))
    zf = d
    c = c.cut(cyl(0, MPG_Y, MPG_DECOUPE, zl - 1, FACE + 2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c = c.cut(cyl(MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a), MPG_TROU, zl - 1, FACE + 2))
    for x in BTN_X:
        c = c.cut(cyl(x, BTN_Y, BTN_D, zl - 1, FACE + 2))
    for x in LED_X:
        c = c.cut(cyl(x, LED_Y, LED_D, zl - 1, FACE + 2))
    zlam = d - LAMAGE
    for x, reps in zip(SEL_X, SEL_REPERES):
        c = c.cut(cyl(x, SEL_Y, SEL_D, zl - 1, FACE + 2))
        c = c.cut(cyl(x, SEL_Y + SEL_ERGOT_R, SEL_ERGOT_D, zlam - 0.1, 1.6))   # ergot : trou borgne côté intérieur
        a0 = -30 * (len(reps) - 1) / 2
        for k, t in enumerate(reps):
            a = math.radians(90 - (a0 + 30 * k))
            c = c.cut(cq.Workplane("XY").workplane(offset=zf - GRAVURE).center(x + 15 * math.cos(a), SEL_Y + 15 * math.sin(a))
                      .text(t, 4.0, 1.0, halign="center", valign="center"))
    for x, t in zip(BTN_X, ("ZERO", "PAUSE")):
        c = c.cut(cq.Workplane("XY").workplane(offset=zf - GRAVURE).center(x, BTN_Y - 11)
                  .text(t, 4.0, 1.0, halign="center", valign="center"))
    return c


def couvercle():
    d = plaque_couvercle(0.0, COUV, jeu=0.1)
    for x, y in VIS2:   # vis M3 tête fraisée
        d = d.cut(cyl(x, y, 3.4, -0.1, COUV + 0.2))
        d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(3.4).workplane(offset=1.8).circle(1.7).loft())
    x, y, dpe = PE
    d = d.cut(cyl(x, y, dpe, -0.1, COUV + 0.2))
    for dx, dy in CARTE_TROUS:   # entretoises M2,5 (vis tête fraisée par l'extérieur)
        d = d.cut(cyl(dx, CARTE[2] + dy, 2.7, -0.1, COUV + 0.2))
        d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(dx, CARTE[2] + dy).circle(2.8).workplane(offset=1.5)
                  .circle(1.35).loft())
    for x, y in AIMANTS:
        d = d.cut(cyl(x, y, 10.2, -0.1, 2.2))
    d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, L - 18).slot2D(14, 6, 90).extrude(COUV + 0.2))
    return d


def pieces(d=D):
    return {"coque": coque(d), "couvercle": couvercle()}


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    d = float(sys.argv[2]) if len(sys.argv) > 2 else D
    os.makedirs(OUT, exist_ok=True)
    for k, p in pieces(d).items():
        f = os.path.join(OUT, "alu2p_%s" % k)
        cq.exporters.export(p, f + ".step")
        cq.exporters.export(p, f + ".stl", tolerance=0.05, angularTolerance=0.2)
        print(k, round(p.val().Volume() / 1000, 1), "cm3", round(p.val().Volume() / 1000 * 2.7), "g")
