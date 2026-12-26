# Nomenclature au format JLCPCB (Comment, Designator, Footprint, LCSC Part #) : une ligne par référence LCSC
import csv, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import PARTS
from collections import OrderedDict
NOM = {"C84256": "LED rouge 0805", "C18186459": "KH-12X12X12H-TJ", "C157925": "S4B-XH-A", "C318884": "TS-1187A",
       "C23186": "5.1k", "C14663": "100nF", "C8598": "B5819W"}
DESC = {"C84256": "LED rouge 0805 (X Y Z A .01 .1 1)", "C18186459": "Poussoir 12 × 12 × 12 mm traversant (AXE, PAS, ZÉRO, PAUSE)",
        "C157925": "JST XH 4 broches coudée (câble armoire, volant)", "C318884": "Petit poussoir CMS (BOOT, RESET)",
        "C23186": "Résistance 5,1 kΩ (réglage 5 V, CC USB)", "C14663": "Condensateur 100 nF", "C8598": "Schottky 1 A 40 V",
        "C23179": "Résistance 470 Ω (LED)", "C22962": "Résistance série 220 Ω (UART)", "C23162": "Pull-up 4,7 kΩ (volant)",
        "C45783": "Condensateur 22 µF 25 V", "C15850": "Condensateur 10 µF 25 V"}
g = OrderedDict()
for ref, lib, val, fp, nets, pos, lcsc, desc in PARTS:
    if ref.startswith("H"): continue
    k = (lcsc or val, fp)
    if k not in g: g[k] = [NOM.get(lcsc, val), [], DESC.get(lcsc, desc), lcsc]
    g[k][1].append(ref)
with open(os.path.join(sys.argv[1], "bom_jlcpcb.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #", "Quantité", "Description"])
    for (key, fp), (com, refs, desc, lcsc) in g.items():
        w.writerow([com, ",".join(refs), fp.split(":")[1], lcsc, len(refs), desc])
print("bom ok", len(g))
