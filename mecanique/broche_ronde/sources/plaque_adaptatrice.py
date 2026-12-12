"""Plaque adaptatrice MP-014 -> collier de broche Ø80 (rév. A, 12 déc 2026).

Génère plaque_adaptatrice_MP014_collier80.step + plan PNG/SVG.
Repère : X = largeur (axe X machine), Z = hauteur (0 = bas de MP-014),
Y = épaisseur (0 = face arrière, contre MP-014 ; +EP = face avant, côté collier).
Cotes MP-014 mesurées dans Manufacturing/Drawings/MP-014 — Spindle Mounting Plate.step.
Usage : python3 plaque_adaptatrice.py <dossier_sortie>
"""
import sys, os
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_EDGE
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Line
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt, gp_Ax2, gp_Dir
from OCP.STEPControl import STEPControl_Writer, STEPControl_AsIs

# --- paramètres -------------------------------------------------------------
L, H, EP, R = 164.4, 140.0, 12.0, 10.0        # contour identique à MP-014
COL_M6 = 47.5                                  # 2 rangées MP-014 à 95 mm
ROWS_M6 = [9.0, 44.0, 79.0, 114.0]             # pas 35 mm depuis le bas de MP-014
CSK_D, HOLE_D = 12.6, 6.6                      # fraisure 90° pour M6 DIN 7991 (tête 12)
BANDES = [(-37.0, -9.0), (9.0, 37.0)]          # dégagement des 2 bandes en relief (0,8 mm) de MP-014
BANDE_P = 1.2
# Collier G-Penny Ø80 (semelle 19 + 110 + 19 = 148, profondeur 79) : trous des pattes
COL_COLLIER = 64.5                             # milieu des pattes de 19 mm (110/2 + 19/2)
Z_COLLIER = (8.0, 87.0)                        # collier posé en bas de la plaque (79 mm)
ROWS_COLLIER = [22.5, 72.5]                    # HYPOTHÈSE entraxe 50 : à vérifier sur le collier reçu
TAP_D = 5.0                                    # avant-trou M6

def cyl(x, z, d, y0, h):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y0, z), gp_Dir(0, 1, 0)), d / 2, h).Shape()

def cut(a, b):
    op = BRepAlgoAPI_Cut(a, b); op.Build(); return op.Shape()

def build():
    s = BRepPrimAPI_MakeBox(gp_Pnt(-L / 2, 0, 0), L, EP, H).Shape()
    f = BRepFilletAPI_MakeFillet(s); e = TopExp_Explorer(s, TopAbs_EDGE)
    while e.More():
        ed = TopoDS.Edge(e.Current()); c = BRepAdaptor_Curve(ed)
        if c.GetType() == GeomAbs_Line and abs(c.Line().Direction().Y()) > 0.99:
            f.Add(R, ed)
        e.Next()
    s = f.Shape()
    for x0, x1 in BANDES:                      # poches arrière
        s = cut(s, BRepPrimAPI_MakeBox(gp_Pnt(x0, -1, -1), x1 - x0, BANDE_P + 1, H + 2).Shape())
    for x in (-COL_M6, COL_M6):                # 8 trous fraisés M6 (vis par l'avant)
        for z in ROWS_M6:
            s = cut(s, cyl(x, z, HOLE_D, -1, EP + 2))
            cone = BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, EP + 0.01, z), gp_Dir(0, -1, 0)),
                                        CSK_D / 2 + 0.01, 0.0, CSK_D / 2 + 0.01).Shape()
            s = cut(s, cone)
    for x in (-COL_COLLIER, COL_COLLIER):      # 4 taraudages M6 traversants pour le collier
        for z in ROWS_COLLIER:
            s = cut(s, cyl(x, z, TAP_D, -1, EP + 2))
    return s

