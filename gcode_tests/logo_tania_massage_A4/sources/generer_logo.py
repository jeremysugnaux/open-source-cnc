#!/usr/bin/env python3
"""Logo « Tania Massage » -> G-code pour UN stylo noir, feuille A4 en paysage.

Arcs : contour + hachures droites a 45 degres, plus ou moins serrees selon la
couleur d'origine. Texte : un seul trait par lettre, releve sur l'image du logo.

    pip install numpy pillow
    python3 generer_logo.py [dossier de sortie]

Ecrit logo_tania_massage_A4.nc et .png (apercu dessine a partir du G-code relu).
Zero X Y = coin avant gauche de la feuille, zero Z = pointe au contact.
"""
import math
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

FEUILLE = (297.0, 210.0)
LARGEUR = 220.0                 # mm, arc-en-ciel et texte
ECART = 15.0                    # mm, entre les arcs et le haut des majuscules
Z_TRACE, Z_LEVE = -2.5, 3.0
F_ARCS, F_TEXTE, F_DESCENTE = 1500, 800, 600
STYLO = 0.4                     # mm, pour l'apercu
JONCTION = 0.01                 # junction_deviation_mm par defaut de FluidNC
BLOCS = 16                      # planner_blocks par defaut de FluidNC

# Mesures en pixels sur l'image du logo : rayon exterieur, interieur, puis pas
# des hachures a l'horizontale (rouge, ocre, vert, creme). JAMBE = partie droite.
ARCS = [(173, 142.5, 4), (133.5, 103.5, 6.5), (94, 64, 10), (54, 24, 16)]
JAMBE = 4.0


# ---------------------------------------------------------------- arcs
def contour(R, r):
    """Contour ferme d'un arc, pieds a y = 0, en pixels."""
    def demi(rayon):
        n = max(60, int(rayon * 1.5))
        return [(-rayon, 0)] + [
            (-rayon * math.cos(math.pi * k / n), JAMBE + rayon * math.sin(math.pi * k / n))
            for k in range(n + 1)] + [(rayon, 0)]
    c = demi(R) + demi(r)[::-1]
    return c + c[:1]


def hachures(poly, pas, mini):
    """Segments a 45 degres (x - y = constante) a l'interieur du contour."""
    d = [x - y for x, y in poly]
    lignes = []
    for k in range(math.ceil(min(d) / pas), math.floor(max(d) / pas) + 1):
        c = (k + 1e-6) * pas
        t = []
        for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
            a, b = x0 - y0 - c, x1 - y1 - c
            if (a < 0) != (b < 0):
                u = a / (a - b)
                t.append((x0 + u * (x1 - x0), y0 + u * (y1 - y0)))
        t.sort()
        lignes += [[p, q] for p, q in zip(t[::2], t[1::2]) if math.dist(p, q) > mini]
    return lignes


def ordonner(segs, pos):
    """Toujours le bout de trait le plus proche, pour raccourcir les trajets."""
    reste, suite = list(segs), []
    while reste:
        i, inv = min(((i, v) for i in range(len(reste)) for v in (0, 1)),
                     key=lambda c: math.dist(pos, reste[c[0]][-c[1]]))
        s = reste.pop(i)
        suite.append(s[::-1] if inv else s)
        pos = suite[-1][-1]
    return suite


# ---------------------------------------------------------------- texte
# Axes des traits, en pixels de l'image du logo (y vers le bas).
HAUT, X_HAUT, BAS = 84.5, 112.1, 156.0      # majuscules, minuscules, ligne de base
CY, RO = 134.1, 21.6                        # rond commun a : a, g, e


def arc(cx, cy, rx, ry, a0, a1):
    """Angles en degres, sens trigo vu sur la feuille."""
    n = max(8, int(abs(a1 - a0) / 3))
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * k / n)),
             cy - ry * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def bezier(*p, n=24):
    """Courbes de Bezier cubiques bout a bout."""
    s = [p[0]]
    for i in range(0, len(p) - 1, 3):
        a, b, c, d = p[i:i + 4]
        for k in range(1, n + 1):
            t = k / n
            s.append(tuple((1 - t) ** 3 * a[j] + 3 * t * (1 - t) ** 2 * b[j]
                           + 3 * t * t * (1 - t) * c[j] + t ** 3 * d[j] for j in (0, 1)))
    return s


def lettre_a(x):
    return [arc(x - RO, CY, RO, RO, 0, 360), [(x, X_HAUT), (x, BAS)]]


