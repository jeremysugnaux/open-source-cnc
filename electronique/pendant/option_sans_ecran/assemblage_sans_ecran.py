"""Assemblage 3D complet du pendant sans écran (rév. B) : boîtier + PCB + volant + sélecteurs + boutons + LED.
usage : xvfb-run -a python3 assemblage_sans_ecran.py <dossier_sortie>      (pip install cadquery pyvista)

- exporte un STEP d'assemblage en couleurs par version (imprimée, alu, bois) ;
- contrôle les collisions (volumes communs) entre composants, et entre composants et boîtier ;
- rend des vues PNG (assemblée, éclatée, intérieur) avec pyvista.
Les composants achetés sont SIMPLIFIÉS (cotes typiques, marquées (?) : à mesurer à réception).
"""
import os, sys, math, itertools
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import boitier_sans_ecran as BI
import usinable_sans_ecran as US
import alu_2pieces_sans_ecran as A2

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

# ---------- composants simplifiés ----------
def boite(x0, x1, y0, y1, z0, z1):
    x0, x1 = min(x0, x1), max(x0, x1); y0, y1 = min(y0, y1), max(y0, y1)
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))

def cyl(x, y, d, z0, h):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)

def kx0(x): return 135.0 - x          # repère KiCad -> boîtier (PCB tourné de 180°, câble J1 côté bas)
def ky0(y): return y - 125.0 + BI.CARTE[2]

def composants(z_pcb, z_face, ep_local, tourne=False, h_bar=8.5):
    """z_pcb : dessous du PCB ; z_face : surface avant ; ep_local : épaisseur de face autour des sélecteurs/boutons.
    tourne : PCB monté tourné de 180° (version alu 2 pièces) ; h_bar : hauteur des barrettes sous l'ESP32
    (8,5 = barrettes femelles, 2,5 = ESP32 soudé directement, entretoise plastique de ses broches)."""
    if tourne:
        kx = lambda x: x - 135.0
        ky = lambda y: 125.0 - y + BI.CARTE[2]
    else:
        kx, ky = kx0, ky0
    c = {}
    zt = z_pcb + 1.6
    c["PCB"] = (boite(-35, 35, BI.CARTE[2] - 25, BI.CARTE[2] + 25, z_pcb, zt).edges("|Z").fillet(2), "#2e7d32")
    # ESP32 DevKitC sur barrettes femelles (8,5 mm) : carte 54,4 × 27,9 + module WROOM
    xe, ye = kx(142.5), ky(125.0)
    hdr = []
    for yy in (ky(112.3), ky(137.7)):
        hdr.append(boite(xe - 24.2, xe + 24.2, yy - 1.27, yy + 1.27, zt, zt + h_bar))
    c["barrettes"] = (hdr[0].union(hdr[1]), "#222222")
    zb = zt + h_bar
    c["ESP32"] = (boite(xe - 27.2, xe + 27.2, ye - 13.95, ye + 13.95, zb, zb + 1.6)
                  .union(boite(xe - 27.2, xe - 9.2, ye - 9, ye + 9, zb + 1.6, zb + 4.8)), "#1565c0")
    # borniers KF128-2.54 (hauteur ≈ 8,5 (?))
    born = None
    for x0, n, rot, yr in [(117, 4, 180, 104.2), (130, 4, 180, 104.2), (145.5, 5, 180, 104.2), (108.5, 4, 0, 145.8), (121, 4, 0, 145.8)]:
        xa, xb = (x0 - (n - 1) * 2.54 - 1.5, x0 + 1.5) if rot == 180 else (x0 - 1.5, x0 + (n - 1) * 2.54 + 1.5)
        b = boite(min(kx(xa), kx(xb)), max(kx(xa), kx(xb)), ky(yr - 3.1), ky(yr + 3.1), zt, zt + 8.5)
        born = b if born is None else born.union(b)
    c["borniers"] = (born, "#43a047")
    c["regulateur"] = (boite(kx(155.2), kx(143.0), ky(140.4), ky(148.4), zt, zt + 10.2)
                       .union(cyl(kx(138), ky(146), 5, zt, 11)).union(cyl(kx(159.6), ky(146), 5, zt, 11)), "#555555")
    zi = z_face - ep_local
    # volant MPG 60 mm (?) : collerette Ø80 × 3, bouton Ø60 × 18, corps Ø58 × 28 derrière la face, bornier
    my = BI.MPG_Y
    c["volant"] = (cyl(0, my, 80, z_face, 3).union(cyl(0, my, 60, z_face + 3, 18))
                   .union(cyl(0, my, 58, z_face - 28, 28)).union(boite(-10, 10, my - 30, my - 22, z_face - 30, z_face - 20)), "#9e9e9e")
    # sélecteurs 1P12T (?) : corps Ø26 × 14 + cosses Ø22 × 6 sous la tôle ; écrou ; axe ; bouton alu Ø20 × 15,5
    sel = None; bout = None
    for x in BI.SEL_X:
        s = (cyl(x, BI.SEL_Y, 26, zi - 14, 14).union(cyl(x, BI.SEL_Y, 22, zi - 20, 6))
             .union(cyl(x, BI.SEL_Y, 9, zi, z_face - zi + 2)).union(cyl(x, BI.SEL_Y, 12, z_face, 2)))
        sel = s if sel is None else sel.union(s)
        k = cyl(x, BI.SEL_Y, 20, z_face + 3, 15.5)
        bout = k if bout is None else bout.union(k)
    c["selecteurs"] = (sel, "#b0bec5")
    c["boutons_alu"] = (bout, "#cfd8dc")
    # poussoirs Ø12 (?) : tête Ø14 × 3, corps Ø12 × 20 ; LED 5 mm + clip
    p = None
    for x in BI.BTN_X:
        b = cyl(x, BI.BTN_Y, 14, z_face, 3).union(cyl(x, BI.BTN_Y, 12, z_face - 20, 20))
        p = b if p is None else p.union(b)
    c["poussoirs"] = (p, "#eceff1")
    c["LED"] = (cyl(BI.LED_X[0], BI.LED_Y, 6.5, zi - 9, 9).union(cyl(BI.LED_X[0], BI.LED_Y, 5, zi, z_face - zi + 3)), "#e53935")
    return c

