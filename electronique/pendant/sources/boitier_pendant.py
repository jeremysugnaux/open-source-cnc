"""Boîtier du pendant FluidNC maison, rév. B (9 déc. 2026) : écran 4,3" + volant, sans boutons ni AU.

Génère avec CadQuery (pip install cadquery) :
  - version impression 3D : face avant + coque arrière (PETG/ASA), STEP + STL
  - version alu usinée sur la CNC : face avant 5 mm, 2 cadres 15 mm, plaque arrière 4 mm
    (+ insert PC/PETG pour la fenêtre d'antenne), STEP + STL

usage : python3 boitier_pendant.py <dossier_sortie>

Repère : X = largeur (centrée), Y = longueur (0 = bout câble, en bas ; L = haut, côté écran),
Z = épaisseur (0 = dos, D = face avant). Toutes les cotes en mm.
Cotes des composants marquées (?) : à mesurer sur les pièces reçues avant impression/usinage.
"""
import os, sys, math
import cadquery as cq

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

# ---------------- paramètres généraux
W, L, D = 130.0, 210.0, 40.0      # encombrement extérieur
R_ANGLE = 8.0                      # rayon des angles (vue de face)
PAROI = 3.0                        # paroi version imprimée
H_FACE = 16.0                      # hauteur de la face avant imprimée (Z de D-18 à D)

# écran ESP32-8048S043C 4,3" en paysage (?)
ECR_W, ECR_H = 97.0, 56.0          # fenêtre visible (zone active 95,0 × 53,9)
ECR_Y = 150.0                      # centre de la fenêtre
CYD_W, CYD_H = 106.0, 68.0         # circuit de l'écran (?)
CYD_TROUS = [(-49.0, -30.0), (49.0, -30.0), (-49.0, 30.0), (49.0, 30.0)]  # (?) M3 relatifs au centre écran

# pas de boutons physiques en rév. B (tout est sur l'écran tactile)
BTN_Y = 0.0
BTN_X = []
BTN_D = 16.2

# volant MPG 60 mm (?)
MPG_Y = 56.0
MPG_DECOUPE = 62.0
MPG_PCD = 72.0
MPG_TROU = 4.3                      # passage M4
MPG_BRIDE = 80.0
# version économique : encodeur EC11 (axe 6 mm, canon M7) + gros bouton alu Ø 40, perçage 7,2
VOLANT = "MPG"                      # "MPG" ou "EC11" (changé plus bas pour la pièce _eco)
EC11_TROU = 7.2

# pas d'arrêt d'urgence en rév. B
AU = False
AU_Z = 22.0
AU_D = 22.3

# presse-étoupe M16 sur la face inférieure (Y = 0)
PE_D = 16.3
PE_Z = 20.0

# vis d'assemblage : 4 × M3, inserts à chaud M3 (Ø4,2 × 5,7) dans la face avant
VIS = [(-W / 2 + 9, 9), (W / 2 - 9, 9), (-W / 2 + 9, L - 9), (W / 2 - 9, L - 9)]
BOSSAGE_D = 9.0

# carte porteuse 90 × 80 sur 4 entretoises M3 dans la coque arrière
# petite carte PND-B 60 × 45 sur 4 entretoises M3 dans la coque arrière, derrière l'écran
PCB_W, PCB_H = 60.0, 45.0
PCB_Y = 150.0                       # centre
PCB_TROUS = [(-26, -18.5), (26, -18.5), (-26, 18.5), (26, 18.5)]

# aimants Ø10 × 3 au dos (optionnel)
AIMANTS = [(-40, 30), (40, 30), (-40, 185), (40, 185)]

# fenêtre d'antenne (version alu) : au-dessus du module ESP32 du CYD (?)
ANT_Y = ECR_Y + 10.0   # module ESP32-S3 derrière l'écran (?)
ANT_W, ANT_H = 40.0, 22.0


def bloc(w, l, h, r, z0=0.0):
    return (cq.Workplane("XY").workplane(offset=z0).center(0, l / 2)
            .rect(w, l).extrude(h).edges("|Z").fillet(r))


