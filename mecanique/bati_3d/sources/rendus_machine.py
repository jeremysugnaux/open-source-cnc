#!/usr/bin/env python3
"""Rendus de la machine complète (lit /tmp/machine_mesh/meta.json écrit par machine_3d.py).
Usage : xvfb-run python3 rendus_machine.py <dossier de sortie>"""
import sys, os, json
import pyvista as pv

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
meta = json.load(open("/tmp/machine_mesh/meta.json"))
pv.global_theme.background = "white"
CEN = (300, 350, 180)


def shot(name, cam, title, hide=(), opac=None, zoom=1.0):
    pl = pv.Plotter(off_screen=True, window_size=(1800, 1300))
    for n, p, c, g in meta:
        if any(h in n for h in hide) or n.startswith("ecrou_M") or n.startswith("ecrou_M5") or n.startswith("ecrou_M4"):
            continue
        op = 1.0
        if opac and any(k in n for k in opac):
            op = 0.25
        pl.add_mesh(pv.read(p), color=c, opacity=op, specular=0.25)
    pl.enable_anti_aliasing("ssaa")
    pl.camera_position = cam
    pl.camera.zoom(zoom)
    pl.add_text(title, font_size=12, color="black")
    pl.screenshot(os.path.join(OUT, name))
    pl.close()


shot("machine_iso_avant.png", [(-1500, -1000, 1300), CEN, (0, 0, 1)], "Machine complète – vue avant droite (moteurs Y à l'avant, sur MP-001/002)")
shot("machine_iso_arriere.png", [(2100, 1500, 1200), CEN, (0, 0, 1)], "Vue arrière gauche (paliers libres FF12, capteurs Y dans MP-003)")
shot("machine_chariot_zoom.png", [(-450, 1150, 650), (200, 380, 300), (0, 0, 1)], "Chariot X + axe Z (capteur Z dans MP-017, broche approx.)",
     zoom=1.4)
shot("machine_cote_droit.png", [(300, -1700, 300), (300, 350, 200), (0, 0, 1)], "Côté droit : moteur X sur MP-006, capteur X, vis Y")
print("ok")
