# /usr/bin/python3 gen_pcb.py OUTDIR  (pcbnew KiCad 7)
import sys, os, xml.etree.ElementTree as ET
import pcbnew
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import PARTS
OUT = sys.argv[1]
FPLIB = "/usr/share/kicad/footprints"
mm = pcbnew.FromMM
b = pcbnew.BOARD()
ds = b.GetDesignSettings()
# règles (JLCPCB standard très au-dessus)
ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.15); ds.m_ViasMinSize = mm(0.6); ds.m_MinThroughDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.4)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))
POWER_NETS = ["VIN", "VIN_P", "+5V", "GND", "+3V3", "VBUS"]

# nets + uuid des symboles (lien schéma <-> PCB)
root = ET.parse(os.path.join(OUT, "net.xml")).getroot()
tstamp = {c.get("ref"): (c.find("tstamps").text if c.find("tstamps") is not None else None) for c in root.iter("comp")}
pinnet = {}
for n in root.iter("net"):
    name = n.get("name").lstrip("/")
    for nd in n.iter("node"):
        pinnet[(nd.get("ref"), nd.get("pin"))] = name
nets = {}
def net(name):
    if name not in nets:
        ni = pcbnew.NETINFO_ITEM(b, name); b.Add(ni); nets[name] = ni
    return nets[name]

X0, Y0, W, H = 100.0, 100.0, 78.0, 80.0
# repère boîtier (X centré, Y depuis le bas = côté câble) -> KiCad : kx = 139 + X, ky = 190 - Y
# TOUT est sur la face avant du PCB (côté face du boîtier) : assemblage JLCPCB sur une seule face.
# placement : ref -> (x, y, rot)  (x, y = origine de l'empreinte)
SWC = {"SW1": (114.0, 115.0), "SW2": (114.0, 133.0), "SW3": (117.0, 157.0), "SW4": (161.0, 157.0)}
POS = {k: (x - 6.25, y - 2.5, 0) for k, (x, y) in SWC.items()}
LEDC = [(129.0, 115.0), (142.0, 115.0), (155.0, 115.0), (168.0, 115.0), (129.0, 133.0), (142.0, 133.0), (155.0, 133.0)]
for i, (x, y) in enumerate(LEDC):
    POS["D%d" % (11 + i)] = (x, y, 0)
    POS["R%d" % (11 + i)] = (x + 0.6, y + 2.8, 0)
POS.update({
 "J2": (168.0, 110.2, 180), "J1": (135.25, 165.8, 0),
 "U2": (167.5, 134.5, 0),
 # alimentation 24 V -> 5 V -> 3,3 V (bande entre la rangée « pas » et les boutons du bas)
 "C1": (124.8, 144.0, 90), "C2": (127.6, 144.0, 90), "U1": (131.0, 144.0, 0), "C3": (131.0, 140.4, 0),
 "L1": (136.0, 144.0, 0), "R2": (130.2, 147.8, 0), "R1": (133.4, 147.8, 0),
 "C4": (140.4, 144.0, 90), "C5": (142.9, 144.0, 90), "U3": (149.0, 144.0, 0), "C6": (154.6, 145.0, 90),
 "C7": (156.6, 128.6, 90), "C8": (156.6, 124.6, 90),
 # entrée câble, USB
 "D1": (150.0, 167.5, 0), "J3": (125.0, 176.3, 0), "D4": (125.0, 167.6, 0), "R3": (119.6, 167.6, 90), "R4": (130.5, 168.2, 90),
 # volant, UART, EN / BOOT
 "D2": (127.5, 121.4, 0), "D3": (127.5, 125.0, 0), "R8": (133.0, 121.4, 0), "R9": (133.0, 125.0, 0),
 "R6": (138.0, 121.4, 0), "R7": (138.0, 125.0, 0), "R5": (143.0, 121.4, 0), "C9": (143.0, 125.0, 0),
 "SW5": (150.5, 123.0, 0), "SW6": (150.0, 174.0, 0),
 "H1": (103.5, 103.5, 0), "H2": (174.5, 103.5, 0), "H3": (106.0, 170.0, 0), "H4": (172.0, 170.0, 0),
})
for ref, lib_id, value, fpid, pn, _, lcsc, desc in PARTS:
    lib, name = fpid.split(":")
    path = os.path.join(OUT, "pendant.pretty") if lib == "pendant" else os.path.join(FPLIB, lib + ".pretty")
    fp = pcbnew.FootprintLoad(path, name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref); fp.SetValue(value)
    if tstamp.get(ref): fp.SetPath(pcbnew.KIID_PATH("/" + tstamp[ref]))
    if lcsc: fp.SetProperty("LCSC", lcsc)
    x, y, r = POS[ref]
    fp.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    b.Add(fp)
    fp.SetOrientationDegrees(r)
    rf = fp.Reference()
    if ref.startswith("H") or ref.startswith("J") or ref == "U2":
        rf.SetVisible(False)
    else:
        rf.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); rf.SetTextThickness(mm(0.12)); rf.SetTextAngleDegrees(0)
        c = fp.GetBoundingBox(False, False).GetCenter()
        if ref in ("SW5", "SW6"):
            rf.SetPosition(pcbnew.VECTOR2I(c.x, c.y - mm(3.6)))
        elif ref.startswith("SW"):
            rf.SetPosition(pcbnew.VECTOR2I(c.x, c.y))
        else:
            rf.SetLayer(pcbnew.F_Fab); rf.SetPosition(c)   # CMS : repères sur le plan d'assemblage, pas en sérigraphie
    for p in fp.Pads():
        k = (ref, p.GetNumber())
        if k in pinnet and not pinnet[k].startswith("unconnected"):
            p.SetNet(net(pinnet[k]))

