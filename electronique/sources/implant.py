import sys; sys.path.insert(0,'/home/claude/gen')
from svglib import S
W,H=2350,1360
s=S(W,H)
RD="#c62828"; BL="#1565c0"; GY="#2e7d32"; OR="#ef6c00"; PU="#6a1b9a"; DK="#333"
k=1.15
s.text(20,36,"Armoire électrique CNC — plan d'implantation (plaque de montage, flancs, fond)",24,bold=True)
s.text(20,60,"Rév. A du 6 déc. 2026 · Rittal AX 1057.000 (500×700×250) · plaque de montage 450×675×2,5 · dessin à l’échelle (vues de face et flancs : 1 mm = 1,15 px), cotes en mm à reporter au mètre",14,fill="#555")
# ---------- FRONT VIEW
OX,OY=80,175
def P(x,y): return OX+x*k, OY+y*k
s.text(OX,OY-75,"Vue de face, porte ouverte (plaque de montage)",16,bold=True)
# cabinet inner outline 500x700 (plate centered: 25 / 12.5)
cx0,cy0=P(-25,-12.5)
s.rect(cx0,cy0,500*k,700*k,fill="none",stroke="#999",sw=1.5,rx=2,dash="8,5")
s.text(cx0+4,cy0-6,"intérieur armoire 500 × 700",11,fill="#777")
x0,y0=P(0,0); s.rect(x0,y0,450*k,675*k,fill="#eceff1",stroke=DK,sw=2,rx=1)
def R(x,y,w,h,fill="#fff",stroke=DK,sw=1.3,dash=None):
    a,b=P(x,y); s.rect(a,b,w*k,h*k,fill=fill,stroke=stroke,sw=sw,rx=1,dash=dash)
def T(x,y,t,size=11,**kw):
    a,b=P(x,y); s.text(a,b,t,size,**kw)
# goulottes
GC="#cfd8dc"
for (x,y,w,h,n) in [(0,0,25,675,""),(425,0,25,675,""),(25,0,400,25,"G1"),(25,195,400,25,"G2"),(215,385,210,25,"G3"),(215,650,210,25,"G4")]:
    R(x,y,w,h,fill=GC,stroke="#78909c")
    for yy in range(int(y)+8,int(y+h)-4,12) if h>w else []:
        a,b=P(x+4,yy); s.pl([(a,b),(a+(w-8)*k,b)],"#90a4ae",1)
    for xx in range(int(x)+8,int(x+w)-4,12) if w>h else []:
        a,b=P(xx,y+4); s.pl([(a,b),(a,b+(h-8)*k)],"#90a4ae",1)
T(3,340,"goulotte 25×40 · 230 V + broche",10,rot=-90,fill=RD,bold=True)
T(447,250,"goulotte 25×40 · signaux 24 V, LiYCY, 36 V",10,rot=90,fill=BL,bold=True)
# rails
for yc in (110,285):
    R(28,yc-17.5,394,35,fill="#b0bec5",stroke="#607d8b")
    T(30,yc+30 if yc==285 else yc+28,"",9)

def comp(x,yc,w,h,lab,fill,sub=None,lsize=10):
    R(x,yc-h/2,w,h,fill=fill,stroke=DK,sw=1.5)
    a,b=P(x+w/2,yc)
    s.text(a+4,b,lab,lsize,anchor="middle",bold=True,rot=-90)
def terms(x,yc,cols,lab):
    # cols list of colors; 5.2 mm each, height 48.5
    xx=x; R(xx,yc-24,9.5,48,fill="#546e7a"); xx+=9.5
    for c in cols: R(xx,yc-24.25,5.2,48.5,fill=c,stroke="#444",sw=0.6); xx+=5.2
    R(xx,yc-24,2.2,48,fill="#90a4ae",sw=0.6); xx+=2.2
    R(xx,yc-24,9.5,48,fill="#546e7a"); xx+=9.5
    a,b=P((x+xx)/2,yc+38); s.text(a,b,lab,10,anchor="middle",bold=True)
    return xx
