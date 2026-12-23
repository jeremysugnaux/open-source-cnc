#!/usr/bin/env python3
"""Longueur des câbles armoire -> machine, armoire sous la table, sur le côté.

Positions des moteurs, capteurs, MP-013 et MP-017 : relevées dans CNC_machine_complete.step
(mecanique/bati_3d, PR #47). Armoire : presse-étoupes de percage.py et implantation rév. G.
Trajets comptés à angles droits (majorant). Usage : python3 longueurs_cables.py
"""
# Repère machine (mm) : X droite, Y arrière, Z haut, origine au centre du bâti, Z = 0 = dessus de la table.
MOTEUR_YG, MOTEUR_YD = (-395, -545, 130), (395, -545, 130)
MOTEUR_X, MOTEUR_Z = (465, 0, 265), (20, -70, 555)
CAPTEUR_YG, CAPTEUR_YD = (-337, 479, 150), (337, 479, 150)
CAPTEUR_X, CAPTEUR_Z = (379, -38, 294), (-77, -102, 488)
BROCHE, TERRE_Z = (-10, -150, 480), (0, -60, 300)
CHAINE_Y_FIXE, MP013 = (450, -480, 40), (500, 74, 289)
CHAINE_X_FIXE, MP017 = (330, 30, 320), (60, -40, 470)

# Hypothèses (non mesurées)
CHAINE_Y, CHAINE_X = 1100, 1000   # longueur développée : le câble la suit, quelle que soit la position des axes
DEMI_TABLE_X, DEMI_TABLE_Y = 600, 600   # le câble passe par-dessus le bord de la table
COFFRET_HAUT, COFFRET_BAS, BOUCLE = -60, -760, 70
MOU, MARGE = 500, 1.05            # 300 mm dans l'armoire + 200 mm côté machine, puis 5 %
ORIGINE_CAPTEUR = 2000            # câble d'origine des capteurs (jéjé, 23 déc.)

# Presse-étoupes : x depuis la gauche du coffret, y depuis le fond
PE = {"36X": (110, 40), "36Y1": (140, 40), "36Y2": (170, 40), "36Z": (200, 40), "SX": (270, 40), "SY1": (300, 40),
      "SY2": (330, 40), "SZ": (360, 40), "W2": (45, 40), "W5": (170, 92), "BX": (270, 92), "BY1": (300, 92),
      "BY2": (330, 92), "BZ": (360, 92), "PE": (45, 92)}


def chemin(*pts):
    return sum(abs(p - q) for a, b in zip(pts, pts[1:]) for p, q in zip(a, b))


def dedans(k):
    """Du presse-étoupe à la borne (cotes de la plaque, implantation rév. G)."""
    x, y = PE[k]
    base = 43 + y
    if k[0] in "SB":                       # GT3 -> GV -> gauche de la PiBot
        return base + abs(x - 172) + (632 - 335) + 160
    if k.startswith("36"):                 # bornier X2
        return base + abs(x - 350) + 172
    return base + {"W2": 471, "W5": 742, "PE": 132}[k]


def dehors(cote, yc, k, cible):
    """Du presse-étoupe à la cible, par le flanc du coffret le plus court et le bord de la table."""
    s = 1 if cote == "droite" else -1
    x, y = s * (350 + PE[k][1]), yc + s * (PE[k][0] - 222)
    bord = s * (DEMI_TABLE_X + 20)
    fin = [cible]
    y_table = cible[1]
    if s * cible[0] < 0:                   # cible de l'autre côté : longer l'avant ou l'arrière
        y_table = -DEMI_TABLE_Y if cible[1] < 0 else DEMI_TABLE_Y
        fin = [(cible[0], y_table, 10), cible]
    return min(chemin((x, y, COFFRET_BAS), (x, y, COFFRET_BAS - BOUCLE), (x, f, COFFRET_BAS - BOUCLE), (x, f, COFFRET_HAUT),
                      (bord, f, COFFRET_HAUT), (bord, f, 10), (bord, y_table, 10), *fin) for f in (yc - 290, yc + 290))


def longueurs(cote, yc):
    def direct(k, cible):
        return dedans(k) + dehors(cote, yc, k, cible)

    def portique(k, *suite):
        return direct(k, CHAINE_Y_FIXE) + CHAINE_Y + chemin(MP013, *suite)

    def chariot(k, *suite):
        return portique(k, CHAINE_X_FIXE) + CHAINE_X + chemin(MP017, *suite)

    brut = {
        "Signaux moteur Y gauche": direct("SY1", MOTEUR_YG), "Signaux moteur Y droite": direct("SY2", MOTEUR_YD),
        "Signaux moteur X": portique("SX", MOTEUR_X), "Signaux moteur Z": chariot("SZ", MOTEUR_Z),
        "36 V moteur Y gauche": direct("36Y1", MOTEUR_YG), "36 V moteur Y droite": direct("36Y2", MOTEUR_YD),
        "36 V moteur X": portique("36X", MOTEUR_X), "36 V moteur Z": chariot("36Z", MOTEUR_Z),
        "Capteur Y gauche": direct("BY1", CAPTEUR_YG), "Capteur Y droite": direct("BY2", CAPTEUR_YD),
        "Capteur X": portique("BX", CAPTEUR_X), "Capteur Z": chariot("BZ", CAPTEUR_Z),
        "Broche": chariot("W2", BROCHE) + 300,        # boucle pour la course Z
        "Terre jusqu'au chariot Z": chariot("PE", TERRE_Z),
        "Pupitre (coin avant de la table)": dedans("W5") + dehors(cote, yc, "W5", ((1 if cote == "droite" else -1) * 620, -600, 10)) + 300,
    }
    r = {n: (v * MARGE + MOU) / 1000 for n, v in brut.items()}
    # Capteurs Y : rallonge = trajet - câble d'origine + 30 cm de recouvrement. X et Z : 609288 presque d'une traite.
    rallonges = sum(max(0, r["Capteur Y " + c] - ORIGINE_CAPTEUR / 1000 + 0.3) for c in ("gauche", "droite"))
    moteurs = sum(v for n, v in r.items() if n.startswith("Signaux"))
    r["TOTAL 609288"] = moteurs + rallonges + r["Capteur X"] + r["Capteur Z"] + 1.0   # + 1 m pour W1 (variateur)
    r["TOTAL 600775"] = sum(v for n, v in r.items() if n.startswith("36 V"))
    return r


if __name__ == "__main__":
    cas = [(c, y) for c in ("droite", "gauche") for y in (-330, 0, 330)]
    res = [longueurs(*c) for c in cas]
    print("| Câble (m) | " + " | ".join(f"{c}, {({-330: 'avant', 0: 'milieu', 330: 'arrière'})[y]}" for c, y in cas) + " |")
    print("|---" * 7 + "|")
    for n in res[0]:
        print(f"| {n} | " + " | ".join(f"{r[n]:.1f}" for r in res) + " |")
