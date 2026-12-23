#!/usr/bin/env python3
"""Machine complète en 3D (bâti + portique + chariot X + chariot Z) pour Fusion 360.

Reprend le bâti de bati_3d.py (exécuté jusqu'à la section PORTIQUE), puis ajoute :
moteurs iCL57-23, accouplements, paliers FK12/FF12, vis à billes Ø16 + écrous SFU1605,
entretoises, rails et patins X (BHW15) et Z (BMN15 = MGN15), profilés 20×40 du chariot,
plaques MP-009…MP-018 recalées depuis les STEP JLCCNC, capteurs M12, broche (approx.).

Les pièces sont rangées en 4 groupes mobiles : 1_bati (fixe), 2_portique (axe Y),
3_chariot_X (axe X), 4_chariot_Z (axe Z). Les courses sont calculées par détection de
collision et écrites dans courses.json (lu par le script Fusion qui pose les glissières).

Usage : python3 machine_3d.py <mecanique/jlccnc> <dossier de sortie>
"""
import sys, os, json, math
from collections import Counter
import unicodedata
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visserie_auto as va
import jlc_models as jlc

HERE = os.path.dirname(os.path.abspath(__file__))
JLC = sys.argv[1]
OUT = sys.argv[2]

ns = {"__name__": "bati", "__file__": os.path.join(HERE, "bati_3d.py")}
src = open(os.path.join(HERE, "bati_3d.py"), encoding="utf-8").read()
sys_argv_bak = sys.argv
sys.argv = ["bati_3d.py", JLC, OUT]
exec(compile(src[: src.index("# ================================================================ PORTIQUE")], "bati_3d.py", "exec"), ns)
sys.argv = sys_argv_bak
C, profile, imp, W_BASE = ns["C"], ns["profile"], ns["imp"], ns["W_BASE"]

C.update({
    "moteur": cq.Color(0.12, 0.12, 0.13), "moteur_flasque": cq.Color(0.55, 0.57, 0.60),
    "accouplement": cq.Color(0.80, 0.25, 0.20), "palier": cq.Color(0.20, 0.20, 0.22),
    "ecrou_bille": cq.Color(0.70, 0.70, 0.72), "entretoise": cq.Color(0.80, 0.70, 0.30),
    "capteur": cq.Color(0.95, 0.55, 0.10), "broche": cq.Color(0.85, 0.86, 0.88),
    "broche_nez": cq.Color(0.40, 0.40, 0.42),
    "vis": cq.Color(0.78, 0.79, 0.80), "rondelle": cq.Color(0.86, 0.86, 0.84),
    "ecrou": cq.Color(0.70, 0.71, 0.73), "ecrou_T": cq.Color(0.85, 0.75, 0.25),
})

# --------------------------------------------------------------- groupes
G = {"1_bati": [], "2_portique": [], "3_chariot_X": [], "4_chariot_Z": []}
for n, s, c in ns["parts"]:
    if n.startswith("vis_a_billes_Y_16x900"):
        continue
    G["1_bati"].append((n, s.val() if hasattr(s, "val") else s, c))


def sol(wp):
    return wp.val() if hasattr(wp, "val") else wp


def add(group, name, shape, color):
    G[group].append((name, sol(shape), C[color] if isinstance(color, str) else color))


def rot(shape, axis, deg, center=(0, 0, 0)):
    a = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]
    return sol(shape).rotate(cq.Vector(*center), cq.Vector(*center) + cq.Vector(*a), deg)


def mv(shape, dx=0, dy=0, dz=0):
    return sol(shape).translate(cq.Vector(dx, dy, dz))


def cyl(axis, p, r, a0, a1, bore=0.0):
    """Cylindre d'axe x/y/z passant par p (les 2 autres coordonnées), de a0 à a1."""
    lo, hi = min(a0, a1), max(a0, a1)
    s = cq.Solid.makeCylinder(r, hi - lo, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
    if bore > 0:
        s = s.cut(cq.Solid.makeCylinder(bore, hi - lo, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1)))
    if axis == "z":
        return s.translate(cq.Vector(p[0], p[1], lo))
    if axis == "x":
        return s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 90).translate(cq.Vector(lo, p[0], p[1]))
    return s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -90).translate(cq.Vector(p[0], lo, p[1]))


def box(x0, x1, y0, y1, z0, z1):
    return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))


