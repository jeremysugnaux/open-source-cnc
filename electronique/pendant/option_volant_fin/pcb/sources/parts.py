# Définition unique des composants : schéma, PCB et nomenclature en dérivent.
# Pendant « volant fin » rév. A (26 déc. 2026) : volant 60 mm gardé, tout le reste sur UN PCB vissé sous la face,
# assemblé par JLCPCB sur UNE seule face (face avant) : CMS + 6 composants traversants soudés main (4 poussoirs, 2 prises JST).
# (ref, lib_id, valeur, empreinte, {pin: net}, position schéma (x, y), LCSC, description)
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
SOD123 = "Diode_SMD:D_SOD-123"
FP_SW = "Button_Switch_THT:SW_PUSH-12mm"
FP_XH = "Connector_JST:JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal"
FP_LED = "LED_SMD:LED_0805_2012Metric"

# symboles faits ici (pins : numéro, nom, côté G/D)
CUSTOM = {
 "TPS560430": [("5", "VIN", "G"), ("4", "EN", "G"), ("2", "GND", "G"), ("1", "CB", "D"), ("6", "SW", "D"), ("3", "FB", "D")],
 "AMS1117-3.3": [("3", "VI", "G"), ("1", "GND", "G"), ("2", "VO", "D"), ("4", "VO_TAB", "D")],
}

def grid(i, row):
    return (25.4 + 20.32 * i, 160.02 + 30.48 * row)

