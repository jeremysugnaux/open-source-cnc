# Empreintes locales (pendant.pretty) :
#  - ESP32-S3-WROOM-1 de la bibliothèque KiCad SANS sa grande zone d'exclusion d'antenne (48 × 21 mm hors du module,
#    prévue pour une antenne en bord de carte ; ici le WiFi ne sert pas). Une petite zone sans cuivre sous l'antenne
#    est ajoutée après le routage (finish_pcb.py).
import sys, os, re
OUT = sys.argv[1]
os.makedirs(os.path.join(OUT, "pendant.pretty"), exist_ok=True)
src = open("/usr/share/kicad/footprints/RF_Module.pretty/ESP32-S3-WROOM-1.kicad_mod").read()
i = src.index("  (zone ")
depth = 0; j = i
while True:
    c = src[j]
    if c == "(": depth += 1
    elif c == ")":
        depth -= 1
        if depth == 0: break
    j += 1
dst = src[:i] + src[j + 1:]
# trous de 0,2 mm du plot de masse (hors capacités standard JLCPCB) : supprimés, le plot central reste soudé
dst = "\n".join(l for l in dst.split("\n") if not ("thru_hole" in l and "(drill 0.2)" in l))
# contour d'encombrement réduit au module lui-même (celui de la bibliothèque englobe la zone d'antenne de 48 mm)
dst = re.sub(r'  \(fp_(line|rect|poly)[^\n]*\n[^\n]*\(layer "F\.CrtYd"\)[^\n]*\n', '', dst)
lines = dst.split("\n")
cy = ['  (fp_line (start %s) (end %s) (stroke (width 0.05) (type solid)) (layer "F.CrtYd"))' % (a, b) for a, b in
      [("-9.75 -13", "9.75 -13"), ("9.75 -13", "9.75 13.5"), ("9.75 13.5", "-9.75 13.5"), ("-9.75 13.5", "-9.75 -13")]]
k = max(i for i, l in enumerate(lines) if l.strip() == ")")
lines = lines[:k] + cy + lines[k:]
dst = "\n".join(lines)
dst = dst.replace('(footprint "ESP32-S3-WROOM-1"', '(footprint "ESP32-S3-WROOM-1_sans_zone"', 1)
open(os.path.join(OUT, "pendant.pretty", "ESP32-S3-WROOM-1_sans_zone.kicad_mod"), "w").write(dst)
print("fp ok")
