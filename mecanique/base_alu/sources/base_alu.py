# Générateur du plan de la base (établi) en profilés alu pour la CNC Teys Cocset.
# Toutes les cotes en mm. Modifier les paramètres puis relancer :
#   python3 base_alu.py  -> ../plan_base_alu.svg
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import S

# ---------------- paramètres ----------------
L   = 1200   # longueur hors-tout (axe Y machine, le long des rails)
W   = 1100   # largeur hors-tout (axe X machine, le long du portique)
H   = 900    # hauteur du dessus du plateau (pieds au milieu de leur réglage)
TP  = 25     # épaisseur plateau supérieur (MDF 25)
TS  = 19     # épaisseur étagère (MDF 19)
HF  = 60     # hauteur pied réglable + base (réglage ±15)
LEG = H - TP - HF           # longueur des pieds 40x80
ZT0 = HF + LEG - 80         # bas des longerons hauts
ZB0 = HF                    # bas des longerons bas (affleurent le bas des pieds)
ZB1 = ZB0 + 80              # dessus des longerons bas = dessous étagère
XB  = (240, 860)            # axes des 2 sommiers sous les profilés de la machine (centre ±310)
ARM = dict(x0=880, d=250, y0=350, w=500, z0=240, h=500)  # coffret Schneider S3D 500x500x250
POSTS_Y = (450, 750)        # axes des 2 montants du coffret
MACH = dict(x0=200, x1=900, y0=60, y1=978)                # emprise de la base machine (700 x 918)
GANTRY_W = 942.5

cut = [  # repère, profilé, longueur, qté, rôle
 ("A", "40x80L I rainure 8", LEG, 4, "pieds (taraudage M8 en bout, côté sol)"),
 ("B", "40x80L I rainure 8", L-160, 2, "longerons hauts (côtés longs)"),
 ("C", "40x80L I rainure 8", W-80, 2, "traverses hautes (avant / arrière)"),
 ("D", "40x80L I rainure 8", L-80, 2, "sommiers sous la machine"),
 ("E", "40x80L I rainure 8", L-160, 2, "longerons bas"),
 ("F", "40x80L I rainure 8", W-80, 2, "traverses basses"),
 ("G", "40x40L I rainure 8", L-80, 2, "supports d'étagère (dont celui des montants)"),
 ("H", "40x40L I rainure 8", ZT0-ZB1, 2, "montants du coffret électrique"),
]

s = S(2400, 1560)
K = 0.42  # échelle px/mm
s.text(1200, 46, "CNC Teys Cocset – base en profilés alu 40×80 rainure 8 (établi)", 30, "middle", True)
s.text(1200, 80, f"Cotes en mm. Plateau à {H} du sol (pieds à mi-réglage). Hypothèses à vérifier : voir README. Rév. A – 8 déc. 2026", 16, "middle", italic=True, fill="#555")

AL = "#9aa6b2"; AL2 = "#c9d0d8"; WOOD = "#e8cf9f"; MDF = "#d9b77a"; RED = "#c0392b"; BLUE = "#2c6fbb"

def dim_h(x1, x2, y, txt, size=14, ext=None):
    s.pl([(x1, y), (x2, y)], "#333", 1)
    for x in (x1, x2):
        s.pl([(x, y-6), (x, y+6)], "#333", 1)
    s.add(f'<text x="{(x1+x2)/2:.1f}" y="{y-5:.1f}" font-size="{size}" text-anchor="middle" fill="#222" stroke="#fff" stroke-width="4" paint-order="stroke">{txt}</text>')

def dim_v(x, y1, y2, txt, size=14, left=True):
    s.pl([(x, y1), (x, y2)], "#333", 1)
    for y in (y1, y2):
        s.pl([(x-6, y), (x+6, y)], "#333", 1)
    xm = x-6 if left else x+6
    s.add(f'<text x="{xm:.1f}" y="{(y1+y2)/2:.1f}" font-size="{size}" text-anchor="middle" fill="#222" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate(-90 {xm:.1f} {(y1+y2)/2:.1f})">{txt}</text>')

def label(x, y, t, size=13, anchor="start", fill="#222", bold=False):
    s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{"bold" if bold else "normal"}" stroke="#fff" stroke-width="3" paint-order="stroke">{t}</text>')

