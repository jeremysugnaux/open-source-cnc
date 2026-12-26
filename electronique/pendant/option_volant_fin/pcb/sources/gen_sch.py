import uuid, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import sx
from parts import PARTS, CUSTOM
OUT = sys.argv[1]
U = lambda: str(uuid.uuid4())
ROOT = U()
SYM = "/usr/share/kicad/symbols/%s.kicad_sym"

# ---- symboles faits ici (rectangle, broches à gauche / à droite)
def custom_symbol(name):
    pins = CUSTOM[name]
    G = [p for p in pins if p[2] == "G"]; D = [p for p in pins if p[2] == "D"]
    n = max(len(G), len(D)); h = (n + 1) * 2.54
    out = []
    for side, lst, x, ang in (("G", G, -10.16, 0), ("D", D, 10.16, 180)):
        for i, (num, nm, _) in enumerate(lst):
            out.append('(pin passive line (at %.2f %.2f %d) (length 2.54) (name "%s" (effects (font (size 1.27 1.27)))) (number "%s" (effects (font (size 1.27 1.27)))))' % (x, h / 2 - 2.54 * (i + 1), ang, nm, num))
    return ('(symbol "%s" (pin_names (offset 1.016)) (in_bom yes) (on_board yes)\n'
      ' (property "Reference" "U" (at 0 %.2f 0) (effects (font (size 1.27 1.27))))\n'
      ' (property "Value" "%s" (at 0 %.2f 0) (effects (font (size 1.27 1.27))))\n'
      ' (property "Footprint" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      ' (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))\n'
      ' (symbol "%s_0_1" (rectangle (start -7.62 %.2f) (end 7.62 %.2f) (stroke (width 0.254) (type default)) (fill (type background))))\n'
      ' (symbol "%s_1_1" %s))' % (name, h / 2 + 1.5, name, -h / 2 - 1.5, name, h / 2, -h / 2, name, "\n  ".join(out)))

open(os.path.join(OUT, "pendant.kicad_sym"), "w").write(
    '(kicad_symbol_lib (version 20220914) (generator pendant_gen)\n' + "\n".join(custom_symbol(n) for n in CUSTOM) + '\n)\n')

libsyms = {}; pininfo = {}
def load(lib_id):
    if lib_id in libsyms: return
    lib, name = lib_id.split(":")
    if lib == "pendant":
        s = sx.parse(custom_symbol(name))[0]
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
            ox, oy = 0, (-9 if k == "Reference" else 9)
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
for net, x, y in [("GND", 254.0, 20.32), ("+5V", 266.7, 20.32), ("+3V3", 279.4, 20.32), ("5V_ZERO", 292.1, 20.32)]:
    power(None, x, y, flag=True)
    if net in POWER: power(net, x, y)
    else: label(net, x, y, 0)

text("CÂBLE vers la prise RJ12 de la PiBot V5.88 : 3 = +5 V, 1 et 6 = 0 V, 4 = TX PiBot (GPIO0) -> RX_CABLE, 5 = RX PiBot (GPIO35) <- TX_CABLE", 15.24, 15.24, 1.8)
text("FluidNC : uart2 + uart_channel2, 1 000 000 bauds 8N1, niveaux 3,3 V", 15.24, 20.32, 1.5)
text("ESP32 = carte Waveshare ESP32-S3-Zero-M enfichée SUR le PCB (J4, J5, même face que le reste), achetée à part", 15.24, 180.34, 1.5)
text("VOLANT MPG 60 mm 100 PPR (5 V) : B5819W cathode côté volant + pull-up 4k7 vers 3,3 V", 15.24, 185.42, 1.5)
text("SÉLECTEUR D'AXE Legion MFR01 6 positions : 0 ARRÊT, 1 X, 2 Y, 3 Z, 4 A, 5 ARRÊT ; commun 0 V, pull-up internes", 15.24, 190.50, 1.5)
text("POUSSOIRS 12 x 12 x 12 (traversants), commun 0 V, pull-up internes", 15.24, 195.58, 1.5)
text("LED CMS rouges de pas sous la face, lumière amenée par une tige acrylique Ø 3", 15.24, 200.66, 1.5)
text("Tout est soudé par JLCPCB (Economic) ; trous M2,5 aux coins", 15.24, 205.74, 1.5)

sch = ('(kicad_sch (version 20230121) (generator eeschema) (uuid %s) (paper "A3")\n'
  '(title_block (title "Pendant FluidNC volant fin - carte unique sous la face (rév. C3)") (date "2026-12-26") (rev "C3") (company "open-source-cnc (jeremysugnaux)") (comment 1 "Volant 60 mm + sélecteur d\'axe + boutons pas/zéro/pause + 3 LED, ESP32-S3-Zero enfichable, UART + 5 V par la prise RJ12 de la PiBot V5.88") (comment 2 "Généré par electronique/pendant/option_volant_fin/pcb/sources/gen_sch.py"))\n'
  '(lib_symbols\n%s\n)\n%s\n(sheet_instances (path "/" (page "1")))\n)\n') % (ROOT, "\n".join(libsyms.values()), "\n".join(body))
open(os.path.join(OUT, "pendant_pcb.kicad_sch"), "w").write(sch)
print("schéma écrit", len(body))
