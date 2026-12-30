"""Capot des fiches iCL57-23 : maquette de controle (CadQuery), memes cotes que le script Fusion.
Repere = celui du STEP iCL57-23.stp : axe du moteur // Z, arriere cote z negatif, fiche cote x negatif.
Usage : python capot_cq.py <moteur.stp|brep> <dossier de sortie>"""
import sys, os
import cadquery as cq

P = dict(yc=-2.31, x_face=-33.82, x_bout=-84.02, demi_int=20.9, paroi=2.4,
         z_arriere=-1.64, ep_couv=2.4, z_fond_int=15.3, ep_fond=2.4,
         x_bras=-25.0, demi_oreille=28.5, x_vis=-21.32, v_vis=25.87, z_appui=4.8, ep_oreille=2.4,
         x_visc=-30.5, x_col=-35.5, v_cable=8.5, z_cable=8.4, d_passage=8.2, d_cable=6.8,
         x_bride=-71.5, l_bride=7.0, x_visf=-78.6, v_visf=17.7, d_avant_trou=2.6, d_vis=3.4)


def build(p=P):
    g = p
    z0 = g['z_arriere'] + g['ep_couv']            # dessus des parois
    z1 = g['z_fond_int'] + g['ep_fond']           # dessous du capot
    zs = g['z_fond_int']
    vo = g['demi_int'] + g['paroi']
    xf = g['x_face'] - 0.3
    def box(xa, xb, va, vb, za, zb):
        return (cq.Workplane('XY').box(xb - xa, vb - va, zb - za, centered=False)
                .translate((xa, va + g['yc'], za)))
    def cyl(x, v, r, za, zb):
        return cq.Workplane('XY', origin=(x, v + g['yc'], za)).circle(r).extrude(zb - za)
    c = box(g['x_bout'], g['x_bras'], -vo, vo, z0, z1).edges('|Z and <X').fillet(5)
    c = c.cut(box(g['x_bout'] + g['paroi'], xf, -g['demi_int'], g['demi_int'], z0 - 1, zs).edges('|Z and <X').fillet(2.6))
    c = c.cut(box(xf, 0, -g['demi_int'], g['demi_int'], z0 - 1, z1 + 1))
    ze = g['z_appui'] - g['ep_oreille']
    for s in (-1, 1):
        a, b = sorted((s * (vo - 1), s * g['demi_oreille']))
        c = c.union(box(g['x_col'], g['x_bras'], a, b, z0, z1).edges('|Z').edges('>Y' if s > 0 else '<Y').fillet(2))
        a, b = sorted((s * (g['v_vis'] - 2.6), s * g['demi_oreille']))
        c = c.union(box(g['x_bras'] - 1, g['x_vis'], a, b, ze, g['z_appui']))
        c = c.union(cyl(g['x_vis'], s * g['v_vis'], 2.63, ze, g['z_appui']))
        c = c.cut(cyl(g['x_vis'], s * g['v_vis'], g['d_vis'] / 2, ze - 1, g['z_appui'] + 1))
        c = c.cut(cyl(g['x_visc'], s * 25.9, g['d_avant_trou'] / 2, z0 - 1, z0 + 11))
        # plots du bout
        x2, v2 = g['x_visf'], g['v_visf']
        a, b = sorted((s * (v2 - 3.2), s * (vo - 1)))
        c = c.union(box(x2 - 3.2, x2, a, b, z0, zs + .1)).union(box(x2 - 3.2, x2 + 3.2, *sorted((s * v2, s * (vo - 1))), z0, zs + .1)).union(
            box(g['x_bout'] + 1.9, x2, a, b, z0, zs + .1))
        c = c.cut(cyl(x2, s * v2, g['d_avant_trou'] / 2, z0 - 1, z0 + 11))
        # berceau du cable + tunnel du collier
        vc = s * g['v_cable']; xa = g['x_bride'] - g['l_bride'] / 2; xb = xa + g['l_bride']
        k = box(xa, xb, vc - 4.5, vc + 4.5, g['z_cable'] + 2, zs + .1)
        k = k.cut(cq.Workplane('YZ', origin=(xa - 1, vc + g['yc'], g['z_cable'])).circle(g['d_cable'] / 2 + .1).extrude(g['l_bride'] + 2))
        k = k.cut(box(g['x_bride'] - 2.2, g['x_bride'] + 2.2, vc - 5, vc + 5, 13.0, zs))
        c = c.union(k)
        # passage en U dans le bout
        r = g['d_passage'] / 2
        c = c.cut(box(g['x_bout'] - 1, g['x_bout'] + g['paroi'] + .01, vc - r, vc + r, z0 - 1, g['z_cable']))
        c = c.cut(cq.Workplane('YZ', origin=(g['x_bout'] - 1, vc + g['yc'], g['z_cable'])).circle(r).extrude(g['paroi'] + 1.01))
    # couvercle
    za = g['z_arriere']
    l = box(g['x_bout'], g['x_bras'], -vo, vo, za, z0).edges('|Z and <X').fillet(5)
    for s in (-1, 1):
        a, b = sorted((s * (vo - 1), s * g['demi_oreille']))
        l = l.union(box(g['x_col'], g['x_bras'], a, b, za, z0).edges('|Z').edges('>Y' if s > 0 else '<Y').fillet(2))
    l = l.cut(box(xf, 0, -g['demi_int'], g['demi_int'], za - 1, z0 + 1))
    l = l.faces('<Z').edges().chamfer(0.6)
    for s in (-1, 1):
        l = l.cut(cyl(g['x_visc'], s * 25.9, g['d_vis'] / 2, za - 1, z0 + 1))
        l = l.cut(cyl(g['x_visf'], s * g['v_visf'], g['d_vis'] / 2, za - 1, z0 + 1))
        vc = s * g['v_cable']; r = g['d_passage'] / 2 - .2
        l = l.union(box(g['x_bout'] + .2, g['x_bout'] + g['paroi'] - .2, vc - r, vc + r, z0 - .1, 4.2))
    return c, l


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    c, l = build()
    print('coque', c.val().isValid(), c.solids().size(), 'couvercle', l.val().isValid(), l.solids().size())
    m = cq.Shape.importBrep(sys.argv[1]).Solids()
    # remplir la fiche + la fiche debrochable supposee (Phoenix MC 1,5-ST-3,5 : 11,1 de haut)
    fiche = cq.Workplane('XY').box(9.4, 36.6, 11.6, centered=(False, True, False)).translate((-43.3, P['yc'], 2.2))
    vis = [i for i in (7, 10)]
    for n, o in (('coque', c), ('couvercle', l)):
        for i, s in enumerate(m):
            if i in vis: continue
            v = o.val().intersect(s).Volume()
            if v > .001: print('COLLISION', n, i, round(v, 3))
        print(n, 'fiche', round(o.val().intersect(fiche.val()).Volume(), 3), 'moteur dist', round(min(o.val().distance(m[i]) for i in (11, 0, 27)), 2))
    for i in vis:   # vis moteur remontee de l'epaisseur de l'oreille
        s = m[i].translate(cq.Vector(0, 0, -P['ep_oreille']))
        print('vis', i, round(c.val().intersect(s).Volume(), 3), round(l.val().intersect(s).Volume(), 3))
    print('coque/couvercle', round(c.val().intersect(l.val()).Volume(), 3))
    cq.exporters.export(c, f'{out}/capot_coque.step'); cq.exporters.export(l, f'{out}/capot_couvercle.step')
    c.val().exportStl(f'{out}/c.stl', .03, .15); l.val().exportStl(f'{out}/l.stl', .03, .15)
    fiche.val().exportStl(f'{out}/f.stl')
    # pieces posees comme sur le plateau d'impression
    pc = c.rotate((0, 0, 0), (0, 1, 0), 180); pl = l
    for n, o in (('coque', pc), ('couvercle', pl)):
        o = o.translate((0, -P['yc'], -o.val().BoundingBox().zmin)); q = o.val().BoundingBox()
        o = o.translate((-(q.xmin + q.xmax) / 2, 0, 0))
        o.val().exportStl(f'{out}/capot_{n}.stl', .02, .1)
        print(n, 'cm3', round(o.val().Volume() / 1000, 3))
    b = c.val().BoundingBox(); print([round(q, 1) for q in (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)])
