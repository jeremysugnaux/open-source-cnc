"""Câbles de la machine + chaînes porte-câbles + supports de chaîne (manuel § 7.7-7.8), en STEP séparé
à insérer dans la même conception Fusion que CNC_machine_complete.step (même origine, même position des axes).

Câbles = ceux commandés (Conrad 23 déc. + FD 810 2×1 déjà reçu), diamètres des fiches Lapp :
  UNITRONIC FD CY 5×0,34 (609288) Ø 6,5 · ÖLFLEX FD CLASSIC 810 2×1 (600775) Ø 6,1
  ÖLFLEX CHAIN 809 CY 4G1 (609489) Ø 7,5 · ÖLFLEX FD CLASSIC 810 3G1,5 (602051) Ø 7,4
Trajets : moteurs / capteurs -> chaîne X -> chaîne Y -> une seule descente vers l'armoire, coin avant droit.
Les chaînes et les câbles sont figés dans la position exportée des axes (g, c, h de courses.json).
Usage : python3 sources/cables_3d.py [dossier_sortie]
"""
import sys, os, math, json
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."

CABLE = {  # réf -> (Ø, libellé, couleur de repérage)
    "609288": (6.5, "UNITRONIC FD CY 5x0,34 (609288)", (0.15, 0.65, 0.25)),
    "600775": (6.1, "OLFLEX FD 810 2x1 (600775)", (0.85, 0.15, 0.12)),
    "609489": (7.5, "OLFLEX CHAIN 809 CY 4G1 (609489)", (0.95, 0.55, 0.05)),
    "602051": (7.4, "OLFLEX FD 810 3G1,5 terre (602051)", (0.85, 0.8, 0.1)),
}
SORTIE_Z = -150.0          # bas de la descente vers l'armoire (sous le dessus de la table, z = -40)

# ---------------------------------------------------------------- chaînes (position exportée)
# Chaîne Y (BKLR 20×50 R100) : plan y = YC, brin bas posé sur les supports (z 0…28), brin haut sous MP-013.
YC, RY, ZY_BAS, XF_Y, XM_Y, LY = -125.0, 100.0, 14.0, 40.0, 530.0, 1200.0
XLOOP_Y = ((LY - math.pi * RY) + XM_Y + XF_Y) / 2
# Chaîne X (BKLL 18×37 R75, 855 mm) : plan x = XC, brin bas sur la poutre haute, brin haut sur MP-017.
XC, RX, ZX_BAS, YF_X, YM_X, LX = 462.0, 75.0, 290.0, 20.0, 300.0, 855.0
YLOOP_X = ((LX - math.pi * RX) + YM_X + YF_X) / 2


def chain_y(w, d):
    """Trajet d'un câble dans la chaîne Y : décalage w en largeur (y), d radial (+ = côté intérieur de la boucle)."""
    y, xv = YC + w, XLOOP_Y + RY - d
    return [(XM_Y, y, ZY_BAS + 2 * RY - d), (xv, y, ZY_BAS + 2 * RY - d), (xv, y, ZY_BAS + d), (XF_Y, y, ZY_BAS + d)], {1: RY - d, 2: RY - d}


def chain_x(w, d=0.0):
    x, yv = XC + w, YLOOP_X + RX - d
    return [(x, YM_X, ZX_BAS + 2 * RX - d), (x, yv, ZX_BAS + 2 * RX - d), (x, yv, ZX_BAS + d), (x, YF_X, ZX_BAS + d)], {1: RX - d, 2: RX - d}


# ---------------------------------------------------------------- géométrie
def path_wire(pts, radii, rdef):
    """Polyligne aux coins arrondis (rayon par défaut rdef, ou radii[i] au coin i)."""
    P = [cq.Vector(*p) for p in pts]
    # supprimer les points doublés / alignés
    Q = [P[0]]
    for p in P[1:]:
        if (p - Q[-1]).Length > 1e-6:
            Q.append(p)
    edges, cur = [], Q[0]
    for i in range(1, len(Q) - 1):
        a, b, c = Q[i - 1], Q[i], Q[i + 1]
        u, v = (a - b).normalized(), (c - b).normalized()
        cosang = max(-1.0, min(1.0, u.dot(v)))
        if abs(cosang + 1) < 1e-6:     # aligné
            continue
        half = math.acos(cosang) / 2
        r = radii.get(i, rdef)
        t = r / math.tan(half)
        t = min(t, (a - b).Length * (0.5 if i > 1 else 0.95), (c - b).Length * (0.5 if i < len(Q) - 2 else 0.95))
        r = t * math.tan(half)
        p1, p2 = b + u * t, b + v * t
        bis = (u + v).normalized()
        mid = b + bis * (r / math.sin(half) - r)
        if (p1 - cur).Length > 1e-6:
            edges.append(cq.Edge.makeLine(cur, p1))
        edges.append(cq.Edge.makeThreePointArc(p1, mid, p2))
        cur = p2
    edges.append(cq.Edge.makeLine(cur, Q[-1]))
    return cq.Wire.assembleEdges(edges)


