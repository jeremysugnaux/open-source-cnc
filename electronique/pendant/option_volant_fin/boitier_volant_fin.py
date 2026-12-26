"""Boîtier BOIS en 2 pièces du pendant « volant fin » (rév. A, 26 déc. 2026) : 95 × 180 × 37 mm.
usage : xvfb-run -a python3 boitier_volant_fin.py <dossier_sortie>      (pip install cadquery pyvista)

- COQUE : face avant + parois d'un seul bloc de bois (95 × 180 × 37), poche usinée par l'arrière en 2 niveaux ;
- COUVERCLE : planchette de 4 mm encastrée dans une feuillure, 4 vis à bois 3 × 16 tête fraisée dans 4 plots ;
- le PCB (pcb/, 78 × 80) est vissé sous la face sur 4 plots (vis à bois 2,5 × 10), composants côté face ;
- le volant 60 mm (vrai MPG 100 crans) traverse la face : c'est son corps (≈ 28 mm) qui fixe l'épaisseur.
Repère : X largeur centrée, Y longueur (0 = bas, côté câble), Z épaisseur (0 = dos, D = face).
Exporte : coque et couvercle en STEP (ouvrir dans Fusion), assemblage STEP en couleurs, contrôle de collisions, vues PNG.
Cotes des pièces achetées = typiques, marquées (?) : les mesurer à réception puis relancer.
"""
import os, sys, math, itertools
import cadquery as cq

W, L, D = 95.0, 180.0, 37.0
R_EXT = 8.0           # rayon des angles extérieurs
CHANFREIN = 1.0       # arête du dessus (fraise à chanfreiner 90°)
FACE = 6.0            # épaisseur de la face (bois dur : chêne, noyer, hêtre)
PAROI = 6.0
COUV = 4.0            # couvercle (contreplaqué bouleau 4 mm ou même bois raboté)
FEUILLURE = 3.0       # largeur de la feuillure du couvercle
R_POCHE = 6.0         # rayon mini des angles intérieurs (fraise Ø 10 ou Ø 12, longueur de coupe ≥ 30)
GAP = 8.0             # face -> dessus du PCB (le composant le plus haut : prise JST coudée 6,1 mm)
Z_PT = D - FACE - GAP          # dessus du PCB = 23
Z_PB = Z_PT - 1.6              # dessous du PCB
GRAVURE = 0.4

# ---- PCB (repère KiCad -> boîtier : X = kx - 139, Y = 190 - ky)
def K(kx, ky): return (kx - 139.0, 190.0 - ky)
def KB(kx0, ky0, kx1, ky1): return (kx0 - 139.0, kx1 - 139.0, 190.0 - ky1, 190.0 - ky0)
PCB_X0, PCB_X1, PCB_Y0, PCB_Y1 = -39.0, 39.0, 10.0, 90.0
TROUS_PCB = [K(103.5, 103.5), K(174.5, 103.5), K(106.0, 170.0), K(172.0, 170.0)]    # plots Ø 8, vis à bois 2,5 × 10
PLOTS_COUV = [(-37.0, 10.5), (37.0, 10.5), (-37.0, 169.5), (37.0, 169.5)]            # plots Ø 9, vis 3 × 16 (échancrures du PCB)
BOUTONS = {"AXE": K(114, 115), "PAS": K(114, 133), "ZERO": K(117, 157), "PAUSE": K(161, 157)}
LEDS = {"X": K(129, 115), "Y": K(142, 115), "Z": K(155, 115), "A": K(168, 115),
        ".01": K(129, 133), ".1": K(142, 133), "1": K(155, 133)}
BTN_TROU = 13.0       # capuchon rond Ø 12 (?) pour poussoir 12 × 12
LED_TROU = 3.1        # tige acrylique Ø 3 (guide de lumière)

# ---- volant MPG 60 mm (?) : mêmes cotes que option_sans_ecran (à mesurer)
MPG_Y, MPG_DECOUPE, MPG_PCD, MPG_TROU = 127.0, 62.0, 72.0, 4.3
MPG_CORPS_D, MPG_CORPS_H = 58.0, 28.0    # corps derrière la face (?), bornier compris : 30
# ---- presse-étoupe M12 × 1,5 dans la paroi du bas (câble Ø 3-6,5)
PE_X, PE_Z, PE_D = 14.0, 12.0, 12.2