# ================= VUE DE DESSUS =================
ox, oy = 110, 140 + L*K   # origine (X=0, Y=0) en bas à gauche ; Y vers le haut
def P(x, y): return ox + x*K, oy - y*K
def R(x0, y0, x1, y1, **kw):
    a = P(x0, y1); s.rect(a[0], a[1], (x1-x0)*K, (y1-y0)*K, rx=0, **kw)
s.text(ox + W*K/2, 128, "Vue de dessus (plateau retiré)", 20, "middle", True)
# plateau (contour)
R(0, 0, W, L, fill="#fff", stroke="#b08850", sw=1.2, dash="8,5")
# traverses hautes C
R(40, 0, W-40, 40, fill=AL); R(40, L-40, W-40, L, fill=AL)
# longerons B
R(0, 80, 40, L-80, fill=AL); R(W-40, 80, W, L-80, fill=AL)
# sommiers D
for xc in XB: R(xc-20, 40, xc+20, L-40, fill=AL2)
# pieds A
for x0 in (0, W-40):
    for y0 in (0, L-80): R(x0, y0, x0+40, y0+80, fill="#5d6d7e")
# emprise machine
R(MACH['x0'], MACH['y0'], MACH['x1'], MACH['y1'], fill="none", stroke=BLUE, sw=2, dash="10,6")
gx0 = W/2 - GANTRY_W/2
R(gx0, 380, gx0+GANTRY_W, 600, fill="none", stroke=BLUE, sw=1.2, dash="4,4")
label(*P(W/2, 490), "portique 942,5 (position quelconque)", 13, "middle", BLUE)
label(*P(W/2, 700), "emprise base machine 700 × 918", 14, "middle", BLUE, True)
R(380, MACH['y1'], 720, 1160, fill="none", stroke=BLUE, sw=1, dash="3,4")
label(*P(550, 1080), "moteurs Y + chaîne (≈180, côté à vérifier)", 12, "middle", BLUE)
# coffret (sous le plateau, dépasse à droite)
R(ARM['x0'], ARM['y0'], ARM['x0']+ARM['d'], ARM['y0']+ARM['w'], fill="none", stroke=RED, sw=2, dash="6,4")
label(*P(ARM['x0']+ARM['d']+8, ARM['y0']+ARM['w']/2+40), "coffret 500×500×250", 13, "start", RED, True)
label(*P(ARM['x0']+ARM['d']+8, ARM['y0']+ARM['w']/2+5), "sous le plateau,", 12, "start", RED)
label(*P(ARM['x0']+ARM['d']+8, ARM['y0']+ARM['w']/2-30), "porte vers l'extérieur", 12, "start", RED)
for yc in POSTS_Y: R(XB[1]-20, yc-20, XB[1]+20, yc+20, fill=RED, op=0.5)
# repères
for (x, y, t) in [(W/2, 20, "C"), (W/2, L-20, "C"), (20, L/2+150, "B"), (W-20, L/2+150, "B"), (XB[0], 200, "D"), (XB[1], 200, "D"), (20, 40, "A")]:
    s.circle(*P(x, y), 11, fill="#fff", stroke="#222", sw=1.2); s.text(P(x, y)[0], P(x, y)[1]+5, t, 13, "middle", True)
# cotes
dim_h(*[P(0,0)[0], P(W,0)[0]], oy+40, f"{W}")
dim_h(P(0,0)[0], P(XB[0],0)[0], oy+75, f"{XB[0]}")
dim_h(P(0,0)[0], P(XB[1],0)[0], oy+105, f"{XB[1]} (axes sommiers = axes profilés machine)", 13)
dim_v(ox-40, P(0,0)[1], P(0,L)[1], f"{L}")
dim_v(ox-75, P(0,0)[1], P(0,MACH['y0'])[1], "60", 12)
dim_h(P(W,0)[0], P(ARM['x0']+ARM['d'],0)[0], P(0, ARM['y0'])[1]+45, "+30", 12)
label(ox, oy+150, "Avant machine (opérateur) = Y 0, en bas.", 13, fill="#555")

