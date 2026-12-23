"""Visserie complète posée automatiquement dans les trous des plaques JLCCNC (exécuté par machine_3d.py).

Principe : pour chaque trou des plaques MP-0xx (position machine par défaut), on regarde de chaque côté
de la plaque quelle pièce touche (sonde en disque juste au-delà de la face). Une table de règles,
tirée du manuel d'assemblage (§ 4 à 7), dit alors quelle vis, rondelle et écrou mettre :
longueur, tête de quel côté, écrou en T dans la rainure ou écrou hexagonal en bout.

Sortie : G[...] / gp / cx / cz complétés avec des pièces nommées « vis_…, rondelle_…, ecrou_… »,
plus `VISSERIE_STATS` (comptage par référence) pour le contrôle avec la BOM.
"""
import re
import math
from collections import Counter, defaultdict
import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder, GeomAbs_Cone

# --------------------------------------------------------------------------- géométrie normalisée
WASHER_T = {3: 0.5, 4: 0.8, 5: 1.0, 6: 1.6}        # ISO 7089
WASHER_OD = {3: 7.0, 4: 9.0, 5: 10.0, 6: 12.0}
NUT_S = {3: 5.5, 4: 7.0, 5: 8.0, 6: 10.0}          # surplats
NUT_M = {3: 2.4, 4: 5.0, 5: 5.0, 6: 6.0}           # hauteur (écrous freinés EMLC pour M4/M5)


def _chc(d, L):
    """CHC ISO 4762 : dessous de tête z=0, tête vers -z (Ø1,5d × d, six pans creux), tige vers +z."""
    head = cq.Workplane("XY").circle(0.75 * d).extrude(-d)
    head = head.cut(cq.Workplane("XY").workplane(offset=-d).polygon(6, 0.5 * d / math.cos(math.pi / 6)).extrude(0.5 * d))
    return head.union(cq.Workplane("XY").circle(d / 2).extrude(L)).val()


def _fhc(d, L):
    """Tête fraisée (ISO 10642 / Torx GB/T 2673) : dessus de tête z=0 au ras de la plaque, cône à 90°, L hors tout."""
    hk = 0.5 * d * 1.0 + 0.1
    head = cq.Solid.makeCone(d, d / 2, hk, cq.Vector(0, 0, 0), cq.Vector(0, 0, 1))
    shank = cq.Solid.makeCylinder(d / 2, L - hk, cq.Vector(0, 0, hk), cq.Vector(0, 0, 1))
    return head.fuse(shank).clean()


def _washer(d):
    t = WASHER_T[d]
    return cq.Workplane("XY").circle(WASHER_OD[d] / 2).circle(d / 2 + 0.2).extrude(t).val(), t


def _nut(d):
    s, m = NUT_S[d], NUT_M[d]
    return cq.Workplane("XY").polygon(6, s / math.cos(math.pi / 6)).circle(d / 2).extrude(m).val()


def _tnut(d):
    """Écrou en T coulissant série 20 : col dans l'ouverture (z 0..1,8), aile trapézoïdale sous la lèvre. Rainure le long de x."""
    pts = [(-2.9, 0.1), (2.9, 0.1), (2.9, 1.9), (5.2, 1.9), (3.3, 5.6), (-3.3, 5.6), (-5.2, 1.9), (-2.9, 1.9)]
    b = cq.Workplane("YZ").polyline(pts).close().extrude(10).translate((-5, 0, 0))
    return b.cut(cq.Workplane("XY").circle(d / 2).extrude(8)).val()


_cache = {}


def _proto(kind, d, L=0):
    k = (kind, d, L)
    if k == ("tnut", 5, 0) and k not in _cache:
        try:
            import jlc_models
            j = jlc_models.tnut_m5()
        except Exception:
            j = None
        if j is not None:
            _cache[k] = j
    if k not in _cache:
        _cache[k] = {"chc": lambda: _chc(d, L), "fhc": lambda: _fhc(d, L), "nut": lambda: _nut(d),
                     "tnut": lambda: _tnut(d), "washer": lambda: _washer(d)[0]}[kind]()
    return _cache[k]


def _frame(shape, origin, z, x):
    pl = cq.Plane(origin=origin.toTuple(), xDir=x.toTuple(), normal=z.toTuple())
    return shape.moved(cq.Location(pl))


