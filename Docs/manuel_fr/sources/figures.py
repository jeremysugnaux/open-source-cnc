"""Remplace les étiquettes anglaises des figures du manuel par du français.

Usage : python figures.py "<manuel anglais>.pdf" <dossier de sortie>
Dépendances : pdfimages (poppler), pillow, numpy.
"""
import subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

POLICE = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"

# n° d'image : (taille du texte, [(x0, y0, x1, y1, alignement, texte), ...])
# Le cadre couvre l'étiquette anglaise ; un trait de renvoi horizontal qui s'y
# trouve est conservé. Alignement : c (centré), g (gauche), d (droite).
ETIQUETTES = {
    5: (16, [
        (36, 258, 262, 299, "c", "MP-001 — Plaque d'assemblage\ndroite du bâti"),
        (396, 261, 612, 302, "c", "MP-002 — Plaque d'assemblage\ngauche du bâti"),
        (742, 265, 1020, 306, "c", "MP-003 — Plaque d'assemblage\narrière du bâti — Qté 2"),
        (1128, 250, 1348, 291, "c", "MP-004 — Plaque de\nchariot Y droite"),
        (1410, 252, 1616, 293, "c", "MP-005 — Plaque de\nchariot Y gauche"),
        (116, 699, 258, 740, "c", "MP-006 — Joue\ndroite du portique"),
        (342, 692, 482, 733, "c", "MP-007 — Joue\ngauche du portique"),
        (696, 625, 906, 666, "c", "MP-008 — Raidisseur\ndu portique"),
        (1000, 451, 1130, 512, "c", "MP-009 — Plaque\nadaptatrice X/Y\nQté 3"),
        (1166, 440, 1342, 499, "c", "MP-010 — Support\nd'écrou à billes Y\nQté 2 v4"),
        (1356, 445, 1500, 504, "c", "MP-011 — Support\nd'écrou à billes X\nv4"),
        (1520, 447, 1664, 506, "c", "MP-012 — Support\nd'écrou à billes Z\nv2"),
        (1186, 590, 1426, 631, "c", "MP-013 — Support de chaîne\nporte-câbles du portique"),
        (116, 1028, 380, 1049, "c", "MP-014 — Plaque de broche"),
        (532, 990, 674, 1050, "c", "MP-015 — Plaque\nadaptatrice Z"),
        (766, 999, 940, 1040, "c", "MP-016 — Plaque\ninférieure chariot X"),
        (1038, 999, 1188, 1040, "c", "MP-017 — Plaque\nsupérieure chariot X"),
        (1330, 1105, 1582, 1146, "c", "MP-018 — Plaque\narrière du chariot X"),
    ]),
    6: (18, [
        (1346, 36, 1498, 98, "c", "TPAE-D-6-M4 v1\nÉcrou en T M4\nQté 15"),
        (1398, 361, 1546, 422, "c", "TPAE-D-6-M5 v1\nÉcrou en T M5\nQté 24"),
        (364, 446, 506, 465, "g", "M4 x 14 - Qté 15"),
        (1374, 521, 1584, 541, "g", "TPDD-206-2040Y - Qté 3"),
        (278, 613, 414, 633, "g", "Rail linéaire L.898"),
        (1106, 585, 1292, 647, "c", "Profilés alu 4080\nlongueur 900 mm\nQté 2"),
        (1242, 740, 1400, 760, "g", "Rondelle M5 Qté 24"),
        (456, 957, 804, 978, "g", "MP-003 — Plaque d'assemblage arrière"),
        (1096, 962, 1228, 983, "g", "M5 x 8 - Qté 24"),
        (272, 1044, 438, 1064, "g", "Rondelle M6 - Qté 16"),
        (194, 1117, 336, 1137, "g", "M6 x 20 - Qté 16"),
    ]),
    9: (20, [
        (398, 360, 514, 407, "c", "Rondelle M5\nQté 48"),
        (870, 551, 1016, 598, "c", "Vis M5 x 10\nQté 48"),
        (1290, 700, 1496, 771, "c", "TXCJ-H6-4420-L540\nProfilé 40x40 540 mm\nQté 4"),
        (870, 887, 1030, 959, "c", "TPDC-206-3534\nÉquerre\nQté 12"),
        (880, 1029, 1020, 1076, "c", "TPAE-D-6-M5\nQté 178"),
    ]),
    11: (18, [
        (154, 351, 500, 372, "g", "MP-002 — Plaque d'assemblage gauche"),
        (370, 695, 476, 737, "c", "Rondelle M5\nQté 16"),
        (244, 789, 376, 831, "c", "Vis M5 x 14\nQté 16"),
        (386, 860, 516, 902, "c", "Vis M6 x 20\nQté 32"),
        (902, 895, 1261, 916, "g", "MP-001 — Plaque d'assemblage droite"),
        (778, 955, 882, 997, "c", "Rondelle M6\nQté 32"),
        (1418, 757, 1550, 800, "c", "Vis M6 x 85\nQté 16"),
    ]),
    12: (18, [
        (968, 41, 1226, 85, "c", "Vis fraisées M5 x 20\nQté 16"),
        (294, 78, 656, 99, "g", "MP-005 — Plaque de chariot Y gauche"),
        (1444, 277, 1819, 298, "g", "MP-004 — Plaque de chariot Y droite"),
    ]),
    13: (17, [
        (486, 32, 600, 92, "c", "TPAE-D6-M5\nÉcrou en T M5\nQté 64"),
        (20, 188, 134, 247, "c", "TPAE-D6-M4\nÉcrou en T M4\nQté 24"),
        (964, 297, 1212, 316, "g", "Profilé aluminium 4080 731 mm"),
        (472, 730, 600, 769, "c", "Vis M4 x 14\nQté 24"),
        (1208, 1011, 1358, 1050, "c", "Rail linéaire 729 mm\nQté 2"),
    ]),
    14: (17, [
        (690, 650, 1128, 669, "g", "MP-010 — Support d'écrou à billes axe Y — Qté 2 v4"),
        (558, 752, 818, 771, "g", "MP-007 — Joue gauche du portique"),
        (342, 819, 574, 858, "c", "Vis fraisées M6 x 25\nQté 8"),
    ]),
    15: (18, [
        (930, 58, 1214, 78, "g", "MP-007 — Joue gauche du portique"),
        (102, 674, 218, 716, "c", "Rondelles M6\nQté 32"),
        (814, 779, 1096, 800, "g", "MP-008 — Raidisseur du portique"),
        (1490, 787, 1634, 830, "c", "Vis M5 x 10\nQté 16"),
        (1120, 877, 1226, 919, "c", "Rondelle M5\nQté 16"),
        (564, 990, 862, 1011, "g", "MP-006 — Joue droite du portique"),
        (296, 1084, 436, 1126, "c", "Vis M6 x 20\nQté 32"),
    ]),
    18: (18, [
        (930, 909, 1034, 952, "c", "Rondelle M5\nQté 24"),
        (334, 956, 466, 999, "c", "Vis M5 x 16\nQté 24"),
    ]),
    20: (16, [
        (390, 174, 512, 211, "c", "Vis M5 x 14\nQté 4/vis à billes"),
        (512, 260, 634, 297, "c", "Rondelle M5\nQté 4/vis à billes"),
        (632, 336, 754, 373, "c", "Écrou M4\nQté 4/vis à billes"),
        (790, 453, 1127, 471, "g", "MP-009 — Plaque adaptatrice X/Y — Qté 3"),
        (410, 711, 567, 729, "g", "Entretoises 55 mm"),
        (704, 846, 825, 884, "c", "E-FK-12\nQté 1/vis à billes"),
        (900, 951, 1022, 988, "c", "Vis M4 x 20\nQté 4/vis à billes"),
    ]),
    21: (17, [
        (184, 340, 326, 382, "c", "Vis M4 x 20\nQté 4/vis à billes"),
        (42, 476, 122, 517, "c", "Palier\nE-FF-12"),
        (46, 534, 188, 576, "c", "Rondelle M4\nQté 4/vis à billes"),
        (8, 593, 176, 635, "c", "Écrous M4 et M5\nQté 4 chacun/vis"),
        (172, 632, 318, 674, "c", "Rondelle M5\nQté 4/vis à billes"),
        (270, 699, 418, 740, "c", "Vis M5 x 50\nQté 4/vis à billes"),
        (1198, 926, 1432, 967, "c", "Vis fraisée M5 x 14\nQté 4/vis à billes"),
    ]),
    22: (15, [
        (50, 90, 158, 124, "c", "Vis M6 x 20\nQté 4"),
        (290, 48, 555, 64, "g", "MP-017 — Plaque supérieure chariot X v1"),
        (655, 83, 928, 99, "g", "MP-018 — Plaque arrière chariot X v1"),
        (286, 516, 370, 550, "c", "Rondelle M6\nQté 4"),
        (766, 552, 952, 586, "c", "Vis fraisée M5 x 12\nQté 14"),
        (1126, 470, 1198, 504, "c", "Écrou T M5\nQté 14"),
        (1604, 486, 1748, 521, "c", "TXCJ-H6-2040-L292\nProfilé 2040 292 mm"),
    ]),
    23: (15, [
        (546, 97, 660, 131, "c", "Vis M3 x 12\nQté 14"),
        (1054, 73, 1158, 107, "c", "Écrous en T M3\nQté 14"),
        (1674, 568, 1808, 602, "c", "Rails linéaires 290 mm\nQté 2"),
    ]),
    25: (18, [
        (1450, 309, 1521, 352, "c", "Écrou M5\nQté 4"),
        (1440, 435, 1550, 478, "c", "Rondelle M5\nQté 4"),
        (1428, 502, 1805, 523, "g", "MP-011 — Support d'écrou à billes X"),
        (894, 620, 1038, 663, "c", "Vis M5 x 50\nQté 4"),
    ]),
    26: (18, [
        (846, 584, 1070, 625, "c", "Vis fraisées M5 x 20\nQté 16"),
        (706, 659, 940, 700, "c", "Vis fraisées M6 x 25\nQté 4"),
    ]),
    27: (20, [
        (932, 75, 1188, 122, "g", "Vis fraisées M5 x 14\nQté 4"),
        (960, 235, 1336, 257, "g", "MP-015 — Plaque adaptatrice Z"),
        (354, 354, 494, 400, "d", "Vis M5 x 50\nQté 4"),
        (374, 413, 500, 459, "d", "Rondelles M5\nQté 8"),
        (978, 403, 1414, 425, "g", "MP-012 — Support d'écrou à billes Z v2"),
        (444, 563, 527, 610, "d", "Écrous M5\nQté 4"),
        (527, 775, 612, 819, "d", "Écrous M4\nQté 4"),
        (838, 773, 962, 818, "g", "Rondelles M4\nQté 4"),
        (960, 813, 1338, 833, "g", "MP-016 — Plaque inférieure chariot X"),
        (950, 869, 1218, 915, "g", "Vis fraisées M6 x 20\nQté 4"),
        (462, 911, 638, 957, "d", "E-FF-12\nPalier vis à billes"),
        (868, 920, 1022, 966, "g", "Vis M4 x 20\nQté 4"),
    ]),
    28: (18, [
        (906, 436, 982, 457, "d", "Broche"),
        (1008, 562, 1150, 605, "g", "Vis M6 x 25\nQté 8"),
        (870, 690, 983, 732, "g", "Rondelles M6\nQté 8"),
        (16, 709, 310, 730, "g", "MP-014 — Plaque de broche"),
        (150, 770, 399, 812, "d", "Vis fraisées M3 x 20\nQté 16"),
        (256, 868, 506, 910, "d", "Vis fraisées M6 x 25\nQté 4"),
    ]),
    29: (20, [
        (380, 47, 603, 69, "g", "Moteur NEMA 23"),
        (496, 165, 757, 187, "g", "Accouplement moteur - vis"),
        (88, 185, 242, 231, "g", "Vis M5 x 25\nQté 4/moteur"),
        (756, 202, 942, 248, "g", "Rondelle et écrou M5\nQté 4/moteur"),
    ]),
    30: (15, [
        (246, 309, 334, 344, "d", "Rondelle M5\nQté 12"),
        (184, 390, 295, 425, "d", "Vis M5 x 14\nQté 12"),
        (574, 565, 663, 600, "g", "Profilé 2040\nQté 3"),
        (736, 564, 893, 617, "g", "TPDC-206-5014 v1\nÉquerre d'angle simple\nQté 6"),
        (400, 620, 560, 655, "g", "TPDL-206-2040-ZP v1\nQté 3"),
        (359, 683, 560, 718, "g", "Vis fraisées M6 x 10\nQté 6"),
    ]),
    31: (16, [
        (14, 67, 216, 104, "d", "Vis fraisée M5 x 10\nQté 2"),
        (822, 155, 1186, 173, "g", "MP-013 — Support de chaîne du portique"),
        (845, 208, 938, 245, "g", "Rondelle M5\nQté 4"),
        (846, 278, 972, 315, "g", "Vis M5 x 12\nQté 4"),
        (1044, 367, 1264, 405, "d", "Vis fraisées M5 x 20\nQté 2"),
        (1082, 441, 1248, 479, "d", "Rondelles et écrous M5\nQté 2 de chaque"),
        (42, 486, 167, 523, "d", "Vis M5 x 20\nQté 4"),
        (190, 635, 259, 672, "d", "Écrous M5\nQté 4"),
        (408, 775, 525, 812, "d", "Vis M4 x 8\nQté 2"),
    ]),
}

