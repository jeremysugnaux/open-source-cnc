import uuid, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import sx
from parts import PARTS, J2, J3, ESP_NETS
OUT = sys.argv[1]
U = lambda: str(uuid.uuid4())
ROOT = U()
SYM = "/usr/share/kicad/symbols/%s.kicad_sym"

# ---- symbole custom ESP32 DevKitC V4
def esp_symbol(name):
    pins = []
    for i, n in enumerate(J2):
        pins.append('(pin bidirectional line (at -15.24 %.2f 0) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%d" (effects (font (size 1.27 1.27)))))' % (22.86 - i*2.54, n, i+1))
    for i, n in enumerate(J3):
        pins.append('(pin bidirectional line (at 15.24 %.2f 180) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%d" (effects (font (size 1.27 1.27)))))' % (22.86 - i*2.54, n, 20+i))
    return ('(symbol "%s" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)\n'
      ' (property "Reference" "U" (at 0 27.94 0) (effects (font (size 1.27 1.27))))\n'
      ' (property "Value" "ESP32_DevKitC_V4" (at 0 -27.94 0) (effects (font (size 1.27 1.27))))\n'
      ' (property "Footprint" "pendant:ESP32_DevKitC_V4_socket" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      ' (property "Datasheet" "https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      ' (property "ki_description" "ESP32-DevKitC V4, 38 broches (J2 = 1-19, J3 = 20-38)" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      ' (symbol "ESP32_DevKitC_V4_0_1" (rectangle (start -12.7 25.4) (end 12.7 -25.4) (stroke (width 0.254) (type default)) (fill (type background))))\n'
      ' (symbol "ESP32_DevKitC_V4_1_1" %s))' % (name, "\n  ".join(pins)))

open(os.path.join(OUT, "pendant.kicad_sym"), "w").write(
    '(kicad_symbol_lib (version 20220914) (generator pendant_gen)\n' + esp_symbol("ESP32_DevKitC_V4") + '\n)\n')

libsyms = {}; pininfo = {}
def load(lib_id):
    if lib_id in libsyms: return
    lib, name = lib_id.split(":")
    if lib == "pendant":
        s = sx.parse(esp_symbol(name))[0]
    else:
        s = sx.find_symbol(SYM % lib, name)
    pininfo[lib_id] = sx.pins(s)
    s2 = list(s); s2[1] = '"%s"' % lib_id
    libsyms[lib_id] = sx.dump(s2)

body = []
def wire(x1, y1, x2, y2):
    body.append('(wire (pts (xy %.2f %.2f) (xy %.2f %.2f)) (stroke (width 0) (type default)) (uuid %s))' % (x1, y1, x2, y2, U()))
def label(name, x, y, ang):
    just = {0: "left bottom", 180: "right bottom", 90: "left bottom", 270: "right bottom"}[ang]
    body.append('(label "%s" (at %.2f %.2f %d) (fields_autoplaced) (effects (font (size 1.27 1.27)) (justify %s)) (uuid %s))' % (name, x, y, ang, just, U()))
def noconn(x, y):
    body.append('(no_connect (at %.2f %.2f) (uuid %s))' % (x, y, U()))
def text(t, x, y, size=1.27):
    body.append('(text "%s" (at %.2f %.2f 0) (effects (font (size %.2f %.2f) bold) (justify left bottom)) (uuid %s))' % (t, x, y, size, size, U()))

POWER = {"GND": "power:GND", "+5V": "power:+5V", "+3V3": "power:+3V3"}
instances = []
def place(ref, lib_id, value, fp, x, y, extra=None, in_bom=True, on_board=True):
    load(lib_id)
    props = [("Reference", ref, 0, -3), ("Value", value, 0, 3), ("Footprint", fp, 0, 0), ("Datasheet", "", 0, 0)]
    if extra: props += extra
    pstr = []
    pw = ref.startswith("#")
    for i, (k, v, dx, dy) in enumerate(props):
        hide = "" if (k == "Value" or (k == "Reference" and not pw)) else " hide"
        if pw:
            ox, oy = 0, (3.81 if lib_id == "power:GND" else (-3.81 if lib_id != "power:PWR_FLAG" else -4.5))
        elif lib_id.startswith("pendant"):
            ox, oy = 0, (-29 if k == "Reference" else 29)
        else:
            ox, oy = (6 if k in ("Reference", "Value") else 0) + dx, dy
        pstr.append('(property "%s" "%s" (at %.2f %.2f 0) (effects (font (size 1.27 1.27))%s))' % (k, v, x + ox, y + oy, hide))
    pins = " ".join('(pin "%s" (uuid %s))' % (p[0], U()) for p in pininfo[lib_id])
    body.append('(symbol (lib_id "%s") (at %.2f %.2f 0) (unit 1) (in_bom %s) (on_board %s) (dnp no) (uuid %s) %s %s (instances (project "pendant_pcb" (path "/%s" (reference "%s") (unit 1)))))'
                % (lib_id, x, y, "yes" if in_bom else "no", "yes" if on_board else "no", U(), " ".join(pstr), pins, ROOT, ref))

pwr_n = [0]
def power(net, x, y, flag=False):
    pwr_n[0] += 1
    if flag:
        place("#FLG%02d" % pwr_n[0], "power:PWR_FLAG", "PWR_FLAG", "", x, y, in_bom=False, on_board=False)
    else:
        place("#PWR%02d" % pwr_n[0], POWER[net], net, "", x, y, in_bom=False, on_board=False)

for ref, lib_id, value, fp, nets, (X, Y), lcsc, desc in PARTS:
    extra = [("LCSC", lcsc, 0, 0)] if lcsc else []
    if desc: extra.append(("Description", desc, 0, 0))
    place(ref, lib_id, value, fp, X, Y, extra)
    for num, nm, px, py, ang, ln, typ in pininfo[lib_id]:
        x, y = X + px, Y - py
        net = nets.get(num)
        d = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[int(ang)]
        L = 2.54
        if net is None:
            noconn(x, y); continue
        x2, y2 = x + d[0]*L, y + d[1]*L
        wire(x, y, x2, y2)
        if net in POWER:
            if net == "GND":
                # GND toujours vers le bas
                if d[1] == -1:  # pin vers le haut : rallonger
                    pass
                power(net, x2, y2)
            else:
                power(net, x2, y2)
        else:
            lang = {(-1, 0): 180, (1, 0): 0, (0, 1): 270, (0, -1): 90}[d]
            label(net, x2, y2, lang)

# drapeaux d'alimentation
for net, x, y in [("GND", 132.08, 20.32), ("VIN_P", 144.78, 20.32), ("+3V3", 157.48, 20.32), ("VIN", 170.18, 20.32)]:
    power(None, x, y, flag=True)
    if net in POWER: power(net, x, y)
    else: label(net, x, y, 0)

text("ALIMENTATION  (câble 4 fils depuis l'armoire : +24 V, 0 V, TX, RX)", 15.24, 17.78, 1.8)
text("JP1 : ponter SEULEMENT si le câble amène déjà 5 V (ne pas monter D1, U1)", 15.24, 68.58)
text("LIAISON SÉRIE vers PiBot (uart1, 115200 8N1) : TX_CABLE -> RX PiBot, RX_CABLE <- TX PiBot", 15.24, 81.28, 1.5)
text("VOLANT MPG 60 mm 100 PPR, alim 5 V", 15.24, 116.84, 1.8)
text("BAT43 (ou BAT85) cathode côté volant + pull-up 4k7 vers 3,3 V : le GPIO ne voit jamais 5 V", 101.6, 147.32)
text("SÉLECTEUR AXE (arrêt = aucune position)  +  BOUTONS ZÉRO / PAUSE, LED d'état", 15.24, 175.26, 1.8)
text("ESP32-DevKitC V4 38 broches sur barrettes femelles", 132.08, 66.04, 1.8)
text("SÉLECTEUR PAS (commun -> 0 V) ; entrées avec pull-up interne", 190.5, 48.26, 1.8)
text("RÉSERVE : GPIO4, 13, 14", 241.3, 132.08, 1.8)
text("Trous M2,5 aux coins (entraxe 64 x 44, plots du boîtier)", 190.5, 152.4)

sch = ('(kicad_sch (version 20230121) (generator eeschema) (uuid %s) (paper "A4")\n'
  '(title_block (title "Pendant FluidNC sans écran - carte ESP32") (date "2026-12-09") (rev "B") (company "open-source-cnc (jeremysugnaux)") (comment 1 "Volant 60 mm + sélecteurs axe/pas + bouton zéro, liaison UART vers PiBot V5.88") (comment 2 "Généré par electronique/pendant/pcb/sources/gen_sch.py"))\n'
  '(lib_symbols\n%s\n)\n%s\n(sheet_instances (path "/" (page "1")))\n)\n') % (ROOT, "\n".join(libsyms.values()), "\n".join(body))
open(os.path.join(OUT, "pendant_pcb.kicad_sch"), "w").write(sch)
print("schéma écrit", len(body))