# --------------------------------------------------------------------------- trous des plaques
def _V(t):
    return cq.Vector(*t)


def plate_holes(shape):
    """Trous (cylindres ± fraisures) groupés par axe. Renvoie dicts {d, p0, dia, cone_t, t0, t1}."""
    grp = []
    for f in shape.Faces():
        ad = BRepAdaptor_Surface(f.wrapped)
        t = ad.GetType()
        if t not in (GeomAbs_Cylinder, GeomAbs_Cone):
            continue
        c = ad.Cylinder() if t == GeomAbs_Cylinder else ad.Cone()
        ax = c.Axis()
        dv = _V((ax.Direction().X(), ax.Direction().Y(), ax.Direction().Z()))
        lv = _V((ax.Location().X(), ax.Location().Y(), ax.Location().Z()))
        if abs(dv.x) > 0.99:
            dv = _V((1, 0, 0))
        elif abs(dv.y) > 0.99:
            dv = _V((0, 1, 0))
        elif abs(dv.z) > 0.99:
            dv = _V((0, 0, 1))
        else:
            continue
        p0 = lv - dv * lv.dot(dv)
        ts = [_V(v.toTuple()).dot(dv) for v in f.Vertices()]
        if not ts:
            continue
        dia = 2 * (c.Radius() if t == GeomAbs_Cylinder else c.RefRadius())
        hit = None
        for g in grp:
            dist = (g["p0"] - p0).Length
            if (g["d"] - dv).Length < 1e-6 and (dist < 0.05 or (dist < 1.6 and g["cyl"] and abs(min(g["cyl"]) - dia) < 0.6)):
                hit = g                                   # coaxial (lamage, fraisure) ou trou oblong (2 cylindres proches)
                break
        if hit is None:
            hit = {"d": dv, "p0": p0, "cyl": [], "cone_t": [], "t": [], "cyl_t": []}
            grp.append(hit)
        if t == GeomAbs_Cone:
            hit["cone_t"] += ts
            hit["t"] += ts
        else:
            hit["cyl"].append(dia)
            hit["cyl_t"].append((dia, min(ts), max(ts)))
    out = []
    for g in grp:
        if not g["cyl"]:
            continue
        dia = round(min(g["cyl"]), 2)
        if not (3.0 <= dia <= 6.6):
            continue
        # trou + lamage éventuel (cylindre coaxial 1,4…2,4 × d) : la tête s'appuie au fond du lamage
        tt = [a for dd, a, b in g["cyl_t"] if dd <= 2.4 * dia] + [b for dd, a, b in g["cyl_t"] if dd <= 2.4 * dia] + g["t"]
        t0, t1 = min(tt), max(tt)
        cb = [(a, b) for dd, a, b in g["cyl_t"] if 1.4 * dia <= dd <= 2.4 * dia]
        hole_only = [(a, b) for dd, a, b in g["cyl_t"] if dd < 1.4 * dia]
        cb_seat = None
        if cb and hole_only:
            ca, cbb = cb[0]
            ha, hb = min(x[0] for x in hole_only), max(x[1] for x in hole_only)
            cb_seat = (-1, cbb) if abs(ca - t0) < 0.05 else (1, ca)   # (côté du lamage, t du fond)
        cone_side = 0
        if g["cone_t"]:
            cm = sum(g["cone_t"]) / len(g["cone_t"])
            cone_side = 1 if abs(cm - t1) < abs(cm - t0) else -1
        out.append({"d": g["d"], "p0": g["p0"], "dia": dia, "t0": t0, "t1": t1, "cone": cone_side, "cb": cb_seat})
    return out


def probe_side(p0, d, t, side, r, parts, exclude):
    """Pièces qui touchent la face de la plaque (disque de rayon r, épaisseur 0,6, à 0,2 au-delà)."""
    a = t + side * 0.2
    b = t + side * 0.8
    disk = cq.Solid.makeCylinder(r, 0.6, p0 + d * min(a, b), d)
    bb = disk.BoundingBox()
    hits = []
    for n, s, sb in parts:
        if n in exclude:
            continue
        if sb.xmax < bb.xmin or sb.xmin > bb.xmax or sb.ymax < bb.ymin or sb.ymin > bb.ymax or sb.zmax < bb.zmin or sb.zmin > bb.zmax:
            continue
        try:
            v = disk.intersect(s).Volume()
        except Exception:
            v = 0.0
        if v > 0.05:
            hits.append((v, n))
    hits.sort(reverse=True)
    return [n for v, n in hits]


