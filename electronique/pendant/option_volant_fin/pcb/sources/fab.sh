#!/bin/bash
# Fichiers de fabrication JLCPCB (PCB + assemblage) : Gerber + perçages (zip), BOM, CPL (positions).
# Usage : ./fab.sh DOSSIER_KICAD DOSSIER_SORTIE
set -e
K=$(cd $1; pwd); O=$2; mkdir -p $O/gerber; O=$(cd $O; pwd)
cd $K
kicad-cli pcb export gerbers --layers F.Cu,B.Cu,F.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts --subtract-soldermask -o $O/gerber/ pendant_pcb.kicad_pcb >/dev/null
kicad-cli pcb export drill --format excellon --excellon-separate-th -o $O/gerber/ pendant_pcb.kicad_pcb >/dev/null
(cd $O/gerber && rm -f ../gerber_jlcpcb.zip && zip -q ../gerber_jlcpcb.zip *) && rm -rf $O/gerber
kicad-cli pcb export pos --format csv --units mm --side both -o $K/pos.csv pendant_pcb.kicad_pcb >/dev/null
python3 - $K/pos.csv $O/cpl_jlcpcb.csv <<'PY'
import csv, sys
rows = list(csv.DictReader(open(sys.argv[1])))
with open(sys.argv[2], "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
    for r in rows:
        if r["Ref"].startswith("H"): continue
        w.writerow([r["Ref"], r["PosX"] + "mm", r["PosY"] + "mm", "Top" if r["Side"] == "top" else "Bottom", r["Rot"]])
print("cpl", len(rows))
PY
cp $K/bom_jlcpcb.csv $O/
