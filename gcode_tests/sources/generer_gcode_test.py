#!/usr/bin/env python3
"""Genere les G-codes de test (gSender / CNCjs / interface maison).

Usage : python3 generer_gcode_test.py   -> ecrit les .nc dans le dossier parent.

Hypotheses : zero piece X0 Y0 = coin avant-gauche, Z0 = dessus de la piece.
Brut conseille : MDF ou bois tendre >= 160 x 110 x 10 mm, bien bride.
Fraise : plate O6 mm. Profondeur maxi dans la matiere : 1,0 mm.
"""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

Z_SUR = 10.0        # hauteur de securite (au-dessus de la piece)
Z_APPROCHE = 1.0    # approche rapide avant plongee
F_XY = 600          # avance de coupe (prudente)
F_Z = 150           # avance de plongee
S = 10000           # broche

def fmt(v):
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s

class G:
    def __init__(self, dz):
        self.dz = dz            # decalage Z (0 = usinage, +20 = essai a vide)
        self.l = []
    def c(self, t): self.l.append(f"({t})")
    def raw(self, t): self.l.append(t)
    def z(self, v): return fmt(v + self.dz)
    def rapide_xy(self, x, y): self.raw(f"G0 X{fmt(x)} Y{fmt(y)}")
    def monte(self): self.raw(f"G0 Z{self.z(Z_SUR)}")
    def plonge(self, zc):
        self.raw(f"G0 Z{self.z(Z_APPROCHE)}")
        self.raw(f"G1 Z{self.z(zc)} F{F_Z}")
    def ligne(self, x, y, zc=None):
        zs = f" Z{self.z(zc)}" if zc is not None else ""
        self.raw(f"G1 X{fmt(x)} Y{fmt(y)}{zs} F{F_XY}")
    def arc(self, sens, x, y, i, j, zc=None):
        zs = f" Z{self.z(zc)}" if zc is not None else ""
        self.raw(f"{sens} X{fmt(x)} Y{fmt(y)}{zs} I{fmt(i)} J{fmt(j)} F{F_XY}")

def programme(dz, titre):
    g = G(dz)
    g.c(titre)
    g.c("Zero piece : X0 Y0 coin avant-gauche, Z0 dessus de la piece")
    g.c("Fraise plate D6 - brut >= 160 x 110 mm - profondeur maxi 1.0 mm")
    if dz:
        g.c(f"ESSAI A VIDE : toutes les cotes Z sont relevees de {fmt(dz)} mm")
        g.c(f"la fraise ne descend jamais sous Z{fmt(dz - 1.0)}, pas de contact")
    g.raw("G21 G90 G17 G94 G54")
    g.raw("G0 Z" + g.z(Z_SUR + 15) + " (depart : monte avant tout deplacement XY)")
    g.raw("G0 X0 Y0")
    g.raw(f"M3 S{S}")
    g.raw("G4 P3 (attente montee en vitesse broche)")
    g.monte()

    # 1) Carre 40x40 a coins chanfreines 5 mm, 2 passes de 0.5 mm
    g.c("1 - Carre 40 x 40 a coins chanfreines, 2 passes de 0.5 mm")
    x0, y0, a, ch = 10, 10, 40, 5
    pts = [(x0+ch, y0), (x0+a-ch, y0), (x0+a, y0+ch), (x0+a, y0+a-ch),
           (x0+a-ch, y0+a), (x0+ch, y0+a), (x0, y0+a-ch), (x0, y0+ch), (x0+ch, y0)]
    g.rapide_xy(*pts[0])
    for zc in (-0.5, -1.0):
        g.plonge(zc) if zc == -0.5 else g.raw(f"G1 Z{g.z(zc)} F{F_Z}")
        for p in pts[1:]:
            g.ligne(*p)
    g.monte()

    # 2) Cercle D30 : G2 a -0.5 puis G3 a -1.0
    g.c("2 - Cercle D30 : passe G2 a -0.5 puis passe G3 a -1.0")
    cx, cy, r = 85, 30, 15
    g.rapide_xy(cx - r, cy)
    g.plonge(-0.5)
    g.arc("G2", cx - r, cy, r, 0)
    g.raw(f"G1 Z{g.z(-1.0)} F{F_Z}")
    g.arc("G3", cx - r, cy, r, 0)
    g.monte()

    # 3) Helice : 2 tours de 0.5 mm puis un tour de finition a plat
    g.c("3 - Helice D16 rayon 8 : descente 2 tours jusqu a -1.0 + tour de finition")
    hx, hy, hr = 128, 30, 8
    g.rapide_xy(hx + hr, hy)
    g.raw(f"G0 Z{g.z(Z_APPROCHE)}")
    g.raw(f"G1 Z{g.z(0)} F{F_Z}")
    g.arc("G3", hx + hr, hy, -hr, 0, -0.5)
    g.arc("G3", hx + hr, hy, -hr, 0, -1.0)
    g.arc("G3", hx + hr, hy, -hr, 0)
    g.monte()

    # 4) Rampe lineaire aller-retour
    g.c("4 - Rampe : descente progressive 0 -> -0.8 sur 50 mm puis remontee")
    g.rapide_xy(10, 65)
    g.raw(f"G0 Z{g.z(Z_APPROCHE)}")
    g.raw(f"G1 Z{g.z(0)} F{F_Z}")
    g.ligne(60, 65, -0.8)
    g.ligne(10, 72, 0)
    g.monte()

    # 5) Texte "CNC" grave a 0.3 mm (hauteur 20 mm)
    g.c("5 - Texte CNC grave a 0.3 mm, hauteur 20 mm")
    zt = -0.3
    def lettre_C(xg):
        # arc de rayon 10 centre (xg+10, 80) de 45 a 315 deg (ouverture a droite)
        rc, ccx, ccy = 10, xg + 10, 80
        sx, sy = ccx + rc*math.cos(math.radians(45)), ccy + rc*math.sin(math.radians(45))
        ex, ey = ccx + rc*math.cos(math.radians(315)), ccy + rc*math.sin(math.radians(315))
        g.rapide_xy(sx, sy)
        g.plonge(zt)
        g.arc("G3", ex, ey, ccx - sx, ccy - sy)
        g.monte()
    def lettre_N(xg):
        g.rapide_xy(xg, 70)
        g.plonge(zt)
        g.ligne(xg, 90); g.ligne(xg + 14, 70); g.ligne(xg + 14, 90)
        g.monte()
    lettre_C(75); lettre_N(98); lettre_C(120)

    # Fin
    g.c("Fin : relevage, arret broche, retour au-dessus du zero")
    g.raw(f"G0 Z{g.z(Z_SUR + 15)}")
    g.raw("M5")
    g.raw("G0 X0 Y0")
    g.raw("M30")
    return "\n".join(g.l) + "\n"

if __name__ == "__main__":
    for nom, dz, t in [("test_gsender_usinage.nc", 0, "TEST gSender - usinage leger MDF, profondeur maxi 1 mm"),
                       ("test_gsender_essai_a_vide.nc", 20, "TEST gSender - ESSAI A VIDE air cut, Z +20 mm")]:
        with open(os.path.join(OUT, nom), "w", newline="\n") as f:
            f.write(programme(dz, t))
        print("ecrit", nom)
