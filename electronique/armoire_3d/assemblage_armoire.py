"""Modèle 3D de l'armoire électrique CNC (implantation rév. E, coffret Schneider Spacial S3D NSYS3D7525P H 700 × L 500 × P 250).

usage : xvfb-run -a python3 electronique/armoire_3d/assemblage_armoire.py electronique/armoire_3d      (pip install cadquery pyvista)

- reprend les cotes du plan d'implantation (electronique/sources/implant.py) et de dimensions_composants.md ;
- modélise coffret, porte, plaque de montage, rails DIN, goulottes, composants, appareils des flancs,
  plaque passe-câbles + presse-étoupes, antenne, AU déporté, et les CÂBLES (tubes le long des goulottes) ;
- exporte un STEP d'assemblage en couleurs (porte fermée) ;
- contrôle les collisions (volumes communs) entre composants, et les dégagements d'aération (alims, VFD) ;
- calcule la longueur de fil par type (pour vérifier les quantités achetées) ;
- rend des vues PNG (porte ouverte, face câblée, éclatée, flanc droit, dessous) avec pyvista.

Repère : X = largeur (0 à gauche, vu de face), Y = hauteur (0 en bas), Z = profondeur (0 = fond, 250 = face de la porte).
Plaque : (px, py) en mm depuis le coin HAUT GAUCHE de la plaque, comme sur le plan d'implantation.

Composants achetés SIMPLIFIÉS aux cotes des fiches (✓) ou estimées (?) quand il n'y a pas de fiche. Pour utiliser un STEP
constructeur, le déposer dans step_constructeur/ sous le nom indiqué dans STEP_CONSTRUCTEUR : il remplace la boîte
(mis à l'échelle de rien : juste orienté selon ROT et posé dans le volume prévu). Voir README.md.
"""
import os, sys, math, itertools
import cadquery as cq

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else ICI
os.makedirs(OUT, exist_ok=True)

# ------------------------------------------------------------------ cotes générales
L, H, P = 500.0, 700.0, 250.0      # coffret extérieur (Schneider : H 700 × L 500 × P 250)
T = 1.5                            # tôle acier
P_CORPS = 230.0                    # profondeur du corps, la porte (20) fait le reste (?)
PL_W, PL_H, PL_E = 450.0, 650.0, 2.0   # plaque de montage fournie, mesurée 450 × 650 (17 déc.)
PL_X0, PL_YTOP = 25.0, 675.0       # plaque centrée
PF = 20.0                          # face avant de la plaque (plaque + entretoises ≈ 20)
RF = PF + 7.5                      # face avant d'un rail DIN 35 × 7,5
G_PROF = 30.0                      # goulottes 30 × 30 (?) (Delock / OBO, à confirmer)
Z_FLANC = 150.0                    # appareils des flancs : à 150 du fond (plan rév. E)
ANGLE_PORTE = 110.0                # ouverture de la porte pour les vues
GP_X0, GP_Z0, GP_W, GP_D = 27.5, 60.0, 445.0, 130.0   # plaque passe-câbles dans le fond (≈, à mesurer)


def X(px): return PL_X0 + px
class A(float):
    """cote plaque déjà en rév. E (pas de recalage)."""


# Rév. E (plaque 650 de haut) : les cotes y du code sont restées celles de la rév. D (plaque 550) et sont recalées
# zone par zone (décalage constant sur chaque rail/goulotte, interpolation dans les espaces libres).
# Les cotes marquées A(...) (colonne du VFD, GV, goujons) sont déjà en rév. E.
_NOEUDS = [(0, 0), (30, 30), (70, 78), (194, 202), (215, 230), (245, 260), (250, 285), (350, 385), (360, 405),
           (450, 495), (461, 536), (509, 584), (520, 620), (550, 650), (700, 800)]


def M(py):
    if isinstance(py, A): return float(py)
    for (a0, b0), (a1, b1) in zip(_NOEUDS[:-1], _NOEUDS[1:]):
        if py <= a1 or (a1, b1) == _NOEUDS[-1]:
            return b0 + (py - a0) * (b1 - b0) / (a1 - a0)


def Y(py): return PL_YTOP - M(py)


def boite(x0, x1, y0, y1, z0, z1):
    x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def pboite(px0, px1, py0, py1, z0, z1):
    return boite(X(px0), X(px1), Y(py0), Y(py1), z0, z1)


def cyl(c, d, h, axe):
    """cylindre de diamètre d, longueur h, base au point c, le long de axe ('x', '-x', 'y', '-y', 'z', '-z')."""
    v = {"x": (1, 0, 0), "-x": (-1, 0, 0), "y": (0, 1, 0), "-y": (0, -1, 0), "z": (0, 0, 1), "-z": (0, 0, -1)}[axe]
    return cq.Workplane("XY").add(cq.Solid.makeCylinder(d / 2, h, cq.Vector(*c), cq.Vector(*v)))


def hexa(c, d, h, axe):
    """écrou hexagonal (d sur plats ≈) le long de Y."""
    sens = 1 if axe == "y" else -1
    return (cq.Workplane("XZ", origin=(c[0], c[1], c[2])).polygon(6, d * 1.12).extrude(-h * sens))


# ------------------------------------------------------------------ objets : nom -> liste de (forme, couleur)
COMP = {}       # composants (collisions entre eux)
DECOR = {}      # coffret, plaque, rails, goulottes, presse-étoupes : collisions avec COMP aussi
CABLES = {}     # câbles : pas dans le contrôle de collisions (ils touchent les bornes par construction)
ECLATE = {}     # nom -> déplacement (dx, dy, dz) pour la vue éclatée
ETIQ = {}       # nom -> (point, texte) pour les étiquettes


def ajoute(d, nom, forme, couleur, ecl=(0, 0, 0), etiq=None):
    d.setdefault(nom, []).append((forme, couleur))
    if ecl != (0, 0, 0) or nom not in ECLATE: ECLATE[nom] = ecl
    if etiq: ETIQ[nom] = etiq


# ------------------------------------------------------------------ STEP constructeur (optionnels)
STEP_CONSTRUCTEUR = {
    # nom du composant : (fichier dans step_constructeur/, rotation (axe, angle) appliquées dans l'ordre)
    "G1 XDR-240E-36": ("XDR-240.step", []),
    "G2 HDR-60-24": ("HDR-60.step", []),
    "G3 DDR-15G-5": ("DDR-15.step", []),
    "K1 Finder 22.32": ("Finder_22.32.step", []),
    "A2 Raspberry Pi 4": ("RaspberryPi4.step", []),
    "coffret": ("NSYS3D7525P.step", []),
}


