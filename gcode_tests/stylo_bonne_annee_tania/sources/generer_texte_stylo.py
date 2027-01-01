#!/usr/bin/env python3
"""Texte au stylo, un seul trait par lettre -> G-code FluidNC. Zero = coin avant gauche de la feuille."""
import math, re
import xml.etree.ElementTree as ET
from pathlib import Path

ICI = Path(__file__).parent
LIGNES = ["Bonne année", "Tania"]
FEUILLE = (297.0, 210.0)      # A4 paysage
LARGEUR = 235.0               # largeur de la ligne la plus longue
INTERLIGNE = 68.0
Z_TRACE, Z_HAUT, Z_FIN = -2.0, 5.0, 20.0
F_TRACE, F_DESCENTE = 800, 300
SORTIE = ICI.parent / "bonne_annee_tania_A4.nc"


def police(nom):
    r = ET.parse(ICI / "polices" / nom).getroot()
    g = {}
    for e in r.iter():
        t = e.tag.split("}")[-1]
        if t == "font":
            defaut = float(e.get("horiz-adv-x"))
        if t == "glyph":
            traits = []
            for m, n in re.findall(r"([A-Za-z])([^A-Za-z]*)", e.get("d") or ""):
                v = [float(a) for a in re.findall(r"-?[\d.]+", n)]
                if m == "M":
                    traits.append([])
                elif m != "L":   # courbes: seulement dans des glyphes inutiles ici
                    traits = None
                    break
                traits[-1] += list(zip(v[::2], v[1::2]))
            if traits is not None:
                g[e.get("unicode")] = (float(e.get("horiz-adv-x") or defaut), traits)
    return g


P = police("HersheyScript1.svg")
# Le T de la police Hershey ressemble a un J : T de Felix, ramene a la meme hauteur
av, tr = police("EMSFelix.svg")["T"]
k = 663 / max(y for t in tr for _, y in t)
P["T"] = (av * k - 20, [[(x * k, y * k) for x, y in t] for t in tr])


def ligne(txt):
    """Traits d'une ligne; les lettres liees sont enchainees, points et accents a la fin du mot."""
    x, sortie, apres = 0.0, [], []
    for c in txt:
        a, traits = P[c]
        if c == " ":
            sortie += apres
            apres = []
        for t in traits:
            t = [(px + x, py) for px, py in t]
            if min(py for _, py in t) > 350 and c in "éi":
                apres.append(t)
            elif sortie and math.dist(sortie[-1][-1], t[0]) < 3:
                sortie[-1] += t[1:]
            else:
                sortie.append(t)
        x += a
    return sortie + apres


def lisser(p, pas=0.8, angle=62):
    """Catmull-Rom centripete entre les points, angles vifs conserves."""
    def vif(i):
        if i in (0, len(p) - 1):
            return True
        a = math.atan2(p[i][1]-p[i-1][1], p[i][0]-p[i-1][0])
        b = math.atan2(p[i+1][1]-p[i][1], p[i+1][0]-p[i][0])
        return abs((math.degrees(b - a) + 180) % 360 - 180) > angle
    r = [p[0]]
    for i in range(len(p) - 1):
        b, c = p[i], p[i+1]
        a = (2*b[0]-c[0], 2*b[1]-c[1]) if vif(i) else p[i-1]
        d = (2*c[0]-b[0], 2*c[1]-b[1]) if vif(i+1) else p[i+2]
        t0 = 0; t1 = math.dist(a, b)**.5; t2 = t1 + math.dist(b, c)**.5; t3 = t2 + math.dist(c, d)**.5
        n = max(1, math.ceil(math.dist(b, c) / pas))
        for j in range(1, n + 1):
            t = t1 + (t2 - t1) * j / n
            m = lambda u, v, ta, tb: tuple(((tb-t)*q + (t-ta)*s) / (tb-ta) for q, s in zip(u, v))
            A, B, C = m(a, b, t0, t1), m(b, c, t1, t2), m(c, d, t2, t3)
            r.append(m(m(A, B, t0, t2), m(B, C, t1, t3), t1, t2))
    return r


def bornes(ts):
    xs = [x for t in ts for x, _ in t]; ys = [y for t in ts for _, y in t]
    return min(xs), max(xs), min(ys), max(ys)


L = [ligne(t) for t in LIGNES]
ech = LARGEUR / max(bornes(l)[1] - bornes(l)[0] for l in L)
tous = []
for i, l in enumerate(L):
    x0, x1, *_ = bornes(l)
    dx = FEUILLE[0] / 2 - (x0 + x1) / 2 * ech
    tous += [[(x*ech + dx, y*ech - i*INTERLIGNE) for x, y in t] for t in l]
_, _, y0, y1 = bornes(tous)
dy = FEUILLE[1] / 2 - (y0 + y1) / 2
tous = [lisser([(x, y + dy) for x, y in t]) for t in tous]

g = ["(BONNE ANNEE TANIA - STYLO SUR FEUILLE A4 EN PAYSAGE)",
     "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
     "(Zero Z = pointe du stylo qui touche juste le papier)",
     f"(Trace a Z{Z_TRACE:g}, leve a Z{Z_HAUT:g}, fin a Z{Z_FIN:g})",
     "G21 G17 G90 G94", "G54", f"G0 Z{Z_HAUT:g}"]
for t in tous:
    g += [f"G0 X{t[0][0]:.2f} Y{t[0][1]:.2f}", f"G1 Z{Z_TRACE:g} F{F_DESCENTE}"]
    for i, (x, y) in enumerate(t[1:]):
        g.append(f"G1 X{x:.2f} Y{y:.2f}" + (f" F{F_TRACE}" if i == 0 else ""))
    g.append(f"G0 Z{Z_HAUT:g}")
g += [f"G0 Z{Z_FIN:g}", "G0 X0 Y0", "M30"]
SORTIE.write_text("\n".join(g) + "\n", encoding="ascii")
print(len(g), "lignes,", len(tous), "traits")