# contour 78 x 80, coins arrondis r=3
def seg(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def arc(cx, cy, sx, sy, ang):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(pcbnew.VECTOR2I(mm(cx), mm(cy))); s.SetStart(pcbnew.VECTOR2I(mm(sx), mm(sy)))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
R = 3.0; X1, Y1 = X0 + W, Y0 + H
# coins du haut arrondis ; coins du bas échancrés (R 5,5) : passage des 2 plots de vis du couvercle (boîtier bois)
import math
def arcpts(cx, cy, r, a0, a1, n=14):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
NR, NCY = 5.5, 179.5
dl = math.degrees(math.atan2(0.5, math.sqrt(NR**2 - 0.25)))
pts = [(X0 + R, Y0), (X1 - R, Y0)] + arcpts(X1 - R, Y0 + R, R, -90, 0)[1:] 
# échancrure droite : de (178, y) à (x, 180) en passant par l'intérieur de la carte
cxr, cxl = X1 - 2, X0 + 2
ar0 = math.degrees(math.atan2(-math.sqrt(NR**2 - 4), 2)) + 360    # point sur le bord droit
ar1 = 180 - dl                                                   # point sur le bord bas
pts += arcpts(cxr, NCY, NR, ar0, ar1)
al0 = dl                                                         # point sur le bord bas (gauche)
al1 = math.degrees(math.atan2(-math.sqrt(NR**2 - 4), -2))        # point sur le bord gauche
pts += arcpts(cxl, NCY, NR, al0, al1)
pts += arcpts(X0 + R, Y0 + R, R, 180, 270)
for (xa, ya), (xb, yb) in zip(pts, pts[1:] + pts[:1]):
    if abs(xa - xb) + abs(ya - yb) > 1e-6:
        seg(xa, ya, xb, yb)

# textes sérigraphie
def txt(t, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
    s = pcbnew.PCB_TEXT(b); s.SetText(t); s.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    s.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); s.SetTextThickness(mm(size * 0.15)); s.SetLayer(layer)
    s.SetTextAngleDegrees(rot); b.Add(s)
for (x, y), t in zip(LEDC, ["X", "Y", "Z", "A", ".01", ".1", "1"]):
    txt(t, x, y - 2.2, 1.0)
for k, (x, y) in SWC.items():
    txt({"SW1": "AXE", "SW2": "PAS", "SW3": "ZERO", "SW4": "PAUSE"}[k], x, y + 7.6, 1.0)
txt("VOLANT", 155.0, 102.0, 0.8)
txt("24V 0V TX RX", 139.0, 162.4, 0.8)
txt("USB", 125.0, 170.6, 0.8)
B = pcbnew.B_SilkS
for t, yy in [("PENDANT CNC volant fin rév. A  (open-source-cnc, 26.12.2026)", 140.0),
              ("Composants côté face : ne rien monter de ce côté", 143.0)]:
    s_ = pcbnew.PCB_TEXT(b); s_.SetText(t); s_.SetPosition(pcbnew.VECTOR2I(mm(139), mm(yy)))
    s_.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); s_.SetTextThickness(mm(0.15)); s_.SetLayer(B); s_.SetMirrored(True); b.Add(s_)
open(os.path.join(OUT, "pos.py"), "w").write(repr(POS))
pcbnew.SaveBoard(os.path.join(OUT, "pendant_pcb.kicad_pcb"), b)
print("pcb ok", len(nets))