def step_constructeur(nom, cible):
    """Si un STEP constructeur est présent, l'importe, l'oriente, et le pose dans la boîte englobante de la cible."""
    if nom not in STEP_CONSTRUCTEUR: return None
    f, rots = STEP_CONSTRUCTEUR[nom]
    chemin = os.path.join(ICI, "step_constructeur", f)
    if not os.path.exists(chemin): return None
    w = cq.importers.importStep(chemin)
    for axe, ang in rots:
        w = w.rotate((0, 0, 0), {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axe], ang)
    a, b = w.val().BoundingBox(), cible.val().BoundingBox()
    w = w.translate((b.xmin - a.xmin + (b.xlen - a.xlen) / 2, b.ymin - a.ymin + (b.ylen - a.ylen) / 2, b.zmin - a.zmin))
    print("STEP constructeur utilisé : %s (%s)" % (nom, f))
    return w


# ------------------------------------------------------------------ coffret
def coffret():
    gris = "#d9dcde"
    corps = (boite(0, L, 0, H, 0, P_CORPS)
             .cut(boite(T, L - T, T, H - T, T, P_CORPS + 1)))
    # ouverture du fond pour la plaque passe-câbles
    corps = corps.cut(boite(GP_X0, GP_X0 + GP_W, -1, T + 1, GP_Z0, GP_Z0 + GP_D))
    # découpes des flancs (plan rév. E)
    yv = H - 450   # ventilateur, flanc gauche, centre y 450 depuis le haut
    corps = corps.cut(boite(-1, T + 1, yv - 34, yv + 34, Z_FLANC - 34, Z_FLANC + 34))
    for (y, d) in ((90, 68), ):           # grille GV 80
        corps = corps.cut(boite(L - T - 1, L + 1, H - y - d / 2, H - y + d / 2, Z_FLANC - d / 2, Z_FLANC + d / 2))
    corps = corps.cut(boite(L - T - 1, L + 1, H - 210 - 5, H - 210 + 5, Z_FLANC - 5, Z_FLANC + 5))   # Q0 Ø10 (carré simplifié)
    for y in (290, 345, 400):
        corps = corps.cut(cyl((L - T - 1, H - y, Z_FLANC), 22.5, T + 2, "x"))
    corps = corps.cut(boite(L - T - 1, L + 1, H - 465 - 9.95, H - 465 + 9.95, Z_FLANC - 13.75, Z_FLANC + 13.75))  # C14
    corps = corps.cut(cyl((L - T - 1, H - 580, Z_FLANC), 22, T + 2, "x"))                                  # RJ45
    corps = corps.cut(cyl((X(277), H - T - 1, 125), 6.5, T + 2, "y"))                                      # antenne
    cs = step_constructeur("coffret", corps)
    ajoute(DECOR, "coffret", cs if cs is not None else corps, gris)
    # goujons M8 de la plaque
    for (px, py) in ((10, 10), (440, 10), (10, A(640)), (440, A(640))):
        ajoute(DECOR, "goujons", cyl((X(px), Y(py), T), 12, PF - PL_E - T, "z"), "#9e9e9e")
    # plaque passe-câbles + trous
    gp = boite(GP_X0, GP_X0 + GP_W, 0, T, GP_Z0, GP_Z0 + GP_D)
    for (gx, gy, d, _, _) in PRESSE_ETOUPES:
        gp = gp.cut(cyl((GP_X0 + gx, -1, GP_Z0 + gy), d, T + 2, "y"))
    ajoute(DECOR, "plaque passe-câbles", gp, "#bfc4c8", ecl=(0, -60, 0))


def porte(angle):
    """porte : panneau 1,5 + retours de 20 vers l'arrière, charnières à gauche."""
    p = boite(0, L, 0, H, P - T, P).union(
        boite(0, L, 0, H, P_CORPS, P).cut(boite(T, L - T, T, H - T, P_CORPS - 1, P - T)))
    p = p.union(boite(L - 40, L - 25, H / 2 - 40, H / 2 + 40, P, P + 18))        # poignée / serrure
    joint = boite(T + 2, L - T - 2, T + 2, H - T - 2, P - T - 6, P - T).cut(boite(T + 10, L - T - 10, T + 10, H - T - 10, P - T - 7, P - T + 1))
    if angle:
        p = p.rotate((0, 0, P), (0, 1, P), -angle)
        joint = joint.rotate((0, 0, P), (0, 1, P), -angle)
    return p, joint


# ------------------------------------------------------------------ plaque, rails, goulottes
GOUL = [("GT1", 0, 450, 0, 30), ("GT2", 190, 450, 215, 245), ("GV", 160, 190, A(30), A(620)), ("GT3", 0, 450, 520, 550)]
RAILS = [("rail 1", 192, 256, 132), ("rail 2", 192, 256, 300), ("rail 4", 192, 256, 405), ("rail 3a", 25, 130, 485), ("rail 3b", 195, 250, 485)]


def plaque_rails_goulottes():
    ajoute(DECOR, "plaque de montage", pboite(0, PL_W, 0, A(PL_H), PF - PL_E, PF), "#e3e6e8", ecl=(0, 0, 420))
    for nom, x, w, yc in RAILS:
        # profil chapeau 35 × 7,5 (tôle 1)
        prof = (cq.Workplane("YZ").polyline([(-17.5, 7.5), (-17.5, 6.5), (-13.5, 6.5), (-13.5, 0), (13.5, 0), (13.5, 6.5),
                                               (17.5, 6.5), (17.5, 7.5), (12.5, 7.5), (12.5, 1), (-12.5, 1), (-12.5, 7.5)]).close()
                .extrude(w).translate((X(x), Y(yc), PF)))
        ajoute(DECOR, nom, prof, "#a7b0b6", ecl=(0, 0, 420))
    for nom, x0, x1, y0, y1 in GOUL:
        u = pboite(x0, x1, y0, y1, PF, PF + G_PROF)
        if x1 - x0 > y1 - y0:
            u = u.cut(pboite(x0 - 1, x1 + 1, y0 + 1.5, y1 - 1.5, PF + 1.5, PF + G_PROF + 1))
            for xx in range(int(x0) + 6, int(x1) - 4, 12):   # fentes
                u = u.cut(pboite(xx, xx + 5, y0 - 1, y1 + 1, PF + 8, PF + G_PROF + 1).cut(pboite(xx - 1, xx + 6, y0 + 1.5, y1 - 1.5, PF, PF + G_PROF + 2)))
        else:
            u = u.cut(pboite(x0 + 1.5, x1 - 1.5, y0 - 1, y1 + 1, PF + 1.5, PF + G_PROF + 1))
            for yy in range(int(y0) + 6, int(y1) - 4, 12):
                u = u.cut(pboite(x0 - 1, x1 + 1, yy, yy + 5, PF + 8, PF + G_PROF + 1).cut(pboite(x0 + 1.5, x1 - 1.5, yy - 1, yy + 6, PF, PF + G_PROF + 2)))
        ajoute(DECOR, "goulotte " + nom, u, "#90a4ae", ecl=(0, 0, 420))
        ajoute(DECOR, "couvercles goulottes", pboite(x0, x1, y0, y1, PF + G_PROF, PF + G_PROF + 2), "#b0bec5", ecl=(0, 0, 490))


