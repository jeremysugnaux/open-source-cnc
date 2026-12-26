"""Modèles 3D des pièces achetées qui n'ont pas de STEP dans la bibliothèque KiCad (rév. B « moderne », 26 déc. 2026).
usage : python3 pieces_reelles.py <dossier_sortie>

- poussoir 12 × 12 × 12 mm KH-12X12X12H-TJ (LCSC C18186459), origine = patte 1 comme l'empreinte KiCad SW_PUSH-12mm ;
- capuchon rond Ø 12 pour poussoir 12 × 12 (type « A24 », tige carrée 3,8 (?)) ;
- volant MPG 60 mm 100 crans (modèle courant AliExpress « manual pulse generator 60 mm ») :
  collerette Ø 80 graduée 0-100, bouton Ø 60 avec manivelle, corps arrière Ø 58 × 21 et bornier 6 vis (profondeur totale ≈ 30 sous la collerette (?)), 3 vis M4 sur Ø 72 ;
- presse-étoupe M12 × 1,5 (câble Ø 3-6,5).
Les cotes marquées (?) sont typiques (fiches des vendeurs) : les mesurer à réception et relancer.
Repère du volant : Z = 0 sur la face avant du boîtier, +Z vers l'utilisateur.
"""
import math, os, sys
import cadquery as cq


def cyl(d, h, z0=0.0, x=0.0, y=0.0):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(h)


