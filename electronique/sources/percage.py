"""Plan de perçage du coffret : plaque passe-câbles, flancs, toit.

Usage : python3 electronique/sources/percage.py electronique/plan_percage_coffret.svg
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

RD, BL, GY, OR, PU, DK = "#c62828", "#1565c0", "#2e7d32", "#ef6c00", "#6a1b9a", "#333"

# Plaque passe-câbles, vue de l'intérieur : x depuis le bord gauche, y depuis le bord du fond (mm)
# (repère, x, y, Ø perçage, Ø flasque, couleur, texte)
FOND = [
    ("J4", 65, 65, 20.5, 0, PU, "Broche : presse-étoupe CEM M20 ou centre de la prise Harting (choix en attente)"),
    ("W5", 140, 65, 20.5, 27, DK, "Presse-étoupe M20 du câble du pupitre"),
    ("PE", 170, 105, 6.5, 12, GY, "Boulon M6, terre de la machine (métal gratté autour)"),
    ("J3b", 195, 65, 21, 29, OR, "NE PAS PERCER, sauf si l'alimentation est une XDR-480E (2e prise 36 V)"),
    ("J3", 245, 65, 21, 29, OR, "Prise 36 V des moteurs, 2 pôles (Weipu SP2112/S2)"),
    ("J1", 330, 65, 21, 29, RD, "Prise capteurs + palpeur, 9 pôles (Weipu SP2112/S9)"),
    ("J2", 390, 65, 21, 29, BL, "Prise signaux des moteurs, 12 pôles (Weipu SP2112/S12)"),
]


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
    s.text(30, 64, "Rév. A du 22 déc. 2026 · coffret Schneider S3D 700 × 500 × 250 · cotes en mm · d'accord avec le schéma rév. J et l'implantation rév. F · avant de percer : pièce en main, monter à blanc", 13, fill="#555")

    # ---------------------------------------------------------------- plaque passe-câbles
    X, Y, k = 110, 190, 2.2
    s.text(30, 110, "1. Plaque passe-câbles (dessous) : plaque sortie, face INTÉRIEURE vers toi, bord du fond en haut", 17, bold=True)
    s.text(30, 130, "Plaque ≈ 445 × 130 : cote catalogue, à MESURER. Si elle est différente, garder les cotes depuis la gauche et centrer en hauteur.", 12, fill=RD)
    s.rect(X, Y, 445 * k, 130 * k, fill="#f5f5f5", stroke=DK, sw=2, rx=3)
    s.text(X + 222 * k, Y + 14, "bord côté FOND (plaque de montage)", 11, anchor="middle", fill="#777")
    s.text(X + 222 * k, Y + 130 * k - 8, "bord côté PORTE", 11, anchor="middle", fill="#777")
    s.text(X + 4, Y + 130 * k - 8, "GAUCHE du coffret", 11, fill="#777"); s.text(X + 445 * k - 4, Y + 130 * k - 8, "DROITE", 11, anchor="end", fill="#777")
    s.pl([(X, Y + 65 * k), (X + 445 * k, Y + 65 * k)], "#bbb", 1, dash="12,4,3,4")
    for i, (nom, x, y, d, fl, c, _) in enumerate(FOND):
        a, b = X + x * k, Y + y * k
        opt = "5,4" if nom == "J3b" else None
        if nom == "J4":
            s.rect(a - 40 * k, b - 21.5 * k, 80 * k, 43 * k, fill="none", stroke=PU, sw=1.2, dash="6,4")
            s.rect(a - 24 * k, b - 17.5 * k, 48 * k, 35 * k, fill="none", stroke=PU, sw=1.2, dash="3,3", rx=1)
            for u in (-35, 35):
                for v in (-16, 16): s.circle(a + u * k, b + v * k, 2.2 * k, fill="none", stroke=PU, sw=1.2, dash="3,2")
        if fl: s.circle(a, b, fl / 2 * k, fill="#fff", stroke="#90a4ae", sw=1, dash="3,3")
        s.circle(a, b, d / 2 * k, fill="#fff", stroke=c, sw=2.2, dash=opt)
        s.pl([(a - 6, b), (a + 6, b)], c, 1); s.pl([(a, b - 6), (a, b + 6)], c, 1)
        ty = b - (max(fl, d) / 2 * k) - 6
        s.text(a, (b - 21.5 * k - 6) if nom == "J4" else ty, nom, 14, anchor="middle", bold=True, fill=c)
        lv = Y - 10 - 16 * (0 if nom != "PE" else 1)
        s.pl([(a, Y), (a, Y - 8)], "#555", 1)
        s.text(a, Y - 12, str(x), 12, anchor="middle", bold=True)
    s.text(X - 8, Y - 12, "x →", 12, anchor="end"); s.text(X, Y - 12, "0", 12, anchor="middle")
    cote(X - 22, Y, X - 22, Y + 65 * k, "65")
    cote(X + 170 * k + 26, Y, X + 170 * k + 26, Y + 105 * k, "105")
    cote(X, Y + 130 * k + 20, X + 445 * k, Y + 130 * k + 20, "≈ 445")
    y0 = Y + 130 * k + 50
    for j, h in zip((0, 60, 120, 180, 250), ("Repère", "x", "y", "Ø trou", "Pour")): s.text(110 + j, y0, h, 12, bold=True)
    for i, (nom, x, y, d, fl, c, t) in enumerate(FOND):
        yy = y0 + 20 + 18 * i
        trou = "Ø %s" % str(d).replace(".", ",") + (" *" if fl == 29 else "")
        for j, v in zip((0, 60, 120, 180, 250), (nom, str(x), str(y), trou, t)):
            s.text(110 + j, yy, v, 12, bold=(j == 0), fill=c if j == 0 else "#222")
    s.lines(110, y0 + 20 + 18 * 7 + 10, [
        "* Prises Weipu SP21 : trou Ø 21 avec un MÉPLAT (19,8 mm du plat au bord opposé), qui empêche la prise de tourner. Percer Ø 19,5 à 20 au foret étagé,",
        "  puis finir à la lime ronde jusqu'à Ø 21 en laissant le plat. Tôle de 3 mm au plus. Écrou par l'intérieur, flasque Ø 29 à l'extérieur.",
        "J4 en pointillés = seulement si la prise Harting Han 6B est choisie : découpe 48 × 35 + 4 × Ø 4,4 à 70 × 32. Le trou M20 du centre disparaît dans la découpe,",
        "  donc on peut percer M20 maintenant et agrandir plus tard. Le levier dépasse de 22 mm d'un côté."], 12, lh=17)

    # vignette SP21
    a, b, q = 1330, 330, 7
    s.text(a - 90, b - 120, "Trou SP21 (agrandi)", 14, bold=True)
    import math
    r = 10.5 * q; plat = (19.8 - 10.5) * q; dx = math.sqrt(r * r - plat * plat)
    s.add(f'<path d="M {a - dx:.1f} {b - plat:.1f} L {a + dx:.1f} {b - plat:.1f} A {r:.1f} {r:.1f} 0 1 1 {a - dx:.1f} {b - plat:.1f} Z" fill="#fff" stroke="{BL}" stroke-width="2.5"/>')
    cote(a - r, b + r + 28, a + r, b + r + 28, "Ø 21"); cote(a + r + 40, b - plat, a + r + 40, b + r, "19,8")
    s.text(a, b - plat - 8, "méplat", 12, anchor="middle", fill=BL)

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
    a, b = F(150, 210); s.circle(a, b, 5 * f, sw=2)
    for u in (-24, 24):
        for v in (-24, 24): s.circle(a + u * f, b + v * f, 2.1 * f, sw=1.5)
    rep(210, "Q0 interrupteur général", "Ø 10 au centre + 4 × Ø 4,2 sur un carré de 48", 30 * f)
    a, b = F(150, 465); s.rect(a - 13.75 * f, b - 9.95 * f, 27.5 * f, 19.9 * f, sw=2, rx=1); rep(465, "X0 embase C14", "27,5 de large × 19,9 de haut, coins R1, à la lime, juste", 14 * f)
    a, b = F(150, 580); s.circle(a, b, 12 * f, sw=2); rep(580, "X4 RJ45 Neutrik", "Ø 24 + 2 trous M3 en diagonale : pointer avec la pièce", 12 * f)
    a, b = F(150, 345); s.text(a - 4, b, "aucun bouton ici : pupitre", 11, anchor="middle", fill="#777", italic=True)
    xb = F(150, 0)[0]; s.pl([(xb, H0 + 700 * f), (xb, H0 + 6)], "#ccc", 1, dash="10,4,2,4")
    cote(xb, H0 + 700 * f - 14, 110 + 250 * f, H0 + 700 * f - 14, "150")

    G = flanc(860, "3. Flanc GAUCHE, vu de l'extérieur", False)
    a, b = G(150, 450); s.rect(a - 34 * f, b - 34 * f, 68 * f, 68 * f, sw=2, rx=0)
    s.pl([(a, H0 + 700 * f), (a, H0 + 6)], "#ccc", 1, dash="10,4,2,4")
    cote(860, H0 + 700 * f - 14, a, H0 + 700 * f - 14, "150")
    s.text(850, b + 4, "y 450", 12, anchor="end", bold=True)
    s.text(860 + 250 * f + 20, b - 2, "E1 ventilateur LV 80", 13, bold=True); s.text(860 + 250 * f + 20, b + 14, "carré 68 × 68, seul trou de ce flanc", 12, fill="#444")

    TX, TY, t = 1360, 840, 0.95
    s.text(TX, TY - 38, "4. Toit, vu de dessus", 16, bold=True)
    s.text(TX + 3, TY - 7, "fond (côté mur) en haut", 11, fill="#555")
    s.rect(TX, TY, 500 * t, 250 * t, fill="#f5f5f5", stroke=DK, sw=2, rx=2)
    a, b = TX + 300 * t, TY + 150 * t
    s.circle(a, b, 5, fill="#fff", stroke=PU, sw=2.5); s.text(a + 12, b - 4, "antenne SMA, Ø 6,5", 13, bold=True, fill=PU)
    cote(TX, b + 40, a, b + 40, "300 depuis la gauche"); cote(a - 30, TY, a - 30, b, "150")
    s.lines(TX, TY + 250 * t + 26, [
        "Percer ce trou seulement avec la rallonge en main : il faut",
        "≈ 40 cm entre la PiBot et le toit. Trop courte : percer le flanc",
        "droit à la place, à la hauteur de la PiBot (y ≈ 330).",
        "", "Ordre de travail",
        "1. Sortir la plaque de montage et la plaque passe-câbles.",
        "2. Coller du ruban, tracer, contrôler chaque pièce sur son tracé.",
        "3. Pointer, percer Ø 3, puis foret étagé. Lunettes et gants.",
        "4. Ébavurer, aspirer TOUS les copeaux, retoucher les chants au zinc.",
        "5. Gratter la peinture seulement autour du boulon PE.",
        "", "Hauteurs y : depuis le haut du coffret. 150 : depuis la paroi du fond.",
        "Les trous de la plaque de montage (rails, goulottes) sont dans",
        "implantation_armoire_CNC. Trous du variateur : le mesurer d'abord."], 13, lh=19)
    s.save(sortie)


if __name__ == "__main__":
    dessin(sys.argv[1])
