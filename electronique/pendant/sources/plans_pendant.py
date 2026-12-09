# Plans 2D du pendant rév. B : face avant cotée + implantation de la petite carte PND-B
# usage : python3 plans_pendant.py <dossier_sortie>
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
GY = "#555"; RD = "#c62828"; BL = "#1565c0"; PU = "#6a1b9a"; GN = "#2e7d32"; OR = "#ef6c00"

k = 3.2
W, L = 130, 210
s = S(1450, 880)
s.text(20, 34, "Pendant FluidNC — face avant cotée (rév. B, vue de face, cotes en mm)", 22, bold=True)
s.text(20, 56, "Même perçage pour la face imprimée (3 mm) et la face alu (5 mm). Cotes marquées (?) : mesurer l'écran et le volant reçus avant d'usiner.", 13, fill=GY)
ox, oy = 90, 100


def P(x, y):
    return ox + (x + W / 2) * k, oy + (L - y) * k


s.rect(ox, oy, W * k, L * k, fill="#eceff1", stroke="#333", sw=2, rx=8 * k)
cx, cy = P(-53, 150 + 34)
s.rect(cx, cy, 106 * k, 68 * k, fill="none", stroke=BL, sw=1.2, dash="6,4", rx=2)
s.text(cx + 4, cy - 6, "circuit de l'écran 106 × 68 (?) — 4 × M3 sur 98 × 60 (?)", 11, fill=BL)
ex, ey = P(-48.5, 150 + 28)
s.rect(ex, ey, 97 * k, 56 * k, fill="#263238", stroke="#000", rx=2)
s.text(ex + 48.5 * k, ey + 26 * k, "fenêtre écran 97 × 56", 14, anchor="middle", fill="#fff")
s.text(ex + 48.5 * k, ey + 26 * k + 18, "4,3\" IPS 800×480, chanfrein 1,5", 11, anchor="middle", fill="#cfd8dc")
for dx in (-49, 49):
    for dy in (-30, 30):
        s.circle(*P(dx, 150 + dy), 1.5 * k, fill="none", stroke=BL)
X, Y = P(0, 56)
s.circle(X, Y, 40 * k, fill="none", stroke=PU, sw=1.2, dash="6,4")
s.circle(X, Y, 31 * k, fill="#fff", stroke="#333")
s.text(X, Y, "volant MPG", 13, anchor="middle", bold=True)
s.text(X, Y + 16, "découpe Ø62 (?)", 11, anchor="middle")
s.text(X, Y + 30, "bride Ø80 (pointillé)", 11, anchor="middle", fill=PU)
for i in range(3):
    a = math.radians(-90 + 120 * i)
    s.circle(*P(36 * math.cos(a), 56 + 36 * math.sin(a)), 2.15 * k, fill="#fff", stroke="#333")
s.text(X + 42 * k, Y + 6, "3 × Ø4,3 sur Ø72 (?)", 11, fill=PU)
for (x, y) in [(-56, 9), (56, 9), (-56, 201), (56, 201)]:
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


cote_h(-65, 65, -8, "130")
cote_v(0, 210, -71, "210")
cote_v(0, 56, 73, "56 (axe volant)")
cote_v(0, 150, 85, "150 (axe écran)")
s.text(20, oy + L * k + 48, "▼ bas : presse-étoupe M16 sur la tranche (axe à 20 du dos) · épaisseur 40 (imprimé) / 39 (alu)", 12, bold=True, fill=OR)

k2 = 7.0
px0, py0 = 640, 110
PW, PH = 60, 45
s.text(px0, 90, "Carte PND-B — 60 × 45 mm, 2 couches, 1,6 mm (vue côté composants)", 15, bold=True, fill=PU)


def Q(x, y):
    return px0 + x * k2, py0 + (PH - y) * k2


s.rect(px0, py0, PW * k2, PH * k2, fill="#e8f5e9", stroke=GN, sw=2, rx=10)
for (x, y) in [(4, 4), (56, 4), (4, 41), (56, 41)]:
    s.circle(*Q(x, y), 1.6 * k2, fill="#fff", stroke="#333")


def comp(x, y, w, h, t, sub="", c="#fff"):
    X, Y = Q(x, y + h)
    s.rect(X, Y, w * k2, h * k2, fill=c, stroke="#333", sw=1.2, rx=3)
    s.text(X + w * k2 / 2, Y + h * k2 / 2 - 2, t, 11, anchor="middle", bold=True)
    if sub:
        s.text(X + w * k2 / 2, Y + h * k2 / 2 + 12, sub, 9, anchor="middle", fill=GY)


comp(9, 3, 13, 8, "J1 24 V", "+24 0V", "#ffcdd2")
comp(24, 3, 15, 8, "J2 UART", "TX RX GND", "#e1f5fe")
comp(40, 3, 13, 8, "J3 volant", "+5 0V A B", "#ede7f6")
comp(4, 14, 14, 10, "F1 D1 D2", "PTC SS34 TVS", "#fff3e0")
comp(20, 14, 12, 12, "U2", "TSR 1-2450", "#c8e6c9")
comp(34, 14, 10, 10, "U4", "ESD", "#e1f5fe")
comp(46, 14, 12, 12, "U3", "74LVC2G17", "#ede7f6")
comp(9, 33, 18, 6, "J7 → P1", "5V TX RX GND", "#bbdefb")
comp(33, 33, 18, 6, "J4 → ext.", "IO17 IO18 3V3 GND", "#bbdefb")
s.text(Q(30, 28)[0], Q(30, 28)[1], "LED1 · TP 24V/5V/3V3/GND", 10, anchor="middle", fill=GY)
ny = py0 + PH * k2 + 40
notes = [
    "Fixée au dos (coque arrière) derrière l'écran, trous Ø3,2 entraxe 52 × 37.",
    "Barrettes 1×4 au pas 2,54 vers les câbles livrés avec l'écran (JST 1,25 → Dupont).",
    "Une dizaine de composants : premier projet KiCad idéal (schéma → empreintes → placement",
    "comme ci-dessus → routage 2 couches → DRC JLCPCB → Gerber). CMS au fer ou montage JLC.",
    "Variante encore plus simple : pas de PCB, convertisseur 24→5 V tout fait + 2 diviseurs",
    "de tension sur plaque à pastilles pour le volant.",
]
s.lines(px0, ny, notes, 12, lh=18)
s.text(20, 865, "Source : electronique/pendant/sources/plans_pendant.py", 11, fill=GY)
s.save(os.path.join(OUT, "plans_pendant.svg"))