# ================= VUE DE FACE =================
fx, fy = 790, 140 + 1450*K   # origine X=0, Z=0 (sol)
def F(x, z): return fx + x*K, fy - z*K
def RF(x0, z0, x1, z1, **kw):
    a = F(x0, z1); s.rect(a[0], a[1], (x1-x0)*K, (z1-z0)*K, rx=0, **kw)
s.text(fx + W*K/2 + 40, 128, "Vue de face (depuis l'opérateur)", 20, "middle", True)
s.pl([F(-60, 0), F(W+120, 0)], "#555", 1.5)
# machine silhouette
RF(MACH['x0'], H, MACH['x1'], H+80, fill="none", stroke=BLUE, sw=1.5, dash="8,5")
RF(gx0, H+80, gx0+GANTRY_W, H+500, fill="none", stroke=BLUE, sw=1.2, dash="4,4")
label(*F(W/2, H+300), "CNC (hauteur ≈ 500)", 15, "middle", BLUE, True)
s.pl([F(MACH['x0']+60, H+70), F(MACH['x1']-60, H+70)], BLUE, 2)
label(*F(W/2, H+92), "martyr ≈ 970", 12, "middle", BLUE)
# panneau
RF(0, H-TP, W, H, fill=MDF)
# pieds avant
for x0 in (0, W-40): RF(x0, HF, x0+40, HF+LEG, fill="#5d6d7e")
# traverses avant C/F
RF(40, ZT0, W-40, ZT0+80, fill=AL); RF(40, ZB0, W-40, ZB0+80, fill=AL)
# étagère
RF(40, ZB1, 860, ZB1+TS, fill=WOOD, sw=1)
# sommiers (coupe) derrière : dessinés en pointillé
for xc in XB: RF(xc-20, ZT0, xc+20, ZT0+80, fill="none", stroke="#333", sw=1, dash="4,3")
# montant coffret (derrière)
RF(XB[1]-20, ZB1, XB[1]+20, ZT0, fill="none", stroke=RED, sw=1.2, dash="5,4")
# coffret vu de côté
RF(ARM['x0'], ARM['z0'], ARM['x0']+ARM['d'], ARM['z0']+ARM['h'], fill="#f4d6d2", stroke=RED, sw=1.8)
label(*F(ARM['x0']+ARM['d']/2, ARM['z0']+ARM['h']/2+10), "coffret", 13, "middle", RED, True)
label(*F(ARM['x0']+ARM['d']/2, ARM['z0']+ARM['h']/2-15), "(flanc)", 12, "middle", RED)
# pieds réglables
for xc in (20, W-20):
    RF(xc-3, 12, xc+3, HF, fill="#777", sw=0.5); RF(xc-45, 0, xc+45, 12, fill="#333", sw=0.5)
# cotes verticales
xd = F(-40, 0)[0]
for (z1, z2, t) in [(0, HF, f"{HF}"), (0, ZB1, f"{ZB1}"), (0, ZT0, f"{ZT0}"), (0, H, f"{H}")]:
    pass
for i,(z,t_) in enumerate([(HF,f"{HF}"),(ZB1,f"{ZB1}"),(ZT0,f"{ZT0}"),(H,f"{H}"),(H+500,"≈ 1400")]):
    dim_v(fx-25-i*30, F(0,0)[1], F(0,z)[1], t_, 12)
dim_v(F(W+170,0)[0], F(0,ARM['z0'])[1], F(0,ARM['z0']+ARM['h'])[1], "500", 12, left=False)
dim_v(F(W+170,0)[0], F(0,0)[1], F(0,ARM['z0'])[1], f"{ARM['z0']}", 12, left=False)
dim_h(F(0,0)[0], F(W,0)[0], F(0,0)[1]+35, f"{W}")
dim_h(F(ARM['x0'],0)[0], F(ARM['x0']+ARM['d'],0)[0], F(0,0)[1]+70, "250", 12)
label(*F(40, ZB1+TS+20), "étagère / lest", 12)

# ================= VUE DE CÔTÉ =================
sx, sy = 1520, 140 + 1450*K
def Sd(y, z): return sx + y*K, sy - z*K
def RS(y0, z0, y1, z1, **kw):
    a = Sd(y0, z1); s.rect(a[0], a[1], (y1-y0)*K, (z1-z0)*K, rx=0, **kw)