# rail 1
comp(40,110,18,85,"F1 C10",'#fff9c4')
e=terms(64,110,["#a1887f"]*2+["#64b5f6"]*2+["#81c784"]*8,"X1 230 V")
comp(165,110,17.5,85,"K1 22.32",'#ffe0b2')
comp(192,110,6.2,93,"",'#ffe0b2'); a,b=P(195,163); s.text(a,b,"KA1",10,anchor="middle",bold=True)
comp(215,110,52.5,90,"G2 HDR-60-24",'#c8e6c9',lsize=11)
comp(285,110,40,125.2,"G1 XDR-240E-36",'#bbdefb',lsize=11)
R(338,70,80,80,fill="none",stroke="#999",dash="4,3"); T(343,108,"réserve",10,fill="#777"); T(343,121,"≈ 80 mm",10,fill="#777")
# rail 2
R(35,262,115,46,fill="none",stroke="#999",dash="4,3"); T(42,282,"réserve rail 2",10,fill="#777"); T(42,295,"(relais, pendant…)",10,fill="#777")
e3=terms(165,285,(["#ef9a9a"]*10)+(["#64b5f6"]*10)+["#81c784"],"X3 24 V")
e2=terms(315,285,(["#ffcc80"]*5)+(["#b0bec5"]*5),"X2 36 V")

# VFD
R(60,440,130,175,fill="#ffe0b2",stroke=DK,sw=1.8)
T(125,505,"U1 VFD",13,anchor="middle",bold=True); T(125,522,"Huanyang 2,2 kW",11,anchor="middle"); T(125,537,"≈ 130 × 175",11,anchor="middle"); T(125,552,"prof. ≈ 175",11,anchor="middle"); T(125,567,"(à mesurer)",10,anchor="middle",fill=RD)
# VFD clearance zones
R(60,310,130,130,fill=OR,stroke=OR,sw=0.8,dash="3,3"); 
a,b=P(60,310); s.add(f'<rect x="{a:.1f}" y="{b:.1f}" width="{130*k:.1f}" height="{130*k:.1f}" fill="{OR}" fill-opacity="0.10" stroke="none"/>')
s.o.pop(-2)
T(125,370,"air chaud ↑",10,anchor="middle",fill=OR,bold=True); T(125,383,"130 mm libres",10,anchor="middle",fill=OR); T(125,396,"(≥ 120 conseillé)",10,anchor="middle",fill=OR)
T(125,640,"60 mm + fond ↓ (≥ 50)",10,anchor="middle",fill=OR,bold=True)
# PiBot
R(262,440,156,105,fill="#e1bee7",stroke=PU,sw=1.8)
T(340,480,"A1 PiBot V5.88",12,anchor="middle",bold=True,fill=PU); T(340,496,"PCB 146,5 × 87",10,anchor="middle"); T(340,510,"boîtier DIN ≈ 156 × 105",10,anchor="middle"); T(340,524,"(boîtier : à mesurer)",10,anchor="middle",fill=RD)
T(225,500,"≥ 70",10,anchor="middle",fill=OR,bold=True)
a,b=P(190,505); s.pl([(a,b),(a+72*k,b)],OR,1.2)
R(262,560,156,80,fill="none",stroke="#999",dash="4,3"); T(270,600,"réserve (relais broche, etc.)",10,fill="#777")
# PE stud
a,b=P(42,645); s.circle(a,b,7,fill="#81c784",stroke=GY,sw=2); T(52,649,"goujon PE M6 (plaque)",10,fill=GY,bold=True)
# dims
def hdim(x1,x2,y,t):
    a,b=P(x1,y); c,d=P(x2,y); s.pl([(a,b),(c,d)],"#555",1); s.pl([(a,b-5),(a,b+5)],"#555",1); s.pl([(c,d-5),(c,d+5)],"#555",1); s.text((a+c)/2,b-4,t,11,anchor="middle",fill="#333")