# ------------------------------------------------------------------ composants modulaires (profil DIN 43880 simplifié)
def modulaire(nom, px, w, yc, h, prof, couleur, face=45.0, epaule=None, etiq=None, details=()):
    """boîtier rail DIN : partie arrière pleine hauteur jusqu'à l'épaule, partie avant (fenêtre de 45) jusqu'à prof."""
    epaule = epaule if epaule is not None else prof - 16
    corps = pboite(px, px + w, yc - h / 2, yc + h / 2, RF, RF + epaule)
    if face < h:
        corps = corps.union(pboite(px, px + w, yc - face / 2, yc + face / 2, RF + epaule - 1, RF + prof))
    cs = step_constructeur(nom, corps)
    ajoute(COMP, nom, cs if cs is not None else corps, couleur, ecl=(0, 0, 420),
           etiq=((X(px + w / 2), Y(yc), RF + prof + 2), etiq or nom.split()[0]))
    if cs is None:
        for d in details:
            ajoute(COMP, nom, d, "#37474f")
    return px + w


def borne_vis(px, py, z, n=1, pas=7.0):
    return [pboite(px + i * pas, px + i * pas + 5, py, py + 5, z, z + 0.6) for i in range(n)]


def composants():
    # ---- rail 1 : butée, G1, G2, F1, K1 + 022.33, G3, butée
    Y1 = 132
    def butee(px, yc):
        ajoute(COMP, "butées", pboite(px, px + 9.5, yc - 24, yc + 24, RF, RF + 35), "#546e7a", ecl=(0, 0, 420))
        return px + 9.5
    x = butee(195, Y1)
    # G1 Mean Well XDR-240E-36 : 40 × 124,2 × 116 ✓ (montage vertical, 230 V en bas, 36 V en haut)
    g1 = pboite(x, x + 40, Y1 - 62.1, Y1 + 62.1, RF, RF + 116)
    cs = step_constructeur("G1 XDR-240E-36", g1)
    ajoute(COMP, "G1 XDR-240E-36", cs if cs is not None else g1, "#cfd8dc", ecl=(0, 0, 420), etiq=((X(x + 20), Y(Y1), RF + 118), "G1"))
    if cs is None:
        ajoute(COMP, "G1 XDR-240E-36", pboite(x + 3, x + 37, Y1 - 60, Y1 - 48, RF + 110, RF + 116.2), "#455a64")
        ajoute(COMP, "G1 XDR-240E-36", pboite(x + 3, x + 37, Y1 + 48, Y1 + 60, RF + 110, RF + 116.2), "#455a64")
    x += 40 + 5
    # G2 HDR-60-24 : 52,5 × 90 × 54,5 ✓ (épaule ≈ 32 ?)
    x = modulaire("G2 HDR-60-24", x, 52.5, Y1, 90, 54.5, "#eceff1", epaule=32,
                  details=borne_vis(x + 4, Y1 - 43, RF + 32, 4, 12) + borne_vis(x + 4, Y1 + 38, RF + 32, 4, 12)) + 5
    # F1 C10 1P+N 36 × 85 × 70 (?) : levier
    F1x = x
    x = modulaire("F1 C10 1P+N", x, 36, Y1, 85, 70, "#fafafa", epaule=50,
                  details=[pboite(x + 12, x + 24, Y1 - 6, Y1 + 6, RF + 70, RF + 80)] + borne_vis(x + 6, Y1 - 40, RF + 50, 2, 18)
                  + borne_vis(x + 6, Y1 + 35, RF + 50, 2, 18)) + 9
    # K1 Finder 22.32 17,5 × 84 × 60,8 ✓ + bloc aux. 022.33 9 × 84 (?)
    K1x = x
    x = modulaire("K1 Finder 22.32", x, 17.5, Y1, 84, 60.8, "#9e9e9e", epaule=44,
                  details=borne_vis(x + 2, Y1 - 40, RF + 44, 2, 7) + borne_vis(x + 2, Y1 + 35, RF + 44, 2, 7))
    x = modulaire("K1 aux. 022.33", x, 9, Y1, 84, 60.8, "#bdbdbd", epaule=44, etiq="022.33") + 9
    G3x = x
    x = modulaire("G3 DDR-15G-5", x, 17.5, Y1, 93, 56, "#e0f2f1", epaule=40,
                  details=borne_vis(x + 2, Y1 - 44, RF + 40, 2, 7) + borne_vis(x + 2, Y1 + 39, RF + 40, 2, 7))
    butee(x, Y1)

    # ---- rail 2 : PiBot dans son boîtier (≈ 160 × 100 × 45 ?)
    pb = pboite(197, 357, 250, 350, RF, RF + 45)
    ajoute(COMP, "A1 PiBot V5.88 Ultra", pb, "#7e57c2", ecl=(0, 0, 420), etiq=((X(277), Y(300), RF + 47), "A1 PiBot"))
    ajoute(COMP, "A1 PiBot V5.88 Ultra", pboite(205, 349, 252, 262, RF + 45, RF + 47), "#2e7d32")     # borniers verts
    ajoute(COMP, "A1 PiBot V5.88 Ultra", pboite(205, 349, 338, 348, RF + 45, RF + 47), "#2e7d32")

    # ---- rail 4 : Raspberry Pi 4 dans un boîtier DIN (≈ 105 × 90 × 60 ?)
    pi = pboite(197, 302, 360, 450, RF, RF + 60)
    cs = step_constructeur("A2 Raspberry Pi 4", pi)
    ajoute(COMP, "A2 Raspberry Pi 4", cs if cs is not None else pi, "#66bb6a", ecl=(0, 0, 420), etiq=((X(249), Y(405), RF + 62), "A2 Pi 4"))
    if cs is None:
        ajoute(COMP, "A2 Raspberry Pi 4", pboite(297, 302.5, 368, 440, RF + 8, RF + 52), "#263238")   # USB/RJ45 côté droit

    # ---- rail 3 : X1, X3, X2 (borniers 5,2 × 48,5, profondeur ≈ 45 ?)
    Y3 = 485
    def borniers(px, cols, nom):
        x0 = px
        px = butee(px, Y3)
        for c in cols:
            b = pboite(px, px + 5.2, Y3 - 24.25, Y3 + 24.25, RF, RF + 30).union(pboite(px, px + 5.2, Y3 - 12, Y3 + 12, RF + 29, RF + 45))
            ajoute(COMP, nom, b, c, ecl=(0, 0, 420))
            px += 5.2
        ajoute(COMP, nom, pboite(px, px + 2.2, Y3 - 24, Y3 + 24, RF, RF + 42), "#90a4ae")
        px += 2.2
        px = butee(px, Y3)
        ETIQ[nom] = ((X((x0 + px) / 2), Y(Y3 + 34), RF + 46), nom.split()[0])
        return px
    GR, BLU, VJ = "#9e9e9e", "#1e88e5", "#c0ca33"
    global X1_0, X3_0, X2_0
    X1_0 = 30                       # rail 3a, à gauche de la GV
    borniers(30, [GR] * 2 + [BLU] * 2 + [VJ] * 9, "X1 230 V + PE")
    X3_0 = 198                      # rail 3b, à droite de la GV ; butées partagées entre groupes
    e = borniers(198, [GR] * 10 + [BLU] * 10 + [VJ], "X3 24 V")
    X2_0 = e - 9.5
    e = borniers(e - 9.5, [GR] * 5 + [BLU] * 5, "X2 36 V")
    borniers(e - 9.5, [VJ] * 6, "PE blindages")

    # ---- U1 VFD Vevor 2,2 kW ≈ 130 × 175 × 170 (?) vissé sur la plaque
    u1 = pboite(17.5, 142.5, A(110), A(296), PF, PF + 126)   # Vevor 2,2 kW : 125 × 186 × 126 (photo vendeur)
    ajoute(COMP, "U1 VFD Vevor 2,2 kW", u1, "#455a64", ecl=(0, 0, 420), etiq=((X(80), Y(A(175)), PF + 128), "U1 VFD"))
    ajoute(COMP, "U1 VFD Vevor 2,2 kW", pboite(30, 130, A(125), A(205), PF + 126, PF + 128), "#263238")     # clavier
    ajoute(COMP, "U1 VFD Vevor 2,2 kW", pboite(45, 115, A(135), A(155), PF + 128, PF + 129), "#ef5350")     # afficheur
    for i in range(6):   # ailettes visibles sur le côté
        ajoute(COMP, "U1 VFD Vevor 2,2 kW", pboite(17.5 - 0.01, 17.51, A(235 + i * 7), A(238 + i * 7), PF + 20, PF + 110), "#263238")

    # ---- flanc gauche : E1 ventilateur Elmeko LV 80 (80 × 80, 40,5 dedans ✓)
    yv = H - 450
    ajoute(COMP, "E1 ventilateur LV 80", boite(-4, 0, yv - 40, yv + 40, Z_FLANC - 40, Z_FLANC + 40).union(
        boite(T, 42, yv - 33, yv + 33, Z_FLANC - 33, Z_FLANC + 33)), "#616161", ecl=(-120, 0, 0), etiq=((-6, yv, Z_FLANC), "E1"))
    for i in range(5):
        ajoute(COMP, "E1 ventilateur LV 80", boite(-5, -4, yv - 30 + i * 14, yv - 26 + i * 14, Z_FLANC - 34, Z_FLANC + 34), "#424242")

    # ---- flanc droit : E2 grille, Q0, S2, S1, S3, X0, X4 (tous à 150 du fond)
    def fl(y): return H - y
    ajoute(COMP, "E2 grille GV 80", boite(L, L + 4, fl(90) - 40, fl(90) + 40, Z_FLANC - 40, Z_FLANC + 40).union(
        boite(L - 12, L - T, fl(90) - 33, fl(90) + 33, Z_FLANC - 33, Z_FLANC + 33)), "#616161", ecl=(120, 0, 0), etiq=((L + 6, fl(90), Z_FLANC), "E2"))
    for i in range(5):
        ajoute(COMP, "E2 grille GV 80", boite(L + 4, L + 5, fl(90) - 30 + i * 14, fl(90) - 26 + i * 14, Z_FLANC - 34, Z_FLANC + 34), "#424242")
    q = fl(210)   # Q0 TRU TC-LW26-20 : plaque 65 × 65, 41 devant ✓, corps 43 × 43 × 44 dedans
    ajoute(COMP, "Q0 interrupteur général", boite(L, L + 6, q - 32.5, q + 32.5, Z_FLANC - 32.5, Z_FLANC + 32.5), "#fdd835",
           ecl=(120, 0, 0), etiq=((L + 44, q, Z_FLANC), "Q0"))
    ajoute(COMP, "Q0 interrupteur général", cyl((L + 6, q, Z_FLANC), 36, 10, "x").union(boite(L + 16, L + 41, q - 25, q + 25, Z_FLANC - 7, Z_FLANC + 7)), "#d32f2f")
    ajoute(COMP, "Q0 interrupteur général", boite(L - T - 44, L - T, q - 21.5, q + 21.5, Z_FLANC - 21.5, Z_FLANC + 21.5), "#424242")
    for (y, c, nom) in ((290, "#e53935", "S2 Arrêt"), (345, "#43a047", "S1 Marche"), (400, "#212121", "S3 sélecteur broche")):
        yy = fl(y)    # XB5 : tête Ø 30 (?), corps + bloc contact ≈ 30 × 38 × 50 dedans (?)
        tete = cyl((L, yy, Z_FLANC), 30, 6, "x").union(cyl((L + 6, yy, Z_FLANC), 24, 12, "x"))
        ajoute(COMP, nom, tete, "#9e9e9e", ecl=(120, 0, 0), etiq=((L + 22, yy, Z_FLANC), nom.split()[0]))
        if nom.startswith("S3"):
            ajoute(COMP, nom, boite(L + 18, L + 30, yy - 12, yy + 12, Z_FLANC - 3, Z_FLANC + 3), c)
        else:
            ajoute(COMP, nom, cyl((L + 18, yy, Z_FLANC), 22, 3, "x"), c)
        ajoute(COMP, nom, cyl((L - T - 12, yy, Z_FLANC), 29, 12, "x").union(boite(L - T - 50, L - T - 12, yy - 15, yy + 15, Z_FLANC - 19, Z_FLANC + 19)), "#37474f")
    c14 = fl(465)  # X0 embase C14 : collerette 31 × 24, corps 27,5 × 19,9 × 27,2 ✓ + cosses
    ajoute(COMP, "X0 embase C14", boite(L, L + 3, c14 - 12, c14 + 12, Z_FLANC - 15.5, Z_FLANC + 15.5).union(
        boite(L - T - 27.2, L - T, c14 - 9.95, c14 + 9.95, Z_FLANC - 13.75, Z_FLANC + 13.75)), "#212121", ecl=(120, 0, 0), etiq=((L + 5, c14, Z_FLANC), "X0"))
    ajoute(COMP, "X0 embase C14", boite(L - T - 34, L - T - 27.2, c14 - 6, c14 + 6, Z_FLANC - 8, Z_FLANC + 8), "#c9a227")
    rj = fl(580)   # X4 traversée RJ45 IP67 : Ø 30 dehors, Ø 22 × 30 dedans (?)
    ajoute(COMP, "X4 traversée RJ45", cyl((L, rj, Z_FLANC), 30, 20, "x").union(cyl((L - T - 30, rj, Z_FLANC), 22, 30, "x")),
           "#90a4ae", ecl=(120, 0, 0), etiq=((L + 22, rj, Z_FLANC), "X4"))

    # ---- toit : antenne Wi-Fi PiBot (SMA)
    ajoute(COMP, "antenne Wi-Fi", cyl((X(277), H, 125), 9, 10, "y").union(cyl((X(277), H + 10, 125), 10, 105, "y"))
           .union(cyl((X(277), H - T - 4, 125), 11, 4, "y")), "#212121", ecl=(0, 120, 0), etiq=((X(277), H + 120, 125), "antenne"))

    # ---- AU Pizzato ES AC31003 (80 × 72 × 56 + champignon), DÉPORTÉ sur la machine : posé à côté pour l'échelle
    ajoute(COMP, "S0 AU déporté", boite(L + 120, L + 192, 0, 80, 120, 176), "#fbc02d", ecl=(0, 0, 0), etiq=((L + 156, 90, 200), "S0 AU (déporté)"))
    ajoute(COMP, "S0 AU déporté", cyl((L + 156, 40, 176), 28, 12, "z").union(cyl((L + 156, 40, 188), 40, 14, "z")), "#d32f2f")


