"""Plan d'implantation de l'armoire CNC (rév. E, coffret Schneider Spacial S3D H 700 × L 500 × P 250, plaque mesurée 450 × 650).

Usage : python3 electronique/sources/implant.py electronique/implantation_armoire_CNC.svg
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

W, H = 2300, 1500
s = S(W, H)
RD = "#c62828"; BL = "#1565c0"; GY = "#2e7d32"; OR = "#ef6c00"; PU = "#6a1b9a"; DK = "#333"
k = 1.25  # px par mm (vues de face et flancs)

s.text(20, 36, "Armoire électrique CNC : plan d'implantation (plaque de montage, flancs, fond)", 24, bold=True)
s.text(20, 60, "Rév. E du 17 déc. 2026 · coffret Schneider Spacial S3D H 700 × L 500 × P 250 (NSYS3D7525P) · "
       "plaque fournie MESURÉE 450 × 650 · Raspberry Pi 4 (CNCjs) + alim 5 V · sélecteur broche S3, bloc aux. 022.33 · options : S4, K2, X5 (pointillés bleus) · 1 mm = 1,25 px, cotes en mm · remplace la rév. D (600 × 500)",
       14, fill="#555")

# ------------------------------------------------------------------ VUE DE FACE
OX, OY = 90, 170
def P(x, y): return OX + x * k, OY + y * k
def R(x, y, w, h, fill="#fff", stroke=DK, sw=1.3, dash=None):
    a, b = P(x, y); s.rect(a, b, w * k, h * k, fill=fill, stroke=stroke, sw=sw, rx=1, dash=dash)
def T(x, y, t, size=11, **kw):
    a, b = P(x, y); s.text(a, b, t, size, **kw)

s.text(OX, OY - 70, "Vue de face, porte ouverte (plaque de montage 450 de large × 650 de haut)", 16, bold=True)
a, b = P(-25, -25); s.rect(a, b, 500 * k, 700 * k, fill="none", stroke="#999", sw=1.5, rx=2, dash="8,5")
s.text(a + 4, b - 6, "coffret 500 × 700 (extérieur), plaque centrée", 11, fill="#777")
R(0, 0, 450, 650, fill="#eceff1", stroke=DK, sw=2)
for (x, y) in ((10, 10), (440, 10), (10, 640), (440, 640)):
    a, b = P(x, y); s.circle(a, b, 4.5 * k, fill="#fff", stroke="#78909c", sw=1.2)

GC = "#cfd8dc"
def goul(x, y, w, h):
    R(x, y, w, h, fill=GC, stroke="#78909c")
    if h > w:
        for yy in range(int(y) + 8, int(y + h) - 4, 12):
            a, b = P(x + 4, yy); s.pl([(a, b), (a + (w - 8) * k, b)], "#90a4ae", 1)
    else:
        for xx in range(int(x) + 8, int(x + w) - 4, 12):
            a, b = P(xx, y + 4); s.pl([(a, b), (a, b + (h - 8) * k)], "#90a4ae", 1)
goul(0, 0, 450, 35)        # GT1 (goulottes de 35 de large)
goul(190, 225, 260, 35)    # GT2
goul(155, 35, 35, 490)     # GV : s'arrête au-dessus du rail 3 ; les câbles enjambent le rail nu jusqu'à GT3
goul(0, 615, 450, 35)      # GT3
T(225, 21, "GT1 : sorties 24 V / 36 V des alims, fils PiBot", 10, anchor="middle", fill=BL, bold=True)
T(320, 246, "GT2 : 230 V (F1, K1, entrées des alims)", 10, anchor="middle", fill=RD, bold=True)
T(176, 290, "GV : 230 V vers le VFD et X1 · câbles PiBot vers GT3", 10, anchor="middle", fill=RD, bold=True, rot=-90)
T(225, 636, "GT3 : câbles machine vers le fond (broche à gauche, signaux à droite)", 10, anchor="middle", fill="#455a64", bold=True)

def rail(x, yc, w):
    R(x, yc - 17.5, w, 35, fill="#b0bec5", stroke="#607d8b")
def comp(x, yc, w, h, lab, fill, lsize=10):
    R(x, yc - h / 2, w, h, fill=fill, stroke=DK, sw=1.5)
    a, b = P(x + w / 2, yc); s.text(a + 4, b, lab, lsize, anchor="middle", bold=True, rot=-90)
def stop(x, yc):
    R(x, yc - 24, 9.5, 48, fill="#546e7a"); return x + 9.5
def terms(x, yc, cols, lab):
    xx = stop(x, yc)
    for c in cols:
        R(xx, yc - 24.25, 5.2, 48.5, fill=c, stroke="#444", sw=0.6); xx += 5.2
    R(xx, yc - 24, 2.2, 48, fill="#90a4ae", sw=0.6); xx += 2.2
    xx = stop(xx, yc)
    a, b = P((x + xx) / 2, yc + 36); s.text(a, b, lab, 10, anchor="middle", bold=True)
    return xx

# Rail 1 (y axe 140) : butée, G1, G2, F1, K1 + bloc aux. 022.33, G3, B8, butée
Y1 = 140
rail(192, Y1, 256)
x = stop(195, Y1)
comp(x, Y1, 40, 124.2, "G1 XDR-240E-36", "#bbdefb", 11); x += 40 + 5
comp(x, Y1, 52.5, 90, "G2 HDR-60-24", "#c8e6c9", 11); x += 52.5 + 5
comp(x, Y1, 36, 85, "F1 C10 1P+N", "#fff9c4"); x += 36 + 9
comp(x, Y1, 17.5, 84, "K1 22.32", "#ffe0b2"); x += 17.5
comp(x, Y1, 9, 84, "", "#ffcc80"); T(x + 4.5, Y1 + 56, "022.33", 8, anchor="middle", bold=True); x += 9 + 9
comp(x, Y1, 17.5, 93, "G3 DDR-15G-5", "#b2ebf2", 9); x += 17.5
comp(x, Y1, 17, 83, "B8 thermostat", "#ffcdd2", 9); x += 17
x = stop(x, Y1)
R(x + 3, Y1 - 37, 446 - x - 3, 75, fill="none", stroke="#999", dash="4,3"); T(x + 6, Y1 + 3, "libre", 9, fill="#777"); T(x + 6, Y1 + 15, f"≈ {446 - x:.0f}", 9, fill="#777")
a, b = P(215, 66); s.text(a, b, "43 libres ↑", 9, anchor="middle", fill=OR, bold=True)
a, b = P(215, 216); s.text(a, b, "23 ↓", 9, anchor="middle", fill=OR, bold=True)

# Rail 2 (y axe 335) : boîtier PiBot
Y2 = 335
rail(192, Y2, 256)
R(197, 285, 160, 100, fill="#e1bee7", stroke=PU, sw=1.8)
T(277, 320, "A1 PiBot V5.88 Ultra", 11, anchor="middle", bold=True, fill=PU)
T(277, 335, "boîtier rail DIN ≈ 160 × 100", 10, anchor="middle"); T(277, 349, "(PCB 146,5 × 87)", 10, anchor="middle")
T(277, 364, "à mesurer à réception", 9, anchor="middle", fill=RD)
R(362, 290, 84, 90, fill="none", stroke="#999", dash="4,3"); T(366, 325, "carte relais", 9, fill="#777"); T(366, 337, "PiBot ≈ 70 × 50", 9, fill="#777"); T(366, 349, "+ réserve", 9, fill="#777")

# Rail 4 (y axe 450) : Raspberry Pi 4 dans son boîtier DIN
Y4 = 450
rail(192, Y4, 256)
R(197, 405, 105, 90, fill="#dcedc8", stroke=GY, sw=1.8)
T(249, 430, "A2 Raspberry Pi 4", 11, anchor="middle", bold=True, fill=GY)
T(249, 445, "CNCjs, boîtier DIN", 9, anchor="middle"); T(249, 457, "Joy-it RB-CaseP4+07", 9, anchor="middle")
T(249, 469, "≈ 105 × 90 (estimé)", 9, anchor="middle", fill=RD); T(249, 482, "ports USB/RJ45 →", 9, anchor="middle")
R(307, 405, 139, 90, fill="none", stroke="#999", dash="4,3"); T(311, 425, "câbles USB + RJ45 du Pi", 9, fill="#777")
T(311, 438, "puis réserve ≈ 100 × 90", 9, fill="#777"); T(311, 451, "(4e axe, laser, I/O…)", 9, fill="#777")
R(430, 405, 10, 90, fill="#bbdefb", stroke="#1565c0", dash="4,3"); T(425, 489, "K2", 9, anchor="end", bold=True, fill="#1565c0")
T(425, 477, "option", 8, anchor="end", fill="#1565c0")

# Rail 3 (y axe 560) : X1 230 V, X3 24 V, X2 36 V
Y3 = 560
rail(25, Y3, 420)    # rail 3 d'un seul morceau
e = terms(28, Y3, ["#bdbdbd"] * 2 + ["#64b5f6"] * 2 + ["#81c784"] * 9, "X1 230 V + PE")
X1E = e
# passage des câbles sous la GV : rail nu entre X1 et X3 (butée de chaque côté)
a, b = P(X1E, Y3 - 30); s.add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{(195 - X1E)*k:.1f}" height="{60*k:.1f}" fill="#ef6c00" fill-opacity="0.12" stroke="#ef6c00" stroke-dasharray="4,3"/>')
T((X1E + 195) / 2, Y3 - 2, "passage", 9, anchor="middle", fill=OR, bold=True); T((X1E + 195) / 2, Y3 + 10, "câbles GV → GT3", 8, anchor="middle", fill=OR)
T((X1E + 195) / 2, Y3 + 21, f"rail nu {195 - X1E:.0f}", 8, anchor="middle", fill=OR)
e = terms(195, Y3, ["#bdbdbd"] * 10 + ["#64b5f6"] * 10 + ["#81c784"], "X3 24 V")
e = terms(e - 9.5, Y3, ["#bdbdbd"] * 5 + ["#64b5f6"] * 5, "X2 36 V")   # butée partagée entre groupes
e = terms(e - 9.5, Y3, ["#81c784"] * 6, "PE blind.")
T(e + 2, Y3 + 4, f"{445 - e:.0f} libres", 8, fill="#777")

# VFD
R(17.5, 110, 125, 186, fill="#ffe0b2", stroke=DK, sw=1.8)
T(80, 175, "U1 VFD", 13, anchor="middle", bold=True); T(80, 192, "Vevor 2,2 kW", 11, anchor="middle")
T(80, 207, "125 × 186", 11, anchor="middle"); T(80, 222, "prof. 126 (vendeur)", 11, anchor="middle"); T(80, 237, "entraxe des trous : à mesurer", 10, anchor="middle", fill=RD)
a, b = P(15, 35); s.add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{130*k:.1f}" height="{75*k:.1f}" fill="{OR}" fill-opacity="0.10" stroke="none"/>')
a, b = P(15, 296); s.add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{130*k:.1f}" height="{234*k:.1f}" fill="{OR}" fill-opacity="0.10" stroke="none"/>')
T(80, 66, "air chaud ↑ 75 libres", 10, anchor="middle", fill=OR, bold=True)
T(80, 405, "air frais ↑ 240 libres", 10, anchor="middle", fill=OR, bold=True)
T(80, 414, "(ventilateur en face, flanc gauche)", 9, anchor="middle", fill=OR)

def hdim(x1, x2, y, t):
    a, b = P(x1, y); c, d = P(x2, y)
    s.pl([(a, b), (c, d)], "#555", 1); s.pl([(a, b - 5), (a, b + 5)], "#555", 1); s.pl([(c, d - 5), (c, d + 5)], "#555", 1)
    s.text((a + c) / 2, b - 4, t, 11, anchor="middle", fill="#333")
def vdim(x, y1, y2, t):
    a, b = P(x, y1); c, d = P(x, y2)
    s.pl([(a, b), (c, d)], "#555", 1); s.pl([(a - 5, b), (a + 5, b)], "#555", 1); s.pl([(c - 5, d), (c + 5, d)], "#555", 1)
    s.text(a - 5, (b + d) / 2, t, 11, anchor="middle", fill="#333", rot=-90)
hdim(0, 450, -40, "450")
vdim(-50, 0, 650, "650")
vdim(-28, 0, 110, "110"); vdim(-28, 110, 296, "186"); vdim(-28, 296, 560, "264")
hdim(0, 17.5, 670, "17,5"); hdim(17.5, 142.5, 670, "125"); hdim(155, 190, 670, "35"); hdim(195, 357, 670, "162")
T(470, Y1 + 4, f"← axe rail 1 : y = {Y1}", 11, fill="#455a64")
T(470, Y2 + 4, f"← axe rail 2 : y = {Y2}", 11, fill="#455a64")
T(470, Y4 + 4, f"← axe rail 4 : y = {Y4} (Pi)", 11, fill="#455a64")
T(470, Y3 + 4, f"← axe rail 3 : y = {Y3}", 11, fill="#455a64")
T(470, 21, "← GT1 : y 0–35", 11, fill="#455a64"); T(470, 246, "← GT2 : y 225–260 (x 190–450)", 11, fill="#455a64")
T(470, 636, "← GT3 : y 615–650", 11, fill="#455a64"); T(470, 117, "← VFD : y 110–296, x 17,5–142,5", 11, fill="#455a64")
s.lines(OX, OY + 700 * k, [
    "Cotes depuis le coin haut gauche de la plaque (450 × 650 mesurée le 17 déc.), fixée par 4 vis sur les goujons :",
    "laisser leurs trous libres (entailler la goulotte si besoin).",
    "Rails : 256 × 3 + 420 = 1188 mm → 2 rails Delock 1 m (420 + 256 + 256 | 256). Rail 3 d'un seul morceau.",
    "Goulottes 35 de large : 450 + 260 + 490 + 450 = 1650 mm → 2 × 1 m (GT1 + GT3 | GT2 + GV).",
    "Rail 1 : G1, G2, F1, K1 + bloc aux. 022.33 clipsé à droite (+ 9 mm de chaque côté), G3 (24 V → 5 V du Pi),",
    "B8 thermostat du ventilateur (en haut : air le plus chaud). Rail 2 : PiBot. Rail 4 : Raspberry Pi.",
    "Rail 3 : X1 (L, N, 9 PE) | passage nu sous la GV | X3 (10 × +24, 10 × 0 V, PE), X2 (5 × +36, 5 × 0 V), 6 PE blind., butées partagées.",
    "Câbles PiBot → machine : sortie gauche du boîtier → GV → enjambent le rail nu (x 117–195) → GT3 → presse-étoupes M16 du fond.",
    "Borniers gris = + (L, +24, +36), bleus = N et 0 V, vert-jaune = PE : repérer chaque groupe avec les étiquettes."], 11, lh=15)


# ------------------------------------------------------------------ TABLEAU DE PERÇAGE
DX, DY = 20, OY + 700 * k + 165
s.text(DX, DY, "Cotes à percer sur la plaque (mm, depuis le coin HAUT GAUCHE, x vers la droite, y vers le bas) · perçage Ø 4,2, vis M4 + écrou freiné", 14, bold=True)
drows = [("Élément", "Axe", "Étendue", "Longueur", "Vis proposées"),
         ("GT1 goulotte 35", "y 17,5", "x 0 → 450", "450", "x 25 / 225 / 425"),
         ("Rail 1 : G1 G2 F1 K1 G3 B8", f"y {Y1}", "x 192 → 448", "256", "x 205 / 320 / 435"),
         ("GT2 goulotte 35", "y 242,5", "x 190 → 450", "260", "x 215 / 425"),
         ("Rail 2 : PiBot", f"y {Y2}", "x 192 → 448", "256", "x 205 / 320 / 435"),
         ("Rail 4 : Raspberry Pi", f"y {Y4}", "x 192 → 448", "256", "x 205 / 320 / 435"),
         ("Rail 3 : X1 | passage | X3 X2 PE", f"y {Y3}", "x 25 → 445", "420", "x 40 / 160 / 430"),
         ("GT3 goulotte 35", "y 632,5", "x 0 → 450", "450", "x 25 / 225 / 425"),
         ("GV goulotte verticale 35", "x 172,5", "y 35 → 525", "490", "y 60 / 280 / 500"),
         ("U1 VFD Vevor 125 × 186", "centre x 80, y 203", "x 17,5–142,5, y 110–296", "—", "entraxe à mesurer à réception")]
cx = [0, 230, 380, 560, 650]
for i, r in enumerate(drows):
    y = DY + 24 + i * 19
    if i % 2 == 1: s.rect(DX - 4, y - 14, 860, 19, fill="#f5f5f5", stroke="none", sw=0, rx=0)
    for j, c in enumerate(r):
        s.text(DX + cx[j], y, c, 11, bold=(i == 0 or j == 0), fill=("#333" if i else "#455a64"))
s.text(DX, DY + 24 + len(drows) * 19 + 4, "Vis à ≈ 15–25 mm des bouts puis tous les ≈ 100–200 mm. Vérifier d'abord la position des 4 trous de fixation de la plaque.", 11, fill="#555", italic=True)

# ------------------------------------------------------------------ FLANCS
FW, FH = 250, 700
def flank(X0, Y0, title, front_left):
    s.text(X0, Y0 - 40, title, 16, bold=True)
    a, b = X0, Y0; s.rect(a, b, FW * k, FH * k, fill="#f5f5f5", stroke=DK, sw=2, rx=2)
    if front_left:
        s.text(a + 4, b - 6, "← avant (porte)", 11, fill="#555"); s.text(a + FW * k - 4, b - 6, "fond →", 11, anchor="end", fill="#555")
    else:
        s.text(a + 4, b - 6, "← fond", 11, fill="#555"); s.text(a + FW * k - 4, b - 6, "avant (porte) →", 11, anchor="end", fill="#555")
    def F(d, y):  # d = distance depuis le fond, y depuis le haut
        return (X0 + (FW - d) * k if front_left else X0 + d * k), Y0 + y * k
    return F

# Flanc GAUCHE : ventilateur en bas
LX, LY = 900, 170
F = flank(LX, LY, "Flanc GAUCHE (vu de l'extérieur)", False)
a, b = F(150, 450); s.rect(a - 40 * k, b - 40 * k, 80 * k, 80 * k, fill="#e0e0e0", stroke=DK, sw=1.5); s.circle(a, b, 34 * k, fill="#fff", stroke="#777")
s.text(a, b - 48 * k, "E1 ventilateur Elmeko LV 80", 12, anchor="middle", bold=True)
s.text(a, b + 40 * k + 16, "découpe 68 × 68, centre y 450, à 150 du fond", 10, anchor="middle", fill="#555")
s.text(a, b + 40 * k + 30, "souffle vers l'intérieur, sous le VFD", 10, anchor="middle", fill=OR)
s.lines(LX + 12, LY + 40, ["Cotes : y depuis le haut du coffret,", "distance depuis la paroi du FOND.", "Profondeur dans le coffret : 40,5 mm,",
                               "sous le VFD, au-dessus des borniers (plaque y 425).", "Rien d'autre sur ce flanc."], 11, lh=15)

# Flanc DROIT : grille en haut, Q0, boutons, embase C14
RX, RY = 1240, 170
F = flank(RX, RY, "Flanc DROIT (vu de l'extérieur)", True)
a, b = F(150, 90); s.rect(a - 40 * k, b - 40 * k, 80 * k, 80 * k, fill="#e0e0e0", stroke=DK, sw=1.5)
for i in range(6):
    s.pl([(a - 34 * k, b - 30 * k + i * 12 * k), (a + 34 * k, b - 30 * k + i * 12 * k)], "#777", 1.5)
s.text(a + 46 * k, b - 4, "E2 grille GV 80", 12, bold=True); s.text(a + 46 * k, b + 11, "découpe 68 × 68", 10, fill="#555"); s.text(a + 46 * k, b + 24, "y 90, 150 du fond", 10, fill="#555")
a, b = F(150, 210); s.rect(a - 32.5 * k, b - 32.5 * k, 65 * k, 65 * k, fill="#ffeb3b", stroke=DK, sw=1.8, rx=3)
s.circle(a, b, 18 * k, fill=RD, stroke=DK); s.pl([(a - 16 * k, b), (a + 16 * k, b)], "#fff", 4)
s.text(a + 40 * k, b - 4, "Q0", 13, bold=True); s.text(a + 40 * k, b + 11, "Ø 10 + 4 × Ø 4,2", 10, fill="#555"); s.text(a + 40 * k, b + 24, "carré 48 × 48, y 210", 10, fill="#555")
for (yy, c, lab) in ((290, "#e53935", "S2 Arrêt"), (345, "#43a047", "S1 Marche"), (400, "#212121", "S3 Broche")):
    a, b = F(150, yy); s.circle(a, b, 15 * k, fill=c, stroke=DK, sw=1.8)
    if lab.startswith("S3"):
        s.rect(a - 3 * k, b - 12 * k, 6 * k, 24 * k, fill="#bdbdbd", stroke="#111", sw=1, rx=2)
    s.text(a + 24 * k, b - 2, lab, 12, bold=True); s.text(a + 24 * k, b + 13, f"Ø 22,5 · y {yy}", 10, fill="#555")
    if lab.startswith("S3"):
        s.text(a + 24 * k, b + 26, "sélecteur usinage / outil", 10, fill="#555")
a, b = F(150, 465); s.rect(a - 15.5 * k, b - 12 * k, 31 * k, 24 * k, fill="#424242", stroke=DK, sw=1.5, rx=2)
s.rect(a - 9 * k, b - 6 * k, 18 * k, 12 * k, fill="#9e9e9e", stroke="#222", sw=1, rx=1)
s.text(a + 24 * k, b - 2, "X0 embase C14", 12, bold=True, fill=RD); s.text(a + 24 * k, b + 13, "découpe 27,5 × 19,9", 10, fill="#555"); s.text(a + 24 * k, b + 26, "à encliqueter, y 465", 10, fill="#555")
# S4 (option) : poussoir lumineux « Arrêt Pi », sous S3 et C14
a, b = F(150, 520); s.circle(a, b, 15 * k, fill="#1e88e5", stroke=DK, sw=1.8); s.circle(a, b, 7 * k, fill="#bbdefb", stroke="#0d47a1")
s.text(a + 24 * k, b - 2, "S4 Arrêt Pi", 12, bold=True, fill="#1565c0"); s.text(a + 24 * k, b + 13, "option · XB5AW36B5 · y 520", 10, fill="#555")
# X4 / X5 : traversées Neutrik format D (trou Ø 24 + 2 × M3), couvercle SCDX
for (yy, lab, sub, opt) in ((580, "X4 RJ45", "Neutrik NE8FDX-P6 · y 580", False),
                            (635, "X5 USB (option)", "Neutrik NAUSB-W · y 635", True)):
    a, b = F(150, yy); s.rect(a - 13 * k, b - 15.5 * k, 26 * k, 31 * k, fill="#cfd8dc", stroke=DK, sw=1.5, rx=3, dash="4,3" if opt else None)
    s.circle(a, b, 12 * k, fill="#eceff1", stroke="#222"); s.rect(a - 6 * k, b - 5 * k, 12 * k, 10 * k, fill="#555", stroke="#222", sw=1, rx=1)
    s.text(a + 24 * k, b - 2, lab, 12, bold=True, fill="#1565c0" if opt else GY); s.text(a + 24 * k, b + 13, sub, 10, fill="#555")
s.text(RX + 4, RY + FH * k - 8, "X4/X5 : Ø 24 + 2×M3 · capot SCDX + joint SCDP-FX", 10, fill="#555")
s.lines(RX, RY + FH * k + 25, ["Tous à 150 du fond (100 de l'avant) : les corps", "(Q0 44, boutons/sélecteur ≈ 50, C14 27) dépassent",
                               "de ≈ 20–30 mm sur le bord droit de la plaque,", "là où il n'y a que les goulottes (devant elles).",
                               "Monter à blanc avant de percer.", "Air : entre en bas à gauche, sort en haut à droite."], 11, lh=15)

# ------------------------------------------------------------------ FOND : PLAQUE PASSE-CÂBLES
GPX, GPY = 1600, 190
gk = 1.4
s.text(GPX, GPY - 90, "Fond : plaque passe-câbles (vue de dessus)", 16, bold=True)
s.text(GPX, GPY - 70, "≈ 445 × 130 mm (plaque Schneider fournie, cote catalogue NSYTLE : à mesurer)", 11, fill="#555")
def G(x, y): return GPX + x * gk, GPY + y * gk
a, b = G(0, 0); s.rect(a, b, 445 * gk, 130 * gk, fill="#f5f5f5", stroke=DK, sw=2, rx=2)
s.text(a + 222 * gk, b - 6, "fond (côté plaque de montage)", 10, anchor="middle", fill="#555")
s.text(a + 222 * gk, b + 130 * gk + 14, "avant (porte)", 10, anchor="middle", fill="#555")
def gl(x, y, d, c, t, dash=None):
    a, b = G(x, y); s.circle(a, b, d / 2 * gk, fill="#fff", stroke=c, sw=2, dash=dash); s.text(a, b + 4, t, 9, anchor="middle", bold=True, fill=c)
gl(40, 40, 20, PU, "BR")
for i, t in enumerate(["X", "Y1", "Y2", "Z"]): gl(90 + i * 30, 40, 16.2, OR, t)
for i, t in enumerate(["X", "Y1", "Y2", "Z"]): gl(225 + i * 30, 40, 16.2, BL, t)
gl(225, 92, 16.2, RD, "AU")
for i, t in enumerate(["B1", "B2", "B3", "B4", "B5", "B6"]): gl(255 + i * 30, 92, 16.2, GY, t)
gl(195, 92, 16.2, "#999", "+1", dash="3,2")
s.lines(GPX, GPY + 130 * gk + 40, [
    "M20 laiton CEM : BR = câble broche ÖLFLEX CHAIN 809 CY 4G1 (sous le VFD)",
    "M16 orange : 36 V des moteurs X, Y1, Y2, Z (ÖLFLEX FD 810 2 × 1)",
    "M16 bleu : signaux moteurs (UNITRONIC FD CY 4 × 0,25)",
    "M16 vert : capteurs B1…B6 · AU = arrêt d'urgence déporté",
    "Trous Ø 16,2 (M16) et Ø 20,2 (M20), entraxe 30 mm.",
    "15 câbles pour 14 M16 achetés : il en manque 1 (« +1 »),",
    "ou B5/B6 seulement si utilisés. Palpeur : plus tard.",
    "L'alimentation secteur arrive par l'embase C14 du flanc droit."], 11, lh=16)
s.text(GPX, GPY + 130 * gk + 185, "Toit : 1 trou Ø 6,5 pour l'antenne Wi-Fi PiBot (IPEX → SMA), au-dessus du rail 2,", 11, fill=PU, bold=True)
s.text(GPX, GPY + 130 * gk + 200, "car le coffret acier bloque le Wi-Fi. Le Pi n'a pas de prise d'antenne : Ethernet (X4).", 11, fill=PU, bold=True)

# ------------------------------------------------------------------ TABLEAU
TX, TY = 1600, 720
s.text(TX, TY, "Dimensions utilisées (L × H × P, mm)", 15, bold=True)
rows = [("Coffret S3D NSYS3D7525P", "L 500 × H 700 × P 250", "reçu ✓"),
        ("Plaque fournie", "L 450 × H 650", "mesurée par jéjé ✓"),
        ("G1 XDR-240E-36", "40 × 124,2 × 116", "fiche Mean Well ✓"),
        ("G2 HDR-60-24", "52,5 × 90 × 54,5", "Conrad + manuel ✓"),
        ("K1 Finder 22.32", "17,5 × 84 × 60,8", "Conrad + notice ✓"),
        ("Bloc aux. Finder 022.33", "≈ 9 × 84, clipsé sur K1", "largeur à vérifier"),
        ("F1 C10 1P+N", "18 ou 36 × ≈ 85", "modèle pas choisi (36 réservés)"),
        ("Borniers PT2.5", "5,2 × 48,5 (44 + 6 PE + butées)", "estimé, clones"),
        ("A1 PiBot boîtier DIN", "≈ 160 × 100 × 45", "estimé, à mesurer"),
        ("A2 Pi 4 + boîtier DIN", "≈ 105 × 90 × 60 (Pi 85 × 56)", "boîtier estimé, à mesurer"),
        ("G3 DDR-15G-5", "17,5 × 93 × 56", "catalogue Mean Well ✓"),
        ("B8 TC-NTL42-F01-NO", "17 × 83 × 48", "fiche Conrad ✓"),
        ("U1 VFD Vevor 2,2 kW", "125 × 186 × 126", "photo vendeur, trous à mesurer"),
        ("Q0 TC-LW26-20", "65 × 65, corps 43 × 44", "fiche ✓"),
        ("X0 embase C14", "31 × 24, découpe 27,5 × 19,9", "fiche ✓"),
        ("E1 LV 80 / E2 GV 80", "80 × 80, découpe 68 × 68", "fiche Elmeko ✓")]
for i, (a1, b1, c1) in enumerate(rows):
    y = TY + 24 + i * 19
    if i % 2 == 0: s.rect(TX - 4, y - 14, 690, 19, fill="#f5f5f5", stroke="none", sw=0, rx=0)
    s.text(TX, y, a1, 11, bold=True); s.text(TX + 170, y, b1, 11); s.text(TX + 380, y, c1, 11, fill=("#2e7d32" if "✓" in c1 else RD))
s.text(TX, TY + 24 + len(rows) * 19 + 6, "✓ = lu sur une fiche technique. Le reste : mesurer à réception avant de percer. Détails : dimensions_composants.md.", 11, fill="#555", italic=True)

# ------------------------------------------------------------------ NOTES
NX, NY = 1600, 1095
s.text(NX, NY, "Place, chaleur, règles", 15, bold=True)
s.lines(NX, NY + 22, [
    "• Surface occupée ≈ 180 000 mm² sur 292 500 : ≈ 38 % libres, surtout entre les rails (air, câblage).",
    "• Profondeur : ≈ 215–220 mm devant la plaque. VFD 126 → ≈ 95 mm devant lui :",
    "  aucun appareil sur la porte (tout est sur le flanc droit). Pi + G3 : ≈ 8 W de plus.",
    "• VFD : 75 mm libres au-dessus, 240 en dessous ; air de bas en haut. Ventilateur en bas",
    "  du flanc gauche, sous le VFD ; grille en haut du flanc droit, au-dessus des alims.",
    "• Alims Mean Well : 40 mm au-dessus (43 réels), 20 en dessous (23 réels), montage vertical (entrée 230 V en bas).",
    "• Séparation : 230 V dans GT2 et GV, très basse tension dans GT1 et à droite ; croiser à 90°.",
    "• PE : bornes PE de X1 + goujon de terre du coffret + tresse de porte.",
    "  Blindages : barrette de terre dans la place libre du rail 3.",
    "• Tout le 230 V à faire contrôler par un électricien avant la mise sous tension."], 12, lh=17)
s.text(20, H - 15, "Plan de principe à l'échelle, non certifié. Repères identiques au schéma électrique (schema_armoire_CNC rév. F). Rév. E : coffret 700 × 500, mêmes appareils que la rév. D, rails et goulottes répartis sur 650 de haut.", 11, fill="#777", italic=True)
s.save(sys.argv[1])
