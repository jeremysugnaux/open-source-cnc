"""Génère les 2 schémas de l'option lubrification (SVG).
Usage : python3 schemas.py <dossier_sortie>
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', 'electronique', 'sources'))
from svglib import S

OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
OPT = "#1565c0"   # couleur de l'option
EXI = "#888"      # existant / déjà proposé
D = "7,5"         # pointillés

# ---------------------------------------------------------------- schéma électrique
s = S(1200, 760)
s.text(600, 34, "Option lubrification : pilotage depuis l'armoire (hors total, pointillés)", 20, "middle", bold=True)
s.text(600, 58, "Schéma de principe, à reporter dans QElectroTech si l'option est retenue. 230 V : contrôle par un électricien.", 12, "middle", italic=True)

# PiBot
s.rect(40, 100, 250, 420, fill="#f4f4f4", stroke="#333", sw=2)
s.text(165, 128, "A1 PiBot V5.88 Ultra", 15, "middle", bold=True)
s.text(165, 146, "(FluidNC)", 12, "middle")
pins = [(190, "Vmot-Main +24 V", "#c62828"),
        (290, "io.4-MOS-GND  GPIO.4", "#333"),
        (390, "io.5-MOS-GND  GPIO.5", "#333"),
        (470, "GPIO.10 (M64/M65 P0)", "#333")]
for y, t, c in pins:
    s.text(280, y + 4, t, 12, "end", fill=c)
    s.dot(290, y, c)
s.lines(55, 222, ["coolant:", "  mist_pin: gpio.4   (M7)", "  flood_pin: gpio.5  (M8)", "user_outputs:", "  digital0_pin: gpio.10"], 11, lh=13, fill="#555")

# +24 V bus
s.pl([(290, 190), (1000, 190)], "#c62828", 2)
s.text(1005, 194, "+24 V (HDR-60-24 via PiBot)", 11, fill="#c62828")

def coil(x, y, label, sub, color, dash):
    s.rect(x - 22, y - 18, 44, 36, fill="#fff", stroke=color, sw=2, rx=2, dash=dash)
    s.pl([(x - 22, y + 18), (x + 22, y - 18)], color, 1.2, dash)
    s.text(x + 32, y - 2, label, 13, bold=True, fill=color)
    s.lines(x + 32, y + 14, sub, 11, fill=color)

# Ligne M7 (aspiration, déjà proposée PR #36)
x1 = 360
s.pl([(x1, 190), (x1, 250)], EXI, 2, D); coil(x1, 268, "KA3 Finder 22.32 (aspiration)", ["déjà proposé (achats/aspiration.md)", "contact → prise T13 aspirateur"], EXI, D)
s.pl([(x1, 286), (x1, 290), (290, 290)], EXI, 2, D)
s.text(300, 282, "M7", 12, bold=True, fill=EXI)

# Ligne M8 variante A : électrovanne
x2 = 620
s.pl([(x2, 190), (x2, 302)], OPT, 2, D)
coil(x2, 320, "Y1 électrovanne air 2/2 NF 24 V DC", ["2V025-08 1/4\" (variante compresseur)", "≈ 3–5 W ≈ 0,2 A < 0,5 A MOSFET"], OPT, D)
s.pl([(x2, 338), (x2, 390), (290, 390)], OPT, 2, D)
s.text(300, 382, "M8", 12, bold=True, fill=OPT)
# variante B : relais pour pompe 230 V
x3 = 1000
s.pl([(x3, 190), (x3, 302)], OPT, 2, D)
s.dot(x3, 190, OPT)
s.pl([(x2, 390), (x3, 390), (x3, 338)], OPT, 2, D)
s.dot(x2, 390, OPT)
s.rect(x3 - 22, 302, 44, 36, fill="#fff", stroke=OPT, sw=2, rx=2, dash=D)
s.pl([(x3 - 22, 338), (x3 + 22, 302)], OPT, 1.2, D)
s.text(x3 + 30, 316, "ou KA4", 12, fill=OPT, bold=True)
s.lines(x3 + 30, 332, ["relais 24 V", "Finder 38.51"], 11, fill=OPT)
s.text(x3 - 30, 410, "variante B : pompe à air 230 V du kit cncfraises", 11, "end", fill=OPT)
s.text(x3 - 30, 424, "(une seule des deux variantes est câblée)", 11, "end", fill=OPT, italic=True)

# Ligne graissage option user output
s.pl([(290, 470), (520, 470)], OPT, 1.5, "3,4")
s.text(530, 466, "Option non nécessaire : M64 P0 → relais → pompe de graissage", 11, fill=OPT)
s.text(530, 480, "(si on préfère un graissage commandé par G-code ou macro)", 11, fill=OPT, italic=True)

# 230 V après K1
s.rect(40, 560, 1120, 170, fill="#fffdf5", stroke="#b58900", sw=1.5, dash="4,4")
s.text(60, 584, "230 V après K1 (X1 : L2 / N2 / PE, comme la pompe de la broche à eau)", 13, bold=True, fill="#8a6d00")
ys = 640
s.pl([(80, 610), (80, ys + 50)], "#8d6e63", 2); s.text(86, 622, "L2", 11)
s.pl([(120, 610), (120, ys + 70)], "#1e88e5", 2); s.text(126, 622, "N2", 11)
# F3 + pompe graissage
s.pl([(80, 640), (240, 640)], OPT, 2, D)
s.rect(240, 628, 60, 24, fill="#fff", stroke=OPT, sw=2, rx=2, dash=D); s.text(270, 645, "F3 1 A", 11, "middle", fill=OPT)
s.pl([(300, 640), (400, 640)], OPT, 2, D)
s.circle(425, 650, 25, stroke=OPT, dash=D); s.text(425, 655, "M2", 13, "middle", bold=True, fill=OPT)
s.pl([(425, 675), (425, ys + 70), (120, ys + 70)], OPT, 2, D)
s.dot(120, ys + 70, "#1e88e5")
s.lines(460, 640, ["M2 pompe de graissage électrique, minuterie intégrée", "(ou manuelle : rien à câbler). Tourne seulement quand K1 est fermé."], 11, fill=OPT)
# KA4 contact → pompe air
s.pl([(80, ys + 50), (760, ys + 50)], OPT, 2, D)
s.text(770, ys + 46, "KA4 11-14 → pompe à air microlub (variante B), F4 1 A", 11, fill=OPT)
s.text(770, ys + 60, "ou prise T13 commutée par KA3 pour l'aspirateur (déjà proposé)", 11, fill=EXI)

# légende
s.pl([(870, 110), (920, 110)], OPT, 2, D); s.text(930, 114, "option lubrification (hors total)", 11, fill=OPT)
s.pl([(870, 132), (920, 132)], EXI, 2, D); s.text(930, 136, "option aspiration déjà proposée", 11, fill=EXI)
s.pl([(870, 154), (920, 154)], "#c62828", 2); s.text(930, 158, "existant", 11, fill="#c62828")
s.save(os.path.join(OUT, "schema_option_lubrification.svg"))

# ---------------------------------------------------------------- plan de graissage
p = S(1200, 660)
p.text(600, 34, "Graissage centralisé : arborescence des tuyaux", 20, "middle", bold=True)
p.text(600, 58, "16 points : 4 patins Y + 2 écrous Y (portique), 4 patins X + écrou X + 4 patins Z + écrou Z (chariot)", 12, "middle", italic=True)
def box(x, y, w, h, t, fill="#fff", st=OPT, bold=False, c="#222"):
    p.rect(x, y, w, h, fill=fill, stroke=st, sw=1.6, rx=4)
    for k, l in enumerate(t):
        p.text(x + w / 2, y + h / 2 + 4 - 7 * (len(t) - 1) + 14 * k, l, 11, "middle", bold=bold, fill=c)
# zones
p.rect(20, 90, 230, 500, fill="#f5f5f5", stroke="#bbb", sw=1, dash="4,4"); p.text(135, 110, "Base (fixe)", 13, "middle", bold=True, fill="#666")
p.rect(270, 90, 430, 500, fill="#eceff1", stroke="#90a4ae", sw=1, dash="4,4"); p.text(485, 110, "Portique (bouge en Y)", 13, "middle", bold=True, fill="#455a64")
p.rect(720, 90, 460, 500, fill="#fff8e1", stroke="#ffb74d", sw=1, dash="4,4"); p.text(950, 110, "Chariot X + plaque Z", 13, "middle", bold=True, fill="#e65100")
box(40, 300, 190, 70, ["Pompe", "manuelle Y-8 500 cm³", "ou électrique minuterie"], fill="#e3f2fd", bold=False)
p.pl([(230, 335), (300, 335)], OPT, 3)
p.text(265, 395, "tube Ø 4", 11, "middle", fill=OPT); p.text(265, 409, "chaîne Y", 11, "middle", fill=OPT)
box(300, 305, 80, 60, ["D1", "7 voies"], fill=OPT, st=OPT, bold=True, c="#fff")
ys = [150, 205, 260, 315, 420, 475]
lab = [["patin Y gauche avant", "M4"], ["patin Y gauche arrière", "M4"], ["patin Y droit avant", "M4"], ["patin Y droit arrière", "M4"], ["écrou vis Y gauche", "M6"], ["écrou vis Y droite", "M6"]]
for y, l in zip(ys, lab):
    p.pl([(380, 335), (430, 335), (430, y + 18), (480, y + 18)], OPT, 1.3)
    box(480, y, 200, 36, [l[0] + "  (" + l[1] + ")"], st="#e65100" if "écrou" in l[0] else OPT)
p.pl([(380, 350), (410, 350), (410, 545), (740, 545), (740, 335), (760, 335)], OPT, 2.4)
p.text(575, 538, "sortie libre → tube Ø 4 dans la chaîne X", 11, "middle", fill=OPT)
box(760, 305, 80, 60, ["D2", "10 voies"], fill=OPT, st=OPT, bold=True, c="#fff")
ys2 = [130, 175, 220, 265, 310, 355, 400, 445, 490, 535]
lab2 = ["patin X 1 (M4)", "patin X 2 (M4)", "patin X 3 (M4)", "patin X 4 (M4)", "écrou vis X (M6)", "patin Z 1 (M3)", "patin Z 2 (M3)", "patin Z 3 (M3)", "patin Z 4 (M3)", "écrou vis Z (M6)"]
for y, l in zip(ys2, lab2):
    p.pl([(840, 335), (880, 335), (880, y + 16), (920, y + 16)], OPT, 1.3)
    box(920, y, 240, 32, [l + ("  boucle PU souple" if "Z" in l else "")], st="#e65100" if "écrou" in l else OPT)
p.lines(20, 612, ["Filetages entre parenthèses = valeurs habituelles (HGW15 M4, MGN15 M3, écrou SFU1605 M6) : à vérifier sur les pièces JLCMC à réception.",
                  "D1, D2 : distributeurs à résistance réglables (huile). Tube PA Ø 4 sur les parties fixes, PU 4 × 2,5 souple dans les chaînes et sur Z."], 11, fill="#444")
p.save(os.path.join(OUT, "plan_graissage.svg"))
print("ok")
