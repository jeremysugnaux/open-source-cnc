"""Pendant « volant fin » rév. B MODERNE (26 déc. 2026) : boîtier bois 95 × 180 × 37 mm avec les vrais composants.
usage : xvfb-run -a python3 boitier_moderne.py <pcb_reel.step> <dossier_sortie>      (pip install cadquery pyvista)
        (pcb_reel.step : carte complète exportée par export_pcb_step.sh, modèles 3D KiCad réels)

Même carte, mêmes perçages et même épaisseur que la rév. A (../boitier_volant_fin.py) ; ce qui change est le style :
- arête du dessus ARRONDIE R 5 (fraise quart-de-rond Ø 10 ou fraise boule, en 3 axes) au lieu du chanfrein 1 mm ;
- angles verticaux R 12 au lieu de R 8 ;
- le volant est posé dans un LAMAGE rond Ø 82 × 1 mm : sa collerette noire semble « encastrée » ;
- les boutons et les voyants sont groupés dans un PANNEAU creusé de 1 mm (rectangle arrondi), textes gravés dedans ;
- capuchons ronds plats Ø 12 qui dépassent de 1,5 mm : AXE/PAS noirs, ZÉRO orange, PAUSE rouge ;
- vrais modèles 3D : carte KiCad (module ESP32-S3-WROOM-1, prises JST XH, USB-C, LED, régulateurs) + pieces_reelles.py
  (poussoirs 12 × 12 × 12, capuchons, volant MPG 60 mm, presse-étoupe M12).
Repère : X largeur centrée, Y longueur (0 = bas, côté câble), Z épaisseur (0 = dos, D = face).
Exporte : coque et couvercle STEP/STL (à ouvrir dans Fusion 360), assemblage complet STEP en couleurs, collisions, vues PNG.
"""
import os, sys, math, itertools
import cadquery as cq
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.dirname(ICI))
import boitier_volant_fin as A          # rév. A : cotes de la carte, poche, couvercle
import pieces_reelles as P
from step_xcaf import Assemblage, faces_colorees, rendu

W, L, D = A.W, A.L, A.D
FACE, PAROI, COUV = A.FACE, A.PAROI, A.COUV
R_EXT = 12.0          # angles verticaux
R_ARRONDI = 5.0       # arête du dessus (quart-de-rond)
R_DOS = 1.5           # arête du dos
LAMAGE_D, LAMAGE_P = 82.0, 1.0           # siège du volant
PANNEAU = (-36.0, 37.0, 17.0, 83.5)      # x0, x1, y0, y1 du panneau creusé
PANNEAU_R, PANNEAU_P = 7.0, 1.0
CAP_SAILLIE = 1.5
GRAVURE = 0.6        # gravure remplie de peinture ou de cire noire
COULEURS_CAP = {"AXE": "#1c1c1c", "PAS": "#1c1c1c", "ZERO": "#f57c00", "PAUSE": "#c62828"}
BOIS, BOIS_COUV = "#6b4428", "#8a5a36"   # noyer huilé


