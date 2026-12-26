# Contrôle du brochage : ESP32-S3-Zero (doc Waveshare vue de dessus) contre les pastilles J4/J5 de la carte, + J1, J2, SW1.
# usage : /usr/bin/python3 verif_brochage.py [pendant_pcb.kicad_pcb]
import sys, pcbnew
b=pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else '../kicad/pendant_pcb.kicad_pcb')
def pads(ref):
    f=b.FindFootprintByReference(ref); out=[]
    for p in f.Pads():
        x=pcbnew.ToMM(p.GetPosition().x)-139; y=190-pcbnew.ToMM(p.GetPosition().y)
        out.append((p.GetNumber(),p.GetNetname(),round(x,2),round(y,2)))
    return out
# Zero vue de dessus (doc Waveshare, USB en haut) : gauche de haut en bas 5V GND 3V3 GP1..GP6 ; droite TX43 RX44 GP13..GP7
# Sur la carte la Zero a l'USB vers -Y : la rangée « gauche » est donc à +X, l'ordre part du côté USB (Y bas).
gauche=["5V","GND","3V3","GP1","GP2","GP3","GP4","GP5","GP6"]; droite=["GP43","GP44","GP13","GP12","GP11","GP10","GP9","GP8","GP7"]
attendu_net={"5V":"5V_ZERO","GND":"GND","3V3":"+3V3","GP1":"IO1_TX","GP2":"IO2_RX","GP3":"ENC_A","GP4":"ENC_B","GP5":"BTN_PAUSE","GP6":"BTN_PAS",
 "GP43":"","GP44":"LED_1","GP13":"LED_01","GP12":"LED_001","GP11":"SEL_A","GP10":"SEL_Z","GP9":"SEL_Y","GP8":"SEL_X","GP7":"BTN_ZERO"}
zc=(4,44); ok=True
allp=pads("J4")+pads("J5")
for rang,(nom_x) in ((gauche,zc[0]+7.62),(droite,zc[0]-7.62)):
    for i,broche in enumerate(rang):
        yy=round(44-10.16+2.54*i,2)
        p=[q for q in allp if abs(q[2]-nom_x)<0.05 and abs(q[3]-yy)<0.05]
        bon = len(p)==1 and p[0][1]==attendu_net[broche]
        ok&=bon
        print("%-5s X%6.2f Y%6.2f -> %-10s %s"%(broche,nom_x,yy,p[0][1] if p else "?", "OK" if bon else "FAUX"))
print("Zero:", "TOUT OK" if ok else "ERREUR")
for r in ("J1","J2","SW1"): print(r, sorted(pads(r)))
