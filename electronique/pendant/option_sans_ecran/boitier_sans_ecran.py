"""Boîtier imprimé 3D du pendant sans écran (volant 60 mm + 2 sélecteurs rotatifs + 2 boutons + LED), rév. B, 9 déc. 2026.
usage : python3 boitier_sans_ecran.py <dossier_sortie>   (pip install cadquery)
Vues et assemblage complet (PCB, volant, sélecteurs…) : python3 assemblage_sans_ecran.py <dossier_sortie>
Repère : X largeur centrée, Y longueur (0 = bas, côté câble), Z épaisseur (0 = dos, D = face).
Cotes du volant et des boutons marquées (?) : mesurer les pièces reçues puis relancer.
"""
import os, sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "."
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
W, L, D, R, PAROI, H_FACE = 95.0, 180.0, 55.0, 8.0, 3.0, 16.0
MPG_Y, MPG_DECOUPE, MPG_PCD, MPG_TROU = 127.0, 62.0, 72.0, 4.3      # (?)
# sélecteurs rotatifs 1P12T métal (canon M9 x 0,75, ergot anti-rotation) : AXE à gauche, PAS à droite
SEL_Y, SEL_X, SEL_D, SEL_ERGOT_R, SEL_ERGOT_D = 68.0, (-24.0, 24.0), 9.6, 7.0, 3.2   # ergot (?) : mesurer
SEL_REPERES = [["0", "X", "Y", "Z", "A"], [".01", ".1", "1"]]       # gravés autour, pas de 30°
BTN_Y, BTN_X, BTN_D = 30.0, (-24.0, 24.0), 12.2                      # boutons Ø12 ZÉRO (gauche), PAUSE (droite) (?)
LED_Y, LED_X, LED_D = 30.0, (0,), 5.1                                # LED d'état 5 mm avec clip
PE_Z, PE_D = 25.0, 16.3
VIS = [(-W / 2 + 8, 8), (W / 2 - 8, 8), (-W / 2 + 8, L - 8), (W / 2 - 8, L - 8)]
CARTE = (70.0, 50.0, 42.0)   # PCB 70 × 50 (pcb/), centre Y ; trous à 3 mm des bords (rév. B : remonté de 7 mm, place du presse-étoupe)
CARTE_TROUS = [(-32, -22), (32, -22), (-32, 22), (32, 22)]
AIMANTS = [(-30, 15), (30, 15), (-30, 165), (30, 165)]