def cyl(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


def texte(t, x, y, z_haut, taille=3.2):
    return (cq.Workplane("XY").workplane(offset=z_haut - GRAVURE).center(x, y)
            .text(t, taille, 1.0, halign="center", valign="center", font="DejaVu Sans", kind="bold"))


def coque():
    c = cq.Workplane("XY").center(0, L / 2).rect(W, L).extrude(D).edges("|Z").fillet(R_EXT)
    c = c.faces(">Z").edges().fillet(R_ARRONDI).faces("<Z").edges().fillet(R_DOS)
    c = c.cut(A.plaque_couvercle(-0.1, COUV + 0.1))
    p_couv = [(x, y, 9.0) for x, y in A.PLOTS_COUV]
    p_pcb = [(x, y, 8.0) for x, y in A.TROUS_PCB]
    c = c.cut(A.poche(p_couv, COUV - 0.05, A.Z_PT - COUV + 0.05))
    c = c.cut(A.poche(p_couv + p_pcb, A.Z_PT - 0.05, D - FACE - A.Z_PT + 0.05))
    for x, y in A.TROUS_PCB:
        c = c.cut(cyl(x, y, 2.0, A.Z_PT - 0.1, 7))
    for x, y in A.PLOTS_COUV:
        c = c.cut(cyl(x, y, 2.5, COUV - 0.1, 16))
    # lamage du volant + panneau des commandes
    c = c.cut(cyl(0, A.MPG_Y, LAMAGE_D, D - LAMAGE_P, 2))
    x0, x1, y0, y1 = PANNEAU
    pan = (cq.Workplane("XY").workplane(offset=D - PANNEAU_P).center((x0 + x1) / 2, (y0 + y1) / 2)
           .rect(x1 - x0, y1 - y0).extrude(2).edges("|Z").fillet(PANNEAU_R))
    c = c.cut(pan)
    zf = D - FACE - 1
    c = c.cut(cyl(0, A.MPG_Y, A.MPG_DECOUPE, zf, FACE + 2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        c = c.cut(cyl(A.MPG_PCD / 2 * math.cos(a), A.MPG_Y + A.MPG_PCD / 2 * math.sin(a), A.MPG_TROU, zf, FACE + 2))
    zp = D - PANNEAU_P
    for nom, (x, y) in A.BOUTONS.items():
        c = c.cut(cyl(x, y, A.BTN_TROU, zf, FACE + 2))
        c = c.cut(texte(nom, x, y - 10.0, zp))
    for nom, (x, y) in A.LEDS.items():
        c = c.cut(cyl(x, y, A.LED_TROU, zf, FACE + 2))
        c = c.cut(texte(nom, x, y + 5.0, zp, 2.8))
    c = c.cut(cq.Workplane("XZ", origin=(0, PAROI + 1, 0)).center(A.PE_X, A.PE_Z).circle(A.PE_D / 2).extrude(PAROI + 2))
    return c


def textes():
    """Remplissage noir des gravures (cire ou peinture) : pièce à part pour le rendu et l'assemblage."""
    zp = D - PANNEAU_P
    t = None
    for nom, (x, y) in A.BOUTONS.items():
        g = texte(nom, x, y - 10.0, zp)
        t = g if t is None else t.union(g)
    for nom, (x, y) in A.LEDS.items():
        t = t.union(texte(nom, x, y + 5.0, zp, 2.8))
    return t.translate((0, 0, -0.05))


def couvercle():
    return A.couvercle()


def pieces_mobiles():
    """{nom: {sous-pièce: (Workplane, couleur)}, ...} placées dans le repère du boîtier."""
    g = {}
    zc = D - LAMAGE_P                                   # dessous de la collerette du volant
    v = P.volant()
    g["volant MPG 60 mm"] = {k: (wp.translate((0, A.MPG_Y, zc)), c) for k, (wp, c) in v.items()}
    zt = A.Z_PT + 12.0                                  # haut de la tige des poussoirs
    for nom, (x, y) in A.BOUTONS.items():
        h = (D - PANNEAU_P + CAP_SAILLIE) - (zt - 4.0)
        g["capuchon " + nom] = {"capuchon": (P.capuchon(h=h).translate((x, y, zt - 4.0)), COULEURS_CAP[nom])}
    gl = None
    for x, y in A.LEDS.values():
        t = cyl(x, y, 3.0, A.Z_PT + 1.3, D - PANNEAU_P - A.Z_PT - 1.3)   # 0,3 mm au-dessus de la LED 0805
        gl = t if gl is None else gl.union(t)
    g["guides de lumière Ø3"] = {"guides": (gl, "#ffcdd2")}
    pe = P.presse_etoupe()
    g["presse-étoupe M12"] = {k: (wp.rotate((0, 0, 0), (1, 0, 0), 90).translate((A.PE_X, 0, A.PE_Z)), c)
                              for k, (wp, c) in pe.items()}
    return g


def collisions(boit, pcb_solides, pieces):
    def vol(a, b):
        try:
            r = a.intersect(b); return sum(s.Volume() for s in r.Solids()) if r else 0.0
        except Exception:
            return 0.0
    res = []
    objets = {"carte (composants réels)": pcb_solides}
    for nom, sous in pieces.items():
        if nom.startswith("presse"): continue          # vissé dans la paroi : volume commun normal
        objets[nom] = cq.Compound.makeCompound([s for wp, _ in sous.values() for s in wp.vals()])
    for (a, sa), (b, sb) in itertools.combinations(objets.items(), 2):
        bb = sa.BoundingBox(); bb2 = sb.BoundingBox()
        if bb.xmax < bb2.xmin or bb2.xmax < bb.xmin or bb.ymax < bb2.ymin or bb2.ymax < bb.ymin or bb.zmax < bb2.zmin or bb2.zmax < bb.zmin:
            continue
        v = vol(sa, sb)
        if v > 0.5: res.append((a, b, round(v, 1)))
    for a, sa in objets.items():
        for b, (wb, _) in boit.items():
            v = vol(sa, wb.val())
            if v > 0.5: res.append((a, b, round(v, 1)))
    return res


if __name__ == "__main__":
    PCB_STEP = sys.argv[1]
    OUT = sys.argv[2] if len(sys.argv) > 2 else "."
    os.makedirs(OUT, exist_ok=True)
    boit = {"coque": (coque(), BOIS), "couvercle": (couvercle(), BOIS_COUV)}
    for nom, (wp, _) in boit.items():
        f = os.path.join(OUT, "moderne_%s" % nom)
        cq.exporters.export(wp, f + ".step")
        cq.exporters.export(wp, f + ".stl", tolerance=0.05, angularTolerance=0.2)
    dx, dy, dz = -139.0, 190.0, A.Z_PB                 # repère KiCad (STEP) -> boîtier
    pieces = pieces_mobiles()
    if os.environ.get("SANS_COLLISIONS") != "1":
        pcb = cq.importers.importStep(PCB_STEP).val().translate(cq.Vector(dx, dy, dz))
        col = collisions(boit, pcb, pieces)
        rapport = "moderne %g mm : %s" % (D, "aucune collision" if not col else "; ".join("%s / %s : %s mm3" % x for x in col))
        print(rapport)
        open(os.path.join(OUT, "collisions.txt"), "w").write(rapport + "\n")
    asm = Assemblage("pendant_volant_fin_moderne")
    for nom, (wp, c) in boit.items():
        asm.forme(nom, wp, c)
    asm.forme("remplissage gravures", textes(), "#161616")
    asm.step("carte_PCB", PCB_STEP, dx, dy, dz)
    for nom, sous in pieces.items():
        asm.groupe(nom, sous)
    asm.ecrire(os.path.join(OUT, "assemblage_pendant_moderne.step"))
    if os.environ.get("SANS_RENDU") != "1":
        f = faces_colorees(asm.doc)
        rendu(f, os.path.join(OUT, "vue_moderne.png"), "", vue=(-0.55, -1.0, 1.25))
        rendu(f, os.path.join(OUT, "vue_moderne_face.png"), "", vue=(0.0, -0.25, 1.0), zoom=1.25)
        rendu(f, os.path.join(OUT, "vue_moderne_eclatee.png"), "",
              eclate={"couvercle": -80, "carte_PCB": -45, "capuchon": 22, "guides": 22, "volant": 45},
              transparents=("coque", "gravures"), vue=(-1.0, -1.1, 0.45), haut=(0, 0, 1), zoom=1.05)
        rendu(f, os.path.join(OUT, "vue_moderne_dessous.png"), "", transparents=("couvercle",),
              vue=(-0.6, -0.9, -1.4), haut=(0, 1, -0.2))