def tube(pts, dia, radii=None, rdef=None):
    w = path_wire(pts, radii or {}, rdef or max(2.5 * dia, 12))
    e0 = w.Edges()[0]
    o, t = e0.startPoint(), e0.tangentAt(0)
    prof = cq.Wire.makeCircle(dia / 2, o, t)
    return cq.Solid.sweep(prof, [], w, transitionMode="round"), w.Length()


def chain_body(pts, radii, width, height, wall=4.0):
    """Chaîne dessinée par ses deux flasques (on voit les câbles entre les deux)."""
    w = path_wire(pts, radii, 50)
    e0 = w.Edges()[0]
    o, t = e0.startPoint(), e0.tangentAt(0)
    nz = cq.Vector(0, 0, 1) if abs(t.z) < 0.9 else cq.Vector(1, 0, 0)
    side = t.cross(nz).normalized()   # direction de la largeur
    up = side.cross(t).normalized()
    out = []
    for s in (-1, 1):
        c = o + side * (s * (width / 2 - wall / 2))
        pl = cq.Plane(origin=c, xDir=side, normal=t)
        f = cq.Workplane(pl).rect(wall, height).val()
        out.append(cq.Solid.sweep(f, [], w, transitionMode="right"))
    return cq.Compound.makeCompound(out)


# ---------------------------------------------------------------- trajets
# Points de départ (position exportée, repère de machine_3d.py) :
MY_D, MY_G = (-104.3, -46.5, 70.0), (-104.3, 746.5, 70.0)      # bout du variateur intégré iCL57 (vers -x)
MX = (449.9, -121.8, 195.0)                                     # moteur X, bout vers -y
MZ = (376.5, 360.5, 522.8)                                      # moteur Z, bout vers +z
CY_D, CY_G = (958.0, 12.5, 109.5), (958.0, 687.5, 109.5)        # capteurs Y (queue vers +x)
CX = (411.8, -63.1, 254.0)                                      # capteur X (queue vers -y)
CZ = (347.8, 426.6, 476.5)                                      # capteur Z (queue vers +z)
BROCHE = (298.0, 405.5, 360.0)                                  # sortie câble broche (côté +y, estimée)
TERRE = (347.4, 436.0, 342.6)                                   # cosse sur le dessus de MP-014

# Emplacements dans la chaîne Y (w, d) et la chaîne X (w)
SY = {"sig_X": (-18, 4.5), "pw_X": (-18, -4.5), "cap_X": (-6, 4.5),
      "terre": (-6, -4.5), "cap_Z": (6, 4.5), "pw_Z": (6, -4.5), "sig_Z": (18, 4.5), "broche": (18, -4.5)}
SX = {"terre": -14.4, "cap_Z": -7.2, "pw_Z": 0.0, "sig_Z": 7.2, "broche": 14.4}

cables = []   # (nom, réf, points, rayons forcés)


def add(name, ref, *segments):
    pts, radii = [], {}
    for seg in segments:
        if isinstance(seg, tuple) and len(seg) == 2 and isinstance(seg[1], dict):
            p, r = seg
            base = len(pts)
            if pts and (cq.Vector(*pts[-1]) - cq.Vector(*p[0])).Length < 1e-6:
                p = p[1:]
                base -= 1
                r = {k: v for k, v in r.items()}
            for k, v in r.items():
                radii[base + k] = v
            pts += list(p)
        else:
            pts.append(seg)
    cables.append((name, ref, pts, radii))


def drop(y, z, x):
    """Fin commune : vers -x jusqu'à la colonne x, puis descente vers l'armoire."""
    return [(x, y, z), (x, y, SORTIE_Z)]


# Colonnes de descente (coin avant droit) : à y égal, le câble le plus bas descend en premier (x plus grand).
COL = iter([-120 - 9 * i for i in range(20)])


def via_chains_x_y(key, ref, debut, wx_side_z):
    """Câble du chariot : debut -> chaîne X -> transition -> chaîne Y -> sortie."""
    wy, dy = SY[key]
    wx = SX[key]
    cx_pts, cx_r = chain_x(wx)
    cy_pts, cy_r = chain_y(wy, dy)
    xa = XC + wx
    yy = YC + wy
    xdrop = 487.0 if dy > 0 else 507.0
    ztr = 290.0 if dy > 0 else 300.0
    mid = [(xa, YF_X - 20, ZX_BAS), (xa, yy, ztr), (xdrop, yy, ztr), (xdrop, yy, cy_pts[0][2]), (XM_Y - 1, yy, cy_pts[0][2])]
    return debut + [(xa, 270.0, wx_side_z), (xa, 270.0, cx_pts[0][2]), (xa, YM_X - 1, cx_pts[0][2])], (cx_pts, cx_r), mid, (cy_pts, cy_r)