# ---------- poussoir 12 × 12 × 12 ----------
def poussoir():
    cx, cy = 6.25, -2.5                     # centre du corps (repère STEP KiCad : Y vers le haut)
    base = cq.Workplane("XY").box(12, 12, 3.4, centered=(True, True, False)).edges("|Z").fillet(0.4).translate((cx, cy, 0))
    capot = cq.Workplane("XY").box(12, 12, 0.3, centered=(True, True, False)).translate((cx, cy, 3.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            capot = capot.union(cyl(1.6, 0.35, 3.7, cx + sx * 4.6, cy + sy * 4.6))   # 4 rivets du capot métal
    capot = capot.cut(cyl(7.6, 1, 3.3, cx, cy))
    tige = (cyl(7.0, 1.3, 3.0, cx, cy)
            .union(cq.Workplane("XY").box(3.8, 3.8, 12.0 - 4.3, centered=(True, True, False)).edges("|Z").fillet(0.3)
                   .translate((cx, cy, 4.3))))                                       # tige carrée 3,8 (?) jusqu'à 12 mm
    pattes = None
    for x in (0.0, 12.5):
        for y in (0.0, -5.0):
            p = cq.Workplane("XY").box(0.8, 0.5, 3.5 + 0.5, centered=(True, True, False)).translate((x, y, -3.5))
            pattes = p if pattes is None else pattes.union(p)
    return {"corps": (base, "#1b1b1b"), "capot": (capot, "#c0c0c0"), "tige": (tige, "#262626"), "pattes": (pattes, "#d0d0d0")}


# ---------- capuchon Ø 12 ----------
def capuchon(d=12.0, h=6.0, couleur="#e0e0e0"):
    c = cyl(d, h).faces(">Z").edges().fillet(1.2)
    c = c.cut(cq.Workplane("XY").box(3.9, 3.9, 4.3, centered=(True, True, False)).translate((0, 0, -0.01)))
    c = c.cut(cq.Workplane("XY").workplane(offset=h - 0.6).sphere(30).translate((0, 0, 30 + h - 0.6 - 30)).intersect(cyl(d - 3, 2, h - 0.6)))
    return c


# ---------- volant MPG 60 mm ----------
MPG = dict(COLLERETTE=80.0, COLL_H=3.2, BOUTON=60.0, BOUTON_H=17.0, CORPS=58.0, CORPS_H=21.0, PCD=72.0, TROU=4.3)


def volant():
    m = MPG
    coll = cyl(m["COLLERETTE"], m["COLL_H"]).faces(">Z").edges().fillet(0.8)
    for k in range(3):                                  # 3 trous M4 fraisés sur Ø 72
        a = math.radians(-90 + 120 * k)
        x, y = m["PCD"] / 2 * math.cos(a), m["PCD"] / 2 * math.sin(a)
        coll = coll.cut(cyl(m["TROU"], 5, -1, x, y)).cut(
            cq.Workplane("XY").workplane(offset=m["COLL_H"] - 2.0).center(x, y).circle(2.15).workplane(offset=2.01).circle(4.2).loft())
    grad = None
    for i in range(100):                                # 100 graduations gravées, longues tous les 10
        a = 2 * math.pi * i / 100
        lg = 4.0 if i % 10 == 0 else (2.8 if i % 5 == 0 else 1.8)
        r0 = m["BOUTON"] / 2 + 1.6
        g = (cq.Workplane("XY").box(lg, 0.45, 0.5, centered=(False, True, False))
             .translate((r0, 0, m["COLL_H"] - 0.3)).rotate((0, 0, 0), (0, 0, 1), math.degrees(a) + 90))
        grad = g if grad is None else grad.union(g)
    coll = coll.cut(grad)
    z = m["COLL_H"] + 0.6
    jupe = cyl(m["BOUTON"], 7.0, z)
    for i in range(60):                                 # moletage de la jupe
        a = 360.0 * i / 60
        jupe = jupe.cut(cq.Workplane("XY").box(1.4, 1.4, 7.2, centered=(True, True, False))
                        .rotate((0, 0, 0), (0, 0, 1), 45).translate((m["BOUTON"] / 2, 0, z - 0.1))
                        .rotate((0, 0, 0), (0, 0, 1), a))
    dessus = (cq.Workplane("XY").workplane(offset=z + 7.0).circle(m["BOUTON"] / 2).workplane(offset=m["BOUTON_H"] - 7.0)
              .circle(m["BOUTON"] / 2 - 4.0).loft().edges(">Z").fillet(2.0))
    bouton = jupe.union(dessus)
    zt = z + m["BOUTON_H"]
    bouton = bouton.cut(cyl(16.0, 3.0, zt - 2.5, 17.0, 0)).cut(cyl(m["BOUTON"] - 16, 0.6, zt - 0.6))   # cuvette + décor
    manivelle = cyl(9.0, 1.0, zt - 2.5, 17.0, 0).union(
        cq.Workplane("XY").workplane(offset=zt - 1.5).center(17.0, 0).circle(4.0).workplane(offset=13.0).circle(3.4).loft()
        .faces(">Z").edges().fillet(1.5))
    corps = cyl(m["CORPS"], m["CORPS_H"], -m["CORPS_H"]).edges("<Z").fillet(1.5)
    bornier = cq.Workplane("XY").box(30.0, 8.0, 8.0, centered=(True, True, False)).translate((0, -m["CORPS"] / 2 + 9.0, -m["CORPS_H"] - 8.0))
    vis = None
    for i in range(6):
        v = cyl(2.6, 0.8, -m["CORPS_H"] - 8.8, -12.5 + 5 * i, -m["CORPS"] / 2 + 9.0)
        vis = v if vis is None else vis.union(v)
    return {"collerette": (coll, "#1e1e1e"), "bouton": (bouton, "#2b2b2b"), "manivelle": (manivelle, "#c62828"),
            "corps": (corps, "#9e9e9e"), "bornier": (bornier, "#37474f"), "vis bornier": (vis, "#d4af37")}


# ---------- presse-étoupe M12 ----------
def presse_etoupe():
    hexa = cq.Workplane("XY").polygon(6, 17.0).extrude(4.0).edges("|Z").fillet(0.3)
    dome = cq.Workplane("XY").workplane(offset=4.0).circle(7.5).workplane(offset=6.0).circle(5.5).loft().edges(">Z").fillet(1.0)
    filet = cyl(12.0, 8.0, -8.0)
    ecrou = cq.Workplane("XY").workplane(offset=-8.0).polygon(6, 17.0).extrude(3.0)
    pe = hexa.union(dome).union(filet).cut(cyl(6.5, 30, -15))
    return {"presse-étoupe": (pe, "#212121"), "écrou": (ecrou, "#303030")}


# ---------- sélecteur Legion MFR01 (version PCB), d'après la fiche Legion « MFR01 SERIES » ----------
# origine = axe, Z = 0 sur le dessus du PCB ; corps Ø 32 × 14 (dont cône 12,5), canon M10 × 5,5, axe Ø 6 dépassant
# de 14 mm de la face avant du corps (méplat sur les 6,5 derniers mm), 2 ergots Ø 4 × 1,5 à ± 11 mm sur l'axe Y
def selecteur_mfr01():
    corps = (cq.Workplane("XY").circle(14.5).workplane(offset=12.5).circle(16.0).loft()
             .union(cyl(32.0, 1.5, 12.5)))
    corps = corps.cut(cyl(7.6, 1, 13.6))
    ergots = cyl(4.0, 1.5, 14.0, 0, 11.0).union(cyl(4.0, 1.5, 14.0, 0, -11.0))
    canon = cyl(10.0, 5.5, 14.0)                 # canon fileté M10 de 5,5 directement sur le corps (pas d embase, fiche Legion)
    axe = cyl(6.0, 14.0, 14.0).cut(cq.Workplane("XY").box(6, 2, 6.5, centered=(True, False, False)).translate((0, 1.5, 21.5)))
    broches = None
    for k in range(6):
        a = math.radians(36 * k)
        b = (cq.Workplane("XY").box(2.4, 0.6, 4.5, centered=(True, True, False)).translate((0, 0, -4.5))
             .rotate((0, 0, 0), (0, 0, 1), -36 * k).translate((14 * math.sin(a), 14 * math.cos(a), 0)))
        broches = b if broches is None else broches.union(b)
    broches = broches.union(cq.Workplane("XY").box(0.6, 2.4, 4.5, centered=(True, True, False)).translate((0, 0, -4.5)))
    return {"corps": (corps, "#1e1e1e"), "ergots": (ergots, "#1e1e1e"), "canon M10": (canon, "#c8c8c8"),
            "axe": (axe, "#d0d0d0"), "broches": (broches, "#d4af37")}


# ---------- Waveshare ESP32-S3-Zero-M (18 × 23,5), vue de dessus, USB vers -Y ----------
# origine = centre de la carte, Z = 0 sur la face composants ; broches mâles soudées vers +Z... ici retournée :
# on la décrit telle qu'enfichée SOUS le PCB : Z = 0 au dessous du PCB, tout vers -Z.
def esp32_s3_zero():
    zf = -8.5                                   # bas des barrettes femelles (8,5 mm)
    entretoise = None
    for x in (-7.62, 7.62):
        e = cq.Workplane("XY").box(2.5, 22.86, 2.5, centered=(True, True, False)).translate((x, 0, zf - 2.5))
        entretoise = e if entretoise is None else entretoise.union(e)
    carte = cq.Workplane("XY").box(18.0, 23.5, 1.0, centered=(True, True, False)).translate((0, 0, zf - 3.5))
    puce = cq.Workplane("XY").box(7.0, 7.0, 0.9, centered=(True, True, False)).translate((0, 2.0, zf - 4.4))
    usb = cq.Workplane("XY").box(8.9, 7.3, 3.2, centered=(True, True, False)).edges("|Y").fillet(1.2).translate((0, -23.5 / 2 + 3.0, zf - 6.7))
    boutons = (cq.Workplane("XY").box(3.0, 2.0, 1.2, centered=(True, True, False)).translate((-5.5, -7.0, zf - 4.7))
               .union(cq.Workplane("XY").box(3.0, 2.0, 1.2, centered=(True, True, False)).translate((5.5, -7.0, zf - 4.7))))
    return {"carte Zero": (carte, "#1a237e"), "entretoises": (entretoise, "#111111"), "ESP32-S3": (puce, "#333333"),
            "USB-C": (usb, "#c0c0c0"), "boutons BOOT RESET": (boutons, "#eeeeee")}


def assemblage(parts):
    a = cq.Assembly()
    for nom, (wp, coul) in parts.items():
        a.add(wp, name=nom.replace(" ", "_"), color=cq.Color(coul))
    return a


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(OUT, exist_ok=True)
    assemblage(poussoir()).save(os.path.join(OUT, "poussoir_KH-12X12X12H.step"))
    cq.exporters.export(capuchon(), os.path.join(OUT, "capuchon_12mm.step"))
    assemblage(volant()).save(os.path.join(OUT, "volant_MPG_60mm.step"))
    assemblage(presse_etoupe()).save(os.path.join(OUT, "presse_etoupe_M12.step"))
    assemblage(selecteur_mfr01()).save(os.path.join(OUT, "selecteur_Legion_MFR01.step"))
    assemblage(esp32_s3_zero()).save(os.path.join(OUT, "ESP32-S3-Zero_enfichee.step"))
    print("ok")