# --------------------------------------------------------------------------- règles (manuel d'assemblage V1.0)
# plaque (regex), diamètres (min,max), fraisé ?, partenaire (regex, côté opposé à la tête sauf head_on_partner)
#   -> vis (type, d, L), rondelle sous tête, écrou ('T' rainure, 'hex' en bout, None = taraudé),
#      head_on_partner + head_extra : tête posée sur la pièce partenaire (bride moteur / palier / écrou à billes),
#      grip_extra : épaisseur à traverser après la plaque avant l'écrou (bride du palier FK).
try:   # épaisseur de bride sous la tête : 5,3 mm sur le modèle JLCMC iCL57, 10 sur le moteur dessiné
    import jlc_models as _j
    _MOTEUR_BRIDE = 5.3 if _j.motor() else 10.0
except Exception:
    _MOTEUR_BRIDE = 10.0

R = [
    # § 4.1 / 4.3 bâti
    dict(p=r"MP-00[123]", dia=(6.0, 6.6), csk=False, q=r"profile", vis=("chc", 6, 20), w=True, nut=None, ref="§4.1/4.3 M6×20 + rondelle"),
    dict(p=r"MP-00[123]", dia=(5.0, 5.4), csk=False, q=r"traverse", vis=("chc", 5, 14), w=True, nut=None, ref="§4.3 M5×14 + rondelle (traverses d'extrémité)"),
    dict(p=r"MP-00[12]", dia=(5.0, 5.4), csk=True, q=r"entretoise", vis=("fhc", 5, 14), w=False, nut=None, ref="§6.6 M5×14 fraisée (entretoises palier fixe)"),
    dict(p=r"MP-00[12]|MP-006|MP-017", dia=(5.0, 6.6), csk=False, q=r"moteur_iCL57_.*(flasque|corps)", vis=("chc", 5, 25), w=True, nut="hex",
         head_on_partner=True, head_extra=_MOTEUR_BRIDE, ref="§7.6 M5×25 + rondelle + écrou (moteur)"),
    dict(p=r"MP-003|MP-007|MP-016", dia=(4.3, 4.7), csk=False, q=r"palier_FF12", vis=("chc", 4, 20), w=True, nut="hex",
         head_on_partner=True, head_extra=7.0, ref="§6.6/7.4 M4×20 + rondelle + écrou (palier FF12)"),
    # § 5.1 / 6 portique
    dict(p=r"MP-00[45]", dia=(5.0, 5.4), csk=True, q=r"patin", vis=("fhc", 5, 20), w=False, nut=None, ref="§5.1 M5×20 fraisée (patins Y)"),
    dict(p=r"MP-00[45]", dia=(5.0, 5.4), csk=False, q=r"poutre", vis=("chc", 5, 16), w=True, nut="T", ref="§6.4 M5×16 + rondelle + écrou T (portique)"),
    dict(p=r"MP-00[67]", dia=(6.0, 6.6), csk=True, q=r"MP-010", vis=("fhc", 6, 25), w=False, nut=None, ref="§6.2 M6×25 fraisée (MP-010)"),
    dict(p=r"MP-00[67]", dia=(6.0, 6.6), csk=False, q=r"poutre", vis=("chc", 6, 20), w=True, nut=None, ref="§6.3 M6×20 + rondelle (poutres)"),
    dict(p=r"MP-006|MP-017", dia=(5.0, 5.4), csk=True, q=r"entretoise", vis=("fhc", 5, 14), w=False, nut=None, ref="§6.6/7.4 M5×14 fraisée (entretoises)"),
    dict(p=r"MP-008", dia=(5.0, 5.4), csk=False, q=r"poutre", vis=("chc", 5, 10), w=True, nut="T", ref="§6.3 M5×10 + rondelle + écrou T (raidisseur)"),
    dict(p=r"MP-013", dia=(5.0, 5.4), csk=False, q=r"poutre", vis=("chc", 5, 12), w=True, nut="T", ref="§7.8 M5×12 + rondelle + écrou T (support chaîne)"),
    # § 6.5 sous-ensemble vis à billes
    dict(p=r"MP-009|MP-015", dia=(4.0, 4.4), csk=False, q=r"palier_FK12", vis=("chc", 4, 20), w=False, nut="hex",
         head_on_partner=True, head_extra=6.0, no_nut_washer=True, probe_r=0.8,
         ref="§6.5 M4×20 + écrou, sans rondelle (tête sur la bride du FK12, écrou côté vis à billes)"),
    dict(p=r"MP-009|MP-015", dia=(5.0, 5.4), csk=False, q=r"entretoise", vis=("chc", 5, 14), w=True, nut=None, ref="§6.5 M5×14 + rondelle (entretoises)"),
    dict(p=r"MP-01[012]", dia=(5.3, 5.7), csk=False, q=r"ecrou_SFU1605", vis=("chc", 5, 50), w=True, nut="hex", nut_w=True,
         head_on_partner=True, head_extra=10.0, ref="§6.6/7.3/7.4 M5×50 + 2 rondelles + écrou (écrou à billes)"),
    # § 7 chariots
    dict(p=r"MP-018", dia=(5.0, 5.4), csk=True, q=r"patin", vis=("fhc", 5, 20), w=False, nut=None, ref="§7.3 M5×20 fraisée (patins X)"),
    dict(p=r"MP-018", dia=(5.0, 5.4), csk=True, q=r"profile", vis=("fhc", 5, 12), w=False, nut="T", ref="§7.1 M5×12 fraisée + écrou T (profilés chariot)"),
    dict(p=r"MP-018", dia=(6.0, 6.6), csk=True, q=r"MP-011", vis=("fhc", 6, 25), w=False, nut=None, ref="§7.3 M6×25 fraisée (MP-011)"),
    dict(p=r"MP-017", dia=(6.0, 6.6), csk=False, q=r"profile", vis=("chc", 6, 20), w=True, nut=None, ref="§7.1 M6×20 + rondelle (plaque haute)"),
    dict(p=r"MP-016", dia=(6.0, 6.6), csk=True, q=r"profile", vis=("fhc", 6, 20), w=False, nut=None, ref="§7.4 M6×20 fraisée (plaque basse)"),
    dict(p=r"MP-014", dia=(3.0, 3.4), csk=True, q=r"patin", vis=("fhc", 3, 20), w=False, nut=None, ref="§7.5 M3×20 fraisée (patins Z)"),
    dict(p=r"MP-014", dia=(6.0, 6.6), csk=True, q=r"MP-012", vis=("fhc", 6, 25), w=False, nut=None, ref="§7.5 M6×25 fraisée (MP-012)"),
]