# --------------------------------------------------------------- composants paramétriques (repère local : axe = +z, face d'appui à z=0)
def motor_icl57(L=99.0):
    """iCL57-23 : flasque 57×57, corps + driver intégré L≈99 (fiche StepperOnline iCL57), arbre Ø8×21, centrage Ø38,1×1,6.
    Local : face de fixation z=0, corps vers -z, arbre vers +z.
    Si le modèle JLCMC est disponible (modeles_jlc/iCL57-23.stp), c'est lui qui est utilisé."""
    j = jlc.motor()
    if j:
        return j
    fl = cq.Workplane("XY").rect(57.2, 57.2).extrude(-10).edges("|Z").chamfer(5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            fl = fl.cut(cq.Workplane("XY").center(sx * 23.57, sy * 23.57).circle(2.6).extrude(-10))
    body = cq.Workplane("XY").workplane(offset=-10).rect(56, 56).extrude(-(L - 10 - 22)).edges("|Z").chamfer(9)
    drv = cq.Workplane("XY").workplane(offset=-(L - 22)).rect(57, 57).extrude(-22).edges("|Z").chamfer(9)
    conn = cq.Workplane("XY").workplane(offset=-(L - 12)).center(0, 31).rect(30, 8).extrude(-9)
    pil = cq.Workplane("XY").circle(19.05).extrude(1.6)
    shaft = cq.Workplane("XY").workplane(offset=1.6).circle(4).extrude(19.4)
    return {"corps": sol(body.union(drv).union(conn)), "flasque": sol(fl.union(pil)), "arbre": sol(shaft)}


def fk12():
    """Palier fixe E-FK-12. Local : face d'appui de la bride côté corps à z=0 (contre MP-009 / MP-015, côté moteur),
    corps Ø36 vers +z à travers le trou de la plaque, bride + écrou de blocage vers -z (manuel p. 47).
    Modèle JLCMC si disponible, sinon bride Ø54×6, corps Ø36×17, PCD 44 à 45°."""
    j = jlc.fk12()
    if j:
        return j
    f = cq.Workplane("XY").workplane(offset=-6).circle(27).circle(6.2).extrude(6)
    for a in (45, 135, 225, 315):
        f = f.cut(cq.Workplane("XY").workplane(offset=-6).center(22 * math.cos(math.radians(a)), 22 * math.sin(math.radians(a))).circle(2.25).extrude(6))
    b = cq.Workplane("XY").circle(18).circle(6.2).extrude(17)
    n = cq.Workplane("XY").workplane(offset=-17.5).circle(11).circle(6).extrude(8)
    return sol(f.union(b).union(n))


def ff12():
    """FF12 (estimé) : flasque Ø52×7, PCD 42, corps Ø34×8 qui entre dans le trou Ø35 des plaques. Local : flasque z 0..7, corps -8..0."""
    f = cq.Workplane("XY").circle(26).circle(5.2).extrude(7)
    for a in (45, 135, 225, 315):
        f = f.cut(cq.Workplane("XY").center(21 * math.cos(math.radians(a)), 21 * math.sin(math.radians(a))).circle(2.25).extrude(7))
    b = cq.Workplane("XY").circle(17).circle(5.2).extrude(-8)
    return sol(f.union(b))


def nut_sfu1605():
    """Écrou SFU1605 : bride Ø48×10 (6 trous PCD 38), corps Ø28, longueur totale 42. Local : bride z 0..10, corps 10..42."""
    f = cq.Workplane("XY").circle(24).circle(8.2).extrude(10)
    f = f.intersect(cq.Workplane("XY").rect(48, 40).extrude(10))   # bride à 2 méplats (40)
    for i in range(6):
        a = math.radians(30 + 60 * i)
        f = f.cut(cq.Workplane("XY").center(19 * math.cos(a), 19 * math.sin(a)).circle(2.75).extrude(10))
    b = cq.Workplane("XY").workplane(offset=10).circle(14).circle(8.2).extrude(32)
    return sol(f.union(b))


def coupling():
    """Accouplement à diaphragme CXGB D26 (L≈35 estimé). Local : z 0..35."""
    c = cq.Workplane("XY").circle(13).extrude(35)
    for z in (11.5, 21.5):
        c = c.cut(cq.Workplane("XY").workplane(offset=z).circle(13).circle(9).extrude(2))
    return sol(c)


def standoff(L):
    return sol(cq.Workplane("XY").polygon(6, 9.24).extrude(L))


def sensor_m12(L=50.0):
    """Capteur inductif M12 (IWF12) : corps fileté Ø12, 2 écrous, sortie câble. Local : face sensible z=0, corps vers +z."""
    b = cq.Workplane("XY").circle(6).extrude(L)
    led = cq.Workplane("XY").workplane(offset=L).circle(5).extrude(8)
    return sol(b.union(led))


def m12_nut(z0):
    return sol(cq.Workplane("XY").workplane(offset=z0).polygon(6, 20.8).circle(6).extrude(5))


def place_local(shape, axis, sign, p, a0):
    """Pose une pièce construite selon +z local : axe global x/y/z, sens ±1, point p (2 autres coords), origine en a0."""
    s = sol(shape)
    if sign < 0:
        s = s.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180)
    if axis == "z":
        return s.translate(cq.Vector(p[0], p[1], a0))
    if axis == "x":
        return s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 90).translate(cq.Vector(a0, p[0], p[1]))
    return s.rotate(cq.Vector(), cq.Vector(1, 0, 0), -90).translate(cq.Vector(p[0], a0, p[1]))


def motor_parts(group, tag, axis, sign, p, a_face):
    """Moteur dont la face de fixation est en a_face, l'arbre pointant dans le sens `sign` le long de `axis`."""
    m = motor_icl57()
    for k, col in (("corps", "moteur"), ("flasque", "moteur_flasque"), ("arbre", "inox")):
        if k in m:
            add(group, f"moteur_iCL57_{tag}_{k}", place_local(m[k], axis, sign, p, a_face), col)


