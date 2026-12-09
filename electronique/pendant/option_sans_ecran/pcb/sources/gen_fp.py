import sys, os, uuid
OUT=sys.argv[1]
os.makedirs(os.path.join(OUT,"pendant.pretty"),exist_ok=True)
U=lambda: str(uuid.uuid4())
L=[]
L.append('(footprint "ESP32_DevKitC_V4_socket" (version 20221018) (generator pendant_gen) (layer "F.Cu")')
L.append(' (descr "ESP32-DevKitC V4 38 broches sur 2 barrettes femelles 1x19. Rangée J3 doublée : entraxe 25,4 mm (DevKitC) ou 22,86 mm (clones étroits). Antenne côté +X.")')
L.append(' (tags "ESP32 DevKitC socket")')
L.append(' (attr through_hole)')
L.append(' (fp_text reference "REF**" (at -20 -16.2) (layer "F.SilkS") (effects (font (size 1 1) (thickness 0.15))))')
L.append(' (fp_text value "ESP32_DevKitC_V4_socket" (at 0 16.5) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
def line(x1,y1,x2,y2,layer,w):
    L.append(' (fp_line (start %.3f %.3f) (end %.3f %.3f) (stroke (width %.2f) (type solid)) (layer "%s"))'%(x1,y1,x2,y2,w,layer))
def rect(x1,y1,x2,y2,layer,w):
    line(x1,y1,x2,y1,layer,w);line(x2,y1,x2,y2,layer,w);line(x2,y2,x1,y2,layer,w);line(x1,y2,x1,y1,layer,w)
# contour module (approx 54,4 x 27,9)
rect(-27.2,-13.95,27.2,13.95,"F.Fab",0.1)
rect(-24.45,-14.25,24.45,-11.15,"F.CrtYd",0.05)
rect(-24.45,8.61,24.45,14.25,"F.CrtYd",0.05)
# barrettes (sérigraphie)
rect(-24.2,-14.0,24.2,-11.4,"F.SilkS",0.12)
rect(-24.2,8.86,24.2,14.0,"F.SilkS",0.12)
# antenne
rect(21.2,-7,27.2,7,"F.Fab",0.1)
L.append(' (fp_text user "ANTENNE" (at 24.8 0 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))')
L.append(' (fp_text user "USB" (at -25.8 0 90) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))')
L.append(' (fp_text user "ESP32-DevKitC V4 (38 br.)" (at 0 -6) (layer "F.Fab") (effects (font (size 1 1) (thickness 0.15))))')
L.append(' (fp_text user "J3 : 25,4 mm (rangée ext.) ou 22,86 mm (int.)" (at 0 6) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))')
J2=["3V3","EN","VP","VN","34","35","32","33","25","26","27","14","12","GND","13","D2","D3","CMD","5V"]
J3=["GND","23","22","TX","RX","21","GND","19","18","5","17","16","4","0","2","15","D1","D0","CLK"]
def pad(num,x,y,sq=False):
    L.append(' (pad "%s" thru_hole %s (at %.3f %.3f) (size 1.7 1.7) (drill 1.0) (layers "*.Cu" "*.Mask"))'%(num,"rect" if sq else "circle",x,y))
for k in range(19):
    x=22.86-k*2.54
    pad(str(k+1),x,-12.7,k==0)
    pad(str(20+k),x,12.7,k==0)
    pad(str(20+k),x,10.16,k==0)
    # petits repères de broche
    L.append(' (fp_text user "%s" (at %.3f -10.3 90) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1)) (justify right)))'%(J2[k],x))
    L.append(' (fp_text user "%s" (at %.3f 8.3 90) (layer "F.Fab") (effects (font (size 0.6 0.6) (thickness 0.1)) (justify left)))'%(J3[k],x))
L.append(')')
open(os.path.join(OUT,"pendant.pretty","ESP32_DevKitC_V4_socket.kicad_mod"),"w").write("\n".join(L)+"\n")
print("fp ok")

# bornier 3 pôles 2,54 sans les trous de détrompage Phoenix (borniers génériques KF128 / DG128)
src=open("/usr/share/kicad/footprints/TerminalBlock_Phoenix.pretty/TerminalBlock_Phoenix_MPT-0,5-3-2.54_1x03_P2.54mm_Horizontal.kicad_mod").read().splitlines()
dst=[l for l in src if "np_thru_hole" not in l]
dst=[l.replace('(footprint "TerminalBlock_Phoenix_MPT-0,5-3-2.54_1x03_P2.54mm_Horizontal"','(footprint "TerminalBlock_2.54_1x03_Horizontal"') for l in dst]
open(os.path.join(OUT,"pendant.pretty","TerminalBlock_2.54_1x03_Horizontal.kicad_mod"),"w").write("\n".join(dst)+"\n")
