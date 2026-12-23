#!/usr/bin/env python3
"""Rose des vents gravée en V (V-carving), fraise en V à 60°.

La pointe suit l'axe médian de chaque forme : au milieu d'une forme large elle descend, dans une
pointe elle remonte. Le flanc à 60° touche ainsi toujours les deux bords, et les angles sont vifs.
Profondeur = distance au bord / tan(30°).

Installation : pip install numpy scipy shapely matplotlib
Lancement    : python vcarve_rose_des_vents.py     (écrit ../vcarve_rose_des_vents.nc)
"""
import math, os
import numpy as np
from matplotlib.font_manager import FontProperties
from matplotlib.textpath import TextPath
from scipy.spatial import Voronoi
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, Polygon
from shapely.ops import linemerge, unary_union
from shapely.affinity import rotate, translate

COTE, EPAISSEUR = 220, 20            # bloc de bois
C = COTE / 2
DIAMETRE, ANGLE = 12.7, 60
PASSE = 3.0                          # mm par passe
AVANCE, PLONGEE, BROCHE = 1500, 500, 16000
Z_LIBRE, PAS = 3.0, 0.3
PENTE = 1 / math.tan(math.radians(ANGLE / 2))
PROF_MAX = DIAMETRE / 2 * PENTE

polaire = lambda r, deg: (r * math.sin(math.radians(deg)), r * math.cos(math.radians(deg)))  # 0° = nord, sens horaire


def axe_median(poly):
    """Lignes 3D (x, y, z) de l'axe médian d'un polygone."""
    pts, abscisse, anneau, tours = [], [], [], []
    for k, a in enumerate([poly.exterior, *poly.interiors]):
        s0, coins = 0, list(a.coords)
        for p, q in zip(coins, coins[1:]):
            l = math.dist(p, q)
            n = max(1, math.ceil(l / PAS))
            for i in range(n):       # points décalés : jamais sur le sommet, donc symétriques autour
                t = (i + 0.5) / n
                pts.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)); abscisse.append(s0 + l * t); anneau.append(k)
            s0 += l
        tours.append(s0)
    v = Voronoi(np.array(pts))
    dedans = contains_xy(poly, v.vertices[:, 0], v.vertices[:, 1])
    lignes = []
    for (i, j), (a, b) in zip(v.ridge_points, v.ridge_vertices):
        if a < 0 or b < 0 or not (dedans[a] and dedans[b]):
            continue
        if anneau[i] == anneau[j]:   # deux voisins sur le même bord : fausse branche, sauf dans un angle
            arc = abs(abscisse[i] - abscisse[j]); arc = min(arc, tours[anneau[i]] - arc)
            if arc < 6 * PAS and math.dist(pts[i], pts[j]) > 0.93 * arc:
                continue
        p, q = (tuple(np.round(v.vertices[k], 4)) for k in (a, b))
        if p != q:
            lignes.append(LineString([p, q]))
    m = linemerge(lignes)
    sortie = []
    for l in ([m] if m.geom_type == "LineString" else m.geoms):
        xy = np.array(l.coords)
        z = -distance(points(xy), poly.boundary) * PENTE
        sortie.append(np.column_stack([xy, np.maximum(z, -PROF_MAX)]))
    return [l for l in sortie if len(l) > 2 or l[:, 2].min() < -0.4]


def simplifier(l, tol=0.015):
    """Douglas-Peucker en 3D."""
    if len(l) < 3:
        return l
    d = l[-1] - l[0]; n = np.linalg.norm(d)
    e = np.linalg.norm(np.cross(l - l[0], d / n), axis=1) if n > 1e-9 else np.linalg.norm(l - l[0], axis=1)
    k = int(e.argmax())
    return np.array([l[0], l[-1]]) if e[k] < tol else np.vstack([simplifier(l[:k + 1], tol)[:-1], simplifier(l[k:], tol)])


def cercle(r, z, n=180):
    a = np.linspace(0, 2 * math.pi, n + 1)
    return np.column_stack([r * np.sin(a), r * np.cos(a), np.full(n + 1, z)])


# ------------------------------------------------------------------ dessin, centré sur 0, 0
formes, traits = [], []
pris = Polygon()
# branches : (angle de départ, nombre, longueur, rayon des coins, écart angulaire des coins)
for depart, nombre, longueur, r_coin, ecart in [(0, 4, 70, 14.2, 45), (45, 4, 52, 20, 21), (22.5, 8, 40, 26, 9)]:
    branches = []
    for i in range(nombre):
        a = depart + i * 360 / nombre
        o, pointe, gauche, droite = (0, 0), polaire(longueur, a), polaire(r_coin, a - ecart), polaire(r_coin, a + ecart)
        branches.append(Polygon([o, gauche, pointe, droite]))
        for cote, creuse in ((droite, True), (gauche, False)):
            t = Polygon([o, pointe, cote]).difference(pris)
            for g in getattr(t, "geoms", [t]):
                if g.area < 1:
                    continue
                if creuse:
                    formes.append(g)
        bord = LineString([gauche, pointe]).difference(pris)      # moitié en relief : bord souligné
        for g in getattr(bord, "geoms", [bord]):
            if g.length > 1:
                xy = np.array(g.coords); traits.append(np.column_stack([xy, np.full(len(xy), -0.7)]))
    pris = unary_union([pris, *branches]).buffer(0.5, join_style=2)