# ================================================================ AXE Y (bâti) — côté droit puis miroir
SY, SZ = -46.5, 70.0             # axe vis Y (trous MP-001 / MP-003 / MP-009)
XFACE_MP001 = -8.0               # face extérieure de MP-001
for side in ("D", "G"):
    yy = SY if side == "D" else W_BASE - SY
    def M(s):
        return s if side == "D" else sol(s).mirror("XZ", (0, W_BASE / 2, 0))
    motor_parts("1_bati", f"Y_{side}", "x", +1, (yy, SZ), XFACE_MP001)
    add("1_bati", f"accouplement_Y_{side}", place_local(coupling(), "x", 1, (yy, SZ), -3.0), "accouplement")
    for (py, pz) in ((-73.0, 70.0), (-46.5, 43.5), (-46.5, 96.5), (-20.0, 70.0)):
        ps = py if side == "D" else W_BASE - py
        add("1_bati", f"entretoise_Y_{side}_{int(py)}_{int(pz)}", place_local(standoff(54.6), "x", 1, (ps, pz), 0.0), "entretoise")
    mp9 = imp("MP009_XY_Ball_Nut_Adapter_Plate_Qty3")
    add("1_bati", f"MP-009_palier_fixe_Y_{side}", M(mp9), "plaque")
    add("1_bati", f"palier_FK12_Y_{side}", place_local(fk12(), "x", 1, (yy, SZ), 54.6), "palier")   # bride côté moteur contre MP-009, corps dans le trou Ø36,6
    add("1_bati", f"palier_FF12_Y_{side}", place_local(ff12(), "x", 1, (yy, SZ), 910.0), "palier")
    add("1_bati", f"vis_a_billes_Y_{side}_bout_moteur", cyl("x", (yy, SZ), 5, 32.0, 72.6), "vis_bille")
    add("1_bati", f"vis_a_billes_Y_{side}_filetee", cyl("x", (yy, SZ), 8, 74.0, 896.0), "vis_bille")
    add("1_bati", f"vis_a_billes_Y_{side}_bout_libre", cyl("x", (yy, SZ), 5, 896.0, 917.0), "vis_bille")
    # capteur Y : trou Ø12,2 de MP-003 (y 12,5 ; z 105,6…113,3), face au ras de la face intérieure x = 900
    ys = 12.5 if side == "D" else W_BASE - 12.5
    add("1_bati", f"capteur_Y_{side}_IWF12", place_local(sensor_m12(), "x", 1, (ys, 109.5), 900.0), "capteur")
    add("1_bati", f"capteur_Y_{side}_ecrou_ext", place_local(m12_nut(10.0), "x", 1, (ys, 109.5), 900.0), "inox")

# ================================================================ PORTIQUE (repère du fichier, décalé de g le long de x)
gp = []      # pièces du portique dans le repère « fichier » (g = 0)


def addg(name, shape, color):
    gp.append((name, sol(shape), C[color] if isinstance(color, str) else color))


addg("MP-004_chariot_Y_droite", imp("MP004_Right_Gantry_to_Y_Carriage_Plate"), "plaque")
addg("MP-005_chariot_Y_gauche", rot(imp("MP005_Left_Gantry_to_Y_Carriage_Plate"), "x", 180).translate(cq.Vector(0, W_BASE, 0)), "plaque")
addg("MP-006_flasque_droite", imp("MP006_Right_Gantry_Side_Plate"), "plaque")
addg("MP-007_flasque_gauche", imp("MP007_Left_Gantry_Side_Plate"), "plaque")
addg("MP-008_raidisseur", imp("MP008_Gantry_Stiffener_Plate"), "plaque")
addg("MP-013_support_chaine_Y", imp("MP013_Gantry_Cable_Chain_Mounting_Bracket"), "plaque")
for nm, z0 in (("bas", 114), ("haut", 229)):
    beam = profile(731, 80, 40).rotate((0, 0, 0), (0, 0, 1), 90).translate((80, -15.5, 0))
    addg(f"poutre_portique_40x80_731_{nm}", beam.translate((21.6, 0, z0)), "alu")
# patins Y (BHW15, 2 par rail)
for side, yy in (("D", 10.0), ("G", W_BASE - 10.0)):
    for k, xb in enumerate((0.0, 71.1)):
        b = box(xb - 30.7, xb + 30.7, yy - 23.5, yy + 23.5, 84.3, 104.0).cut(box(xb - 31, xb + 31, yy - 7.8, yy + 7.8, 84.3, 95.3))
        addg(f"patin_Y_{side}_{k+1}", b, "patin")
# MP-010 (écrou Y) sur la face extérieure des flasques : local (lx,ly,lz) -> (ly+51.6, -lx-46.5, lz+70)
mp10 = imp("MP010_Y_Axis_Ball_Nut_Mounting_Bracket_Qty2")
mp10_d = rot(mp10, "z", -90).translate(cq.Vector(51.6, -46.5, 70))
addg("MP-010_support_ecrou_Y_droite", mp10_d, "plaque")
addg("MP-010_support_ecrou_Y_gauche", sol(mp10_d).mirror("XZ", (0, W_BASE / 2, 0)), "plaque")
for side, yy in (("D", SY), ("G", W_BASE - SY)):
    addg(f"ecrou_SFU1605_Y_{side}", place_local(nut_sfu1605(), "x", 1, (yy, SZ), 41.6), "ecrou_bille")
# rails X sur la face avant des poutres (rainure du haut de chaque poutre)
for nm, zr in (("bas", 144.0), ("haut", 259.0)):
    r = box(6.6, 21.6, -14.5, 714.5, zr - 7.5, zr + 7.5)
    for i in range(12):
        yh = -14.5 + 34.5 + 60 * i
        r = r.cut(cyl("x", (yh, zr), 2.25, 6.0, 22.0))
    addg(f"rail_X_BHW15_729_{nm}", r, "rail")
# moteur X sur MP-006 (face extérieure y = -25,5), axe (x 31,6 ; z 195)
XS, ZS = 31.6, 195.0
m = motor_icl57()
for k, col in (("corps", "moteur"), ("flasque", "moteur_flasque"), ("arbre", "inox")):
    if k in m:
        addg(f"moteur_iCL57_X_{k}", place_local(m[k], "y", 1, (XS, ZS), -25.5), col)
addg("accouplement_X", place_local(coupling(), "y", 1, (XS, ZS), -20.5), "accouplement")
for (px, pz) in ((5.2, 195.0), (31.7, 168.5), (31.7, 221.5), (58.2, 195.0)):
    addg(f"entretoise_X_{int(px)}_{int(pz)}", place_local(standoff(54.6), "y", 1, (px, pz), -15.5), "entretoise")
