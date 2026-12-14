import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svglib import S
W,H=2300,1660
s=S(W,H)
BR="#6d4c41"; BL="#1565c0"; GY="#2e7d32"; RD="#c62828"; OR="#ef6c00"; PU="#6a1b9a"; DK="#333"
s.text(20,36,"Armoire électrique CNC (Teys Cocset modifiée) — schéma électrique",24,bold=True)
s.text(20,60,"Rév. F du 10 déc. 2026 · coffret Schneider Spacial S3D 600×500×250 · PiBot V5.88 Ultra · 4× iCL57-23 · VFD Huanyang 2,2 kW · 6 capteurs 24 V · sélecteur broche S3 · remplace la rév. E",14,fill="#555")
# zones
s.rect(15,80,935,1100,fill="#fff4f2",stroke=RD,sw=2,rx=10,dash="10,6")
s.text(30,104,"ZONE 230 V AC — danger · fil H07V-K 1,5 mm² : brun L, bleu N, vert-jaune PE",15,bold=True,fill=RD)
s.rect(965,80,1320,1100,fill="#f1f6ff",stroke=BL,sw=2,rx=10,dash="10,6")
s.text(980,104,"ZONE TRÈS BASSE TENSION 36 V / 24 V DC · fil H05V-K 0,75 mm² : rouge +24, noir 0 V · signaux en UNITRONIC FD CY blindé",15,bold=True,fill=BL)

def box(x,y,w,h,title,lines=(),fill="#fff",tc="#222",size=12):
    s.rect(x,y,w,h,fill=fill)
    s.text(x+w/2,y+18,title,14,anchor="middle",bold=True,fill=tc)
    s.lines(x+8,y+36,list(lines),size)
def wire(pts,c,sw=2.5,dash=None): s.pl(pts,c,sw,dash)
def lab(x,y,t,c,anchor="start",size=11): s.text(x,y,t,size,anchor=anchor,bold=True,fill=c)

# ---- 230 V chain (vertical, left)
box(40,125,250,75,"X0 secteur 230 V, 10 A",["cordon T12 → C13 10 A, 1,8 m","embase C14 TRU, flanc droit"],fill="#fde0dc")
box(40,240,210,85,"Q0 interrupteur général",["TRU TC-LW26-20, 20 A, rouge/jaune","sur le FLANC de l'armoire","2 pôles utilisés : L et N"],fill="#fffde7")
box(40,365,210,70,"F1 disjoncteur C10 1P+N",["rail DIN, 1 module 18 mm","pas de FI : celui de la maison (30 mA)"])
for y0,y1 in ((200,240),(325,365)):
    wire([(105,y0),(105,y1)],BR); wire([(185,y0),(185,y1)],BL)
lab(110,222,"L",BR); lab(190,222,"N",BL)
# PE from secteur
wire([(60,200),(60,215),(28,215),(28,560),(40,560)],GY,2.5)
lab(32,230,"PE",GY)
# X1
s.rect(40,470,520,90,fill="#fff")
s.text(48,488,"X1 — bornier 230 V (gris L, bleu N, vert-jaune PE)",13,bold=True)
cells=[("L1",BR),("L2",BR),("N1",BL),("N2",BL)]+[(f"PE{i}",GY) for i in range(1,9)]
xs={}
for i,(t,c) in enumerate(cells):
    x=48+i*42; s.rect(x,498,36,50,fill="#fff",stroke=c,sw=2,rx=2); s.text(x+18,528,t,11,anchor="middle",bold=True,fill=c); xs[t]=x+18
