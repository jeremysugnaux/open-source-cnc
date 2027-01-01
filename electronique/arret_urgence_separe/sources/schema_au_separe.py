"""Schéma simplifié : AU séparé + boîtier de commande.
Usage : python3 schema_au_separe.py DOSSIER  -> deux SVG (aujourd'hui / avec un 2e AU)."""
import sys, os
out = sys.argv[1] if len(sys.argv) > 1 else "."
RED, VIO, TEA = "#d32f2f", "#6a1b9a", "#00796b"
AX, C1, C2, BX = 250, 630, 950, 1275          # colonnes : AU, armoire gauche/droite, boîtier
W, H = 1640, 1480
MEC = 'stroke-dasharray="7 6"'

def make(f):
    o = []
    def T(x, y, s, z=22, b=0, c="#111", a="start"):
        o.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{a}">{s}</text>')
    def R(x, y, w, h, fill, s, r=14, sw=3, d=""):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{s}" stroke-width="{sw}" {d}/>')
    def L(p, c, d="", w=5):
        o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in p)}" fill="none" stroke="{c}" stroke-width="{w}" {d}/>')
    def P(x, y, c): o.append(f'<circle cx="{x}" cy="{y}" r="9" fill="#fff" stroke="{c}" stroke-width="4"/>')
    def wire(x1, x2, y, s, c):
        L([(x1+9, y), (x2-9, y)], c); x = (480 if x1 == AX else 1100); s = "fil " + s; w = len(s)*13+18
        R(x-w/2, y-20, w, 40, "#fff", c, 20, 3); T(x, y+8, s, 22, 1, c, "middle")
    def B(x, y, n, a="start"):
        w = 84+15*len(n); x0 = x if a == "start" else x-w
        R(x0, y-17, w, 34, "#1565c0", "#0d3c78", 0, 2); T(x0+w/2, y+8, f"borne {n}", 21, 1, "#fff", "middle")
    def NF(x, a, b, c):
        m = (a+b)/2; P(x, a, c); P(x, b, c)
        L([(x, a+9), (x, m-26), (x+16, m-26)], c); L([(x, b-9), (x, m+26), (x+20, m-34)], c)
    def NO(x, a, b, c):
        m = (a+b)/2; P(x, a, c); P(x, b, c)
        L([(x, a+9), (x, m-26)], c); L([(x, b-9), (x, m+26), (x-26, m-22)], c)
    def btn(x, y, w, s, c, xc):
        L([(x if xc < x else x+w, y), (xc, y)], "#555", MEC, 3); R(x, y-27, w, 54, c, c, 27); T(x+w/2, y+8, s, 23, 1, "#fff", "middle")
    def wago(y, s):
        R(C1-22, y-28, C2-C1+44, 56, "#ffe0b2", "#ef6c00", 10)
        T((C1+C2)/2, y-3, "raccord WAGO", 20, 1, "#bf4a00", "middle"); T((C1+C2)/2, y+19, s, 18, 0, "#444", "middle")

    R(0, 0, W, H, "#fff", "#fff", 0, 0)
    T(40, 52, "Plus tard : un 2e arrêt d'urgence dans le boîtier de commande" if f else
              "Arrêt d'urgence (AU) à part, boutons et sélecteur de broche", 34, 1)
    T(40, 88, "Dessiné au repos : rien d'appuyé, K1 retombé. Étiquette blanche = un fil. Carré bleu = une borne (vis).", 21, 0, "#444")
    R(40, 120, 340, 1050, "#fff8d6", "#f9a825");  T(210, 158, "BOÎTIER JAUNE : AU", 25, 1, a="middle")
    R(585, 120, 410, 1330, "#f2f5f7", "#546e7a"); T(790, 158, "ARMOIRE", 25, 1, a="middle")
    R(1205, 120, 395, 1330, "#eef3ee", "#616161"); T(1402, 158, "BOÎTIER DE COMMANDE", 25, 1, a="middle")
    T(482, 145, "câble gris", 19, 1, "#444", "middle"); T(482, 168, "5 × 0,34", 19, 1, "#444", "middle")
    T(1100, 145, "câble", 19, 1, "#444", "middle"); T(1100, 168, "18G0,5", 19, 1, "#444", "middle")

    # ------- chaîne 1 : coupe K1 (rouge)
    T(60, 200, "Contact 1 : coupe K1", 20, 1, RED)
    NF(AX, 240, 400, RED); B(AX+14, 268, "11"); B(AX+10, 428, "12"); btn(65, 320, 120, "AU", RED, AX+6)
    P(C1, 240, RED); T(C1+24, 247, "X3:2  (+24 V)", 22, 1); wire(AX, C1, 240, "brun", RED)
    wago(400, "blanc avec fil 1"); P(C1, 400, RED); P(C2, 400, RED)
    wire(AX, C1, 400, "blanc", RED)
    if f:
        L([(C2+9, 400), (1165, 400), (1165, 215), (BX-9, 215)], RED)
        R(1052, 380, 84, 40, "#fff", RED, 20, 3); T(1094, 408, "fil 1", 22, 1, RED, "middle")
        NF(BX, 215, 335, RED); B(BX+18, 205, "11"); B(BX+18, 338, "12"); btn(1400, 275, 170, "AU n° 2", RED, BX+6)
        L([(BX, 344), (BX, 411)], RED)
    else:
        L([(C2+9, 400), (1165, 400), (1165, 420), (BX-9, 420)], RED)
        R(1052, 380, 84, 40, "#fff", RED, 20, 3); T(1094, 408, "fil 1", 22, 1, RED, "middle")
        R(1222, 205, 362, 150, "none", "#b8860b", 10, 3, 'stroke-dasharray="9 7"')
        for k, s in enumerate(["Place du 2e AU, plus tard :", "il se mettra entre le fil 1", "et le bouton rouge"]):
            T(1403, 250+32*k, s, 21, k == 0, "#7a5900", "middle")
    NF(BX, 420, 530, RED); B(BX+18, 412, "1"); B(BX+18, 535, "2"); btn(1400, 475, 170, "ROUGE", RED, BX+6)
    L([(BX, 539), (BX, 591)], RED)
    NO(BX, 600, 720, RED); B(BX+18, 600, "3"); T(BX+128, 607, "(2 fils ici)", 20, 0, "#444"); B(BX+18, 720, "4")
    btn(1400, 660, 170, "VERT", "#2e7d32", BX-12)
    R(650, 480, 325, 272, "#fff", "#37474f", 10); T(668, 515, "Contacteur K1", 22, 1)
    wire(C2, BX, 600, "2", RED); wire(C2, BX, 720, "3", RED)
    P(C2, 600, RED); P(C2, 720, RED); B(C2-18, 600, "13", "end"); B(C2-18, 720, "14", "end")
    T(668, 655, "Pont 14 → A1 (bobine) :", 18, 0, "#444"); T(668, 678, "déjà fait, à laisser", 18, 0, "#444")

    # ------- chaîne 2 : prévient la PiBot (violet)
    T(60, 770, "Contact 2 : avertit la PiBot", 19, 1, VIO)
    NF(AX, 820, 1080, VIO); B(AX+14, 848, "22"); B(AX+10, 1108, "21"); btn(65, 950, 120, "AU", RED, AX+6)
    T(125, 1005, "(même bouton)", 18, 0, "#444", "middle")
    if f:
        wago(820, "jaune avec fil 4"); P(C1, 820, VIO); P(C2, 820, VIO)
        wire(AX, C1, 820, "jaune", VIO); wire(C2, BX, 820, "4", VIO); wire(C2, BX, 940, "5", VIO)
        NF(BX, 820, 940, VIO); B(BX+18, 815, "22"); B(BX+18, 945, "21"); btn(1400, 880, 170, "AU n° 2", RED, BX+6)
        R(608, 872, 365, 112, "#fff", "#37474f", 10); T(790, 903, "K1 (suite)", 20, 1, a="middle")
        P(C1, 940, VIO); P(C2, 940, VIO); B(C2+10, 968, "23", "end"); B(C1+16, 968, "24")
        L([(C1+9, 940), (765, 940)], VIO); L([(C2-9, 940), (815, 940), (768, 914)], VIO)
    else:
        R(608, 772, 365, 196, "#fff", "#37474f", 10)
        NO(C1+12, 820, 920, VIO)
        B(C1+30, 820, "23"); B(C1+30, 920, "24"); T(800, 862, "K1 (suite)", 20, 1); T(800, 889, "bloc 022.33", 18, 0, "#444")
        L([(AX+9, 820), (C1+3, 820)], VIO); R(412, 800, 136, 40, "#fff", VIO, 20, 3); T(480, 828, "fil jaune", 22, 1, VIO, "middle")
    R(600, 990, 178, 158, "#ede7f6", VIO, 10)
    L([(C1, 949), (C1, 1011)] if f else [(C1+12, 929), (C1+12, 1000), (C1, 1000), (C1, 1011)], VIO)
    P(C1, 1020, VIO); P(C1, 1080, VIO); T(C1+20, 1027, "GND", 20); T(C1+20, 1087, "signal", 20); T(689, 1130, "PiBot GPIO 36", 20, 1, a="middle")
    wire(AX, C1, 1080, "gris", VIO)

    # ------- sélecteur de broche S3
    R(800, 990, 180, 190, "#e0f2f1", TEA, 10)
    P(C2, 1020, TEA); P(C2, 1120, TEA); T(C2-20, 1027, "signal", 20, a="end"); T(C2-20, 1127, "GND", 20, a="end"); T(890, 1165, "PiBot GPIO 48", 20, 1, a="middle")
    wire(C2, BX, 1020, "6", TEA); wire(C2, BX, 1120, "7", TEA)
    NO(BX, 1020, 1080+40, TEA)
    B(BX+18, 1020, "3"); B(BX+18, 1120, "4")
    btn(1385, 1075, 200, "BROCHE S3", "#37474f", BX-12)
    T(1410, 1027, "contact 1", 19, 0, "#444")
    T(1232, 1180, "USINAGE : fermé · OUTIL : ouvert", 18, 1, "#444")
    G = "#8a8a8a"; D = 'stroke-dasharray="12 7"'
    T(1232, 1222, "contact 2 : avec le variateur, plus tard", 18, 0, "#555")
    R(620, 1210, 360, 190, "none", G, 10, 3, D)
    for y, n, s, t in ((1255, "8", "marche broche", "3"), (1355, "9", "variateur U1 : X4", "4")):
        L([(C2+9, y), (BX-9, y)], G, D); R(1060, y-20, 80, 40, "#fff", G, 20, 3); T(1100, y+8, "fil "+n, 22, 1, "#555", "middle")
        P(C2, y, G); T(C2-20, y+7, s, 20, 0, "#555", "end"); B(BX+18, y, t)
    NO(BX, 1255, 1355, G); T(790, 1312, "plus tard", 20, 1, "#555", "middle")
    for k, t in enumerate(NOTES): T(50, 1210+25*k, t, 19, 0, "#333")
    return o

NOTES = ["Fil vert du câble gris :", "libre, bout isolé.", "", "Bornes : numéro gravé sur le bouton,", "seul le dernier chiffre compte.", "1-2 = fermé au repos,", "3-4 = ouvert au repos.", "", "3e contact des prises PiBot", "(24 V) : vide."]

def save(name, o):
    with open(os.path.join(out, name), "w") as h:
        h.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">' + "\n".join(o) + "</svg>")

if __name__ == "__main__":
    save("schema_au_separe.svg", make(False)); save("schema_au_separe_avec_2e_AU.svg", make(True))