def vdim(x,y1,y2,t):
    a,b=P(x,y1); c,d=P(x,y2); s.pl([(a,b),(c,d)],"#555",1); s.pl([(a-5,b),(a+5,b)],"#555",1); s.pl([(c-5,d),(c+5,d)],"#555",1); s.text(a-5,(b+d)/2,t,11,anchor="middle",fill="#333",rot=-90)
hdim(0,450,-40,"450")
vdim(-45,0,675,"675")
vdim(-22,0,110,"110"); vdim(-22,110,285,"175")
hdim(0,60,700,"60"); hdim(60,190,700,"130"); hdim(262,418,700,"156")
T(470,110,"← axe rail 1 : y = 110",11,fill="#455a64"); T(470,285,"← axe rail 2 : y = 285",11,fill="#455a64")
T(470,205,"← goulotte GT2 : y 195–220",11,fill="#455a64"); T(470,13,"← goulotte GT1 : y 0–25",11,fill="#455a64")
T(470,397,"← GT3 : y 385–410 (x 215–425)",11,fill="#455a64"); T(470,662,"← GT4 : y 650–675 (x 215–425)",11,fill="#455a64")
T(470,445,"← VFD et PiBot : haut à y = 440",11,fill="#455a64")
T(0,735,"Cotes depuis le coin haut gauche de la plaque. Axes de rail = trous de fixation du rail (vis M5 ou rivets, tous les ≈ 100 mm).",11,fill="#333")
T(0,750,"Ordre sur rail 1 (flux du courant) : F1 → X1 → K1 → KA1 → G2 → G1. Sur rail 2 : X3 (24 V) puis X2 (36 V), séparés par une butée.",11,fill="#333")

# ---------- LEFT FLANK
LX,LY=900,175
def L(x,y): return LX+x*k, LY+y*k
s.text(LX,LY-40,"Flanc GAUCHE (vu de l'extérieur)",16,bold=True)
a,b=L(0,0); s.rect(a,b,250*k,700*k,fill="#f5f5f5",stroke=DK,sw=2,rx=2)
s.text(a+250*k-4,b-6,"avant (porte) →",11,anchor="end",fill="#555"); s.text(a+4,b-6,"← fond",11,fill="#555")
def lcirc(x,y,r,fill,lab,sub):
    a,b=L(x,y); s.circle(a,b,r*k,fill=fill,stroke=DK,sw=1.8); s.text(a-r*k-8,b+4,lab,12,anchor="end",bold=True)
    s.text(a-r*k-8,b+19,sub,10,anchor="end",fill="#555")
# grille sortie
a,b=L(85,50); s.rect(a,b,80*k,80*k,fill="#e0e0e0",stroke=DK,sw=1.5)
for i in range(6):
    s.pl([(a+6,b+10+i*13),(a+80*k-6,b+10+i*13)],"#777",1.5)
s.text(a+40*k,b+80*k+16,"sortie d'air Elmeko GV 80",11,anchor="middle",bold=True); s.text(a+40*k,b+80*k+30,"découpe 68×68 · centre y 90, x 125",10,anchor="middle",fill="#555")
# Q0
a,b=L(160,230); s.rect(a-32*k,b-32*k,64*k,64*k,fill="#ffeb3b",stroke=DK,sw=1.8,rx=3); s.circle(a,b,18*k,fill=RD,stroke=DK); s.pl([(a-16*k,b),(a+16*k,b)],"#fff",4)
s.text(a-40*k,b+4,"Q0",13,anchor="end",bold=True); s.text(a-40*k,b+19,"centre y 230, x 160",10,anchor="end",fill="#555")
lcirc(160,350,15,"#e53935","S2 Arrêt","Ø 22,5 · y 350, x 160")
lcirc(160,420,15,"#43a047","S1 Marche","Ø 22,5 · y 420, x 160")
s.lines(LX,LY+700*k+25,["Cotes : y depuis le haut de l'armoire,","x depuis le FOND (paroi arrière).","Boutons à 90 mm de l'avant : leurs corps","(≈ 50 mm) passent devant les appareils","de la plaque. Monter à blanc avant de percer.","Perçage Q0 : selon sa notice (Ø 22,5 + 2 vis ?)"],11,lh=15)