def percer_face(solide, z_face, ep, avec_ecran_chanfrein=True):
    """Découpes de la face avant (Z = z_face, épaisseur ep vers le bas)."""
    wp = cq.Workplane("XY").workplane(offset=z_face - ep - 1)
    # écran
    solide = solide.cut(wp.center(0, ECR_Y).rect(ECR_W, ECR_H).extrude(ep + 2))
    if avec_ecran_chanfrein:
        ch = (cq.Workplane("XY").workplane(offset=z_face - 1.5).center(0, ECR_Y)
              .rect(ECR_W, ECR_H).workplane(offset=1.5).rect(ECR_W + 3, ECR_H + 3).loft())
        solide = solide.cut(ch)
    # boutons
    for x in BTN_X:
        solide = solide.cut(cq.Workplane("XY").workplane(offset=z_face - ep - 1).center(x, BTN_Y).circle(BTN_D / 2).extrude(ep + 2))
    if VOLANT == "EC11":
        return solide.cut(cq.Workplane("XY").workplane(offset=z_face - ep - 1).center(0, MPG_Y).circle(EC11_TROU / 2).extrude(ep + 2))
    # MPG
    solide = solide.cut(cq.Workplane("XY").workplane(offset=z_face - ep - 1).center(0, MPG_Y).circle(MPG_DECOUPE / 2).extrude(ep + 2))
    for k in range(3):
        a = math.radians(-90 + 120 * k)
        x, y = MPG_PCD / 2 * math.cos(a), MPG_Y + MPG_PCD / 2 * math.sin(a)
        solide = solide.cut(cq.Workplane("XY").workplane(offset=z_face - ep - 1).center(x, y).circle(MPG_TROU / 2).extrude(ep + 2))
    return solide


def percer_bouts(solide, ep):
    """Presse-étoupe en bas (Y=0) ; AU sur le haut (Y=L) seulement si AU = True."""
    pe = cq.Workplane("XZ", origin=(0, ep + 1, 0)).center(0, PE_Z).circle(PE_D / 2).extrude(ep + 2)
    solide = solide.cut(pe)
    if AU:
        au = cq.Workplane("XZ", origin=(0, L + 1, 0)).center(0, AU_Z).circle(AU_D / 2).extrude(ep + 2)
        enc = cq.Workplane("XZ", origin=(0, L + 1, 0)).center(0, AU_Z + AU_D / 2).rect(3.2, 3.4).extrude(ep + 2)
        solide = solide.cut(au).cut(enc)
    return solide


def plaque_cyd(z_dessous_face):
    """Bossages M3 pour visser le CYD sous la face (vis M3 × 6 dans inserts ou autotaraudeuses)."""
    b = None
    for (dx, dy) in CYD_TROUS:
        p = (cq.Workplane("XY").workplane(offset=z_dessous_face - 4).center(dx, ECR_Y + dy)
             .circle(3.5).extrude(4).faces(">Z").workplane().hole(2.5, 4))
        b = p if b is None else b.union(p)
    return b


# ======================= VERSION IMPRESSION 3D =======================
def impression_face_avant():
    z0 = D - H_FACE
    ext = bloc(W, L, H_FACE, R_ANGLE, z0)
    inn = bloc(W - 2 * PAROI, L - 2 * PAROI, H_FACE - PAROI, R_ANGLE - PAROI, z0).translate((0, PAROI, 0))
    f = ext.cut(inn)
    # bossages vis + inserts M3
    for (x, y) in VIS:
        boss = cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(BOSSAGE_D / 2).extrude(H_FACE - PAROI)
        f = f.union(boss)
        f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(x, y).circle(4.2 / 2).extrude(6.0))
    f = f.union(plaque_cyd(D - PAROI))
    f = percer_face(f, D, PAROI)
    # entretoise de sécurité : rebord d'emboîtement (lèvre 1,2 × 2 mm vers le bas)
    levre = (bloc(W - 2 * PAROI + 0.0, L - 2 * PAROI, 2.0, R_ANGLE - PAROI, z0 - 2.0).translate((0, PAROI, 0))
             .cut(bloc(W - 2 * PAROI - 2.4, L - 2 * PAROI - 2.4, 2.0, R_ANGLE - PAROI - 1.2, z0 - 2.0).translate((0, PAROI + 1.2, 0))))
    f = f.union(levre)
    return percer_bouts(f, PAROI)