s.text(48+12*42+4,520,"pont FBS",10,fill="#555")
s.text(48+12*42+4,533,"L1–L2, N1–N2",10,fill="#555")
s.text(48+12*42+4,546,"PE1…PE8",10,fill="#555")
wire([(105,435),(105,455),(xs["L1"],455),(xs["L1"],498)],BR)
wire([(185,435),(185,448),(xs["N1"],448),(xs["N1"],498)],BL)
wire([(40,560),(40,575),(xs["PE1"],575),(xs["PE1"],548)],GY)
# G2 24 V (avant K1)
box(40,640,230,95,"G2 alim 24 V DC",["Mean Well HDR-60-24, 60 W, rail DIN","L · N · PE → +V / −V","reste sous tension pendant un AU"],fill="#e8f5e9")
wire([(xs["L2"],548),(xs["L2"],610),(110,610),(110,640)],BR)
wire([(xs["N2"],548),(xs["N2"],620),(160,620),(160,640)],BL)
wire([(xs["PE2"],548),(xs["PE2"],630),(230,630),(230,640)],GY)
# K1
box(330,640,270,120,"K1 contacteur Finder 22.32",["22.32.0.024.4320 : 2 NO 25 A","bobine A1/A2 24 V (AC/DC)","pôle 1 : L → L'   pôle 2 : N → N'","+ bloc auxiliaire Finder 022.33 (2 NO) :","13-14 auto-maintien · 23-24 → PiBot"],fill="#fff3e0")
wire([(xs["L1"],548),(xs["L1"],600),(400,600),(400,640)],BR)
wire([(xs["N1"],548),(xs["N1"],592),(500,592),(500,640)],BL)
lab(405,632,"L",BR); lab(505,632,"N",BL)
# outputs L' N'
wire([(400,760),(400,800)],BR); wire([(500,760),(500,812)],BL)
lab(405,790,"L'",BR); lab(505,790,"N'",BL)
s.text(640,775,"L' / N' : coupés par l'AU et par Arrêt",12,bold=True,fill=OR)
s.text(640,791,"2 fils par borne de K1 (embouts doubles)",11,fill="#555")
# G1 36 V
box(40,860,250,95,"G1 alim moteurs 36 V DC",["Mean Well XDR-240E-36","240 W · 6,66 A · rail DIN","L · N · FG → +V / −V (iCL57 : 20–50 V)"],fill="#e3f2fd")
wire([(400,800),(120,800),(120,860)],BR); wire([(500,812),(170,812),(170,860)],BL)
wire([(xs["PE3"],548),(xs["PE3"],585),(310,585),(310,840),(250,840),(250,860)],GY)
# VFD
box(330,860,300,150,"U1 variateur Huanyang 2,2 kW",["HY02D223B (230 V mono → 3~ 0–400 Hz)","entrée R/S (= L'/N') · PE","sortie U · V · W → broche","PD001 = 1 (marche par bornier)","PD002 = 1 (vitesse par 0–10 V)","commande (en haut à droite) ← PiBot :","FOR (via S3) · DCM · VI · ACM (0–10 V)"],fill="#fff3e0")
wire([(400,800),(400,860)],BR); wire([(500,812),(500,860)],BL)
s.dot(400,800,BR); s.dot(500,812,BL)
wire([(xs["PE4"],548),(xs["PE4"],578),(615,578),(615,860)],GY)
# Broche
box(330,1060,300,100,"M1 broche 2,2 kW refroidie air",["ÖLFLEX CHAIN 809 CY 4G1 blindé 5 m","U · V · W + PE · presse-étoupe M20 laiton CEM","blindage → PE côté VFD (360° si laiton)"],fill="#fff")
for i,(t) in enumerate(["U","V","W"]):
    x=380+i*50; wire([(x,1010),(x,1060)],PU); lab(x+4,1040,t,PU)
wire([(600,1010),(600,1060)],GY); lab(604,1040,"PE",GY)
# PE list
box(660,860,270,250,"Terre (PE) — bornes X1:PE1…9",["PE1 arrivée secteur","PE2 alim 24 V   PE3 alim 36 V","PE4 VFD + blindage broche","PE5 plaque de montage (goujon)","PE6 porte (tresse)","PE7 châssis machine ≥ 2,5 mm²","PE8 0 V 24 V (PELV, 1 seul point)","PE9 réserve","barrette PE : blindages (signaux","moteurs, commande VFD, AU)"],size=12)
s.text(30,1172,"Fil PE : vert-jaune 1,5 mm² dans l'armoire, 2,5 mm² vers le châssis. Tout le 230 V passe dans sa propre goulotte.",12,fill=RD)

