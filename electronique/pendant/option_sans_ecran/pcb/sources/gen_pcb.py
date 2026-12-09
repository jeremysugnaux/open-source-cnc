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
ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.2); ds.m_ViasMinSize = mm(0.6); ds.m_MinThroughDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.4)
nc = ds.m_NetSettings.m_DefaultNetClass
nc.SetClearance(mm(0.25)); nc.SetTrackWidth(mm(0.3)); nc.SetViaDiameter(mm(0.8)); nc.SetViaDrill(mm(0.4))
POWER_NETS = ["VIN", "VIN_P", "+5V", "GND", "+3V3"]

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

X0, Y0, W, H = 100.0, 100.0, 70.0, 50.0
# placement : ref -> (x, y, rot)
EX = 142.5  # centre ESP32
POS = {
 "U2": (EX, 125.0, 0),
 # bord haut (borniers tournés 180° : entrée des fils vers le bord)
 "J1": (117.0, 104.2, 180), "J2": (130.0, 104.2, 180), "J3": (140.6, 104.2, 180),
 "J5": (146.5, 104.2, 90),
 # bord bas
 "J4": (108.5, 145.8, 0),
 "C1": (137.0, 146.0, 0), "U1": (146.5, 146.2, 0), "C2": (158.6, 146.0, 0),
 # sous le module (entre les barrettes)
 "R1": (121.0, 116.8, 0), "R2": (131.0, 116.8, 0), "D2": (141.0, 116.8, 0), "D3": (151.5, 116.8, 0),
 "C3": (121.5, 120.4, 0), "C4": (126.5, 120.4, 0), "JP1": (133.0, 120.4, 0), "D1": (140.0, 120.4, 0),
 "R3": (121.0, 124.0, 0), "R4": (131.0, 124.0, 0), "R5": (141.0, 124.0, 0), "R6": (151.0, 124.0, 0),
 "R7": (121.0, 127.6, 0), "R8": (131.0, 127.6, 0), "R9": (141.0, 127.6, 0), "R10": (151.0, 127.6, 0),
 "H1": (103.0, 103.0, 0), "H2": (167.0, 103.0, 0), "H3": (103.0, 147.0, 0), "H4": (167.0, 147.0, 0),
}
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
    fp.SetOrientationDegrees(r)
    rf = fp.Reference()
    if ref.startswith("H") or ref == "U2" or ref.startswith("J"):
        rf.SetVisible(False)
    elif ref in ("C1", "C2"):
        c = fp.GetBoundingBox(False, False).GetCenter(); rf.SetPosition(pcbnew.VECTOR2I(c.x, c.y - mm(3.4))); rf.SetTextAngleDegrees(0)
    elif ref in ("C3", "C4", "JP1"):
        rf.SetLayer(pcbnew.F_Fab)
    elif ref[0] in "RDCJ" and not ref.startswith("J") or ref == "JP1" or ref == "U1":
        rf.SetPosition(fp.GetBoundingBox(False, False).GetCenter()); rf.SetTextAngleDegrees(0)
        rf.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); rf.SetTextThickness(mm(0.12))
    for p in fp.Pads():
        k = (ref, p.GetNumber())
        if k in pinnet and not pinnet[k].startswith("unconnected"):
            p.SetNet(net(pinnet[k]))
    b.Add(fp)

# contour 70 x 50, coins arrondis r=2
def seg(x1, y1, x2, y2, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pcbnew.VECTOR2I(mm(x1), mm(y1))); s.SetEnd(pcbnew.VECTOR2I(mm(x2), mm(y2)))
    s.SetLayer(layer); s.SetWidth(mm(w)); b.Add(s)
def arc(cx, cy, sx, sy, ang):
    s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_ARC)
    s.SetCenter(pcbnew.VECTOR2I(mm(cx), mm(cy))); s.SetStart(pcbnew.VECTOR2I(mm(sx), mm(sy)))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); b.Add(s)
R = 2.0; X1, Y1 = X0 + W, Y0 + H
seg(X0 + R, Y0, X1 - R, Y0); seg(X1, Y0 + R, X1, Y1 - R); seg(X1 - R, Y1, X0 + R, Y1); seg(X0, Y1 - R, X0, Y0 + R)
arc(X1 - R, Y0 + R, X1 - R, Y0, 90); arc(X1 - R, Y1 - R, X1, Y1 - R, 90); arc(X0 + R, Y1 - R, X0 + R, Y1, 90); arc(X0 + R, Y0 + R, X0, Y0 + R, 90)


# textes sérigraphie
def txt(t, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0):
    s = pcbnew.PCB_TEXT(b); s.SetText(t); s.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    s.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); s.SetTextThickness(mm(size * 0.15)); s.SetLayer(layer)
    s.SetTextAngleDegrees(rot); b.Add(s)
for x0, step, y, labs in [(117.0, -2.54, 109.4, ["24V", "0V", "TX", "RX"]), (130.0, -2.54, 109.4, ["5V", "0V", "A", "B"]),
                          (140.6, -2.54, 109.4, ["AXE", "PAS", "0V"]), (146.5, 2.54, 106.9, ["3V3", "32", "33", "4", "13", "0V"]),
                          (108.5, 2.54, 140.9, ["X", "Y", "Z", ".01", ".1", "1", "0V"])]:
    for i, t in enumerate(labs):
        txt(t, x0 + i * step, y, 0.8)
txt("PENDANT CNC rév. A", 106.6, 125.0, 1.0, rot=90)
txt("open-source-cnc", 104.6, 125.0, 0.8, rot=90)
B = pcbnew.B_SilkS
for t, yy in [("J1 CÂBLE : +24V 0V TX RX   J2 VOLANT : +5V 0V A B", 118.6),
              ("J3 BOUTONS : AXE PAS 0V   J5 : 3V3 32 33 4 13 0V", 122.2),
              ("J4 LED : X Y Z 0,01 0,1 1 0V (cathodes)  C3 C4 = 1nF", 125.8),
              ("JP1 : ponter SEULEMENT si le câble amène 5 V", 130.0),
              ("(alors ne pas monter D1 ni U1)   PENDANT CNC rév. A", 132.4)]:
    s_ = pcbnew.PCB_TEXT(b); s_.SetText(t); s_.SetPosition(pcbnew.VECTOR2I(mm(137), mm(yy)))
    s_.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); s_.SetTextThickness(mm(0.15)); s_.SetLayer(B); s_.SetMirrored(True); b.Add(s_)
open(os.path.join(OUT, "pos.py"), "w").write(repr(POS))
pcbnew.SaveBoard(os.path.join(OUT, "pendant_pcb.kicad_pcb"), b)
print("pcb ok", len(nets))