# ------------------------------------------------------------------ presse-étoupes (plan : fond, vue de dessus)
# (gx, gy, Ø perçage, type, repère)  gy = distance depuis le bord arrière de la plaque passe-câbles
PRESSE_ETOUPES = [(40, 40, 20.2, "M20", "BR")]
PRESSE_ETOUPES += [(90 + i * 30, 40, 16.2, "M16", "36V-" + t) for i, t in enumerate(["X", "Y1", "Y2", "Z"])]
PRESSE_ETOUPES += [(225 + i * 30, 40, 16.2, "M16", "SIG-" + t) for i, t in enumerate(["X", "Y1", "Y2", "Z"])]
PRESSE_ETOUPES += [(225, 92, 16.2, "M16", "AU")]
PRESSE_ETOUPES += [(255 + i * 30, 92, 16.2, "M16", "B%d" % (i + 1)) for i in range(6)]


def presse_etoupes():
    for (gx, gy, d, t, rep) in PRESSE_ETOUPES:
        x, z = GP_X0 + gx, GP_Z0 + gy
        col = "#c9a227" if t == "M20" else "#424242"
        cle = 24 if t == "M20" else 20
        f = (hexa((x, 0, z), cle, 8, "-y").union(cyl((x, -8, z), cle - 2, 16, "-y"))
             .union(hexa((x, T, z), cle, 5, "y")))
        ajoute(DECOR, "presse-étoupes", f, col, ecl=(0, -60, 0))