def lettre_s(x):
    p = [(180.9, 116.3), (179, 114.1), (176.5, 112.5), (173.1, 112.5),
         (168.6, 112.5), (165, 115.6), (165, 119.4),
         (165, 125.6), (170.6, 128.1), (176.2, 131.5),
         (181.9, 134.8), (186.1, 138.0), (186.1, 143.1),
         (186.1, 150.0), (180.6, 155.6), (173.5, 155.6),
         (167.5, 155.6), (162.9, 153.1), (160.6, 148.7)]
    return [bezier(*[(x + a, b) for a, b in p])]


def lettre_g(x):
    c = x - 21.3
    return [arc(x - RO, CY, RO, RO, 0, 360),
            [(x, X_HAUT)] + bezier((x, 153.0), (x, 165.0), (c + 11.8, 174.7), (c, 174.7),
                                   (c - 7.5, 174.7), (c - 14.5, 171.2), (c - 18.7, 165.2))]


def lettre_e(cx):
    return [[(cx - 15.2, CY + 15.4)] + arc(cx, CY, RO, RO, 42, 323)]


TEXTE = ([[(445, HAUT), (482.8, HAUT)], [(463.9, HAUT), (463.9, BAS)]]
         + lettre_a(526.9)
         + [[(544, X_HAUT), (544, BAS)],
            [(544, 130.5)] + arc(562, 130.5, 18, 18, 180, 0) + [(580, BAS)]]
         + [[(598.5, X_HAUT), (598.5, BAS)],
            arc(598.5, 99.1, 2.6, 2.6, 0, 360) + arc(598.5, 99.1, 1.2, 1.2, 0, 360)]
         + lettre_a(657.1)
         + [[(712, BAS), (712, 83.5), (747.6, 155.5), (783.6, 83.5), (783.6, BAS)]]
         + lettre_a(842.7) + lettre_s(695.0) + lettre_s(730.7)
         + lettre_a(972.0) + lettre_g(1029.4) + lettre_e(1066.2))


# ---------------------------------------------------------------- G-code
def composer():
    """(arcs, texte) : listes de traits en mm sur la feuille."""
    k = LARGEUR / (2 * ARCS[0][0])
    xs = [p[0] for t in TEXTE for p in t]
    ys = [p[1] for t in TEXTE for p in t]
    kt = LARGEUR / (max(xs) - min(xs))
    h_arcs = (ARCS[0][0] + JAMBE) * k
    h_texte = (max(ys) - min(ys)) * kt
    bas = (FEUILLE[1] - h_arcs - ECART - h_texte) / 2
    y_arcs = bas + h_texte + ECART
    cx = FEUILLE[0] / 2
    mm = lambda t: [(cx + x * k, y_arcs + y * k) for x, y in t]
    arcs, pos = [], (0, 0)
    for R, r, pas in ARCS:
        c = contour(R, r)
        arcs.append(mm(c))
        arcs += ordonner([mm(s) for s in hachures(c, pas, 1.5 / k)], arcs[-1][-1])
    xm, yb = (min(xs) + max(xs)) / 2, max(ys)
    texte = [[(cx + (x - xm) * kt, bas + (yb - y) * kt) for x, y in t] for t in TEXTE]
    return arcs, texte


def ecrire(arcs, texte):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    L = ["(LOGO TANIA MASSAGE AU STYLO NOIR - FEUILLE A4 EN PAYSAGE)",
         "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
         "(Zero Z = pointe du stylo qui touche juste le papier)",
         f"(Trace a Z{f(Z_TRACE)}, leve a Z{f(Z_LEVE)}, fin a Z20)",
         "G21 G17 G90 G94", "G54", "G0 Z5"]
    for nom, groupe, av in (("ARCS", arcs, F_ARCS), ("TEXTE", texte, F_TEXTE)):
        L.append(f"({nom})")
        for t in groupe:
            L += [f"G0 X{f(t[0][0])} Y{f(t[0][1])}", f"G1 Z{f(Z_TRACE)} F{F_DESCENTE}"]
            for i, (x, y) in enumerate(t[1:]):
                L.append(f"G1 X{f(x)} Y{f(y)}" + (f" F{av}" if i == 0 else ""))
            L.append(f"G0 Z{f(Z_LEVE)}")
    return "\n".join(L + ["G0 Z20", "M30"]) + "\n"


def relire(texte):
    """Relit le G-code : liste de (x, y, z, avance), avance None en G0."""
    x = y = z = None
    mode, av, sortie = 0, 0.0, []
    for l in texte.splitlines():
        l = re.sub(r"\(.*?\)", "", l)
        bouge = False
        for c, v in re.findall(r"([A-Z])(-?[\d.]+)", l):
            v = float(v)
            if c == "G" and v in (0, 1):
                mode = int(v)
            elif c == "F":
                av = v
            elif c in "XYZ":
                bouge = True
                x, y, z = (v if c == "X" else x, v if c == "Y" else y,
                           v if c == "Z" else z)
        if bouge:
            sortie.append((x, y, z, av if mode else None))
    return sortie