s.text(sx + L*K/2, 128, "Vue de côté droit (porte du coffret)", 20, "middle", True)
s.pl([Sd(-40, 0), Sd(L+60, 0)], "#555", 1.5)
RS(MACH['y0'], H, MACH['y1'], H+80, fill="none", stroke=BLUE, sw=1.5, dash="8,5")
RS(380, H+80, 600, H+500, fill="none", stroke=BLUE, sw=1.2, dash="4,4")
RS(MACH['y1'], H+10, 1160, H+70, fill="none", stroke=BLUE, sw=1, dash="3,4")
label(*Sd(1070, H+100), "moteurs Y", 12, "middle", BLUE)
label(*Sd(490, H+300), "portique", 13, "middle", BLUE)
RS(0, H-TP, L, H, fill=MDF)
for y0 in (0, L-80): RS(y0, HF, y0+80, HF+LEG, fill="#5d6d7e")
RS(80, ZT0, L-80, ZT0+80, fill=AL); RS(80, ZB0, L-80, ZB0+80, fill=AL)
for yc in POSTS_Y: RS(yc-20, ZB1, yc+20, ZT0, fill="none", stroke=RED, sw=1.2, dash="5,4")
RS(ARM['y0'], ARM['z0'], ARM['y0']+ARM['w'], ARM['z0']+ARM['h'], fill="#f4d6d2", stroke=RED, sw=1.8)
label(*Sd(ARM['y0']+ARM['w']/2, ARM['z0']+ARM['h']/2+10), "coffret S3D 500×500 (porte)", 13, "middle", RED, True)
label(*Sd(ARM['y0']+ARM['w']/2, ARM['z0']+ARM['h']/2-18), "fixé sur 2 montants H (4 × M6)", 12, "middle", RED)
label(*Sd(ARM['y0']-5, ARM['z0']+60), "ventilo", 11, "end", RED)
label(*Sd(ARM['y0']+ARM['w']+5, ARM['z0']+ARM['h']-60), "Q0 / grille", 11, "start", RED)
for yc in (40, L-40):
    RS(yc-3, 12, yc+3, HF, fill="#777", sw=0.5); RS(yc-45, 0, yc+45, 12, fill="#333", sw=0.5)
dim_h(Sd(0,0)[0], Sd(L,0)[0], Sd(0,0)[1]+35, f"{L}")
dim_h(Sd(0,0)[0], Sd(80,0)[0], Sd(0,0)[1]+70, "80", 11)
dim_h(Sd(80,0)[0], Sd(L-80,0)[0], Sd(0,0)[1]+70, f"{L-160} (B, E)", 12)
dim_h(Sd(ARM['y0'],0)[0], Sd(ARM['y0']+ARM['w'],0)[0], Sd(0, ARM['z0'])[1]+22, "500", 12)
dim_h(Sd(0,0)[0], Sd(ARM['y0'],0)[0], Sd(0, ARM['z0'])[1]+22, f"{ARM['y0']}", 12)
dim_h(Sd(POSTS_Y[0],0)[0], Sd(POSTS_Y[1],0)[0], Sd(0, ZT0)[1]+22, "300 entre axes", 11)
dim_v(Sd(L+40,0)[0], Sd(0,ZB1)[1], Sd(0,ZT0)[1], f"{ZT0-ZB1} (H)", 12, left=False)
dim_v(Sd(L+75,0)[0], Sd(0,HF)[1], Sd(0,HF+LEG)[1], f"{LEG} (A)", 12, left=False)

# ================= DÉTAILS =================
dx, dy = 110, 840
s.text(dx, dy, "Détails", 20, bold=True)
# détail 1 : pied
k2 = 1.6
bx, by = dx+40, dy+230
s.rect(bx, by-200*k2/2, 80*k2, 120*k2/1.2, fill="#5d6d7e", rx=0)
s.text(bx+40*k2, by-200*k2/2-10, "pied A (40×80)", 13, "middle", True)
for c in (20, 60):
    s.circle(bx+c*k2, by-200*k2/2+120*k2/1.2-6, 4, fill="#fff")
