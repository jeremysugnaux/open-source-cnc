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
POWER_NETS = ["+5V", "GND", "+3V3", "5V_ZERO"]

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
# Face avant du PCB (côté face du boîtier) : CMS, sélecteur, poussoirs, prises JST. Tout est sur cette face (Economic = une seule face), y compris les 2 barrettes de l'ESP32-S3-Zero.
def K(X, Y): return (139.0 + X, 190.0 - Y)
SEL = K(-20.0, 64.0)                                     # axe du sélecteur d'axe
SWC = {"SW2": K(12.0, 70.0), "SW3": K(-22.0, 33.0), "SW4": K(22.0, 33.0)}
POS = {k: (x - 6.25, y - 2.5, 0) for k, (x, y) in SWC.items()}
POS["SW1"] = (SEL[0], SEL[1], 0)
LEDC = [K(2.0, 59.5), K(12.0, 59.5), K(22.0, 59.5)]   # Y 59,5 : la tige Ø3 passe à 2 mm du bord de la Zero
for i, (x, y) in enumerate(LEDC):
    POS["D%d" % (11 + i)] = (x, y, 0)
    POS["R%d" % (11 + i)] = (x + 0.6, y - 2.8, 0)
ZERO_C = (4.0, 44.0)                                     # centre de la carte ESP32-S3-Zero (enfichée dessus, USB vers le bas = côté câble)
J4X, J5X = K(ZERO_C[0] + 7.62, 0)[0], K(ZERO_C[0] - 7.62, 0)[0]   # Zero vue de dessus, USB vers le bas : rangée 5V à droite
PIN1_KY = K(0, ZERO_C[1] - 10.16)[1]
POS.update({
 "J4": (J4X, PIN1_KY, 180), "J5": (J5X, PIN1_KY, 180),
 "J2": (166.4, 110.2, 180), "J1": (135.25, 165.8, 0),
 "D5": K(17.0, 43.0) + (0,), "C5": K(17.0, 46.5) + (0,), "C1": K(22.5, 43.5) + (90,), "C2": K(25.5, 43.5) + (90,),
 "R6": K(-11.0, 38.0) + (0,), "R7": K(-11.0, 41.0) + (0,),
 "D2": K(28.0, 64.0) + (0,), "D3": K(28.0, 67.5) + (0,), "R8": K(33.5, 64.0) + (0,), "R9": K(33.5, 67.5) + (0,),
 "H1": (103.5, 103.5, 0), "H2": (174.5, 103.5, 0), "H3": (106.0, 170.0, 0), "H4": (172.0, 170.0, 0),
})
DOS = ()   # plus rien au dos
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
    if ref in DOS:
        fp.Flip(fp.GetPosition(), False)
        fp.SetOrientationDegrees(0)            # (après Flip) broche 1 côté USB (bas de la carte), broches vers le haut
    else:
        fp.SetOrientationDegrees(r)
    rf = fp.Reference()
    if ref.startswith("H") or ref.startswith("J") or ref == "SW1":
        rf.SetVisible(False)
    else:
        rf.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); rf.SetTextThickness(mm(0.12)); rf.SetTextAngleDegrees(0)
        c = fp.GetBoundingBox(False, False).GetCenter()
        if ref.startswith("SW"):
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
for (x, y), t in zip(LEDC, [".01", ".1", "1"]):
    txt(t, x - 2.8, y + 0.4, 0.9)
for k, (x, y) in SWC.items():
    txt({"SW2": "PAS", "SW3": "ZERO", "SW4": "PAUSE"}[k], x, y + 7.6, 1.0)
txt("AXE : 0 X Y Z A 0", SEL[0], SEL[1] - 18.6, 1.0)
txt("VOLANT", 155.0, 102.0, 0.8)
txt("5V 0V TX RX", 139.0, 162.4, 0.8)
B = pcbnew.B_SilkS
for t, yy in [("PENDANT CNC volant fin rév. C3  (open-source-cnc, 26.12.2026)", 172.0),
              ("ESP32-S3-Zero sur l'autre face, USB vers le bas", 176.0)]:
    s_ = pcbnew.PCB_TEXT(b); s_.SetText(t); s_.SetPosition(pcbnew.VECTOR2I(mm(139), mm(yy)))
    s_.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0))); s_.SetTextThickness(mm(0.15)); s_.SetLayer(B); s_.SetMirrored(True); b.Add(s_)
# contour de la carte ESP32-S3-Zero (18 × 23,5) en sérigraphie dessus
zx, zy = K(*ZERO_C)
for (xa, ya, xb, yb) in [(-9, -11.75, 9, -11.75), (9, -11.75, 9, 11.75), (9, 11.75, -9, 11.75), (-9, 11.75, -9, -11.75)]:
    seg(zx + xa, zy + ya, zx + xb, zy + yb, pcbnew.F_SilkS, 0.12)
open(os.path.join(OUT, "pos.py"), "w").write(repr(POS))
pcbnew.SaveBoard(os.path.join(OUT, "pendant_pcb.kicad_pcb"), b)
print("pcb ok", len(nets))