# n° d'image : {nom de sortie : (x0, y0, x1, y1)} ; None = image entière
RECADRAGES = {
    9: {"09": (240, 60, 1680, 1104)},
    16: {"16": None},
    18: {"18a": (90, 10, 1310, 500), "18b": (0, 590, 1424, 1140)},
}
INUTILES = {4, 10, 17, 19, 24, 32}  # masques et doublons


def efface(gris, cadre):
    """Blanchit le cadre en gardant un éventuel trait de renvoi horizontal."""
    x0, y0, x1, y1 = cadre
    bas = min(y1 + 5, gris.shape[0])
    zone = gris[y0:bas, x0:x1]
    sombre = zone < 200
    garde = np.zeros_like(sombre)
    for y in range(max(0, zone.shape[0] - 12), zone.shape[0]):
        xs = np.flatnonzero(sombre[y])
        if len(xs) < 0.55 * (x1 - x0):
            continue
        # plus longue suite de points sombres de la ligne
        suites = np.split(xs, np.flatnonzero(np.diff(xs) > 3) + 1)
        s = max(suites, key=len)
        if len(s) > 0.55 * (x1 - x0):
            garde[y, s[0]:s[-1] + 1] = True
    lignes = np.flatnonzero(garde.any(axis=1))
    # sous le trait, on ne touche à rien (sauf jambages collés au trait)
    limite = lignes[-1] + 1 if len(lignes) else y1 - y0
    fin = np.zeros_like(sombre)
    fin[:limite] = True
    if len(lignes):
        fin[limite:limite + 4] = True
    zone[fin & ~garde] = 255
    return y0 + lignes[0] if len(lignes) else None


