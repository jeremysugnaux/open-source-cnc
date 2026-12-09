# Plans 2D du pendant rév. A : face avant cotée + implantation de la carte porteuse
# usage : python3 plans_pendant.py <dossier_sortie>
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
GY = "#555"; RD = "#c62828"; BL = "#1565c0"; PU = "#6a1b9a"; GN = "#2e7d32"; OR = "#ef6c00"

# ---------------- face avant (échelle 3 px/mm)
k = 3.0
W, L = 120, 250
s = S(1500, 1000)
s.text(20, 34, "Pendant FluidNC — face avant cotée (rév. A, vue de face, cotes en mm)", 22, bold=True)
s.text(20, 56, "Même perçage pour la face imprimée (3 mm) et la face alu (5 mm). Cotes des composants marquées (?) : mesurer avant d'usiner.", 13, fill=GY)
ox, oy = 80, 120          # coin haut-gauche de la face (Y = L en haut)


def P(x, y):  # x centré, y depuis le bas
    return ox + (x + W / 2) * k, oy + (L - y) * k


s.rect(ox, oy, W * k, L * k, fill="#eceff1", stroke="#333", sw=2, rx=8 * k)
# écran
ex, ey = P(-23, 155.5 + 30.5)
s.rect(ex, ey, 46 * k, 61 * k, fill="#263238", stroke="#000", rx=2)
s.text(ex + 23 * k, ey + 30 * k, "écran 46 × 61", 13, anchor="middle", fill="#fff")
cx, cy = P(-25, 155.5 + 43)
s.rect(cx, cy, 50 * k, 86 * k, fill="none", stroke=BL, sw=1.2, dash="6,4", rx=2)
s.text(cx + 50 * k + 6, cy + 12, "circuit CYD 50 × 86 (?)", 11, fill=BL)
# boutons
for x, c, n in ((-35, RD, "rouge"), (0, "#f9a825", "jaune"), (35, GN, "vert")):
    X, Y = P(x, 98)
    s.circle(X, Y, 8.1 * k, fill=c, stroke="#333")
    s.text(X, Y + 8.1 * k + 16, f"Ø16,2 {n}", 11, anchor="middle")
# MPG
X, Y = P(0, 46)
s.circle(X, Y, 40 * k, fill="none", stroke=PU, sw=1.2, dash="6,4")
s.circle(X, Y, 31 * k, fill="#fff", stroke="#333")
s.text(X, Y, "volant MPG", 13, anchor="middle", bold=True)
s.text(X, Y + 16, "découpe Ø62 (?)", 11, anchor="middle")
s.text(X, Y + 30, "bride Ø80 (pointillé)", 11, anchor="middle", fill=PU)
for i in range(3):
    a = math.radians(-90 + 120 * i)
    s.circle(*P(36 * math.cos(a), 46 + 36 * math.sin(a)), 2.15 * k, fill="#fff", stroke="#333")
s.text(X + 30 * k, Y + 40 * k + 4, "3 × Ø4,3 sur Ø72 (?)", 11, fill=PU)
# vis d'assemblage
for (x, y) in [(-51, 9), (51, 9), (-51, 241), (51, 241)]:
    s.circle(*P(x, y), 1.7 * k, fill="none", stroke=GY, dash="3,2")


def cote_h(x1, x2, y, t):
    a, b = P(x1, y)[0], P(x2, y)[0]; yy = P(0, y)[1]
    s.pl([(a, yy), (b, yy)], "#777", 1)
    s.pl([(a, yy - 5), (a, yy + 5)], "#777", 1); s.pl([(b, yy - 5), (b, yy + 5)], "#777", 1)
    s.text((a + b) / 2, yy - 5, t, 11, anchor="middle", fill="#333")


def cote_v(y1, y2, x, t):
    xx = P(x, 0)[0]; a, b = P(0, y1)[1], P(0, y2)[1]
    s.pl([(xx, a), (xx, b)], "#777", 1)
    s.pl([(xx - 5, a), (xx + 5, a)], "#777", 1); s.pl([(xx - 5, b), (xx + 5, b)], "#777", 1)
    s.text(xx - 6, (a + b) / 2, t, 11, anchor="middle", rot=-90)


cote_h(-60, 60, -8, "120")
cote_v(0, 250, -66, "250")
cote_v(0, 46, 68, "46 (axe MPG)")
cote_v(0, 98, 80, "98 (axe boutons)")
cote_v(0, 155.5, 92, "155,5 (axe écran)")
cote_h(-35, 0, 120, "35"); cote_h(0, 35, 120, "35")
s.text(P(0, 250)[0], oy - 12, "▲ haut : arrêt d'urgence Ø22,3 sur la tranche (axe à 28 du dos)", 12, anchor="middle", bold=True, fill=RD)
s.text(P(0, 0)[0], oy + L * k + 48, "▼ bas : presse-étoupe M16 sur la tranche (axe à 25 du dos)", 12, anchor="middle", bold=True, fill=OR)

