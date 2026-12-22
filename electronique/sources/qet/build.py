"""Génère electronique/qet/armoire_CNC.qet (QElectroTech 0.90+).
Usage : python3 build.py sortie.qet
Source des données : electronique/sources/schema.py (rév. F) + achats/liste_achat_v2.md.
"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qetlib import Project, std, custom, T

A = "10_electric/10_allpole/"
SECT = std(A + "200_fuses_protective_gears/20_disconnecting_switches/interrupteur_sectionneur_biphase.elmt")
DISJ = std(A + "200_fuses_protective_gears/12_magneto_thermal_circuit_breakers/dis_mag_term_2f-2.elmt")
KPUI = std(A + "310_relays_contactors_contacts/02_contacts_cross_referencing/02_power_contacts/contact_puissance_2ph.elmt")
KAUX = std(A + "310_relays_contactors_contacts/02_contacts_cross_referencing/01_auxiliary_contacts/con_simple.elmt")
BOB = std(A + "310_relays_contactors_contacts/01_coils/bobine3.elmt")
AU = std(A + "380_signaling_operating/20_push_buttons/au.elmt")
BP_NO = std(A + "380_signaling_operating/20_push_buttons/poussoir.elmt")
BP_NF = std(A + "380_signaling_operating/20_push_buttons/poussoir_nf.elmt")
BORNE = std(A + "130_terminals_terminal_strips/borne_continuite.elmt")
TERRE = std(A + "110_network_supplies/terre.elmt")
MOT3 = std(A + "391_consumers_actuators/10_engines/moteur_tri.elmt")
MOTDC = std(A + "391_consumers_actuators/10_engines/moteur_dc.elmt")
THERM = std(A + "390_sensors_instruments/15_sensors_temperature/thermostat_01.elmt")
CAPT = std(A + "390_sensors_instruments/02_sensors_inductive/capteur_inductif_3.elmt")
SEL = std(A + "380_signaling_operating/21_selector_switches/contact_001.elmt")
GOING = std(A + "100_folio_referencing/02going_arrow.elmt")
COMING = std(A + "100_folio_referencing/01coming_arrow.elmt")

# couleurs de fils (affichage seulement)
BR, BL, GN, RD, DB, OR, VI, BK = "#8b4513", "#1e50dc", "#2e8b57", "#d00000", "#303030", "#e07000", "#7b1fa2", "#000000"

# --------------------------------------------------------------- éléments dessinés
C14 = custom("X0_embase_C14", "Embase secteur C14 + cordon T12", 80, 50,
             [(-20, 40, "s", "L", 1), (0, 40, "s", "N", 1), (20, 40, "s", "PE", 1)],
             T(-34, -6, "C14 10 A", 8, True) + T(-34, 6, "cordon T12→C13", 7))


def alim(name, title, sub, pe=True):
    """pe=False : alim de classe II (double isolation), sans borne de terre."""
    return custom(name, title, 150, 80,
                  [(-45, -60, "n", "L", 1), (-15, -60, "n", "N", 1)] + ([(15, -60, "n", "PE", 1)] if pe else [])
                  + [(15, 60, "s", "+V", 1), (45, 60, "s", "-V", 1)],
                  T(-70, -8, title, 8, True) + T(-70, 6, sub, 7) + T(-70, 30, "AC → DC" if pe else "classe II : pas de PE", 7))


G1 = alim("G1_XDR-240E-36", "Mean Well XDR-240E-36", "36 V 6,66 A 240 W")
G2 = alim("G2_HDR-60-24", "Mean Well HDR-60-24", "24 V 2,5 A 60 W", pe=False)

VFD = custom("U1_VFD_Vevor", "Variateur Vevor 2,2 kW (AT1-2200X à confirmer)", 260, 170,
             [(-90, -110, "n", "L", 1), (-60, -110, "n", "N", 1), (-30, -110, "n", "PE", 1),
              (-90, 110, "s", "U", 1), (-60, 110, "s", "V", 1), (-30, 110, "s", "W", 1), (0, 110, "s", "PE ", 1),
              (150, -40, "e", "X4", 1), (150, -20, "e", "COM", 1), (150, 20, "e", "VL1", 1), (150, 40, "e", "COM ", 1)],
             T(-120, -44, "Vevor 2,2 kW", 9, True) + T(-120, -30, "AT1-2200X ? À CONFIRMER (étiquette)", 7, True)
             + T(-120, -16, "230 V mono → 3~ 0–400 Hz", 7)
             + T(-120, 4, "P11 = 2 (marche par bornier)", 7) + T(-120, 16, "P10 = 2 (consigne 0–10 V)", 7)
             + T(-120, 28, "P65 = 1 (erreur si marche à l'allumage)", 7)
             + T(-120, 48, "COM = une seule borne, 2 fils", 7))

# bornes de commande broche de la PiBot (noms logiques) et bornes du variateur en face
SP_TERMS = ["RELAIS NO", "RELAIS COM", "0-10V", "GND 0-10V"]
VFD_CTL = ["X4", "COM", "VL1", "COM "]

def PX(i):
    """x relatif de l'entrée IN(i+1) de la PiBot (GND entrées = PX(9))."""
    return -380 + 90 * i


PIB_IN = custom("A1_PiBot_alim_entrees", "PiBot V5.88 Ultra : alimentation et entrées", 1000, 100,
                [(-520, -20, "w", "+24 V", 1), (115, 70, "s", "GND", 1)]
                + [(PX(i), 70, "s", "IN%d" % (i + 1), 1) for i in range(9)]
                + [(PX(9), 70, "s", "GND IN", 1)]
                + [(270 + 60 * k, -70, "n", n, 1) for k, n in enumerate(SP_TERMS)]
                + [(-440, -70, "n", "USB", 1), (-60, -70, "n", "IN10", 1)],
                T(-470, -20, "A1  PiBot V5.88 Ultra (FluidNC, ESP32-S3) — alimentation 12–24 V et 10 entrées isolées", 9, True)
                + T(-470, -4, "Entrées optocouplées « pull-low » (wiki PiBot) : contact sec ou capteur NPN vers GND ; PNP non compatible. Cavalier SW-VCC à droite (Vmot-Main 24 V).", 7)
                + T(-470, 8, "IN1…IN10 = ordre logique proposé (GPIO au choix dans FluidNC), pas la sérigraphie. GND IN = un GND du connecteur d'entrées. Jamais plus de 24 V.", 7)
                + T(-470, 20, "En haut à droite : sortie broche (relais NO/COM de la carte relais du kit + 0–10 V GPIO.6/GND) → variateur U1, folio 8.", 7))

AXES = ["X", "Y1", "Y2", "Z"]
PIB_AX = custom("A1_PiBot_sorties_axes", "PiBot V5.88 Ultra : sorties drivers externes 5 V", 1000, 80,
                sum([[(-405 + 270 * g + 20 * k, 60, "s", "%s %s" % (AXES[g], s), 1)
                      for k, s in enumerate(["STEP", "DIR", "EN", "GND"])] for g in range(4)], []),
                T(-480, -16, "A1  PiBot V5.88 Ultra — sorties « 5V external Step/Dir/Enable » (une voie par moteur)", 9, True)
                + T(-480, 0, "Affectation des voies (X, Y, A=Y2, Z) = configuration FluidNC à choisir ; brochage des connecteurs à vérifier sur le wiki PiBot.", 7))

def icl57(name):
    return custom("M_iCL57-23", "Leadshine iCL57-23 (moteur pas à pas + driver intégré)", 180, 90,
                  [(-50 + 20 * k, -65, "n", s, 1) for k, s in enumerate(["PUL+", "DIR+", "ENA+", "PUL-", "DIR-", "ENA-", "ALM-"])]
                  + [(-20, 65, "s", "+V", 1), (20, 65, "s", "GND", 1), (70, 65, "s", "ALM+", 1)],
                  T(-85, 0, "iCL57-23", 9, True) + T(-85, 13, "driver intégré", 7) + T(-85, 25, "20–50 V DC", 7)
                  + '<ellipse x="45" y="-20" width="36" height="36" antialias="true" style="line-style:normal;line-weight:normal;filling:none;color:black"/>'
                  + T(56, 3, "M", 11, True))


ICL = icl57("M")

G3 = custom("G3_DDR-15G-5", "Mean Well DDR-15G-5 (24 V → 5 V)", 120, 70,
            [(-70, -15, "w", "-Vin", 1), (-70, 15, "w", "+Vin", 1), (70, -15, "e", "+5V", 1), (70, 15, "e", "0V", 1)],
            T(-35, -24, "DDR-15G-5", 8, True) + T(-35, -2, "9–36 V → 5 V", 7) + T(-35, 10, "3 A, isolé", 7))
A2 = custom("A2_Raspberry_Pi_v2", "Raspberry Pi 4 (serveur interface)", 240, 160,
            [(-140, -40, "w", "5V", 1), (-140, -10, "w", "GND", 1),
             (140, -50, "e", "USB1", 1), (140, -20, "e", "ETH", 1), (140, 60, "e", "USB2", 1),
             (-90, 100, "s", "GPIO3 (5)", 1), (-60, 100, "s", "GND (6)", 1), (30, 100, "s", "GND (9)", 1), (60, 100, "s", "GPIO17 (11)", 1)],
            T(-60, -50, "Raspberry Pi 4 B", 9, True) + T(-60, -34, "serveur de l'interface, support DIN", 7)
            + T(-60, -18, "(n°) = broche du connecteur 40 pts", 7))
