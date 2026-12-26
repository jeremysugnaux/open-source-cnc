#!/bin/bash
# Fichiers de fabrication JLCPCB (PCB + assemblage) : Gerber + perçages (zip), BOM, CPL (positions).
# Usage : ./fab.sh DOSSIER_KICAD DOSSIER_SORTIE
set -e
K=$(cd $1; pwd); O=$2; mkdir -p $O/gerber; O=$(cd $O; pwd)
cd $K
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask -o $O/gerber/ pendant_pcb.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o $O/gerber/ pendant_pcb.kicad_pcb >/dev/null
(cd $O/gerber && rm -f ../gerber_jlcpcb_v3.zip && zip -q ../gerber_jlcpcb_v3.zip *) && rm -rf $O/gerber
# CPL : CMS = position KiCad ; traversants = CENTRE des pastilles (JLCPCB n'utilise pas l'origine KiCad = broche 1)
# et rotation propre à la bibliothèque JLCPCB (relevée sur leur aperçu 3D, 26 déc. 2026). Fichier : cpl_jlcpcb_v2.csv.
/usr/bin/python3 - $K/pendant_pcb.kicad_pcb $O/cpl_jlcpcb_v2.csv <<'PY' 2>&1 | grep -v leak
import csv, sys, pcbnew
b = pcbnew.LoadBoard(sys.argv[1])
CENTRE_ORIGINE = ("SW1",)   # sélecteur : origine KiCad = axe (ses pastilles ne sont plus symétriques)
ROT_JLC = {"J1": 180, "J2": 0, "J4": 90, "J5": 90, "SW1": 0, "SW2": 0, "SW3": 0, "SW4": 0}
lignes = []
for f in b.GetFootprints():
    ref = f.GetReference()
    if ref.startswith("H"): continue
    if ref in ROT_JLC and ref not in CENTRE_ORIGINE:
        xs = [p.GetPosition().x for p in f.Pads()]; ys = [p.GetPosition().y for p in f.Pads()]
        x, y = pcbnew.ToMM((min(xs) + max(xs)) / 2), pcbnew.ToMM((min(ys) + max(ys)) / 2); r = ROT_JLC[ref]
    else:
        x, y = pcbnew.ToMM(f.GetPosition().x), pcbnew.ToMM(f.GetPosition().y); r = ROT_JLC.get(ref, f.GetOrientationDegrees() % 360)
    lignes.append((ref, x, -y, "Top" if f.GetLayer() == pcbnew.F_Cu else "Bottom", r))
ordre = lambda l: (l[0].rstrip("0123456789"), int(l[0][len(l[0].rstrip("0123456789")):]))
with open(sys.argv[2], "w", newline="") as fo:
    w = csv.writer(fo); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for ref, x, y, c, r in sorted(lignes, key=ordre):
        w.writerow([ref, "%.6fmm" % x, "%.6fmm" % y, c, "%.6f" % r])
print("cpl", len(lignes))
PY
cp $K/bom_jlcpcb.csv $O/