s.rect(bx+20*k2-4, by-200*k2/2+120*k2/1.2, 8, 50, fill="#888", rx=0)
s.rect(bx+20*k2-45*k2/1.5, by-200*k2/2+120*k2/1.2+50, 90*k2/1.5, 14, fill="#333", rx=3)
s.lines(bx+90*k2, by-120, ["Taraudage M8 en bout du noyau", "(option « usinage » Motedis,", "côté sol, 1 noyau sur 2).", "Pied rotule : base Ø90 série 15", "+ tige M8×60 + patin antidérapant.", "Réglage ±15 ; serrer le contre-écrou.", "Option : roulettes à vérin (plus cher)."], 13)
# détail 2 : assemblage d'angle
cx, cy = dx+40, dy+420
s.rect(cx, cy, 40*k2, 140*k2, fill="#5d6d7e", rx=0)
s.rect(cx+40*k2, cy+10, 220, 80*k2, fill=AL, rx=0)
s.add(f'<path d="M{cx+40*k2},{cy+10+80*k2+2} l40,0 l-40,40 z" fill="#444"/>'.replace('l-40,40','l-40,0 l0,40').replace(' l40,0 l-40,0 l0,40',' l40,0 l-40,40'))
s.add(f'<path d="M{cx+40*k2},{cy+10-2} l40,0 l-40,-40 z" fill="#444"/>')
s.lines(cx+40*k2+230, cy+20, ["Longeron/traverse 40×80 sur pied :", "2 cornières 40 rainure 8 I par extrémité", "(une par rainure de la face de 80),", "vis M8×16 + écrous à guidage M8.", "Équerrer en mesurant les diagonales", "avant le serrage final (Loctite 243)."], 13)

# ================= TABLEAU DE COUPE =================
tx, ty = 1060, 860
s.text(tx, ty, "Liste de coupe (coupe d'équerre ±0,5, extrémités ébavurées)", 20, bold=True)
cols = [0, 50, 260, 360, 410]
hdr = ["Rep.", "Profilé", "Longueur", "Qté", "Rôle"]
for c, h in zip(cols, hdr): s.text(tx+c, ty+34, h, 14, bold=True)
tot80 = tot40 = 0
for i, (r, p, l, q, role) in enumerate(cut):
    y = ty + 60 + i*26
    for c, v in zip(cols, [r, p, f"{l:.0f}", str(q), role]): s.text(tx+c, y, v, 14)
    if "40x80" in p: tot80 += l*q
    else: tot40 += l*q
y = ty + 60 + len(cut)*26 + 10
s.text(tx, y, f"Total : 40×80L = {tot80/1000:.2f} m (12 pièces + 4 pieds) ; 40×40L = {tot40/1000:.2f} m", 14, bold=True)
s.lines(tx, y+34, [
 f"Plateau MDF {TP} mm : {W} × {L} (ou multiplex 27), vissé sur B, C et D : 16 vis fraisées M6×40 + écrous à guidage M6.",
 f"Étagère MDF {TS} mm : 860 × {L}, encoches 40×80 aux 2 pieds de gauche et 20×40 aux 2 montants H.",
 "Sommiers D : axes sous les profilés 40×80 à plat de la machine (±310 du centre).",
 "Machine fixée au plateau : 6 équerres acier (M5 + écrous en T série 20 côté machine, M6 + écrous à frapper côté plateau).",
 "  → glisser 6 écrous M5 dans la rainure extérieure basse des 40×80 à plat AVANT de fermer le cadre machine (MP-001/002).",
 "Coffret : 4 vis M6 à travers le fond (rondelles d'étanchéité) dans les montants H, ou pattes murales Schneider (réf. à vérifier).",
], 13, lh=22)
s.lines(tx, y+190, [
 "Hypothèses : plateau à 900 → martyr ≈ 970 (travail debout) ; changer H puis relancer le script.",
 "Côté des moteurs Y et place des chaînes à vérifier sur la machine montée ; laisser ≥ 180 mm derrière la base.",
], 13, lh=22, fill="#a04000")

s.save(os.path.join(os.path.dirname(__file__), "..", "plan_base_alu.svg"))
print("LEG", LEG, "ZT0", ZT0, "ZB1", ZB1, "tot80", tot80, "tot40", tot40)
