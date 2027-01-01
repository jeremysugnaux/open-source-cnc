#!/usr/bin/env python3
"""Relit le .nc (sans le generateur) : mots permis, cotes, vitesses, duree, puis dessine l'apercu."""
import math, re, sys
from pathlib import Path
from PIL import Image, ImageDraw   # pip install pillow
D = Path(__file__).parent.parent
VMAX = {"X": 1000, "Y": 1000, "Z": 300}; ACC = {"X": 100, "Y": 100, "Z": 50}   # essai_xyz.yaml
E = 6
im = Image.new("RGB", (297*E, 210*E), "white"); d = ImageDraw.Draw(im)
pos = {"X": 0., "Y": 0., "Z": 0.}; f = None; temps = 0; trace = 0; mode = None
ext = {a: [9e9, -9e9] for a in "XYZ"}; fin = False
for n, l in enumerate((D / "bonne_annee_tania_A4.nc").read_text("ascii").splitlines(), 1):
    assert not fin and len(l) < 80, n
    if re.fullmatch(r"\([^()]*\)", l): continue
    if l in ("G21 G17 G90 G94", "G54"): continue
    if l == "M30": fin = True; continue
    m = re.fullmatch(r"(G[01])((?: [XYZ]-?\d+(?:\.\d+)?)+)(?: F(\d+))?", l); assert m, (n, l)
    if m[3]: f = int(m[3])
    new = dict(pos, **{w[0]: float(w[1:]) for w in m[2].split()})
    dl = {a: new[a] - pos[a] for a in "XYZ"}; L = math.hypot(*dl.values())
    bas = pos["Z"] < 1 and n > 8
    if dl["X"] or dl["Y"]:
        assert not dl["Z"], (n, "XY et Z ensemble")
        assert (m[1] == "G1") == (pos["Z"] == -2) and (pos["Z"] == -2 or pos["Z"] >= 5), (n, l)
    if L:
        v = min(VMAX[a] * L / abs(x) for a, x in dl.items() if x)
        if m[1] == "G1": assert f <= v + 1e-6, (n, "vitesse"); v = f
        temps += L / v * 60
        if m[1] == "G0" or dl["Z"]: temps += v / 60 / (50 if dl["Z"] else 100)
    p = [(pos["X"]*E, (210-pos["Y"])*E), (new["X"]*E, (210-new["Y"])*E)]
    if m[1] == "G1" and not dl["Z"]:
        trace += L; d.line(p, fill=(20, 40, 130), width=5)
        for a in "XY": ext[a] = [min(ext[a][0], new[a], pos[a]), max(ext[a][1], new[a], pos[a])]
    elif L: d.line(p, fill=(235, 170, 120), width=1)
    ext["Z"] = [min(ext["Z"][0], new["Z"]), max(ext["Z"][1], new["Z"])]
    pos = new
assert fin and pos["Z"] == 20
assert ext["X"][0] > 10 and ext["X"][1] < 287 and ext["Y"][0] > 10 and ext["Y"][1] < 200
d.rectangle((0, 0, 297*E-1, 210*E-1), outline="gray", width=3)
im.save(D / "apercu.png")
print("OK", {a: [round(x, 1) for x in v] for a, v in ext.items()}, f"trace {trace/1000:.2f} m, environ {temps/60:.1f} min")
