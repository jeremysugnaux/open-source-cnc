# Générateur des plans du plateau de table et du capot (alu 30x30 + polycarbonate)
# pour la CNC Teys Cocset. Toutes les cotes en mm.
#   python3 plateau_capot.py  -> ../plan_plateau.svg et ../plan_capot.svg
# Repère : origine au coin AVANT GAUCHE du plateau (vu de dessus, opérateur en bas),
# X vers la droite (axe X machine, le long du portique), Y vers l'arrière (axe Y machine).
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import S

# ---------------- paramètres ----------------
PX, PY = 1200, 1350      # plateau : largeur (X) x profondeur (Y)
TP     = 36              # épaisseur : 2 x MDF 18 collés
HC     = 650             # hauteur du capot au-dessus du plateau
PR     = 30              # profilé du capot 30x30
TPC    = 4               # épaisseur des panneaux (PC 4 mm)
GAP    = 4               # jeu entre les deux portes
# Emprise machine (manuel fig. 2, mesurée à l'échelle sur le plan : À CONTRÔLER sur la machine montée)
ENV_X  = 942.5           # portique + chaîne principale (côté gauche)
BASE_X, BASE_Y = 700, 918
CHAIN_SIDE = 160         # base -> bord extérieur de la chaîne principale (côté gauche)
MOT_Y  = 140             # dépassement des moteurs Y + connecteurs (arrière)   (hypothèse)
LOOP_Y = 140             # dépassement de la boucle de la chaîne principale (avant) (hypothèse)
ENV_Y  = LOOP_Y + BASE_Y + MOT_Y

ex0 = round((PX - ENV_X) / 2)            # emprise centrée en X
ey0 = round((PY - ENV_Y) / 2)            # et en Y
bx0, by0 = ex0 + CHAIN_SIDE, ey0 + LOOP_Y
bx1, by1 = bx0 + BASE_X, by0 + BASE_Y
# traverses 40x40 de la machine, mesurées depuis l'extrémité moteurs (≈ manuel fig. 2)
CROSS = (20, 318, 596, 898)
# fixations machine : équerres sur la face INTÉRIEURE basse des profilés latéraux, entre les traverses
FIX_FROM_MOT = (170, 457, 747)
FIX_M = [(x, by1 - d) for x in (bx0 + 100, bx1 - 100) for d in FIX_FROM_MOT]
# fixations du capot (cornières 30 posées sur le plateau, côté intérieur)
FIX_C = [(45, 200), (45, PY - 200), (PX - 45, 200), (PX - 45, PY - 200),
         (300, 45), (PX - 300, 45), (300, PY - 45), (PX - 300, PY - 45)]
# passe-câbles Ø80 (arrière gauche / arrière droit, entre le capot et l'emprise machine)
GR_D = 80
GR = [((PR + ex0) / 2, PY - 120), (PX - (PR + ex0) / 2, PY - 120)]
HOSE_D = 110             # trou de toit pour le tuyau d'aspiration
HOSE = (PX / 2, PY / 2 + 130)
AIR_D = 100              # entrée d'air (grille) dans le panneau arrière, en bas à droite

# ---------------- capot : liste de coupe ----------------
# Deux variantes : rév. A en 30×30 rainure 8 (PR=30) et rév. B en 20×20 rainure 6 (PR=20).
SERIE = {30: dict(nom="30×30 B rainure 8", vis="M6", ecrou="M6 rainure 8 B", corn="cornières 30", trou="8", rev="Rév. A – 8 déc. 2026"),
         20: dict(nom="20×20 B rainure 6", vis="M5", ecrou="M5 rainure 6 B", corn="cornières 20", trou="8", rev="Rév. B (20×20 + PMMA) – 9 déc. 2026")}
def set_serie(pr):
    global PR
    PR = pr
    _lists()