# MP-009 n°3 : plaque normale x dans le fichier -> normale y : rot +90° autour de z, puis (x = -ly - 14,9 ; y = lx - 15,5 ; z = lz + 125)
mp9x = rot(imp("MP009_XY_Ball_Nut_Adapter_Plate_Qty3"), "z", 90).translate(cq.Vector(-14.9, -15.5, 125))
addg("MP-009_palier_fixe_X", mp9x, "plaque")
addg("palier_FK12_X", place_local(fk12(), "y", 1, (XS, ZS), 39.1), "palier")
addg("palier_FF12_X", place_local(ff12(), "y", 1, (XS, ZS), 725.5), "palier")
addg("vis_a_billes_X_bout_moteur", cyl("y", (XS, ZS), 5, 14.5, 57.1), "vis_bille")
addg("vis_a_billes_X_filetee", cyl("y", (XS, ZS), 8, 58.6, 714.0), "vis_bille")
addg("vis_a_billes_X_bout_libre", cyl("y", (XS, ZS), 5, 714.0, 732.5), "vis_bille")
# capteur X : trou Ø12,2 de MP-006 (x -6,4 ; z 254), face au ras de la face intérieure y = -15,5, corps vers l'extérieur
addg("capteur_X_IWF12", place_local(sensor_m12(), "y", -1, (-6.4, 254.0), -15.5), "capteur")
addg("capteur_X_ecrou_ext", place_local(m12_nut(10.0), "y", -1, (-6.4, 254.0), -15.5), "inox")

# ================================================================ CHARIOT X (repère du fichier : MP-018 à y 573,3…725,5 ; décalé de c le long de y)
cx = []


def addc(name, shape, color):
    cx.append((name, sol(shape), C[color] if isinstance(color, str) else color))


A = (-412.0, 302.0, 0.0)          # repère « A » des STEP MP-015/016/017 -> repère du portique
addc("MP-018_plaque_arriere_chariot", imp("MP018_X_Axis_Carriage_Back_Plate"), "plaque")
addc("MP-016_plaque_basse_chariot", mv(imp("MP016_X_Axis_Carriage_Bottom_Plate"), *A), "plaque")
addc("MP-017_plaque_haute_chariot", mv(imp("MP017_X_Axis_Carriage_Top_Plate"), *A), "plaque")
addc("MP-015_palier_fixe_Z", mv(imp("MP015_Z_Axis_Ball_Nut_Adapter_Plate"), *A), "plaque")
# MP-011 (écrou X) contre l'arrière de MP-018 : (lx+31,6 ; ly+634,4 ; lz+195)
addc("MP-011_support_ecrou_X", mv(imp("MP011_X_Axis_Ball_Nut_Mounting_Bracket"), 31.6, 634.4, 195.0), "plaque")
addc("ecrou_SFU1605_X", place_local(nut_sfu1605(), "y", 1, (XS, ZS), 624.4), "ecrou_bille")
# patins X (4)
for zr in (144.0, 259.0):
    for yb in (613.9, 685.4):
        b = box(-2.4, 17.3, yb - 30.7, yb + 30.7, zr - 23.5, zr + 23.5).cut(box(6.6, 17.3, yb - 31, yb + 31, zr - 7.8, zr + 7.8))
        addc(f"patin_X_z{int(zr)}_y{int(yb)}", b, "patin")
# profilés 20×40×292 (40 en x, 20 en y) contre MP-018, entre MP-016 et MP-017
for nm, y0 in (("droite", 573.3), ("gauche", 705.5)):
    p = profile(292, 20, 40)                     # long x, section y 20 × z 40
    p = rot(p, "y", -90)                         # long -> +z ; section : x = z_old (0..40), y = 0..20
    bb = p.BoundingBox()
    p = p.translate(cq.Vector(-50.4 - bb.xmin, y0 - bb.ymin, 126.5 - bb.zmin))
    addc(f"profile_20x40_292_chariot_{nm}", p, "alu")
# rails Z (BMN15 = MGN15 : 15 × 10), 290 de long, sur la face avant des profilés
for nm, yr in (("droite", 583.3), ("gauche", 715.5)):
    r = box(-60.4, -50.4, yr - 7.5, yr + 7.5, 127.5, 417.5)
    for i in range(7):
        r = r.cut(cyl("x", (yr, 127.5 + 25 + 40 * i), 1.75, -61, -50))
    addc(f"rail_Z_BMN15_290_{nm}", r, "rail")
# vis Z, paliers, moteur Z (axe x -41,7 ; y 649,4)
ZX, ZY = -41.7, 649.4
for (px, py) in ((355.8, 317.4), (355.8, 377.4), (384.8, 317.4), (384.8, 377.4)):
    addc(f"entretoise_Z_{int(px)}_{int(py)}", place_local(standoff(55.0), "z", 1, (px + A[0], py + A[1]), 363.5), "entretoise")
addc("palier_FK12_Z", place_local(fk12(), "z", -1, (ZX, ZY), 363.5), "palier")
addc("palier_FF12_Z", place_local(ff12(), "z", -1, (ZX, ZY), 118.5), "palier")
addc("vis_a_billes_Z_bout_moteur", cyl("z", (ZX, ZY), 5, 344.0, 383.0), "vis_bille")
addc("vis_a_billes_Z_filetee", cyl("z", (ZX, ZY), 8, 129.0, 344.0), "vis_bille")
addc("vis_a_billes_Z_bout_libre", cyl("z", (ZX, ZY), 5, 111.5, 129.0), "vis_bille")
addc("accouplement_Z", place_local(coupling(), "z", 1, (ZX, ZY), 383.0), "accouplement")
m = motor_icl57()
for k, col in (("corps", "moteur"), ("flasque", "moteur_flasque"), ("arbre", "inox")):
    if k in m:
        addc(f"moteur_iCL57_Z_{k}", place_local(m[k], "z", -1, (ZX, ZY), 426.5), col)