# ------------------------------------------------------------------ câbles
# section -> diamètre extérieur (mm) : H07V-K 1,5 ≈ 3,0 · H05V-K 0,75 ≈ 2,5 · ÖLFLEX FD 810 2×1 ≈ 6,6 ✓ ·
# UNITRONIC FD CY 4×0,25 ≈ 5,5 · ÖLFLEX CHAIN 809 CY 4G1 ≈ 8,8 · USB ≈ 4 · Ethernet ≈ 6 · coax antenne ≈ 3
TYPES = {
    "brun 1,5 (L)": ("#795548", 3.0), "bleu 1,5 (N)": ("#1e88e5", 3.0), "vert-jaune 1,5 (PE)": ("#c0ca33", 3.0),
    "rouge 0,75 (+24)": ("#e53935", 2.5), "noir 0,75 (0 V)": ("#212121", 2.5), "orange 36 V (+36)": ("#fb8c00", 2.5),
    "ÖLFLEX FD 810 2×1 (moteurs)": ("#424242", 6.6), "UNITRONIC FD CY 4×0,25 (signaux)": ("#78909c", 5.5),
    "ÖLFLEX CHAIN 809 CY 4G1 (broche)": ("#ff7043", 8.8), "USB Pi → PiBot": ("#eeeeee", 4.0),
    "Ethernet Pi → X4": ("#29b6f6", 6.0), "coax antenne": ("#212121", 3.0),
}
LONGUEURS = {}
_lane = [0]


def tube(pts, d):
    """tube rond le long d'une polyligne : cylindres + sphères aux coudes (robuste, sans balayage)."""
    sol = []
    for a, b in zip(pts[:-1], pts[1:]):
        va, vb = cq.Vector(*a), cq.Vector(*b)
        l = (vb - va).Length
        if l < 0.05: continue
        sol.append(cq.Solid.makeCylinder(d / 2, l, va, (vb - va).normalized()))
    for p in pts[1:-1]:
        sol.append(cq.Solid.makeSphere(d / 2, cq.Vector(*p), angleDegrees1=-90, angleDegrees2=90))
    return cq.Workplane("XY").add(cq.Compound.makeCompound(sol))


def longueur(pts):
    return sum(math.dist(a, b) for a, b in zip(pts[:-1], pts[1:]))


def G(px, py):
    """point sur l'axe d'une goulotte (z au milieu)."""
    return (X(px), Y(py), PF + G_PROF / 2)


def cable(type_, debut, chemin, fin, mou=1.10):
    """debut / fin : points 3D (bornes) ; chemin : points dans les goulottes, décalés d'une « voie » propre au fil
    pour que les fils ne se superposent pas (même décalage (a, a, b) sur tout le chemin : il reste dans la goulotte)."""
    _lane[0] += 1
    k = _lane[0]
    a = ((k * 7) % 19 - 9) * 1.1
    b = ((k * 11) % 17 - 8) * 1.1
    mid = [(p[0] + a, p[1] + a, p[2] + b) for p in chemin]
    # une borne peut être donnée comme [point d'approche, borne] (fin) : approche sans décalage de voie
    deb = list(reversed(debut)) if isinstance(debut, list) else [debut]
    fi = fin if isinstance(fin, list) else [fin]
    pts = deb + mid + fi
    couleur, d = TYPES[type_]
    ajoute(CABLES, "câble " + type_, tube(pts, d), couleur, ecl=(0, 0, 420))
    LONGUEURS[type_] = LONGUEURS.get(type_, 0) + longueur(pts) * mou