def impression_coque_arriere():
    h = D - H_FACE
    ext = bloc(W, L, h, R_ANGLE, 0)
    inn = bloc(W - 2 * PAROI, L - 2 * PAROI, h, R_ANGLE - PAROI, PAROI).translate((0, PAROI, 0))
    c = ext.cut(inn)
    for (x, y) in VIS:
        boss = cq.Workplane("XY").center(x, y).circle(BOSSAGE_D / 2).extrude(h)
        c = c.union(boss)
        c = c.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(3.4 / 2).extrude(h + 1))
        c = c.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(6.2 / 2).extrude(3.1))  # tête M3
    # entretoises carte porteuse (Ø7, h 5, trou 2,5 pour M3 autotaraudeuse ou insert)
    for (dx, dy) in PCB_TROUS:
        c = c.union(cq.Workplane("XY").workplane(offset=PAROI).center(dx, PCB_Y + dy).circle(3.5).extrude(5)
                    .faces(">Z").workplane().hole(2.5, 5))
    # logements aimants Ø10,2 × 3,2 côté intérieur (fond plein dehors = aimant invisible)
    for (x, y) in AIMANTS:
        c = c.cut(cq.Workplane("XY").workplane(offset=PAROI - 3.2 + 3.0).center(x, y).circle(10.2 / 2).extrude(3.2))
    # trou de suspension (crochet) en haut au dos
    c = c.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, L - 22).slot2D(14, 6, 90).extrude(PAROI + 0.2))
    return percer_bouts(c, PAROI)


# ======================= VERSION ALU (usinée sur la CNC) =======================
EP_FACE_ALU, EP_CADRE, EP_DOS_ALU, PAROI_ALU = 5.0, 15.0, 4.0, 5.0
D_ALU = EP_FACE_ALU + 2 * EP_CADRE + EP_DOS_ALU
# 6 × M3 traversantes (vis M3 × 35 depuis le dos, taraudées dans la face avant)
VIS_ALU = [(-W / 2 + 6, 6), (W / 2 - 6, 6), (-W / 2 + 6, L - 6), (W / 2 - 6, L - 6),
           (-W / 2 + 6, L / 2), (W / 2 - 6, L / 2)]


def alu_face_avant():
    z0 = D_ALU - EP_FACE_ALU
    f = bloc(W, L, EP_FACE_ALU, R_ANGLE, z0)
    f = percer_face(f, D_ALU, EP_FACE_ALU)
    # lamage dessous pour le CYD (épaisseur verre+cadre écran) : poche 52 × 88 × 1,5 (?)
    f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(0, ECR_Y).rect(CYD_W + 2, CYD_H + 2).extrude(1.6))
    # taraudages M3 pour le CYD (perçage 2,5, profondeur 3,5, non débouchant)
    for (dx, dy) in CYD_TROUS:
        f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(dx, ECR_Y + dy).circle(2.5 / 2).extrude(3.5))
    # taraudages M3 d'assemblage (non débouchants, 8 mm)
    for (x, y) in VIS_ALU:
        f = f.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(x, y).circle(2.5 / 2).extrude(4.0))
    return f


def alu_cadre(n):
    """Cadre 15 mm (2 pièces identiques sauf perçages des bouts : n=1 côté face, n=2 côté dos)."""
    z0 = EP_DOS_ALU + (EP_CADRE if n == 1 else 0.0)
    ext = bloc(W, L, EP_CADRE, R_ANGLE, z0)
    inn = bloc(W - 2 * PAROI_ALU, L - 2 * PAROI_ALU, EP_CADRE + 0.2, 3.0, z0 - 0.1).translate((0, PAROI_ALU, 0))
    c = ext.cut(inn)
    # coins pleins pour les vis (pavés 12 × 12) + milieux
    for (x, y) in VIS_ALU:
        pav = cq.Workplane("XY").workplane(offset=z0).center(x, y).rect(12, 12).extrude(EP_CADRE)
        c = c.union(pav.intersect(ext))
        c = c.cut(cq.Workplane("XY").workplane(offset=z0 - 0.1).center(x, y).circle(3.4 / 2).extrude(EP_CADRE + 0.2))
    # presse-étoupe : perçage sur le bout, au bon Z (PE_Z mesuré depuis le dos)
    return percer_bouts(c, PAROI_ALU)