PARTS = [
 # --- câble vers l'armoire + alimentation 24 V -> 5 V (TPS560430, 4-36 V)
 ("J1", "Connector_Generic:Conn_01x04", "CABLE", FP_XH, {"1": "VIN", "2": "GND", "3": "TX_CABLE", "4": "RX_CABLE"}, (20.32, 40.64), "C157925", "JST XH 4 broches coudée (S4B-XH-A) : +24 V, 0 V, TX, RX"),
 ("D1", "Device:D_Schottky", "B5819W", SOD123, {"1": "VIN_P", "2": "VIN"}, (45.72, 30.48), "C8598", "Schottky 1 A 40 V : protection contre l'inversion"),
 ("C1", "Device:C", "10µF 50V", C1206, {"1": "VIN_P", "2": "GND"}, (60.96, 45.72), "C13585", "Entrée convertisseur"),
 ("C2", "Device:C", "100nF", C0603, {"1": "VIN_P", "2": "GND"}, (71.12, 45.72), "C14663", "Découplage HF entrée"),
 ("U1", "pendant:TPS560430", "TPS560430XDBVR", "Package_TO_SOT_SMD:SOT-23-6", {"5": "VIN_P", "4": "VIN_P", "2": "GND", "1": "CB", "6": "SW", "3": "FB"}, (99.06, 38.1), "C524782", "Convertisseur abaisseur 4-36 V 0,6 A 1,1 MHz"),
 ("C3", "Device:C", "100nF", C0603, {"1": "CB", "2": "SW"}, (124.46, 25.4), "C14663", "Condensateur de bootstrap"),
 ("L1", "Device:L", "22µH", "Inductor_SMD:L_Taiyo-Yuden_NR-30xx", {"1": "SW", "2": "+5V"}, (137.16, 38.1), "C497556", "Inductance 22 µH 3 × 3 mm (0,42 A)"),
 ("R1", "Device:R", "20k", R0603, {"1": "+5V", "2": "FB"}, (149.86, 45.72), "C4184", "Pont de réglage : 1 V × (1 + 20k/5,1k) = 4,9 V"),
 ("R2", "Device:R", "5.1k", R0603, {"1": "FB", "2": "GND"}, (149.86, 68.58), "C23186", "Pont de réglage (bas)"),
 ("C4", "Device:C", "22µF", C0805, {"1": "+5V", "2": "GND"}, (162.56, 45.72), "C45783", "Sortie 5 V"),
 # --- 5 V -> 3,3 V
 ("U3", "pendant:AMS1117-3.3", "AMS1117-3.3", "Package_TO_SOT_SMD:SOT-223-3_TabPin2", {"3": "+5V", "1": "GND", "2": "+3V3", "4": "+3V3"}, (190.5, 38.1), "C6186", "Régulateur linéaire 3,3 V 1 A"),
 ("C5", "Device:C", "10µF", C0805, {"1": "+5V", "2": "GND"}, (175.26, 45.72), "C15850", "Entrée LDO"),
 ("C6", "Device:C", "22µF", C0805, {"1": "+3V3", "2": "GND"}, (213.36, 45.72), "C45783", "Sortie 3,3 V"),
 ("C7", "Device:C", "100nF", C0603, {"1": "+3V3", "2": "GND"}, (226.06, 45.72), "C14663", "Découplage module"),
 ("C8", "Device:C", "10µF", C0805, {"1": "+3V3", "2": "GND"}, (238.76, 45.72), "C15850", "Découplage module"),
 # --- USB-C (programmation) : 5 V par une diode, pas de retour vers le PC
 ("J3", "Connector:USB_C_Receptacle_USB2.0_16P", "USB-C", "Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12",
  {"A1": "GND", "A12": "GND", "B1": "GND", "B12": "GND", "A4": "VBUS", "A9": "VBUS", "B4": "VBUS", "B9": "VBUS",
   "A5": "CC1", "B5": "CC2", "A6": "USB_DP", "B6": "USB_DP", "A7": "USB_DN", "B7": "USB_DN", "S1": "GND"}, (35.56, 101.6), "C165948", "Prise USB-C 16 broches (programmation de l'ESP32)"),
 ("D4", "Device:D_Schottky", "B5819W", SOD123, {"1": "+5V", "2": "VBUS"}, (71.12, 86.36), "C8598", "Schottky : l'USB alimente la carte, le 5 V ne remonte pas vers le PC"),
 ("R3", "Device:R", "5.1k", R0603, {"1": "CC1", "2": "GND"}, (71.12, 109.22), "C23186", "CC1 (le PC donne le 5 V)"),
 ("R4", "Device:R", "5.1k", R0603, {"1": "CC2", "2": "GND"}, (83.82, 109.22), "C23186", "CC2"),
 # --- module ESP32-S3
 ("U2", "RF_Module:ESP32-S3-WROOM-1", "ESP32-S3-WROOM-1-N8", "pendant:ESP32-S3-WROOM-1_sans_zone", {}, (330.2, 101.6), "C2913198", "Module ESP32-S3 8 Mo flash, antenne intégrée"),
 ("R5", "Device:R", "10k", R0603, {"1": "+3V3", "2": "EN"}, (264.16, 66.04), "C25804", "Pull-up EN"),
 ("C9", "Device:C", "1µF", C0603, {"1": "EN", "2": "GND"}, (264.16, 91.44), "C15849", "Retard au démarrage (EN)"),
 ("SW5", "Switch:SW_Push", "BOOT", "Button_Switch_SMD:SW_SPST_TL3342", {"1": "IO0", "2": "GND"}, (271.78, 121.92), "C318884", "Bouton BOOT (seulement si l'USB ne charge pas le programme)"),
 ("SW6", "Switch:SW_Push", "RESET", "Button_Switch_SMD:SW_SPST_TL3342", {"1": "EN", "2": "GND"}, (271.78, 106.68), "C318884", "Bouton RESET"),
 # --- liaison série vers la PiBot
 ("R6", "Device:R", "220", R0603, {"1": "IO17_TX", "2": "TX_CABLE"}, (35.56, 129.54), "C22962", "Résistance série TX"),
 ("R7", "Device:R", "220", R0603, {"1": "RX_CABLE", "2": "IO18_RX"}, (50.8, 129.54), "C22962", "Résistance série RX"),
 # --- volant
 ("J2", "Connector_Generic:Conn_01x04", "VOLANT", FP_XH, {"1": "+5V", "2": "GND", "3": "MPG_A", "4": "MPG_B"}, (101.6, 101.6), "C157925", "JST XH 4 broches coudée : volant +5 V, 0 V, A, B"),
 ("D2", "Device:D_Schottky", "B5819W", SOD123, {"1": "MPG_A", "2": "ENC_A"}, (127.0, 93.98), "C8598", "Schottky : le GPIO ne voit jamais 5 V"),
 ("D3", "Device:D_Schottky", "B5819W", SOD123, {"1": "MPG_B", "2": "ENC_B"}, (127.0, 114.3), "C8598", "Schottky : le GPIO ne voit jamais 5 V"),
 ("R8", "Device:R", "4.7k", R0603, {"1": "+3V3", "2": "ENC_A"}, (152.4, 88.9), "C23162", "Pull-up A"),
 ("R9", "Device:R", "4.7k", R0603, {"1": "+3V3", "2": "ENC_B"}, (165.1, 88.9), "C23162", "Pull-up B"),
 # --- poussoirs (traversants, soudés main par JLCPCB)
 ("SW1", "Switch:SW_Push", "AXE", FP_SW, {"1": "BTN_AXE", "2": "GND"}, (198.12, 93.98), "C18186459", "Poussoir 12 × 12 × 12 mm (+ capuchon rond) : axe (arrêt, X, Y, Z, A)"),
 ("SW2", "Switch:SW_Push", "PAS", FP_SW, {"1": "BTN_PAS", "2": "GND"}, (198.12, 109.22), "C18186459", "Poussoir 12 × 12 × 12 mm : pas (0,01 / 0,1 / 1)"),
 ("SW3", "Switch:SW_Push", "ZERO", FP_SW, {"1": "BTN_ZERO", "2": "GND"}, (198.12, 124.46), "C18186459", "Poussoir 12 × 12 × 12 mm : zéro de l'axe (appui long)"),
 ("SW4", "Switch:SW_Push", "PAUSE", FP_SW, {"1": "BTN_PAUSE", "2": "GND"}, (198.12, 139.7), "C18186459", "Poussoir 12 × 12 × 12 mm : pause / reprise"),
]
# LED CMS rouges : GPIO -> 470 Ω -> anode ; cathode -> 0 V (lumière amenée dans la face par une tige acrylique Ø 3)
LEDS = [("X", "IO8"), ("Y", "IO9"), ("Z", "IO10"), ("A", "IO7"), ("001", "IO12"), ("01", "IO13"), ("1", "IO14")]
for i, (nom, io) in enumerate(LEDS):
    x = 25.4 + 30.48 * i
    PARTS.append(("R%d" % (11 + i), "Device:R", "470", R0603, {"1": io, "2": "LA_%s" % nom}, (x, 165.1), "C23179", "Résistance LED %s" % nom))
    PARTS.append(("D%d" % (11 + i), "Device:LED", "LED %s" % nom, FP_LED, {"2": "LA_%s" % nom, "1": "GND"}, (x + 12.7, 180.34), "C84256", "LED rouge 0805"))
for k in range(4):
    PARTS.append(("H%d" % (k + 1), "Mechanical:MountingHole", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5", {}, (254.0 + k * 10.16, 167.64), "", ""))

# Module : broche -> net
ESP = {"1": "GND", "40": "GND", "41": "GND", "2": "+3V3", "3": "EN", "27": "IO0",
       "13": "USB_DN", "14": "USB_DP",
       "4": "ENC_A", "5": "ENC_B", "10": "IO17_TX", "11": "IO18_RX",
       "6": "BTN_AXE", "7": "IO7", "19": "BTN_PAS", "8": "BTN_ZERO", "9": "BTN_PAUSE",
       "12": "IO8", "17": "IO9", "18": "IO10", "20": "IO12", "21": "IO13", "22": "IO14"}
for p in PARTS:
    if p[0] == "U2":
        p[4].update(ESP)