# ---------- RIGHT FLANK
RX,RY=1260,175
def Rr(x,y): return RX+x*k, RY+y*k
s.text(RX,RY-40,"Flanc DROIT (vu de l'extérieur)",16,bold=True)
a,b=Rr(0,0); s.rect(a,b,250*k,700*k,fill="#f5f5f5",stroke=DK,sw=2,rx=2)
s.text(a+4,b-6,"← avant (porte)",11,fill="#555"); s.text(a+250*k-4,b-6,"fond →",11,anchor="end",fill="#555")
a,b=Rr(85,570); s.rect(a,b,80*k,80*k,fill="#e0e0e0",stroke=DK,sw=1.5); s.circle(a+40*k,b+40*k,34*k,fill="#fff",stroke="#777")
s.text(a+40*k,b-10,"E1 ventilateur LV 80",12,anchor="middle",bold=True)
s.text(a+40*k,b+80*k+16,"entrée d'air, centre y 610, x 125",10,anchor="middle",fill="#555")
s.text(a+40*k,b+80*k+30,"découpe 68×68 (même que GV 80)",10,anchor="middle",fill=RD)
s.lines(RX,RY+700*k+25,["Air : entre en bas à droite (LV 80),","balaye la PiBot puis le VFD,","sort en haut à gauche (grille GV 80).","Pas de sortie = pas de débit : la grille","est obligatoire, même découpe 68 × 68.","Rien de chaud sous la PiBot."],11,lh=15)

# ---------- GLAND PLATE
GX,GY=1610,180
gk=1.0
s.text(GX,GY-80,"Fond : plaque passe-câbles (vue de dessus)",16,bold=True)
s.text(GX,GY-60,"≈ 401 × 221 mm (rechange Rittal 2576.100, à vérifier sur ta plaque)",11,fill="#555")
def G(x,y): return GX+x*gk, GY+y*gk
a,b=G(0,0); s.rect(a,b,401*gk,221*gk,fill="#f5f5f5",stroke=DK,sw=2,rx=2)
s.text(a+200,b-6,"fond (plaque de montage)",10,anchor="middle",fill="#555"); s.text(a+200,b+221*gk+14,"avant (porte)",10,anchor="middle",fill="#555")
def gl(x,y,d,c,t):
    a,b=G(x,y); s.circle(a,b,d/2*gk,fill="#fff",stroke=c,sw=2); s.text(a,b+4,t,9,anchor="middle",bold=True,fill=c)
gl(35,65,20,RD,"230"); gl(80,65,20,PU,"BR")
for i,t in enumerate(["X","Y1","Y2","Z"]): gl(130+i*32,65,16,OR,t)
for i,t in enumerate(["X","Y1","Y2","Z"]): gl(262+i*32,65,16,BL,t)
for i,t in enumerate(["B1","B2","B3","B4","B5","B6"]): gl(198+i*32,145,16,GY,t)
gl(166,145,16,RD,"AU"); gl(134,145,16,"#777","P")
s.lines(GX,GY+221*gk+40,[
"M20 : 230 = secteur · BR = broche (laiton CEM conseillé)",
"M16 orange : 36 V des moteurs X, Y1, Y2, Z (FD 810 2×1)",
"M16 bleu : signaux moteurs (LiYCY 4×0,25)",
"M16 vert : capteurs B1…B6 · AU = arrêt d'urgence déporté",
"P = palpeur d'outil (réserve)",
"Pas 32 mm (M16) / 45 mm (M20). Côté gauche = puissance,",
"côté droit = signaux, comme les goulottes.",
"→ 16 × M16 + 2 × M20 (la liste en prévoit 14 + 2 :",
"   en ajouter 2 pour l'AU et le palpeur)."],11,lh=16)