fin_y = {}   # câbles qui sortent de la chaîne Y côté fixe : (y, z)


def chariot(key, ref, name, debut, zside):
    a, cxs, mid, cys = via_chains_x_y(key, ref, debut, zside)
    yy, zz = cys[0][-1][1], cys[0][-1][2]
    fin_y[key] = (yy, zz)
    add(name, ref, *a, cxs, *mid, cys, *drop(yy, zz, None))


# --- chariot Z / X : 5 câbles par les deux chaînes
chariot("sig_Z", "609288", "Signaux moteur Z", [(MZ[0] + 7, MZ[1], MZ[2]), (MZ[0] + 7, MZ[1], 548), (MZ[0] + 7, 270, 548)], 548)
chariot("pw_Z", "600775", "36 V moteur Z", [(MZ[0] - 7, MZ[1], MZ[2]), (MZ[0] - 7, MZ[1], 536), (MZ[0] - 7, 270, 536)], 536)
chariot("cap_Z", "609288", "Capteur Z", [CZ, (CZ[0], CZ[1], 500), (330, CZ[1], 500), (330, 270, 500)], 500)
chariot("broche", "609489", "Broche", [BROCHE, (BROCHE[0], 425, BROCHE[2]), (BROCHE[0], 425, 562), (BROCHE[0], 270, 562)], 562)
chariot("terre", "602051", "Terre chariot Z", [TERRE, (TERRE[0], TERRE[1], 380), (315, TERRE[1], 380), (315, TERRE[1], 470), (315, 270, 470)], 470)

# --- portique : moteur X et capteur X entrent directement dans la chaîne Y
for key, ref, name, start in (("sig_X", "609288", "Signaux moteur X", (MX[0] + 6, MX[1], MX[2])),
                              ("pw_X", "600775", "36 V moteur X", (MX[0] - 6, MX[1], MX[2]))):
    wy, dy = SY[key]
    cy_pts, cy_r = chain_y(wy, dy)
    yy, z0 = YC + wy, cy_pts[0][2]
    fin_y[key] = (cy_pts[-1][1], cy_pts[-1][2])
    add(name, ref, start, (start[0], yy, start[2]), (start[0], yy, z0), (XM_Y - 1, yy, z0), (cy_pts, cy_r),
        *drop(cy_pts[-1][1], cy_pts[-1][2], None))
wy, dy = SY["cap_X"]
cy_pts, cy_r = chain_y(wy, dy)
yy, z0 = YC + wy, cy_pts[0][2]
add("Capteur X", "609288", CX, (CX[0], yy, CX[2]), (CX[0], yy, z0), (XM_Y - 1, yy, z0), (cy_pts, cy_r),
    *drop(cy_pts[-1][1], cy_pts[-1][2], None))

# --- bâti : moteurs Y et capteurs Y, sans chaîne
for name, ref, y in (("Signaux moteur Y droite", "609288", -40.0), ("36 V moteur Y droite", "600775", -53.0)):
    add(name, ref, (MY_D[0], y, MY_D[2]), *drop(y, MY_D[2], None))
for name, ref, y, xr, yend in (("Signaux moteur Y gauche", "609288", 740.0, -110.0, -70.0),
                               ("36 V moteur Y gauche", "600775", 753.0, -117.0, -62.0)):
    add(name, ref, (MY_G[0], y, MY_G[2]), (xr, y, MY_G[2]), (xr, y, 40), (xr, yend, 40), *drop(yend, 40, None))
# capteurs Y : contournent MP-003 par l'extérieur (y -86), puis longent le bâti sous les flasques du portique
add("Capteur Y droite", "609288", CY_D, (975, CY_D[1], CY_D[2]), (975, CY_D[1], 8), (975, -86, 8), (893, -86, 8), (893, -14, 8),
    (12, -14, 8), (12, -88, 8), *drop(-88, 8, None))
add("Capteur Y gauche", "609288", CY_G, (984, CY_G[1], CY_G[2]), (984, CY_G[1], 18), (984, -86, 18), (886, -86, 18), (886, -23, 18),
    (20, -23, 18), (20, -96, 18), *drop(-96, 18, None))

# colonnes de descente : le câble le plus bas descend le premier (x plus grand), à y égal ça évite tout croisement
order = sorted(range(len(cables)), key=lambda i: cables[i][2][-2][2])
for rank, i in enumerate(order):
    n, r, pts, rad = cables[i]
    xk = -128.0 - 9.0 * rank
    pts[-2] = (xk, pts[-2][1], pts[-2][2])
    pts[-1] = (xk, pts[-1][1], pts[-1][2])