# capteur Z : trou Ø12,2 de MP-017 (x -70,4 ; y 715,5), face au ras du dessous z = 418,5, corps vers le haut
addc("capteur_Z_IWF12", place_local(sensor_m12(), "z", 1, (-70.4, 715.5), 418.5), "capteur")
addc("capteur_Z_ecrou_haut", place_local(m12_nut(8.0), "z", 1, (-70.4, 715.5), 418.5), "inox")

# ================================================================ CHARIOT Z (repère du fichier : MP-014 à z 280,7…420,7 ; décalé de h le long de z)
cz = []


def addz(name, shape, color):
    cz.append((name, sol(shape), C[color] if isinstance(color, str) else color))


addz("MP-014_plaque_broche", imp("MP014_Spindle_Mounting_Plate"), "plaque")
# MP-012 derrière MP-014 : rot +90° autour de x puis (lx-41,7 ; -lz+649,4 ; ly+300,7)
addz("MP-012_support_ecrou_Z", rot(imp("MP012_Z_Axis_Ball_Nut_Mounting_Bracket"), "x", 90).translate(cq.Vector(-41.7, 649.4, 300.7)), "plaque")
addz("ecrou_SFU1605_Z", place_local(nut_sfu1605(), "z", 1, (ZX, ZY), 290.7), "ecrou_bille")
for yr in (583.3, 715.5):
    for zb in (305.7, 395.7):
        b = box(-66.4, -54.4, yr - 16, yr + 16, zb - 21.5, zb + 21.5).cut(box(-60.4, -54.4, yr - 7.8, yr + 7.8, zb - 22, zb + 22))
        addz(f"patin_Z_y{int(yr)}_z{int(zb)}", b, "patin")
# broche 2,2 kW refroidie air (approx.) : fixation 8 × M6 grille 95 × 35 centrée (y 649,4 ; z 342,2)
SPX = -75.2 - 45.0
body = box(-75.2 - 90, -75.2, 649.4 - 45, 649.4 + 45, 230.0, 450.0)
addz("broche_2.2kW_corps_approx", body, "broche")
addz("broche_capot_ventilateur", cyl("z", (SPX, 649.4), 40, 450.0, 490.0), "broche_nez")
addz("broche_nez", cyl("z", (SPX, 649.4), 26, 200.0, 230.0), "broche_nez")
addz("broche_ecrou_ER20", cyl("z", (SPX, 649.4), 16, 180.0, 200.0), "inox")
addz("fraise_6mm", cyl("z", (SPX, 649.4), 3, 150.0, 180.0), "inox")


# ================================================================ VISSERIE PRINCIPALE (CHC simplifiées : tête Ø1,5d × d)
def chc(d, L):
    """Vis CHC locale : dessous de tête en z=0, tête vers -z, tige vers +z."""
    return sol(cq.Workplane("XY").circle(0.75 * d).extrude(-d).union(cq.Workplane("XY").circle(d / 2).extrude(L)))


# rails Y : M4×14 (tête dans le lamage du rail)
for side in ("D", "G"):
    yr = 10.0 if side == "D" else W_BASE - 10.0
    for i in range(15):
        xh = 1.0 + 30.0 + 60.0 * i
        add("1_bati", f"vis_M4x14_rail_Y_{side}_{i+1}", place_local(chc(4, 14), "z", -1, (xh, yr), 91.0), "inox")
    # TPDD : 8 × M5×8 par plaque
    for xt in (150, 450, 750):
        for dx in (-30, -10, 10, 30):
            for dz in (-10, 10):
                yy = -4.0 if side == "D" else W_BASE + 4.0
                add("1_bati", f"vis_M5x8_TPDD_{side}_x{xt+dx}_z{dz}", place_local(chc(5, 8), "y", 1 if side == "D" else -1, (xt + dx, dz), yy), "inox")
# moteurs : 4 × M5×25 + écrou
def motor_screws(adder, tag, axis, sign, p, a_face):
    for du in (-23.57, 23.57):
        for dv in (-23.57, 23.57):
            q = (p[0] + du, p[1] + dv)
            adder(f"vis_M5x25_moteur_{tag}_{int(du)}_{int(dv)}", place_local(chc(5, 25), axis, sign, q, a_face - sign * 10.0), "inox")


# rails X : 12 × M4×14 par rail (tête côté avant)
for nm, zr in (("bas", 144.0), ("haut", 259.0)):
    for i in range(12):
        yh = -14.5 + 34.5 + 60 * i
        addg(f"vis_M4x14_rail_X_{nm}_{i+1}", place_local(chc(4, 14), "x", 1, (yh, zr), 11.0), "inox")
        addg(f"ecrou_T_M4_rail_X_{nm}_{i+1}", va._frame(va._proto("tnut", 4), cq.Vector(21.6, yh, zr), cq.Vector(1, 0, 0), cq.Vector(0, 1, 0)), "ecrou_T")
# rails Z : 7 × M3×12 par rail
for nm, yr in (("droite", 583.3), ("gauche", 715.5)):
    for i in range(7):
        addc(f"vis_M3x12_rail_Z_{nm}_{i+1}", place_local(chc(3, 12), "x", 1, (yr, 127.5 + 25 + 40 * i), -57.4), "inox")
        addc(f"ecrou_T_M3_rail_Z_{nm}_{i+1}", va._frame(va._proto("tnut", 3), cq.Vector(-50.4, yr, 127.5 + 25 + 40 * i), cq.Vector(1, 0, 0), cq.Vector(0, 0, 1)), "ecrou_T")

# ================================================================ VISSERIE AUTOMATIQUE (trous des plaques, règles du manuel)
_G0, _C0, _H0 = 450.0, 350.0 - 649.4, -60.0
_OFF = {"1_bati": (0, 0, 0), "2_portique": (_G0, 0, 0), "3_chariot_X": (_G0, _C0, 0), "4_chariot_Z": (_G0, _C0, _H0)}
_P0 = {"1_bati": G["1_bati"], "2_portique": [(n, s.translate(cq.Vector(*_OFF["2_portique"])), c) for n, s, c in gp],
       "3_chariot_X": [(n, s.translate(cq.Vector(*_OFF["3_chariot_X"])), c) for n, s, c in cx],
       "4_chariot_Z": [(n, s.translate(cq.Vector(*_OFF["4_chariot_Z"])), c) for n, s, c in cz]}