traits += [cercle(75, -1.6), cercle(78, -0.7), cercle(104, -2.2), cercle(107, -0.7)]
for d in range(0, 360, 5):                                        # graduations, plus profondes tous les 15°
    long, z = (6, -2.2) if d % 15 == 0 else (3.5, -1.1)
    traits.append(np.array([[*polaire(78.5, d), z], [*polaire(78.5 + long, d), -0.05]]))

police = FontProperties(family="DejaVu Serif", weight="bold")
for lettre, a in (("N", 0), ("E", 90), ("S", 180), ("O", 270)):
    contours = [Polygon(p) for p in TextPath((0, 0), lettre, size=17, prop=police).to_polygons() if len(p) > 3]
    contours.sort(key=lambda p: -p.area)
    g = contours[0]
    for trou in contours[1:]:
        g = g.difference(trou)
    x0, y0, x1, y1 = g.bounds
    x, y = polaire(94.3, a)
    formes.append(translate(g, x - (x0 + x1) / 2, y - (y0 + y1) / 2))


def feuille(longueur, largeur):
    t = np.linspace(0, 1, 40)
    w = largeur / 2 * np.sin(math.pi * t ** 0.8)
    return Polygon([*zip(w, t * longueur), *zip(-w[::-1], t[::-1] * longueur)][:-1]).buffer(0)


for a in (45, 135, 225, 315):                                     # trois feuilles dans chaque coin
    for tourne, longueur, largeur in ((0, 27, 8), (52, 19, 6), (-52, 19, 6)):
        x, y = polaire(113, a)
        formes.append(translate(rotate(feuille(longueur, largeur), -(a + tourne), origin=(0, 0)), x, y))

chemins = [l for f in formes for l in axe_median(f)] + traits
chemins = [l + np.array([C, C, 0]) for l in chemins]

# ------------------------------------------------------------------ passes, ordre, G-code
travail = {}
for l in chemins:
    n = np.maximum(1, np.ceil(np.linalg.norm(np.diff(l, axis=0), axis=1) / 0.5)).astype(int)
    dense = np.vstack([l[:1]] + [l[i] + (l[i + 1] - l[i]) * (np.arange(1, k + 1) / k)[:, None] for i, k in enumerate(n)])
    for k in range(math.ceil(-l[:, 2].min() / PASSE)):
        haut, bas = -PASSE * k, -PASSE * (k + 1)
        utile = np.flatnonzero(dense[:, 2] < haut - 1e-6) if k else np.arange(len(dense))
        for bloc in np.split(utile, np.flatnonzero(np.diff(utile) > 1) + 1):
            i, j = max(bloc[0] - 1, 0), min(bloc[-1] + 1, len(dense) - 1)
            p = dense[i:j + 1].copy(); p[:, 2] = np.maximum(p[:, 2], bas)
            if len(p) > 1:
                travail.setdefault(k, []).append(simplifier(p))

g = ["(ROSE DES VENTS - gravure en V, profondeur variable)", f"(Fraise en V {ANGLE} deg D{DIAMETRE}, 2 dents)",
     f"(Bloc {COTE} x {COTE} x {EPAISSEUR} mm, bois)", "(Zero piece : X0 Y0 coin avant-gauche, Z0 dessus de la piece)",
     "G21 G90 G17 G94 G54", "G0 Z20", f"M3 S{BROCHE}", "G4 P3"]
ici, coupe, vide, zmin = np.array([0.0, 0.0]), 0, 0, 0
for k in sorted(travail):
    g.append(f"(Passe {k + 1} : jusqu a {PASSE * (k + 1):.0f} mm)")
    reste = travail[k]
    while reste:
        i, sens = min(((i, s) for i in range(len(reste)) for s in (0, -1)), key=lambda c: math.dist(reste[c[0]][c[1]][:2], ici))
        l = reste.pop(i)
        if sens:
            l = l[::-1]
        saut = math.dist(l[0][:2], ici)
        if saut > 0.02 or g[-1].startswith("("):
            g += [f"G0 Z{Z_LIBRE:g}", f"G0 X{l[0][0]:.3f} Y{l[0][1]:.3f}"]
        g.append(f"G1 Z{l[0][2]:.3f} F{PLONGEE}")
        for n, p in enumerate(l[1:]):
            g.append(f"G1 X{p[0]:.3f} Y{p[1]:.3f} Z{p[2]:.3f}" + (f" F{AVANCE}" if n == 0 else ""))
        coupe += np.linalg.norm(np.diff(l, axis=0), axis=1).sum(); vide += saut; zmin = min(zmin, l[:, 2].min()); ici = l[-1][:2]
g += ["G0 Z20", "M5", "G0 X0 Y0", "M30"]
fichier = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vcarve_rose_des_vents.nc")
open(fichier, "w", newline="\n").write("\n".join(g) + "\n")
print(f"{len(g)} lignes, coupe {coupe / 1000:.1f} m, a vide {vide / 1000:.1f} m, fond {zmin:.2f} mm, passes {len(travail)}, environ {coupe / AVANCE + vide / 4000:.0f} min")