def plan(out):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Circle, Rectangle
    fig, (a, b) = plt.subplots(1, 2, figsize=(13, 7.2), gridspec_kw={"width_ratios": [3, 1.1]})
    a.set_title("Vue de face (côté collier) — plaque adaptatrice 164,4 × 140 × 12, alu 6061/5083", fontsize=10)
    a.add_patch(FancyBboxPatch((-L / 2 + R, R), L - 2 * R, H - 2 * R, boxstyle=f"round,pad={R}", fill=False, lw=1.6))
    for x0, x1 in BANDES:
        a.add_patch(Rectangle((x0, 0), x1 - x0, H, fill=True, alpha=.10, color="tab:blue", lw=0))
    a.add_patch(Rectangle((-74, Z_COLLIER[0]), 148, 79, fill=False, ls="--", color="tab:orange", lw=1.2))
    a.text(0, Z_COLLIER[1] + 2, "emprise semelle collier 148 × 79 (pointillé)", ha="center", fontsize=8, color="tab:orange")
    for x in (-COL_M6, COL_M6):
        for z in ROWS_M6:
            a.add_patch(Circle((x, z), CSK_D / 2, fill=False, lw=1)); a.add_patch(Circle((x, z), HOLE_D / 2, fill=False, lw=1))
    for x in (-COL_COLLIER, COL_COLLIER):
        for z in ROWS_COLLIER:
            a.add_patch(Circle((x, z), 3, fill=False, color="tab:red", lw=1.3)); a.add_patch(Circle((x, z), TAP_D / 2, fill=False, color="tab:red", lw=.8))
    a.text(-COL_M6, 124, "8 × Ø6,6 fraisé 90° Ø12,6\n(M6×20 DIN 7991 dans MP-014)", ha="center", fontsize=7.5)
    a.text(L / 2 + 22, 48, "4 × M6 traversant\n(pattes du collier)\nENTRAXE 50 À VÉRIFIER\nsur le collier reçu", ha="left", fontsize=7.5, color="tab:red")
    a.text(0, 132, "bleu = poches arrière 28 × 1,2 (dégagent les 2 bandes en relief de MP-014)", ha="center", fontsize=7.5, color="tab:blue")
    def cote(ax, p0, p1, t, off, vert=False):
        if vert:
            ax.annotate("", (off, p0), (off, p1), arrowprops=dict(arrowstyle="<->", lw=.7)); ax.text(off - 2, (p0 + p1) / 2, t, rotation=90, ha="right", va="center", fontsize=7.5)
        else:
            ax.annotate("", (p0, off), (p1, off), arrowprops=dict(arrowstyle="<->", lw=.7)); ax.text((p0 + p1) / 2, off - 2, t, ha="center", va="top", fontsize=7.5)
    cote(a, -L / 2, L / 2, "164,4", -14); cote(a, -COL_M6, COL_M6, "95", -6); cote(a, -COL_COLLIER, COL_COLLIER, "129 (pattes 19 mm)", 148)
    cote(a, 0, H, "140", -L / 2 - 10, True); cote(a, ROWS_M6[0], ROWS_M6[1], "35", -COL_M6 - 9, True)
    cote(a, 0, ROWS_M6[0], "9", -COL_M6 - 9, True); cote(a, ROWS_COLLIER[0], ROWS_COLLIER[1], "50 ?", COL_COLLIER + 12, True)
    cote(a, 0, ROWS_COLLIER[0], "22,5", COL_COLLIER + 12, True)
    a.set_xlim(-100, 140); a.set_ylim(-22, 158); a.set_aspect("equal"); a.axis("off")
    # coupe latérale schématique
    b.set_title("Coupe côté : MP-014 + plaque + collier", fontsize=10)
    b.add_patch(Rectangle((-8.8, 0), 8.8, 140, color="0.6")); b.text(-4.4, 70, "MP-014 (8 + 0,8)", rotation=90, ha="center", va="center", fontsize=7.5)
    b.add_patch(Rectangle((0, 0), 12, 140, color="tab:blue", alpha=.35)); b.text(6, 70, "plaque 12", rotation=90, ha="center", va="center", fontsize=7.5)
    b.add_patch(Rectangle((12, 8), 13, 79, color="tab:orange", alpha=.4)); b.text(18.5, 47.5, "semelle 13", rotation=90, ha="center", va="center", fontsize=7)
    b.add_patch(Rectangle((25, 8), 83, 79, fill=False, ls="--", color="tab:orange"))
    b.add_patch(Rectangle((36, -95), 80, 230, fill=False, color="k", lw=1.2)); b.plot([76, 76], [-105, 145], "k-.", lw=.6)
    b.text(76, -100, "broche Ø80 × 230", ha="center", fontsize=7)
    b.annotate("", (12, 120), (76, 120), arrowprops=dict(arrowstyle="<->", lw=.7)); b.text(44, 122, "64 (collier)", ha="center", fontsize=7)
    b.annotate("", (0, 150), (76, 150), arrowprops=dict(arrowstyle="<->", lw=.7)); b.text(38, 152, "76 : axe ↔ face MP-014", ha="center", fontsize=7)
    b.set_xlim(-15, 125); b.set_ylim(-110, 165); b.set_aspect("equal"); b.axis("off")
    fig.text(0.01, 0.01, "Rév. A, 12 déc 2026 — proposition, non validée. Cotes MP-014 mesurées sur le STEP du dépôt ; collier d'après la fiche G-Penny (trous des pattes non cotés).", fontsize=7.5)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(out, f"plan_plaque_adaptatrice.{ext}"), dpi=150)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    shape = build()
    w = STEPControl_Writer(); w.Transfer(shape, STEPControl_AsIs)
    w.Write(os.path.join(out, "plaque_adaptatrice_MP014_collier80.step"))
    plan(out)
    print("ok")
