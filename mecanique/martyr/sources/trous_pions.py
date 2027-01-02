"""G-code des trous de pions et des origines du plateau martyr. Usage : python3 trous_pions.py DOSSIER
Repere des programmes : G59 = centre du trou M6 avant gauche du martyr (X -225, Y -395 dans Fusion), Z0 = dessus du martyr."""
import os, sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
FRAISE, PROF, PAS, S, F_TOUR, F_Z = 6.0, 20.0, 1.0, 18000, 300, 150
ORIG = (-225, -395)
XS, YS = (-180, -90, 0, 90, 180), (-345, -245, -45, 55)      # repere Fusion
STATIONS = {"A": ("G55", 2, -180, -345, "avant gauche"), "B": ("G56", 3, 0, -345, "avant milieu"),
            "C": ("G57", 4, -180, -45, "arriere gauche"), "D": ("G58", 5, 0, -45, "arriere milieu")}
PION = 8.0
AVERT = ["!!! NON ESSAYE SUR LA MACHINE : premier passage a vide, broche coupee, fraise 20 mm au-dessus !!!"]


def alesage(x, y, d, prof):
    """Helice en avalant, pas de PAS mm par tour, un tour a plat au fond."""
    r = (d - FRAISE) / 2
    g = [f"G0 X{x + r:.3f} Y{y:.3f}", "G0 Z1", f"G1 Z0 F{F_Z}"]
    z = 0.0
    while z > -prof + 1e-9:
        z = max(z - PAS, -prof)
        g.append(f"G3 X{x + r:.3f} Y{y:.3f} Z{z:.3f} I{-r:.3f} J0 F{F_TOUR}")
    g += [f"G3 X{x + r:.3f} Y{y:.3f} I{-r:.3f} J0", f"G1 X{x:.3f} Y{y:.3f}", "G0 Z15"]
    return g


def ecrire(nom, com, corps):
    L = [f"({c})" for c in AVERT + com] + ["G21 G90 G17 G94"] + corps + ["M30"]
    assert all(l.isascii() and len(l) < 110 for l in L), nom
    open(os.path.join(OUT, nom), "w").write("\n".join(L) + "\n")


outil = "Fraise plate D6, 2 dents, longueur utile 20 mm ou plus, sortie de 32 mm ou plus"
g = ["G54", "G0 Z15", f"M3 S{S}", "G4 P5"]
for i, d in enumerate((7.9, 8.0, 8.1, 8.2)):
    g += [f"(trou {i + 1} : D{d})"] + alesage(15 + 20 * i, 15, d, 12)
ecrire("1_essai_diametre.nc", ["Essai du diametre des pions dans une chute de MDF de 18, 90 x 30 mm ou plus", outil,
       "G54 : X0 Y0 = coin avant gauche de la chute, Z0 = dessus", "De gauche a droite : 7.9 - 8.0 - 8.1 - 8.2"], g + ["M5", "G0 X0 Y0"])

for d in (7.9, 8.0, 8.1, 8.2):
    g = ["G59", "G0 Z15", f"M3 S{S}", "G4 P5"]
    for j, y in enumerate(YS):
        for x in XS[:: 1 if j % 2 == 0 else -1]:
            g += alesage(x - ORIG[0], y - ORIG[1], d, PROF)
    g += ["M5"]
    for n, (wcs, p, x, y, lieu) in STATIONS.items():
        g += [f"(station {n}, {lieu} : {wcs} = coin de la piece, a {PION / 2:g} mm du centre du trou)",
              f"G0 X{x - ORIG[0]} Y{y - ORIG[1]}", "G4 P0.1", f"G10 L20 P{p} X{-PION / 2:g} Y{-PION / 2:g}"]
    ecrire(f"2_trous_pions_D{d}.nc", [f"20 trous de pions D{d}, profondeur {PROF:g}, puis enregistre les stations G55 a G58", outil,
           "AVANT : origine machine faite, martyr visse et surface, aucune bride ni pion sur le plateau",
           "G59 deja regle : X0 Y0 = centre du trou M6 avant gauche, Z0 = dessus du martyr"], g + ["G0 X0 Y0", "G54"])

for n, (wcs, p, x, y, lieu) in STATIONS.items():
    ecrire(f"3_origine_{n}.nc", [f"Met X0 Y0 de G54 au coin de la piece, station {n}, {lieu}",
           "AVANT : origine machine faite. La fraise monte en haut puis va au-dessus du coin", "Z reste a regler sur la piece, comme d'habitude"],
           ["M5", "G53 G0 Z-5", wcs, "G0 X0 Y0", "G4 P0.1", "G10 L20 P1 X0 Y0", "G54"])