# ---------- TABLE
TX,TY=1610,640
s.text(TX,TY,"Dimensions utilisées (L × H × P, mm)",15,bold=True)
rows=[("Plaque Rittal 5051.376","450 × 675 × 2,5","fiche Rittal ✓"),
("Armoire AX 1057.000","500 × 700 × 250","Rittal ✓ (plaque AE : 449 × 670)"),
("G1 XDR-240E-36","40 × 125,2 × 116","fiche Mean Well ✓"),
("G2 HDR-60-24","52,5 × 90 × 54,5","Mean Well (non retéléchargée)"),
("K1 Finder 22.32","17,5 × ≈85 × ≈64","largeur ✓ Finder, H/P estimées"),
("KA1 Finder 38.51","6,2 × ≈93 × ≈77","estimé (série 38)"),
("F1 C10 1P+N","18 × ≈85","dépend du modèle acheté"),
("Borniers PT 2,5","5,2 × 48,5 (pas 5,2)","Phoenix, clones à vérifier"),
("A1 PiBot V5.88","PCB 146,5 × 87","Tindie PiBot ✓ ; boîtier DIN inconnu"),
("U1 VFD Huanyang 2,2 kW","≈130 × 175 × 175","forum MyCNCUK, à mesurer"),
("Goulotte Sygonix","25 × 40","Conrad ✓"),
("E1 Elmeko LV 80 / GV 80","80 × 80, découpe 68 × 68","fiche Elmeko GV 80 ✓, Conrad ✓"),
("Q0 TC-LW26-20","≈64 × 64 façade","estimé, notice à lire")]
for i,(a1,b1,c1) in enumerate(rows):
    y=TY+24+i*19
    if i%2==0: s.rect(TX-4,y-14,700,19,fill="#f5f5f5",stroke="none",sw=0,rx=0)
    s.text(TX,y,a1,11,bold=True); s.text(TX+210,y,b1,11); s.text(TX+390,y,c1,11,fill=("#2e7d32" if "✓" in c1 else RD))
s.text(TX,TY+24+len(rows)*19+6,"✓ = lu sur une fiche technique aujourd'hui. Le reste : mesurer à réception avant de percer.",11,fill="#555",italic=True)

# ---------- NOTES
NX,NY=1610,1000
s.text(NX,NY,"Règles suivies et points à vérifier",15,bold=True)
s.lines(NX,NY+22,[
"• Séparation : 230 V et broche dans la goulotte gauche, signaux à droite.",
"  Si un câble signal croise un câble de puissance : à 90°.",
"• VFD en bas, près de l'entrée d'air froid et du presse-étoupe broche",
"  (câble moteur le plus court possible, moins de parasites).",
"• PiBot à ≥ 70 mm du VFD, câbles LiYCY blindés, blindage au PE.",
"• Alims : ≈ 20 mm libres dessus/dessous (goulottes). Vérifier la",
"  notice Mean Well (montage vertical, borniers en haut/bas).",
"• Profondeur utile derrière la porte ≈ 200 mm : le VFD (≈ 175)",
"  passe juste. Mesurer avant de choisir le modèle de VFD.",
"• Goulottes : ≈ 2,1 m utilisés (GT1, GT2 400 ; GT3, GT4 210 ; 2 × 675).",
"• Rails : 2 × 394 mm dans le rail Delock 1 m.",
"• Tout le 230 V à faire contrôler par un électricien avant mise",
"  sous tension. AU = toujours coupure de K1 câblée en dur."],12,lh=17)
s.text(20,H-15,"Plan de principe à l'échelle, non certifié. Repères identiques au schéma électrique (schema_armoire_CNC rév. B).",11,fill="#777",italic=True)
s.save(sys.argv[1])