def duree(mvts, vmax, acc):
    """Duree en secondes, acceleration comprise, avec la regle de FluidNC :
    vitesse de passage aux angles (junction deviation) et 16 blocs d'avance."""
    vmax = np.array(vmax) / 60
    acc = np.array(acc, float)
    P = np.array([[0 if v is None else v for v in m[:3]] for m in mvts], float)
    D = np.diff(P, axis=0)
    F = [m[3] for m in mvts[1:]]
    n = np.linalg.norm(D, axis=1)
    ok = n > 1e-9
    U = D[ok] / n[ok, None]
    n = n[ok]
    F = [f for f, o in zip(F, ok) if o]
    absU = np.maximum(np.abs(U), 1e-9)
    A = (acc / absU).min(axis=1)
    V = (vmax / absU).min(axis=1)
    V = np.array([v if f is None else min(v, f / 60) for v, f in zip(V, F)])
    # carre de la vitesse maxi a chaque jonction
    J = np.zeros(len(n) + 1)
    for i in range(1, len(n)):
        c = -float(U[i - 1] @ U[i])
        if c > 0.999999:
            continue
        if c < -0.999999:
            v2 = 1e9
        else:
            u = U[i] - U[i - 1]
            u = np.abs(u) / np.linalg.norm(u)
            aj = (acc / np.maximum(u, 1e-9)).min()
            s = math.sqrt(0.5 * (1 - c))
            v2 = aj * JONCTION * s / (1 - s)
        J[i] = min(v2, V[i - 1] ** 2, V[i] ** 2)
    # entree de chaque bloc : arret possible au bout des 16 blocs connus
    t, e = 0.0, 0.0
    N = len(n)
    for i in range(N):
        s2 = 0.0
        for k in range(min(N, i + BLOCS) - 1, i, -1):
            s2 = min(J[k], s2 + 2 * A[k] * n[k])
        s2 = min(s2, e + 2 * A[i] * n[i])
        p2 = min(V[i] ** 2, (e + s2) / 2 + A[i] * n[i])
        p2 = max(p2, e, s2)
        ve, vs, vp = math.sqrt(e), math.sqrt(s2), math.sqrt(p2)
        croise = n[i] - (2 * p2 - e - s2) / (2 * A[i])
        t += (2 * vp - ve - vs) / A[i] + max(0, croise) / vp
        e = s2
    return t


def controler(mvts):
    err = []
    if min(m[2] for m in mvts) < Z_TRACE:
        err.append("Z trop bas")
    for (x, y, _, _) in mvts:
        if x is not None and not (15 <= x <= FEUILLE[0] - 15 and 15 <= y <= FEUILLE[1] - 20):
            err.append(f"trop pres du bord : {x} {y}")
            break
    for a, b in zip(mvts, mvts[1:]):
        if b[3] is None and min(a[2], b[2]) < 0 and a[:2] != b[:2]:
            err.append("deplacement rapide stylo pose")
            break
    if mvts[-1][2] != 20:
        err.append("le stylo ne finit pas leve")
    return err


def apercu(mvts, chemin):
    e = 16                       # pixels par mm, puis reduction de moitie
    im = Image.new("L", (int(FEUILLE[0] * e), int(FEUILLE[1] * e)), 255)
    d, p = ImageDraw.Draw(im), []
    for x, y, z, _ in mvts:
        if z < 0:
            p.append((x * e, (FEUILLE[1] - y) * e))
        elif p:
            d.line(p, fill=25, width=round(STYLO * e), joint="curve")
            p = []
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(chemin, optimize=True)


def main():
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent)
    arcs, texte = composer()
    code = ecrire(arcs, texte)
    mvts = relire(code)
    err = controler(mvts)
    if err:
        sys.exit("REFUSE : " + " ; ".join(err))
    (sortie / "logo_tania_massage_A4.nc").write_text(code, newline="\n")
    apercu(mvts, sortie / "logo_tania_massage_A4.png")
    pts = [m for m in mvts if m[2] < 0]
    print(f"{len(arcs)} traits d'arcs, {len(texte)} traits de texte, {len(code) / 1000:.0f} ko, "
          f"{duree(mvts, (3500, 3500, 1500), (200, 200, 100)) / 60:.1f} min")
    print("X %.1f a %.1f, Y %.1f a %.1f" % (min(p[0] for p in pts), max(p[0] for p in pts),
                                          min(p[1] for p in pts), max(p[1] for p in pts)))


if __name__ == "__main__":
    main()
