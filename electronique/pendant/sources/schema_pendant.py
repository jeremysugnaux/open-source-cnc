# Schéma de principe du pendant FluidNC maison (rév. A)
# usage : python3 schema_pendant.py sortie.svg
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

W, H = 1900, 1180
s = S(W, H)
RD = "#c62828"; BL = "#1565c0"; GN = "#2e7d32"; OR = "#ef6c00"; PU = "#6a1b9a"; GY = "#555"; BK = "#222"

s.text(20, 36, "Pendant FluidNC maison — schéma de principe rév. A", 24, bold=True)
s.text(20, 60, "9 déc. 2026 · CYD capacitif Guition JC2432W328C + firmware FluidDial (GPL-3) · liaison UART filaire vers PiBot V5.88 Ultra · AU câblé en dur dans la chaîne K1", 14, fill=GY)


def box(x, y, w, h, title, lines=(), fill="#fff", tc=BK, size=12, stroke="#333"):
    s.rect(x, y, w, h, fill=fill, stroke=stroke)
    s.text(x + w / 2, y + 20, title, 14, anchor="middle", bold=True, fill=tc)
    s.lines(x + 10, y + 40, list(lines), size)


def wire(pts, c, sw=2.5, dash=None):
    s.pl(pts, c, sw, dash)


def lab(x, y, t, c, anchor="start", size=11):
    s.text(x, y, t, size, anchor=anchor, bold=True, fill=c)


# --- zones
s.rect(15, 80, 1240, 1000, fill="#f6fbff", stroke=BL, sw=2, rx=10, dash="10,6")
s.text(30, 104, "BOÎTIER DU PENDANT (tenu à la main)", 15, bold=True, fill=BL)
s.rect(1290, 80, 595, 1000, fill="#fff8f0", stroke=OR, sw=2, rx=10, dash="10,6")
s.text(1305, 104, "ARMOIRE (Rittal) — côté machine", 15, bold=True, fill=OR)

# --- CYD
box(40, 130, 380, 330, "U1 — CYD Guition JC2432W328C",
    ["ESP32-WROOM-32 · écran 2,8\" 240×320 ST7789",
     "tactile capacitif CST816 · USB-C (flash / debug)",
     "",
     "P1 (MX1.25 4P) : VIN 5 V · TX=IO1 · RX=IO3 · GND",
     "   → UART0 vers FluidNC (build FluidDial « cyddial »)",
     "CN1 (MX1.25 4P) : GND · IO22 · IO21 · 3V3",
     "   → ENC_A = IO22, ENC_B = IO21 (option CYD_BUTTONS)",
     "P6 / LED RVB : IO4 · IO17 · IO16",
     "   → bouton rouge IO4, jaune (dial) IO17, vert IO16",
     "   entrées INPUT_PULLUP, bouton vers GND",
     "",
     "Brochage tiré de FluidDial src/Hardware2432.cpp/.hpp",
     "(déc. 2026) : à recontrôler sur la carte reçue."],
    fill="#e3f2fd", size=12)

# --- Carrier PCB
s.rect(470, 130, 760, 640, fill="#fff", stroke=PU, sw=2.5, rx=8)
s.text(850, 152, "Carte porteuse « PND-A » (PCB 2 couches JLCPCB, 90 × 80 mm)", 15, anchor="middle", bold=True, fill=PU)

# power section
box(490, 175, 330, 165, "Alimentation 24 V → 5 V",
    ["J1 bornier 3,5 mm : +24 V · 0 V (depuis X3)",
     "F1 PTC 1206 200 mA · D1 SS34 (inversion)",
     "D2 TVS SMBJ33A · C1 10 µF/50 V",
     "U2 Traco TSR 1-2450 (24→5 V, 1 A, SIP-3)",
     "C2 22 µF/10 V · LED1 verte « 5 V » + 2,2 kΩ",
     "conso. estimée : 5 V ≈ 200 mA → 24 V ≈ 50 mA"],
    fill="#e8f5e9", size=11)

