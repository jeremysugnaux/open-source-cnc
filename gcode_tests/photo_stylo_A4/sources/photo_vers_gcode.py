#!/usr/bin/env python3
"""Photo -> G-code pour stylo, feuille A4 en paysage.

Des lignes horizontales dont les vagues sont plus hautes et plus serrees la ou
la photo est sombre. Le stylo se leve au-dessus des zones blanches.

    pip install numpy pillow
    python3 photo_vers_gcode.py photo.jpg sortie --minutes 20

Ecrit sortie.nc et sortie.png (apercu dessine a partir du G-code relu).
L'ecart entre les lignes est choisi tout seul pour tenir la duree demandee.
Zero X Y = coin avant gauche de la feuille, zero Z = pointe au contact.
"""
import argparse
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

FEUILLE = (297.0, 210.0)
TAILLE_MAX = 1_500_000          # octets : la memoire interne de la carte est petite
JONCTION = 0.01                 # junction_deviation_mm par defaut de FluidNC
BLOCS = 16                      # planner_blocks par defaut de FluidNC


def charger(chemin, larg, haut, gamma, recadrage, canal, blanc, nettete):
    im = ImageOps.exif_transpose(Image.open(chemin)).convert("RGB")
    im = im.convert("L") if canal == "gris" else im.split()["RVB".index(canal[0].upper())]
    if recadrage:
        g, h, d, b = recadrage
        im = im.crop((int(g * im.width), int(h * im.height),
                      int(d * im.width), int(b * im.height)))
    im = ImageOps.fit(im, (int(larg * 4), int(haut * 4)), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=1)
    im = im.filter(ImageFilter.UnsharpMask(radius=14, percent=nettete, threshold=0))
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), float) / 255
    return np.clip(1 - a / blanc, 0, 1) ** gamma      # 0 = blanc, 1 = noir


def texte_traits(lignes, hauteurs, y_bas):
    """Traits du texte, centres sur la feuille. Police a un seul trait EMS Felix."""
    racine = ET.parse(Path(__file__).parent / "polices" / "EMSFelix.svg").getroot()
    g, defaut = {}, 0.0
    for e in racine.iter():
        nom = e.tag.split("}")[-1]
        if nom == "font":
            defaut = float(e.get("horiz-adv-x"))
        elif nom == "glyph" and not re.search(r"[^MLmlZz\d\s.,-]", e.get("d") or ""):
            traits = []
            for m, n in re.findall(r"([ML])([^ML]*)", e.get("d") or ""):
                v = [float(a) for a in re.findall(r"-?[\d.]+", n)]
                if m == "M":
                    traits.append([])
                traits[-1] += list(zip(v[::2], v[1::2]))
            g[e.get("unicode")] = (float(e.get("horiz-adv-x") or defaut), traits)
    # signes dessines ici : ronds et droits, plus lisibles petits
    rond = [(110 + 75 * math.cos(k * math.pi / 8), 560 + 75 * math.sin(k * math.pi / 8))
            for k in range(17)]
    g["\N{DEGREE SIGN}"] = (230, [rond])
    g["'"] = (150, [[(75, 640), (60, 460)]])
    g['"'] = (240, [[(75, 640), (60, 460)], [(165, 640), (150, 460)]])
    cap = max(y for t in g["E"][1] for _, y in t)
    tous = []
    for txt, h, y in zip(lignes, hauteurs, y_bas):
        x, l = 0.0, []
        for c in txt:
            if c not in g:
                sys.exit(f"Lettre absente de la police : {c!r}")
            l += [[(px + x, py) for px, py in t] for t in g[c][1]]
            x += g[c][0]
        xs = [p[0] for t in l for p in t]
        k = h / cap
        dx = FEUILLE[0] / 2 - (min(xs) + max(xs)) / 2 * k
        tous += [[(px * k + dx, py * k + y) for px, py in t] for t in l]
    return tous


