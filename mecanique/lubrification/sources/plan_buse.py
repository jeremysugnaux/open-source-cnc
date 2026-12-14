"""Plan de la buse venturi + circuit d'air (SVG). Usage : python3 plan_buse.py <dossier>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'electronique', 'sources'))
from svglib import S
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
k = 9.0  # échelle : 1 mm = 9 px
s = S(1200, 1000)
s.text(600, 34, "Buse venturi maison (alu) : plan et circuit d'air, rév. A", 20, "middle", bold=True)
s.text(600, 58, "Coupe dans le plan du jet (Z = 9). Cotes en mm. Bloc 36 × 20 × 18, alu 6082 ou 2017.", 12, "middle", italic=True)
ox, oy = 120, 130            # coin arrière gauche du bloc (X = 0, Y = +10)
def P(x, y): return (ox + x * k, oy + (10 - y) * k)
x0, y0 = P(0, 10); s.rect(x0, y0, 36 * k, 20 * k, fill="#eef1f5", stroke="#333", sw=2, rx=6)
def bore(xa, xb, d, c="#fff"):
    a = P(xa, d / 2); s.rect(a[0], a[1], (xb - xa) * k, d * k, fill=c, stroke="#1565c0", sw=1.2, rx=0)
bore(0, 7, 4.2); bore(7, 22, 2.5); bore(21.5, 25.5, 0.8); bore(26, 36, 2.5); bore(29, 36, 5.0)
# cônes
for xa, xb, sgn in ((22, 22.75, 1), (26, 25.25, -1)):
    a = P(xa, 1.25); b = P(xb, 0.4); c = P(xa, -1.25); d = P(xb, -0.4)
    s.pl([a, b, d, c], "#1565c0", 1.2)
# huile : M5 sur le flanc + Ø0,6
xh = 23.5
a = P(xh - 2.1, 10); s.rect(a[0], a[1], 4.2 * k, 6 * k, fill="#fff8e1", stroke="#e65100", sw=1.2, rx=0)
a = P(xh - 0.3, 4); s.rect(a[0], a[1], 0.6 * k, 4 * k, fill="#fff8e1", stroke="#e65100", sw=1.2, rx=0)
# flèches
s.pl([(ox - 90, P(0, 0)[1]), (ox - 5, P(0, 0)[1])], "#1565c0", 2.5, arrow=True)
s.text(ox - 95, P(0, 0)[1] - 28, "AIR 1,5–2,5 bar", 12, "start", bold=True, fill="#1565c0")
s.pl([(ox + 36 * k + 5, P(0, 0)[1]), (ox + 36 * k + 90, P(0, 0)[1])], "#1565c0", 2.5, arrow=True)
s.text(ox + 36 * k + 20, P(0, 0)[1] - 10, "BROUILLARD", 12, "start", bold=True, fill="#1565c0")
s.pl([(P(xh, 0)[0], oy - 60), (P(xh, 0)[0], oy - 5)], "#e65100", 2.5, arrow=True)
s.text(P(xh, 0)[0] + 8, oy - 45, "HUILE aspirée (réservoir plus bas que la buse)", 12, "start", bold=True, fill="#e65100")
# cotes (texte)
s.lines(ox, oy + 20 * k + 30, [
    "1  Arrière : taraudage M5 (avant-trou Ø 4,2, prof. 7) → raccord instantané M5 / tube PU Ø 4 (air).",
    "2  Passage d'air Ø 2,5 de X = 7 à X = 22, fond conique 118° (pointe de foret).",
    "3  Col du venturi Ø 0,8, long. 3 (X = 22 à 25), foret HSS-Co Ø 0,8 à la perceuse sensitive ou à la CNC, pas à pas.",
    "4  Diffuseur Ø 2,5 percé depuis l'avant jusqu'au col (pointe 118°). Sortie taraudée M6 (avant-trou Ø 5, prof. 7) :",
    "   raccord M6 → tube cuivre ou inox Ø 4 de 40–80 mm, plié vers la fraise (garder court).",
    "5  Flanc +Y à X = 23,5 : M5 (avant-trou 4,2, prof. 6) → raccord instantané M5 / tube PU Ø 4 (huile),",
    "   puis Ø 0,6 jusqu'au milieu du col. C'est là que la dépression du venturi aspire l'huile.",
    "6  Dessous : 2 × M4 prof. 6 à X = 8 et X = 30 (fixation sur le bras, lumière 4,5).",
    "Ébavurer le col et le trou Ø 0,6 (pas de bavure dans le jet). Souffler, puis tester à l'eau avant l'huile.",
], 12, lh=19, fill="#222")
# circuit d'air
y = 640
s.text(60, y, "Circuit d'air (compresseur unique sous la base)", 15, bold=True)
blocks = [("Compresseur", "silencieux 24 L", "8 bar, pressostat"), ("Té + coupleur", "soufflette", "≈ 6 bar"),
          ("AFR2000", "filtre + détendeur", "réglé 1,5–2,5 bar"), ("Y1 électrovanne", "2/2 NF 24 V", "M8 / M9"),
          ("Chaînes Y puis X", "tube PU 6 × 4", "puis Ø 4"), ("Buse venturi", "sur la plaque", "de broche")]
bx = 40
for i, (a, b, c) in enumerate(blocks):
    x = bx + i * 188
    s.rect(x, y + 20, 160, 74, fill="#e3f2fd" if i != 1 else "#f1f8e9", stroke="#1565c0" if i != 1 else "#558b2f", sw=1.6)
    s.lines(x + 80, y + 44, [a, b, c], 12, anchor="middle", lh=16)
    if i < len(blocks) - 1:
        s.pl([(x + 160, y + 57), (x + 186, y + 57)], "#1565c0", 2, arrow=True)
s.rect(bx + 5 * 188 - 30, y + 130, 190, 60, fill="#fff8e1", stroke="#e65100", sw=1.6)
s.lines(bx + 5 * 188 + 65, y + 152, ["Réservoir 100 ml", "plaque Z, sous la buse"], 12, anchor="middle", lh=16)
s.pl([(bx + 5 * 188 + 80, y + 130), (bx + 5 * 188 + 80, y + 96)], "#e65100", 2, arrow=True)
s.text(bx + 5 * 188 - 40, y + 118, "régleur de débit Ø 4", 11, "end", fill="#e65100")
s.lines(60, y + 230, [
    "Débit d'air de la buse (col Ø 0,8) : ≈ 10–18 L/min à 1,5–2,5 bar. Huile : quelques ml/h, réglée par le régleur sur le tube d'huile.",
    "Électrovanne fermée (M9, pause, AU) : plus d'air, plus de dépression, l'huile ne coule plus (réservoir plus bas que la buse).",
    "La soufflette se branche AVANT le détendeur, à pleine pression. Le compresseur reste sur une prise murale, pas sur l'armoire.",
], 12, lh=19, fill="#222")
s.save(os.path.join(OUT, "plan_buse_venturi.svg"))
print("ok")
