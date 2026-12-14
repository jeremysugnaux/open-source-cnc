# Schéma de principe du pendant FluidNC maison (rév. B)
# usage : python3 schema_pendant.py sortie.svg
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S

W, H = 1800, 960
s = S(W, H)
RD = "#c62828"; BL = "#1565c0"; GN = "#2e7d32"; OR = "#ef6c00"; PU = "#6a1b9a"; GY = "#555"; BK = "#222"

s.text(20, 36, "Pendant FluidNC maison — schéma de principe rév. B (simple : écran tactile + volant)", 24, bold=True)
s.text(20, 60, "9 déc. 2026 · écran ESP32-S3 4,3\" IPS 800×480 capacitif (ESP32-8048S043C) · interface LVGL personnalisée · UART filaire vers PiBot V5.88 Ultra · pas d'AU sur le pendant", 14, fill=GY)


def box(x, y, w, h, title, lines=(), fill="#fff", tc=BK, size=12, stroke="#333"):
    s.rect(x, y, w, h, fill=fill, stroke=stroke)
    s.text(x + w / 2, y + 20, title, 14, anchor="middle", bold=True, fill=tc)
    s.lines(x + 10, y + 40, list(lines), size)


def wire(pts, c, sw=2.5):
    s.pl(pts, c, sw)


def lab(x, y, t, c):
    s.text(x, y, t, 11, bold=True, fill=c)


s.rect(15, 80, 1150, 780, fill="#f6fbff", stroke=BL, sw=2, rx=10, dash="10,6")
s.text(30, 104, "BOÎTIER DU PENDANT (tenu à la main ou aimanté sur le portique)", 15, bold=True, fill=BL)
s.rect(1195, 80, 590, 780, fill="#fff8f0", stroke=OR, sw=2, rx=10, dash="10,6")
s.text(1210, 104, "ARMOIRE (Rittal)", 15, bold=True, fill=OR)

box(40, 130, 440, 330, "U1 — écran ESP32-8048S043C (Sunton / Guition)",
    ["ESP32-S3 · 16 Mo flash · 8 Mo PSRAM",
     "écran 4,3\" IPS 800×480 (RGB parallèle, ST7262)",
     "tactile capacitif GT911 (I2C IO19/IO20)",
     "USB-C : flash, debug, alim 5 V pour les essais",
     "",
     "Connecteur UART (P1, 4 pts) : 5 V · TX · RX · GND",
     "   → liaison FluidNC + alimentation 5 V",
     "Connecteur d'extension : IO17 · IO18 (+3V3, GND)",
     "   → volant A = IO17, B = IO18 (compteur PCNT)",
     "",
     "Brochage des connecteurs : à confirmer sur la",
     "sérigraphie de la carte reçue (versions variables)."],
    fill="#e3f2fd", size=12)

s.rect(520, 130, 620, 450, fill="#fff", stroke=PU, sw=2.5, rx=8)
s.text(830, 152, "Petite carte « PND-B » (PCB 2 couches JLCPCB, 60 × 45 mm)", 15, anchor="middle", bold=True, fill=PU)
box(540, 175, 280, 175, "Alimentation 24 V → 5 V",
    ["J1 bornier 3,5 mm : +24 V · 0 V",
     "F1 PTC 1206 300 mA · D1 SS34",
     "D2 TVS SMBJ33A · C1 10 µF/50 V",
     "U2 Traco TSR 1-2450 (1 A)",
     "C2 22 µF · LED1 « 5 V »",
     "écran 4,3\" ≈ 400 mA sous 5 V"],
    fill="#e8f5e9", size=11)
box(840, 175, 280, 175, "Liaison série",
    ["J2 bornier : TX · RX · GND (câble)",
     "R8/R9 100 Ω + U4 USBLC6-2SC6 (ESD)",
     "J7 → P1 de l'écran : 5V TX RX GND",
     "3,3 V TTL, 115 200 bauds",
     "TX pendant → RX PiBot (croisé)"],
    fill="#e1f5fe", size=11)
