#!/usr/bin/env python3
"""Modèle 3D du bâti (base + axe Y + portique en contexte) de la CNC Teys Cocset,
avec TOUS les écrous en T à glisser avant de fermer le cadre, en couleur.

Sortie : STEP d'assemblage (noms + couleurs, s'ouvre dans Fusion 360) + contrôle.

Repère de travail = repère des STEP JLCCNC du dépôt (mecanique/jlccnc/) :
  x : le long des rails Y (0 = avant, face de MP-001 ; 900 = arrière, MP-003)
  y : en travers (0..80 = côté droit, 620..700 = côté gauche ; y<0 = extérieur droit)
  z : vertical (0 = dessus des profilés à plat et des traverses)
À l'export, tout est tourné pour que dans Fusion : X = axe X machine (droite +),
Y = axe Y machine (arrière +), Z = haut, origine au centre du bâti, Z=0 sous les profilés.

Usage : python3 bati_3d.py <dossier mecanique/jlccnc> <dossier de sortie>
"""
import sys, os, math, json
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jlc_models as jlc

JLC = sys.argv[1] if len(sys.argv) > 1 else "../../jlccnc"
OUT = sys.argv[2] if len(sys.argv) > 2 else ".."

# ---------------------------------------------------------------- cotes
L_SIDE = 900.0          # profilés 40x80 des côtés
W_BASE = 700.0          # hors-tout en travers
X_CROSS = [(0, "AV extrémité"), (290, "centrale AV"), (570, "centrale AR"), (860, "AR extrémité")]
X_M6x85 = [300, 320, 580, 600]          # trous fraisés des profilés à plat (code A300 B20 C260 D20)
X_TPDD = [150, 450, 750]                # centres des plaques TPDD (≈ manuel fig. 7, à ±50 près)
X_FIX = [50, 530, 850]                  # équerres de fixation sur le plateau (fork)
X_MARTYR = [150, 450, 750]              # vis M5 du martyr dans le rebord (plan_martyr)
X_GANTRY = 400.0                        # position du portique pour le modèle (course ≈ 520)
RAIL_E, RAIL_P, RAIL_N = 30.0, 60.0, 15 # rail 898 : E30, pas 60, 15 trous
RAIL_X0 = 1.0
RAIL_Y = 10.0                           # axe du rail Y = rainure EXTÉRIEURE du dessus du profilé debout
SCREW_Y = -46.5; SCREW_Z = 70.0         # axe vis à billes Y (trous de MP-003 / MP-009)

# ---------------------------------------------------------------- couleurs
C = {
    "alu": cq.Color(0.78, 0.80, 0.83),
    "plaque": cq.Color(0.35, 0.55, 0.85),
    "inox": cq.Color(0.60, 0.62, 0.65),
    "rail": cq.Color(0.25, 0.25, 0.28),
    "patin": cq.Color(0.15, 0.35, 0.60),
    "vis_bille": cq.Color(0.55, 0.55, 0.50),
    "M4_rail": cq.Color(1.0, 0.85, 0.0),       # jaune
    "M5_manuel": cq.Color(1.0, 0.50, 0.0),     # orange
    "M5_fixation": cq.Color(0.90, 0.05, 0.05), # rouge
    "M5_martyr": cq.Color(0.10, 0.70, 0.20),   # vert
    "M5_capteur": cq.Color(0.85, 0.10, 0.85),  # magenta
    "M5_reserve": cq.Color(0.0, 0.80, 0.90),   # cyan
    "equerre": cq.Color(0.45, 0.45, 0.45),
    "M6_85": cq.Color(0.10, 0.10, 0.10),
}

asm = cq.Assembly(name="CNC_bati")
parts = []      # (nom, solide dans le repère de travail, couleur) pour le contrôle
nuts = []       # (nom, groupe, côté, face, x, y, z)


def add(name, shape, color):
    parts.append((name, shape, color))


# ---------------------------------------------------------------- profilé série 20
def _slot_poly(u0, face, sgn, axis):
    """Section d'une rainure série 20 « type B » : ouverture 6,2 × lèvre 1,8, puis chambre
    trapézoïdale (11 de large sous la lèvre, 6,2 au fond, fond à 6,1 de la face).
    Renvoie des points (y, z). axis='z' : rainure sur une face horizontale (z = face),
    axis='y' : rainure sur une face verticale (y = face). sgn = +1 si la matière est du côté +."""
    loc = [(-3.1, -0.5), (3.1, -0.5), (3.1, 1.8), (5.5, 1.8), (3.1, 6.1), (-3.1, 6.1), (-5.5, 1.8), (-3.1, 1.8)]
    if axis == "z":
        return [(u0 + a, face + sgn * d) for a, d in loc]
    return [(face + sgn * d, u0 + a) for a, d in loc]