def cyl(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def boite(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def contour_poche(plots):
    """Intérieur moins les plots, 'ouvert' au rayon R_POCHE : seule la zone qu'atteint une fraise Ø 2 × R_POCHE."""
    rect = cq.Workplane("XY").center(0, L / 2).rect(W - 2 * PAROI, L - 2 * PAROI).extrude(1).edges("|Z").fillet(R_POCHE)
    for x, y, d in plots:
        rect = rect.cut(cyl(x, y, d, -1, 3))
    fil = rect.faces("<Z").wires().vals()[0]
    return fil.offset2D(-R_POCHE, "arc")[0].offset2D(R_POCHE, "arc")[0]


def poche(plots, z0, h):
    f = cq.Face.makeFromWires(contour_poche(plots).translate(cq.Vector(0, 0, z0)))
    return cq.Workplane("XY").add(cq.Solid.extrudeLinear(f, cq.Vector(0, 0, h)))


def plaque_couvercle(z0, h, jeu=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(0, L / 2)
            .rect(W - 2 * PAROI + 2 * FEUILLURE - 2 * jeu, L - 2 * PAROI + 2 * FEUILLURE - 2 * jeu).extrude(h)
            .edges("|Z").fillet(R_POCHE + FEUILLURE - jeu))


def texte(t, x, y, taille=4.0):
    return (cq.Workplane("XY").workplane(offset=D - GRAVURE).center(x, y)
            .text(t, taille, 1.0, halign="center", valign="center"))


def coque():
    c = cq.Workplane("XY").center(0, L / 2).rect(W, L).extrude(D).edges("|Z").fillet(R_EXT)
    c = c.faces(">Z").edges().chamfer(CHANFREIN).faces("<Z").edges().chamfer(0.5)
    c = c.cut(plaque_couvercle(-0.1, COUV + 0.1))
    p_couv = [(x, y, 9.0) for x, y in PLOTS_COUV]
    p_pcb = [(x, y, 8.0) for x, y in TROUS_PCB]
    c = c.cut(poche(p_couv, COUV - 0.05, Z_PT - COUV + 0.05))              # niveau 1 : jusqu'au dessus du PCB
    c = c.cut(poche(p_couv + p_pcb, Z_PT - 0.05, D - FACE - Z_PT + 0.05))  # niveau 2 : jusqu'à la face, plots du PCB laissés
    for x, y in TROUS_PCB:
        c = c.cut(cyl(x, y, 2.0, Z_PT - 0.1, 7))                            # avant-trou vis à bois 2,5
    for x, y in PLOTS_COUV:
        c = c.cut(cyl(x, y, 2.5, COUV - 0.1, 16))                           # avant-trou vis à bois 3
    zf = D - FACE - 1
    c = c.cut(cyl(0, MPG_Y, MPG_DECOUPE, zf, FACE + 2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c = c.cut(cyl(MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a), MPG_TROU, zf, FACE + 2))
    for nom, (x, y) in BOUTONS.items():
        c = c.cut(cyl(x, y, BTN_TROU, zf, FACE + 2))
        c = c.cut(texte(nom, x, y - 10.5))
    for nom, (x, y) in LEDS.items():
        c = c.cut(cyl(x, y, LED_TROU, zf, FACE + 2))
        c = c.cut(texte(nom, x, y + 5.0, 3.5))
    c = c.cut(cq.Workplane("XZ", origin=(0, PAROI + 1, 0)).center(PE_X, PE_Z).circle(PE_D / 2).extrude(PAROI + 2))
    return c


def couvercle():
    d = plaque_couvercle(0.0, COUV, jeu=0.15)
    for x, y in PLOTS_COUV:   # vis à bois 3 × 16 tête fraisée
        d = d.cut(cyl(x, y, 3.4, -0.1, COUV + 0.2))
        d = d.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(3.2).workplane(offset=1.8).circle(1.7).loft())
    return d


# ---------- composants simplifiés (cotes typiques (?)) ----------
def composants():
    c = {}
    pcb = boite(PCB_X0, PCB_X1, PCB_Y0, PCB_Y1, Z_PB, Z_PT).edges("|Z").fillet(2.5)
    for x, y in PLOTS_COUV[:2]:
        pcb = pcb.cut(cyl(x, y, 11.0, Z_PB - 1, 4))
    for x, y in TROUS_PCB:
        pcb = pcb.cut(cyl(x, y, 2.7, Z_PB - 1, 4))
    c["PCB"] = (pcb, "#2e7d32")
    mx, my = K(167.5, 134.5)
    c["module ESP32-S3"] = (boite(mx - 9, mx + 9, my - 12.75, my + 12.75, Z_PT, Z_PT + 3.1), "#9e9e9e")
    # prises JST XH coudées (6,1 mm) + fiches (≈ 6 mm hors de la prise (?))
    j2 = boite(*KB(158.05, 101.0, 170.45, 112.5), Z_PT, Z_PT + 6.1)
    j1 = boite(*KB(132.8, 163.5, 145.2, 175.0), Z_PT, Z_PT + 6.1)
    c["prises JST"] = (j2.union(j1), "#fafafa")
    x0, y0 = K(158.6, 101.0); x1, _ = K(169.9, 101.0)
    f2 = boite(x0, x1, y0, y0 + 6.0, Z_PT + 0.8, Z_PT + 5.8)
    x0, y0 = K(133.4, 175.0); x1, _ = K(144.6, 175.0)
    f1 = boite(x0, x1, y0, y0 - 6.0, Z_PT + 0.8, Z_PT + 5.8)
    c["fiches JST"] = (f2.union(f1), "#eeeeee")
    ux, uy = K(125.0, 176.3)
    c["USB-C"] = (boite(ux - 4.5, ux + 4.5, uy - 3.65, uy + 3.65, Z_PT, Z_PT + 3.3), "#bdbdbd")
    # poussoirs 12 × 12 × 12 (?) + capuchon rond Ø 12 × 5 (?) qui dépasse de 2 mm
    p = None; cap = None
    for x, y in BOUTONS.values():
        b = boite(x - 6, x + 6, y - 6, y + 6, Z_PT, Z_PT + 3.6).union(cyl(x, y, 3.5, Z_PT + 3.6, 8.4))
        b = b.union(boite(x - 6.5, x + 6.5, y - 2.9, y + 2.9, Z_PB - 3.5, Z_PB))                 # pattes sous le PCB
        p = b if p is None else p.union(b)
        k = cyl(x, y, 12.0, Z_PT + 12.0, D + 2.0 - Z_PT - 12.0)      # posé sur la tige, dépasse de 2 mm
        cap = k if cap is None else cap.union(k)
    c["poussoirs"] = (p, "#424242")
    c["capuchons"] = (cap, "#e0e0e0")
    t = None
    for x, y in LEDS.values():
        g = cyl(x, y, 3.0, Z_PT + 0.8, D - Z_PT - 0.8)
        t = g if t is None else t.union(g)
    c["guides de lumière"] = (t, "#ffcdd2")
    # volant : collerette Ø80 × 3, bouton Ø60 × 18 sur la face ; corps Ø58 × 28 + bornier derrière (?)
    c["volant"] = (cyl(0, MPG_Y, 80, D, 3).union(cyl(0, MPG_Y, 60, D + 3, 18)).union(cyl(0, MPG_Y, MPG_CORPS_D, D - MPG_CORPS_H, MPG_CORPS_H))
                   .union(boite(-10, 10, MPG_Y - 30, MPG_Y - 22, D - 30, D - 20)), "#9e9e9e")
    # presse-étoupe M12 : écrou intérieur Ø 17 × 5, tête extérieure Ø 19 × 8
    pe = (cq.Workplane("XZ", origin=(0, PAROI + 5, 0)).center(PE_X, PE_Z).circle(8.5).extrude(5)
          .union(cq.Workplane("XZ", origin=(0, 0, 0)).center(PE_X, PE_Z).circle(9.5).extrude(-8)))
    c["presse-étoupe"] = (pe, "#212121")
    return c


def collisions(boit, comp):
    res = []
    items = list(comp.items())
    def vol(a, b):
        try:
            r = a.intersect(b)
            return r.val().Volume() if r.vals() else 0
        except Exception:
            return 0
    for (a, (sa, _)), (b, (sb, _)) in itertools.combinations(items, 2):
        v = vol(sa, sb)
        if v > 0.5: res.append((a, b, round(v, 1)))
    for a, (sa, _) in items:
        for b, (sb, _) in boit.items():
            if a == "presse-étoupe": continue     # vissé dans la paroi (volume commun normal)
            v = vol(sa, sb)
            if v > 0.5: res.append((a, b, round(v, 1)))
    return res


def rendu(objets, fichier, titre, eclate=None, transparents=(), vue=(-1.0, -1.25, 1.35)):
    import numpy as np, pyvista as pv
    pv.OFF_SCREEN = True
    pl = pv.Plotter(off_screen=True, window_size=(1400, 1400))
    pl.set_background("white")
    for nom, (wp, couleur) in objets.items():
        dz = (eclate or {}).get(nom, 0)
        for sh in wp.vals():
            vs, tr = sh.tessellate(0.15, 0.2)
            if not tr: continue
            P = np.array([(v.x, v.y, v.z + dz) for v in vs])
            F = np.hstack([[3, *t] for t in tr])
            pl.add_mesh(pv.PolyData(P, F), color=couleur, opacity=0.3 if nom in transparents else 1.0,
                        smooth_shading=False, specular=0.25, ambient=0.25)
    pl.add_text(titre, font_size=12, color="black")
    pl.camera_position = "iso"
    cam = pl.camera; f = np.array(cam.focal_point); dist = np.linalg.norm(np.array(cam.position) - f)
    v = np.array(vue) / np.linalg.norm(vue)
    cam.position = tuple(f + v * dist); cam.up = (0, 1, 0.2)
    pl.reset_camera(); pl.camera.zoom(1.15)
    pl.screenshot(fichier); pl.close()


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(OUT, exist_ok=True)
    boit = {"coque bois": (coque(), "#a0693a"), "couvercle": (couvercle(), "#c8a27a")}
    for nom, (wp, _) in boit.items():
        f = os.path.join(OUT, "bois_volant_fin_%s" % nom.split()[0])
        cq.exporters.export(wp, f + ".step")
        cq.exporters.export(wp, f + ".stl", tolerance=0.05, angularTolerance=0.2)
    comp = composants()
    col = collisions(boit, comp)
    rapport = "bois volant fin %s mm : %s" % (D, "aucune collision" if not col else "; ".join("%s / %s : %s mm3" % x for x in col))
    print(rapport)
    open(os.path.join(OUT, "collisions.txt"), "w").write(rapport + "\n")
    objets = dict(boit); objets.update(comp)
    a = cq.Assembly()
    for nom, (wp, couleur) in objets.items():
        a.add(wp, name=nom.replace(" ", "_"), color=cq.Color(couleur))
    a.save(os.path.join(OUT, "assemblage_bois_volant_fin.step"))
    if os.environ.get("SANS_RENDU") != "1":
        rendu(objets, os.path.join(OUT, "vue_bois_volant_fin.png"), "Pendant volant fin - bois 95 x 180 x %g mm" % D)
        bas = ("couvercle", "PCB", "module ESP32-S3", "prises JST", "fiches JST", "USB-C", "poussoirs")
        rendu(objets, os.path.join(OUT, "vue_eclatee_bois_volant_fin.png"), "Vue éclatée (couvercle et PCB descendus)",
              eclate={k: (-70 if k == "couvercle" else -40) for k in bas})
        rendu(objets, os.path.join(OUT, "vue_dessous_bois_volant_fin.png"), "Vue de dessous, couvercle transparent",
              transparents=("couvercle",), vue=(-0.8, -1.1, -1.4))
        rendu(boit, os.path.join(OUT, "vue_poche_bois_volant_fin.png"), "Coque : poche vue de l'arrière (2 niveaux)",
              vue=(-0.6, -0.9, -1.6), transparents=("couvercle",))