box(540, 370, 580, 190, "Volant MPG : 5 V → 3,3 V",
    ["J3 bornier 4 pts : +5 V · 0 V · A · B",
     "R1/R2 4,7 kΩ pull-up vers +5 V (sorties NPN ou push-pull)",
     "R3/R4 100 Ω + C3/C4 1 nF · U3 74LVC2G17 (Schmitt, entrées 5 V tolérantes)",
     "U3 alimenté par le 3V3 de l'écran + C5 100 nF",
     "J4 → extension de l'écran : IO17 (A), IO18 (B), GND, 3V3",
     "Option sans PCB : 2 diviseurs 2,2 k / 3,3 k sur plaque à pastilles"],
    fill="#ede7f6", size=11)

box(40, 500, 440, 140, "Volant MPG 60 mm",
    ["100 impulsions/tour, 5 V, 4 bornes (+5V, 0V, A, B)",
     "bride Ø 80 · découpe Ø 62 · 3 × M4 sur Ø 72",
     "(cotes à vérifier à réception)"], fill="#ede7f6", size=12)
box(40, 670, 440, 150, "Câble pendant (fixe)",
    ["PUR highflex 8 × 0,14 mm², Ø 4,1 (Conrad 486525)",
     "3 à 5 m, presse-étoupe M16 aux deux bouts",
     "1 +24 V · 2 0 V · 3 TX→RX PiBot · 4 RX←TX PiBot",
     "5 GND signal · 6–8 réserve (bouton futur…)"], fill="#fff3e0", size=12)

wire([(480, 210), (520, 210)], PU); lab(484, 204, "P1", PU)
wire([(480, 320), (520, 320), (520, 470), (540, 470)], PU); lab(484, 314, "ext.", PU)
wire([(480, 570), (510, 570), (510, 520), (540, 520)], PU)
wire([(480, 745), (1170, 745), (1170, 260), (1215, 260)], PU, 3)
wire([(1170, 520), (1215, 520)], GN, 3)
lab(1176, 252, "3·4·5", PU); lab(1176, 512, "1·2", GN)

box(1215, 140, 550, 250, "PiBot V5.88 Ultra (ESP32-S3, FluidNC)",
    ["Port RJ12 « pendant / UART » (3,3 V TTL)",
     "→ fiche RJ12 6P6C sur les conducteurs 3, 4, 5",
     "BROCHAGE RJ12 À VÉRIFIER (doc / config PiBot)",
     "ne pas utiliser le 5 V du RJ12",
     "",
     "config.yaml : uart1 (broches du RJ12, baud 115200)",
     "+ uart_channel1 (report_interval_ms: 75)",
     "→ firmware/config_fluidnc_pendant.yaml"],
    fill="#e3f2fd", size=12)
box(1215, 420, 550, 150, "Alim G2 24 V (HDR-60-24) / bornier X3",
    ["+24 V et 0 V sur X3 (avant K1) : le pendant reste",
     "allumé pendant un AU et affiche l'alarme",
     "≈ 2,5 W, négligeable pour 60 W"],
    fill="#e8f5e9", size=12)
box(1215, 600, 550, 130, "Arrêt d'urgence",
    ["Pas d'AU sur le pendant (choix du 9 déc.) :",
     "l'AU fixe XALK178F près du poste reste la seule",
     "coupure d'urgence (chaîne K1 inchangée)."],
    fill="#ffebee", size=12, tc=RD)

s.text(20, 900, "Références : ESP3D-X github.com/luc-github/ESP3D-X (GPL-3) · LVGL lvgl.io (MIT) · FluidDial / GrblParser (bdring, MitchBradley). Valeurs indicatives, rév. B non testée.", 12, fill=GY)
s.text(20, 920, "Source : electronique/pendant/sources/schema_pendant.py", 12, fill=GY)
s.save(sys.argv[1] if len(sys.argv) > 1 else "schema_pendant.svg")