X4 = custom("X4_traversee_RJ45", "Traversée RJ45", 70, 40, [(-45, 0, "w", "int.", 1)],
            T(-8, -4, "RJ45", 8, True) + T(-8, 8, "flanc droit", 7))
K2 = custom("K2_SSR-41FDD", "Relais statique LCTC SSR-41FDD", 160, 90,
            [(-100, -20, "w", "A3+", 1), (-100, 20, "w", "A4−", 1), (100, -20, "e", "A2+", 1), (100, 20, "e", "A1−", 1)],
            T(-40, -30, "LCTC SSR-41FDD", 7, True) + T(-40, -4, "cde 3–32 V DC", 7) + T(-40, 8, "sortie DC 6 A", 7) + T(-40, 20, "socle 41F-1Z-DD", 7))
LAMP = std(A + "380_signaling_operating/11_optical_signaling/lampe2.elmt")
RES = std(A + "395_electronics_semiconductors/01_resistors/resistance.elmt")

# un pôle de prise : a = côté armoire, m = côté machine
PV = custom("prise_pole_vertical", "Pôle de prise armoire/machine (vertical)", 8, 8,
            [(0, -14, "n", "a", 0), (0, 14, "s", "m", 0)])
PH = custom("prise_pole_horizontal", "Pôle de prise armoire/machine (horizontal)", 8, 8,
            [(-14, 0, "w", "a", 0), (14, 0, "e", "m", 0)])

P = Project("Armoire électrique CNC Teys Cocset")
INFO = dict(author="J.Sugnaux", date="20261222", filename="armoire_CNC.qet",
            plant="CNC Teys Cocset", locmach="Armoire électrique", indexrev="J")

f1 = P.folio("Page de garde, sommaire, points à vérifier")
f0 = P.folio("Synthèse : vue d'ensemble de l'armoire", cols=26, rows=11)
f2 = P.folio("Puissance 230 V : arrivée, Q0, F1, K1, terre")
f3 = P.folio("Alimentations 24 V (G2), 36 V (G1), 5 V (G3), ventilateur")
f4 = P.folio("Commande 24 V : arrêt d'urgence, Arrêt, Marche, K1 (auto-maintien 022.33)")
f5 = P.folio("PiBot : alimentation, entrées (capteurs, palpeur, AU, porte S3), sortie broche")
f6 = P.folio("Moteurs pas à pas iCL57-23 (X, Y1, Y2, Z)")
f7 = P.folio("Broche 2,2 kW, variateur U1, verrou broche S3")
f8 = P.folio("Borniers X1, X2, X3")
fpi = P.folio("Raspberry Pi A2 : PiBot, réseau X4, bouton S4 lumineux")
f9 = P.folio("Nomenclature")
fpu = P.folio("Pupitre de boutons (câble W5) et alarmes moteurs")
fbx = P.folio("Boîtier de jonction XJ et prises J1, J2, J3 (armoire ↔ machine)")


def shift(t):
    """Folios de détail décalés d'un cran par la synthèse (folio 2)."""
    return re.sub(r"\d+", lambda m: str(int(m.group(0)) + 1), t)


def report(da, xa, ya, db, xb, yb, name, oa=1, ob=1, tb=(10, 0)):
    """Renvoi de folio : flèche « vers » dans da, flèche « depuis » dans db, liées.
    orientation 1 : borne en haut (vers) / en bas (depuis) ; 3 : l'inverse."""
    g = da.add(GOING, xa, ya, "", orient=oa, texts=[(10, 0, name)])
    c = db.add(COMING, xb, yb, "", orient=ob, texts=[(tb[0], tb[1], name)])
    g.links.append(c.uuid)
    c.links.append(g.uuid)
    return g, c


def pole(d, el, x, y, lab, pos=(7, -5)):
    """Un pôle de prise, repère en petit (J1:3)."""
    return d.add(el, x, y, "", texts=[(pos[0], pos[1], lab)])


def borne(d, x, y, lab, desc=None, lp=(6, -14)):
    return d.add(BORNE, x, y, lab, texts=[(6, 2, desc)] if desc else [], lpos=lp)


# =============================================================== F2 PUISSANCE 230 V
xs0 = f2.add(C14, 140, 110, "X0", lpos=(-80, -20),
             texts=[(50, -20, "Embase C14 TRU TC-10088384 (10 A) sur le flanc"), (50, -8, "cordon T12 → C13 10 A, 1,8 m")])
q0 = f2.add(SECT, 140, 230, "Q0", lpos=(-80, -22), texts=[(15, 2, "Interrupteur général TRU TC-LW26-20, 20 A"), (15, 13, "rouge/jaune, sur le flanc · 2 pôles : L et N")])
f1d = f2.add(DISJ, 140, 370, "F1", lpos=(-75, -10),
             texts=[(20, -8, "Disjoncteur C10 1P+N (rail DIN)"), (20, 3, "symbole 2 pôles : le N est coupé, non protégé"), (20, 14, "pas de FI ici : FI 30 mA de la maison")])
f2.text(480, 90, "À vérifier (13 déc) : X0 C14 10 A, cordon T12 et F1 C10 sont justes si le VFD tire 2,2 kW à fond.", 8, True)
f2.text(480, 104, "Lire le courant d'entrée sur la plaque du variateur U1. S'il dépasse 10 A : embase C20 16 A + cordon T23,", 8)
f2.text(480, 118, "F1 C16 et une prise 16 A (T23/T25). Sinon garder C14 10 A.", 8)
f2.wire(xs0.t("L"), q0.t(3), "L0", BR, "1,5 mm²")
f2.wire(xs0.t("N"), q0.t(2), "N0", BL, "1,5 mm²")
f2.wire(q0.t(0), f1d.t(0), "L01", BR)
f2.wire(q0.t(1), f1d.t(1), "N01", BL)
x1l1 = borne(f2, 100, 500, "X1:L1")
x1n1 = borne(f2, 160, 500, "X1:N1")
x1l2 = borne(f2, 380, 500, "X1:L2")
x1n2 = borne(f2, 440, 500, "X1:N2")
f2.wire(f1d.t(2), x1l1.t(0), "L", BR)
f2.wire(f1d.t(3), x1n1.t(0), "N", BL)
f2.wire(x1l1.t(0), x1l2.t(0), "L", BR)
f2.wire(x1n1.t(1), x1n2.t(1), "N", BL)
k1p = f2.add(KPUI, 150, 590, "", lpos=(-70, -10),
             texts=[(15, -12, "Finder 22.32.0.024.4320"), (15, -1, "2 NO 25 A, bobine au folio 5")])
f2.text(52, 576, "K1", 9, True); f2.text(72, 578, "(5-G2)", 7)
f2.wire(x1l1.t(1), k1p.t(0), "L", BR)
f2.wire(x1n1.t(1), k1p.t(2), "N", BL)
# sorties K1 : L' N' vers G1 (f3) et U1 (f7)
gL1, cL1 = report(f2, 60, 690, f3, 775, 110, "L' → G1")
gN1, cN1 = report(f2, 190, 690, f3, 805, 110, "N' → G1")
gL2, cL2 = report(f2, 100, 690, f7, 240, 110, "L' → U1")
gN2, cN2 = report(f2, 230, 690, f7, 270, 110, "N' → U1")
f2.wire(k1p.t(1), gL1.t(0), "L'", BR)
f2.wire(k1p.t(3), gN1.t(0), "N'", BL)
f2.wire(k1p.t(1), gL2.t(0), "L'", BR)
f2.wire(k1p.t(3), gN2.t(0), "N'", BL)
# L2/N2 (avant K1) vers G2
gL3, cL3 = report(f2, 380, 600, f3, 175, 110, "L → G2")
gN3, cN3 = report(f2, 440, 600, f3, 205, 110, "N → G2")
f2.wire(x1l2.t(1), gL3.t(0), "L", BR)
f2.wire(x1n2.t(1), gN3.t(0), "N", BL)
# Terre
pe = []
for i in range(9):
    pe.append(borne(f2, 500 + 75 * i, 300, "X1:PE%d" % (i + 1)))
f2.wire(xs0.t("PE"), pe[0].t(0), "PE", GN, "1,5 mm²")
for i in range(8):
    f2.wire(pe[i].t(0), pe[i + 1].t(0), "", GN)
f2.text(560, 330, "libre", 8); f2.text(1085, 330, "libre", 8)
g, cPE3 = report(f2, 650, 400, f3, 835, 110, "PE → G1"); f2.wire(pe[2].t(1), g.t(0), "PE", GN)
g, cPE4 = report(f2, 725, 400, f7, 300, 110, "PE → U1"); f2.wire(pe[3].t(1), g.t(0), "PE", GN)
for i, t1, t2 in ((4, "plaque", "(goujon)"), (5, "porte", "(tresse)"), (6, "châssis", "≥ 2,5 mm²")):
    t = f2.add(TERRE, 500 + 75 * i, 420, "", texts=[(-18, 10, t1), (-18, 20, t2)])
    f2.wire(pe[i].t(1), t.t(0), "PE", GN, "2,5 mm²" if i == 6 else "")