# ---- 24 V control (ladder)
cx,cy=990,560
s.rect(cx-10,cy-30,575,620,fill="#fffef5",stroke=OR,sw=2,rx=8)
s.text(cx,cy-8,"Commande 24 V : Marche / Arrêt / AU → K1, verrou broche S3",15,bold=True,fill=OR)
X=cx+60
s.text(X-40,cy+25,"+24 V",13,bold=True,fill=RD); s.text(X+10,cy+25,"(X3 : +24)",11,fill="#555")
def contact(x,y,label,nc,sub, c=DK):
    s.pl([(x,y),(x,y+15)],c,2); s.pl([(x,y+35),(x,y+50)],c,2)
    if nc:
        s.pl([(x-12,y+15),(x+6,y+37)],c,2); s.pl([(x-14,y+15),(x+2,y+15)],c,2)
    else:
        s.pl([(x-12,y+17),(x,y+35)],c,2)
    s.text(x+20,y+24,label,12,bold=True); s.text(x+20,y+40,sub,11,fill="#555")
def hcontact(x,y,nc,label,c=DK):
    # contact horizontal entre x et x+50
    s.pl([(x,y),(x+15,y)],c,2); s.pl([(x+35,y),(x+50,y)],c,2)
    if nc:
        s.pl([(x+15,y-12),(x+37,y+6)],c,2); s.pl([(x+15,y-14),(x+15,y+2)],c,2)
    else:
        s.pl([(x+17,y-12),(x+35,y)],c,2)
    s.text(x+25,y-18,label,11,anchor="middle",bold=True,fill=c)
y=cy+32
s.pl([(X,y),(X,y+10)],RD,2.5); y+=10
contact(X,y,"S0 arrêt d'urgence, 1er contact NF (11-12)",True,"Pizzato ES AC31003, boîtier déporté sur la machine"); y+=50
contact(X,y,"S2 bouton Arrêt rouge (NF 11-12)",True,"XB5AA42, flanc : fin de séance (coupe moteurs + VFD)"); y+=50
s.pl([(X,y),(X,y+15)],DK,2); y+=15
s.dot(X,y)
s.pl([(X,y),(X+250,y)],DK,2)
contact(X,y,"S1 Marche (NO 13-14)",False,"XB5AA31 vert, flanc")
contact(X+250,y,"",False,"")
s.text(X+270,y+24,"K1 aux. 13-14 (NO)",12,bold=True); s.text(X+270,y+40,"Finder 022.33 : auto-maintien",11,fill="#555")
y+=50; s.pl([(X,y),(X+250,y)],DK,2); s.dot(X,y); s.pl([(X,y),(X,y+20)],DK,2); y+=20
def coil(x,y,label,sub):
    s.pl([(x,y),(x,y+10)],DK,2); s.rect(x-16,y+10,32,30,fill="#fff",stroke=DK,sw=2,rx=1); s.pl([(x,y+40),(x,y+55)],DK,2)
    s.text(x-20,y+22,"A1",10,anchor="end"); s.text(x-20,y+40,"A2",10,anchor="end")
    s.text(x+24,y+24,label,12,bold=True); s.text(x+24,y+40,sub,11,fill="#555")