def simplifier(pts, tol):
    """Douglas-Peucker."""
    garder = np.zeros(len(pts), bool)
    garder[[0, -1]] = True
    pile = [(0, len(pts) - 1)]
    while pile:
        i, j = pile.pop()
        if j - i < 2:
            continue
        a, b, m = pts[i], pts[j], pts[i + 1:j]
        d = b - a
        n = math.hypot(*d)
        e = (np.abs(d[0] * (m[:, 1] - a[1]) - d[1] * (m[:, 0] - a[0])) / n
             if n > 1e-9 else np.hypot(*(m - a).T))
        k = int(e.argmax())
        if e[k] > tol:
            k += i + 1
            garder[k] = True
            pile += [(i, k), (k, j)]
    return pts[garder]


def tracer(noir, cadre, pas, onde_min, tol, vide=3.5):
    """Liste de traits : cadre de la photo, puis lignes en aller-retour.
    Un blanc plus court que `vide` mm est traverse stylo pose."""
    x0, y0, x1, y1 = cadre
    h, w = noir.shape
    n = max(2, round((y1 - y0) / pas))
    pas = (y1 - y0) / n
    amax = 0.47 * pas
    tout = [np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], float)]
    dx = onde_min / 24
    xs = np.linspace(x0, x1, int((x1 - x0) / dx) + 1)
    col = np.clip(((xs - x0) / (x1 - x0) * w).astype(int), 0, w - 1)
    for i in range(n):
        y = y0 + (i + 0.5) * pas
        haut = int((y1 - y - pas / 2) / (y1 - y0) * h)
        bande = noir[max(0, haut):max(haut + 1, int(haut + pas / (y1 - y0) * h))]
        t = bande.mean(axis=0)[col]
        t = np.where(t < 0.06, 0, t)
        # sombre : vagues hautes et serrees ; clair : basses et longues
        onde = onde_min * (1 + 2.5 * (1 - t))
        phase = np.cumsum((xs[1] - xs[0]) / onde) * 2 * math.pi
        bord = np.clip(np.minimum(xs - x0, x1 - xs) / 1.0, 0, 1)
        ligne = np.column_stack([xs, y + amax * t ** 0.8 * bord * np.sin(phase)])
        plein = np.flatnonzero(t > 0)
        if not len(plein):
            continue
        coupes = np.flatnonzero(np.diff(plein) * (xs[1] - xs[0]) > vide)
        debuts = plein[np.r_[0, coupes + 1]]
        fins = plein[np.r_[coupes, len(plein) - 1]]
        morceaux = [simplifier(ligne[d:f + 1], tol) for d, f in zip(debuts, fins)
                    if (f - d) * (xs[1] - xs[0]) > 1]
        if i % 2:
            morceaux = [m[::-1] for m in morceaux[::-1]]
        tout += morceaux
    return tout, pas


def ecrire(traits, a, textes):
    f = lambda v: f"{v:.2f}".rstrip("0").rstrip(".")
    L = ["(PHOTO AU STYLO - FEUILLE A4 EN PAYSAGE)",
         "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
         "(Zero Z = pointe du stylo qui touche juste le papier)",
         f"(Trace a Z{f(a.z)} F{a.avance}, leve a Z2, fin a Z20)",
         "G21 G17 G90 G94", "G54", "G0 Z5"]
    for groupe, av in ((traits, a.avance), (textes, 800)):
        for t in groupe:
            L += [f"G0 X{f(t[0][0])} Y{f(t[0][1])}", f"G1 Z{f(a.z)} F600", f"G1 F{av}"]
            px, py = f(t[0][0]), f(t[0][1])
            for x, y in t[1:]:
                x, y = f(x), f(y)
                mot = (f"X{x}" if x != px else "") + (f"Y{y}" if y != py else "")
                if mot:
                    L.append(mot)
                px, py = x, y
            L.append("G0 Z2")
    L += ["G0 Z20", "M30"]
    return "\n".join(L) + "\n"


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


def controler(texte, mvts):
    err = []
    if len(texte) > TAILLE_MAX:
        err.append(f"fichier trop gros : {len(texte)} octets")
    if min(m[2] for m in mvts) < -5:
        err.append("Z sous -5 : le porte-stylo peut casser")
    for x, y, zz, av in mvts:
        if x is None:
            continue
        if not (10 <= x <= FEUILLE[0] - 10 and 8 <= y <= FEUILLE[1] - 10):
            err.append(f"point hors de la feuille : {x} {y}")
            break
    if any(m[2] < 0 and m[3] is None for m in mvts):
        err.append("G0 stylo pose")
    if mvts[-1][2] != 20:
        err.append("le stylo ne finit pas leve")
    return err


