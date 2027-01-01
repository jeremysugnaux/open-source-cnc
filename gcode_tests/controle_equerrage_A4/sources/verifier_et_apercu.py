#!/usr/bin/env python3
"""Relit le .nc sans le generateur : mots permis, feuille, hauteurs, arcs, duree, puis dessine apercu.png."""
import math, re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
NOM = sys.argv[1] if len(sys.argv) > 1 else "controle_equerrage_A4.nc"
R = Path(__file__).parent.parent; E = 6
im = Image.new("RGB", (297*E, 210*E), "white"); d = ImageDraw.Draw(im)
P = lambda x, y: (x*E, (210-y)*E)
pos = [0., 0., 0.]; f = None; t = 0; fin = False; zok = False; xs = []; ys = []
for n, l in enumerate((R/NOM).read_text("ascii").splitlines(), 1):
    assert not fin and len(l) < 80, n
    if re.fullmatch(r"\([^()]*\)", l) or l in ("G21 G17 G90 G94", "G54"): continue
    if l == "M30": fin = True; continue
    m = re.fullmatch(r"G([013])((?: [XYZIJF]-?\d+(?:\.\d+)?)+)", l); assert m, (n, l)
    w = {a[0]: float(a[1:]) for a in m[2].split()}; c = m[1]; f = w.get("F", f)
    new = [w.get(a, p) for a, p in zip("XYZ", pos)]
    xy = new[:2] != pos[:2]; z = new[2] != pos[2]
    assert not (xy and z) and new[0] >= 0 and new[1] >= 0, (n, l)
    leve = pos[2] >= 5
    if xy: assert zok and (leve or pos[2] == -2) and (leve if c == "0" else f == (1500 if leve else 800)), (n, l)
    if z: assert new[2] > pos[2] if c == "0" else f == 300, (n, l)
    zok = zok or z
    pts = [pos[:2], new[:2]]
    if c == "3":
        cx, cy = pos[0]+w["I"], pos[1]+w["J"]; r = math.dist((cx, cy), pos[:2])
        assert abs(r-math.dist((cx, cy), new[:2])) < 1e-6, n
        a0 = math.atan2(pos[1]-cy, pos[0]-cx); a1 = math.atan2(new[1]-cy, new[0]-cx)
        if a1 <= a0: a1 += 2*math.pi
        pts = [(cx+r*math.cos(a0+(a1-a0)*i/90), cy+r*math.sin(a0+(a1-a0)*i/90)) for i in range(91)]
    L = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) + abs(new[2]-pos[2])
    v = f if c != "0" else 1500 if z else 3500   # G0 : maxi du yaml de jeje
    t += L/v*60 + v/60/(50 if z else 100)
    if xy:
        if not leve: xs += [p[0] for p in pts]; ys += [p[1] for p in pts]
        d.line([P(*p) for p in pts], fill=(20, 40, 130) if not leve else (240, 205, 175), width=4 if not leve else 1)
    pos = new
assert fin and pos == [0, 0, 20] and min(xs) > 10 and max(xs) < 287 and min(ys) > 10 and max(ys) < 200
ft = ImageFont.load_default(34); rouge = (200, 30, 30); vert = (0, 120, 60)
def tirets(a, b, col):
    for i in range(0, 60, 2):
        q = [(a[0]+(b[0]-a[0])*k/60, a[1]+(b[1]-a[1])*k/60) for k in (i, i+1)]
        d.line([P(*p) for p in q], fill=col, width=2)
tirets((50, 30), (250, 180), rouge); tirets((250, 30), (50, 180), vert)
d.text(P(205, 158), "1-3 = 250", fill=rouge, font=ft); d.text(P(66, 158), "2-4 = 250", fill=vert, font=ft)
for txt, x, y in (("200", 145, 28), ("200", 145, 189), ("150", 37, 108), ("150", 252, 108),
                  ("AVANT DE LA MACHINE", 118, 12), ("diam. 100", 139, 70)):
    d.text(P(x, y), txt, fill="black", font=ft)
d.rectangle((0, 0, 297*E-1, 210*E-1), outline="gray", width=3)
im.save(R/"apercu.png")
print("OK trace X", min(xs), max(xs), "Y", min(ys), max(ys), f"duree {t/60:.1f} min")
