# Définition unique des composants : schéma, PCB et nomenclature en dérivent.
# Pendant « volant fin » rév. C (26 déc. 2026), TOUT soudé par JLCPCB (PCBA « Economic ») :
#  - volant MPG 60 mm (J2), sélecteur d'axe rotatif Legion MFR01 version PCB (SW1, 6 positions : ARRÊT X Y Z A ARRÊT),
#    boutons PAS / ZÉRO / PAUSE (12 × 12), 3 LED de pas ;
#  - alimentation 5 V par le câble (contact 3 de la prise RJ12 de la PiBot) : plus de convertisseur dans le pendant ;
#  - ESP32 = petite carte toute faite Waveshare ESP32-S3-Zero-M (broches déjà soudées, achetée à part) enfichée SUR le PCB (même face que le reste)
#    sur 2 barrettes femelles (le module ESP32-S3-WROOM-1 de la rév. A n'est soudé par JLCPCB qu'en « Standard »).
# CMS côté face ; traversants : SW1-SW4, J1, J2 côté face ; J4, J5 (barrettes) aussi côté face : JLCPCB Economic ne monte qu une seule face.
# (ref, lib_id, valeur, empreinte, {pin: net}, position schéma (x, y), LCSC, description)
R0603 = "Resistor_SMD:R_0603_1608Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
SOD123 = "Diode_SMD:D_SOD-123"
FP_SW = "Button_Switch_THT:SW_PUSH-12mm"
FP_XH = "Connector_JST:JST_XH_S4B-XH-A_1x04_P2.50mm_Horizontal"
FP_LED = "LED_SMD:LED_0805_2012Metric"
FP_SOCK = "Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical"
FP_SEL = "pendant:Legion_MFR01_PCB_10pos"

CUSTOM = {
 # sélecteur : commun C + positions 0 à 9 (la version 6 positions n'utilise que 0 à 5)
 "MFR01-6P": [("C", "C", "G")] + [(str(k), "P%d" % k, "D") for k in range(10)],
}