def ecrit(dessin, cadre, trait, taille, align, texte):
    x0, y0, x1, y1 = cadre
    lignes = texte.split("\n")
    while True:
        police = ImageFont.truetype(POLICE, taille)
        largeur = max(dessin.textlength(l, font=police) for l in lignes)
        if largeur <= (x1 - x0) or taille <= 11:
            break
        taille -= 1
    pas = min(round(taille * 1.22), (y1 - y0) // len(lignes) + 1)
    base = (trait - 5) if trait else (y0 + y1) // 2 + pas * len(lignes) // 2 - 4
    ancre, x = {"c": ("ms", (x0 + x1) / 2), "g": ("ls", x0 + 5), "d": ("rs", x1 - 5)}[align]
    for i, ligne in enumerate(lignes):
        y = base - pas * (len(lignes) - 1 - i)
        dessin.text((x, y), ligne, font=police, fill=0, anchor=ancre)


def main():
    pdf, sortie = sys.argv[1], Path(sys.argv[2])
    sortie.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfimages", "-png", pdf, f"{tmp}/i"], check=True)
        for chemin in sorted(Path(tmp).glob("i-*.png")):
            n = int(chemin.stem[2:])
            if n in INUTILES:
                continue
            image = Image.open(chemin).convert("RGB")
            if n in ETIQUETTES:
                gris = np.array(image.convert("L"))
                taille, etiquettes = ETIQUETTES[n]
                traits = [efface(gris, e[:4]) for e in etiquettes]
                image = Image.fromarray(gris)
                dessin = ImageDraw.Draw(image)
                for e, trait in zip(etiquettes, traits):
                    ecrit(dessin, e[:4], trait, taille, e[4], e[5])
            elif n not in (1, 3):  # dessins au trait : niveaux de gris
                image = image.convert("L")
            for nom, cadre in RECADRAGES.get(n, {f"{n:02d}": None}).items():
                (image.crop(cadre) if cadre else image).save(sortie / f"fig_{nom}.png")


main()
