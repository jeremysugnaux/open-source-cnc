#!/usr/bin/env python3
"""Rendus machine + câbles. Lit les maillages de machine_3d.py (/tmp/machine_mesh) et de cables_3d.py
(variable CNC_CABLES_MESH lors de sa génération). Usage : xvfb-run python3 rendus_cables.py <sortie> <maillage machine> <maillage câbles>"""
import sys, os, json
import pyvista as pv

OUT, MM, CM = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
mach = json.load(open(os.path.join(MM, "meta.json")))
cab = json.load(open(os.path.join(CM, "meta.json")))
pv.global_theme.background = "white"


def shot(name, cam, title, zoom=1.0, ghost=()):
    pl = pv.Plotter(off_screen=True, window_size=(1800, 1300))
    for n, p, c, g in mach:
        if n.startswith(("ecrou_M", "rondelle", "vis_M")):
            continue
        op = 0.3 if any(k in n for k in ghost) else 1.0
        pl.add_mesh(pv.read(os.path.join(MM, os.path.basename(p))), color=c, opacity=op, specular=0.2)
    for n, p, c in cab:
        pl.add_mesh(pv.read(p), color=c, specular=0.3)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = cam
    pl.camera.zoom(zoom)
    pl.add_text(title, font_size=12, color="black")
    pl.screenshot(os.path.join(OUT, name))
    pl.close()


shot("cables_iso_avant.png", [(-1500, -1300, 1100), (350, 250, 150), (0, 0, 1)],
     "Câbles et chaînes – vert signaux 609288, rouge 36 V 600775, orange broche, jaune terre (couleurs de repérage)")
shot("cables_portique.png", [(900, -900, 900), (470, 150, 300), (0, 0, 1)], "Chaîne X sur la poutre haute, entrée de la chaîne Y sous MP-013", zoom=1.3)
shot("cables_sortie.png", [(-700, -900, 400), (-60, -60, 20), (0, 0, 1)], "Descente unique vers l'armoire (coin avant droit)", zoom=1.4)
print("ok")