PARTS = [
 # --- câble vers la PiBot (prise RJ12 : 3 = +5 V, 1 et 6 = 0 V, 5 = RX PiBot, 4 = TX PiBot)
 ("J1", "Connector_Generic:Conn_01x04", "CABLE", FP_XH, {"1": "+5V", "2": "GND", "3": "TX_CABLE", "4": "RX_CABLE"}, (20.32, 40.64), "C157925", "JST XH 4 broches coudée : +5 V, 0 V, TX (vers RX PiBot), RX (depuis TX PiBot)"),
 ("C1", "Device:C", "22µF", C0805, {"1": "+5V", "2": "GND"}, (45.72, 45.72), "C45783", "Réserve 5 V à l'arrivée du câble"),
 ("C2", "Device:C", "100nF", C0603, {"1": "+5V", "2": "GND"}, (58.42, 45.72), "C14663", "Découplage HF 5 V"),
 ("R6", "Device:R", "220", R0603, {"1": "IO1_TX", "2": "TX_CABLE"}, (35.56, 76.2), "C22962", "Résistance série TX"),
 ("R7", "Device:R", "220", R0603, {"1": "RX_CABLE", "2": "IO2_RX"}, (50.8, 76.2), "C22962", "Résistance série RX"),
 # --- carte ESP32-S3-Zero (sous le PCB) : J4 = rangée « 5V GND 3V3 GPIO1-6 », J5 = « TX RX GPIO13-7 » (broche 1 côté USB)
 ("D5", "Device:D_Schottky", "B5819W", SOD123, {"1": "5V_ZERO", "2": "+5V"}, (93.98, 30.48), "C8598", "Schottky : le 5 V du câble alimente l'ESP32 ; l'USB de l'ESP32 ne remonte pas vers la PiBot"),
 ("C5", "Device:C", "10µF", C0805, {"1": "5V_ZERO", "2": "GND"}, (106.68, 45.72), "C15850", "Réserve 5 V de l'ESP32"),
 ("J4", "Connector_Generic:Conn_01x09", "ZERO 5V-IO6", FP_SOCK, {"1": "5V_ZERO", "2": "GND", "3": "+3V3", "4": "IO1_TX", "5": "IO2_RX",
   "6": "ENC_A", "7": "ENC_B", "8": "BTN_PAUSE", "9": "BTN_PAS"}, (139.7, 50.8), "C22438159", "Barrette femelle 1 × 9 pas 2,54 : ESP32-S3-Zero 5V GND 3V3 GPIO1-6"),
 ("J5", "Connector_Generic:Conn_01x09", "ZERO TX-IO7", FP_SOCK, {"2": "LED_1", "3": "LED_01", "4": "LED_001", "5": "SEL_A",
   "6": "SEL_Z", "7": "SEL_Y", "8": "SEL_X", "9": "BTN_ZERO"}, (172.72, 50.8), "C22438159", "Barrette femelle 1 × 9 pas 2,54 : ESP32-S3-Zero TX RX(=LED 1) GPIO13-7"),
 # --- volant MPG 60 mm 100 PPR (5 V)
 ("J2", "Connector_Generic:Conn_01x04", "VOLANT", FP_XH, {"1": "+5V", "2": "GND", "3": "MPG_A", "4": "MPG_B"}, (20.32, 116.84), "C157925", "JST XH 4 broches coudée : volant +5 V, 0 V, A, B"),
 ("D2", "Device:D_Schottky", "B5819W", SOD123, {"1": "MPG_A", "2": "ENC_A"}, (45.72, 109.22), "C8598", "Schottky : le GPIO ne voit jamais 5 V"),
 ("D3", "Device:D_Schottky", "B5819W", SOD123, {"1": "MPG_B", "2": "ENC_B"}, (45.72, 129.54), "C8598", "Schottky : le GPIO ne voit jamais 5 V"),
 ("R8", "Device:R", "4.7k", R0603, {"1": "+3V3", "2": "ENC_A"}, (71.12, 104.14), "C23162", "Pull-up A (3,3 V de l'ESP32)"),
 ("R9", "Device:R", "4.7k", R0603, {"1": "+3V3", "2": "ENC_B"}, (83.82, 104.14), "C23162", "Pull-up B"),
 # --- sélecteur d'axe (position 0 = ARRÊT, 5 = ARRÊT, 6-9 absentes sur la version 6 positions)
 ("SW1", "pendant:MFR01-6P", "MFR01-A1F05L1P-R", FP_SEL, {"C": "GND", "1": "SEL_X", "2": "SEL_Y", "3": "SEL_Z", "4": "SEL_A"},
  (139.7, 119.38), "C312620", "Sélecteur rotatif 1 circuit 6 positions 36°, broches PCB, canon M10, axe Ø 6 méplat : AXE (ARRÊT X Y Z A ARRÊT)"),
 # --- poussoirs (traversants)
 ("SW2", "Switch:SW_Push", "PAS", FP_SW, {"1": "BTN_PAS", "2": "GND"}, (198.12, 104.14), "C18186459", "Poussoir 12 × 12 × 12 mm : pas (0,01 / 0,1 / 1)"),
 ("SW3", "Switch:SW_Push", "ZERO", FP_SW, {"1": "BTN_ZERO", "2": "GND"}, (198.12, 119.38), "C18186459", "Poussoir 12 × 12 × 12 mm : zéro de l'axe choisi (appui long)"),
 ("SW4", "Switch:SW_Push", "PAUSE", FP_SW, {"1": "BTN_PAUSE", "2": "GND"}, (198.12, 134.62), "C18186459", "Poussoir 12 × 12 × 12 mm : pause / reprise"),
]
# LED CMS rouges de pas : GPIO -> 470 Ω -> anode ; cathode -> 0 V (lumière amenée dans la face par une tige acrylique Ø 3)
LEDS = [("001", "LED_001"), ("01", "LED_01"), ("1", "LED_1")]
for i, (nom, io) in enumerate(LEDS):
    x = 238.76 + 25.4 * i
    PARTS.append(("R%d" % (11 + i), "Device:R", "470", R0603, {"1": io, "2": "LA_%s" % nom}, (x, 109.22), "C23179", "Résistance LED %s" % nom))
    PARTS.append(("D%d" % (11 + i), "Device:LED", "LED %s" % nom, FP_LED, {"2": "LA_%s" % nom, "1": "GND"}, (x + 12.7, 124.46), "C84256", "LED rouge 0805"))
for k in range(4):
    PARTS.append(("H%d" % (k + 1), "Mechanical:MountingHole", "M2.5", "MountingHole:MountingHole_2.7mm_M2.5", {}, (254.0 + k * 10.16, 167.64), "", ""))
