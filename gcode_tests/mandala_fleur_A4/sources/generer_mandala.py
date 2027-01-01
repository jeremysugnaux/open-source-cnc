#!/usr/bin/env python3
"""Mandala fleur -> G-code pour UN stylo noir, feuille A4 en paysage.

Les petales sont poses du centre vers l'exterieur : chaque couronne passe
DERRIERE la precedente, les traits caches sont coupes.

    pip install numpy pillow shapely
    python3 generer_mandala.py [dossier de sortie]

Ecrit mandala_fleur_A4.nc et .png (apercu dessine a partir du G-code relu).
Zero X Y = coin avant gauche de la feuille, zero Z = pointe au contact.
"""
import math
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import linemerge, unary_union

FEUILLE = (297.0, 210.0)
DIAMETRE = 188.0                # mm, diametre de la fleur (190 au plus)
RAYON = 85.0                    # rayon du dessin avant mise a l'echelle
COINS = True                    # eventails de petales dans les 4 coins
NERVURES = 1.0                  # 0 = petales vides, 0.5 = moitie moins de traits
Z_TRACE, Z_LEVE = -2.5, 3.0
F_TRACE, F_DESCENTE = 1500, 600
STYLO = 0.4                     # mm, pour l'apercu
JONCTION = 0.01                 # junction_deviation_mm par defaut de FluidNC
BLOCS = 16                      # planner_blocks par defaut de FluidNC
TOLERANCE = 0.02                # mm, ecart admis entre courbe et segments
MARGE = 10.0                    # mm, zone sans trait au bord de la feuille
MARGE_COIN = 15.0               # mm, carre laisse libre pour le scotch des coins


# ---------------------------------------------------------------- dessin
def bord(r0, r1, w, base, pointe, n=60):
    """Demi-bord d'un petale couche sur l'axe X, de la base a la pointe."""
    L = r1 - r0
    p = [(r0, 0), (r0 + base * L, 1.4 * w), (r1 - pointe * L, .5 * w), (r1, 0)]
    t = np.linspace(0, 1, n)[:, None]
    p = np.array(p, float)
    return ((1 - t) ** 3 * p[0] + 3 * t * (1 - t) ** 2 * p[1]
            + 3 * t * t * (1 - t) * p[2] + t ** 3 * p[3])


def petale(r0, r1, w, base=.25, pointe=.3, double=0, nerfs=0, long=.6, axe=0, points=()):
    """(contour, details). w = largeur de commande (largeur reelle ~ 1,5 w)."""
    b = bord(r0, r1, w, base, pointe)
    poly = Polygon(np.vstack([b, (b * [1, -1])[-2:0:-1]]))
    det = []
    dedans = poly
    if double:
        dedans = poly.buffer(-double)
        det.append(LineString(dedans.exterior.coords))
    zone = dedans.buffer(-.5) if double else poly
    nb = round(nerfs * NERVURES)
    for k in range(nb):          # nervures qui suivent le galbe du petale
        s = (k + 1) / (nb + 1) * 2 - 1
        fin = long * (1 - .55 * abs(s))
        m = max(6, int(fin * len(b)))
        det.append(LineString(b[:m] * [1, s]).intersection(zone))
    if axe:
        det.append(LineString([(r0, 0), (r0 + axe * (r1 - r0), 0)]).intersection(zone))
    for x, r in points:
        det.append(Point(x, 0).buffer(r, 24).exterior)
        if r > .5:
            det.append(Point(x, 0).buffer(r - .4, 24).exterior)
    return poly, det


def rond(x, r, plein=False):
    """Perle, sur l'axe X."""
    return Point(x, 0).buffer(r, 32), [Point(x, 0).buffer(r - .4 * k, 24).exterior
                                       for k in range(1, int(r / .4) + 1)] if plein else []