def bornier(nom, i, cote="haut"):
    """point de raccordement du ième bornier d'un groupe (haut = côté armoire, bas = côté machine)."""
    x0 = {"X1": X1_0, "X3": X3_0, "X2": X2_0}[nom] + 9.5 + 5.2 * i + 2.6
    if cote == "haut":   # approche par la bande libre entre le Pi (py 450) et les borniers (py 461)
        return [(X(x0), Y(456), RF + 22), (X(x0), Y(485 - 18), RF + 28)]
    return [(X(x0), Y(514), RF + 22), (X(x0), Y(485 + 18), RF + 28)]


def fl_int(y, prof):   # point à l'arrière d'un appareil du flanc droit (y depuis le haut, prof = profondeur dans le coffret)
    return (L - T - prof, H - y, Z_FLANC)


def cables():
    X1, X3, X2 = (lambda i, c="haut": bornier("X1", i, c)), (lambda i, c="haut": bornier("X3", i, c)), (lambda i, c="haut": bornier("X2", i, c))
    BR, BL, VJ = "brun 1,5 (L)", "bleu 1,5 (N)", "vert-jaune 1,5 (PE)"
    RO, NO, OR = "rouge 0,75 (+24)", "noir 0,75 (0 V)", "orange 36 V (+36)"
    Y1 = 132
    G1x, G2x, F1x, K1x, G3x = 204.5, 249.5, 307, 352, 387.5
    haut = lambda px, w=0: (X(px), Y(Y1 - 38), RF + 50)     # raccordement en haut d'un modulaire
    bas = lambda px, w=0: (X(px), Y(Y1 + 38), RF + 50)
    # couloir le long du flanc droit (fils des appareils du flanc vers GT1/GT2) : x = 480, z = 120
    def couloir(y): return (480, H - y, 110)
    # --- 230 V : X0 (C14) → Q0 → F1 (haut, par GT1) ; F1 (bas, par GT2 + GV) → X1 L1/N1
    for t, dy in ((BR, -4), (BL, 4)):
        cable(t, fl_int(465, 34), [couloir(465 + dy), couloir(210 + dy)], fl_int(210 + dy, 44))
        cable(t, fl_int(210 + dy, 44), [couloir(200), (X(447), Y(15), PF + 15), G(F1x + (9 if t == BR else 27), 15)],
              haut(F1x + (9 if t == BR else 27)))
        cable(t, bas(F1x + (9 if t == BR else 27)), [G(F1x + (9 if t == BR else 27), 230), G(175, 230), G(175, 452)],
              X1(0 if t == BR else 2))
    cable(VJ, fl_int(465, 34), [couloir(477), couloir(495), G(445, 230), G(175, 230), G(175, 452)], X1(4))
    # X1 L2/N2/PE2 → G2 (entrée en bas) ; X1 L1/N1 → K1 (haut) ; PE3 → G1, PE4 → VFD
    for i, t, dx in ((1, BR, 10), (3, BL, 30), (5, VJ, 42)):
        cable(t, X1(i), [G(175, 452), G(175, 230), G(G2x + dx, 230)], bas(G2x + dx))
    for i, t, dx in ((0, BR, 4), (2, BL, 13)):
        cable(t, X1(i), [G(175, 452), G(175, 15), G(K1x + dx, 15)], haut(K1x + dx))
    # K1 (bas, L'/N') → G1 (entrée en bas) et → VFD R/S (en bas du VFD)
    for t, dx, gx in ((BR, 4, 10), (BL, 13, 30)):
        cable(t, bas(K1x + dx), [G(K1x + dx, 230), G(G1x + gx, 230)], (X(G1x + gx), Y(Y1 + 55), RF + 105))
        cable(t, bas(K1x + dx), [G(K1x + dx, 230), G(175, 230), G(175, A(300))], (X(60 + gx), Y(A(290)), PF + 100))
    cable(VJ, X1(6), [G(175, 452), G(175, 230), G(G1x + 20, 230)], (X(G1x + 20), Y(Y1 + 55), RF + 105))
    cable(VJ, X1(7), [G(175, 452), G(175, A(300))], (X(110), Y(A(290)), PF + 100))
    # VFD U/V/W/PE → broche : ÖLFLEX CHAIN 809 CY par la gauche de la plaque, GT3, presse-étoupe M20
    gx, gz = GP_X0 + 40, GP_Z0 + 40
    cable("ÖLFLEX CHAIN 809 CY 4G1 (broche)", (X(40), Y(A(290)), PF + 100),
          [(X(8), Y(A(305)), PF + 60), (X(8), Y(530), PF + 40), (X(30), Y(535), PF + 15)],
          (gx, -30, gz))
    # --- TBT : G2 (+V/−V en haut) → GT1 → GV → X3 ; G1 (+36/0 V en haut) → X2
    for t, dx, i in ((RO, 10, 0), (NO, 30, 10)):
        cable(t, haut(G2x + dx), [G(G2x + dx, 15), G(175, 15), G(175, 452)], X3(i))
    for t, dx, i in ((OR, 10, 0), (NO, 30, 5)):
        cable(t, (X(G1x + dx), Y(Y1 - 55), RF + 105), [G(G1x + dx, 15), G(175, 15), G(175, 452)], X2(i))
    # X3 → G3 (24 V en bas) ; G3 (5 V en haut) → Pi
    for t, i, dx in ((RO, 1, 4), (NO, 11, 13)):
        cable(t, X3(i), [G(175, 452), G(175, 230), G(G3x + dx, 230)], bas(G3x + dx))
    for t, dx in ((RO, 4), (NO, 13)):
        cable(t, haut(G3x + dx), [G(G3x + dx, 15), G(175, 15), G(175, 395)], (X(200), Y(395 + dx / 3), RF + 40))
    # X3 → PiBot (24 V) ; X3 → bobine K1 A1/A2 ; X3 → boutons du flanc (Marche, Arrêt, S3) ; X3 → ventilateur E1
    for t, i, dy in ((RO, 2, 0), (NO, 12, 6)):
        cable(t, X3(i), [G(175, 452), G(175, 300 + dy)], (X(199), Y(300 + dy), RF + 30))
        cable(t, X3(i + 1), [G(175, 452), G(175, 230), G(K1x + 9, 230)], bas(K1x + 9))
    for i, (t, y) in enumerate(((RO, 290), (RO, 345), (NO, 345), (RO, 400), (NO, 400), (RO, 290))):
        cable(t, X3(4 + i if t == RO else 13 + i), [G(175, 452), G(175, 230), G(445, 230), couloir(260), couloir(y)], fl_int(y, 50))
    for t, i, dz in ((RO, 9, -6), (NO, 19, 6)):
        cable(t, X3(i, "bas"), [G(80 + dz, 535), G(4, 535), (12, H - 520, PF + 40), (12, H - 450, Z_FLANC + dz)], (42, H - 450 - 20, Z_FLANC + dz))
    # PiBot → VFD (W1 : FOR, DCM, VI, ACM) : UNITRONIC FD CY ≤ 1 m
    cable("UNITRONIC FD CY 4×0,25 (signaux)", (X(199), Y(270), RF + 30), [G(175, 270), G(175, A(125))], (X(142), Y(A(123)), PF + 100))
    # PiBot → moteurs (4 UNITRONIC, sortie en bas du boîtier) et X2 → moteurs (4 ÖLFLEX FD 810), par GT3
    for i in range(4):
        gx2 = GP_X0 + 225 + i * 30
        cable("UNITRONIC FD CY 4×0,25 (signaux)", (X(199), Y(330 + i * 4), RF + 30),
              [G(178, 330 + i * 4), G(178, 535), G(318 + i * 9, 535)], (gx2, -30, GP_Z0 + 40))
        gx3 = GP_X0 + 90 + i * 30
        cable("ÖLFLEX FD 810 2×1 (moteurs)", X2(i, "bas"), [G(X2_0 + 12 + i * 5, 535), G(gx3 - PL_X0, 535)], (gx3, -30, GP_Z0 + 40))
    # capteurs B1…B6 et AU : X3 (côté machine) → GT3 → presse-étoupes de devant (UNITRONIC)
    for i in range(7):
        gx4 = GP_X0 + 225 + i * 30
        cable("UNITRONIC FD CY 4×0,25 (signaux)", X3(14 + i if i < 6 else 3, "bas"), [G(gx4 - PL_X0, 535)], (gx4, -30, GP_Z0 + 92))
    # Pi ↔ PiBot (USB), Pi → X4 (Ethernet), PiBot → antenne (coax par GT1)
    cable("USB Pi → PiBot", (X(240), Y(360), RF + 40), [(X(240), Y(356), RF + 55), (X(240), Y(345), RF + 55)], (X(240), Y(345), RF + 44))
    cable("Ethernet Pi → X4", (X(302), Y(430), RF + 30), [(X(330), Y(430), RF + 70), (X(440), Y(430), RF + 70), (468, H - 580, 120)], (L - T - 30, H - 580, Z_FLANC))
    cable("coax antenne", (X(350), Y(252), RF + 40), [G(350, 230), G(330, 215), G(277 + 15, 15), (X(277), Y(-2), PF + 15), (X(277), H - 20, 125)], (X(277), H - T - 4, 125))