def apercu(mvts, chemin, trait):
    e = 8                        # pixels par mm, puis reduction de moitie
    im = Image.new("L", (int(FEUILLE[0] * e), int(FEUILLE[1] * e)), 255)
    d, p = ImageDraw.Draw(im), []
    for x, y, z, _ in mvts + [(0, 0, 20, None)]:
        if z < 0:
            p.append((x * e, (FEUILLE[1] - y) * e))
        elif p:
            d.line(p, fill=25, width=max(1, round(trait * e)))
            p = []
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(chemin)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("photo")
    p.add_argument("sortie", help="nom sans extension")
    p.add_argument("--minutes", type=float, default=20)
    p.add_argument("--largeur", type=float, default=240, help="mm, le long de X")
    p.add_argument("--hauteur", type=float, default=170, help="mm, le long de Y")
    p.add_argument("--trait", type=float, default=0.4, help="epaisseur du stylo, mm")
    p.add_argument("--z", type=float, default=-2.5, help="hauteur de trace, mm")
    p.add_argument("--avance", type=int, default=2500, help="mm/min")
    p.add_argument("--gamma", type=float, default=1.0, help=">1 eclaircit, <1 fonce")
    p.add_argument("--blanc", type=float, default=1.0,
                   help="clarte a partir de laquelle on ne dessine rien, 0 a 1")
    p.add_argument("--canal", choices=("gris", "rouge", "vert", "bleu"), default="gris",
                   help="bleu : ciel bleu rendu blanc")
    p.add_argument("--nettete", type=int, default=90, help="0 a 300, fait ressortir les details")
    p.add_argument("--onde", type=float, default=1.2, help="vague la plus serree, mm")
    p.add_argument("--texte", nargs="*", default=[], help="une ou deux lignes sous le dessin")
    p.add_argument("--recadrage", type=float, nargs=4,
                   metavar=("GAUCHE", "HAUT", "DROITE", "BAS"), help="fractions 0 a 1")
    p.add_argument("--vmax", type=float, nargs=3, default=(3500, 3500, 1500))
    p.add_argument("--acc", type=float, nargs=3, default=(200, 200, 100))
    a = p.parse_args()

    mx, my = (FEUILLE[0] - a.largeur) / 2, (FEUILLE[1] - a.hauteur) / 2
    if mx < 10 or my < 10:
        sys.exit("Dessin trop grand : garder 10 mm de marge.")
    if a.texte:
        my = FEUILLE[1] - 14 - a.hauteur
        if my < 35 or len(a.texte) > 2:
            sys.exit("Texte : 2 lignes au plus, et --hauteur 160 au plus.")
    cadre = (mx, my, mx + a.largeur, my + a.hauteur)
    textes = texte_traits(a.texte, (8, 6), (my - 14, my - 26))
    noir = charger(a.photo, a.largeur, a.hauteur, a.gamma, a.recadrage,
                   a.canal, a.blanc, a.nettete)

    def essai(pas):
        pts, vrai = tracer(noir, cadre, pas, a.onde, 0.03)
        texte = ecrire(pts, a, textes)
        mvts = relire(texte)
        return texte, mvts, duree(mvts, a.vmax, a.acc), vrai

    bas, haut = 2.5 * a.trait, 8.0
    for _ in range(7):
        milieu = (bas + haut) / 2
        if essai(milieu)[2] > a.minutes * 60:
            bas = milieu
        else:
            haut = milieu
    texte, mvts, t, pas = essai(haut)
    err = controler(texte, mvts)
    if err:
        sys.exit("REFUSE : " + " ; ".join(err))
    open(a.sortie + ".nc", "w", newline="\n").write(texte)
    apercu(mvts, a.sortie + ".png", a.trait)
    print(f"{round(a.hauteur / pas)} lignes tous les {pas:.2f} mm, {len(mvts)} mouvements, "
          f"{len(texte) / 1000:.0f} ko, {t / 60:.1f} min")


if __name__ == "__main__":
    main()