def _length_axis(shape):
    bb = shape.BoundingBox()
    L = {"x": bb.xlen, "y": bb.ylen, "z": bb.zlen}
    k = max(L, key=L.get)
    return {"x": _V((1, 0, 0)), "y": _V((0, 1, 0)), "z": _V((0, 0, 1))}[k]


def _perp(d):
    return _V((0, 0, 1)) if abs(d.z) < 0.9 else _V((1, 0, 0))


def build(placed_groups, plate_filter=r"^MP-0"):
    """placed_groups : {groupe: [(nom, solide, couleur)]} à la position par défaut.
    Renvoie {groupe: [(nom, solide placé, type)]}, stats, liste des trous non équipés."""
    parts = []
    owner = {}
    for g, lst in placed_groups.items():
        for n, s, c in lst:
            if n.startswith(("vis_", "rondelle_", "ecrou_M", "ecrou_T")) and not n.startswith("vis_a_billes"):
                continue
            parts.append((n, s, s.BoundingBox()))
            owner[n] = (g, s)
    out = defaultdict(list)
    stats = Counter()
    unused = []
    seen = set()
    for g, lst in placed_groups.items():
        for pname, pshape, _ in lst:
            if not re.match(plate_filter, pname):
                continue
            for h in plate_holes(pshape):
                key = (pname, tuple(round(v, 0) for v in h["p0"].toTuple()), h["d"].toTuple())
                if key in seen:
                    continue
                seen.add(key)
                r = 0.5 * h["dia"] + 2.2
                sides = {s_: probe_side(h["p0"], h["d"], h["t0"] if s_ < 0 else h["t1"], s_, r, parts, {pname}) for s_ in (-1, 1)}
                done = False
                for rule in R:
                    if not re.match(rule["p"], pname) or not (rule["dia"][0] <= h["dia"] <= rule["dia"][1]):
                        continue
                    if rule["csk"] != (h["cone"] != 0):
                        continue
                    sd = sides
                    if rule.get("probe_r"):                  # sonde plus serrée (ex. bride du FK12 et non son corps voisin)
                        rr = 0.5 * h["dia"] + rule["probe_r"]
                        sd = {s_: probe_side(h["p0"], h["d"], h["t0"] if s_ < 0 else h["t1"], s_, rr, parts, {pname}) for s_ in (-1, 1)}
                    for ps in (-1, 1):                       # côté partenaire
                        if rule["csk"] and ps == h["cone"]:
                            continue
                        mates = [n for n in sd[ps] if re.search(rule["q"], n)]
                        if not mates:
                            continue
                        _place(out, stats, g, pname, h, ps, mates[0], rule, owner)
                        done = True
                        break
                    if done:
                        break
                if not done:
                    unused.append((pname, h["dia"], h["cone"] != 0, [n for n in sides[-1][:2]], [n for n in sides[1][:2]]))
    return out, stats, unused