def _lists():
    global POST, SIDE, DOOR_W, DOOR_H, cut, panels
    POST = HC - 2 * PR
    SIDE = PY - 2 * PR
    DOOR_W = (PX - GAP) / 2
    DOOR_H = HC - 5
    cut = [  # rep, longueur, qté, rôle
        ("K1", PX, 4, "longerons avant/arrière, cadre bas et cadre haut"),
        ("K2", SIDE, 4, "côtés, cadre bas et cadre haut (entre K1)"),
        ("K3", POST, 6, "montants (4 d'angle + 2 au milieu des côtés)"),
        ("K4", PX - 2 * PR, 1, "barre de toit au milieu (porte le joint des 2 toits)"),
        ("P1", DOOR_H, 4, "portes : montants"),
        ("P2", DOOR_W - 2 * PR, 4, "portes : traverses (entre P1)"),
    ]
    panels = [  # rep, l, h, qté, matière conseillée
        ("V1", DOOR_W, DOOR_H, 2, "porte (PC 4 massif conseillé)" if PR == 20 else "porte (PC 4 massif clair)"),
        ("V2", PY, HC, 2, "côté gauche / droit"),
        ("V3", PX, HC, 1, "arrière (trou Ø100 grille d'air)"),
        ("V4", PX, PY / 2, 2, "toit avant / arrière (trou Ø110 tuyau dans l'arrière)"),
    ]

_lists()

AL = "#9aa6b2"; AL2 = "#c9d0d8"; MDF = "#e3c38e"; BLUE = "#2c6fbb"; RED = "#c0392b"; GRN = "#1e8449"; PC = "#cfe8f7"

def helpers(s):
    def dim_h(x1, x2, y, txt, size=14):
        s.pl([(x1, y), (x2, y)], "#333", 1)
        for x in (x1, x2): s.pl([(x, y - 6), (x, y + 6)], "#333", 1)
        s.add(f'<text x="{(x1+x2)/2:.1f}" y="{y-5:.1f}" font-size="{size}" text-anchor="middle" fill="#222" stroke="#fff" stroke-width="4" paint-order="stroke">{txt}</text>')
    def dim_v(x, y1, y2, txt, size=14):
        s.pl([(x, y1), (x, y2)], "#333", 1)
        for y in (y1, y2): s.pl([(x - 6, y), (x + 6, y)], "#333", 1)
        xm = x - 6
        s.add(f'<text x="{xm:.1f}" y="{(y1+y2)/2:.1f}" font-size="{size}" text-anchor="middle" fill="#222" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate(-90 {xm:.1f} {(y1+y2)/2:.1f})">{txt}</text>')
    def label(x, y, t, size=13, anchor="start", fill="#222", bold=False):
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{"bold" if bold else "normal"}" stroke="#fff" stroke-width="3" paint-order="stroke">{t}</text>')
    return dim_h, dim_v, label

def fmt(v):
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}".replace(".", ",")

