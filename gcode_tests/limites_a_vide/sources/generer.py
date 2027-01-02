"""Programmes pour trouver les limites de la machine a vide (stylo, sans broche).
Zero X Y au MILIEU : les trajets sont symetriques, le sens des axes ne compte donc pas.
Relit ensuite chaque fichier : zone, vitesses, hauteur du stylo, duree calculee."""
import math, random, re
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent
COURSE = 50          # mm de chaque cote du zero pour X et Y
VITESSES = [2000, 3000, 4000, 5000, 6000]
ACCELS = [300, 400, 500]
VITESSES_Z = [1000, 1500, 2000, 2500]
LEVE, TRACE = 5, -2


def entete(titre):
    return [f"({titre})", "(SANS BROCHE. Zero X Y = axes au milieu, zero Z = stylo au contact)",
            "G21 G17 G90 G94", "G54", "M5", f"G1 Z{LEVE} F300"]


def croix(x, y):
    """Toujours abordee et tracee dans le meme sens : le jeu ne dedouble pas le trait."""
    o = []
    for (ax, ay), (bx, by) in (((-4, 0), (4, 0)), ((0, -4), (0, 4))):
        o += [f"G1 X{x + ax - 4} Y{y + ay - 4} F1500", f"G1 X{x + ax} Y{y + ay}",
              f"G1 Z{TRACE} F300", f"G1 X{x + bx} Y{y + by} F800", f"G1 Z{LEVE} F300"]
    return o


def secouer(c, f, n, axes):
    o = ["G1 X0 Y0 F1500"]
    for a in axes:
        o.append(f"G1 {a}{-c} F{f}" if len(a) == 1 else f"G1 X{-c} Y{-c} F{f}")
        for _ in range(n):
            o += [f"G1 {a}{c}", f"G1 {a}{-c}"] if len(a) == 1 else [f"G1 X{c} Y{c}", f"G1 X{-c} Y{-c}"]
        o.append("G1 X0 Y0")
    return o


def pause(t):
    return [f"(MSG, {t})", "M0"]


def fin():
    return ["G1 X0 Y0 F1500", "G1 Z20 F300", "M30"]


progs = {}
p = entete("1 - PALIERS DE VITESSE X PUIS Y")
for i, v in enumerate(VITESSES):
    x = -60 + 30 * i
    if i:
        p += pause(f"Palier {v} mm/min. Continuer si le precedent etait propre")
    p += [f"(palier {v})"] + croix(x, 60) + secouer(COURSE, v, 4, ["X", "Y"]) + croix(x, 60)
progs["1_vitesse_xy.nc"] = p + fin()

for i, a in enumerate(ACCELS):
    x = -30 + 30 * i
    p = entete(f"2 - ACCELERATION {a}. Regler d'abord l'acceleration X et Y a {a}")
    p += croix(x, 30) + secouer(25, 4000, 8, ["X", "Y", "XY"]) + croix(x, 30)
    progs[f"2_acceleration_{a}.nc"] = p + fin()

random.seed(4)
p = entete("3 - ENDURANCE en G0, a la vitesse maxi reglee sur la carte") + croix(0, 0)
for bloc in range(4):
    p.append(f"(bloc {bloc + 1} sur 4)")
    for k in range(60):
        p.append(f"G0 X{random.randint(-COURSE, COURSE)} Y{random.randint(-COURSE, COURSE)}")
        if k % 6 == 5:
            p += ["G0 Z15", f"G0 Z{LEVE}"]
    p += croix(0, 0)
progs["3_endurance.nc"] = p + fin()

p = entete("4 - PALIERS DE VITESSE Z. 50 mm libres au-dessus") + ["G1 X0 Y0 F1500"]
for i, v in enumerate(VITESSES_Z):
    if i:
        p += pause(f"Palier Z {v} mm/min. Continuer si le precedent etait propre")
    p += [f"(palier {v})"] + [f"G1 Z35 F{v}", f"G1 Z{LEVE}"] * 5
p += ["G1 Z1 F300", "G1 Z0 F60"] + pause("Le stylo doit juste toucher, comme au depart") + fin()
progs["4_vitesse_z.nc"] = p


def relire(nom, lignes, vmax, acc, vz=1500, az=100):
    pos, f, mode, t, lim = [0., 0., 0.], 0, 1, 0., [[0, 0], [0, 0], [0, 0]]
    for l in lignes:
        s = re.sub(r"\(.*?\)", "", l).strip()
        assert "(" not in s and ")" not in s, l
        m = {a: float(b) for a, b in re.findall(r"([A-Z])(-?[\d.]+)", s)}
        if m.get("G") in (0, 1): mode = int(m["G"])
        f = m.get("F", f)
        q = [m.get(a, pos[i]) for i, a in enumerate("XYZ")]
        d = [abs(b - a) for a, b in zip(pos, q)]
        L = math.dist(pos, q)
        if L:
            assert mode == 0 or f > 0, l
            if d[0] or d[1]:
                assert not d[2], "XY et Z ensemble: " + l
                assert pos[2] >= LEVE or (mode == 1 and f == 800), "stylo pose: " + l
            lims = ((vmax, acc), (vmax, acc), (vz, az))
            v = min(c * L / e for (c, _), e in zip(lims, d) if e)
            if mode: v = min(v, f)
            a = min(c * L / e for (_, c), e in zip(lims, d) if e); v /= 60
            t += L / v + v / a if L >= v * v / a else 2 * math.sqrt(L / a)   # arret a chaque point
        pos = q
        for i in range(3): lim[i] = [min(lim[i][0], q[i]), max(lim[i][1], q[i])]
    assert max(map(abs, lim[0])) <= 70 and max(map(abs, lim[1])) <= 70 and lim[2][0] >= -2 and lim[2][1] <= 35
    assert lignes[-1] == "M30" and pos[:2] == [0, 0]
    print(f"{nom:24} X{lim[0]} Y{lim[1]} Z{lim[2]}  {t / 60:.1f} min hors pauses")


for nom, p in progs.items():
    (ICI / nom).write_text("\n".join(p) + "\n", newline="\n")
    a = int(nom[15:18]) if nom.startswith("2") else 200
    vz = 2500 if nom.startswith("4") else 1500
    relire(nom, (ICI / nom).read_text().splitlines(), 3500 if nom.startswith("3") else 6000, a, vz)