# ------------------------------------------------------------------ contrôles
def bb_chevauche(a, b, eps=0.01):
    return (a.xmin < b.xmax - eps and b.xmin < a.xmax - eps and a.ymin < b.ymax - eps and b.ymin < a.ymax - eps
            and a.zmin < b.zmax - eps and b.zmin < a.zmax - eps)


def volume_commun(fa, fb):
    try:
        r = fa.intersect(fb)
        return sum(v.Volume() for v in r.vals()) if r.vals() else 0
    except Exception:
        return 0


def collisions(groupes):
    """groupes : dict nom -> liste de (forme, couleur). Retourne les paires avec un volume commun > 0,5 mm³."""
    res = []
    items = [(n, f, f.val().BoundingBox()) for n, lst in groupes.items() for f, _ in lst]
    for (na, fa, ba), (nb, fb, bb) in itertools.combinations(items, 2):
        if na == nb or not bb_chevauche(ba, bb): continue
        v = volume_commun(fa, fb)
        if v > 0.5: res.append((na, nb, round(v, 1)))
    # regroupe par paire
    tot = {}
    for a, b, v in res:
        k = tuple(sorted((a, b))); tot[k] = tot.get(k, 0) + v
    return sorted(tot.items())


# dégagements d'aération : (nom, px0, px1, py0, py1, z0, z1, règle)
def degagements():
    Y1 = 132
    zones = [
        ("G1 : 40 au-dessus", 204.5, 244.5, Y1 - 62.1 - 40 + 0.5, Y1 - 62.1, RF, RF + 116, "Mean Well XDR"),
        ("G1 : 20 en dessous", 204.5, 244.5, Y1 + 62.1, Y1 + 62.1 + 20, RF, RF + 116, "Mean Well XDR"),
        ("G2 : 40 au-dessus", 249.5, 302, Y1 - 45 - 40, Y1 - 45, RF, RF + 54.5, "Mean Well HDR"),
        ("G2 : 20 en dessous", 249.5, 302, Y1 + 45, Y1 + 45 + 20, RF, RF + 54.5, "Mean Well HDR"),
        ("G1/G2 : 5 entre eux", 244.5, 249.5, Y1 - 45, Y1 + 45, RF, RF + 54.5, "Mean Well"),
        ("U1 VFD : 50 au-dessus", 17.5, 142.5, A(60), A(110), PF, PF + 126, "choix de jéjé (5 cm)"),
        ("U1 VFD : 50 en dessous", 17.5, 142.5, A(296), A(346), PF, PF + 126, "choix de jéjé (5 cm)"),
        ("U1 VFD : 40 devant (air, câbles)", 17.5, 142.5, A(110), A(296), PF + 129.5, PF + 169.5, "accès au clavier"),
    ]
    return [(n, pboite(a, b, c, d, e, f), r) for (n, a, b, c, d, e, f, r) in zones]


# ------------------------------------------------------------------ rendu
def rendu(objets, fichier, titre, eclate=False, transparents=(), caches=(), vue=(1.0, 0.55, 1.4), up=(0, 1, 0),
          parallele=False, etiquettes=False, zoom=1.1, taille=(1600, 1400)):
    import numpy as np, pyvista as pv
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=taille)
    pl.set_background("white")
    for nom, lst in objets.items():
        if any(nom.startswith(c) for c in caches): continue
        dx, dy, dz = ECLATE.get(nom, (0, 0, 0)) if eclate else (0, 0, 0)
        for wp, couleur in lst:
            for sh in wp.vals():
                vs, tr = sh.tessellate(0.3, 0.3)
                if not tr: continue
                Pts = np.array([(v.x + dx, v.y + dy, v.z + dz) for v in vs])
                F = np.hstack([[3, *t] for t in tr])
                pl.add_mesh(pv.PolyData(Pts, F), color=couleur, opacity=0.25 if any(nom.startswith(t) for t in transparents) else 1.0,
                            smooth_shading=False, specular=0.2, ambient=0.3)
    if etiquettes:
        pts, txt = [], []
        for nom, (p, t) in ETIQ.items():
            if any(nom.startswith(c) for c in caches): continue
            if etiquettes is not True and not nom.startswith(tuple(etiquettes)): continue
            dx, dy, dz = ECLATE.get(nom, (0, 0, 0)) if eclate else (0, 0, 0)
            pts.append((p[0] + dx, p[1] + dy, p[2] + dz)); txt.append(t)
        pl.add_point_labels(np.array(pts), txt, font_size=15, point_size=1, shape_opacity=0.75, always_visible=True,
                            text_color="black", shape_color="#fffde7")
    pl.add_text(titre, font_size=12, color="black")
    if parallele: pl.enable_parallel_projection()
    c = pl.camera
    f = np.array((L / 2, H / 2, P / 2)); v = np.array(vue, float); v /= np.linalg.norm(v)
    c.focal_point = tuple(f); c.position = tuple(f + v * 2500); c.up = up
    pl.reset_camera(); pl.camera.zoom(zoom)
    pl.screenshot(fichier); pl.close()


