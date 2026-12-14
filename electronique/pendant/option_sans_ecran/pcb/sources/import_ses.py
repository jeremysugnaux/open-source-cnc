# /usr/bin/python3 import_ses.py board.kicad_pcb file.ses
import sys, pcbnew
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sx
b = pcbnew.LoadBoard(sys.argv[1])
ses = sx.parse(open(sys.argv[2]).read())[0]
def find(e, key):
    for x in e:
        if isinstance(x, list) and x and x[0] == key: yield x
routes = next(find(ses, 'routes'))
res = next(find(routes, 'resolution')); scale = float(res[2])  # units per um
def P(x, y): return pcbnew.VECTOR2I(int(round(float(x) / scale * 1000)), int(round(-float(y) / scale * 1000)))
nets = b.GetNetsByName()
nt = nv = 0
for no in find(routes, 'network_out'):
    for n in find(no, 'net'):
        name = n[1].strip('"'); ni = nets[name]
        for w in find(n, 'wire'):
            p = next(find(w, 'path')); layer = b.GetLayerID(p[1]); width = float(p[2])
            c = p[3:]
            pts = [P(c[i], c[i+1]) for i in range(0, len(c), 2)]
            for a, bb in zip(pts, pts[1:]):
                t = pcbnew.PCB_TRACK(b); t.SetStart(a); t.SetEnd(bb); t.SetLayer(layer)
                t.SetWidth(int(round(width / scale * 1000))); t.SetNet(ni); b.Add(t); nt += 1
        for v in find(n, 'via'):
            vv = pcbnew.PCB_VIA(b); vv.SetPosition(P(v[2], v[3])); vv.SetDrill(pcbnew.FromMM(0.4)); vv.SetWidth(pcbnew.FromMM(0.8))
            vv.SetNet(ni); vv.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); b.Add(vv); nv += 1
print("pistes", nt, "vias", nv)
pcbnew.SaveBoard(sys.argv[1], b)