coil(X,y,"K1 bobine 24 V","(plus de relais KA1 : remplacé par le bloc 022.33)")
y+=55; s.pl([(X,y),(X,y+10)],DK,2.5)
s.text(X-40,y+25,"0 V",13,bold=True,fill=DK); s.text(X+10,y+25,"(X3 : 0 V)",11,fill="#555")
# entrée AU PiBot : S0 21-22 en série avec K1 23-24
ay=cy+345
s.text(cx,ay,"Entrée AU de la PiBot (contact sec IN + COM) : S0 21-22 en série avec K1 23-24",12,bold=True)
s.pl([(cx+10,ay+30),(cx+60,ay+30)],PU,2); hcontact(cx+60,ay+30,True,"S0 21-22 (NF)",PU)
s.pl([(cx+110,ay+30),(cx+200,ay+30)],PU,2); hcontact(cx+200,ay+30,False,"K1 23-24 (NO)",PU)
s.pl([(cx+250,ay+30),(cx+300,ay+30)],PU,2)
s.text(cx+310,ay+34,"→ PiBot IN « AU »",12,bold=True,fill=PU)
s.text(cx+10,ay+52,"Ouvert si AU enfoncé OU si K1 est retombé (rouge, coupure) : FluidNC le sait toujours.",11,fill="#555")
# S3 sélecteur broche
by=ay+85
s.text(cx,by,"S3 sélecteur BROCHE, 2 positions fixes : XB5AD21 + ZBE101 (2 NO)",12,bold=True,fill=RD)
s.text(cx+10,by+17,"position USINAGE = contacts fermés · position OUTIL (changement de fraise) = contacts ouverts",11,fill="#555")
s.pl([(cx+10,by+48),(cx+60,by+48)],PU,2); hcontact(cx+60,by+48,False,"S3-1 13-14",PU); s.pl([(cx+110,by+48),(cx+150,by+48)],PU,2)
s.text(cx+158,by+52,"en série dans FOR : relais PiBot NO → S3-1 → FOR du VFD",11,bold=True,fill=PU)
s.pl([(cx+10,by+82),(cx+60,by+82)],PU,2); hcontact(cx+60,by+82,False,"S3-2 23-24",PU); s.pl([(cx+110,by+82),(cx+150,by+82)],PU,2)
s.text(cx+158,by+86,"→ PiBot IN « porte » (FluidNC safety_door_pin)",11,bold=True,fill=PU)
s.lines(cx,by+112,[
"• OUTIL : la broche ne peut PAS démarrer (FOR coupé en dur), FluidNC se met en pause",
"  « porte ouverte ». Moteurs sous tension = axes tenus, zéro gardé, VFD reste allumé.",
"• Retour sur USINAGE puis « reprise » (cycle start) : la broche redémarre, le programme continue.",
"• Rouge S2 = fin de séance (coupe moteurs + VFD, homing ensuite). AU = urgence."],11,lh=15)

# ---- Distribution TBT top
# X3 24V
s.rect(990,125,540,95,fill="#fff")
s.text(998,143,"X3 — bornier 24 V (+24 ×10 gris, 0 V ×10 bleus, PE)",13,bold=True)
for i in range(10):
    x=998+i*26; s.rect(x,152,22,28,fill="#fff",stroke=RD,sw=2,rx=2); s.text(x+11,171,"+",12,anchor="middle",bold=True,fill=RD)
    s.rect(x,184,22,28,fill="#fff",stroke=BL,sw=2,rx=2); s.text(x+11,203,"0",11,anchor="middle",bold=True,fill=BL)
s.rect(1262,170,24,28,fill="#fff",stroke=GY,sw=2,rx=2); s.text(1274,189,"PE",9,anchor="middle",bold=True,fill=GY)
s.lines(1295,160,["+24 : PiBot, circuit Marche/AU,","6 capteurs, ventilateur, réserve","0 V relié au PE en 1 seul point","(PELV) → X1:PE8"],11,lh=14)
# G2 → X3 link

# X2 36V
s.rect(1560,125,330,95,fill="#fff")
s.text(1568,143,"X2 — bornier 36 V (+36 ×5, 0 V ×5)",13,bold=True)
for i in range(5):
    x=1568+i*30; s.rect(x,152,26,28,fill="#fff",stroke=OR,sw=2,rx=2); s.text(x+13,171,"+36",9,anchor="middle",bold=True,fill=OR)
    s.rect(x,184,26,28,fill="#fff",stroke=DK,sw=2,rx=2); s.text(x+13,203,"0V",9,anchor="middle",bold=True)