g, cPE8 = report(f2, 1025, 400, f3, 330, 470, "PE ↔ 0 V", ob=3, tb=(10, 6))
f2.wire(pe[7].t(1), g.t(0), "PE", GN)
f2.text(520, 190, "Terre (PE) : bornier X1:PE1…PE9, vert-jaune 1,5 mm² (2,5 mm² vers le châssis)", 9, True)
f2.text(520, 206, "PE1 arrivée · PE2 libre · PE3 G1 · PE4 U1 + blindage broche · PE5 plaque de montage", 8)
f2.text(520, 220, "PE6 porte · PE7 châssis · PE8 0 V 24 V (PELV, un seul point) · PE9 libre · barrette PE à part pour les blindages", 8)
f2.text(600, 540, "Notes", 9, True)
for k, s in enumerate([
        "• Fil 230 V : 1,5 mm², brun L, bleu N, vert-jaune PE. Le 230 V a sa propre goulotte.",
        "• G2 (24 V) est branchée AVANT K1 : PiBot, Raspberry Pi et capteurs restent alimentés pendant un AU.",
        "• G1 (36 V moteurs) et le variateur U1 sont APRÈS K1 : coupés par l'AU et par Arrêt.",
        "• G2 (HDR-60) est de classe II (double isolation) : pas de borne de terre. PE2 et PE9 restent libres.",
        "• K1 : 2 fils par borne de sortie (embouts doubles).",
        "• Pas de FI dans l'armoire : la prise doit être protégée par le FI 30 mA de la maison.",
        "• Tout le 230 V doit être contrôlé par un électricien avant la 1re mise sous tension (OIBT)."]):
    f2.text(600, 560 + 16 * k, s, 8)

# =============================================================== F3 ALIMENTATIONS
g2 = f3.add(G2, 220, 260, "G2", lpos=(-75, -55))
f3.wire(cL3.t(0), g2.t("L"), "L", BR)
f3.wire(cN3.t(0), g2.t("N"), "N", BL)
g1 = f3.add(G1, 820, 260, "G1", lpos=(-75, -55))
f3.wire(cL1.t(0), g1.t("L"), "L'", BR)
f3.wire(cN1.t(0), g1.t("N"), "N'", BL)
f3.wire(cPE3.t(0), g1.t("PE"), "PE", GN)
# X3 côté alim : +24 à gauche (X3:10, 1, 2), 0 V à droite (X3:11, 12, 20) ; renvois en dessous ;
# « échelle » E1/G3 tout en bas entre X3:10 et X3:20 : aucun croisement entre +24 et 0 V.
x3 = {}
for n, x in ((10, 100), (1, 160), (2, 220), (11, 300), (12, 360), (20, 420)):
    x3[n] = borne(f3, x, 400, "X3:%d" % n)
f3.wire(g2.t("+V"), x3[2].t(0), "+24", RD, "0,75 mm²")
f3.wire(g2.t("-V"), x3[11].t(0), "0V", DB, "0,75 mm²")
f3.wire(x3[2].t(0), x3[1].t(0), "", RD)
f3.wire(x3[1].t(0), x3[10].t(0), "", RD)
f3.wire(x3[11].t(0), x3[12].t(0), "", DB)
f3.wire(x3[12].t(0), x3[20].t(0), "", DB)
g, c24a = report(f3, 220, 470, f4, 200, 80, "+24 commande")
f3.wire(x3[2].t(1), g.t(0), "+24", RD)
g, c0a = report(f3, 360, 470, f4, 200, 690, "0 V bobines", ob=3, tb=(10, -26))
f3.wire(x3[12].t(1), g.t(0), "0V", DB)
g, c24b = report(f3, 160, 470, f5, 90, 90, "+24 PiBot/capteurs")
f3.wire(x3[1].t(1), g.t(0), "+24", RD)
g, c0b = report(f3, 300, 470, f5, 50, 90, "0 V PiBot/capteurs")
f3.wire(x3[11].t(1), g.t(0), "0V", DB)
f3.wire(cPE8.t(0), x3[11].t(1), "", GN)
b8 = f3.add(THERM, 180, 600, "", orient=3)   # repère et textes posés à plat ci-dessous (élément tourné)
f3.text(160, 616, "B8", 9, True); f3.text(160, 632, "thermostat NO ≈ 35 °C", 7)
e1 = f3.add(MOTDC, 300, 600, "", orient=3)
f3.text(286, 616, "E1", 9, True); f3.text(286, 632, "ventilateur LV 80", 7); f3.text(286, 642, "24 V DC 2,6 W + GV 80", 7)
f3.wire(x3[10].t(1), b8.t(1), "+24", RD)
f3.wire(b8.t(0), e1.t(0), "+24T", RD)
f3.wire(e1.t(1), x3[20].t(1), "0V", DB)
# X2 36 V
g, c36 = report(f3, 835, 400, f6, 60, 470, "+36 V moteurs")
f3.wire(g1.t("+V"), g.t(0), "+36", OR, "FD 810 2×1")
g, c036 = report(f3, 865, 400, f6, 100, 470, "0 V 36 V")
f3.wire(g1.t("-V"), g.t(0), "0V36", BK, "FD 810 2×1")
# Raspberry Pi A2  : G3 24 V → 5 V sur X3:10 / X3:20 (avec E1), USB vers A1, Ethernet vers X4
g3 = f3.add(G3, 560, 665, "G3", lpos=(-60, -55))
f3.wire(x3[10].t(1), g3.t("+Vin"), "+24", RD, "0,75 mm²")
f3.wire(x3[20].t(1), g3.t("-Vin"), "0V", DB, "0,75 mm²")
g, c5 = report(f3, 700, 650, fpi, 120, 90, "+5 V Pi A2", oa=0)
f3.wire(g3.t("+5V"), g.t(0), "+5", RD, "0,75 mm²")
g, c05 = report(f3, 700, 680, fpi, 80, 90, "0 V Pi A2", oa=0)
f3.wire(g3.t("0V"), g.t(0), "0V5", DB, "0,75 mm²")
gUSB, cUSB = report(fpi, 620, 200, f5, 220, 70, "USB A2 → A1", oa=3)
f3.text(800, 660, "Raspberry Pi A2, bouton S4, port X4 : folio 10.", 8, True)
f3.text(540, 490, "X3 : bornier 24 V (gris repéré = +24, bleu = 0 V, ponts FBS)", 9, True)
for k, s in enumerate([
        "+24 : X3:1…10 · 0 V : X3:11…20 · fil H05V-K 0,75 mm² rouge (+24) / noir (0 V)",
        "X3:3, 4, 13 et 14 sont dessinés au folio 6 (PiBot et capteurs).",
        "X3:10 / X3:20 : ventilateur E1 (via thermostat B8, NO, réglé ≈ 35 °C) + G3 (embouts doubles).",
        "0 V 24 V relié au PE en un seul point (X3:11 → X1:PE8) : TBTP/PELV.",
        "0 V 36 V (G1) : PAS relié au PE. 0 V 5 V (G3) : aucun fil vers le PE.",
        "G1 → X2 : FD 810 2×1. Régler G1 à 36 V à vide avant de brancher les moteurs."]):
    f3.text(540, 506 + 15 * k, s, 8)

# =============================================================== F4 COMMANDE 24 V
s0 = f4.add(AU, 200, 190, "S0", lpos=(-60, -10),
            texts=[(18, -12, "Arrêt d'urgence Pizzato ES AC31003"), (18, -1, "contact NF 11-12 (bloc livré)"), (18, 10, "pupitre (câble W5, folio 12)")])
f4.wire(c24a.t(0), s0.t(0), "+24", RD)
s2 = f4.add(BP_NF, 200, 300, "S2", lpos=(-60, -10),
            texts=[(18, -6, "Arrêt : Schneider XB5AA42, rouge, NF"), (18, 5, "pupitre : fin de séance (coupe moteurs + VFD)")])
f4.wire(s0.t(1), s2.t(0), "1", RD)
s1 = f4.add(BP_NO, 200, 420, "S1", lpos=(-60, -10),
            texts=[(-165, 6, "Marche : XB5AA31 vert, NO 13-14")])
ka1c = f4.add(KAUX, 340, 420, "", lpos=(15, -8), texts=[(15, 10, "bloc aux. Finder 022.33"), (15, 21, "NO 13-14 : auto-maintien")])
f4.wire(s2.t(1), s1.t(0), "", RD)
f4.text(355, 404, "K1", 9, True); f4.text(375, 406, "(5-G2)", 7)
f4.wire(s2.t(1), ka1c.t(0), "2", RD)
k1c = f4.add(BOB, 200, 560, "K1", lpos=(-60, -10), texts=[(-150, -30, "bobine K1 24 V (A1-A2)"), (40, -12, "4320 : bobine AC/DC, alimentée en 24 V DC (G2)"),
                    (40, -1, "varistance de protection intégrée (fiche Finder) :"), (40, 10, "ni diode, ni pont redresseur à ajouter")])
f4.wire(s1.t(1), k1c.t(0), "3", RD)
f4.wire(ka1c.t(1), s1.t(1), "3", RD)
f4.wire(k1c.t(1), c0a.t(0), "0V", DB)
k1c.links.append(k1p.uuid); k1p.links.append(k1c.uuid)
k1c.links.append(ka1c.uuid); ka1c.links.append(k1c.uuid)
s0b = f4.add(AU, 760, 300, "S0", lpos=(-60, -10),
             texts=[(18, -12, "2e contact NF 21-22"), (18, -1, "bloc Pizzato E2 CF01G2V1 ajouté"), (18, 10, "→ entrée AU de la PiBot, en série avec K1 23-24")])