_vout, VISSERIE_STATS, VISSERIE_LIBRES = va.build(_P0)
_dest = {"1_bati": lambda n, s_, c_: add("1_bati", n, s_, c_), "2_portique": addg, "3_chariot_X": addc, "4_chariot_Z": addz}
for _g, _lst in _vout.items():
    _o = _OFF[_g]
    for _n, _s, _k in _lst:
        _dest[_g](_n, _s.translate(cq.Vector(-_o[0], -_o[1], -_o[2])), _k)
print("visserie auto :", dict(VISSERIE_STATS))
print("trous sans vis :", len(VISSERIE_LIBRES))

# ================================================================ COURSES PAR COLLISION
def bbox(s):
    return s.BoundingBox()


def overl(a, b, m=0.0):
    return not (a.xmax < b.xmin - m or b.xmax < a.xmin - m or a.ymax < b.ymin - m or b.ymax < a.ymin - m or a.zmax < b.zmin - m or b.zmax < a.zmin - m)


IGNORE = [  # contacts voulus (vis dans écrous, arbres, paliers, capteurs dans leur trou…)
    ("vis_a_billes", "ecrou_SFU"), ("vis_a_billes", "palier"), ("vis_a_billes", "MP-009"), ("vis_a_billes", "MP-0"),
    ("vis_a_billes", "accouplement"), ("arbre", "accouplement"), ("arbre", "MP-0"), ("moteur_iCL57", "MP-0"),
    ("ecrou_SFU", "MP-01"), ("palier", "MP-0"), ("capteur", "MP-0"), ("capteur", "ecrou_ext"), ("capteur", "ecrou_haut"), ("capteur", "ecrou_int"),
    ("entretoise", "MP-0"), ("patin", "rail"), ("patin", "MP-0"), ("rail", "poutre"), ("rail", "profile"),
    ("vis_M", "rail"), ("vis_M", "profile"), ("vis_M", "poutre"), ("vis_M", "ecrou_"), ("vis_M", "MP-0"),
    ("vis_M", "moteur"), ("vis_M", "TPDD"), ("vis_M", "patin"),
    ("MP-011", "MP-018"), ("MP-012", "MP-014"), ("vis_M6x85", "traverse"),
]


FIX = ("vis_", "rondelle_", "ecrou_M", "ecrou_T")


def ignored(a, b):
    for p, q in IGNORE:
        if (p in a and q in b) or (p in b and q in a):
            return True
    return False


def collisions(groups, only_between=None, thr=1.0):
    items = []
    for gname, lst in groups.items():
        for n, s, c in lst:
            if n.startswith(FIX) and not n.startswith("vis_a_billes"):
                continue
            items.append((gname, n, s, bbox(s)))
    out = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            gi, ni, si, bi = items[i]
            gj, nj, sj, bj = items[j]
            if only_between and not ((gi in only_between) ^ (gj in only_between)):
                continue
            if not overl(bi, bj) or ignored(ni, nj):
                continue
            if ("1_bati" in (gi, gj)) and any(k in ni + nj for k in ("fraise", "broche")):
                continue
            try:
                v = si.intersect(sj).Volume()
            except Exception:
                continue
            if v > thr:
                out.append((ni, nj, round(v, 1)))
    return out


def placed(g, c, h):
    return {
        "1_bati": G["1_bati"],
        "2_portique": [(n, s.translate(cq.Vector(g, 0, 0)), col) for n, s, col in gp],
        "3_chariot_X": [(n, s.translate(cq.Vector(g, c, 0)), col) for n, s, col in cx],
        "4_chariot_Z": [(n, s.translate(cq.Vector(g, c, h)), col) for n, s, col in cz],
    }


JLC_PREFIX = ("moteur_iCL57", "palier_FK12", "TPDD", "equerre_TPDC")


def proxy(n, s):
    """Pour les courses : modèles JLC très détaillés remplacés par la boîte de chacun de leurs solides
    (même encombrement à quelques dixièmes près, calcul ~10× plus rapide)."""
    if not n.startswith(JLC_PREFIX) or len(s.Solids()) < 2:
        return s
    return cq.Compound.makeCompound([cq.Solid.makeBox(b.xlen, b.ylen, b.zlen, cq.Vector(b.xmin, b.ymin, b.zmin))
                                     for b in (x.BoundingBox() for x in s.Solids())])


_PX = {k: [(n, proxy(n, sh), col) for n, sh, col in v] for k, v in (("1_bati", G["1_bati"]), ("gp", gp), ("cx", cx), ("cz", cz))}


def placed_proxy(g, c, h):
    return {
        "1_bati": _PX["1_bati"],
        "2_portique": [(n, s.translate(cq.Vector(g, 0, 0)), col) for n, s, col in _PX["gp"]],
        "3_chariot_X": [(n, s.translate(cq.Vector(g, c, 0)), col) for n, s, col in _PX["cx"]],
        "4_chariot_Z": [(n, s.translate(cq.Vector(g, c, h)), col) for n, s, col in _PX["cz"]],
    }


def free(g, c, h, moving):
    P = placed_proxy(g, c, h)
    sub = {k: P[k] for k in P}
    return collisions(sub, only_between=moving)


def sweep(fn, x0, step, lim):
    """Cherche la dernière valeur libre en partant de x0 (libre) dans le sens de step."""
    x = x0
    while abs(x - x0) < lim:
        nx = x + step
        if fn(nx):
            if abs(step) > 0.6:                       # affinage au 1/10
                return sweep(fn, x, step / 10.0, abs(step) * 1.01)
            return x, fn(nx)
        x = nx
    return x, None


