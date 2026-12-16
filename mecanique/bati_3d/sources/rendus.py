#!/usr/bin/env python3
"""Rendus PNG du modèle (pyvista, hors écran). Usage : xvfb-run python3 rendus.py <dossier de sortie>"""
import sys, os, json
import pyvista as pv

OUT = sys.argv[1]
meta = json.load(open("/tmp/bati_mesh/meta.json"))
pv.global_theme.background = "white"


def scene(opac_alu=1.0, hide=(), only_side=None, nut_scale=False):
    pl = pv.Plotter(off_screen=True, window_size=(1800, 1200))
    for n, p, c in meta:
        if any(h in n for h in hide):
            continue
        m = pv.read(p)
        is_nut = n.startswith("ecrou_")
        op = 1.0
        if not is_nut and ("profile" in n or "traverse" in n or "poutre" in n):
            op = opac_alu
        pl.add_mesh(m, color=c, opacity=op, smooth_shading=False, show_edges=False,
                    specular=0.2)
    pl.enable_anti_aliasing("ssaa")
    return pl


def legend(pl):
    items = [("M4 rail Y (15/côté)", (1.0, 0.85, 0.0)), ("M5 manuel : TPDD + équerres traverses", (1.0, 0.5, 0.0)),
             ("M5 fixation sur plateau (3/côté)", (0.9, 0.05, 0.05)), ("M5 martyr (3/côté)", (0.1, 0.7, 0.2)),
             ("M5 capteur Y (2/côté)", (0.85, 0.1, 0.85)), ("M5 réserve chaîne/carter (6/côté)", (0.0, 0.8, 0.9))]
    pl.add_legend(items, bcolor="white", size=(0.32, 0.22), loc="upper left", face="rectangle")


# 1. vue d'ensemble
pl = scene()
pl.camera_position = [(-1300, -1100, 1100), (450, 350, 60), (0, 0, 1)]
pl.add_text("Bâti + axe Y + portique (contexte) – avant = MP-001 en bas à gauche", font_size=12, color="black")
pl.screenshot(os.path.join(OUT, "vue_ensemble.png")); pl.close()

# 2. profilés transparents : tous les écrous visibles
pl = scene(opac_alu=0.12, hide=("MP-004", "MP-005", "MP006", "MP007", "MP008", "MP013", "patin", "poutre", "vis_a_billes"))
pl.camera_position = [(-900, -900, 900), (450, 350, -20), (0, 0, 1)]
legend(pl)
pl.add_text("Profilés transparents : écrous en T à glisser", font_size=12, color="black", position="upper_right")
pl.screenshot(os.path.join(OUT, "vue_ecrous_transparent.png")); pl.close()

# 3. bout avant droit (côté ouvert), sans MP-001 : on voit les rainures et les écrous
pl = scene(hide=("MP-001", "MP-002", "MP-004", "MP-005", "MP006", "MP007", "MP008", "MP013", "patin", "poutre", "vis_a_billes", "equerre_TPDC", "traverse"))
pl.camera_position = [(-260, -230, 170), (60, 40, 10), (0, 0, 1)]
legend(pl)
pl.add_text("Bout AVANT du côté droit (ouvert) : par où on glisse les écrous", font_size=12, color="black", position="upper_right")
pl.screenshot(os.path.join(OUT, "vue_bout_avant_droit.png")); pl.close()

# 4. côté droit vu de l'extérieur, profilés transparents
pl = scene(opac_alu=0.15, hide=("MP-004", "MP-005", "MP006", "MP007", "MP008", "MP013", "patin", "poutre", "vis_a_billes", "_G", "MP-002", "MP-003_AR_gauche"))
pl.camera_position = [(450, -1500, 250), (450, 40, 10), (0, 0, 1)]
pl.camera.zoom(1.05)
legend(pl)
pl.add_text("Côté droit vu de l'extérieur (avant à gauche)", font_size=12, color="black", position="upper_right")
pl.screenshot(os.path.join(OUT, "vue_cote_droit_ext.png")); pl.close()
print("ok")
