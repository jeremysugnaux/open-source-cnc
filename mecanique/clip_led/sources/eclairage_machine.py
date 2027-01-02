"""12 clips + 2 fausses bandes LED de 850 mm, dans le repère de 1_bati (bati_3d.py).

Usage : python3 eclairage_machine.py <dossier de sortie>
"""
import os, sys
import cadquery as cq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clip_led as k

X_CLIPS = [25, 183, 341, 499, 657, 815]     # évite les écrous roses (835 et 865)
X0, L = 20, 850                             # bande : début et longueur
PAS = 1000 / 60                             # supposé : 60 LED par mètre

c = k.clip()
b = -k.W / 2
gaine = k.extr([k.P(b, 0.02), k.P(b + k.BANDE, 0.02), k.P(b + k.BANDE, k.EPAISSEUR), k.P(b, k.EPAISSEUR)], L).translate((X0, 0, 0))
m = b + k.BANDE / 2
puce = k.extr([k.P(m - 2.5, k.EPAISSEUR - 0.2), k.P(m + 2.5, k.EPAISSEUR - 0.2), k.P(m + 2.5, k.EPAISSEUR + 0.1), k.P(m - 2.5, k.EPAISSEUR + 0.1)], 5)
puces = cq.Compound.makeCompound([puce.val().translate(cq.Vector(X0 + PAS * (i + 0.5) - 2.5, 0, 0)) for i in range(int(L / PAS))])


def pose(s, cote):
    s = s.val() if hasattr(s, "val") else s
    s = s.translate(cq.Vector(0, 40, 70))
    # côté gauche : le même clip retourné (pas un miroir)
    return s if cote == "droite" else s.rotate(cq.Vector(450, 350, 0), cq.Vector(450, 350, 1), 180)


asm = cq.Assembly(name="Eclairage_LED")
for cote in ("droite", "gauche"):
    a = cq.Assembly(name=f"eclairage_{cote}")
    for i, x in enumerate(X_CLIPS):
        x = x if cote == "droite" else 900 - x - k.LONGUEUR
        a.add(pose(c.translate((x, 0, 0)), cote), name=f"clip_LED_{cote}_{i + 1}", color=cq.Color(1.0, 0.45, 0.0))
    dx = 0 if cote == "droite" else 900 - 2 * X0 - L
    a.add(pose(gaine.translate((dx, 0, 0)), cote), name=f"bande_LED_{cote}_gaine", color=cq.Color(0.95, 0.95, 0.9))
    a.add(pose(puces.translate(cq.Vector(dx, 0, 0)), cote), name=f"bande_LED_{cote}_puces", color=cq.Color(1.0, 0.85, 0.1))
    asm.add(a, name=f"eclairage_{cote}")
asm.export(os.path.join(sys.argv[1], "eclairage_machine.step"))
bb = asm.toCompound().BoundingBox()
print("x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f" % (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax))