G0, C0, H0 = 450.0, 350.0 - 649.4, -60.0
report = {"defaut": {"g": G0, "c": C0, "h": H0}}
base_coll = free(G0, C0, H0, ["2_portique", "3_chariot_X", "4_chariot_Z"])
inner_coll = collisions({"a": gp}) + collisions({"a": cx}) + collisions({"a": cz}) + collisions({"a": G["1_bati"]})
report["collisions_position_defaut"] = base_coll + inner_coll
print("collisions à la position par défaut :", report["collisions_position_defaut"])

lims = {}
# Z : chariot Z contre le reste
lims["h"] = [sweep(lambda h: free(G0, C0, h, ["4_chariot_Z"]), H0, -2.0, 400)[0],
             sweep(lambda h: free(G0, C0, h, ["4_chariot_Z"]), H0, +2.0, 400)[0]]
# X : chariots X+Z contre portique/bâti
lims["c"] = [sweep(lambda c: free(G0, c, H0, ["3_chariot_X", "4_chariot_Z"]), C0, -5.0, 800)[0],
             sweep(lambda c: free(G0, c, H0, ["3_chariot_X", "4_chariot_Z"]), C0, +5.0, 800)[0]]
# Y : tout le mobile contre le bâti
lims["g"] = [sweep(lambda g: free(g, C0, H0, ["2_portique", "3_chariot_X", "4_chariot_Z"]), G0, -5.0, 900)[0],
             sweep(lambda g: free(g, C0, H0, ["2_portique", "3_chariot_X", "4_chariot_Z"]), G0, +5.0, 900)[0]]
# ce qui bloque à chaque bout
report["butees"] = {}
for k, (lo, hi) in lims.items():
    stp = {"g": 5.0, "c": 5.0, "h": 2.0}[k]
    for lab, v, d in (("min", lo, -stp), ("max", hi, +stp)):
        args = {"g": G0, "c": C0, "h": H0}
        args[k] = v + d
        mov = {"g": ["2_portique", "3_chariot_X", "4_chariot_Z"], "c": ["3_chariot_X", "4_chariot_Z"], "h": ["4_chariot_Z"]}[k]
        report["butees"][f"{k}_{lab}"] = free(args["g"], args["c"], args["h"], mov)[:4]
report["limites"] = lims
print(json.dumps(report, indent=1, ensure_ascii=False))

# capteur X : la plaque MP-018 n'arrive pas jusqu'à MP-006 (butée = écrou X contre le palier FK) :
# le capteur M12 est vissé à travers MP-006 et dépasse à l'intérieur pour voir la tranche de MP-018 à 1 mm.
y_face = 573.3 + lims["c"][0] - 1.0
gp[:] = [t for t in gp if not t[0].startswith("capteur_X")]
addg("capteur_X_IWF12", place_local(sensor_m12(60.0), "y", -1, (-6.4, 254.0), y_face), "capteur")
addg("capteur_X_ecrou_ext", place_local(m12_nut(0.0), "y", -1, (-6.4, 254.0), -25.5), "inox")
addg("capteur_X_ecrou_int", place_local(m12_nut(-5.0), "y", -1, (-6.4, 254.0), -15.5), "inox")
report["capteur_X_depasse_mm"] = round(y_face + 15.5, 1)

# position par défaut = milieu des courses
g0 = round((lims["g"][0] + lims["g"][1]) / 2, 1)
c0 = round((lims["c"][0] + lims["c"][1]) / 2, 1)
h0 = round((lims["h"][0] + lims["h"][1]) / 2, 1)
P = placed(g0, c0, h0)

# ================================================================ EXPORT
loc = cq.Location(cq.Vector(W_BASE / 2, -450.0, 40), cq.Vector(0, 0, 1), 90)
top = cq.Assembly(name="CNC_Teys_Cocset_machine", loc=loc)
NOMS = [  # préfixe interne -> nom affiché dans Fusion (fonction en clair + référence)
    ("MP-001", "MP-001 plaque avant droite (moteur Y droit)"), ("MP-002", "MP-002 plaque avant gauche (moteur Y gauche)"),
    ("MP-003_AR_droite", "MP-003 plaque arrière droite (palier FF12 Y)"), ("MP-003_AR_gauche", "MP-003 plaque arrière gauche (palier FF12 Y)"),
    ("MP-004", "MP-004 plaque chariot Y droite (sous le portique)"), ("MP-005", "MP-005 plaque chariot Y gauche (sous le portique)"),
    ("MP-006", "MP-006 flasque droite du portique (moteur X)"), ("MP-007", "MP-007 flasque gauche du portique (palier FF12 X)"),
    ("MP-008", "MP-008 raidisseur arrière du portique"),
    ("MP-009_palier_fixe_Y_D", "MP-009 plaque palier FK12 Y droite"), ("MP-009_palier_fixe_Y_G", "MP-009 plaque palier FK12 Y gauche"),
    ("MP-009_palier_fixe_X", "MP-009 plaque palier FK12 X"),
    ("MP-010_support_ecrou_Y_droite", "MP-010 bloc écrou à billes Y droit (court)"), ("MP-010_support_ecrou_Y_gauche", "MP-010 bloc écrou à billes Y gauche (court)"),
    ("MP-011", "MP-011 bloc écrou à billes X (long)"), ("MP-012", "MP-012 bloc écrou à billes Z"),
    ("MP-013", "MP-013 support chaîne porte-câbles Y"), ("MP-014", "MP-014 plaque broche"),
    ("MP-015", "MP-015 plaque palier FK12 Z"), ("MP-016", "MP-016 plaque basse chariot X (palier FF12 Z)"),
    ("MP-017", "MP-017 plaque haute chariot X (moteur Z)"), ("MP-018", "MP-018 plaque arrière chariot X"),
]


