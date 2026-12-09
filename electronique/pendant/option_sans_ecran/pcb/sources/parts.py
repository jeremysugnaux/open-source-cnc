# Définition unique des composants : schéma, PCB et nomenclature en dérivent.
# (ref, lib_id, valeur, empreinte, {pin: net}, position schéma (x, y), LCSC, description)
FP_R = "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
FP_TB = "TerminalBlock_Phoenix:TerminalBlock_Phoenix_MPT-0,5-%d-2.54_1x%02d_P2.54mm_Horizontal"
PARTS = [
 # Alimentation
 ("J1","Connector:Screw_Terminal_01x04","CABLE",FP_TB%(4,4),{"1":"VIN","2":"GND","3":"TX_CABLE","4":"RX_CABLE"},(38.1,45.72),"C474922","Bornier à vis KF128-2.54-4P (câble vers armoire : +24 V, 0 V, TX, RX)"),
 ("D1","Device:D_Schottky","1N5819",  "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",{"1":"VIN_P","2":"VIN"},(60.96,30.48),"C2474","Diode Schottky 1 A 40 V (anti-inversion)"),
 ("C1","Device:C_Polarized","10µF 50V","Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",{"1":"VIN_P","2":"GND"},(76.2,40.64),"","Électrolytique 10 µF 50 V Ø5"),
 ("U1","Regulator_Switching:TSR_1-2450","K7805-500R3 / TSR 1-2450","Converter_DCDC:Converter_DCDC_TRACO_TSR-1_THT",{"1":"VIN_P","2":"GND","3":"+5V"},(99.06,30.48),"C19188491","Convertisseur 24 V → 5 V 0,5 A, SIP-3 (brochage 78xx)"),
 ("C2","Device:C_Polarized","22µF 25V","Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",{"1":"+5V","2":"GND"},(121.92,40.64),"","Électrolytique 22 µF 25 V Ø5"),
 ("JP1","Jumper:SolderJumper_2_Open","5V direct","Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm",{"1":"VIN","2":"+5V"},(60.96,58.42),"","Pont à souder : SEULEMENT si le câble amène 5 V (U1, D1 non montés)"),
 # UART
 ("R9","Device:R","220","%s"%FP_R,{"1":"IO17_TX","2":"TX_CABLE"},(38.1,96.52),"","Résistance série TX"),
 ("R10","Device:R","220","%s"%FP_R,{"1":"RX_CABLE","2":"IO16_RX"},(53.34,96.52),"","Résistance série RX"),
 # Volant
 ("J2","Connector:Screw_Terminal_01x04","VOLANT",FP_TB%(4,4),{"1":"+5V","2":"GND","3":"MPG_A","4":"MPG_B"},(38.1,144.78),"C474922","Bornier volant 60 mm : +5V, 0V, A, B"),
 ("D2","Device:D_Schottky","BAT43","Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal",{"1":"MPG_A","2":"ENC_A"},(55.88,137.16),"C2969830","Schottky petit signal (protège GPIO34 du 5 V)"),
 ("D3","Device:D_Schottky","BAT43","Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal",{"1":"MPG_B","2":"ENC_B"},(55.88,154.94),"C2969830","Schottky petit signal (protège GPIO35 du 5 V)"),
 ("R1","Device:R","4k7","%s"%FP_R,{"1":"+3V3","2":"ENC_A"},(76.2,124.46),"","Pull-up A"),
 ("R2","Device:R","4k7","%s"%FP_R,{"1":"+3V3","2":"ENC_B"},(88.9,124.46),"","Pull-up B"),
 ("C3","Device:C","1nF","Capacitor_THT:C_Disc_D3.0mm_W1.6mm_P2.50mm",{"1":"ENC_A","2":"GND"},(76.2,160.02),"","Filtre A (option, anti-parasites)"),
 ("C4","Device:C","1nF","Capacitor_THT:C_Disc_D3.0mm_W1.6mm_P2.50mm",{"1":"ENC_B","2":"GND"},(88.9,160.02),"","Filtre B (option, anti-parasites)"),
 # Boutons
 ("J3","Connector:Screw_Terminal_01x03","BOUTONS","pendant:TerminalBlock_2.54_1x03_Horizontal",{"1":"BTN_AXE","2":"BTN_PAS","3":"GND"},(38.1,182.88),"C474921","Bornier boutons AXE, PAS, 0V"),
 # ESP32
 ("U2","pendant:ESP32_DevKitC_V4","ESP32-DevKitC V4 (38 broches)","pendant:ESP32_DevKitC_V4_socket",{},(160.02,96.52),"","Module ESP32 38 broches sur 2 barrettes femelles 1×19"),
 # LED
 ("R3","Device:R","330","%s"%FP_R,{"1":"IO18_LX","2":"LED_X"},(220.98,60.96),"","LED X"),
 ("R4","Device:R","330","%s"%FP_R,{"1":"IO19_LY","2":"LED_Y"},(233.68,60.96),"","LED Y"),
 ("R5","Device:R","330","%s"%FP_R,{"1":"IO21_LZ","2":"LED_Z"},(246.38,60.96),"","LED Z"),
 ("R6","Device:R","330","%s"%FP_R,{"1":"IO22_L001","2":"LED_001"},(220.98,88.9),"","LED 0,01"),
 ("R7","Device:R","330","%s"%FP_R,{"1":"IO23_L01","2":"LED_01"},(233.68,88.9),"","LED 0,1"),
 ("R8","Device:R","330","%s"%FP_R,{"1":"IO27_L1","2":"LED_1"},(246.38,88.9),"","LED 1"),
 ("J4","Connector:Screw_Terminal_01x07","LED",FP_TB%(7,7),{"1":"LED_X","2":"LED_Y","3":"LED_Z","4":"LED_001","5":"LED_01","6":"LED_1","7":"GND"},(271.78,73.66),"C474925","Bornier 6 LED (anodes) + 0V commun"),
 # Réserve
 ("J5","Connector_Generic:Conn_01x06","RESERVE","Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",{"1":"+3V3","2":"IO32","3":"IO33","4":"IO4","5":"IO13","6":"GND"},(266.7,147.32),"","Barrette réserve (bouton/arrêt en plus, 4e axe…)"),
 # Trous
 ("H1","Mechanical:MountingHole","M2.5","MountingHole:MountingHole_2.7mm_M2.5",{},(200.66,160.02),"",""),
 ("H2","Mechanical:MountingHole","M2.5","MountingHole:MountingHole_2.7mm_M2.5",{},(213.36,160.02),"",""),
 ("H3","Mechanical:MountingHole","M2.5","MountingHole:MountingHole_2.7mm_M2.5",{},(226.06,160.02),"",""),
 ("H4","Mechanical:MountingHole","M2.5","MountingHole:MountingHole_2.7mm_M2.5",{},(238.76,160.02),"",""),
]
# ESP32-DevKitC V4 (doc Espressif) : J2 = broches 1-19, J3 = broches 20-38 (J3-k -> 19+k)
J2 = ["3V3","EN","VP","VN","IO34","IO35","IO32","IO33","IO25","IO26","IO27","IO14","IO12","GND","IO13","D2","D3","CMD","5V"]
J3 = ["GND","IO23","IO22","TX","RX","IO21","GND","IO19","IO18","IO5","IO17","IO16","IO4","IO0","IO2","IO15","D1","D0","CLK"]
ESP_NETS = {"3V3":"+3V3","5V":"+5V","GND":"GND","IO34":"ENC_A","IO35":"ENC_B","IO25":"BTN_AXE","IO26":"BTN_PAS",
  "IO17":"IO17_TX","IO16":"IO16_RX","IO18":"IO18_LX","IO19":"IO19_LY","IO21":"IO21_LZ","IO22":"IO22_L001",
  "IO23":"IO23_L01","IO27":"IO27_L1","IO32":"IO32","IO33":"IO33","IO4":"IO4","IO13":"IO13"}
def esp_pins():
    d={}
    for i,n in enumerate(J2): d[str(i+1)]=(n,ESP_NETS.get(n))
    for i,n in enumerate(J3): d[str(20+i)]=(n,ESP_NETS.get(n))
    return d
for p in PARTS:
    if p[0]=="U2":
        p[4].update({k:v[1] for k,v in esp_pins().items() if v[1]})
