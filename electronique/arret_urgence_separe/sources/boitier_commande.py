"""Gros plan du boîtier de commande, étape 1, lisible au téléphone. Usage : python3 boitier_commande.py DOSSIER"""
import sys, os
o=[]
def T(x,y,s,z=36,b=1,c="#111",a="start"): o.append(f'<text x="{x}" y="{y}" font-size="{z}" font-weight="{700 if b else 400}" fill="{c}" text-anchor="{a}">{s}</text>')
def R(x,y,w,h,f,s="#333",r=10,sw=4): o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def L(p,c,w): o.append(f'<polyline points="{" ".join(f"{x},{y}" for x,y in p)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
def fil(p,c,tag,x,y):
    L(p,"#111",22); L(p,c,15)
    if tag: R(x-75,y-36,150,72,"#fff","#111",36,5); T(x,y+15,tag,44,1,"#111","middle")
def vis(x,y): o.append(f'<circle cx="{x}" cy="{y}" r="22" fill="#dfe3e6" stroke="#333" stroke-width="5"/>')
def borne(x,y,n): R(x,y-32,200,64,"#1565c0","#0d3c78",0,4); T(x+100,y+14,f"borne {n}",40,1,"#fff","middle")
R(0,0,1080,1560,"#fff","#fff",0,0)
T(40,70,"Boîtier de commande, étape 1",50); T(40,120,"Boutons vus de derrière. Place des bornes supposée :",30,0,"#444"); T(40,158,"cherche le numéro gravé sur le bouton.",30,0,"#444")
for y,n,c in ((215,"VERT","#2e7d32"),(715,"ROUGE","#d32f2f")):
    R(330,y,620,400,"#eef0f1","#78909c",18,4); T(640,y+(232 if n=="VERT" else 215),n,54,1,c,"middle")
fil([(0,300),(420,300)],"#111","fil 2",175,300); fil([(0,530),(420,530)],"#111","fil 3",175,530); fil([(0,800),(420,800)],"#111","fil 1",175,800)
L([(420,1030),(1010,1030),(1010,300),(420,300)],"#111",22); L([(420,1030),(1010,1030),(1010,300),(420,300)],"#f4511e",15)
R(855,627,215,76,"#fff","#f4511e",12,4); T(962,660,"pont orange",30,1,"#bf360c","middle"); T(962,692,"déjà posé",28,0,"#bf360c","middle")
for y,n in ((300,"3"),(530,"4"),(800,"1"),(1030,"2")): vis(420,y); borne(460,y,n)
T(400,368,"2 fils sur cette vis : fil 2 et pont",28,0,"#444")
T(40,1180,"Où va l'autre bout, dans l'armoire",42)
for k,(a,b) in enumerate((("fil 1","WAGO, avec le fil blanc de l'AU"),("fil 2","K1, borne 13"),("fil 3","K1, borne 14"))):
    y=1240+74*k; R(40,y-30,130,60,"#fff","#111",30,5); T(105,y+13,a,36,1,"#111","middle"); T(195,y+13,b,38,0)
R(40,1445,1000,88,"#fff8e1","#f9a825",12,3); T(60,1482,"Le numéro du fil et celui de la borne sont différents :",31); T(60,1519,"fil 2 sur borne 3, fil 3 sur borne 4. C'est normal.",31,0)
open(os.path.join(sys.argv[1] if len(sys.argv)>1 else ".","boitier_commande_etape_1.svg"),"w").write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1560" width="1080" height="1560" font-family="DejaVu Sans, Arial, sans-serif">'+"\n".join(o)+"</svg>")