# encoder buffer
box(490, 360, 330, 190, "Volant MPG : 5 V → 3,3 V",
    ["J3 bornier 4 pts : +5 V · 0 V · A · B",
     "R1/R2 4,7 kΩ pull-up vers +5 V",
     "   (marche avec sorties NPN ou push-pull)",
     "R3/R4 100 Ω + C3/C4 1 nF (filtre)",
     "U3 74LVC2G17 (Schmitt, entrées 5 V tol.)",
     "   alim 3V3 du CYD (CN1 pin 4) + C5 100 nF",
     "sorties → J4 (vers CN1 : IO22, IO21)"],
    fill="#ede7f6", size=11)

# buttons
box(490, 570, 330, 180, "Boutons (vers P6 du CYD)",
    ["J5 bornier 4 pts : rouge · jaune · vert · GND",
     "R5–R7 220 Ω série + D3 ESD (PESD5V0S)",
     "C6–C8 10 nF vers GND (anti-rebond doux)",
     "pull-up interne ESP32 (INPUT_PULLUP)",
     "J6 → P6 du CYD (IO4, IO17, IO16)",
     "Rouge = pause / reset · Vert = cycle start",
     "Jaune = sélection (comme le clic du dial)"],
    fill="#fffde7", size=11)

# uart section
box(850, 175, 360, 210, "Liaison série vers la PiBot",
    ["J2 bornier 3 pts : TX · RX · GND (vers câble)",
     "R8/R9 100 Ω série + U4 ESD USBLC6-2SC6",
     "J7 → P1 du CYD : 5V · IO1(TX) · IO3(RX) · GND",
     "Niveau 3,3 V TTL (comme le RJ12 de la PiBot)",
     "115 200 bauds conseillé pour câble 3–5 m",
     "(FluidDial : 1 000 000 par défaut → -DFNC_BAUD)",
     "Croisement : TX pendant → RX PiBot"],
    fill="#e1f5fe", size=11)

# AU passthrough
box(850, 410, 360, 165, "Arrêt d'urgence (passage seulement)",
    ["J8 bornier 2 pts : AU-1 · AU-2",
     "S4 Schneider XB5AS8442 Ø 40, 1 NF",
     "Les 2 fils NE touchent PAS l'électronique :",
     "ils vont en série dans la chaîne AU → K1",
     "(boucle 24 V de l'armoire, schéma rév. B).",
     "Pendant débranché ⇒ chaîne ouverte ⇒ K1 tombe",
     "(→ shunt prévu dans l'armoire, voir README)"],
    fill="#ffebee", size=11, tc=RD)

box(850, 600, 360, 150, "Divers",
    ["H1–H4 trous M3 (fixation sur coque arrière)",
     "TP1–TP4 points de test : 24 V, 5 V, 3V3, GND",
     "J9 réserve 3 pts (IO35 entrée / batterie, rév. B)",
     "Composants SMD 0805/SOT-23 : montage JLC PCBA",
     "ou à la main (pas fin, faisable au fer)",
     "Plan : pcb_carte_porteuse.svg"],
    fill="#fafafa", size=11)

# --- panel devices (bottom left)
box(40, 800, 270, 150, "S1–S3 boutons Ø 16 mm",
    ["poussoirs métal momentanés, 1 NO",
     "rouge · jaune · vert",
     "→ J5 (fils 0,25 mm², cosses)"], fill="#fffde7", size=12)
box(330, 800, 270, 150, "Volant MPG 60 mm",
    ["100 impulsions/tour, 5 V, 4 bornes",
     "(+5V, 0V, A, B) · bride Ø 80",
     "découpe Ø 62 · 3 × M4 sur Ø 72",
     "(cotes à vérifier à réception)"], fill="#ede7f6", size=12)
box(620, 800, 270, 150, "S4 arrêt d'urgence",
    ["XB5AS8442 (ou équivalent Ø 22)",
     "champignon Ø 40, 1 NF, rotation",
     "monté sur la face SUPÉRIEURE",
     "→ J8 (fils 0,25 mm²)"], fill="#ffebee", size=12, tc=RD)
box(910, 800, 320, 150, "Câble pendant (fixe)",
    ["PUR highflex 8 × 0,14 mm², Ø 4,1 mm",
     "(Conrad 486525, au mètre) · 3 à 5 m",
     "presse-étoupe M16 côté pendant",
     "et côté armoire (réduction si besoin)"], fill="#fff3e0", size=12)

