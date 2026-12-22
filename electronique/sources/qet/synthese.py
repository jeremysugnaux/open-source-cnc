# Folio de synthèse : vue d'ensemble de l'armoire sur une page (exécuté par build.py).
# Blocs = rectangles à bornes nommées ; un trait = une liaison (câble ou groupe de fils).

def blk(name, title, lines, w, h, terms, fill=None):
    """terms = [(côté n/s/e/w, décalage depuis le centre, nom)]"""
    tt = []
    for side, off, n in terms:
        if side == "n": tt.append((off, -h / 2 - 10, "n", n, 0))
        elif side == "s": tt.append((off, h / 2 + 10, "s", n, 0))
        elif side == "w": tt.append((-w / 2 - 10, off, "w", n, 0))
        else: tt.append((w / 2 + 10, off, "e", n, 0))
    body = T(-w / 2 + 6, -h / 2 + 16, title, 9, True)
    for k, l in enumerate(lines):
        body += T(-w / 2 + 6, -h / 2 + 30 + 11 * k, l, 7)
    return custom("synthese/" + name, title, w, h, tt, body)


S = f0
# ------------------------------------------------------------------ chaîne 230 V (haut)
bX0 = S.add(blk("X0", "Arrivée 230 V", ["cordon T12 → C13 10 A", "embase C14 (flanc droit)"], 140, 60,
                [("e", 0, "L N"), ("s", 30, "PE")]), 110, 150, "X0", lpos=(-70, -50))
bQ0 = S.add(blk("Q0", "Interrupteur général", ["TRU TC-LW26-20, 20 A", "flanc droit, coupe L et N"], 150, 60,
                [("w", 0, "in"), ("e", 0, "out")]), 300, 150, "Q0", lpos=(-75, -50))
bF1 = S.add(blk("F1", "Disjoncteur C10", ["1P+N, rail DIN", "FI 30 mA : celui de la maison"], 150, 60,
                [("w", 0, "in"), ("e", 0, "out")]), 490, 150, "F1", lpos=(-75, -50))
bX1 = S.add(blk("X1", "Bornier 230 V + PE", ["L1 L2 N1 N2 · PE1…PE9", "barre PE : plaque, porte, châssis"], 160, 60,
                [("w", 0, "in"), ("e", 0, "vers K1"), ("s", 30, "vers G2"), ("s", -50, "PE")]), 690, 150, "X1", lpos=(-80, -50))
bK1 = S.add(blk("K1", "Contacteur 2 NO", ["Finder 22.32, bobine 24 V", "coupé par AU et Arrêt"], 150, 60,
                [("w", 0, "L N"), ("e", 0, "L' N'"), ("s", 40, "vers G1"), ("s", -30, "bobine")]), 900, 150, "K1", lpos=(-75, -50))
bU1 = S.add(blk("U1", "Variateur Vevor 2,2 kW", ["230 V mono → 3~ 0–400 Hz", "AT1-2200X : à confirmer"], 180, 70,
                [("w", 0, "R S PE"), ("e", 0, "U V W PE"), ("s", 0, "commande")]), 1150, 150, "U1", lpos=(-90, -55))
bM1 = S.add(blk("M1", "Broche 2,2 kW", ["refroidie par air", "ÖLFLEX CHAIN 809 CY 4G1, 5 m"], 150, 60,
                [("w", 0, "U V W PE")]), 1430, 150, "M1", lpos=(-75, -50))
S.wire(bX0.t("L N"), bQ0.t("in"), "L N", BR)
S.wire(bX0.t("PE"), bX1.t("PE"), "PE (direct, pas par Q0)", GN)
S.wire(bQ0.t("out"), bF1.t("in"), "L N", BR)
S.wire(bF1.t("out"), bX1.t("in"), "L N", BR)
S.wire(bX1.t("vers K1"), bK1.t("L N"), "L N", BR)
S.wire(bK1.t("L' N'"), bU1.t("R S PE"), "L' N' + PE4", BR)
S.wire(bU1.t("U V W PE"), bM1.t("U V W PE"), "U V W PE blindé", BK)

# ------------------------------------------------------------------ alimentations (milieu)
bG2 = S.add(blk("G2", "Alimentation 24 V", ["Mean Well HDR-60-24, 60 W", "AVANT K1 : reste sous tension"], 170, 60,
                [("n", 0, "L N PE"), ("s", 0, "+24 0V")]), 720, 330, "G2", lpos=(-85, -50))
bG1 = S.add(blk("G1", "Alimentation moteurs 36 V", ["Mean Well XDR-240E-36", "240 W, APRÈS K1"], 170, 60,
                [("n", 0, "L' N' PE"), ("s", 0, "+36 0V")]), 1420, 330, "G1", lpos=(-85, -50))
S.wire(bX1.t("vers G2"), bG2.t("L N PE"), "L N", BR)
S.wire(bK1.t("vers G1"), bG1.t("L' N' PE"), "L' N' + PE3", BR)
bPE = S.add(blk("PE", "Terre", ["PE5 plaque · PE6 porte", "PE7 châssis machine 2,5 mm²", "PE8 0 V 24 V (un seul point)"], 170, 60,
                [("n", 0, "PE")]), 450, 330, "", lpos=(0, 0))
S.wire(bX1.t("PE"), bPE.t("PE"), "PE", GN)

# ------------------------------------------------------------------ commande 24 V
bX3 = S.add(blk("X3", "Bornier 24 V", ["+24 : X3:1…10", "0 V : X3:11…20"], 150, 60,
                [("n", 0, "in"), ("e", 0, "commande"), ("s", 0, "A1"), ("s", -55, "capteurs"), ("w", -20, "E1"), ("w", 15, "A2")]), 720, 520, "X3", lpos=(-75, -50))
