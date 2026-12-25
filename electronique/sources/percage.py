"""Plan de perçage du coffret : plaque passe-câbles, flancs, toit.

Usage : python3 electronique/sources/percage.py electronique/plan_percage_coffret.svg
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

RD, BL, GY, OR, PU, DK = "#c62828", "#1565c0", "#2e7d32", "#ef6c00", "#6a1b9a", "#333"

# Plaque passe-câbles, vue de l'intérieur : x depuis le bord gauche, y depuis le bord du fond (mm)
# (repère, x, y, Ø perçage, Ø écrou, couleur, percer maintenant ?)
# Symétrique : 9 colonnes tous les 45 mm autour du milieu (222,5), rangées à 40 et 90 (40 mm de marge devant et derrière).
COL = [222.5 + 45 * n for n in range(-4, 5)]
FOND = (
    [("W2", COL[0], 40, 20.5, 26, PU, True)]
    + [("36 " + t, COL[1 + i], 40, 16.2, 22, OR, True) for i, t in enumerate(("X", "Y1", "Y2", "Z"))]
    + [("S " + t, COL[5 + i], 40, 16.2, 22, BL, True) for i, t in enumerate(("X", "Y1", "Y2", "Z"))]
    + [("PE", 65, 65, 6.5, 12, GY, True), ("bouché", COL[0], 90, 16.2, 25, "#777", True), ("X0", COL[1], 90, 16.2, 22, RD, True),
       ("W5", COL[2], 90, 20.5, 26, DK, True), ("B7", COL[3], 90, 16.2, 22, RD, True), ("RES", COL[4], 90, 16.2, 22, "#777", True)]
    + [("B%d" % (i + 1), COL[5 + i], 90, 16.2, 22, GY, True) for i in range(4)]
)


def dessin(sortie):
    s = S(1900, 1540)

    def cote(x1, y1, x2, y2, t, cx=0):
        s.pl([(x1, y1), (x2, y2)], "#555", 1)
        if y1 == y2:
            for x in (x1, x2): s.pl([(x, y1 - 5), (x, y1 + 5)], "#555", 1)
            s.text((x1 + x2) / 2 + cx, y1 - 5, t, 12, anchor="middle")
        else:
            for y in (y1, y2): s.pl([(x1 - 5, y), (x1 + 5, y)], "#555", 1)
            s.text(x1 - 6, (y1 + y2) / 2, t, 12, anchor="middle", rot=-90)

    s.text(30, 40, "Plan de perçage du coffret CNC", 24, bold=True)
    s.text(30, 64, "Rév. K du 25 déc. 2026 (Q0 à GAUCHE SOUS LE VENTILATEUR, 230 V par le DESSOUS, remplace les rév. A à J) · coffret Schneider S3D 700 × 500 × 250 · cotes en mm · d'accord avec le schéma rév. N et l'implantation rév. N · avant de percer : pièce en main, monter à blanc", 13, fill="#555")

    # ---------------------------------------------------------------- plaque passe-câbles
    X, Y, k = 110, 190, 2.2
    s.text(30, 110, "1. Plaque passe-câbles (dessous) : plaque sortie, face INTÉRIEURE vers toi, bord du fond en haut", 17, bold=True)
    s.text(30, 130, "Plaque 445 × 130 : confirmée par jéjé le 25 déc. Tracer le MILIEU (222,5), puis un trou tous les 45 mm de chaque côté. Chiffres noirs : mm depuis le bord gauche.", 12, fill=GY)
    s.rect(X, Y, 445 * k, 130 * k, fill="#f5f5f5", stroke=DK, sw=2, rx=3)
    s.text(X + 228 * k, Y + 14, "bord côté FOND (plaque de montage)", 11, anchor="start", fill="#777")
    s.text(X + 252 * k, Y + 130 * k - 6, "bord côté PORTE", 11, anchor="middle", fill="#777")
    s.text(X + 4, Y + 130 * k - 6, "GAUCHE du coffret", 11, fill="#777"); s.text(X + 445 * k - 4, Y + 130 * k - 6, "DROITE", 11, anchor="end", fill="#777")
    for y in (40, 90): s.pl([(X, Y + y * k), (X + 445 * k, Y + y * k)], "#bbb", 1, dash="12,4,3,4")
    for nom, x, y, d, ec, c, oui in FOND:
        a, b = X + x * k, Y + y * k
        s.circle(a, b, ec / 2 * k, fill="#fff", stroke="#90a4ae", sw=1, dash="3,3")
        s.circle(a, b, d / 2 * k, fill="#fff", stroke=c, sw=2.2, dash=None if oui else "5,4")
        s.pl([(a - 5, b), (a + 5, b)], c, 1); s.pl([(a, b - 5), (a, b + 5)], c, 1)
        s.text(a, b - ec / 2 * k - 5, nom, 13, anchor="middle", bold=True, fill=c)
        s.text(a, b + ec / 2 * k + 14, ("%g" % x).replace(".", ","), 12, anchor="middle", bold=True)
    s.text(X, Y - 8, "x = 0", 12, anchor="middle")
    cote(X - 22, Y, X - 22, Y + 40 * k, "40"); cote(X - 48, Y, X - 48, Y + 90 * k, "90")
    xm = X + 222.5 * k; s.pl([(xm, Y - 4), (xm, Y + 130 * k)], "#bbb", 1, dash="12,4,3,4"); s.text(xm, Y - 9, "milieu 222,5", 12, anchor="middle", bold=True)
    cote(X, Y + 130 * k + 20, X + 445 * k, Y + 130 * k + 20, "445")
    y0 = Y + 130 * k + 46
    for j, h in zip((0, 130, 420, 500, 600), ("Repère", "x (mm, depuis la gauche)", "y", "Ø trou", "Pour")): s.text(110 + j, y0, h, 12, bold=True)
    lignes = [("W2", "42,5", "40", "20,5", "Câble de la broche : presse-étoupe CEM M20 laiton, peinture grattée sous l'écrou", PU),
              ("36 X, Y1, Y2, Z", "87,5 · 132,5 · 177,5 · 222,5", "40", "16,2", "36 V des moteurs (4 × M16)", OR),
              ("S X, Y1, Y2, Z", "267,5 · 312,5 · 357,5 · 402,5", "40", "16,2", "Signaux blindés des moteurs (4 × M16)", BL),
              ("PE", "65", "65", "6,5", "Boulon M6, terre de la machine (métal gratté, rondelle éventail), relié à X1:PE7. Tête à l'intérieur", GY),
              ("bouché", "42,5", "90", "16", "Percé par erreur à la place de PE : fermer avec un boulon et 2 grandes rondelles (Ø 25), ou un bouchon M16", "#777"),
              ("X0", "87,5", "90", "16,2", "Câble 230 V fixe : presse-étoupe M16 (serre 5 à 10). Lire la gaine : 3G1 au minimum", RD),
              ("W5", "132,5", "90", "20,5", "Câble du pupitre : presse-étoupe M20 en plastique", DK),
              ("B7", "177,5", "90", "16,2", "Palpeur (1 × M16)", RD),
              ("RES", "222,5", "90", "16,2", "Réserve pour un câble futur : M16 bouché par une tige pleine", "#777"),
              ("B1 à B4", "267,5 · 312,5 · 357,5 · 402,5", "90", "16,2", "Capteurs X, Y1, Y2, Z (4 × M16)", GY)]
    for i, (r_, x_, y_, d_, t_, c_) in enumerate(lignes):
        for j, v in zip((0, 130, 420, 500, 600), (r_, x_, y_, "Ø " + d_, t_)):
            s.text(110 + j, y0 + 20 + 18 * i, v, 12, bold=(j == 0), fill=c_ if j == 0 else "#222")
    s.lines(110, y0 + 20 + 18 * 11 - 4, [
        "M16 : les 15 achetés sont utilisés, réserve comprise. M20 en plastique : 2 sur 4 (pupitre, un à chaque bout).",
        "19 trous : 16 × Ø 16,2 (dont 1 à boucher) + 2 × Ø 20,5 + 1 × Ø 6,5. Plaque percée par jéjé le 25 déc. Un trou percé et pas utilisé doit être bouché.",
        "Serrage : mesurer le câble du capteur. Plus fin que la plage du presse-étoupe : une épaisseur de gaine thermo."], 12, lh=17)

    # ---------------------------------------------------------------- flancs
    f, H0 = 0.95, 840
    def flanc(x0, titre, avant_gauche):
        s.text(x0, H0 - 38, titre, 16, bold=True)
        s.rect(x0, H0, 250 * f, 700 * f, fill="#f5f5f5", stroke=DK, sw=2, rx=2)
        g, d = ("avant (porte)", "fond") if avant_gauche else ("fond", "avant (porte)")
        s.text(x0 + 3, H0 - 7, "← " + g, 11, fill="#555"); s.text(x0 + 250 * f - 3, H0 - 7, d + " →", 11, anchor="end", fill="#555")
        return lambda d_, y: (x0 + (250 - d_ if avant_gauche else d_) * f, H0 + y * f)

    F = flanc(110, "2. Flanc DROIT, vu de l'extérieur", True)
    def rep(y, l1, l2, larg):
        a, b = F(150, y)
        s.pl([(a + larg, b), (110 + 250 * f + 14, b)], "#aaa", 1, dash="3,3")
        s.text(110 + 250 * f + 20, b - 2, l1, 13, bold=True); s.text(110 + 250 * f + 20, b + 14, l2, 12, fill="#444")
        s.text(100, b + 4, "y %d" % y, 12, anchor="end", bold=True)
        s.pl([(104, b), (a - larg, b)], "#aaa", 1, dash="3,3")
    a, b = F(150, 90); s.rect(a - 34 * f, b - 34 * f, 68 * f, 68 * f, sw=2, rx=0); rep(90, "E2 grille GV 80", "carré 68 × 68", 34 * f)
    a, b = F(150, 580); s.circle(a, b, 12 * f, stroke="#999", sw=2, dash="5,4"); rep(580, "Réserve : NE PAS PERCER", "place d'une traversée USB (Ø 24), seulement si le Wi-Fi décroche", 12 * f)
    a, b = F(150, 345); s.text(a - 4, b - 8, "rien d'autre ici :", 12, anchor="middle", fill="#777"); s.text(a - 4, b + 9, "Q0 à gauche, 230 V dessous", 12, anchor="middle", fill="#777")
    xb = F(150, 0)[0]; s.pl([(xb, H0 + 700 * f), (xb, H0 + 6)], "#ccc", 1, dash="10,4,2,4")
    cote(xb, H0 + 700 * f - 14, 110 + 250 * f, H0 + 700 * f - 14, "150")

    G = flanc(860, "3. Flanc GAUCHE, vu de l'extérieur", False)
    a, b = G(150, 450); s.rect(a - 34 * f, b - 34 * f, 68 * f, 68 * f, sw=2, rx=0)
    s.pl([(a, H0 + 700 * f), (a, H0 + 6)], "#ccc", 1, dash="10,4,2,4")
    cote(860, H0 + 700 * f - 14, a, H0 + 700 * f - 14, "150")
    s.text(850, b + 4, "y 450", 12, anchor="end", bold=True)
    s.text(860 + 250 * f + 20, b - 2, "E1 ventilateur LV 80", 13, bold=True); s.text(860 + 250 * f + 20, b + 14, "carré 68 × 68", 12, fill="#444")
    a, b = G(150, 545); s.circle(a, b, 5 * f, sw=2)
    for u in (-24, 24):
        for v in (-24, 24): s.circle(a + u * f, b + v * f, 2.1 * f, sw=1.5)
    s.rect(a - 32.5 * f, b - 32.5 * f, 65 * f, 65 * f, fill="none", stroke="#90a4ae", sw=1, rx=0, dash="3,3")
    s.text(850, b + 4, "y 545", 12, anchor="end", bold=True)
    s.lines(860 + 250 * f + 20, b - 18, ["Ø 10 au centre + 4 × Ø 4,2", "sur un carré de 48", "Pointillé : façade 65 × 65"], 12, lh=15)
    s.text(860 + 250 * f + 20, b - 34, "Q0 interrupteur général", 13, bold=True)

    TX, TY, t = 1360, 840, 0.95
    s.text(TX, TY - 38, "4. Toit, vu de dessus", 16, bold=True)
    s.text(TX + 3, TY - 7, "fond (côté mur) en haut", 11, fill="#555")
    s.rect(TX, TY, 500 * t, 250 * t, fill="#f5f5f5", stroke=DK, sw=2, rx=2)
    a, b = TX + 300 * t, TY + 150 * t
    s.circle(a, b, 5, fill="#fff", stroke=PU, sw=2.5); s.text(a + 12, b - 4, "antenne SMA, Ø 6,5", 13, bold=True, fill=PU)
    cote(TX, b + 40, a, b + 40, "300 depuis la gauche"); cote(a - 30, TY, a - 30, b, "150")
    s.lines(TX, TY + 250 * t + 26, [
        "Antenne OBLIGATOIRE : l'acier bloque le Wi-Fi. Percer avec",
        "le câble IPEX → SMA en main, il faut",
        "≈ 40 cm entre la PiBot et le toit. Trop court : percer le flanc",
        "droit à la place, à la hauteur de la PiBot (y ≈ 330).",
        "", "Ordre de travail",
        "1. Sortir la plaque de montage et la plaque passe-câbles.",
        "2. Coller du ruban, tracer, contrôler chaque pièce sur son tracé.",
        "3. Pointer, percer Ø 3, puis foret étagé. Lunettes et gants.",
        "4. Ébavurer, aspirer TOUS les copeaux, retoucher les chants au zinc.",
        "5. Gratter la peinture autour du boulon PE et sous le M20 CEM.",
        "", "Hauteurs y : depuis le haut du coffret. 150 : depuis la paroi du fond.",
        "Les trous de la plaque de montage (rails, goulottes) sont dans",
        "implantation_armoire_CNC. Trous du variateur : le mesurer d'abord."], 13, lh=19)
    s.save(sortie)


if __name__ == "__main__":
    dessin(sys.argv[1])