# --- cable conductor table
s.rect(40, 970, 1190, 95, fill="#fff", stroke="#999", rx=6)
s.text(55, 992, "Affectation des 8 conducteurs (couleurs à noter au montage)", 13, bold=True)
cols = [("1", "+24 V", RD), ("2", "0 V", BL), ("3", "TX pendant → RX PiBot", PU), ("4", "RX pendant ← TX PiBot", PU),
        ("5", "GND signal", BK), ("6", "AU-1", RD), ("7", "AU-2", RD), ("8", "réserve", GY)]
for i, (n, t, c) in enumerate(cols):
    x = 55 + i * 146
    s.rect(x, 1002, 138, 50, fill="#fff", stroke=c, sw=2, rx=3)
    s.text(x + 69, 1022, n, 13, anchor="middle", bold=True, fill=c)
    s.text(x + 69, 1042, t, 10, anchor="middle", fill=c)

# --- wires inside pendant
wire([(420, 210), (470, 210)], PU); lab(424, 204, "P1", PU)
wire([(420, 330), (470, 330)], PU); lab(424, 324, "CN1", PU)
wire([(420, 400), (470, 400)], PU); lab(424, 394, "P6", PU)
wire([(175, 800), (175, 760), (480, 760), (480, 680), (490, 680)], "#8d6e00")
wire([(465, 800), (465, 520), (490, 520)], "#6a1b9a")
wire([(755, 800), (755, 785), (1245, 785), (1245, 490), (1210, 490)], RD)

# --- Armoire side
box(1320, 140, 540, 250, "PiBot V5.88 Ultra (ESP32-S3, FluidNC)",
    ["Port RJ12 « pendant / UART » (3,3 V TTL)",
     "→ fiche RJ12 6P6C sertie sur les conducteurs 3, 4, 5",
     "BROCHAGE RJ12 À VÉRIFIER (wiki / sérigraphie PiBot)",
     "avant de sertir : ne pas utiliser le 5 V du RJ12",
     "",
     "config.yaml (extrait) :",
     "  uart1: txd_pin/rxd_pin = ceux du RJ12, baud: 115200",
     "  uart_channel1: uart_num: 1, report_interval_ms: 75",
     "→ firmware/config_fluidnc_pendant.yaml"],
    fill="#e3f2fd", size=12)
box(1320, 420, 540, 150, "Alim G2 24 V (HDR-60-24) / bornier X3",
    ["+24 V et 0 V pris sur X3 (avant K1 : le pendant",
     "reste allumé pendant un AU et affiche l'alarme)",
     "Conso ≈ 1,2 W, négligeable pour 60 W",
     "Bornier X3 : 1 borne + et 1 borne 0 V libres"],
    fill="#e8f5e9", size=12)
box(1320, 600, 540, 220, "Chaîne AU 24 V (schéma armoire rév. B)",
    ["AU boîtier poste (XALK178F) — AU pendant (S4)",
     "— Arrêt XB5AA42 — bobine K1 / auto-maintien KA1",
     "S4 se câble EN SÉRIE avec les NF existants.",
     "",
     "Si le pendant doit pouvoir être retiré :",
     "prévoir un shunt (pont sur bornier) à poser",
     "SEULEMENT quand le câble est déconnecté.",
     "Ne jamais faire passer l'AU par l'ESP32."],
    fill="#ffebee", size=12, tc=RD)
s.text(1320, 860, "Le pendant ne remplace PAS l'AU fixe près du poste.", 13, bold=True, fill=RD)
s.text(1320, 880, "Contrôle de la chaîne AU par un électricien avant mise en service.", 12, fill=GY)

# cable to armoire
wire([(1230, 1027), (1270, 1027), (1270, 260), (1320, 260)], PU, 3)
wire([(1270, 495), (1320, 495)], GN, 3)
wire([(1270, 700), (1320, 700)], RD, 3)
lab(1276, 252, "3·4·5", PU); lab(1276, 488, "1·2", GN); lab(1276, 693, "6·7", RD)

s.text(20, 1110, "Références : FluidDial github.com/bdring/FluidDial (GPL-3) · wiki.fluidnc.com CYD_Dial_Pendant · PiBot V5.88 Ultra pibot.com. Valeurs de composants indicatives : rév. A non testée.", 12, fill=GY)
s.text(20, 1130, "Source : electronique/pendant/sources/schema_pendant.py", 12, fill=GY)
s.save(sys.argv[1] if len(sys.argv) > 1 else "schema_pendant.svg")
