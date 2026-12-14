# Nomenclature (format JLCPCB : Comment, Designator, Footprint, LCSC) + version lisible
import csv, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import PARTS
from collections import OrderedDict
g = OrderedDict()
for ref, lib, val, fp, nets, pos, lcsc, desc in PARTS:
    if ref.startswith("H"): continue
    k = (val, fp, lcsc)
    if k not in g: g[k] = ([], desc)
    g[k][0].append(ref)
with open(os.path.join(sys.argv[1], "bom_jlcpcb.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Quantité", "Description"])
    for (val, fp, lcsc), (refs, desc) in g.items():
        w.writerow([val, ",".join(refs), fp.split(":")[1], lcsc, len(refs), desc])
print("bom ok", len(g))
