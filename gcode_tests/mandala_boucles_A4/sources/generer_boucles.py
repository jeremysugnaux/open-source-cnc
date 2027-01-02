#!/usr/bin/env python3
"""Mandala en boucles, UN SEUL TRAIT : le stylo ne se leve jamais.

Courbe fermee z(t) = exp(i*TOURS*t) * motif(PETALES*t), t de 0 a 2*pi : un motif
en boucles, repete PETALES fois en tournant, donc symetrie exacte.
PETALES et TOURS sans diviseur commun = un seul trait.

    pip install numpy pillow
    python3 generer_boucles.py [dossier de sortie]

Ecrit mandala_boucles_A4.nc et .png (apercu dessine a partir du G-code relu).
Zero X Y = coin avant gauche de la feuille, zero Z = pointe au contact.
"""
import math
import re
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

VITESSE = 3500                  # mm/min, vitesse du trace
DIAMETRE = 188.0                # mm (190 au plus)
PETALES, TOURS = 12, 5          # 16 et 5 : plus fin, environ 30 s de plus
RAYON, AMPLEUR = 50, 34         # anneau moyen, aller-retour centre <-> bord
BOUCLE, VARIATION, NOMBRE = 9, 5, 8   # taille des boucles, plus grandes au bord, nombre

FEUILLE = (297.0, 210.0)
Z_TRACE, F_DESCENTE = -2.5, 600
STYLO = 0.4                     # mm, pour l'apercu
JONCTION = 0.01                 # junction_deviation_mm par defaut de FluidNC
BLOCS = 16                      # planner_blocks par defaut de FluidNC
FLECHE = 0.01                   # mm, ecart entre courbe et segments : a 0.01,
                                # FluidNC passe les virages a l'acceleration reglee
SEGMENT = 1.2                   # mm, longueur maxi d'un segment
MARGE = 10.0                    # mm, zone sans trait au bord de la feuille


def courbe():
    if math.gcd(PETALES, TOURS) != 1:
        sys.exit("REFUSE : PETALES et TOURS ont un diviseur commun, il faudrait lever le stylo")
    t = np.linspace(0, 2 * np.pi, 60001)
    u = PETALES * t
    z = np.exp(1j * TOURS * t) * (RAYON + AMPLEUR * np.cos(u)
                                  + (BOUCLE + VARIATION * np.cos(u)) * np.exp(1j * NOMBRE * u))
    z *= DIAMETRE / 2 / np.abs(z).max()
    # segments courts dans les petites boucles, longs dans les grandes
    d = np.diff(z)
    n = np.abs(d)
    r = n / np.maximum(np.abs(np.angle(np.roll(d, -1) / d)), 1e-9)
    q = np.r_[0, np.cumsum(n / np.minimum(np.sqrt(8 * r * FLECHE), SEGMENT))]
    g = np.linspace(0, q[-1], math.ceil(q[-1]) + 1)
    return list(zip(FEUILLE[0] / 2 + np.interp(g, q, z.real),
                    FEUILLE[1] / 2 + np.interp(g, q, z.imag)))


def ecrire(trait):
    f = lambda v: f"{v:.3f}".rstrip("0").rstrip(".")
    L = ["(MANDALA EN BOUCLES, UN SEUL TRAIT - FEUILLE A4 EN PAYSAGE)",
         "(SANS BROCHE. Zero X Y = coin avant gauche de la feuille)",
         "(Zero Z = pointe du stylo qui touche juste le papier)",
         f"(Trace a Z{f(Z_TRACE)}, une seule descente, fin a Z20)",
         "G21 G17 G90 G94", "G54", "G0 Z5",
         f"G0 X{f(trait[0][0])} Y{f(trait[0][1])}", f"G1 Z{f(Z_TRACE)} F{F_DESCENTE}",
         "(VITESSE DU TRACE : changer le nombre de la ligne suivante)", f"F{VITESSE}"]
    L += [f"G1 X{f(x)} Y{f(y)}" for x, y in trait[1:]]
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
    pose = [m for m in mvts if m[2] < 0]
    if min(m[2] for m in mvts) < Z_TRACE:
        err.append("Z trop bas")
    if any(not (MARGE <= x <= FEUILLE[0] - MARGE and MARGE <= y <= FEUILLE[1] - MARGE)
           for x, y, _, _ in pose):
        err.append("trop pres du bord")
    if sum(a[2] >= 0 > b[2] for a, b in zip(mvts, mvts[1:])) != 1:
        err.append("le stylo descend plus d'une fois")
    if any(m[3] is None for m in pose):
        err.append("deplacement rapide stylo pose")
    if math.dist(pose[0][:2], pose[-1][:2]) > .01:
        err.append("la courbe ne se referme pas")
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
    d.line(p, fill=25, width=round(STYLO * e), joint="curve")
    im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(chemin, optimize=True)


def main():
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent)
    code = ecrire(courbe())
    mvts = relire(code)
    err = controler(mvts)
    if err:
        sys.exit("REFUSE : " + " ; ".join(err))
    (sortie / "mandala_boucles_A4.nc").write_text(code, newline="\n")
    apercu(mvts, sortie / "mandala_boucles_A4.png")
    pts = [m for m in mvts if m[2] < 0]
    print(f"1 trait, {sum(math.dist(a[:2], b[:2]) for a, b in zip(pts, pts[1:])) / 1000:.1f} m, "
          f"{len(pts)} points, {len(code) / 1000:.0f} ko")
    for v in (1500, 2500, 3500, 5000):
        m = [(x, y, z, v if f == VITESSE else f) for x, y, z, f in mvts]
        for acc in (200, 100):
            s = duree(m, (v, v, 1500), (acc, acc, 100))
            print(f"F{v}, acceleration {acc} : {int(s // 60)} min {s % 60:02.0f} s")
    print("X %.1f a %.1f, Y %.1f a %.1f" % (min(p[0] for p in pts), max(p[0] for p in pts),
                                          min(p[1] for p in pts), max(p[1] for p in pts)))


if __name__ == "__main__":
    main()
