"""Bride laterale imprimee : came a levier (vis M6 x 50 dans un insert du martyr) + 3 cales.
Usage : python3 bride_came.py <dossier de sortie>      (cadquery, shapely)"""
import math, sys, itertools
import cadquery as cq
from shapely.geometry import Polygon, Point, box
from shapely import affinity
from shapely.ops import unary_union

H = 8.0                       # hauteur, sous les pions (10)
K, R0, SPAN = 0.15, 31.0, 150 # spirale log : rayon R0 -> R0*exp(K*SPAN)
WEB = 4.0                     # matiere sous la rondelle
LEV = 70.0                    # bout du levier depuis l'axe (profiles debout a 307 - 225 = 82)
CALES, CW = (13, 26, 52), 50  # longueurs, largeur
out = sys.argv[1]

def spirale():
    # rayon croissant en sens trigo : on serre en tournant dans le sens horaire (vu de dessus)
    return [(R0*math.exp(K*math.radians(a))*math.cos(math.radians(a)),
             R0*math.exp(K*math.radians(a))*math.sin(math.radians(a))) for a in range(0, SPAN+1, 2)]
LA = SPAN/2 + 180 + 6         # direction du levier
def came2d():
    sect = Polygon(spirale() + [(0, 0)])
    lev = affinity.rotate(box(0, -9, LEV-9, 9).union(Point(LEV-9, 0).buffer(9, 32)), LA, origin=(0, 0))
    s = unary_union([sect, Point(0, 0).buffer(17, 64), lev])
    return s.buffer(-4, 32).buffer(4, 32).buffer(6, 32).buffer(-6, 32)   # coins R4, conges R6
S = came2d()
def extrude(poly, h):
    return cq.Workplane("XY").polyline(list(poly.exterior.coords)[:-1]).close().extrude(h)

def came():
    c = extrude(S, H-.6).translate((0, 0, .6)).union(extrude(S.buffer(-.5), .6))  # retrait pied d'elephant
    c = c.cut(cq.Workplane("XY").circle(3.3).extrude(H))
    c = c.cut(cq.Workplane("XY").workplane(offset=WEB).circle(7.5).extrude(H))
    # fleche "serrer" : sens horaire
    fl = (cq.Workplane("XY").workplane(offset=H-.6).polyline([(-3, 2), (4, 2), (4, 5), (11, 0), (4, -5), (4, -2), (-3, -2)]).close().extrude(1))
    a = math.radians(LA)
    fl = fl.rotate((0, 0, 0), (0, 0, 1), LA-90).translate((48*math.cos(a), 48*math.sin(a), 0))
    return c.cut(fl)

def cale(L):
    b = cq.Workplane("XY").box(L, CW, H, centered=(True, True, False)).edges("|Z").fillet(1.5)
    b = b.faces("<Z").edges().chamfer(.5)
    return b.cut(cq.Workplane("XY").workplane(offset=H-.6).center(0, 0).transformed(rotate=(0, 0, 90)).text(str(L), 10 if L > 13 else 9, 1, kind="bold"))

def verif():
    """Came tournee, face d'appui = plan x = d. d(angle) = fonction support."""
    rot = [(t, affinity.rotate(S, t, origin=(0, 0))) for t in range(-180, 180)]
    face = CW/2
    ok = []
    for t, p in rot:
        d = p.bounds[2]
        pt = [c for c in p.exterior.coords if abs(c[0]-d) < .02]
        y = sum(c[1] for c in pt)/len(pt)
        # contact sur la spirale (angle corps entre 6 et 144), dans la largeur de la cale
        ang = (math.degrees(math.atan2(y, d)) - t) % 360
        if 2 <= ang <= SPAN-2 and 3 <= y <= 7.5:   # hors arrondis de debut et de fin
            ok.append((t, d, y))
    dmin, dmax = min(o[1] for o in ok), max(o[1] for o in ok)
    print(f"came : ecart vis-piece de {dmin:.1f} a {dmax:.1f} mm, rotation {max(o[0] for o in ok)-min(o[0] for o in ok)} deg,",
          f"contact decale de {min(o[2] for o in ok):.1f} a {max(o[2] for o in ok):.1f}")
    sommes = sorted({sum(c) for n in range(4) for c in itertools.combinations(CALES, n)})
    iv = [(s+dmin, s+dmax) for s in sommes]
    print("cales", sommes, "recouvrement mini", round(min(a[1]-b[0] for a, b in zip(iv, iv[1:])), 1),
          "-> ecart couvert", [round(iv[0][0], 1), round(iv[-1][1], 1)], "=", round(iv[-1][1]-iv[0][0], 1), "mm (pas 90 x 100)")
    xmax = max(-affinity.rotate(S, t, origin=(0, 0)).bounds[0] for t, _, _ in ok)
    print(f"levier : jusqu'a {xmax:.1f} mm derriere la vis (profile debout a 82)")
    bras = max(abs(y) for _, _, y in ok)
    for mu in (.15, .25, .35):
        # moment = N*(bras) (spirale) + frottement N*mu*d ; 60 N a 60 mm ; frottement sur la vis N*mu*3
        N = 60*60/(bras + mu*dmax + mu*3)
        print(f"mu={mu} : 60 N au bout du levier -> poussee {N:.0f} N ; tient seule sans serrer la vis : {mu*(dmin+3) > bras}")
if __name__ == "__main__":
    verif()
    c = came(); pieces = [("came", c)] + [(f"cale_{L}", cale(L)) for L in CALES]
    asm = cq.Assembly()
    for n, p in pieces:
        v = p.val(); assert p.solids().size() == 1 and v.isValid(), n
        b = v.BoundingBox(); print(n, [round(x, 1) for x in (b.xlen, b.ylen, b.zlen)], f"{v.Volume()/1000:.1f} cm3")
        cq.exporters.export(p, f"{out}/{n}.stl", tolerance=.02, angularTolerance=.1)
    # jeu complet : un seul STL a plat
    b = c.val().BoundingBox(); x = b.xmax + 5; items = [c]
    for L in CALES:
        items.append(cale(L).translate((x + L/2, b.ymin + CW/2, 0))); x += L + 5
    comp = cq.Compound.makeCompound([i.val() for i in items])
    bb = comp.BoundingBox(); print("jeu complet", round(bb.xlen), "x", round(bb.ylen))
    vals=[i.val() for i in items]
    for i,j in itertools.combinations(range(4),2): assert vals[i].distance(vals[j])>3, (i,j)
    cq.exporters.export(cq.Workplane(obj=comp), f"{out}/bride_jeu_complet.stl", tolerance=.02, angularTolerance=.1)
    cq.exporters.export(cq.Workplane(obj=comp), f"{out}/bride_jeu_complet.step")
