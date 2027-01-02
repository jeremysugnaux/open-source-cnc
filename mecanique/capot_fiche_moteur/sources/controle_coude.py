"""Capot coude a 90 deg : maquette de controle (CadQuery), memes cotes que fusion_capot_coude.py.
Repere : X vers l'exterieur du flanc du moteur, Y le long de la fiche, Z vers l'arriere du moteur (0 = 19,34 mm sous l'arriere).
Usage : python controle_coude.py <moteur.brep> <dossier>"""
import sys, os
import cadquery as cq
G = dict(prof=30, bas=-22, haut=19.34, li=20.9, p=2.4, jeu=.3, bras=8.8, do=28.5, cu=20, ce=8.5, cd=6.8, pd=8.2)


def box(x0, x1, y0, y1, z0, z1):
    y0, y1 = sorted((y0, y1))
    return cq.Workplane('XY').box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def cz(x, y, d, z0, z1): return cq.Workplane('XY', origin=(x, y, z0)).circle(d / 2).extrude(z1 - z0)
def cx(y, z, d, x0, x1): return cq.Workplane('YZ', origin=(x0, y, z)).circle(d / 2).extrude(x1 - x0)


def build():
    g = G; top = g['haut'] - g['p']; ux = g['prof'] - g['p']; vo = g['li'] + g['p']; b = g['bas']; li = g['li']; ip = g['jeu'] + g['p']
    c = box(-g['bras'], ux, -vo, vo, b, top).cut(box(ip, ux + 1, -li, li, b + g['p'], top + 1))
    c = c.cut(box(-g['bras'] - 1, g['jeu'], -li, li, b - 1, top + 1)).cut(box(0, ip + .1, -li, li, 2.4, top + 1))
    for s in (1, -1):
        c = c.union(box(-g['bras'], 1.7, s * (vo - 1), s * g['do'], b, top).edges('|Z').edges('>Y' if s > 0 else '<Y').fillet(2))
        c = c.union(box(-12.5, -g['bras'] + 1, s * 23.27, s * g['do'], 12.9, 15.3)).union(cz(-12.5, s * 25.87, 5.26, 12.9, 15.3))
        c = c.cut(cz(-12.5, s * 25.87, 3.4, 0, 20)).cut(cz(-3.3, s * 25.9, 2.6, top - 11, top + 1))
        k = box(ip - .1, g['cu'] - 2, s * 4, s * 13, b + g['p'] - .1, -3)
        k = k.cut(cz(g['cu'], s * g['ce'], g['cd'] + .2, b, 0)).cut(box(13.1, 15.4, s * 3, s * 14, -8.2, -3.8))
        c = c.union(k)
        c = c.union(box(ip - .1, ux, s * 14.5, s * 21.9, b + 1, b + 8.6)).cut(cx(s * 18, b + 5.2, 2.6, ux - 11, ux + 1))
        c = c.cut(cz(g['cu'], s * g['ce'], g['pd'], b - 1, b + g['p'] + .01)).cut(box(g['cu'], ux + 1, s * (g['ce'] - 4.1), s * (g['ce'] + 4.1), b - 1, b + g['p'] + .01))
    l = box(-g['bras'], g['prof'], -vo, vo, top, g['haut']).union(box(ux, g['prof'], -vo, vo, b, g['haut']))
    for s in (1, -1):
        l = l.union(box(-g['bras'], 1.7, s * (vo - 1), s * g['do'], top, g['haut']).edges('|Z').edges('>Y' if s > 0 else '<Y').fillet(2))
        l = l.union(box(g['cu'] + 4.2, ux + .1, s * (g['ce'] - 3.9), s * (g['ce'] + 3.9), b + .2, b + g['p'] - .2))
    l = l.cut(box(-g['bras'] - 1, g['jeu'], -li, li, top - 1, 30))
    for s in (1, -1):
        l = l.cut(cz(-3.3, s * 25.9, 3.4, top - 1, 30)).cut(cx(s * 18, b + 5.2, 3.4, ux - 1, 40))
    return c, l


if __name__ == '__main__':
    out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    c, l = build()
    print('coque', c.val().isValid(), c.solids().size(), round(c.val().Volume() / 1000, 3), 'couvercle', l.val().isValid(), l.solids().size(), round(l.val().Volume() / 1000, 3))
    m = [s.rotate(cq.Vector(), cq.Vector(0, 1, 0), 180).translate(cq.Vector(-33.82, 2.31, 17.7)) for s in cq.Shape.importBrep(sys.argv[1]).Solids()]
    f = box(.35, 9.4, -18.2, 18.2, 4, 15.4); emb = box(9.4, 15.5, -18.2, 18.2, 7.5, 12)
    cab = cz(20, 8.5, 6.8, -60, 1).union(cz(20, -8.5, 6.8, -60, 1))
    for n, o in (('coque', c), ('couvercle', l)):
        r = {i: round(o.val().intersect(s).Volume(), 3) for i, s in enumerate(m)}
        print(n, 'moteur', {i: v for i, v in r.items() if v > .01}, 'fiche/embouts/cables', [round(o.val().intersect(q.val()).Volume(), 3) for q in (f, emb, cab)])
    print('coque/couvercle', round(c.val().intersect(l.val()).Volume(), 4))
    for n, o in (('coque', c), ('couvercle', l), ('fiche', f), ('embouts', emb), ('cables', cab)): o.val().exportStl(f'{out}/{n}.stl', .03, .15)
    cq.exporters.export(c, f'{out}/capot_coude_coque.step'); cq.exporters.export(l, f'{out}/capot_coude_couvercle.step')
    pc = c; pl = l.rotate((0, 0, 0), (0, 1, 0), 90)         # coque debout sur le bout des cables ; couvercle sur sa grande face
    for n, o in (('coque', pc), ('couvercle', pl)):
        q = o.val().BoundingBox(); o = o.translate((-(q.xmin + q.xmax) / 2, 0, -q.zmin)); o.val().exportStl(f'{out}/capot_coude_{n}.stl', .02, .1)
        q = o.val().BoundingBox(); print(n, 'impression', [round(t, 1) for t in (q.xlen, q.ylen, q.zlen)])