g, cAUa = report(f4, 760, 190, f5, 660 + PX(7), 370, "S0:21 → A1 IN8", oa=3, ob=3, tb=(10, -26))
f4.wire(s0b.t(0), g.t(0), "AU1", VI)
k1d = f4.add(KAUX, 760, 420, "", lpos=(15, -8), texts=[(15, 10, "bloc aux. Finder 022.33"), (15, 21, "NO 23-24 : ouvert si K1 retombé")])
k1c.links.append(k1d.uuid); k1d.links.append(k1c.uuid)
f4.text(775, 404, "K1", 9, True); f4.text(795, 406, "(5-G2)", 7)   # repère écrit à la main : la réf. croisée auto de QET chevauche le repère
f4.wire(s0b.t(1), k1d.t(0), "AU2", VI)
g, cAUb = report(f4, 760, 500, f5, 660 + PX(9) + 40, 370, "K1:24 → A1 GND IN", ob=3, tb=(10, 6))
f4.wire(k1d.t(1), g.t(0), "0V", VI)
f4.text(430, 600, "Fonctionnement", 9, True)
for k, s in enumerate([
        "• Marche (S1) : K1 colle ; son contact auxiliaire 13-14 (bloc 022.33) shunte S1 (auto-maintien).",
        "• Arrêt (S2, fin de séance) ou AU (S0) : K1 retombe, G1 (36 V) et le variateur U1 sont coupés ;",
        "  K1 23-24 s'ouvre aussi : FluidNC voit l'entrée AU ouverte (alarme) et arrête le programme.",
        "  Il faut rappuyer sur Marche : pas de redémarrage seul au retour du secteur.",
        "• L'AU coupe toujours la bobine de K1 en direct (câblé), jamais seulement par logiciel.",
        "• La PiBot reste alimentée (G2 avant K1) : refaire un homing après Arrêt/AU.",
        "• Changement de fraise : sélecteur S3 (folio 8), pas S2 : moteurs tenus, zéro gardé.",
        "• S0, S1, S2, S3 et S4 sont dans le pupitre : fil par fil au folio 12. Tester l'AU au début de chaque séance."]):
    f4.text(430, 616 + 14 * k, s, 8)

# =============================================================== F5 PIBOT ENTREES
a1 = f5.add(PIB_IN, 660, 200, "A1", lpos=(-500, -80))
x3b = {}
x3b[3] = borne(f5, 90, 230, "X3:3", lp=(6, -14))
x3b[4] = borne(f5, 90, 310, "X3:4", lp=(6, -14))
x3b[14] = borne(f5, 50, 540, "X3:14", lp=(6, -14))
x3b[13] = borne(f5, 50, 640, "X3:13", lp=(6, -14))
f5.wire(c24b.t(0), x3b[3].t(0), "+24", RD)
f5.wire(c0b.t(0), x3b[14].t(0), "0V", DB)
f5.wire(x3b[3].t(1), a1.t("+24 V"), "+24", RD)
f5.wire(x3b[3].t(1), x3b[4].t(0), "", RD)
f5.wire(x3b[14].t(1), x3b[13].t(0), "", DB)
f5.wire(x3b[13].t(1), a1.t("GND"), "0V", DB)     # GND de la PiBot pris à l'armoire, jamais par la machine
j24 = pole(f5, PH, 150, 361, "J1:1", (-12, -20))
j0 = pole(f5, PH, 130, 585, "J1:2", (-12, -20))
f5.wire(x3b[4].t(1), j24.t("a"), "", RD)
f5.wire(x3b[14].t(1), j0.t("a"), "", DB)
noms = [("B1", "fin de|course X"), ("B2", "fin de|course Y1"), ("B3", "fin de|course Y2"),
        ("B4", "fin de|course Z"), ("B5", "réserve"), ("B6", "réserve")]
prev_p = prev_0 = None
for i, (lab, fn) in enumerate(noms):
    xin = PX(i) + 660                    # x de l'entrée INi
    xc = xin - 30                         # colonne du capteur
    bp = borne(f5, xc - 10, 390, "XJ")    # borne Wago dans le boîtier de jonction
    b = f5.add(CAPT, xc, 480, lab, lpos=(-45, -30), texts=[(14, 18 + 10 * k, t) for k, t in enumerate(fn.split("|"))])
    b0 = borne(f5, xc - 10, 560, "XJ")
    if i == 0:
        f5.wire(j24.t("m"), bp.t(0), "+24", RD)
        f5.wire(j0.t("m"), b0.t(1), "0V", DB)
    else:
        f5.wire(prev_p.t(0), bp.t(0), "", RD)
        f5.wire(prev_0.t(1), b0.t(1), "", DB)
    f5.wire(bp.t(1), b.t(0), "+24", RD)
    f5.wire(b.t(2), b0.t(0), "0V", DB)
    j = pole(f5, PV, xin, 310, "J1:%d" % (3 + i))
    f5.wire(j.t("m"), b.t(1), "", VI)
    f5.wire(a1.t("IN%d" % (i + 1)), j.t("a"), "IN%d" % (i + 1), VI)
    prev_p, prev_0 = bp, b0
xin7 = PX(6) + 660
palp = f5.add(BP_NO, xin7, 420, "B7", lpos=(10, -30), texts=[(10, -15, "palpeur de longueur d'outil"), (10, -4, "(contact sec, NO)")])
j = pole(f5, PV, xin7, 310, "J1:9")
f5.wire(a1.t("IN7"), j.t("a"), "IN7", VI)
f5.wire(j.t("m"), palp.t(0), "", VI)
f5.wire(prev_0.t(1), palp.t(1), "0V", DB)
f5.wire(cUSB.t(0), a1.t("USB"), "USB", VI)
f5.wire(cAUa.t(0), a1.t("IN8"), "AU1", VI)
f5.wire(cAUb.t(0), a1.t("GND IN"), "0V", VI)
xin9 = PX(8) + 660
s3b = f5.add(SEL, xin9 - 20, 540, "S3", lpos=(25, -40), texts=[(25, -26, "S3-2 sélecteur BROCHE"), (25, -15, "NO 23-24 (ZBE101)"), (25, 30, "→ safety_door_pin")])
f5.wire(a1.t("IN9"), s3b.t(0), "IN9", VI)
f5.wire(s3b.t(1), a1.t("GND IN"), "0V", VI)
# commande broche : A1 (folio 6) → renvois → U1 (folio 8), câble W1
cSP = []
for k, (tp, tv) in enumerate(zip(SP_TERMS, VFD_CTL)):
    xa = 660 + 270 + 60 * k
    g, c = report(f5, xa, 90, f7, 700 + 60 * k, 140, "U1 %s" % tv.strip(), oa=3)
    c.texts = [(10, 0, "A1 %s" % tp)]
    f5.wire(a1.t(tp), g.t(0), "FOR1" if k == 0 else tv.strip(), VI, "W1" if k == 0 else "")
    cSP.append(c)
f5.text(640, 50, "W1 : commande broche → variateur U1 (folio 8)", 8, True)
f5.text(40, 672, "Capteurs inductifs IWF12-04NO-L22 (M12, 24 V, JLCMC) : brun BN → +24, bleu BU → 0 V, noir BK → entrée. "
        "Ils DOIVENT être NPN (entrées PiBot pull-low, PNP non compatible) : tester au multimètre avant de câbler.", 8)
f5.text(40, 686, "XJ = boîtier de jonction sur la machine, J1 = prise 9 pôles (folio 13). IN10 : alarme des 4 moteurs (folio 12) → fault_pin. Antenne Wi-Fi hors du coffret (SMA).", 8)
f5.text(40, 700, "Palpeur, AU et S3-2 : contact entre IN et GND IN (0 V). AU NF (S0 21-22 + K1 23-24), fermé en marche : "
        "PAS de « :low » sur la pin (« :low » = contact NO qui se ferme).", 8)
f5.text(40, 714, "La coupure de puissance reste faite par K1. S3-2 → safety_door_pin : tester à vide (pause, puis spinup FluidNC au retour sur USINAGE).", 8)

