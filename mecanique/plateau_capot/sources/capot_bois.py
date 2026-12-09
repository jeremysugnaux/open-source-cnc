# Générateur du plan du capot en bois (cadres en lattes rabotées 27/60 rainurées + plexi)
# pour la CNC Teys Cocset. Toutes les cotes en mm.
#   python3 capot_bois.py  -> ../plan_capot_bois.svg   (+ liste de coupe affichée)
# Repère : X vers la droite (le long du portique), Y vers l'arrière, Z vers le haut,
# origine au coin avant gauche du capot posé sur le plateau.
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from svglib import S

# ---------------- paramètres ----------------
CX, CY, CH = 1200, 1350, 650   # capot extérieur : largeur X, profondeur Y, hauteur
T, W = 27, 60                  # latte rabotée épicéa 27 × 60 (Codourey n° 1164)
G_W, G_D = 5, 10               # rainure : largeur (épaisseur plexi 4 + 1), profondeur
TEN = G_D                      # tenon court = profondeur de rainure
ENG = 7                        # le plexi entre de 7 dans la rainure (3 de jeu au fond)
GAP_C, GAP_B, GAP_T = 3, 3, 2  # jeux portes : entre elles, au plateau, sous le toit
BAR = 4000                     # longueur des barres Codourey (4 ou 5 m)

H_SIDE = CH - T                # côtés et arrière sous le toit
Y_SIDE = CY - T                # côtés derrière les portes
X_BACK = CX - 2 * T            # arrière entre les côtés
DOOR_W = (CX - GAP_C) / 2
DOOR_H = H_SIDE - GAP_B - GAP_T

def frame(name, L, H, n_mid=0, mid_dir="v", qty=1):
    """Cadre L (horizontal) × H : montants pleine hauteur, traverses entre montants
    (+ 2 tenons courts), n_mid montants (v) ou traverses (h) intermédiaires."""
    rail = L - 2 * W + 2 * TEN
    parts = [("montant", H, 2), ("traverse", rail, 2)]
    if n_mid:
        if mid_dir == "v": parts.append(("montant milieu", H - 2 * W + 2 * TEN, n_mid))
        else: parts.append(("traverse milieu", rail, n_mid))
    # vitrages
    if mid_dir == "v":
        ow = (L - (2 + n_mid) * W) / (1 + n_mid); oh = H - 2 * W
    else:
        ow = L - 2 * W; oh = (H - (2 + n_mid) * W) / (1 + n_mid)
    pane = (ow + 2 * ENG, oh + 2 * ENG, (1 + n_mid))
    return dict(name=name, L=L, H=H, parts=parts, qty=qty, pane=pane, n_mid=n_mid, mid_dir=mid_dir)

FR = [
    frame("Côté (gauche et droit)", Y_SIDE, H_SIDE, 1, "v", 2),
    frame("Arrière", X_BACK, H_SIDE, 0, "v", 1),
    frame("Toit", CX, CY, 1, "h", 1),          # vu de dessus : L = X (1200), H = Y (1350)
    frame("Porte", DOOR_W, DOOR_H, 0, "v", 2),
]
PANE_MAT = {"Côté (gauche et droit)": "PMMA 4", "Arrière": "PMMA 4 (trou Ø100 grille d'air)",
            "Toit": "PMMA 4 (trou Ø110 tuyau dans le vitrage arrière)", "Porte": "PC massif 4"}

def cut_list():
    rows = []
    for f in FR:
        for nm, l, q in f["parts"]:
            rows.append((f["name"], nm, round(l), q * f["qty"]))
    return rows

def pack(rows, L=BAR, kerf=5):
    pcs = sorted([l for *_, l, q in rows for _ in range(q)], reverse=True)
    bars = []
    for p in pcs:
        for b in bars:
            if sum(b) + kerf * (len(b) + 1) + p <= L: b.append(p); break
        else: bars.append([p])
    return bars

WOOD = "#e9c98f"; WOOD2 = "#d4a862"; GL = "#cfe8f7"; GL2 = "#7fb3d5"; RED = "#c0392b"; BLUE = "#2c6fbb"; GRN = "#1e8449"; GREY = "#9aa6b2"