S.wire(bG2.t("+24 0V"), bX3.t("in"), "+24 0V · 0,75 mm²", RD)
bCMD = S.add(blk("CMD", "Commande Marche / Arrêt / AU", ["S0 AU Pizzato (11-12, NF)", "S2 Arrêt XB5AA42 (NF)", "S1 Marche XB5AA31 (NO)",
                                                        "K1 aux. 022.33 : auto-maintien", "S3 sélecteur broche → FOR", "dans le pupitre, câble W5"], 190, 90,
                 [("w", 0, "+24 0V"), ("n", -70, "bobine K1"), ("s", 0, "S0 21-22")]), 940, 540, "S0 S1 S2 S3", lpos=(-95, -60))
S.wire(bX3.t("commande"), bCMD.t("+24 0V"), "", RD)
S.wire(bCMD.t("bobine K1"), bK1.t("bobine"), "K1 A1-A2", RD, dash=True)
bE1 = S.add(blk("E1", "Ventilateur 24 V", ["LV 80 + GV 80 · thermostat B8"], 160, 40,
                [("e", 0, "+ -")]), 470, 500, "E1", lpos=(-80, -40))
S.wire(bX3.t("E1"), bE1.t("+ -"), "+24 0V", RD)
bA2 = S.add(blk("A2", "Raspberry Pi 4 + G3", ["G3 DDR-15G-5 : 24 V → 5 V isolé", "Ethernet : traversée RJ45 X4"], 190, 50,
                [("n", 0, "+24 0V"), ("s", 0, "USB")]), 200, 640, "A2 G3", lpos=(-95, -45))
S.wire(bX3.t("A2"), bA2.t("+24 0V"), "+24 0V", RD)

# ------------------------------------------------------------------ PiBot et terrain (bas)
bA1 = S.add(blk("A1", "PiBot V5.88 Ultra (FluidNC)", ["alim 12–24 V · 10 entrées isolées", "4 sorties STEP/DIR/EN 5 V",
                                                         "0–10 V + relais broche", "antenne Wi-Fi hors coffret (SMA)",
                                                         "brochage : à vérifier (wiki PiBot)"], 220, 100,
                [("n", 0, "alim"), ("n", 90, "AU"), ("w", -30, "entrées"), ("w", 30, "USB"), ("e", 30, "broche"), ("s", 0, "axes")]), 720, 730, "A1", lpos=(-110, -65))
S.wire(bX3.t("A1"), bA1.t("alim"), "+24 0V", RD)
S.wire(bCMD.t("S0 21-22"), bA1.t("AU"), "AU 2e NF", VI, dash=True)
S.wire(bA2.t("USB"), bA1.t("USB"), "USB", VI, dash=True)
S.wire(bA1.t("broche"), bU1.t("commande"), "X4 COM VL1 · UNITRONIC 5×0,34", VI, dash=True)
bB = S.add(blk("B", "Capteurs inductifs + palpeur", ["IWF12-04NO-L22, M12, 24 V", "fins de course X Y1 Y2 Z (+2)", "NPN obligatoire (PiBot)",
                                                 "B7 palpeur d'outil (option) · 6 + 1 signaux"], 200, 70,
               [("e", 0, "signaux"), ("n", 0, "+24 0V")]), 480, 640, "B1…B7", lpos=(-100, -55))
S.wire(bB.t("signaux"), bA1.t("entrées"), "", VI, dash=True)
S.wire(bX3.t("capteurs"), bB.t("+24 0V"), "+24 0V", RD)
bX2 = S.add(blk("X2", "Bornier 36 V", ["+36 : X2:1…5", "0 V : X2:6…10"], 150, 50,
                [("n", 0, "in"), ("s", 0, "moteurs")]), 1420, 560, "X2", lpos=(-75, -45))
S.wire(bG1.t("+36 0V"), bX2.t("in"), "+36 0V · FD 810 2×1", OR)
for k, ax in enumerate(["X", "Y1", "Y2", "Z"]):
    m = S.add(blk("M%d" % (k + 2), "iCL57-23 axe %s" % ax, ["pas à pas + driver intégré"], 140, 40,
                  [("n", -30, "signaux"), ("n", 30, "+36 0V")]), 840 + 170 * k, 860, "M%d" % (k + 2), lpos=(-70, -35))
    S.wire(bA1.t("axes"), m.t("signaux"), "STEP DIR EN GND ALM" if k == 0 else "", VI, dash=True)
    S.wire(bX2.t("moteurs"), m.t("+36 0V"), "+36 0V" if k == 3 else "", OR)

S.text(40, 60, "Synthèse : vue d'ensemble de l'armoire (un trait = une liaison, le détail fil à fil est aux folios 3 à 8)", 12, True)
S.text(40, 78, "Brun : 230 V · rouge : 24 V · orange : 36 V · violet pointillé : signaux et commande · noir : broche · vert : terre", 8)
S.text(40, 366, "Ce que coupe K1 (AU ou Arrêt) :", 9, True)
for k, l in enumerate(["• G1 → plus de 36 V : les moteurs perdent le couple", "• U1 → la broche s'arrête",
                       "Ce qui reste alimenté : G2 → PiBot, Raspberry Pi, capteurs, ventilateur",
                       "(la PiBot voit AU et Arrêt : S0 21-22 + K1 23-24)",
                       "Changement de fraise : S3 sur OUTIL (FOR coupé, pause FluidNC), moteurs tenus"]):
    S.text(40, 384 + 15 * k, l, 8)
