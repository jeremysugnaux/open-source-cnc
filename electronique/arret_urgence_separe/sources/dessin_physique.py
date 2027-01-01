"""Branchement « physique » : AU séparé, boîtier de commande, K1, PiBot.
Usage : python3 dessin_physique.py DOSSIER -> branchement_etape_1.svg et branchement_complet.svg"""
import sys, os
out = sys.argv[1] if len(sys.argv) > 1 else "."
W, H = 2070, 1680
BRUN, BLANC, GRIS, JAUNE, VERT, NOIR, ROUGE, ORANGE = "#8d5524", "#ffffff", "#8f9aa3", "#f9c80e", "#2e9e4f", "#1c1c1c", "#d32f2f", "#f4511e"
HALO = {1: "#a5e6b0", 2: "#d9c2f0", 3: "#a9dcf5"}

def make(only1):
    o = []
    def T(x, y, s, z=22, b=0, c="#111", a="start"):
        o.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{a}">{s}</text>')
    def R(x, y, w, h, f, s="#333", r=8, sw=3, d=""):
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}" {d}/>')
    def C(x, y, r, f, s="#333", sw=3): o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
    def line(p, c, w): o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    def fil(p, c, step, tag=None, at=None):
        """fil avec sa vraie couleur ; halo = étape"""
        if step and not (only1 and step > 1): line(p, HALO[step], 24)
        if only1 and step and step > 1: o.append('<g opacity="0.16">')
        line(p, "#222" if c != NOIR else "#000", 11); line(p, c, 7)
        if tag:
            x, y = at; tag = "fil " + tag; w = len(tag)*14.5+18
            R(x-w/2, y-20, w, 40, "#fff", "#222", 20, 3); T(x, y+8, tag, 24, 1, "#111", "middle")
        if only1 and step and step > 1: o.append('</g>')
    def gaine(p, c): line(p, "#333", 40); line(p, c, 34)
    def borne(x, y, n, a="start"):
        """étiquette de borne : carré bleu, jamais confondu avec un fil (étiquette blanche arrondie)"""
        w = 84 + 15*len(n); x0 = x if a == "start" else x-w/2
        R(x0, y-17, w, 34, "#1565c0", "#0d3c78", 0, 2); T(x0+w/2, y+8, f"borne {n}", 21, 1, "#fff", "middle")
    def vis(x, y, n, dx=0, dy=0, a="middle", z=22, c="#111"):
        C(x, y, 13, "#dfe3e6"); line([(x-7, y-7), (x+7, y+7)], "#555", 3)
        if n: T(x+dx, y+dy, n, z, 1, c, a)
    def wago(x, y, horiz=False):
        w, h = (100, 54) if horiz else (54, 78)
        R(x-w/2, y-h/2, w, h, "#f3f3f0", "#777", 8, 3); R(x-w/2+8, y-h/2+10, w-16, 20, "#ff8f00", "#c66900", 4, 2)
    def fade(step):
        if only1 and step > 1: o.append('<g opacity="0.16">'); return True
    def end(f):
        if f: o.append('</g>')

    R(0, 0, W, H, "#fff", "#fff", 0, 0)
    T(40, 56, "Étape 1 : l'arrêt d'urgence, le rouge et le vert" if only1 else "Le branchement complet, comme tu le vois", 38, 1)
    T(40, 96, "À faire : brun, blanc et fil 1. Les fils 2 et 3 sont déjà en place avec tes fils actuels, ils peuvent rester. En pâle : plus tard." if only1
              else "Les fils ont leur vraie couleur. Le surlignage donne l'étape.", 23, 0, "#444")
    if not only1:
        for x, k, s in ((880, 1, "étape 1 : couper K1"), (1200, 2, "étape 2 : avertir la PiBot"), (1590, 3, "étape 3 : sélecteur broche")):
            line([(x, 88), (x+44, 88)], HALO[k], 24); T(x+66, 96, s, 21, 1)

    # ================= objets
    # armoire
    R(520, 140, 860, 1390, "#f1f3f4", "#90a4ae", 16, 4); T(950, 180, "ARMOIRE", 28, 1, "#37474f", "middle")
    # boîtier jaune
    R(40, 160, 370, 600, "#ffd600", "#a68a00", 22, 4); R(66, 250, 318, 470, "#fff3b0", "#a68a00", 12, 2)
    T(225, 196, "BOÎTIER JAUNE", 26, 1, a="middle"); T(225, 228, "ouvert, vu de face", 20, 0, a="middle")
    # boîtier de commande
    R(1470, 140, 560, 1180, "#d5d9db", "#607d8b", 18, 4); R(1492, 232, 516, 1066, "#f4f6f7", "#90a4ae", 10, 2)
    T(1750, 180, "BOÎTIER DE COMMANDE", 26, 1, a="middle"); T(1750, 212, "couvercle retourné, boutons vus de derrière", 19, 0, a="middle")

    # câbles
    gaine([(225, 745), (225, 980), (585, 980)], "#b0bec5"); R(192, 742, 66, 44, "#37474f", "#111", 8)
    R(500, 950, 44, 60, "#37474f", "#111", 8)
    gaine([(1475, 980), (1318, 980)], "#9e9e9e"); R(1450, 950, 44, 60, "#37474f", "#111", 8); R(1358, 950, 44, 60, "#37474f", "#111", 8)
    T(60, 1050, "Câble GRIS 5 × 0,34", 24, 1); T(60, 1080, "fils de couleur, environ 3,5 m", 20)
    T(60, 1110, "tresse : coupée et isolée ici,", 20); T(60, 1136, "à la terre (PE) dans l'armoire", 20)
    T(1470, 1362, "Câble 18G0,5", 24, 1); T(1470, 1394, "fils noirs numérotés", 20)

    # X3
    T(640, 232, "Bornier X3", 24, 1)
    for k, n in enumerate(("10", "1", "2", "3", "4")):
        R(640+56*k, 250, 54, 110, "#b0b7bb" if n != "2" else "#ffcdd2", "#555", 5, 3); C(667+56*k, 280, 10, "#444"); C(667+56*k, 332, 10, "#444"); T(667+56*k, 313, n, 20, 1, a="middle")
    T(930, 300, "borne 2 = +24 V", 22, 1, ROUGE); T(930, 328, "(là où l'AU prend son", 19, 0, "#444"); T(930, 352, "+24 V aujourd'hui)", 19, 0, "#444")

    # K1
    R(840, 560, 140, 380, "#e9ebec", "#455a64", 8, 4); R(985, 560, 84, 380, "#e9ebec", "#455a64", 8, 4)
    T(862, 690, "K1", 34, 1); T(862, 718, "Finder", 19); T(862, 742, "22.32", 19); T(1027, 745, "022.33", 19, 0, a="middle")
    vis(866, 620, ""); borne(846, 586, "A1"); vis(866, 888, ""); borne(846, 850, "A2")

    # PiBot (carte SD à gauche, comme montée dans l'armoire)
    R(600, 1180, 700, 270, "#22262b", "#000", 12, 4); R(622, 1262, 100, 80, "#c9ccd0", "#888", 6, 2); T(672, 1309, "carte SD", 19, 1, a="middle")
    T(622, 1222, "PiBot", 26, 1, "#fff")
    for k, n in enumerate(("37", "36", "48", "47", "3")):
        x = 760+104*k; hot = n in ("36", "48")
        R(x, 1275, 92, 56, "#fffdf5" if hot else "#8c8f92", "#ddd", 5, 2)
        for j, c in enumerate(("#f9c80e", "#111", "#d32f2f")): C(x+18+28*j, 1303, 9, c if hot else "#55595d", "#777", 2)
        T(x+46, 1362, f"GPIO {n}", 19, 1, "#fff" if hot else "#8c8f92", "middle")
    T(622, 1400, "Rangée de prises blanches. Dans chaque prise, depuis la carte SD :", 18, 0, "#fff")
    T(622, 1428, "jaune = signal, noir = GND, rouge = 24 V (laisser vide).", 18, 0, "#fff")

    # boîtier jaune : blocs
    for x, a, b, k in ((90, "11", "12", 1), (240, "21", "22", 2)):
        f = fade(k); R(x, 306, 120, 226, "#eceff1", "#455a64", 8, 4)
        T(x+60, 422, f"contact {k}", 19, 1, a="middle")
        vis(x+60, 370, ""); vis(x+60, 500, ""); borne(x+60, 333, a, "middle"); borne(x+60, 462, b, "middle"); end(f)
    T(225, 290, "blocs fixés au fond", 19, 0, "#444", "middle")

    # boîtier de commande : 6 trous
    def bloc(x, y, a, b, name, col, step=1, dx=0):
        f = fade(step); R(x-52, y-66, 104, 132, "#37474f", "#111", 8, 4); R(x-34, y-16, 68, 32, col, "#111", 5, 2)
        vis(x, y-44, ""); vis(x, y+44, "")
        if step > 1: borne(x+16, y-44, a); borne(x+16, y+44, b)
        end(f)
    C(1700, 306, 40, "#fff", "#607d8b", 4); T(1760, 300, "trou libre : place", 19, 1, "#7a5900"); T(1760, 325, "du 2e AU plus tard", 19, 1, "#7a5900")
    bloc(1700, 470, "3", "4", "VERT", "#2e7d32"); T(1880, 478, "VERT", 28, 1, "#2e7d32"); 
    bloc(1700, 680, "1", "2", "ROUGE", ROUGE); T(1880, 690, "ROUGE", 28, 1, ROUGE)
    f = fade(3); end(f)
    bloc(1690, 900, "3", "4", "S3", "#90a4ae", 3); bloc(1874, 900, "3", "4", "S3", "#90a4ae", 3)
    f = fade(3); T(1780, 822, "SÉLECTEUR BROCHE S3", 20, 1, a="middle"); T(1690, 992, "PiBot", 18, 0, a="middle"); T(1874, 992, "variateur", 18, 0, a="middle"); T(1874, 1014, "plus tard", 18, 0, a="middle"); end(f)
    f = fade(3)
    for y, s in ((1110, "Pause, plus tard"), (1225, "Play, plus tard")): C(1700, y, 38, "#fff", "#607d8b", 4); T(1756, y+7, s, 19, 0, "#444")
    end(f)

    # ================= fils, étape 2 et 3 d'abord
    fil([(300, 500), (300, 600), (255, 640), (255, 735)], JAUNE, 2); fil([(300, 370), (226, 370), (226, 560), (240, 640), (240, 735)], GRIS, 2)
    fil([(590, 980), (662, 980), (662, 520), (1027, 520), (1027, 582)], JAUNE, 2, "jaune", (760, 520))
    fil([(590, 992), (700, 1000), (880, 1000), (880, 1048)], GRIS, 2, "gris", (770, 1000))
    fil([(1027, 922), (1027, 985), (962, 1000), (962, 1048)], NOIR, 2)
    fil([(1315, 972), (1180, 960), (1060, 1000), (1060, 1048)], NOIR, 3, "6", (1180, 960)); fil([(1315, 988), (1240, 1005), (1142, 1020), (1142, 1048)], NOIR, 3, "7", (1228, 1008))
    f = fade(2)
    for x in (880, 962): wago(x, 1080)
    end(f); f = fade(3)
    for x in (1060, 1142): wago(x, 1080)
    end(f)
    fil([(880, 1108), (882, 1303)], ROUGE, 2); fil([(962, 1108), (962, 1180), (910, 1230), (910, 1303)], NOIR, 2)
    fil([(1060, 1108), (1060, 1180), (986, 1240), (986, 1303)], ROUGE, 3); fil([(1142, 1108), (1142, 1190), (1014, 1260), (1014, 1303)], NOIR, 3)
    fil([(1500, 975), (1560, 960), (1610, 856), (1690, 856)], NOIR, 3, "6", (1618, 872)); fil([(1500, 985), (1600, 985), (1620, 944), (1690, 944)], NOIR, 3, "7", (1566, 985))
    # étape 1
    fil([(150, 370), (78, 370), (78, 640), (208, 690), (208, 735)], BRUN, 1); fil([(150, 500), (150, 620), (224, 670), (224, 735)], BLANC, 1)
    fil([(590, 965), (600, 965), (600, 420), (779, 420), (779, 334)], BRUN, 1, "brun", (690, 420))
    fil([(590, 972), (632, 972), (632, 470), (1110, 470)], BLANC, 1, "blanc", (800, 470))
    fil([(1315, 960), (1330, 940), (1330, 470), (1190, 470)], NOIR, 1, "1", (1266, 470)); wago(1150, 470, True)
    T(1150, 430, "WAGO", 20, 1, a="middle")
    fil([(1315, 964), (1290, 940), (1290, 620), (1027, 620)], NOIR, 1, "2", (1222, 620))
    fil([(1315, 968), (1262, 940), (1262, 884), (1027, 884)], NOIR, 1, "3", (1209, 884))
    fil([(1500, 960), (1524, 940), (1524, 636), (1700, 636)], NOIR, 1, "1", (1606, 636))
    fil([(1500, 955), (1508, 920), (1508, 426), (1700, 426)], NOIR, 1, "2", (1606, 426))
    fil([(1500, 965), (1546, 940), (1546, 514), (1700, 514)], NOIR, 1, "3", (1606, 514))
    fil([(1700, 724), (1850, 724), (1850, 426), (1700, 426)], ORANGE, 1); T(1870, 568, "pont", 22, 1, "#bf360c"); T(1870, 596, "déjà posé", 22, 1, "#bf360c")
    # pont K1 et A2 (déjà faits)
    fil([(866, 620), (968, 620), (968, 850), (1012, 875)], ROUGE, 0); fil([(866, 888), (866, 965)], NOIR, 0)
    T(806, 655, "pont A1–14", 18, 0, "#444", "end"); T(806, 678, "déjà fait", 18, 0, "#444", "end")
    T(806, 900, "A2 : 0 V,", 18, 0, "#444", "end"); T(806, 923, "déjà fait", 18, 0, "#444", "end")
    # bornes 022.33 et boutons redessinées au-dessus des fils
    for y, n in ((582, "23"), (620, "13"), (884, "14"), (922, "24")):
        C(1027, y, 11, "#dfe3e6"); borne(1044, y, n)
    for x, y in ((150, 370), (150, 500), (1700, 426), (1700, 514), (1700, 636), (1700, 724)): C(x, y, 11, "#dfe3e6")
    for y, n in ((426, "3"), (514, "4"), (636, "1"), (724, "2")): borne(1716, y, n)
    for x, y, k in ((300, 370, 2), (300, 500, 2), (1690, 856, 3), (1690, 944, 3)):
        f = fade(k); C(x, y, 11, "#dfe3e6"); end(f)

    # ================= notes
    R(1470, 1425, 560, 105, "#fff", "#333", 10, 2)
    R(1490, 1440, 92, 38, "#fff", "#222", 19, 3); T(1536, 1467, "fil 1", 23, 1, a="middle"); T(1600, 1467, "= numéro imprimé sur le fil", 22)
    borne(1490, 1504, "1"); T(1600, 1512, "= vis du bouton ou de K1", 22)
    R(40, 1180, 440, 350, "#fffde7", "#bfa300", 12, 2)
    N = ["À savoir", "Le fil vert du câble gris ne sert pas :", "isole ses deux bouts. Pareil pour les", "fils du 18G0,5 pas utilisés.", "", "K1 et PiBot : placés comme sur tes", "photos. Blocs du boîtier jaune et", "bornes des boutons : place supposée.", "Fie-toi aux numéros gravés : fini par", "1-2 = fermé, par 3-4 = ouvert."]
    for k, s in enumerate(N): T(60, 1216+32*k, s, 22 if k == 0 else 20, k == 0)
    if only1:
        T(40, 1590, "Prise 230 V débranchée, couvercle jaune vissé, test au bip. Un résultat différent : ne pas remettre le courant.", 25, 1)
        T(40, 1630, "1. X3:2 et K1 borne 13 : bip, puis silence avec l'AU, puis silence avec le rouge.    2. K1 bornes 13 et 14 : silence, puis bip avec le vert.", 23)
    else:
        T(40, 1590, "Petits câbles fournis avec la PiBot, étapes 2 et 3 : rouge = signal, noir = GND. Le rouge doit tomber côté carte SD,", 23, 1)
        T(40, 1624, "sinon il est sur le 24 V : regarde avant d'enficher. Le 3e fil est retiré, comme sur la fiche des alarmes.", 23)
    return o

for name, v in (("branchement_etape_1.svg", True), ("branchement_complet.svg", False)):
    with open(os.path.join(out, name), "w") as h:
        h.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="DejaVu Sans, Arial, sans-serif">' + "\n".join(make(v)) + "</svg>")