def bloc(w, l, h, r, z0=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(0, l / 2).rect(w, l).extrude(h).edges("|Z").fillet(r)


def trou(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def face():
    z0 = D - H_FACE
    f = bloc(W, L, H_FACE, R, z0).cut(bloc(W - 2 * PAROI, L - 2 * PAROI, H_FACE - PAROI, R - PAROI, z0).translate((0, PAROI, 0)))
    for x, y in VIS:
        f = f.union(trou(x, y, 9, z0, H_FACE - PAROI)).cut(trou(x, y, 4.2, z0 - 0.1, 6))
    zf = D - PAROI - 1
    f = f.cut(trou(0, MPG_Y, MPG_DECOUPE, zf, PAROI + 2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        f = f.cut(trou(MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a), MPG_TROU, zf, PAROI + 2))
    for x in BTN_X:
        f = f.cut(trou(x, BTN_Y, BTN_D, zf, PAROI + 2))
    for x in LED_X:
        f = f.cut(trou(x, LED_Y, LED_D, zf, PAROI + 2))
    for x, reps in zip(SEL_X, SEL_REPERES):
        f = f.cut(trou(x, SEL_Y, SEL_D, zf, PAROI + 2))
        f = f.cut(trou(x, SEL_Y + SEL_ERGOT_R, SEL_ERGOT_D, D - PAROI - 0.1, 1.6))   # ergot : trou borgne 1,5 mm côté intérieur
        a0 = -30 * (len(reps) - 1) / 2
        for k, t in enumerate(reps):
            a = math.radians(90 - (a0 + 30 * k))
            f = f.cut(cq.Workplane("XY").workplane(offset=D - 0.6).center(x + 15 * math.cos(a), SEL_Y + 15 * math.sin(a))
                      .text(t, 4.0, 1.0, halign="center", valign="center"))
    for x, t in zip(BTN_X, ("ZERO", "PAUSE")):
        f = f.cut(cq.Workplane("XY").workplane(offset=D - 0.6).center(x, BTN_Y - 11).text(t, 4.0, 1.0, halign="center", valign="center"))
    levre = (bloc(W - 2 * PAROI, L - 2 * PAROI, 2, R - PAROI, z0 - 2).translate((0, PAROI, 0))
             .cut(bloc(W - 2 * PAROI - 2.4, L - 2 * PAROI - 2.4, 2, R - PAROI - 1.2, z0 - 2).translate((0, PAROI + 1.2, 0))))
    return percer_bas(f.union(levre))


def percer_bas(s):
    return s.cut(cq.Workplane("XZ", origin=(0, PAROI + 1, 0)).center(0, PE_Z).circle(PE_D / 2).extrude(PAROI + 2))


def coque(h=None):
    h = D - H_FACE if h is None else h
    c = bloc(W, L, h, R).cut(bloc(W - 2 * PAROI, L - 2 * PAROI, h, R - PAROI, PAROI).translate((0, PAROI, 0)))
    for x, y in VIS:
        c = c.union(trou(x, y, 9, 0, h)).cut(trou(x, y, 3.4, -0.1, h + 1)).cut(trou(x, y, 6.2, -0.1, 3.1))
    cy = CARTE[2]
    for dx, dy in CARTE_TROUS:
        c = c.union(trou(dx, cy + dy, 7, PAROI, 5)).cut(trou(dx, cy + dy, 2.5, PAROI + 0.1, 5))
    for x, y in AIMANTS:
        c = c.cut(trou(x, y, 10.2, PAROI - 0.2, 3.2))
    c = c.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, L - 18).slot2D(14, 6, 90).extrude(PAROI + 0.2))
    return percer_bas(c)

def face_alu(ep=4.0):
    """Face avant plate en alu (usinable sur la CNC) : remplace la face imprimée, sur une coque pleine hauteur."""
    z0 = D - ep
    f = bloc(W, L, ep, R, z0)
    for x, y in VIS:   # fraisures M3 à 90°
        f = f.cut(trou(x, y, 3.4, z0 - 0.1, ep + 0.2))
        f = f.cut(cq.Workplane("XY").workplane(offset=D - 1.8).center(x, y).circle(1.7).workplane(offset=1.9).circle(3.6).loft())
    f = f.cut(trou(0, MPG_Y, MPG_DECOUPE, z0 - 0.1, ep + 0.2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        f = f.cut(trou(MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a), MPG_TROU, z0 - 0.1, ep + 0.2))
    for x in BTN_X:
        f = f.cut(trou(x, BTN_Y, BTN_D, z0 - 0.1, ep + 0.2))
    for x in LED_X:
        f = f.cut(trou(x, LED_Y, LED_D, z0 - 0.1, ep + 0.2))
    for x, reps in zip(SEL_X, SEL_REPERES):
        f = f.cut(trou(x, SEL_Y, SEL_D, z0 - 0.1, ep + 0.2))
        f = f.cut(trou(x, SEL_Y + SEL_ERGOT_R, SEL_ERGOT_D, z0 - 0.1, 1.6))   # ergot : poche Ø3,2 × 1,5 au dos
        a0 = -30 * (len(reps) - 1) / 2
        for k, t in enumerate(reps):
            a = math.radians(90 - (a0 + 30 * k))
            f = f.cut(cq.Workplane("XY").workplane(offset=D - 0.3).center(x + 15 * math.cos(a), SEL_Y + 15 * math.sin(a))
                      .text(t, 4.0, 1.0, halign="center", valign="center"))   # gravure 0,3 mm à la fraise à graver
    for x, t in zip(BTN_X, ("ZERO", "PAUSE")):
        f = f.cut(cq.Workplane("XY").workplane(offset=D - 0.3).center(x, BTN_Y - 11).text(t, 4.0, 1.0, halign="center", valign="center"))
    return f


def coque_pour_face_alu(ep=4.0):
    return coque(D - ep)


def pieces_boitier():
    return {"sans_ecran_face_avant": face(), "sans_ecran_coque_arriere": coque(),
            "alu_face_avant_4mm": face_alu(), "sans_ecran_coque_pour_face_alu": coque_pour_face_alu()}


if __name__ == "__main__":
    pieces = pieces_boitier()
    for nom, p in pieces.items():
        dossier = OUT
        if nom in ("alu_face_avant_4mm", "sans_ecran_coque_pour_face_alu"):
            dossier = os.path.join(OUT, "face_alu_sur_coque_imprimee")
            os.makedirs(dossier, exist_ok=True)
        cq.exporters.export(p, os.path.join(dossier, nom + ".step"))
        cq.exporters.export(p, os.path.join(dossier, nom + ".stl"), tolerance=0.05, angularTolerance=0.2)
        print(nom, round(p.val().Volume() / 1000, 1), "cm3")