s.lines(1725,160,["1 arrivée G1","+ 4 moteurs","chute FD 810 2×1 depuis G1"],11,lh=14)
# --- liaisons alims -> borniers TBT (traversent la frontière des zones)
# G2 24 V -> X3
wire([(270,665),(290,665),(290,566),(650,566),(650,166),(990,166)],RD,2.2)
wire([(270,680),(300,680),(300,571),(660,571),(660,198),(990,198)],DK,2.2)
lab(278,658,"+V",RD); lab(278,695,"−V",DK)
s.text(672,300,"G2 +V → X3 +24 (rouge 0,75 mm²)",11,bold=True,fill=RD)
s.text(672,315,"G2 −V → X3 0 V (noir 0,75 mm²)",11,bold=True,fill=DK)
s.text(672,330,"traversent vers la zone TBT",11,fill="#555",italic=True)
# G1 36 V -> X2 (par la gauche et le haut)
wire([(40,895),(20,895),(20,113),(1580,113),(1580,125)],OR,2.2)
wire([(40,910),(24,910),(24,118),(1600,118),(1600,125)],DK,2.2)
s.text(1560,240,"↑ G1 +V → +36 (orange), G1 −V → 0 V (noir), arrivée par le haut",11,bold=True,fill=OR)
s.text(1560,254,"chute FD 810 2×1 · 0 V 36 V séparé du PE",11,fill="#555",italic=True)

# PiBot
px,py=1580,290
s.rect(px,py,330,480,fill="#ede7f6",stroke=PU,sw=2,rx=8)
s.text(px+165,py+22,"A1 PiBot V5.88 Ultra (FluidNC)",15,anchor="middle",bold=True,fill=PU)
pl=["ALIM 12–24 V : + ← X3 +24 / − ← X3 0 V",
"(jamais plus de 24 V)",
"",
"Entrées isolées (10) :",
"  IN fin de course X     ← B1",
"  IN fin de course Y1    ← B2",
"  IN fin de course Y2    ← B3",
"  IN fin de course Z     ← B4",
"  IN B5 / B6 (selon config)",
"  IN palpeur d'outil",
"  IN arrêt d'urgence     ← S0 21-22 + K1 23-24",
"  IN porte (safety_door) ← S3-2",
"",
"Sorties drivers (5 V) :",
"  X · Y1 · Y2 · Z : STEP · DIR · EN · GND",
"",
"Broche :",
"  0–10 V + GND  → VFD VI / ACM  (W1, ←)",
"  relais NO/COM → VFD FOR / DCM (W1, ←)",
"  (option : Modbus RS485 → VFD RS+/RS−)",
"",
"Connecteurs JST XH 2,54 (kit de câbles)","Antenne Wi-Fi hors du coffret (traversée SMA)",
"Brochage exact : wiki PiBot à vérifier"]
s.lines(px+10,py+46,pl,12,lh=18.5)
s.text(px+10,py+470,"",11)

# iCL57 x4
mx=1940
for i,n in enumerate(["X","Y1","Y2","Z"]):
    y=290+i*125
    s.rect(mx,y,320,105,fill="#fff",stroke=DK,sw=1.5,rx=6)
    s.text(mx+10,y+20,f"M{i+2} Leadshine iCL57-23 — axe {n}",13,bold=True)
    s.lines(mx+10,y+40,["+V / GND ← X2 (+36 / 0 V)","   câble ÖLFLEX FD 810 2×1, presse-étoupe M16","PUL · DIR · ENA ← PiBot, UNITRONIC FD CY 4×0,25","   blindage à la barrette PE (armoire), M16"],11,lh=15)
    wire([(1910,y+52),(mx,y+52)],PU,1.8,dash="6,4")
    wire([(1890,212),(1925,212),(1925,y+30),(mx,y+30)],OR,1.8)
s.text(1940,800,"Niveau des entrées PUL/DIR/ENA (5 V ou 24 V) : vérifier",11,fill=RD)
s.text(1940,815,"l'étiquette de l'iCL57 (sortie PiBot = 5 V)",11,fill=RD)