def plan(path):
    s = S(2400, 1900)
    s.text(40, 46, "Capot en bois rainuré – lattes épicéa rabotées 27/60 + plexi (rév. C, 9 déc. 2026)", 26, bold=True)
    s.text(40, 76, f"Cotes extérieures {CX} (X) × {CY} (Y) × {CH} (H), posé sur le plateau autour de la CNC. 5 cadres vissés entre eux, démontables. Cotes en mm.", 15, fill="#444")

    def dimh(x1, x2, y, t, sz=13):
        s.pl([(x1, y), (x2, y)], "#333", 1)
        for x in (x1, x2): s.pl([(x, y - 5), (x, y + 5)], "#333", 1)
        s.text((x1 + x2) / 2, y - 5, t, sz, anchor="middle")
    def dimv(x, y1, y2, t, sz=13):
        s.pl([(x, y1), (x, y2)], "#333", 1)
        for y in (y1, y2): s.pl([(x - 5, y), (x + 5, y)], "#333", 1)
        s.text(x - 6, (y1 + y2) / 2, t, sz, anchor="middle", rot=-90)

    def draw_frame(ox, oy, k, f, show_groove=True):
        """dessine un cadre vu de face, origine en bas à gauche (ox, oy = coin haut gauche à l'écran)"""
        L, H = f["L"], f["H"]
        s.rect(ox, oy, L * k, H * k, fill=GL, stroke=GL2, sw=1, rx=0)
        # montants
        for x in (0, L - W): s.rect(ox + x * k, oy, W * k, H * k, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)
        for y in (0, H - W): s.rect(ox + W * k, oy + y * k, (L - 2 * W) * k, W * k, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)
        n = f["n_mid"]
        for i in range(n):
            x = W + (i + 1) * (L - (2 + n) * W) / (1 + n) + i * W
            s.rect(ox + x * k, oy + W * k, W * k, (H - 2 * W) * k, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)
        if show_groove:  # contour des vitrages (dans la rainure) en pointillé
            n1 = n + 1; ow = (L - (2 + n) * W) / n1
            for i in range(n1):
                x0 = W + i * (ow + W) - ENG
                s.rect(ox + x0 * k, oy + (W - ENG) * k, (ow + 2 * ENG) * k, (H - 2 * W + 2 * ENG) * k, fill="none", stroke=BLUE, sw=1, rx=0, dash="5,3")

    k = 0.36
    # ---------- vue de face ----------
    ox, oy = 70, 150
    s.text(ox, oy - 28, "1. Vue de face (portes fermées)", 17, bold=True)
    s.rect(ox, oy, CX * k, T * k, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)  # chant du toit
    dfr = FR[3]
    for i, x0 in enumerate((0, DOOR_W + GAP_C)):
        draw_frame(ox + x0 * k, oy + (T + GAP_T) * k, k, dfr)
    s.rect(ox + (DOOR_W - 15) * k, oy + (T + GAP_T) * k, 33 * k, DOOR_H * k, fill="none", stroke=RED, sw=1, rx=0, dash="3,2")
    s.pl([(ox - 20, oy + CH * k), (ox + CX * k + 20, oy + CH * k)], "#555", 3)
    s.text(ox + CX * k / 2, oy + CH * k + 18, "plateau", 12, anchor="middle", fill="#555")
    for x0 in (0, DOOR_W + GAP_C):  # poignées + charnière piano
        pass
    s.rect(ox - 3, oy + (T + GAP_T) * k, 4, DOOR_H * k, fill="#666", stroke="#333", sw=0.5, rx=0)
    s.rect(ox + CX * k - 1, oy + (T + GAP_T) * k, 4, DOOR_H * k, fill="#666", stroke="#333", sw=0.5, rx=0)
    for xc in (DOOR_W - 40, DOOR_W + GAP_C + 40):
        s.rect(ox + xc * k - 3, oy + 280 * k, 6, 100 * k, fill="#333", stroke="#333", sw=0.5, rx=2)
    dimh(ox, ox + CX * k, oy - 8, f"{CX}")
    dimv(ox - 14, oy, oy + CH * k, f"{CH}")
    dimh(ox, ox + DOOR_W * k, oy + CH * k + 40, f"porte {DOOR_W:.1f}")
    s.lines(ox, oy + CH * k + 70, [
        f"Portes {DOOR_W:.1f} × {DOOR_H:.0f}, en applique devant les chants des côtés,",
        "charnière piano 32 mm sur toute la hauteur (gris), poignées au milieu.",
        f"Jeux : {GAP_C} entre portes (battement rouge, latte 15/35 + mousse),",
        f"{GAP_B} au plateau (brosse adhésive), {GAP_T} sous le toit qui déborde de {T}.",
        "Aimants de fermeture sous la traverse avant du toit.",
        "Vitrage des portes : polycarbonate massif 4 (résiste à une fraise cassée)."], 13)

    # ---------- vue de côté ----------
    ox2, oy2 = 610, 150
    s.text(ox2, oy2 - 28, "2. Côté gauche (vu de l'extérieur, avant à droite)", 17, bold=True)
    sf = FR[0]
    s.rect(ox2, oy2, CY * k, T * k, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)
    draw_frame(ox2, oy2 + T * k, k, sf)
    s.rect(ox2 + Y_SIDE * k, oy2 + (T + GAP_T) * k, T * k, DOOR_H * k, fill=WOOD, stroke="#8a6a32", sw=1, rx=0)
    s.text(ox2 + CY * k + 6, oy2 + 120, "porte", 11, fill="#555")
    s.pl([(ox2 - 20, oy2 + CH * k), (ox2 + CY * k + 20, oy2 + CH * k)], "#555", 3)
    dimh(ox2, ox2 + CY * k, oy2 - 8, f"{CY}")
    dimh(ox2, ox2 + Y_SIDE * k, oy2 + CH * k + 18, f"côté {Y_SIDE} × {H_SIDE}")
    # encoche passe-câbles en bas à l'arrière
    s.rect(ox2 + 60 * k, oy2 + (CH - 40) * k, 80 * k, 40 * k, fill="#fff", stroke=RED, sw=1.2, rx=0)
    s.lines(ox2, oy2 + CH * k + 46, [
        "Montant au milieu : 2 vitrages par côté (moins de flèche, plus rigide).",
        "Encoche 80 × 40 dans la traverse basse arrière (rouge) : passage des",
        "câbles vers le coffret, fermée par une brosse. Cotes de la chaîne et",
        "des moteurs Y : voir README § 3 (hypothèses à mesurer)."], 13)

    # ---------- vue de dessus ----------
    ox3, oy3 = 1240, 150
    s.text(ox3, oy3 - 28, "3. Toit vu de dessus (avant en bas)", 17, bold=True)
    tf = FR[2]
    # le toit : L = Y vers le haut à l'écran → dessiner tourné : X à l'écran = X, Y à l'écran = -Y
    kk = 0.36
    X0, Y0 = ox3, oy3
    s.rect(X0, Y0, CX * kk, CY * kk, fill=GL, stroke=GL2, sw=1, rx=0)
    for x in (0, CX - W): s.rect(X0 + x * kk, Y0, W * kk, CY * kk, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)  # traverses (le long de Y) ... montants du cadre toit
    ow = (CY - 3 * W) / 2
    for y in (0, W + ow, CY - W):
        s.rect(X0 + W * kk, Y0 + y * kk, (CX - 2 * W) * kk, W * kk, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)
    for i in range(2):
        y0 = W + i * (ow + W) - ENG
        s.rect(X0 + (W - ENG) * kk, Y0 + y0 * kk, (CX - 2 * W + 2 * ENG) * kk, (ow + 2 * ENG) * kk, fill="none", stroke=BLUE, sw=1, rx=0, dash="5,3")
    # trou Ø110 dans le vitrage arrière (en haut à l'écran)
    hx, hy = CX / 2, CY - (W + ow / 2)   # Y depuis l'avant
    s.circle(X0 + hx * kk, Y0 + (CY - hy) * kk, 55 * kk, fill="#fff", stroke=RED, sw=1.5)
    s.text(X0 + hx * kk + 26, Y0 + (CY - hy) * kk + 4, "Ø110 tuyau", 12, fill=RED)
    # emprise des côtés / arrière / portes en pointillé
    s.rect(X0, Y0, T * kk, Y_SIDE * kk, fill="none", stroke="#555", sw=0.8, rx=0, dash="2,3")
    s.rect(X0 + (CX - T) * kk, Y0, T * kk, Y_SIDE * kk, fill="none", stroke="#555", sw=0.8, rx=0, dash="2,3")
    dimh(X0, X0 + CX * kk, Y0 - 8, f"{CX}")
    dimv(X0 - 14, Y0, Y0 + CY * kk, f"{CY}")
    s.text(X0 + CX * kk / 2, Y0 + CY * kk + 18, "avant (déborde de 27 au-dessus des portes)", 12, anchor="middle", fill="#555")
    s.lines(X0, Y0 + CY * kk + 44, [
        "Cadre du toit : 2 longerons 1350 (le long de Y), 3 traverses",
        f"{round(CX - 2*W + 2*TEN)} dont une au milieu, rainurée sur les 2 chants.",
        f"2 vitrages {CX - 2*W + 2*ENG:.0f} × {ow + 2*ENG:.0f}. Posé sur les côtés et l'arrière,",
        "vissé (vis 5×80 dans les chants du dessus). Ne rien poser dessus,",
        "le tuyau d'aspiration pend d'une potence, pas du toit."], 13)
    s.text(ox3 + CX * kk + 40, oy3 + 20, "Pointillé bleu : bord du vitrage", 12, fill=BLUE)
    s.text(ox3 + CX * kk + 40, oy3 + 38, "dans la rainure (7 de chaque côté).", 12, fill=BLUE)

    # ---------- 4. coupe de la rainure ----------
    ox4, oy4 = 70, 880
    s.text(ox4, oy4 - 20, "4. Coupe de la rainure (échelle 6:1)", 17, bold=True)
    z = 6.0
    bx, by = ox4 + 20, oy4 + 30
    # latte en coupe : 60 (horizontal) × 27 (vertical), rainure sur le chant droit
    s.rect(bx, by, W * z, T * z, fill=WOOD, stroke="#8a6a32", sw=1.5, rx=0)
    gy = by + (T - G_W) / 2 * z
    s.rect(bx + (W - G_D) * z, gy, G_D * z + 1, G_W * z, fill="#fff", stroke="#8a6a32", sw=1.2, rx=0)
    # plexi
    s.rect(bx + (W - ENG) * z, by + (T - 4) / 2 * z, 90, 4 * z, fill=GL, stroke=GL2, sw=1.2, rx=0)
    # fond de joint
    s.circle(bx + (W - G_D + 1.5) * z, by + T / 2 * z, 1.4 * z, fill="#555", stroke="#333", sw=0.5)
    dimv(bx - 12, by, by + T * z, f"{T}")
    dimh(bx, bx + W * z, by - 10, f"{W}")
    s.pl([(bx + W * z + 30, gy), (bx + W * z + 30, gy + G_W * z)], "#333", 1)
    s.text(bx + W * z + 36, by + T / 2 * z + 4, f"rainure {G_W} (plexi 4 + 1 mm)", 13)
    dimh(bx + (W - G_D) * z, bx + W * z, by + T * z + 22, f"{G_D}")
    dimh(bx + (W - G_D) * z, bx + (W - ENG) * z, by + T * z + 52, "3", 12)
    s.lines(bx, by + T * z + 82, [
        f"Rainure {G_W} × {G_D}, centrée dans les 27 (11 de bois de chaque côté).",
        f"Le plexi entre de {ENG} ; il reste 3 au fond pour la dilatation (PMMA ≈ 2,5 mm",
        "sur 1,1 m pour 30 °C d'écart ; le bois ne bouge presque pas en longueur).",
        "Un cordon mousse Ø3 (fond de joint, gris) au fond centre la vitre et",
        "l'empêche de vibrer. Ni colle ni silicone acétique sur le plexi.",
        "Mesurer l'épaisseur réelle de la plaque (±0,4) : rainure = épaisseur + 1."], 13)

    # ---------- 5. assemblage d'angle ----------
    ox5, oy5 = 760, 880
    s.text(ox5, oy5 - 20, "5. Angle de cadre : tenon court (2:1)", 17, bold=True)
    z = 2.6
    ax, ay = ox5 + 20, oy5 + 30
    # montant vertical (à gauche), traverse horizontale (en haut) – vue de face
    s.rect(ax, ay, W * z, 150 * z, fill=WOOD, stroke="#8a6a32", sw=1.5, rx=0)
    s.rect(ax + W * z, ay, 120 * z, W * z, fill=WOOD2, stroke="#8a6a32", sw=1.5, rx=0)
    # rainures (pointillé) : montant (chant intérieur), traverse (chant bas)
    s.rect(ax + (W - G_D) * z, ay + (W - G_D) * z, G_D * z, (150 - W + G_D) * z, fill="none", stroke=RED, sw=1, rx=0, dash="4,2")
    s.rect(ax + (W - G_D) * z, ay + (W - G_D) * z, (120 + G_D) * z, G_D * z, fill="none", stroke=RED, sw=1, rx=0, dash="4,2")
    # tenon court de la traverse
    s.rect(ax + (W - TEN) * z, ay, TEN * z, W * z, fill=WOOD2, stroke="#8a6a32", sw=1, rx=0, dash="3,2")
    s.pl([(ax - 30, ay + 30 * z), (ax + (W + 45) * z, ay + 30 * z)], GRN, 2.5)  # vis
    s.text(ax - 30, ay + 30 * z - 8, "vis 5×80", 12, fill=GRN)
    s.rect(ax + W * z, ay + W * z, 120 * z, 90 * z, fill=GL, stroke=GL2, sw=1, rx=0)
    s.text(ax + (W + 40) * z, ay + (W + 45) * z, "vitrage", 12, fill=BLUE)
    s.lines(ax + 200 * z, ay + 10, [
        f"Traverse : tenon court {G_W} × {TEN} sur les 60,",
        "épaulements 11 de chaque côté (même réglage",
        "que la rainure, au CNC ou à la scie).",
        f"Longueur traverse = ouverture + 2 × {TEN}.",
        "Colle D3 + 1 vis 5×80 par angle, avant-trou Ø3",
        "et fraisure dans le chant extérieur du montant.",
        "",
        "Sur chaque cadre, UNE traverse reste vissée",
        "sans colle : on l'enlève pour changer la vitre.",
        "Monter : 3 côtés collés → glisser la vitre",
        "et le cordon mousse → visser la 4e traverse.",
        "Contrôler les diagonales avant que la colle prenne."], 13)

    # ---------- 6. coin du capot ----------
    ox6, oy6 = 1660, 880
    s.text(ox6, oy6 - 20, "6. Coins vus de dessus (1:2)", 17, bold=True)
    z = 1.6
    cx0, cy0 = ox6 + 30, oy6 + 40
    # coin avant gauche : porte devant, côté derrière
    s.rect(cx0, cy0 + 120 * z, T * z, -120 * z + 120 * z, fill="none", stroke="none", sw=0)
    s.rect(cx0, cy0, T * z, 120 * z, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)          # côté (montant avant)
    s.rect(cx0, cy0 + 120 * z, 140 * z, T * z, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)  # porte devant
    s.circle(cx0, cy0 + 120 * z, 4, fill="#666", stroke="#333", sw=1)
    s.text(cx0 + 6, cy0 + 120 * z + T * z + 18, "charnière piano sur le chant du côté", 12)
    s.text(cx0 + T * z + 6, cy0 + 30, "côté", 12)
    s.text(cx0 + 60 * z, cy0 + 120 * z + 14, "porte", 12)
    # coin arrière gauche : arrière entre les côtés
    cx1, cy1 = ox6 + 30, oy6 + 330
    s.rect(cx1, cy1, T * z, 120 * z, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)
    s.rect(cx1 + T * z, cy1, 140 * z, T * z, fill=WOOD2, stroke="#8a6a32", sw=1.2, rx=0)
    for dz in (0,):
        s.pl([(cx1 - 15, cy1 + T / 2 * z), (cx1 + (T + 55) * z, cy1 + T / 2 * z)], GRN, 2.5)
    s.text(cx1 + (T + 60) * z, cy1 + T * z / 2 + 4, "4 vis 5×80 par angle", 12, fill=GRN)
    s.text(cx1 + T * z + 6, cy1 + T * z + 20, "arrière (entre les côtés)", 12)
    s.lines(ox6, oy6 + 560, [
        "Côtés : 1323 de long, l'arrière vient entre eux.",
        "Le toit couvre tout et déborde de 27 à l'avant.",
        "Posé sur le plateau : 8 équerres acier vissées",
        "dans le plateau, mousse adhésive sous les cadres."], 13)

    # ---------- 7. usinage CNC ----------
    ox7, oy7 = 70, 1400
    s.text(ox7, oy7 - 20, "7. Rainurer une latte de 1350 sur la CNC (course 700 × 520)", 17, bold=True)
    z = 0.26
    # machine vue de dessus : zone de travail 700 (X) × 520 (Y)
    mx, my = ox7 + 30, oy7 + 90
    s.rect(mx, my, 942 * z, 918 * z, fill="#f3f3f3", stroke=GREY, sw=1, rx=0)
    wx, wy = mx + 121 * z, my + 199 * z
    s.rect(wx, wy, 700 * z, 520 * z, fill="#fdf2d0", stroke="#b7950b", sw=1.2, rx=0, dash="5,3")
    s.text(wx + 4, wy + 14, "zone 700 × 520", 11, fill="#7d6608")
    # latte le long de Y, qui dépasse devant et derrière (à vérifier)
    lx = wx + 300 * z
    s.rect(lx, my - 216 * z, W * z, 1350 * z, fill=WOOD, stroke="#8a6a32", sw=1.2, rx=0)
    for i, c in enumerate(("#c0392b", "#1e8449", "#2c6fbb")):
        y0 = my - 216 * z + i * 450 * z
        s.rect(lx - 6, y0, 4, 450 * z, fill=c, stroke=c, sw=0.5, rx=0)
    s.rect(lx - 14 * z - 6, my - 216 * z, 3, 1350 * z, fill="#555", stroke="#555", sw=0.5, rx=0)
    s.lines(mx + 942 * z + 20, oy7 + 10, [
        "Latte posée le long de Y contre une règle vissée sur le martyr (gris foncé), 3 passes",
        "de ≈ 460 (rouge, vert, bleu) : on fait glisser la latte jusqu'à un repère gravé, sans toucher",
        "à X. La règle garde l'alignement, un recouvrement de 10 entre passes efface les marches.",
        "À vérifier sur ta machine : la latte doit pouvoir dépasser à l'avant et à l'arrière",
        "(moteurs Y, chaîne). Sinon, rainurer à la défonceuse ou à la scie circulaire.",
        "",
        "Pièces ≤ 520 (montants des portes 618 non, traverses de porte 499 oui) : 1 seul serrage.",
        "Tout le reste : 2 (≤ 1040) ou 3 serrages (1100 à 1350). Les tenons se font en bout,",
        "dans la zone, en 2 faces (retourner la latte). Le CNC perce aussi les trous Ø110/Ø100",
        "dans le plexi des petits vitrages et peut couper les vitrages de porte (≤ 700 × 520).",
        "",
        f"Fraise droite carbure Ø4, 2 dents, ≈ 18'000 tr/min, avance ≈ 1200 mm/min,",
        f"4 passes de 2,5 en profondeur, 2 trajets décalés de 1 → rainure {G_W} × {G_D}. Essai sur une chute.",
    ], 13)

    # ---------- tableau de coupe ----------
    rows = cut_list()
    tx, ty = 1300, 1620
    s.text(tx, ty - 22, f"8. Liste de coupe – latte épicéa rabotée {T}/{W} (Codourey n° 1164)", 17, bold=True)
    cols = (0, 250, 420, 520)
    for c, h in zip(cols, ("Cadre", "Pièce", "Longueur", "Qté")):
        s.text(tx + c, ty, h, 13, bold=True)
    tot = 0
    for i, (f, nm, l, q) in enumerate(rows):
        y = ty + 20 + i * 18
        for c, v in zip(cols, (f, nm, f"{l}", f"{q}")): s.text(tx + c, y, v, 13)
        tot += l * q
    y = ty + 20 + len(rows) * 18 + 6
    bars = pack(rows)
    s.text(tx, y, f"Total {tot/1000:.1f} m → {len(bars)} barres de {BAR/1000:.0f} m (+1 de réserve pour nœuds et essais).", 13, bold=True)
    s.text(tx + 640, ty, "Vitrages (cotes de coupe)", 13, bold=True)
    area = 0
    for i, f in enumerate(FR):
        a_, b_, n = f["pane"]; n *= f["qty"]; area += a_ * b_ * n / 1e6
        s.text(tx + 640, ty + 20 + i * 18, f"{f['name'].split(' (')[0]} : {a_:.0f} × {b_:.0f} × {n}, {PANE_MAT[f['name']].split(' (')[0]}", 13)
    s.text(tx + 640, ty + 20 + 4 * 18 + 6, f"Surface {area:.2f} m²", 13, bold=True)
    return s, rows

def main():
    out = os.path.join(os.path.dirname(__file__), "..", "plan_capot_bois.svg")
    s, rows = plan(out)
    s.save(out)
    print("Liste de coupe (latte 27/60 rabotée) :")
    tot = 0
    for f, nm, l, q in rows:
        print(f"  {f:24s} {nm:16s} {l:5d} × {q}"); tot += l * q
    print("  total", tot, "mm")
    bars = pack(rows)
    print(f"Barres de {BAR}:", len(bars), bars)
    print("Vitrages :")
    area = 0
    for f in FR:
        a, b, n = f["pane"]; n *= f["qty"]
        print(f"  {f['name']:24s} {a:.1f} × {b:.1f} × {n}  {PANE_MAT[f['name']]}"); area += a * b * n / 1e6
    print("  surface", round(area, 3), "m²")

if __name__ == "__main__":
    main()
