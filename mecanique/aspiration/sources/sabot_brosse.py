"""Sabot d'aspiration à brosse, serré sur le bas du corps carré de la broche. PROVISOIRE : cotes de l'annonce.

Repère : axe de la broche en (0, 0) ; X vers la gauche de la machine, Y vers l'avant ; z = 0 sous le corps.
Deux pièces : collier (serré sur le corps, 4 pieds) et jupe (chambre + manchon du tuyau).
Les cotes marquées MESURER sont à relire sur la vraie broche avant d'imprimer.
Usage : python3 sabot_brosse.py [dossier]
"""
import sys
import cadquery as cq

CORPS_L, CORPS_P = 80.0, 75.0   # MESURER : largeur et profondeur du corps
NEZ_D = 60.0                    # MESURER : passage du nez et de l'écrou ER20 (Ø réel + 6 au moins)
NEZ_H = 22.0                    # air libre entre le corps et la jupe (sortie du ventilateur)
D_TUYAU = 36.0                  # MESURER : Ø extérieur du bout du tuyau
JEU_CORPS, JEU_TUYAU = 0.6, 0.6

COL_EP, COL_H = 6.0, 22.0
PLAQUE, PAROI, JUPE_H = 3.0, 2.4, 40.0
DEMI_L, ARRIERE = 47.0, 47.0    # demi-largeur (course X) et arrière (MP-016)
MANCHON_EP, MANCHON_H = 3.0, 26.0
PX, PY = 30.0, 31.5             # axes des 4 pieds
PIED = 13.0
XT = DEMI_L - 3.0 - D_TUYAU / 2 - 2.0
YT = CORPS_P / 2 + COL_EP + D_TUYAU / 2 + 4.0
AVANT = YT + D_TUYAU / 2 + 6.0
Z_BAS = -NEZ_H - PLAQUE - JUPE_H


def bloc(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY", origin=(0, 0, z0)).moveTo(x0, y0).lineTo(x1, y0).lineTo(x1, y1).lineTo(x0, y1).close().extrude(z1 - z0)


def cyl(x, y, d, z0, z1):
    return cq.Workplane("XY", origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)


def collier():
    a, b = (CORPS_L + JEU_CORPS) / 2, (CORPS_P + JEU_CORPS) / 2
    p = bloc(-a - COL_EP, a + COL_EP, -b - COL_EP, b + COL_EP, 0, COL_H).edges("|Z").fillet(6)
    p = p.union(bloc(-36, -14, b, b + COL_EP + 14, 0, COL_H))                    # oreilles, à droite du tuyau
    # pieds aux coins : 1,5 mm de butée sous le corps, puis pente à 45° (pas de support à l'impression)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0, y0 = sx * PX, sy * PY
            p = p.union(bloc(*sorted((sx * (a + COL_EP - 1), x0 - sx * PIED / 2)), *sorted((sy * (b + COL_EP - 1), y0 - sy * PIED / 2)), -NEZ_H, 0))
    p = p.cut(bloc(-a, a, -b, b, 0, COL_H))
    p = p.cut(cq.Workplane("XY").rect(2 * a - 3, 2 * b - 3).extrude(-13, taper=45))
    p = p.cut(bloc(-26.5, -23.5, b - 1, b + 40, 0, COL_H))                        # fente de serrage 3 mm
    ye = b + COL_EP + 7
    p = p.cut(cq.Workplane("YZ", origin=(-60, ye, COL_H / 2)).circle(2.75).extrude(60))
    p = p.cut(cq.Workplane("YZ", origin=(-36, ye, COL_H / 2)).polygon(6, 9.4).extrude(5))  # écrou M5 noyé
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * PX, sy * PY
            p = p.cut(cyl(x, y, 4.5, -NEZ_H, -4))
            # écrou M4 glissé par l'extérieur du pied
            x1 = sx * (a + COL_EP + 5)
            p = p.cut(bloc(*sorted((x - sx * 3.65, x1)), y - 3.65, y + 3.65, -NEZ_H + 4, -NEZ_H + 9.2))  # écrou M4 freiné
    return p


def jupe():
    z0 = -NEZ_H - PLAQUE
    ext = bloc(-DEMI_L, DEMI_L, -ARRIERE, AVANT, Z_BAS, -NEZ_H).edges("|Z").fillet(18)
    inte = bloc(-DEMI_L + PAROI, DEMI_L - PAROI, -ARRIERE + PAROI, AVANT - PAROI, Z_BAS, z0).edges("|Z").fillet(18 - PAROI)
    p = ext.cut(inte)
    # deux bourrelets dehors : la bande de brosse se pose dessous, les colliers se calent entre les deux
    for z in (Z_BAS + 3, Z_BAS + 14):
        b = bloc(-DEMI_L - 1.2, DEMI_L + 1.2, -ARRIERE - 1.2, AVANT + 1.2, z, z + 1.6).edges("|Z").fillet(19.2).edges("#Z").chamfer(0.7)
        p = p.union(b.cut(bloc(-DEMI_L + 1, DEMI_L - 1, -ARRIERE + 1, AVANT - 1, z, z + 1.6).edges("|Z").fillet(17)))
    p = p.union(cyl(XT, YT, D_TUYAU + JEU_TUYAU + 2 * MANCHON_EP, -NEZ_H - MANCHON_H, -NEZ_H))
    p = p.cut(cyl(XT, YT, D_TUYAU + JEU_TUYAU, -NEZ_H - MANCHON_H, -NEZ_H))
    p = p.cut(cyl(0, 0, NEZ_D, z0, -NEZ_H))
    for sx in (-1, 1):
        for sy in (-1, 1):
            p = p.cut(cyl(sx * PX, sy * PY, 4.5, z0, -NEZ_H))
    return p


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    c, j = collier(), jupe()
    for n, p, r in (("sabot_collier", c, 180), ("sabot_jupe", j, 180)):
        assert p.val().isValid() and p.solids().size() == 1, (n, p.solids().size())
        q = p.rotate((0, 0, 0), (1, 0, 0), r)
        bb = q.val().BoundingBox()
        q = q.translate((0, 0, -bb.zmin))
        cq.exporters.export(q, f"{out}/{n}.stl", tolerance=0.03)
        cq.exporters.export(p, f"{out}/{n}.step")
        print(n, round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), round(p.val().Volume() / 1000, 1), "cm3")
    i = c.intersect(j)
    print("collier/jupe mm3", i.val().Volume() if i.solids().size() else 0)
    print("bas de la jupe", Z_BAS, "tuyau", XT, YT, "avant", AVANT)