# ---------------------------------------------------------------- assemblage
geo = json.load(open(os.path.join(OUT, "courses.json"))) if os.path.exists(os.path.join(OUT, "courses.json")) else {}
asm = cq.Assembly(name="cables_et_chaines")
ca = cq.Assembly(name="cables")
rows = []
for name, ref, pts, radii in cables:
    dia, lib, col = CABLE[ref]
    try:
        sol, L = tube(pts, dia, radii)
    except Exception as e:
        print("ECHEC", name, e)
        raise
    nm = f"{name} - {lib} - {L / 1000:.2f} m".replace(",", ".")
    ca.add(cq.Workplane().add(sol), name=nm.replace("é", "e").replace("è", "e"), color=cq.Color(*col))
    rows.append((name, ref, round(L / 1000, 2)))
asm.add(ca, name="cables")

ch = cq.Assembly(name="chaines_porte_cables")
py, ry = chain_y(0, 0)
ch.add(cq.Workplane().add(chain_body(py, ry, 64, 28)), name="chaine Y BKLR 20x50 R100 (longueur supposee 1,2 m)", color=cq.Color(0.12, 0.12, 0.12))
px, rx = chain_x(0)
ch.add(cq.Workplane().add(chain_body(px, rx, 47, 26)), name="chaine X 18x37 R75 (855 mm)", color=cq.Color(0.12, 0.12, 0.12))
asm.add(ch, name="chaines_porte_cables")

# supports de chaîne (§ 7.7) : profilé 20×40×156 + plaque TPDL + 2 équerres TPDC-206-5014
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jlc_models as jlc
su = cq.Assembly(name="supports_chaine_Y")
for xs in (95.0, 300.0, 630.0):   # entre les plaques TPDD ; celui de l avant touche la TPDD x150 du modèle (à décaler sur place)
    prof = cq.Solid.makeBox(40, 156, 20, cq.Vector(xs - 20, -156, -20))
    su.add(cq.Workplane().add(prof), name=f"support chaine profile 20x40x156 x{int(xs)}", color=cq.Color(0.78, 0.8, 0.83))
    s = jlc._load("TPDL-206-2040-ZP.step")
    pl = (jlc._comp(s).moved(cq.Location(cq.Plane(origin=(xs, -156, -10), xDir=(1, 0, 0), normal=(0, -1, 0))))
          if s else cq.Solid.makeBox(40, 5, 20, cq.Vector(xs - 20, -161, -20)))
    su.add(cq.Workplane().add(pl), name=f"plaque TPDL x{int(xs)}", color=cq.Color(0.15, 0.15, 0.15))
    s = jlc._load("TPDC3-206-5014-ZP.step")
    for sgn in (1, -1):
        if s:
            b = jlc._comp(s)
            if sgn > 0:   # ailes +x / -y, z -17…-3
                b = b.rotate(cq.Vector(), cq.Vector(1, 0, 0), 180).translate(cq.Vector(xs + 20, 0, -3))
            else:         # ailes -x / -y
                b = b.rotate(cq.Vector(), cq.Vector(0, 0, 1), 180).translate(cq.Vector(xs - 20, 0, -17))
        else:
            b = cq.Solid.makeBox(50, 4, 14, cq.Vector(xs + 20 if sgn > 0 else xs - 70, -4, -17))
        su.add(cq.Workplane().add(b), name=f"equerre TPDC5014 x{int(xs)} {'AR' if sgn > 0 else 'AV'}", color=cq.Color(0.6, 0.62, 0.65))
asm.add(su, name="supports_chaine_Y")

asm.save(os.path.join(OUT, "CNC_cables.step"))
json.dump({"cables_m_dessines": rows, "chaine_Y_boucle_x": XLOOP_Y, "chaine_X_boucle_y": YLOOP_X}, open(os.path.join(OUT, "cables.json"), "w"), indent=1, ensure_ascii=False)
for r in rows:
    print(r)

# maillages pour les rendus (rendus_cables.py)
MESH = os.environ.get("CNC_CABLES_MESH")
if MESH:
    os.makedirs(MESH, exist_ok=True)
    meta = []
    for i, (sh, nm, loc, col) in enumerate(asm):
        if sh is None:
            continue
        p = os.path.join(MESH, f"c{i}.stl")
        cq.exporters.export(sh.moved(loc) if loc else sh, p, tolerance=0.3, angularTolerance=0.3)
        meta.append([nm, p, list(col.toTuple()[:3]) if col else [0.5, 0.5, 0.5]])
    json.dump(meta, open(os.path.join(MESH, "meta.json"), "w"))