def profile(L, wy, hz, x0=0.0, y0=0.0, z0=0.0):
    """Profilé série 20 le long de x, section wy (y) × hz (z), coin mini (x0,y0,z0)."""
    body = cq.Workplane("XY").box(L, wy, hz, centered=False)
    polys = []
    for k in range(int(wy // 20)):
        yc = 10 + 20 * k
        polys += [_slot_poly(yc, hz, -1, "z"), _slot_poly(yc, 0.0, 1, "z")]
    for k in range(int(hz // 20)):
        zc = 10 + 20 * k
        polys += [_slot_poly(zc, wy, -1, "y"), _slot_poly(zc, 0.0, 1, "y")]
    for pts in polys:
        body = body.cut(cq.Workplane("YZ").polyline(pts).close().extrude(L + 2).translate((-1, 0, 0)))
    for i in range(int(wy // 20)):
        for j in range(int(hz // 20)):
            body = body.cut(cq.Workplane("YZ").center(10 + 20 * i, 10 + 20 * j).circle(2.1).extrude(L + 2).translate((-1, 0, 0)))
    return body.translate((x0, y0, z0))


def tnut(x, y, z, normal, m=5, length=10.0):
    """Écrou en T coulissant (section trapèze dans la chambre + col dans l'ouverture).
    (x,y,z) = axe de la rainure sur la face ; normal = sens sortant de la face."""
    loc = [(-2.9, 0.1), (2.9, 0.1), (2.9, 1.9), (5.2, 1.9), (3.3, 5.6), (-3.3, 5.6), (-5.2, 1.9), (-2.9, 1.9)]
    if normal in ("+z", "-z"):
        s = -1 if normal == "+z" else 1
        pts = [(y + a, z + s * d) for a, d in loc]
        hole = cq.Workplane("XY").center(x, y).circle(m / 2).extrude(10).translate((0, 0, z - 5 + s * 3))
    else:
        s = -1 if normal == "+y" else 1
        pts = [(y + s * d, z + a) for a, d in loc]
        hole = cq.Workplane("XZ").center(x, z).circle(m / 2).extrude(10).translate((0, y + 5 + s * 3, 0))
    b = cq.Workplane("YZ").polyline(pts).close().extrude(length).translate((x - length / 2, 0, 0))
    return b.cut(hole)


def mirror_side(wp):
    """Côté droit -> côté gauche (plan y = 350)."""
    return wp.mirror("XZ", (0, W_BASE / 2, 0))


def nut_side(group, side, face, x, y, z, normal, m=5):
    ys, nz = y, normal
    if side == "G":
        ys = W_BASE - y
        nz = {"+y": "-y", "-y": "+y"}.get(normal, normal)
    nm = f"ecrou_{group}_{side}_{face}_x{int(round(x))}"
    i = sum(1 for n in nuts if n[0].startswith(nm))
    nm = nm + (f"_{i}" if i else "")
    nuts.append((nm, group, side, face, x, ys, z))
    add(nm, tnut(x, ys, z, nz, m=m), C[group])


# ================================================================ BÂTI
for side in ("D", "G"):
    def S(wp):
        return wp if side == "D" else mirror_side(wp)

    # profilé à plat (80 en y, 40 en z) avec 4 trous fraisés M6 côté extérieur
    flat = profile(L_SIDE, 80, 40, 0, 0, -40)
    for x in X_M6x85:
        for z in (-30, -10):
            flat = flat.cut(cq.Workplane("XZ").center(x, z).circle(3.3).extrude(-81).translate((0, -0.5, 0)))
    add(f"profile_40x80_900_a_plat_{side}", S(flat), C["alu"])
    # profilé debout (40 en y, 80 en z)
    add(f"profile_40x80_900_debout_{side}", S(profile(L_SIDE, 40, 80, 0, 0, 0)), C["alu"])

    # plaques TPDD-206-2040Y (80 x 40 x 4, 2 x 4 trous) sur la face extérieure, à cheval sur le joint
    for xt in X_TPDD:
        p = cq.Workplane("XZ").center(xt, 0).rect(80, 40).extrude(4)  # extrude vers -y
        for dx in (-30, -10, 10, 30):
            for dz in (-10, 10):
                p = p.cut(cq.Workplane("XZ").center(xt + dx, dz).circle(2.75).extrude(5).translate((0, 0.5, 0)))
        jp = jlc.tpdd_plate()
        if jp is not None:   # modèle JLCMC : x 0…80, y ±19, z -3…0 -> plaque contre la face y = 0, côté -y
            p = cq.Workplane().add(jp.moved(cq.Location(cq.Plane(origin=(xt - 40, 0, 0), xDir=(1, 0, 0), normal=(0, 1, 0)))))
        add(f"TPDD_2040Y_{side}_x{xt}", S(p), C["inox"])
        for dx in (-30, -10, 10, 30):
            nut_side("M5_manuel", side, "TPDD_ext_profile_debout_z10", xt + dx, 0, 10, "-y")
            nut_side("M5_manuel", side, "TPDD_ext_profile_plat_z-10", xt + dx, 0, -10, "-y")

    # vis M6x85 (têtes fraisées dans les rainures extérieures du profilé à plat)
    for x in X_M6x85:
        for z in (-30, -10):
            v = cq.Workplane("XZ").center(x, z).circle(3).extrude(-85).translate((0, 6.1, 0))
            add(f"vis_M6x85_{side}_x{x}_z{z}", S(v), C["M6_85"])

    # rail Y 898 + 15 écrous M4 dans la rainure extérieure du dessus du profilé debout
    rail = cq.Workplane("XY").box(898, 15, 15, centered=(False, True, False)).translate((RAIL_X0, RAIL_Y, 80))
    for i in range(RAIL_N):
        xh = RAIL_X0 + RAIL_E + i * RAIL_P
        rail = rail.cut(cq.Workplane("XY").center(xh, RAIL_Y).circle(2.25).extrude(20).translate((0, 0, 79)))
        rail = rail.cut(cq.Workplane("XY").center(xh, RAIL_Y).circle(3.75).extrude(5).translate((0, 0, 90.5)))
        nut_side("M4_rail", side, "rail_Y_dessus_debout_ext", xh, RAIL_Y, 80, "+z", m=4)
    add(f"rail_Y_BHW15_898_{side}", S(rail), C["rail"])

    # FORK : 3 équerres de fixation au plateau, rainure extérieure HAUTE du profilé à plat (z = -10)
    for xf in X_FIX:
        e = (cq.Workplane("XY").box(40, 3, 40, centered=(True, False, False)).translate((xf, -3, -40))
             .union(cq.Workplane("XY").box(40, 40, 3, centered=(True, False, False)).translate((xf, -40, -40))))
        e = e.cut(cq.Workplane("XZ").center(xf, -10).circle(2.75).extrude(5).translate((0, 1, 0)))
        e = e.cut(cq.Workplane("XY").center(xf, -22).circle(3.25).extrude(5).translate((0, 0, -41)))
        add(f"equerre_plateau_{side}_x{xf}", S(e), C["equerre"])
        nut_side("M5_fixation", side, "plateau_ext_profile_plat_z-10", xf, 0, -10, "-y")

    # FORK : martyr, 3 vis M5 dans la rainure intérieure du dessus du profilé à plat (y = 70)
    for xm in X_MARTYR:
        nut_side("M5_martyr", side, "martyr_dessus_plat_y70", xm, 70, 0, "+z")

    # FORK : capteur Y (fin de course, homing à l'arrière) : 2 M5 face intérieure du profilé debout, z = 70
    for xc in (835, 865):
        nut_side("M5_capteur", side, "capteur_Y_int_debout_z70", xc, 40, 70, "+y")

    # FORK : réserve (supports de chaîne Y côté droit, carters, etc.) : 2 M5 par tronçon
    # dans la rainure extérieure BASSE du profilé à plat (z = -30), entre les vis M6x85
    for xr in (120, 220, 400, 480, 700, 800):
        nut_side("M5_reserve", side, "reserve_ext_profile_plat_z-30", xr, 0, -30, "-y")

    # écrous des équerres TPDC 3534 des traverses (face intérieure du profilé à plat, z -30 et -10)
    for xc, kind in X_CROSS:
        cx0, cx1 = xc, xc + 40
        sides_br = []
        if kind.startswith("centrale"):
            sides_br = [cx0 - 17, cx1 + 17]
        elif kind.startswith("AV"):
            sides_br = [cx1 + 17]
        else:
            sides_br = [cx0 - 17]
        for xb in sides_br:
            for z in (-30, -10):
                nut_side("M5_manuel", side, "equerre_traverse_int_plat", xb, 80, z, "+y")

# traverses 40x40x540 + équerres TPDC-206-3534 (L 34 x 34, hauteur 35, ép. 4)
for xc, kind in X_CROSS:
    add(f"traverse_40x40_540_{kind.replace(' ', '_')}", profile(540, 40, 40, 0, 0, 0)
        .rotate((0, 0, 0), (0, 0, 1), 90).translate((xc + 40, 80, -40)), C["alu"])
    for yb, sgn in ((80, 1), (620, -1)):
        xs = []
        if kind.startswith("centrale"):
            xs = [(xc, -1), (xc + 40, 1)]
        elif kind.startswith("AV"):
            xs = [(xc + 40, 1)]
        else:
            xs = [(xc, -1)]
        for xe, dirx in xs:
            je = jlc.tpdc3534()
            if je is not None:   # modèle JLCMC : coin en (0,0), ailes +x / +y, z -34…0
                ang = {(1, 1): 0, (-1, 1): 90, (-1, -1): 180, (1, -1): 270}[(dirx, sgn)]
                eq = cq.Workplane().add(je.rotate(cq.Vector(), cq.Vector(0, 0, 1), ang).translate(cq.Vector(xe, yb, -3)))
            else:
                leg1 = cq.Workplane("XY").box(34, 4, 35, centered=False).translate((xe if dirx > 0 else xe - 34, yb if sgn > 0 else yb - 4, -37.5))
                leg2 = cq.Workplane("XY").box(4, 34, 35, centered=False).translate((xe if dirx > 0 else xe - 4, yb if sgn > 0 else yb - 34, -37.5))
                eq = leg1.union(leg2)
            add(f"equerre_TPDC3534_{kind.replace(' ', '_')}_{'D' if sgn > 0 else 'G'}_{'AR' if dirx > 0 else 'AV'}", eq, C["equerre"])

# plaques d'extrémité (STEP JLCCNC, déjà dans ce repère pour le côté droit)
def imp(name):
    return cq.importers.importStep(os.path.join(JLC, name + ".step"))

mp001 = imp("MP001_Right_Base_Profile_Joining_Plate")
mp002 = imp("MP002_Left_Base_Profile_Joining_Plate")
mp003 = imp("MP003_Rear_Base_Profile_Joining_Plate_Qty2")
add("MP-001_AV_droite", mp001, C["plaque"])
add("MP-002_AV_gauche", mp002.rotate((0, 0, 0), (1, 0, 0), 180).translate((0, W_BASE, 0)), C["plaque"])
add("MP-003_AR_droite", mp003, C["plaque"])
add("MP-003_AR_gauche", mp003.rotate((905, 0, 0), (905, 0, 1), 180).translate((0, W_BASE, 0)), C["plaque"])

# vis à billes Y (contexte) Ø16
for side, yy in (("D", SCREW_Y), ("G", W_BASE - SCREW_Y)):
    add(f"vis_a_billes_Y_16x900_{side}", cq.Workplane("YZ").center(yy, SCREW_Z).circle(8).extrude(900).translate((0, 0, 0)), C["vis_bille"])

# ================================================================ PORTIQUE (contexte, position x = X_GANTRY)
G = X_GANTRY
mp004 = imp("MP004_Right_Gantry_to_Y_Carriage_Plate").translate((G, 0, 0))
mp005 = imp("MP005_Left_Gantry_to_Y_Carriage_Plate").rotate((0, 0, 0), (1, 0, 0), 180).translate((G, W_BASE, 0))
add("MP-004_chariot_Y_droite", mp004, C["plaque"])
add("MP-005_chariot_Y_gauche", mp005, C["plaque"])
for nm in ("MP006_Right_Gantry_Side_Plate", "MP007_Left_Gantry_Side_Plate", "MP008_Gantry_Stiffener_Plate",
           "MP013_Gantry_Cable_Chain_Mounting_Bracket"):
    add(nm.replace("_", "-", 1).split("_")[0] + "_" + "_".join(nm.split("_")[1:3]), imp(nm).translate((G, 0, 0)), C["plaque"])
# MP-009 / MP-010 (écrou de vis Y) non placés : leur position exacte n'est pas dans les STEP.
# patins BHW15 (2 par rail) : x = 0 et 71,1 dans le repère du portique, hauteur totale 24
for side, yy in (("D", RAIL_Y), ("G", W_BASE - RAIL_Y)):
    for k, xb in enumerate((0.0, 71.1)):
        b = cq.Workplane("XY").box(61.4, 47, 24 - 4.3).translate((G + xb, yy, 80 + 4.3 + (24 - 4.3) / 2))
        b = b.cut(cq.Workplane("XY").box(70, 15.6, 11).translate((G + xb, yy, 80 + 4.3 + 5.5 - 0.01)))
        add(f"patin_Y_{side}_{k+1}", b, C["patin"])
# poutres du portique : 2 x 40x80x731 à plat (80 en x), z 114..154 et 229..269
for nm, z0 in (("bas", 114), ("haut", 229)):
    beam = profile(731, 80, 40).rotate((0, 0, 0), (0, 0, 1), 90).translate((80, -15.5, 0))
    add(f"poutre_portique_40x80_731_{nm}", beam.translate((G + 21.6, 0, z0)), C["alu"])

# ================================================================ CONTRÔLE COLLISIONS
def bb(s):
    v = s.val() if hasattr(s, "val") else s
    return v.BoundingBox()

solids = [(n, (s.val() if hasattr(s, "val") else s), c) for n, s, c in parts]
boxes = [bb(s) for _, s, _ in solids]
coll = []
for i in range(len(solids)):
    for j in range(i + 1, len(solids)):
        a, b = boxes[i], boxes[j]
        if a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin or a.zmax < b.zmin or b.zmax < a.zmin:
            continue
        try:
            v = solids[i][1].intersect(solids[j][1]).Volume()
        except Exception:
            continue
        if v > 1.0 and not (("vis_M6x85" in solids[i][0]) or ("vis_M6x85" in solids[j][0])):
            coll.append((solids[i][0], solids[j][0], round(v, 1)))

# ================================================================ EXPORT (repère Fusion : X droite, Y arrière, Z haut)
loc = cq.Location(cq.Vector(W_BASE / 2, -L_SIDE / 2, 40), cq.Vector(0, 0, 1), 90)
# rot +90° autour de z : (x,y) -> (-y, x) ; puis X = 350 - y, Y = x - 450, Z = z + 40
groups = {}
for n, s, c in solids:
    key = "ecrous_en_T" if n.startswith("ecrou_") else ("portique_contexte" if any(k in n for k in ("MP-004", "MP-005", "MP006", "MP007", "MP008", "MP013", "patin", "poutre")) else "bati_axe_Y")
    groups.setdefault(key, []).append((n, s, c))
top = cq.Assembly(name="CNC_bati_axe_Y", loc=loc)
for g, items in groups.items():
    sub = cq.Assembly(name=g)
    for n, s, c in items:
        sub.add(cq.Workplane().add(s), name=n, color=c)
    top.add(sub, name=g)
os.makedirs(OUT, exist_ok=True)
top.save(os.path.join(OUT, "CNC_bati_axe_Y_ecrous.step"))

# données pour les rendus et le contrôle
json.dump({"nuts": nuts, "collisions": coll}, open(os.path.join(OUT, "sources", "bati_3d_data.json"), "w"), indent=1, ensure_ascii=False)
import collections
cnt = collections.Counter((n[1], n[2]) for n in nuts)
with open(os.path.join(OUT, "controle_bati_3d.txt"), "w") as f:
    f.write("Contrôle du modèle 3D du bâti (généré par sources/bati_3d.py)\n\n")
    f.write("Écrous en T par groupe et par côté (D = droit, G = gauche) :\n")
    for k in sorted(cnt):
        f.write(f"  {k[0]:12s} {k[1]} : {cnt[k]}\n")
    f.write(f"  TOTAL : {len(nuts)}\n\n")
    f.write(f"Pièces : {len(solids)}\n")
    f.write(f"Interférences > 1 mm³ : {len(coll)}\n")
    for c_ in coll:
        f.write(f"  {c_[0]}  x  {c_[1]}  : {c_[2]} mm³\n")
print("pièces", len(solids), "écrous", len(nuts), "collisions", coll)

# sauvegarde des maillages pour le rendu
mdir = os.path.join("/tmp", "bati_mesh"); os.makedirs(mdir, exist_ok=True)
meta = []
for n, s, c in solids:
    p = os.path.join(mdir, n + ".stl")
    cq.exporters.export(cq.Workplane().add(s), p, tolerance=0.3, angularTolerance=0.3)
    meta.append((n, p, c.toTuple()[:3]))
json.dump(meta, open(os.path.join(mdir, "meta.json"), "w"))
