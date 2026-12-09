import json, sys
f = sys.argv[1]; d = json.load(open(f))
ns = d["net_settings"]
base = dict(ns["classes"][0])
alim = dict(base); alim.update(name="Alim", track_width=0.6, clearance=0.3, via_diameter=1.0, via_drill=0.5)
ns["classes"] = [c for c in ns["classes"] if c["name"] != "Alim"] + [alim]
ns["netclass_patterns"] = [{"netclass": "Alim", "pattern": n} for n in ["GND", "+5V", "+3V3", "VIN", "VIN_P"]]
d["meta"]["filename"] = "pendant_pcb.kicad_pro"
json.dump(d, open(f, "w"), indent=2)