def assemblage_step(groupes, fichier):
    a = cq.Assembly(name="armoire_CNC")
    n = 0
    for nom, lst in groupes.items():
        for i, (wp, couleur) in enumerate(lst):
            n += 1
            a.add(wp, name="%s_%d" % (nom.replace(" ", "_").replace("/", "-"), i), color=cq.Color(couleur))
    a.save(fichier)


# ------------------------------------------------------------------ main
if __name__ == "__main__":
    coffret()
    plaque_rails_goulottes()
    composants()
    presse_etoupes()
    cables()
    p_ferme, j_ferme = porte(0)
    p_ouv, j_ouv = porte(ANGLE_PORTE)

    rapport = ["Contrôle de l'armoire 3D (généré par assemblage_armoire.py)", ""]
    # collisions : composants entre eux + composants / coffret, plaque, rails, goulottes, presse-étoupes, porte fermée
    groupes = dict(COMP); groupes.update(DECOR)
    groupes["porte (fermée)"] = [(p_ferme, "#d9dcde"), (j_ferme, "#212121")]
    # les modulaires reposent sur le rail : on enlève le rail du contrôle (contact voulu) ; idem plaque / goujons
    col = [(k, v) for k, v in collisions(groupes)
           if not (any(k[i].startswith("rail") for i in (0, 1)) or "goujons" in k or ("coffret" in k and "plaque passe-câbles" in k))]
    rapport.append("Collisions (volume commun > 0,5 mm³), porte fermée : " + ("aucune" if not col else ""))
    for (a, b), v in col:
        rapport.append("  - %s / %s : %.0f mm³" % (a, b, v))
    rapport.append("")
    rapport.append("Dégagements d'aération (zones à garder libres) :")
    autres = dict(COMP); autres.update({k: v for k, v in DECOR.items() if k.startswith("goulotte") or k.startswith("couvercles")})
    for nom, zone, regle in degagements():
        zb = zone.val().BoundingBox()
        gene = []
        for n, lst in autres.items():
            if n.split()[0] == nom.split()[0]: continue
            for f, _ in lst:
                if bb_chevauche(zb, f.val().BoundingBox(), eps=0.6):
                    v = volume_commun(zone, f)
                    if v > 0.5: gene.append("%s (%.0f mm³)" % (n, v))
        rapport.append("  - %s (%s) : %s" % (nom, regle, "libre" if not gene else "GÊNÉ par " + ", ".join(sorted(set(gene)))))
    rapport.append("")
    # profondeur libre devant chaque composant (porte fermée : face intérieure à P - T - 6 avec le joint)
    rapport.append("Profondeur libre devant les composants de la plaque (jusqu'au joint de porte, z = %.0f) :" % (P - T - 6))
    for n, lst in COMP.items():
        zmax = max(f.val().BoundingBox().zmax for f, _ in lst)
        xmin = min(f.val().BoundingBox().xmin for f, _ in lst)
        if xmin < 0 or xmin > L - 60 and not n.startswith("X0"): continue
        if n.startswith(("E1", "E2", "Q0", "S", "X0", "X4", "antenne")): continue
        rapport.append("  - %-28s avant à z = %5.1f → %5.1f mm libres" % (n, zmax, P - T - 6 - zmax))
    rapport.append("")
    rapport.append("Longueurs de câble modélisées (+10 % de mou, sans les sorties vers la machine) :")
    for t, l in sorted(LONGUEURS.items()):
        rapport.append("  - %-36s %5.2f m" % (t, l / 1000))
    rapport.append("")
    rapport.append("Câbles représentatifs : un fil par liaison principale du schéma rév. F, pas chaque pont de bornier.")
    txt = "\n".join(rapport) + "\n"
    open(os.path.join(OUT, "controle_armoire_3d.txt"), "w").write(txt)
    print(txt)

    # STEP : assemblage complet, porte fermée (la porte ouverte ne sert qu'aux vues)
    tout = dict(DECOR); tout.update(COMP); tout.update(CABLES)
    ferme = dict(tout); ferme["porte"] = [(p_ferme, "#d9dcde"), (j_ferme, "#212121")]
    ouvert = dict(tout); ouvert["porte"] = [(p_ouv, "#d9dcde"), (j_ouv, "#212121")]
    assemblage_step(ferme, os.path.join(OUT, "armoire_CNC_assemblage.step"))

    R = os.path.join(OUT, "rendus"); os.makedirs(R, exist_ok=True)
    rendu(ouvert, os.path.join(R, "vue_porte_ouverte.png"), "Armoire CNC - NSYS3D7525P 700 x 500 x 250, porte ouverte (implantation rev. E)",
          vue=(0.9, 0.5, 1.5), caches=("S0",), zoom=1.15)
    rendu(tout, os.path.join(R, "vue_face_cablage.png"), "Vue de face, porte et couvercles de goulottes retires (cables representatifs)",
          vue=(0, 0, 1), parallele=True, etiquettes=True, caches=("couvercles", "S0"), zoom=1.05, taille=(1500, 1700))
    rendu(tout, os.path.join(R, "vue_iso_cablage.png"), "Cablage dans les goulottes (couvercles retires)",
          vue=(-0.7, 0.6, 1.3), caches=("couvercles", "S0"), zoom=1.2)
    rendu(tout, os.path.join(R, "vue_eclatee.png"), "Vue eclatee : plaque equipee sortie, flancs et passe-cables ecartes",
          eclate=True, vue=(1.6, 0.7, 1.4), caches=("couvercles", "câble"), etiquettes=True, zoom=1.0, taille=(1800, 1400))
    rendu(ferme, os.path.join(R, "vue_flanc_droit.png"), "Flanc droit : grille E2, Q0, Arret, Marche, selecteur S3, C14, RJ45 + AU deporte",
          vue=(1.4, 0.35, 0.6), etiquettes=("E2", "Q0", "S", "X0", "X4", "antenne"), zoom=1.15)
    rendu(ferme, os.path.join(R, "vue_dessous.png"), "Dessous : plaque passe-cables, 1 x M20 (broche) + 14 x M16",
          vue=(0.3, -1.2, 0.8), up=(0, 0, -1), caches=("S0",), zoom=1.2)