# =====================================================================
# PLAN 1 : PLATEAU
# =====================================================================
def plan_plateau(path):
    s = S(2000, 1420)
    dim_h, dim_v, label = helpers(s)
    s.text(1000, 46, "CNC Teys Cocset – plateau de table 1200 × 1350 (2 × MDF 18 collés = 36 mm)", 30, "middle", True)
    s.text(1000, 80, "Cotes en mm, origine coin avant gauche, vue de dessus. Emprise machine = hypothèse à contrôler (voir README). Rév. A – 8 déc. 2026", 16, "middle", italic=True, fill="#555")
    K = 0.72
    ox, oy = 150, 150 + PY * K
    P = lambda x, y: (ox + x * K, oy - y * K)
    def R(x0, y0, x1, y1, **kw):
        a = P(x0, y1); s.rect(a[0], a[1], (x1 - x0) * K, (y1 - y0) * K, rx=0, **kw)
    R(0, 0, PX, PY, fill=MDF, stroke="#8a6a35", sw=2)
    # capot (cadre bas)
    R(0, 0, PX, PR, fill=AL, op=0.7); R(0, PY - PR, PX, PY, fill=AL, op=0.7)
    R(0, PR, PR, PY - PR, fill=AL, op=0.7); R(PX - PR, PR, PX, PY - PR, fill=AL, op=0.7)
    # emprise machine
    R(ex0, ey0, ex0 + ENV_X, ey0 + ENV_Y, fill="none", stroke=BLUE, sw=1.5, dash="10,6")
    R(bx0, by0, bx1, by1, fill="#ffffff", stroke=BLUE, sw=2, op=0.35)
    R(bx0, by0, bx0 + 80, by1, fill=AL2, stroke=BLUE, sw=1.2)
    R(bx1 - 80, by0, bx1, by1, fill=AL2, stroke=BLUE, sw=1.2)
    for c in CROSS:
        R(bx0 + 80, by1 - c - 20, bx1 - 80, by1 - c + 20, fill=AL2, stroke=BLUE, sw=0.8, op=0.6)
    # chaîne principale (côté gauche) et moteurs Y (arrière)
    R(ex0, ey0, ex0 + 70, by1 - 120, fill="none", stroke=BLUE, sw=1, dash="3,4")
    label(*P(ex0 + 35, ey0 + 40), "boucle chaîne (≈140)", 11, "start", BLUE)
    label(*P(ex0 + 80, 560), "chaîne principale Y", 12, "start", BLUE)
    for mx in (ex0 + 76, ex0 + 870):
        R(mx, by1, mx + 68, ey0 + ENV_Y, fill="none", stroke=BLUE, sw=1.2, dash="3,3")
    label(*P(PX / 2, by1 + 70), "moteurs Y (≈140 + connecteurs)", 12, "middle", BLUE)
    label(*P((bx0 + bx1) / 2, (by0 + by1) / 2 + 20), "base machine 700 × 918", 16, "middle", BLUE, True)
    label(*P((bx0 + bx1) / 2, (by0 + by1) / 2 - 15), "(profilés 40×80 latéraux + 4 traverses 40×40)", 12, "middle", BLUE)
    label(*P(PX / 2, ey0 + ENV_Y - 20), f"emprise totale ≈ {fmt(ENV_X)} × {ENV_Y}", 13, "middle", BLUE)
    # appuis conseillés (pieds / traverses de jéjé)
    for xa in (bx0 + 40, bx1 - 40):
        s.pl([P(xa, 60), P(xa, PY - 60)], GRN, 2.5, dash="14,8")
    label(*P(bx0 + 48, 120), "appui conseillé", 12, "start", GRN, True)
    # trous
    for (x, y) in FIX_M:
        s.circle(*P(x, y), 7, fill=RED, stroke="#600", sw=1)
    for (x, y) in FIX_C:
        s.circle(*P(x, y), 6, fill="#fff", stroke="#333", sw=1.8)
    for (x, y) in GR:
        s.circle(*P(x, y), GR_D / 2 * K, fill="#fff", stroke="#333", sw=2)
        label(*P(x, y - 55), "Ø80", 12, "middle", bold=True)
    # cotes extérieures
    dim_h(P(0, 0)[0], P(PX, 0)[0], oy + 40, f"{PX}", 16)
    dim_v(ox - 45, P(0, 0)[1], P(0, PY)[1], f"{PY}", 16)
    # cotes machine (X)
    yy = oy + 80
    dim_h(P(0, 0)[0], P(ex0, 0)[0], yy, f"{ex0}", 12)
    dim_h(P(0, 0)[0], P(bx0, 0)[0], yy + 28, f"{bx0}", 12)
    dim_h(P(0, 0)[0], P(bx1, 0)[0], yy + 56, f"{bx1}", 12)
    dim_h(P(0, 0)[0], P(ex0 + ENV_X, 0)[0], yy + 84, f"{fmt(ex0 + ENV_X)}", 12)
    # cotes machine (Y) à droite
    xx = ox + PX * K + 40
    for i, (v, t) in enumerate([(ey0, f"{ey0}"), (by0, f"{by0}"), (by1, f"{by1}"), (ey0 + ENV_Y, f"{ey0 + ENV_Y}")]):
        s.pl([(xx + i * 30, oy), (xx + i * 30, P(0, v)[1])], "#333", 1)
        s.pl([(xx + i * 30 - 6, P(0, v)[1]), (xx + i * 30 + 6, P(0, v)[1])], "#333", 1)
        s.add(f'<text x="{xx+i*30-5:.1f}" y="{P(0, v/2)[1]:.1f}" font-size="12" text-anchor="middle" fill="#222" stroke="#fff" stroke-width="4" paint-order="stroke" transform="rotate(-90 {xx+i*30-5:.1f} {P(0, v/2)[1]:.1f})">{t}</text>')
    label(ox + 420, oy + 200, "AVANT (opérateur, portes du capot)", 15, "start", "#333", True)
    label(ox, P(0, PY)[1] - 14, "ARRIÈRE (moteurs Y, sortie des câbles)", 15, "start", "#333", True)

    # ----- tableau des perçages -----
    tx, ty = 1180, 150
    s.text(tx, ty, "Perçages et découpes du plateau", 20, bold=True)
    rows = [("●", RED, f"6 × insert à visser M6 (Ø perçage 8, prof. 20) : fixation de la CNC par équerres"),
            ("", RED, f"   X = {bx0+100} et {bx1-100} ; Y = " + ", ".join(str(by1 - d) for d in sorted(FIX_FROM_MOT, reverse=True))),
            ("", RED, "   → POSITION DÉFINITIVE : poser la CNC, pointer à travers les équerres, puis percer."),
            ("○", "#333", "8 × insert à visser M6 : fixation du capot (cornières 30 côté intérieur)"),
            ("", "#333", "   (45 ; 200) (45 ; 1150) (1155 ; 200) (1155 ; 1150) (300 ; 45) (900 ; 45) (300 ; 1305) (900 ; 1305)"),
            ("◯", "#333", f"2 × Ø80 passe-câbles de bureau : centres ({fmt(GR[0][0])} ; {GR[0][1]:.0f}) et ({fmt(GR[1][0])} ; {GR[1][1]:.0f})"),
            ("", "#333", "   gauche : chaîne principale + moteur Y gauche + capteurs ; droite : moteur Y droit"),
            ("", "#333", "   → vers le coffret électrique sous la table / à côté (selon tes pieds)."),
            ("- -", GRN, "Appuis conseillés : sous les 2 profilés latéraux de la machine (X ≈ " + f"{bx0+40} et {bx1-40}" + ")"),
            ("", GRN, "   + tour du plateau ; portée libre max ≈ 600 entre appuis."),
            ]
    y = ty + 34
    for sym, col, t in rows:
        if sym: s.text(tx, y, sym, 15, fill=col, bold=True)
        s.text(tx + 30, y, t, 13.5, fill="#222")
        y += 24
    # coupe
    y += 20
    s.text(tx, y, "Coupe du plateau (schéma)", 18, bold=True)
    y += 60
    s.rect(tx, y, 640, 36, fill=MDF, stroke="#8a6a35", rx=0)
    s.pl([(tx, y + 18), (tx + 640, y + 18)], "#8a6a35", 1.2, dash="6,4")
    s.rect(tx + 420, y - 30, 160, 30, fill=AL2, stroke=BLUE, rx=0)
    s.text(tx + 500, y - 10, "base CNC", 12, "middle", fill=BLUE)
    s.rect(tx + 40, y - 30, 30, 30, fill=AL, stroke="#333", rx=0)
    s.text(tx + 80, y - 10, "capot 30×30", 12, fill="#333")
    s.rect(tx + 140, y - 4, 10, 24, fill="#777", stroke="#333", rx=0, sw=1)
    s.text(tx + 160, y + 58, "insert M6 (prof. 20)", 12, fill="#333")
    s.text(tx + 650, y + 14, "MDF 18 (dessus)", 12)
    s.text(tx + 650, y + 32, "MDF 18 (dessous) = 36", 12)
    y += 90
    notes = [
        "Fabrication",
        "• 1 panneau MDF brut 2800 × 2070 × 18 (Hornbach) coupé en magasin en 2 × 1350 × 1200.",
        "• Coller les 2 couches à la colle blanche D3 (rouleau, toute la surface), presser",
        "  avec ~20 vis à bois 4×30 par dessous (hors zones des inserts) ou des poids, 24 h.",
        "• Poncer les arêtes (rayon 2–3), puis 2 couches de vernis / peinture sur TOUTES les",
        "  faces et les chants : le MDF gonfle avec l'humidité et le lubrifiant.",
        "• Variante sans collage : 1 seul MDF 25 (rare en magasin CH) ou multiplex 27.",
        "• Masse ≈ 45 kg : il faut 2 personnes pour le poser.",
        "",
        "Ordre : poser le plateau sur tes pieds → niveau à bulle → passe-câbles →",
        "poser la CNC → tracer et percer les 6 inserts → équerres → cadre bas du capot.",
    ]
    for i, t in enumerate(notes):
        s.text(tx, y + i * 22, t, 14 if i else 17, bold=(i == 0))
    s.save(path)