def secteur(a, demi, r=400):
    if demi >= 180:
        return Point(0, 0).buffer(r)
    return Polygon([(0, 0)] + [(r * math.cos(math.radians(a + u * demi)),
                                r * math.sin(math.radians(a + u * demi)))
                               for u in np.linspace(-1, 1, 9)])


def lignes(g):
    if g.is_empty:
        return []
    if g.geom_type in ("LineString", "LinearRing"):
        return [LineString(g.coords)]
    return [x for s in getattr(g, "geoms", []) for x in lignes(s)]


def couronne(motif, angles, demi, masque):
    """Repete un motif ; rend (traits visibles, masque agrandi)."""
    poly, det = motif
    vus, formes = [], []
    dur = masque.buffer(.7) if not masque.is_empty else masque
    for a in angles:
        sec = secteur(a, demi)
        tourne = lambda g: rotate(g, a, origin=(0, 0))
        p = tourne(poly)
        vus += lignes(LineString(p.exterior.coords).intersection(sec).difference(masque))
        for d in det:
            vus += [t for t in lignes(tourne(d).intersection(sec.buffer(-.4)).difference(dur))
                    if t.length > 2.2 or t.is_ring]   # pas de miettes
        formes.append(p)
    return vus, unary_union([masque] + formes)


def tour(n, decale=0.0):
    return [(k + decale) * 360 / n for k in range(n)]


def mandala():
    """Groupes de traits centres sur (0, 0), du coeur vers l'exterieur."""
    coeur = Point(0, 0).buffer(7.5, 48)
    graines = [LineString(coeur.exterior.coords)]
    for k in range(34):          # graines en spirale de tournesol
        r, a = 1.12 * math.sqrt(k + .5), k * math.radians(137.508)
        graines.append(LineString(Point(r * math.cos(a), r * math.sin(a))
                                  .buffer(.42, 8).exterior.coords))
    groupes, masque = [graines], coeur
    anneau = lambda r: (Point(0, 0).buffer(r, 96), [])
    for motif, angles, demi in COURONNES(anneau):
        vus, masque = couronne(motif, angles, demi, masque)
        groupes.append(vus)
    return groupes


def COURONNES(anneau):
    n = 16
    d = 180 / n
    return [
        (petale(4, 20, 4.6, .3, .25, nerfs=3, long=.75), tour(8), 22.5),
        (petale(4, 29, 7.2, .4, .22, double=1.1, nerfs=5, long=.8), tour(8, .5), 22.5),
        (petale(10, 36, 6.2, .4, .2, nerfs=3, long=.85), tour(8), 22.5),
        (anneau(37.5), [0], 180),
        (rond(39.4, 1.2, True), tour(32, .5), d / 2),
        (anneau(41.3), [0], 180),
        (petale(30, 57, 9.0, .45, .2, double=1.3, nerfs=5, long=.8), tour(n), d),
        (petale(36, 68, 9.5, .5, .2, nerfs=7, long=.78, points=[(63.2, .7)]), tour(n, .5), d),
        (petale(44, 79, 12.5, .5, .16, double=1.5, points=[(67, .9), (70, .7), (72.4, .5)]),
         tour(n), d),
        (petale(60, RAYON - 2.6, 7.5, .5, .2, nerfs=3, long=.9), tour(n, .5), d),
        (rond(RAYON - 1.1, 1.1, True), tour(n, .5), d),
        (rond(RAYON - 4.0, .9, True), tour(n), d),
    ]


def coin():
    """Eventail dans le quart x > 0, y > 0, sommet en (0, 0)."""
    masque = Polygon()
    groupes = []
    for motif, angles, demi in [
            (rond(0, 5), [0], 180),
            (rond(0, 7), [0], 180),
            (petale(4, 20, 5.2, .4, .22, nerfs=3, long=.8), [15, 45, 75], 15),
            (petale(8, 32, 7.2, .45, .2, double=1.2, nerfs=3, long=.8), [30, 60], 15),
            (petale(16, 43, 7.5, .5, .2, nerfs=5, long=.9), [15, 45, 75], 15),
            (rond(45.6, 1.1, True), [15, 45, 75], 15)]:
        vus, masque = couronne(motif, angles, demi, masque)
        groupes += vus
    quart = Polygon([(0, 0), (99, 0), (99, 99), (0, 99)])
    return [s for g in groupes for s in lignes(g.intersection(quart))]