# ---------- versions ----------
def version_imprimee():
    face, coque = BI.face(), BI.coque()
    boit = {"face imprimée": (face, "#ff8f00"), "coque imprimée": (coque, "#37474f")}
    comp = composants(BI.PAROI + 5, BI.D, BI.PAROI)
    comp["presse-étoupe"] = (cq.Workplane("XZ", origin=(0, BI.PAROI + 9, 0)).center(0, BI.PE_Z).circle(11).extrude(6), "#212121")
    return boit, comp, BI.D - BI.H_FACE

def version_usinee(nom):
    pieces, D = US.boitier(nom)
    m = US.MATIERES[nom]
    col = {"alu": ("#b0b7bd", "#9aa3aa"), "bois": ("#8d5a2b", "#a0693a")}[nom]
    boit = {"dos": (pieces["dos"], col[1]), "cadre 1": (pieces["cadre_1"], col[0]),
            "cadre 2": (pieces["cadre_2"], col[1]), "face": (pieces["face"], col[0])}
    comp = composants(m["dos"] + 6, D, m["lamage"])
    comp["entretoises"] = (cq.Workplane("XY").pushPoints([(dx, BI.CARTE[2] + dy) for dx, dy in BI.CARTE_TROUS])
                           .circle(2.5).extrude(6).translate((0, 0, m["dos"])), "#c0a000")
    x, y, _ = US.PE
    comp["presse-étoupe"] = (cyl(x, y, 22, m["dos"], 8), "#212121")
    return boit, comp, D - m["face"]

def version_alu2p(d=A2.D):
    p = A2.pieces(d)
    boit = {"coque alu": (p["coque"], "#b0b7bd"), "couvercle": (p["couvercle"], "#8f989f")}
    comp = composants(A2.COUV + A2.ENTRETOISE, d, A2.LAMAGE, tourne=True, h_bar=2.5)
    comp["entretoises"] = (cq.Workplane("XY").pushPoints([(dx, BI.CARTE[2] + dy) for dx, dy in BI.CARTE_TROUS])
                           .polygon(6, 5.8).extrude(A2.ENTRETOISE).translate((0, 0, A2.COUV)), "#c0a000")
    x, y, _ = A2.PE
    comp["presse-étoupe"] = (cyl(x, y, 22, A2.COUV, 8), "#212121")
    return boit, comp, A2.COUV