# Capteurs
sx,sy=1580,820
s.rect(sx,sy,680,180,fill="#fff",stroke=DK,sw=1.5,rx=6)
s.text(sx+10,sy+20,"B1…B6 capteurs inductifs IWF12-04NO-L22, M12, 24 V (JLCMC)",13,bold=True)
s.lines(sx+10,sy+40,["brun → X3 +24 · bleu → X3 0 V · noir (signal) → entrée PiBot en direct",
"B1 X · B2 Y1 · B3 Y2 · B4 Z · B5/B6 : fins de course ou réserve selon le manuel",
"câble d'origine (capteur fixe) ou UNITRONIC FD CY (en chaîne), un M16 chacun",
"À VÉRIFIER : sortie NPN ou PNP (« NO » = normalement ouvert). Les entrées",
"PiBot acceptent NPN/contact sec ; un capteur PNP demande le cavalier inverse",
"ou un autre capteur. Tester chaque capteur au multimètre avant de câbler."],12,lh=18)
for i in range(6):
    x=sx+400+i*42
s.pl([(sx+300,sy),(sx+300,770)],PU,1.8,dash="6,4")

# Ventilateur + palpeur
box(990,240+40,270,110,"E1 ventilateur à filtre 24 V",["Elmeko LV 80, 2,6 W, + / − sur X3","+ via thermostat B8 (NO, ≈ 35 °C, rail 1)","en bas du flanc gauche, sous le VFD","grille GV 80 en haut du flanc droit"],fill="#fff")
box(1280,280,280,95,"Palpeur de longueur d'outil",["sur l'entrée palpeur de la PiBot","presse-étoupe M16 (réserve)","option : pendant PiBot V4 (RJ12)"],fill="#fff")
# VFD control box
box(990,400,500,120,"W1 commande du VFD : PiBot A1 → U1 (TBT)",["4 fils, UNITRONIC FD CY 4×0,25 blindé ≤ 1 m :","FOR ← S3-1 ← relais NO · DCM ← relais COM (M3)","VI ← 0–10 V · ACM ← GND 0–10 V (vitesse S)","blindage au PE d'un seul côté (VFD) · noms à confirmer"],fill="#fff3e0",size=11)
# 4 liaisons PiBot (bornes broche) -> W1 -> bornier de commande de U1 (zone 230 V)
ctl=[("FOR","relais NO"),("DCM","relais COM"),("VI","0–10 V"),("ACM","GND 0–10 V")]
for k,(tv,tp) in enumerate(ctl):
    y=440+15*k; xv=956-6*k; yh=844-6*k; xu=592-28*k
    if k==0:
        wire([(1580,y),(1555,y)],PU,1.8,dash="6,4"); wire([(1515,y),(1490,y)],PU,1.8,dash="6,4")
        s.pl([(1555,y),(1545,y),(1528,y-8)],RD,2); s.pl([(1520,y),(1515,y)],RD,2)
        s.text(1535,y-10,"S3-1",9,anchor="middle",bold=True,fill=RD)
    else:
        wire([(1580,y),(1490,y)],PU,1.8,dash="6,4")
        s.text(1500,y-3,tp,9,fill=PU)
    wire([(990,y),(xv,y),(xv,yh),(xu,yh),(xu,860)],PU,1.8,dash="6,4")
    s.dot(xu,860,PU,2.5)
    s.text(xu+3,856,tv,9,bold=True,fill=PU)
s.text(625,816,"W1 : commande broche PiBot → U1 (FOR, DCM, VI, ACM)",10.5,bold=True,fill=PU)

# Legend
ly=1195
s.rect(15,ly,2270,440,fill="#fafafa",stroke="#999",sw=1,rx=8)
s.text(30,ly+24,"Légende",14,bold=True)
leg=[(BR,"L phase 230 V (brun)"),(BL,"N neutre (bleu)"),(GY,"PE terre (vert-jaune)"),(PU,"violet : U V W broche (plein), signaux PiBot (pointillé)"),(OR,"+36 V moteurs"),(RD,"+24 V"),(DK,"0 V 24 V / 36 V (noir)")]
for i,(c,t) in enumerate(leg):
    x=[30,290,550,800,1290,1500,1700][i]; s.pl([(x,ly+45),(x+40,ly+45)],c,3, dash="6,4" if "pointillé" in t else None); s.text(x+48,ly+49,t,12)