def nom_fusion(n):
    """Nom lisible ; sans accents (le STEP de CadQuery les double-encode et Fusion les affiche mal)."""
    for k, v in NOMS:
        if n.startswith(k):
            n = v
            break
    return unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()


CATS = [  # (sous-dossier Fusion, test sur le nom interne) — le premier qui correspond gagne
    ("visserie", lambda n: n.startswith(FIX) and not n.startswith("vis_a_billes")),
    ("plaques_MP", lambda n: n.startswith("MP-")),
    ("profiles_alu", lambda n: n.startswith(("profile", "poutre", "traverse"))),
    ("rails_et_patins", lambda n: n.startswith(("rail", "patin"))),
    ("vis_a_billes_et_paliers", lambda n: n.startswith(("vis_a_billes", "palier", "ecrou_SFU", "accouplement", "entretoise"))),
    ("moteurs", lambda n: n.startswith("moteur")),
    ("capteurs", lambda n: n.startswith("capteur")),
    ("broche", lambda n: n.startswith(("broche", "fraise"))),
    ("equerres_et_plaques_JLC", lambda n: True),
]
NOMS_COMPOSANTS = [  # préfixes internes -> libellés
    ("moteur_iCL57_", "moteur iCL57 axe "), ("palier_FK12_", "palier fixe FK12 "), ("palier_FF12_", "palier libre FF12 "),
    ("ecrou_SFU1605_", "ecrou a billes SFU1605 "), ("vis_a_billes_", "vis a billes "), ("accouplement_", "accouplement CXGB "),
    ("entretoise_", "entretoise M5 "), ("capteur_", "capteur "), ("rail_", "rail "), ("patin_", "patin "),
    ("profile_", "profile "), ("poutre_portique_", "poutre portique "), ("traverse_", "traverse "),
    ("equerre_TPDC3534_", "equerre TPDC3534 "), ("equerre_plateau_", "equerre fixation plateau "), ("TPDD_2040Y_", "plaque TPDD "),
]


def nom_lisible(n):
    n = nom_fusion(n)
    for k, v in NOMS_COMPOSANTS:
        if n.startswith(k):
            n = v + n[len(k):].replace("_", " ")
            break
    return n


for gname in ("1_bati", "2_portique", "3_chariot_X", "4_chariot_Z"):
    sub = cq.Assembly(name=gname)
    folders = {}
    used = Counter()
    for n, s, col in P[gname]:
        cat = next(c for c, f in CATS if f(n))
        if cat not in folders:
            folders[cat] = cq.Assembly(name=f"{cat}_{gname[2:]}")
        nm = n if cat == "visserie" else nom_lisible(n)
        used[nm] += 1
        if used[nm] > 1:
            nm = f"{nm} ({used[nm]})"
        folders[cat].add(cq.Workplane().add(s), name=nm, color=col)
    for cat, _ in CATS:
        if cat in folders:
            sub.add(folders[cat], name=f"{cat}_{gname[2:]}")
    top.add(sub, name=gname)
top.save(os.path.join(OUT, "CNC_machine_complete.step"))

# courses dans le repère Fusion (X = 350 - y, Y = x - 450, Z = z + 40 ; en mm, relatives à la position exportée)
fus = {
    "Y": {"min": round(lims["g"][0] - g0, 1), "max": round(lims["g"][1] - g0, 1)},
    "X": {"min": round(-(lims["c"][1] - c0), 1), "max": round(-(lims["c"][0] - c0), 1)},
    "Z": {"min": round(lims["h"][0] - h0, 1), "max": round(lims["h"][1] - h0, 1)},
    "course_mm": {"X": round(lims["c"][1] - lims["c"][0], 1), "Y": round(lims["g"][1] - lims["g"][0], 1), "Z": round(lims["h"][1] - lims["h"][0], 1)},
    "position_exportee": {"g": g0, "c": c0, "h": h0},
}
report["visserie_auto"] = dict(sorted(VISSERIE_STATS.items()))
report["trous_sans_vis"] = [f"{a} Ø{b}" for a, b, *_ in VISSERIE_LIBRES]
json.dump({"fusion": fus, "rapport": report}, open(os.path.join(OUT, "courses.json"), "w"), indent=1, ensure_ascii=False)
print("courses Fusion :", fus)

mdir = "/tmp/machine_mesh"; os.makedirs(mdir, exist_ok=True)
meta = []
for gname in P:
    for n, s, col in P[gname]:
        p = os.path.join(mdir, n + ".stl")
        cq.exporters.export(cq.Workplane().add(s), p, tolerance=0.4, angularTolerance=0.4)
        meta.append((n, p, col.toTuple()[:3], gname))
json.dump(meta, open(os.path.join(mdir, "meta.json"), "w"))

# ================================================================ SCRIPT FUSION (glissières)
fdir = os.path.join(OUT, "fusion_CNC_glissieres")
os.makedirs(fdir, exist_ok=True)
tpl = open(os.path.join(HERE, "fusion_template.py"), encoding="utf-8").read()
open(os.path.join(fdir, "fusion_CNC_glissieres.py"), "w", encoding="utf-8").write(tpl.replace("__COURSES__", json.dumps(fus)))
json.dump({"autodeskProduct": "Fusion360", "type": "script", "author": "CNC Teys Cocset (fork)",
           "description": {"": "Pose les glissières X, Y, Z avec les butées sur CNC_machine_complete.step"},
           "supportedOS": "windows|mac", "editEnabled": True},
          open(os.path.join(fdir, "fusion_CNC_glissieres.manifest"), "w"), indent=1)
print("script Fusion écrit")
