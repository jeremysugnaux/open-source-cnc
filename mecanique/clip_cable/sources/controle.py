"""Contrôle : entrée, rotation de 90° (sens horaire), butée, sur les 2 rainures du plan JLCMC."""
import cadquery as cq
from clip_cable import clip, PIEDS, JEUX
# lèvre, hauteur de chambre, hauteur des parois droites (relevé sur le plan à l'échelle)
RAINURES = {"lèvre 2,0": (2.0, 4.1, 1.55), "lèvre 1,8": (1.8, 4.5, 1.7)}
def profil(l, h, d):
    f = 5.5 - (h - d)
    pts = [(-3.1, 1), (3.1, 1), (3.1, -l), (5.5, -l), (5.5, -l - d), (f, -l - h), (-f, -l - h),
           (-5.5, -l - d), (-5.5, -l), (-3.1, -l)]
    return cq.Workplane("XY").box(40, 20, 10, centered=(True, True, False)).translate((0, 0, -10)).cut(
        cq.Workplane("YZ").polyline(pts).close().extrude(25, both=True))
def v(a, b):
    return round(a.intersect(b).val().Volume() if a.intersect(b).solids().size() else 0, 2)
for nom, (l, h, d) in RAINURES.items():
    R = profil(l, h, d)
    for a, lg in PIEDS.items():
        for n, jeu in JEUX.items():
            p = clip(lg, jeu)
            T = lambda ang, dz=0: p.rotate((0, 0, 0), (0, 0, 1), ang).translate((0, 0, dz))
            ent = max(v(T(90, z), R) for z in (0, 2, 4))
            rot = [v(T(g), R) for g in (75, 60, 45, 30, 15, 0)]
            but = [v(T(-g), R) for g in (5, 10, 15)]
            arr = v(T(0, 1.2), R)
            print(f"{nom} {a}{n}: entrée {ent} | 75→0° {rot} | au-delà 5/10/15° {but} | tirage {arr} mm3")