# ---------- collisions ----------
def collisions(boit, comp):
    res = []
    items = list(comp.items())
    for (a, (sa, _)), (b, (sb, _)) in itertools.combinations(items, 2):
        v = sa.intersect(sb).val().Volume() if sa.intersect(sb).vals() else 0
        if v > 0.5: res.append((a, b, round(v, 1)))
    for a, (sa, _) in items:
        for b, (sb, _) in boit.items():
            try:
                v = sa.intersect(sb).val().Volume()
            except Exception:
                v = 0
            if v > 0.5: res.append((a, b, round(v, 1)))
    return res

# ---------- rendu (pyvista, hors écran : lancer sous xvfb-run sur un serveur) ----------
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
            m = pv.PolyData(P, F)
            pl.add_mesh(m, color=couleur, opacity=0.3 if nom in transparents else 1.0, smooth_shading=False,
                        specular=0.25, ambient=0.25)
    pl.add_text(titre, font_size=12, color="black")
    pl.camera_position = "iso"
    c = pl.camera; f = np.array(c.focal_point); d = np.linalg.norm(np.array(c.position) - f)
    v = np.array(vue) / np.linalg.norm(vue)
    c.position = tuple(f + v * d); c.up = (0, 1, 0.2)
    pl.reset_camera(); pl.camera.zoom(1.15)
    pl.screenshot(fichier); pl.close()

def assemblage_step(objets, fichier, eclate=None):
    a = cq.Assembly()
    for nom, (wp, couleur) in objets.items():
        a.add(wp.translate((0, 0, (eclate or {}).get(nom, 0))), name=nom.replace(" ", "_"), color=cq.Color(couleur))
    a.save(fichier)

if __name__ == "__main__":
    rapport = []
    versions = [("imprime", version_imprimee), ("alu", lambda: version_usinee("alu")), ("bois", lambda: version_usinee("bois")),
                ("alu_2pieces", version_alu2p)]
    if len(sys.argv) > 2: versions = [v for v in versions if v[0] in sys.argv[2:]]
    for nom, fn in versions:
        boit, comp, z_joint = fn()
        col = collisions(boit, comp)
        rapport.append("%s : %s" % (nom, "aucune collision" if not col else "; ".join("%s / %s : %s mm3" % c for c in col)))
        objets = dict(boit); objets.update(comp)
        assemblage_step(objets, os.path.join(OUT, "assemblage_%s.step" % nom))
        # vue éclatée : face + commandes montées dessus soulevées de 45 mm
        haut = [k for k in objets if k.startswith("face") or k in ("volant", "selecteurs", "boutons_alu", "poussoirs", "LED")]
        if nom in ("alu", "bois"): haut += ["cadre 2"]
        ecl = {k: 45 for k in haut}
        if nom in ("alu", "bois"): ecl["cadre 2"] = 22
        if nom == "alu_2pieces":   # vue éclatée : couvercle et PCB descendus, coque + commandes en place
            ecl = {k: -45 for k in ("couvercle", "entretoises", "presse-étoupe", "PCB", "barrettes", "ESP32", "borniers", "regulateur")}
        titre = {"imprime": "impression 3D", "alu": "usiné alu", "bois": "usiné bois", "alu_2pieces": "alu 2 pièces"}[nom]
        rendu(objets, os.path.join(OUT, "vue_eclatee_%s.png" % nom), "Pendant sans écran - %s, vue éclatée" % titre, eclate=ecl)
        rendu(objets, os.path.join(OUT, "vue_%s.png" % nom), "Pendant sans écran - %s" % titre)
        if nom == "alu_2pieces":
            rendu(objets, os.path.join(OUT, "vue_dessous_alu_2pieces.png"), "Alu 2 pièces, vue de dessous (couvercle transparent)",
                  transparents=("couvercle",), vue=(-0.8, -1.1, -1.4))
            rendu(boit, os.path.join(OUT, "vue_poche_alu_2pieces.png"), "Coque alu, poche vue de l'arrière",
                  vue=(-0.6, -0.9, -1.6), transparents=("couvercle",))
        if nom == "imprime":
            rendu(objets, os.path.join(OUT, "vue_interieur_imprime.png"), "Intérieur (face transparente)",
                  transparents=("face imprimée",))
    if len(sys.argv) <= 2:
        open(os.path.join(OUT, "collisions.txt"), "w").write("\n".join(rapport) + "\n")
    print("\n".join(rapport))