# ------------- carte porteuse (échelle 5 px/mm) à droite
k2 = 5.0
px0, py0 = 640, 110
PW, PH = 90, 80
s.text(px0, 90, "Carte porteuse PND-A — 90 × 80 mm, 2 couches, 1,6 mm (vue de dessus, composants)", 15, bold=True, fill=PU)


def Q(x, y):  # origine coin bas-gauche du PCB
    return px0 + x * k2, py0 + (PH - y) * k2


s.rect(px0, py0, PW * k2, PH * k2, fill="#e8f5e9", stroke=GN, sw=2, rx=10)
for (x, y) in [(4, 4), (86, 4), (4, 76), (86, 76)]:
    s.circle(*Q(x, y), 1.6 * k2, fill="#fff", stroke="#333")
s.text(Q(45, 1.2)[0], Q(45, 1.2)[1], "H1–H4 Ø3,2 à 4 mm des bords (entraxe 82 × 72)", 10, anchor="middle", fill=GY)


def comp(x, y, w, h, t, sub="", c="#fff", tc="#222"):
    X, Y = Q(x, y + h)
    s.rect(X, Y, w * k2, h * k2, fill=c, stroke="#333", sw=1.2, rx=3)
    s.text(X + w * k2 / 2, Y + h * k2 / 2 - 2, t, 11, anchor="middle", bold=True, fill=tc)
    if sub:
        s.text(X + w * k2 / 2, Y + h * k2 / 2 + 12, sub, 9, anchor="middle", fill=GY)


# bord bas = côté câble (entrée), bord haut = côté CYD
comp(8, 6, 16, 9, "J1 24 V", "bornier 3,5 × 2", "#ffcdd2")
comp(28, 6, 22, 9, "J2 UART", "TX RX GND", "#e1f5fe")
comp(54, 6, 16, 9, "J8 AU", "2 pts, isolé", "#ffcdd2", RD)
comp(74, 6, 10, 9, "J9", "rés.", "#eee")
comp(8, 20, 14, 10, "F1 D1 D2", "PTC/SS34/TVS", "#fff3e0")
comp(25, 20, 14, 12, "U2", "TSR 1-2450", "#c8e6c9")
comp(42, 20, 12, 10, "U4 R8 R9", "ESD UART", "#e1f5fe")
comp(8, 36, 22, 9, "J3 MPG", "+5 0V A B", "#ede7f6")
comp(34, 36, 18, 10, "U3 74LVC2G17", "R1–R4 C3–C5", "#ede7f6")
comp(58, 36, 22, 9, "J5 boutons", "R J V GND", "#fffde7")
comp(58, 22, 22, 10, "R5–R7 C6–C8", "D3 ESD", "#fffde7")
comp(8, 66, 14, 7, "J7 → P1", "5V TX RX GND", "#bbdefb")
comp(36, 66, 14, 7, "J4 → CN1", "GND A B 3V3", "#bbdefb")
comp(64, 66, 14, 7, "J6 → P6", "IO4 IO17 IO16", "#bbdefb")
comp(8, 52, 10, 6, "LED1", "5 V", "#fff")
comp(66, 52, 18, 6, "TP1–TP4", "", "#fff")
s.text(Q(45, 61)[0], Q(45, 61)[1], "Barrette 1×4 au pas 2,54 vers les câbles MX1.25 → Dupont livrés avec le CYD", 10, anchor="middle", fill=BL)
s.text(Q(45, 49)[0], Q(45, 49)[1], "Plan de masse GND sur les 2 faces, + 24 V en piste 0,5 mm, isolation ≥ 1 mm autour de J8", 10, anchor="middle", fill=GY)

ny = py0 + PH * k2 + 40
notes = [
    "Implantation indicative à reprendre dans KiCad 8 (empreintes réelles, routage à la main).",
    "Ordre conseillé : schéma KiCad → empreintes → placement comme ci-dessus → routage 2 couches",
    "→ DRC aux règles JLCPCB (piste/isolement 0,15 mm mini, ici 0,3 mm conseillé) → Gerber + BOM/CPL.",
    "SMD (0805, SOT-23-6, SMB) : montage JLC PCBA économique, ou soudure au fer (faisable).",
    "THT (borniers, TSR 1-2450, barrettes) : soudés à la main.",
    "J8 (AU) est électriquement séparé : il ne sert que de point de raccordement des fils du champignon.",
]
s.lines(px0, ny, notes, 12, lh=18)
s.text(20, 985, "Source : electronique/pendant/sources/plans_pendant.py", 11, fill=GY)
s.save(os.path.join(OUT, "plans_pendant.svg"))