def composer():
    cx, cy = FEUILLE[0] / 2, FEUILLE[1] / 2
    k = DIAMETRE / 2 / (RAYON - .6)
    sortie = [[translate(scale(t, k, k, origin=(0, 0)), cx, cy) for t in g] for g in mandala()]
    if COINS:
        c = coin()
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            ox, oy = cx + sx * (cx - MARGE_COIN - 1), cy + sy * (cy - MARGE_COIN - 1)
            sortie.append([LineString([(ox - sx * x, oy - sy * y) for x, y in t.coords])
                           for t in c])
    traits, pos = [], (0, 0)
    for g in sortie:
        uni = linemerge(g) if len(g) > 1 else g[0]
        net = [list(t.simplify(TOLERANCE).coords) for t in lignes(uni) if t.length > .8]
        traits += ordonner(net, pos)
        pos = traits[-1][-1]
    return traits


def ordonner(reste, pos):
    """Trait le plus proche d'abord ; une boucle demarre ou l'on veut."""
    suite = []
    while reste:
        best = None
        for i, s in enumerate(reste):
            boucle = math.dist(s[0], s[-1]) < 1e-6
            for j in (range(len(s) - 1) if boucle else (0, -1)):
                q = math.dist(pos, s[j])
                if best is None or q < best[0]:
                    best = q, i, j, boucle
        _, i, j, boucle = best
        s = reste.pop(i)
        suite.append(s[j:-1] + s[:j + 1] if boucle else (s[::-1] if j else s))
        pos = suite[-1][-1]
    return suite


# ---------------------------------------------------------------- G-code
def ecrire(traits):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    L = ["(MANDALA FLEUR AU STYLO NOIR - FEUILLE A4 EN PAYSAGE)",
         "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
         "(Zero Z = pointe du stylo qui touche juste le papier)",
         f"(Trace a Z{f(Z_TRACE)}, leve a Z{f(Z_LEVE)}, fin a Z20)",
         "G21 G17 G90 G94", "G54", "G0 Z5"]
    for t in traits:
        L += [f"G0 X{f(t[0][0])} Y{f(t[0][1])}", f"G1 Z{f(Z_TRACE)} F{F_DESCENTE}"]
        for i, (x, y) in enumerate(t[1:]):
            L.append(f"G1 X{f(x)} Y{f(y)}" + (f" F{F_TRACE}" if i == 0 else ""))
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
        if x is not None and not (MARGE <= x <= FEUILLE[0] - MARGE
                                  and MARGE <= y <= FEUILLE[1] - MARGE):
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
    traits = composer()
    code = ecrire(traits)
    mvts = relire(code)
    err = controler(mvts)
    if err:
        sys.exit("REFUSE : " + " ; ".join(err))
    (sortie / "mandala_fleur_A4.nc").write_text(code, newline="\n")
    apercu(mvts, sortie / "mandala_fleur_A4.png")
    pts = [m for m in mvts if m[2] < 0]
    print(f"{len(traits)} traits, {sum(LineString(t).length for t in traits) / 1000:.1f} m, "
          f"{len(code) / 1000:.0f} ko, "
          f"{duree(mvts, (3500, 3500, 1500), (200, 200, 100)) / 60:.1f} min")
    print("X %.1f a %.1f, Y %.1f a %.1f" % (min(p[0] for p in pts), max(p[0] for p in pts),
                                          min(p[1] for p in pts), max(p[1] for p in pts)))


if __name__ == "__main__":
    main()