def alu_plaque_arriere():
    p = bloc(W, L, EP_DOS_ALU, R_ANGLE, 0)
    for (x, y) in VIS_ALU:
        p = p.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(3.4 / 2).extrude(EP_DOS_ALU + 0.2))
        p = p.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(6.2 / 2).extrude(2.0))  # lamage tête BHC
    # taraudages M3 carte porteuse (non débouchants, 3 mm) -> entretoises M3 × 8 laiton
    for (dx, dy) in PCB_TROUS:
        p = p.cut(cq.Workplane("XY").workplane(offset=EP_DOS_ALU - 3.0).center(dx, PCB_Y + dy).circle(2.5 / 2).extrude(3.1))
    # fenêtre d'antenne + feuillure pour l'insert (2 mm de profondeur, 3 mm de recouvrement)
    p = p.cut(cq.Workplane("XY").workplane(offset=-0.1).center(0, ANT_Y).rect(ANT_W, ANT_H).extrude(EP_DOS_ALU + 0.2))
    p = p.cut(cq.Workplane("XY").workplane(offset=EP_DOS_ALU - 2.0).center(0, ANT_Y).rect(ANT_W + 6, ANT_H + 6).extrude(2.1))
    for (x, y) in AIMANTS:
        p = p.cut(cq.Workplane("XY").workplane(offset=-0.1).center(x, y).circle(10.2 / 2).extrude(3.1))
    return p


def alu_insert_antenne():
    return (cq.Workplane("XY").workplane(offset=EP_DOS_ALU - 2.0).center(0, ANT_Y).rect(ANT_W + 5.6, ANT_H + 5.6).extrude(2.0)
            .union(cq.Workplane("XY").workplane(offset=0).center(0, ANT_Y).rect(ANT_W - 0.4, ANT_H - 0.4).extrude(EP_DOS_ALU - 2.0)))


pieces = {
    "impression3d_face_avant": impression_face_avant(),
    "impression3d_coque_arriere": impression_coque_arriere(),
    "alu_face_avant_5mm": alu_face_avant(),
    "alu_cadre_15mm_cote_face": alu_cadre(1),
    "alu_cadre_15mm_cote_dos": alu_cadre(2),
    "alu_plaque_arriere_4mm": alu_plaque_arriere(),
    "alu_insert_antenne_PETG_ou_PC": alu_insert_antenne(),
}
VOLANT = "EC11"
pieces["impression3d_face_avant_eco_EC11"] = impression_face_avant()
VOLANT = "MPG"
for nom, p in pieces.items():
    cq.exporters.export(p, os.path.join(OUT, nom + ".step"))
    cq.exporters.export(p, os.path.join(OUT, nom + ".stl"), tolerance=0.05, angularTolerance=0.2)
    bb = p.val().BoundingBox()
    print(f"{nom:34s} {bb.xlen:6.1f} × {bb.ylen:6.1f} × {bb.zlen:5.1f} mm  vol {p.val().Volume()/1000:7.1f} cm3")

# vues isométriques (SVG) des deux assemblages
opts = dict(width=700, height=600, marginLeft=40, marginTop=40, showAxes=False,
            projectionDir=(-1.0, -1.4, 1.6), strokeWidth=0.4, showHidden=False)
imp = pieces["impression3d_face_avant"].union(pieces["impression3d_coque_arriere"])
cq.exporters.export(imp, os.path.join(OUT, "vue_iso_impression3d.svg"), opt=opts)
alu = pieces["alu_face_avant_5mm"]
for k in ("alu_cadre_15mm_cote_face", "alu_cadre_15mm_cote_dos", "alu_plaque_arriere_4mm"):
    alu = alu.union(pieces[k])
cq.exporters.export(alu, os.path.join(OUT, "vue_iso_alu.svg"), opt=opts)
dos = dict(opts, projectionDir=(0.8, -1.2, -1.6))
cq.exporters.export(alu, os.path.join(OUT, "vue_iso_alu_dos.svg"), opt=dos)