# =====================================================================
# PLAN 2 : CAPOT
# =====================================================================
def plan_capot(path):
    sr = SERIE[PR]
    s = S(2400, 1300)
    dim_h, dim_v, label = helpers(s)
    s.text(1200, 46, f"CNC Teys Cocset – capot de protection {PX} × {PY} × {HC} (profilés {sr['nom']} + panneaux {'PMMA 3–4' if PR == 20 else '4'} mm)", 30, "middle", True)
    s.text(1200, 80, f"Cotes en mm. Panneaux vissés en applique à l'extérieur du cadre (pas dans les rainures). {sr['rev']}", 16, "middle", italic=True, fill="#555")
    K = 0.5
    # ---------- vue de face ----------
    fx, fy = 120, 230 + HC * K
    F = lambda x, z: (fx + x * K, fy - z * K)
    def RF(x0, z0, x1, z1, **kw):
        a = F(x0, z1); s.rect(a[0], a[1], (x1 - x0) * K, (z1 - z0) * K, rx=0, **kw)
    s.text(fx + PX * K / 2, 150, "Vue de face (portes fermées)", 20, "middle", True)
    RF(0, -TP, PX, 0, fill=MDF, stroke="#8a6a35")
    # cadre
    RF(0, 0, PX, PR, fill=AL); RF(0, HC - PR, PX, HC, fill=AL)
    RF(0, PR, PR, HC - PR, fill=AL); RF(PX - PR, PR, PX, HC - PR, fill=AL)
    # machine silhouette
    RF(ex0, 0, ex0 + ENV_X, 500, fill="none", stroke=BLUE, sw=1.2, dash="6,5")
    label(*F(PX / 2, 470), "CNC ≈ 500 de haut", 13, "middle", BLUE)
    # portes
    for i in range(2):
        x0 = i * (DOOR_W + GAP)
        RF(x0, 3, x0 + DOOR_W, 3 + DOOR_H, fill=PC, stroke="#3d7ea6", sw=2, op=0.55)
        RF(x0, 3, x0 + PR, 3 + DOOR_H, fill=AL, op=0.6); RF(x0 + DOOR_W - PR, 3, x0 + DOOR_W, 3 + DOOR_H, fill=AL, op=0.6)
        RF(x0 + PR, 3, x0 + DOOR_W - PR, 3 + PR, fill=AL, op=0.6); RF(x0 + PR, 3 + DOOR_H - PR, x0 + DOOR_W - PR, 3 + DOOR_H, fill=AL, op=0.6)
        hx = x0 if i == 0 else x0 + DOOR_W
        for z in (90, DOOR_H - 90):
            RF(hx - 8, z - 25, hx + 8, z + 25, fill="#444")
        gx = x0 + DOOR_W - 60 if i == 0 else x0 + 60
        RF(gx - 8, 250, gx + 8, 400, fill="#222")
    label(*F(DOOR_W / 2, 600), "V1 porte gauche", 13, "middle", "#1d5577", True)
    label(*F(PX - DOOR_W / 2, 600), "V1 porte droite", 13, "middle", "#1d5577", True)
    label(*F(30, HC + 20), "charnières", 12, "start", "#333")
    label(*F(PX / 2, 200), "aimants haut + bas", 12, "middle", "#333")
    # AU
    s.circle(*F(PX + 50, 450), 16, fill="#e74c3c", stroke="#7b1e14", sw=2)
    label(*F(PX + 75, 445), "AU (sur un", 12); label(*F(PX + 75, 410), "montant)", 12)
    dim_h(F(0, 0)[0], F(PX, 0)[0], F(0, -TP)[1] + 35, f"{PX}", 14)
    dim_h(F(0, 0)[0], F(DOOR_W, 0)[0], F(0, -TP)[1] + 65, f"{fmt(DOOR_W)}", 12)
    dim_v(fx - 30, F(0, 0)[1], F(0, HC)[1], f"{HC}", 14)
    dim_v(fx - 65, F(0, -TP)[1], F(0, 0)[1], f"{TP}", 11)

    # ---------- vue de côté (gauche, panneau retiré) ----------
    sx, sy = 870, fy
    G = lambda y, z: (sx + y * K, sy - z * K)
    def RG(y0, z0, y1, z1, **kw):
        a = G(y0, z1); s.rect(a[0], a[1], (y1 - y0) * K, (z1 - z0) * K, rx=0, **kw)
    s.text(sx + PY * K / 2, 150, "Vue du côté droit (panneau V2 retiré)", 20, "middle", True)
    RG(0, -TP, PY, 0, fill=MDF, stroke="#8a6a35")
    RG(0, 0, PY, PR, fill=AL); RG(0, HC - PR, PY, HC, fill=AL)
    for y0 in (0, PY / 2 - PR / 2, PY - PR):
        RG(y0, PR, y0 + PR, HC - PR, fill=AL)
    RG(-PR - TPC, 3, -TPC, 3 + DOOR_H, fill=AL, op=0.6)
    RG(-TPC - PR - TPC, 3, -TPC - PR, 3 + DOOR_H, fill=PC, stroke="#3d7ea6")
    # machine
    RG(ey0, 0, ey0 + ENV_Y, 500, fill="none", stroke=BLUE, sw=1.2, dash="6,5")
    RG(by0, 0, by1, 80, fill=AL2, stroke=BLUE, sw=1)
    label(*G(PY / 2, 300), "CNC (profil)", 13, "middle", BLUE)
    s.circle(*G(HOSE[1], HC + 30), 8, fill="none", stroke="#555")
    label(*G(HOSE[1] + 20, HC + 40), "tuyau d'aspiration par le toit", 12)
    label(*G(30, HC + 50), "AVANT", 13, bold=True); label(*G(PY - 120, HC + 50), "ARRIÈRE", 13, bold=True)
    dim_h(G(0, 0)[0], G(PY, 0)[0], G(0, -TP)[1] + 35, f"{PY}", 14)
    dim_h(G(PY / 2 - PR / 2, 0)[0], G(PY, 0)[0], G(0, -TP)[1] + 65, f"{fmt(PY/2 + PR/2)}", 11)
    dim_v(G(PY, 0)[0] + 50, G(0, PR)[1], G(0, HC - PR)[1], f"{POST} (K3)", 12)

    # ---------- vue de dessus (toit) ----------
    tx, ty = 120, 790
    K2 = 0.3
    T = lambda x, y: (tx + x * K2, ty + 320 - y * K2 + 80)
    def RT(x0, y0, x1, y1, **kw):
        a = T(x0, y1); s.rect(a[0], a[1], (x1 - x0) * K2, (y1 - y0) * K2, rx=0, **kw)
    s.text(tx + PX * K2 / 2, ty - 20, "Vue de dessus (toit)", 18, "middle", True)
    RT(0, 0, PX, PY, fill=PC, stroke="#3d7ea6", op=0.5)
    RT(0, 0, PX, PR, fill=AL); RT(0, PY - PR, PX, PY, fill=AL)
    RT(0, PR, PR, PY - PR, fill=AL); RT(PX - PR, PR, PX, PY - PR, fill=AL)
    RT(PR, PY / 2 - PR / 2, PX - PR, PY / 2 + PR / 2, fill=AL)
    s.circle(*T(*HOSE), HOSE_D / 2 * K2, fill="#fff", stroke="#333", sw=1.5)
    label(*T(HOSE[0] + 70, HOSE[1] - 10), "Ø110", 11)
    label(*T(PX / 2, PY / 4), "V4 toit avant", 11, "middle", "#1d5577")
    label(*T(PX / 2, PY * 0.85), "V4 toit arrière", 11, "middle", "#1d5577")
    label(*T(PX / 2, PY / 2 + 25), "K4", 11, "middle", bold=True)
    s.text(T(0, 0)[0], T(0, 0)[1] + 20, f"Ø110 à X {HOSE[0]:.0f}, Y {HOSE[1]:.0f} (centre)", 12)

    # ---------- détail fixation panneau ----------
    dx, dy = 560, 860
    s.text(dx, dy - 55, "Détail : panneau en applique", 18, bold=True)
    s.rect(dx, dy, 3 * PR, 3 * PR, fill=AL, stroke="#333", rx=2)
    s.rect(dx + 35, dy - 1, 20, 14, fill="#fff", stroke="#333", rx=0, sw=1)
    s.rect(dx - 10, dy - 12, 110, 8, fill=PC, stroke="#3d7ea6", rx=0)
    s.rect(dx + 36, dy - 30, 18, 18, fill="#666", stroke="#333", rx=3)
    s.rect(dx + 30, dy - 14, 30, 3, fill="#999", stroke="#333", rx=0, sw=0.8)
    s.rect(dx + 38, dy + 2, 14, 8, fill="#555", stroke="#333", rx=0, sw=0.8)
    s.lines(dx + 120, dy - 15, [
        f"vis {sr['vis']}×12 tête bombée (ISO 7380)",
        f"+ grande rondelle {sr['vis']} (DIN 9021)",
        f"+ écrou marteau {sr['ecrou']}",
        f"trous Ø {sr['trou']} dans le panneau (dilatation)",
        "1 vis tous les 200 mm" if PR == 20 else "1 vis tous les 200–250 mm",
        "ne pas serrer à bloc (PMMA casse)" if PR == 20 else "ne pas serrer à bloc (PC fissure)"], 13)

    # ---------- listes ----------
    lx, ly = 1050, 770
    s.text(lx, ly, f"Liste de coupe – profilé {sr['nom']}", 18, bold=True)
    tot = 0
    for i, (r, l, q, role) in enumerate(cut):
        tot += l * q
        s.text(lx, ly + 28 + i * 22, f"{r}", 14, bold=True)
        s.text(lx + 40, ly + 28 + i * 22, f"{fmt(l)} × {q}", 14)
        s.text(lx + 150, ly + 28 + i * 22, role, 13, fill="#444")
    s.text(lx, ly + 28 + len(cut) * 22 + 6, f"Total ≈ {tot/1000:.1f} m ({sum(q for _, _, q, _ in cut)} pièces)", 14, bold=True)
    py0 = ly + 28 + len(cut) * 22 + 50
    s.text(lx, py0, "Panneaux (à commander APRÈS montage du cadre, sur cotes mesurées)", 18, bold=True)
    area = 0
    for i, (r, w, h, q, role) in enumerate(panels):
        area += w * h * q / 1e6
        s.text(lx, py0 + 28 + i * 22, r, 14, bold=True)
        s.text(lx + 40, py0 + 28 + i * 22, f"{fmt(w)} × {fmt(h)} × {q}", 14)
        s.text(lx + 210, py0 + 28 + i * 22, role, 13, fill="#444")
    s.text(lx, py0 + 28 + len(panels) * 22 + 6, f"Surface ≈ {area:.1f} m²", 14, bold=True)

    rx_, ry_ = 1880, 770
    s.text(rx_, ry_, "Points clés", 18, bold=True)
    pts30 = [
        "• Portes en polycarbonate massif",
        "  (PAS de plexi/PMMA : il casse",
        "  si une fraise se brise).",
        "• Côtés : PC massif conseillé.",
        "  Toit/arrière : PC alvéolaire",
        "  4,5 mm possible (moins cher).",
        "• Équerres (cornières 30) sur les",
        "  faces intérieures uniquement."]
    pts20 = [
        "• Côtés, arrière, toit : PMMA",
        "  (plexi) 3 ou 4 mm, trous Ø 8,",
        "  percés lentement, à 10 du bord.",
        "• Portes : PC massif 4 mm conseillé",
        "  (le PMMA casse net si une fraise",
        "  se brise devant l'opérateur).",
        "• Cornières 20 sur les faces",
        "  intérieures uniquement.",
        "• Ne rien poser ni s'appuyer sur",
        "  le toit ; tuyau suspendu à part."]
    s.lines(rx_, ry_ + 28, (pts20 if PR == 20 else pts30) + [
        "• Cadre bas vissé au plateau par",
        "  8 cornières + inserts :",
        "  le capot se dépose en entier.",
        "• Option : contact de porte",
        "  → entrée « feed hold » PiBot."], 13)
    s.save(path)

if __name__ == "__main__":
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    plan_plateau(os.path.join(d, "plan_plateau.svg"))
    plan_capot(os.path.join(d, "plan_capot.svg"))          # rév. A, 30×30
    set_serie(20)
    plan_capot(os.path.join(d, "plan_capot_20.svg"))       # rév. B, 20×20 + PMMA
    print("env", ex0, ey0, "base", bx0, by0, bx1, by1, "FIX_M", FIX_M, "GR", GR)
    print("profilé total", sum(l * q for _, l, q, _ in cut), "panneaux m2", sum(w * h * q for _, w, h, q, _ in panels) / 1e6)