# =============================================================== F6 MOTEURS
a1x = f6.add(PIB_AX, 640, 130, "A1", lpos=(-500, -60))
x2p = [borne(f6, 60, 535, "X2:1", lp=(6, -14)), borne(f6, 60, 562, "X2:2", lp=(6, -14))]
cALM = []
x20 = [borne(f6, 100, 595, "X2:6", lp=(6, -14)), borne(f6, 100, 635, "X2:7", lp=(6, -14))]
f6.wire(c36.t(0), x2p[0].t(0), "+36", OR)
f6.wire(c036.t(0), x20[0].t(0), "0V36", BK)
f6.wire(x2p[0].t(1), x2p[1].t(0), "", OR)
f6.wire(x20[0].t(1), x20[1].t(0), "", BK)
j36 = pole(f6, PH, 180, 579, "J3:1", (-12, -20))
j036 = pole(f6, PH, 180, 659, "J3:2", (-12, -20))
f6.wire(x2p[1].t(1), j36.t("a"), "", OR)
f6.wire(x20[1].t(1), j036.t("a"), "", BK)
pp = p0 = None
for gi, ax in enumerate(AXES):
    xg = -405 + 270 * gi + 640 + 30       # centre du groupe
    m = f6.add(ICL, xg + 20, 340, "M%d" % (gi + 2), lpos=(-90, -75),
               texts=[(-90, 50, "axe %s" % ax)])
    for k, (sig, pt, npole) in enumerate((("STEP", "PUL+", 1 + 2 * gi), ("DIR", "DIR+", 2 + 2 * gi), ("GND", "PUL-", 9 + gi // 2))):
        j = pole(f6, PV, xg - 30 + 20 * (3 if sig == "GND" else k), 225, "J2:%d" % npole, (-26, -5) if k == 0 else (5, -5))
        f6.wire(a1x.t("%s %s" % (ax, sig)), j.t("a"), "", VI)
        f6.wire(j.t("m"), m.t(pt), "", VI)
    f6.wire(m.t("PUL-"), m.t("DIR-"), "", VI)
    f6.wire(m.t("DIR-"), m.t("ALM-"), "", VI)
    g, c = report(f6, xg + 90, 470, fpu, 800 + 90 * gi, 130, "ALM+ M%d" % (gi + 2))
    f6.wire(m.t("ALM+"), g.t(0), "ALM%d" % (gi + 2), VI)
    cALM.append(c)
    bp = borne(f6, xg, 560, "XJ")
    b0 = borne(f6, xg + 40, 640, "XJ")
    f6.wire(m.t("+V"), bp.t(0), "+36", OR, "1 mm²")
    f6.wire(m.t("GND"), b0.t(0), "0V36", BK, "1 mm²")
    f6.wire(j36.t("m") if gi == 0 else pp.t(1), bp.t(1), "+36", OR)
    f6.wire(j036.t("m") if gi == 0 else p0.t(1), b0.t(1), "0V36", BK)
    pp, p0 = bp, b0
f6.text(40, 678, "XJ = boîtier de jonction, J2 = prise 12 pôles (signaux), J3 = prise 2 pôles (36 V) : folio 13. J3 : 6,7 A au plus (XDR-240E). Si G1 est une XDR-480E : une 2e prise 36 V.", 8)
f6.text(40, 692, "W3 alim moteurs : ÖLFLEX FD 810 2×1 mm². W4 signaux : UNITRONIC FD CY 5×0,34 blindé (STEP, DIR, GND, ALM+, 1 fil de réserve). EN de la PiBot et ENA± ne sont pas reliés.", 8)
f6.text(40, 706, "Entrées PUL et DIR en 5 V seulement (jamais 24 V). PUL-, DIR-, ALM- ensemble au GND, côté moteur. Cavalier VDD de la PiBot sur 5 V (3,3 V par défaut). À tester : moteur tenu sans ENA relié.", 8)

# =============================================================== F7 BROCHE
u1 = f7.add(VFD, 330, 330, "U1", lpos=(-130, -110))
f7.wire(cL2.t(0), u1.t("L"), "L'", BR)
f7.wire(cN2.t(0), u1.t("N"), "N'", BL)
f7.wire(cPE4.t(0), u1.t("PE"), "PE", GN)
m1 = f7.add(MOT3, 260, 600, "M1", lpos=(40, -25),
            texts=[(40, -8, "Broche 2,2 kW refroidie par air (3~, 0–400 Hz)"), (40, 4, "W2 : ÖLFLEX CHAIN 809 CY 4G1 blindé ≈ 5 m"),
                   (40, 16, "presse-étoupe CEM M20 laiton : blindage à 360° au PE")])
f7.wire(u1.t("U"), m1.t("U1"), "U", BK, "1 mm²")
f7.wire(u1.t("V"), m1.t("V1"), "V", BK, "1 mm²")
f7.wire(u1.t("W"), m1.t("W1"), "W", BK, "1 mm²")
f7.wire(u1.t("PE "), m1.t("PE"), "PE", GN, "1 mm²")
s3a = f7.add(SEL, 700 - 20, 250, "S3", lpos=(-130, -30), texts=[(-150, -16, "S3-1 sélecteur BROCHE"), (-150, -5, "XB5AD21, NO 13-14")])
f7.wire(cSP[0].t(0), s3a.t(0), "FOR1", VI, "W1")
f7.wire(s3a.t(1), u1.t("X4"), "FOR", VI)
s3a.links.append(s3b.uuid); s3b.links.append(s3a.uuid)
for k, tv in enumerate(VFD_CTL):
    if k:
        f7.wire(cSP[k].t(0), u1.t(tv), tv.strip(), VI)
f7.text(560, 50, "Commande broche depuis la PiBot A1 (folio 6, bornes en haut à droite) :", 9, True)
f7.text(560, 64, "RELAIS NO → FOR1 → S3-1 → FOR → X4 · RELAIS COM → COM · 0-10V → VL1 · GND 0-10V → COM (câble W1)", 8)
f7.text(560, 424, "MODÈLE DE U1 À CONFIRMER : lire l'étiquette AVANT de câbler.", 10, True, "#d00000")
f7.text(560, 440, "Bornes et réglages dessinés = notice du Vevor AT1-2200X (mêmes cotes). Autre modèle = autres bornes : corriger ce folio.", 8)
f7.text(560, 480, "Câble W1 : UNITRONIC FD CY 5×0,34 blindé (chute de W4) ≤ 1 m, blindage au PE côté variateur seulement.", 8)
f7.text(560, 496, "FOR1 (relais) → S3-1 → FOR. X4-COM fermé = marche avant ; VL1-COM = consigne de vitesse 0–10 V.", 8)
f7.text(560, 512, "Arrêt broche : M5 via la PiBot (logiciel) + S3 sur OUTIL (FOR coupé en dur, FluidNC en pause « porte »).", 8)
f7.text(560, 544, "S3 = Schneider XB5AD21 (2 positions fixes, 1 NO) + ZBE101 (2e NO), pupitre : USINAGE = fermé, OUTIL = ouvert.", 8)
f7.text(560, 560, "Ne pas couper K1 à chaque fraise (coupures répétées du variateur) : le rouge S2 sert à la fin de séance.", 8)
f7.text(560, 528, "Couper Q0 et attendre 5 min (condensateurs du variateur) avant d'ouvrir.", 8)
f7.text(560, 608, "Prise de la broche (J4) : choix en attente. Harting Han 6B : 1 = U, 2 = V, 3 = W, 5 = blindage, PE = vert-jaune.", 8)
f7.text(560, 624, "Sans prise : câble continu et presse-étoupe CEM M20.", 8)
f7.text(560, 576, "Avant de relier U1 à la PiBot, tout débranché du secteur : à l'ohmmètre, COM ne doit pas être relié à L, N, U, V ou W.", 8)

# =============================================================== F8 BORNIERS
rows8 = [
    ("Bornier", "Borne", "Potentiel", "Origine", "Destination", "Folio"),
    ("X1", "L1", "L", "F1", "K1 (pôle 1) · pont vers L2", "2"),
    ("X1", "L2", "L", "pont L1", "G2 L (avant K1) ", "2→3"),
    ("X1", "N1", "N", "F1", "K1 (pôle 2) · pont vers N2", "2"),
    ("X1", "N2", "N", "pont N1", "G2 N (avant K1) ", "2→3"),
    ("X1", "PE1", "PE", "embase C14", "barre PE", "2"),
    ("X1", "PE2", "PE", "barre PE", "libre (G2 : classe II, pas de PE)", "2"),
    ("X1", "PE3", "PE", "barre PE", "G1", "2→3"),
    ("X1", "PE4", "PE", "barre PE", "U1 + blindage broche", "2→7"),
    ("X1", "PE5", "PE", "barre PE", "plaque de montage", "2"),
    ("X1", "PE6", "PE", "barre PE", "porte (tresse)", "2"),
    ("X1", "PE7", "PE", "barre PE", "châssis machine 2,5 mm²", "2"),
    ("X1", "PE8", "PE", "barre PE", "0 V 24 V (X3:11)", "2→3"),
    ("X1", "PE9", "PE", "barre PE", "libre", "2"),
    ("X2", "1", "+36", "G1 +V", "pont X2:2…5", "3→6"),
    ("X2", "2", "+36", "pont", "prise J3:1 → XJ → M2…M5 +V", "6, 12"),
    ("X2", "3…5", "+36", "pont", "libres", ""),
    ("X2", "6", "0V36", "G1 −V", "pont X2:7…10", "3→6"),
    ("X2", "7", "0V36", "pont", "prise J3:2 → XJ → M2…M5 GND", "6, 12"),
    ("X2", "8…10", "0V36", "pont", "libres", ""),
    ("X3", "1", "+24", "G2 +V", "A1 +24 V (via X3:3), ponts", "3"),
    ("X3", "2", "+24", "pont", "S0 (circuit de commande)", "3→4"),
    ("X3", "3", "+24", "X3:1", "A1 +24 V, pont X3:4…9", "5"),
    ("X3", "4", "+24", "pont", "prise J1:1 → XJ → B1…B6 brun", "5, 12"),
    ("X3", "5…9", "+24", "pont", "libres", ""),
    ("X3", "10", "+24", "pont", "B8 → E1 ventilateur + · G3 +Vin", "3"),
    ("X3", "11", "0V", "G2 −V", "A1 GND (via X3:13), X1:PE8", "3"),
    ("X3", "12", "0V", "pont", "bobine K1 (A2)", "3→4"),
    ("X3", "13", "0V", "X3:11", "A1 GND, pont X3:14…19", "5"),
    ("X3", "14", "0V", "pont", "prise J1:2 → XJ → B1…B6 bleu, B7", "5, 12"),
    ("X3", "15…19", "0V", "pont", "libres", ""),
    ("X3", "20", "0V", "pont", "E1 ventilateur − · G3 −Vin", "3"),
    ("X3", "21", "+24", "fil depuis X3:10", "K2 A2+ (LED de S4)", "9"),
    ("X3", "22", "0V", "fil depuis X3:20", "câble W5 (S3-2, LED H4)", "9"),
]
cols8 = [40, 120, 190, 280, 420, 700]
for r, row in enumerate(rows8):
    for c, s in enumerate(row):
        f8.text(cols8[c], 60 + 19 * r, shift(s) if (c == 5 and r) else s, 9, bold=(r == 0))
f8.text(760, 60, "Matériel des borniers", 9, True)
for k, s in enumerate([
        "Borniers push-in PT2.5 sur rail DIN 35 mm :",
        "gris (L), bleu (N et 0 V), vert-jaune PT2.5-PE (terre).",
        "Ponts FBS10-5 coupés à la longueur, couvercles d'extrémité,",
        "butées E/UK aux deux bouts de chaque rangée.",
        "Embouts sertis sur tous les fils souples.",
        "Repérer chaque fil aux deux bouts (n° de potentiel).",
        "",
        "X1 13 + X2 10 + X3 22 bornes (X3:21/22 : folio 10).",
        "Pas de bornier X7 : les alarmes se réunissent dans XJ (folio 13).",
        "X4 : traversée RJ45 du flanc (folio 10).",
        "Pas de borniers rouges : repérer les + avec les étiquettes."]):
    f8.text(760, 82 + 16 * k, s, 8)

# =============================================================== F10 RASPBERRY PI A2 (S4, K2, X4)
fpi.text(180, 50, "Raspberry Pi A2 : alimentation 5 V, liaison PiBot, réseau X4, bouton S4", 11, True)
fpi.text(180, 66, "Le bouton bleu S4 allume et éteint le Pi. En pointillés : R1, seulement si besoin.", 9, color="#1565c0")
a2 = fpi.add(A2, 400, 300, "A2", lpos=(-120, -100))
fpi.wire(c5.t(0), a2.t("5V"), "+5", RD, "0,75 mm²")
fpi.wire(c05.t(0), a2.t("GND"), "0V5", DB, "0,75 mm²")
fpi.wire(a2.t("USB1"), gUSB.t(0), "USB", VI, "USB-A → USB-C (port CP2102)")
x4 = fpi.add(X4, 800, 280, "X4", lpos=(-35, -40), texts=[(-35, 30, "Neutrik NE8FDX-P6")])
fpi.wire(a2.t("ETH"), x4.t("int."), "ETH", VI, "patch 0,5 m")
# S4 : contact NO du poussoir lumineux entre GPIO3 et GND (3,3 V)
s4 = fpi.add(BP_NO, 310, 500, "S4", lpos=(-60, -10),
             texts=[(-190, 8, "Marche/arrêt Pi : XB5AW36B55, NO 13-14"), (-190, 20, "3 s = éteindre · court = allumer")])
fpi.wire(a2.t("GPIO3 (5)"), s4.t(0), "", BK)
fpi.wire(s4.t(1), a2.t("GND (6)"), "", BK)
# K2 : relais statique 3,3 V → 24 V pour la LED H4 du bouton S4
k2 = fpi.add(K2, 600, 560, "K2", lpos=(-80, -62))
fpi.wire(a2.t("GPIO17 (11)"), k2.t("A3+"), "", BK)
fpi.wire(a2.t("GND (9)"), k2.t("A4−"), "", BK)
x321 = borne(fpi, 760, 460, "X3:21", lp=(8, -14))
fpi.text(772, 476, "+24 : pont par fil depuis X3:10 (folio 4)", 7)
x322 = borne(fpi, 1000, 710, "X3:22", lp=(8, -14))
fpi.text(1060, 705, "0 V : fil depuis X3:20", 7)
fpi.wire(x321.t(1), k2.t("A2+"), "+24", RD)
h4 = fpi.add(LAMP, 860, 630, "H4", lpos=(-40, -10), texts=[(-125, 6, "LED 24 V de S4 (X1-X2)")])
r1 = fpi.add(RES, 940, 630, "R1", lpos=(14, -10), texts=[(14, 4, "2,2 kΩ 1 W"), (14, 16, "si besoin")])
fpi.wire(k2.t("A1−"), h4.t(0), "S4L", RD)
fpi.wire(h4.t(0), r1.t(0), "", RD, dash=True)
fpi.wire(h4.t(1), x322.t(0), "0V", DB)
fpi.wire(r1.t(1), x322.t(0), "", DB, dash=True)
for k, line in enumerate([
        "S4 : poussoir lumineux Schneider XB5AW36B55 (bleu), LED 24 V intégrée = H4.",
        "Contact NO entre GPIO3 (broche 5) et GND (broche 6) : 3,3 V, jamais de 24 V.",
        "config.txt : dtoverlay=gpio-shutdown,debounce=3000 (appui 3 s = arrêt).",
        "Pi éteint (Q0 sur ON) : appui court sur S4 = il s'allume.",
        "K2 : SSR-41FDD (AliExpress), commande 3–32 V DC (3,3 V OK).",
        "GPIO17 (broche 11) : LED d'état, service pi-led (electronique/raspberry_pi/).",
        "lent = démarrage · fixe = prêt · rapide = arrêt en cours · éteint = arrêté.",
        "R1 : seulement si la LED luit faiblement K2 ouvert (fuite du SSR).",
        "X3:21 / X3:22 : 2 bornes PT2.5 de plus au bout de X3.",
        "X4 : traversée RJ45 Neutrik NE8FDX-P6, le laptop se branche là.",
        "X4 : trou Ø 24 + 2 × M3, capot SCDX + joint SCDP-FX (IP65 fermé)."]):
    fpi.text(770, 70 + 15 * k, line, 8)

# =============================================================== F9 NOMENCLATURE
rows9 = [
    ("Repère", "Qté", "Désignation", "Référence", "Fournisseur", "Folio"),
    ("X0", "1", "Embase secteur C14 10 A + cordon T12→C13", "TRU TC-10088384 · Value 19.99.1220", "Conrad", "2"),
    ("Q0", "1", "Interrupteur général 20 A, rouge/jaune", "TRU COMPONENTS TC-LW26-20", "Conrad", "2"),
    ("F1", "1", "Disjoncteur C10 1P+N", "à choisir", "Jumbo / Galaxus", "2"),
    ("K1", "1", "Contacteur 2 NO 25 A, bobine 24 V", "Finder 22.32.0.024.4320", "Conrad", "2, 4"),
    ("K1", "1", "Bloc auxiliaire 2 NO (auto-maintien + info PiBot)", "Finder 022.33", "Conrad", "4"),
    ("S0", "1", "Arrêt d'urgence en boîtier, 1 NF + 2e bloc NF", "Pizzato ES AC31003 + E2 CF01G2V1", "Conrad", "4"),
    ("S1", "1", "Bouton Marche vert, 1 NO", "Schneider XB5AA31", "Conrad", "4"),
    ("S2", "1", "Bouton Arrêt rouge, 1 NF", "Schneider XB5AA42", "Conrad", "4"),
    ("S3", "1", "Sélecteur BROCHE 2 positions fixes, 2 NO", "Schneider XB5AD21 + ZBE101", "Conrad", "5, 7"),
    ("G1", "1", "Alimentation 36 V 6,66 A rail DIN", "Mean Well XDR-240E-36", "Conrad", "3"),
    ("G2", "1", "Alimentation 24 V 60 W rail DIN", "Mean Well HDR-60-24", "Conrad", "3"),
    ("G3", "1", "Convertisseur 24 V → 5 V 3 A isolé (alim du Pi)", "Mean Well DDR-15G-5", "Conrad", "3"),
    ("B8", "1", "Thermostat d'armoire 1 NO (ferme à chaud)", "TRU COMPONENTS TC-NTL42-F01-NO", "Conrad 3594056", "3"),
    ("E1", "1", "Ventilateur à filtre 24 V + grille de sortie", "Elmeko LV 80 24 V DC + GV 80", "Conrad", "3"),
    ("A1", "1", "Contrôleur CNC FluidNC", "PiBot V5.88 Ultra (kit)", "PiBot", "5, 6, 7"),
    ("A2", "1", "Raspberry Pi 4 (serveur interface) + support DIN", "Pi de jéjé · Joy-it RB-DIN-Rail", "Conrad", "9"),
    ("U1", "1", "Variateur 2,2 kW 230 V mono", "Vevor AT1-2200X (modèle à confirmer sur l'étiquette)", "Vevor", "7"),
    ("M1", "1", "Broche 2,2 kW refroidie par air", "carrée, pas 35 mm (à valider)", "eBay.de (à valider)", "7"),
    ("M2…M5", "4", "Moteur pas à pas + driver intégré", "Leadshine iCL57-23", "JLCMC", "6"),
    ("B1…B6", "6", "Capteurs inductifs M12 24 V", "IWF12-04NO-L22 (NPN obligatoire)", "JLCMC", "5"),
    ("B7", "1", "Palpeur de longueur d'outil", "à choisir", "", "5"),
    ("X1", "13", "Bornier 230 V + PE", "PT2.5 gris/bleu/PE", "AliExpress", "2, 8"),
    ("X2", "10", "Bornier 36 V", "PT2.5", "AliExpress", "6, 8"),
    ("X3", "22", "Bornier 24 V", "PT2.5", "AliExpress", "3, 5, 8, 9"),
    ("X4", "1", "Traversée RJ45 Cat6 + patch 0,5 m", "Neutrik NE8FDX-P6 · Digitus DK-1632-A-005S", "Conrad 1419447, 3409838", "9"),
    ("S4/H4", "1", "Poussoir lumineux marche/arrêt du Pi, LED 24 V", "Schneider XB5AW36B55 (bleu, 1 NO + 1 NF)", "Conrad 3757293", "9"),
    ("K2", "1", "Relais statique 3,3 V → 24 V (LED de S4)", "LCTC SSR-41FDD + socle 41F-1Z-DD", "AliExpress", "9"),
    ("R1", "1", "OPTION : résistance de fuite de K2, si besoin", "2,2 kΩ 1 W", "Conrad", "9"),
    ("W1", "1", "Câble commande variateur U1, ≤ 1 m", "UNITRONIC FD CY 5×0,34 blindé (chute de W4)", "Conrad 609288", "5, 7"),
    ("W2", "1", "Câble broche, 5 m", "Lapp ÖLFLEX CHAIN 809 CY 4G1", "Conrad", "7"),
    ("W3", "4", "Câbles alimentation moteurs (un par axe)", "ÖLFLEX FD 810 2×1", "Conrad", "6"),
    ("W4", "4", "Câbles signaux moteurs + alarme", "UNITRONIC FD CY 5×0,34 blindé (27443/1)", "Conrad 609288", "6, 12"),
    ("W5", "1", "Câble du pupitre", "ÖLFLEX CLASSIC 110 18G0,5", "Conrad 600185", "11"),
    ("XJ", "1", "Boîtier de jonction 200×120×90 IP66 + bornes", "BOX4U 5U330700 · Wago 221-415, 221-412", "Conrad 2266418", "12"),
    ("J1", "1", "Prise 9 pôles capteurs + palpeur", "Weipu SP2110/P9II + SP2112/S9", "Conrad 736811, 739058", "5, 12"),
    ("J2", "1", "Prise 12 pôles signaux moteurs", "Weipu SP2110/P12II + SP2112/S12", "Conrad 736847, 739088", "6, 12"),
    ("J3", "1", "Prise 2 pôles 36 V moteurs", "Weipu SP2110/P2I + SP2112/S2", "Conrad 736559, 738454", "6, 12"),
    ("W6, W7", "2", "Câbles XJ → J1 et XJ → J2, ≈ 1,5 m", "ÖLFLEX 110 18G0,5 · LiYCY 14×0,34", "Conrad 600185, 602193", "12"),
]
cols9 = [40, 100, 150, 450, 790, 960]
for r, row in enumerate(rows9):
    for c, s in enumerate(row):
        f9.text(cols9[c], 46 + 16 * r, shift(s) if (c == 5 and r) else s, 9, bold=(r == 0))
f9.text(40, 708, "Coffret : Schneider Spacial S3D NSYS3D7525P 700×500×250 avec plaque 450×650. Références et prix : achats/liste_achat_v2.md.", 8)

# =============================================================== F12 PUPITRE + ALARMES
fpu.text(40, 50, "Câble W5 du pupitre : ÖLFLEX CLASSIC 110 18G0,5 (fils numérotés)", 11, True)
fpu.text(40, 66, "Dessin des contacts : folios 5, 6, 8 et 10. Ici, seulement où va chaque fil du câble.", 8)
rows12 = [
    ("Fil", "Repère", "Dans le pupitre", "Dans l'armoire", "Folio"),
    ("1", "+24", "S0 : 11", "X3:2", "4"),
    ("2", "2", "S2 sortie + S1 : 13", "K1 aux. : 13", "4"),
    ("3", "3", "S1 : 14", "K1 aux. : 14, pont vers A1", "4"),
    ("4", "AU1", "S0 : 21", "PiBot IN8", "4, 5"),
    ("5", "AU2", "S0 : 22", "K1 aux. : 23", "4"),
    ("6", "IN9", "S3-2 : 23", "PiBot IN9", "5"),
    ("7", "0V", "S3-2 : 24 + H4 (−)", "X3:22", "5, 9"),
    ("8", "FOR1", "S3-1 : 13", "PiBot RELAIS NO", "7"),
    ("9", "FOR", "S3-1 : 14", "U1 : X4", "7"),
    ("10", "GPIO3", "S4 : 13", "A2 Pi, broche 5", "9"),
    ("11", "GND Pi", "S4 : 14", "A2 Pi, broche 6", "9"),
    ("12", "S4L", "H4 (+)", "K2 : A1−", "9"),
    ("13…17", "—", "réserve", "réserve, isoler les bouts", ""),
    ("vert-jaune", "—", "libre (boîte en plastique)", "libre, jamais comme signal", ""),
]
cols12 = [40, 115, 180, 370, 570]
for r, row in enumerate(rows12):
    for c, t in enumerate(row):
        fpu.text(cols12[c], 100 + 20 * r, shift(t) if (c == 4 and r) else t, 9, bold=(r == 0))
fpu.text(40, 425, "Ponts à faire dans le pupitre", 9, True)
for k, t in enumerate(["• S0 : 12 → S2 entrée (fil 1 du folio 5).",
                       "• S2 sortie → S1 : 13 (repère 2) et S3-2 : 24 → H4 (−) (repère 0V).",
                       "Les numéros gravés sur les contacts priment : S0 et S2 = NF, S1, S3 et S4 = NO.",
                       "Un presse-étoupe M20 à chaque bout. Pas de 230 V dans ce câble ni dans le pupitre.",
                       "Câble abîmé : +24 et 3 pourraient se toucher et l'AU ne couperait plus K1.",
                       "Le protéger, et tester l'AU au début de chaque séance."]):
    fpu.text(40, 442 + 15 * k, t, 8)
fpu.text(700, 50, "Alarmes des 4 moteurs iCL57 → PiBot IN10", 11, True)
fpu.text(700, 66, "Un moteur en défaut se met en roue libre : FluidNC doit tout arrêter.", 8)
xja = [borne(fpu, 800 + 90 * k, 225, "XJ") for k in range(4)]
for k in range(4):
    fpu.wire(cALM[k].t(0), xja[k].t(0), "ALM%d" % (k + 2), VI)
    if k:
        fpu.wire(xja[k - 1].t(1), xja[k].t(1), "", VI)
gAL, cAL = report(fpu, 800, 330, f5, 600, 70, "ALM → A1 IN10")
j = pole(fpu, PV, 800, 280, "J2:11")
fpu.wire(xja[0].t(1), j.t("a"), "", VI)
fpu.wire(j.t("m"), gAL.t(0), "IN10", VI)
f5.wire(cAL.t(0), a1.t("IN10"), "IN10", VI)
fpu.text(700, 425, "À tester avant de relier ALM : la notice ne dit pas le sens de ALM", 9, True)
for k, t in enumerate(["Un moteur sous 36 V sans défaut, fils ALM en l'air, ohmmètre : rouge sur ALM+, noir sur ALM-.",
                       "• ALM ouvert au repos (se ferme en défaut) : câbler comme dessiné, les 4 ALM+ ensemble.",
                       "   FluidNC : fault_pin sur IN10 avec « :low ».",
                       "• ALM fermé au repos (s'ouvre en défaut) : câbler les 4 en SÉRIE, pas ensemble :",
                       "   le 5e fil du câble sert alors pour ALM-, séparé du GND côté moteur.",
                       "   J2:11 → M2 → M3 → M4 → M5 → GND, tout dans XJ ; fault_pin sans « :low ».",
                       "Contrôle final : un défaut simulé (fil ALM ponté ou ouvert) doit donner une alarme FluidNC.",
                       "ALM : 24 V et 30 mA au maximum (≈ 10 mA ici). Réunis dans une Wago du boîtier XJ."]):
    fpu.text(700, 442 + 15 * k, t, 8)

# =============================================================== F13 BOITIER XJ + PRISES
fbx.text(40, 50, "Débrancher la machine : boîtier de jonction XJ (sur la machine) et 3 prises vers l'armoire", 11, True)
fbx.text(40, 66, "Fiches mâles au bout des câbles de la machine, embases femelles sur l'armoire. Nombre de pôles différent : impossible de croiser.", 8)


def tab(x, y, title, rows, cols):
    fbx.text(x, y, title, 9, True)
    for r, row in enumerate(rows):
        for c, t in enumerate(row):
            fbx.text(x + cols[c], y + 18 + 16 * r, t, 8, bold=(r == 0))


tab(40, 95, "J1 : capteurs + palpeur, 9 pôles, câble W6 18G0,5 (n° du fil = n° du pôle)", [
    ("Pôle", "Repère", "Armoire", "Dans XJ"),
    ("1", "+24", "X3:4", "brun de B1…B6"),
    ("2", "0V", "X3:14", "bleu de B1…B6, retour de B7")]
    + [(str(2 + i), "IN%d" % i, "PiBot IN%d" % i, "noir de B%d%s" % (i, d)) for i, d in
       ((1, " (X)"), (2, " (Y1)"), (3, " (Y2)"), (4, " (Z)"), (5, " (réserve)"), (6, " (réserve)"))]
    + [("9", "IN7", "PiBot IN7", "palpeur B7")], [0, 45, 110, 250])
tab(40, 300, "J2 : signaux des 4 moteurs, 12 pôles, câble W7 LiYCY 14×0,34 blindé (2 fils libres)", [
    ("Pôle", "Repère", "Armoire", "Dans XJ")]
    + [(str(1 + 2 * g + k), "%s.%s" % (a, n), "PiBot %s %s" % (a, n), "%s de M%d" % (q, g + 2))
       for g, a in enumerate(AXES) for k, (n, q) in enumerate((("STEP", "PUL+"), ("DIR", "DIR+")))]
    + [("9", "GND", "PiBot GND X + Y1", "GND commun des 4 moteurs"), ("10", "GND", "PiBot GND Y2 + Z", "GND commun (même borne)"),
       ("11", "ALM", "PiBot IN10", "ALM+ des 4 moteurs"), ("12", "BL", "barrette PE blindages", "blindages W4 + W7")], [0, 45, 110, 250])
tab(40, 550, "J3 : 36 V des 4 moteurs, 2 pôles, câble ÖLFLEX FD 810 2×1", [
    ("Pôle", "Repère", "Armoire", "Dans XJ"), ("1", "+36", "X2:2", "+V de M2…M5"), ("2", "0V36", "X2:7", "GND de M2…M5")], [0, 45, 110, 250])
fbx.text(560, 95, "Boîtier XJ : BOX4U 200 × 120 × 90, à plat contre la traverse arrière, côté chaîne Y", 9, True)
for k, t in enumerate([
        "Bornes Wago 221-415 (5 fils), 2 bornes reliées par un bout de fil quand il y a plus de 5 fils :",
        "   +24 : 2 bornes · 0V : 2 bornes · GND signaux : 2 bornes · +36 : 1 · 0V36 : 1 · ALM : 1 · blindages : 1.",
        "Bornes 221-412 (2 fils) : IN1…IN7 (7) et PUL/DIR des 4 moteurs (8).",
        "Le 36 V d'un côté du boîtier, capteurs et signaux de l'autre.",
        "0V (24 V), 0V36 et GND signaux ne se touchent pas dans le boîtier.",
        "Presse-étoupes M16 (15) : 4 × 36 V moteurs, 1 × 36 V vers J3, 4 × signaux, câble W7, 4 capteurs, 1 palpeur.",
        "   M20 (1) : câble W6. Capteurs montés : X, Y1, Y2, Z ; B5 et B6 plus tard.",
        "Blindages : reliés entre eux dans XJ, à la terre par J2:12 côté armoire SEULEMENT.",
        "Côté armoire : GND X + Y1 et GND Y2 + Z réunis par une 221-415 chacun avant J2:9 et J2:10."]):
    fbx.text(560, 115 + 16 * k, t, 8)
fbx.text(560, 285, "Terre de la machine (X1:PE7)", 9, True)
for k, t in enumerate(["Hors des prises : cosse à œillet sur un boulon M6 (rondelle éventail, métal gratté).",
                       "La dernière à débrancher, la première à rebrancher."]):
    fbx.text(560, 305 + 16 * k, t, 8)
fbx.text(560, 355, "Règles", 9, True)
for k, t in enumerate([
        "1. JAMAIS débrancher sous tension : Q0 sur OFF, cordon 230 V retiré, attendre 5 min.",
        "2. Étiqueter la fiche et l'embase.",
        "3. Premier essai, moteurs découplés : chaque moteur doit tenir sans le fil ENA (sinon relier ENA selon la notice).",
        "4. Après chaque rebranchement, avant le homing : métal devant chaque capteur, l'entrée doit changer.",
        "   Un capteur NO débranché ne se signale pas : l'axe irait en butée. Même test pour le palpeur.",
        "5. Contrôle à l'ohmmètre avant la 1re mise sous tension : aucun pont entre pôles, sauf J2:9 et J2:10 (GND)."]):
    fbx.text(560, 375 + 16 * k, t, 8)
fbx.text(560, 490, "J4, broche : choix en attente (folio 8). Pupitre W5 et 230 V : pas de prise en plus.", 8, True)
fbx.text(560, 506, "Si G1 = XDR-480E-36 : ajouter une 2e prise 2 pôles et partager les moteurs (X + Y1, Y2 + Z).", 8)

# =============================================================== F1 PAGE DE GARDE
f1.text(60, 80, "Armoire électrique — CNC Teys Cocset (fork jeremysugnaux/open-source-cnc)", 16, True)
f1.text(60, 110, "Schéma QElectroTech du 22 décembre 2026 (rév. J : boîtier de jonction et prises entre armoire et machine).", 9)
f1.text(60, 126, "Repères identiques au plan d'implantation. Schéma de principe, non certifié.", 9)
f1.text(60, 152, "Sommaire", 11, True)
for k, s in enumerate([
        "1  Page de garde, sommaire, points à vérifier", "2  Synthèse : vue d'ensemble sur une page", "3  Puissance 230 V : X0, Q0, F1, X1 (L1 L2 N1 N2), K1, terre PE1…PE9",
        "4  Alimentations G2 (24 V), G1 (36 V), G3 (5 V), ventilateur E1 + thermostat B8, bornier X3", "5  Commande 24 V : S0 (AU), S2 (Arrêt), S1 (Marche), K1 + bloc 022.33",
        "6  PiBot A1 : alimentation, entrées, capteurs B1…B6, palpeur B7, sortie broche", "7  Moteurs pas à pas M2…M5 (iCL57-23), bornier X2",
        "8  Broche M1, variateur U1, commande W1, sélecteur broche S3", "9  Borniers X1, X2, X3",
        "10  Raspberry Pi A2, traversée réseau X4, bouton bleu S4 et sa LED (K2, H4, R1)", "11  Nomenclature", "12  Pupitre de boutons (câble W5) et alarmes moteurs", "13  Boîtier de jonction XJ et prises J1, J2, J3"]):
    f1.text(70, 170 + 15 * k, s, 9)
f1.text(60, 374, "Points incertains à vérifier avant de câbler", 11, True)
for k, s in enumerate([
        "1. Brochage PiBot V5.88 Ultra : sérigraphie des entrées (GPIO), bornes 0–10 V, carte relais du kit, connecteurs des sorties drivers.",
        "    Wiki PiBot (pinout V5.88) : entrées pull-low vers GND, NPN seulement, cavalier SW-VCC sur Vmot-Main (24 V), cavalier VDD des sorties drivers sur 5 V.",
        "2. Variateur U1 : bornes (X4, COM, VL1) et réglages (P10, P11, P65) = Vevor AT1-2200X. Modèle à confirmer sur l'étiquette avant de câbler.",
        "3. Capteurs IWF12-04NO-L22 : doivent être NPN (PNP non compatible PiBot) ; iCL57-23 : entrées 5 V seulement ; logique de ENA et sens de ALM à tester (folio 12).",
        "4. Marquage des bornes de puissance du Finder 22.32 et repères 11-12 / 21-22 du Pizzato : suivre les étiquettes.",
        "5. F1 est dessiné avec un symbole 2 pôles de la collection standard ; le disjoncteur réel est un 1P+N (N coupé, non protégé).",
        "6. Après Arrêt/AU, l'axe Z n'a plus de couple : vérifier qu'il ne descend pas seul (vis 16×5).",
        "7. AU NF (S0 21-22 + K1 23-24) : PAS de « :low » dans FluidNC (contact fermé = entrée basse = normal) ; la coupure de puissance reste faite par K1.",
        "8. S3-2 → safety_door_pin : tester à vide (pause, puis spinup de la broche par FluidNC au retour sur USINAGE) avant le premier usinage.",
        "9. X0 C14 10 A / F1 C10 : justes si le VFD tire 2,2 kW à fond. Lire le courant sur la plaque de U1 ; au-delà de 10 A : C20 16 A, F1 C16, prise 16 A.",
        "10. K1 23-24 : courant d'entrée PiBot (≈ 10 mA) sous le minimum Finder (1 W). Si fausses alarmes AU : 470 Ω 3 W entre +24 et IN8."]):
    f1.text(70, 393 + 15 * k, s, 8)
f1.text(60, 570, "Sécurité", 11, True)
for k, s in enumerate([
        "• L'arrêt d'urgence coupe toujours la bobine de K1 en direct (câblage en dur).",
        "• Tout le câblage 230 V doit être contrôlé par un électricien avant la première mise sous tension (OIBT : isolement, continuité PE).",
        "• Pas de FI dans l'armoire : la prise doit être protégée par le FI 30 mA de la maison. S'il déclenche à cause du variateur, prévoir un FI type F ou B.",
        "• Couper Q0 et attendre 5 minutes avant d'ouvrir l'armoire."]):
    f1.text(70, 592 + 16 * k, s, 8)
f1.text(60, 670, "Couleurs des fils : brun L · bleu N · vert-jaune PE · rouge +24 V · noir 0 V · orange +36 V · violet signaux · noir U V W broche", 8)

exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "synthese.py"), encoding="utf-8").read())
P.diagrams.remove(f0)
P.diagrams.insert(1, f0)
P.write(sys.argv[1], INFO)
print("ok", sys.argv[1])