def _place(out, stats, g, pname, h, ps, mate, rule, owner):
    d_axis, p0 = h["d"], h["p0"]
    t_part = h["t1"] if ps > 0 else h["t0"]          # face côté partenaire
    t_free = h["t0"] if ps > 0 else h["t1"]          # face côté libre
    kind, dm, L = rule["vis"]
    tag = f"{pname.split('_')[0]}_{len(out[g]):03d}"
    xdir = _perp(d_axis)
    if rule.get("head_on_partner"):
        # tête sur la bride de la pièce partenaire, tige qui traverse la plaque, écrou côté libre
        shank = d_axis * (-ps)
        t_head = t_part + ps * rule.get("head_extra", 0.0)
        t_nut = t_free
    else:
        shank = d_axis * ps
        t_head = t_free
        if h.get("cb") and h["cb"][0] == -ps:          # tête dans le lamage
            t_head = h["cb"][1]
        t_nut = t_part + ps * rule.get("grip_extra", 0.0) if rule["nut"] == "hex" else t_part
    head_pt = p0 + d_axis * t_head
    # rondelle sous tête
    off = 0.0
    lbl = f"M{dm}x{L}"
    if rule["w"] and kind == "chc":
        wt = WASHER_T[dm]
        out[g].append((f"rondelle_M{dm}_{tag}", _frame(_proto("washer", dm), head_pt - shank * wt, shank, xdir), "rondelle"))
        stats[f"rondelle M{dm}"] += 1
        off = wt
    vis_origin = head_pt - shank * off
    out[g].append((f"vis_{lbl}_{'fraisee' if kind == 'fhc' else 'CHC'}_{tag}", _frame(_proto(kind, dm, L), vis_origin, shank, xdir), "vis"))
    stats[f"vis {lbl} {'fraisée' if kind == 'fhc' else 'CHC'}"] += 1
    nut = rule["nut"]
    if nut == "hex":
        np_ = p0 + d_axis * t_nut
        if (rule.get("nut_w") or rule.get("head_on_partner")) and not rule.get("no_nut_washer"):
            wt = WASHER_T[dm]
            out[g].append((f"rondelle_M{dm}_{tag}_e", _frame(_proto("washer", dm), np_, shank, xdir), "rondelle"))
            stats[f"rondelle M{dm}"] += 1
            np_ = np_ + shank * wt
        out[g].append((f"ecrou_M{dm}_{tag}", _frame(_proto("nut", dm), np_, shank, xdir), "ecrou"))
        stats[f"écrou M{dm}"] += 1
    elif nut == "T":
        mshape = owner[mate][1]
        lax = _length_axis(mshape)
        if abs(lax.dot(shank)) > 0.9:                # rainure perpendiculaire à l'axe de la vis : prendre l'autre grand côté
            bb = mshape.BoundingBox()
            cand = [(bb.xlen, _V((1, 0, 0))), (bb.ylen, _V((0, 1, 0))), (bb.zlen, _V((0, 0, 1)))]
            cand = [c for c in cand if abs(c[1].dot(shank)) < 0.1]
            lax = max(cand, key=lambda c: c[0])[1]
        np_ = p0 + d_axis * t_part
        out[g].append((f"ecrou_T_M{dm}_{tag}", _frame(_proto("tnut", dm), np_, shank, lax), "ecrou_T"))
        stats[f"écrou en T M{dm}"] += 1