s.text(30,ly+82,"Points incertains à vérifier avant de câbler",14,bold=True,fill=RD)
s.lines(30,ly+104,[
"1. Brochage PiBot V5.88 Ultra (n° des entrées, entrée AU, cavalier NPN/PNP, sortie 0–10 V et relais) : pas de schéma public trouvé, suivre le wiki PiBot.",
"2. Bornes de commande du VFD Huanyang : les noms (VI/AVI, ACM, FOR, DCM) et les paramètres PD001/PD002 dépendent de la version ; lire la notice livrée.",
"3. Capteurs IWF12-04NO-L22 : NPN ou PNP à confirmer ; niveau d'entrée des iCL57-23 (5 V ou 24 V) à confirmer.",
"4. Marquage des bornes de puissance du Finder 22.32 (pôles 1 et 2) : suivre l'étiquette du contacteur.",
"5. Changement de fraise : S3 sur OUTIL (broche verrouillée en dur + pause FluidNC), PAS le rouge : le VFD ne doit pas être coupé/remis des dizaines de fois par heure. Polarité de safety_door_pin et de l'entrée AU à régler à l'essai.",
"6. Après Arrêt/AU, le Z n'a plus de couple : vérifier à la mise en service qu'il ne descend pas tout seul (vis 16×5). Sinon, poser l'outil avant de couper. Refaire le homing après Arrêt/AU.",
],12,lh=18)
s.text(30,ly+232,"Sécurité",14,bold=True,fill=RD)
s.lines(30,ly+254,[
"• L'arrêt d'urgence coupe toujours la bobine de K1 en direct (câblage en dur), jamais seulement par logiciel ou par le pendant. S3 verrouille la broche en dur, en plus du M5 logiciel.",
"• Tout le câblage 230 V (Q0, F1, K1, VFD, alims, PE) doit être contrôlé par un électricien avant la première mise sous tension (en Suisse : OIBT, contrôle et mesure d'isolement/continuité PE).",
"• Pas de FI dans l'armoire : la prise doit être protégée par le FI 30 mA de la maison. Si le VFD le fait déclencher, prévoir un FI de type F ou B, pas le retirer.",
"• Couper Q0 et attendre 5 min (condensateurs du VFD) avant d'ouvrir et de toucher aux borniers.",
],12,lh=18)
s.text(30,ly+340,"Changements depuis la rév. A : Q0 sur le flanc (TC-LW26-20) au lieu du rail · F1 en 1P+N · bouton Arrêt ajouté · auto-maintien par relais KA1 (K1 sans contact aux.) · AU déporté en boîtier ·",12,fill="#555")
s.text(30,ly+358,"alim 36 V XDR-240E-36 sur rail · ventilateur 24 V · repères (Q0, F1, K1, KA1, G1, G2, U1, A1, S0–S2, X1–X3) identiques au plan d'implantation.",12,fill="#555")
s.text(30,ly+376,"Rév. C : coffret Schneider S3D 500×500 · arrivée par cordon T12 + embase C14 · AU Pizzato + 2e NF · fils 0,75 rouge/noir · UNITRONIC FD CY · broche 5 m · barrette PE des blindages · antenne hors coffret. Rév. D : liaisons G2 → X3 et G1 → X2 dessinées. Rév. E : liaisons PiBot → U1 (W1 : FOR, DCM, VI, ACM) dessinées.",12,fill="#555")
s.text(30,ly+394,"Rév. F (10 déc.) : coffret 600×500 · sélecteur broche S3 (XB5AD21 + ZBE101) dans FOR + entrée porte FluidNC · relais KA1 remplacé par le bloc auxiliaire Finder 022.33 sur K1 (13-14 auto-maintien, 23-24 en série avec l'AU vers la PiBot).",12,fill="#555")
s.text(30,ly+418,"Schéma de principe, non certifié. Les repères correspondent au plan d'implantation (implantation_armoire_CNC).",11,fill="#777",italic=True)
s.save(sys.argv[1])
