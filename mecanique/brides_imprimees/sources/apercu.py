import sys; sys.path.insert(0,sys.argv[1]); out=sys.argv[2]
sys.argv=['x',out]
from bride_came import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as P, Circle, Rectangle
def came_a(x,y,d,direction):
    """came dont l'appui est a la distance d de la vis, poussant vers direction (deg)"""
    best=min((abs(q.bounds[2]-d),t) for t in range(-180,180) for q in [affinity.rotate(S,t,origin=(0,0))]
             if 3<=sum(c[1] for c in q.exterior.coords if abs(c[0]-q.bounds[2])<.02)/max(1,sum(abs(c[0]-q.bounds[2])<.02 for c in q.exterior.coords))<=7.5)
    return affinity.translate(affinity.rotate(affinity.rotate(S,best[1],origin=(0,0)),direction,origin=(0,0)),x,y),best
fig,a=plt.subplots(figsize=(11,9.5)); a.set_aspect('equal')
a.add_patch(Rectangle((-275,-420),550,650,fc="#f1e2c6",ec="#7a5a30"))
ins=[(x,y) for x in (-225,-135,-45,45,135,225) for y in range(-395,206,100)]
for p in ins: a.add_patch(Circle(p,3.5,fc="#333"))
for x in(-180,-90,0,90,180):
    for y in(-345,-245,-45,55): a.add_patch(Circle((x,y),4,fc="w",ec="#888"))
X0,Y0,W,D=-176,-341,200,130
a.add_patch(Rectangle((X0,Y0),W,D,fc="#b9c4cf",ec="#333",lw=1.5)); a.text(X0+W/2,Y0+D/2,"ta pièce\n(ici 200 × 130)",ha='center',va='center',fontsize=13)
for p in((-180,-245),(-90,-345),(0,-345)): a.add_patch(Circle(p,4,fc="#d22",ec="k"))
formes=[Polygon(box(X0,Y0,X0+W,Y0+D).exterior)]
def pose(ix,iy,direction,n,col):
    ecart=(ix-(X0+W)) if direction==180 else (iy-(Y0+D))
    sommes={sum(c):c for k in range(4) for c in itertools.combinations(CALES,k)}
    s=next(s for s in sorted(sommes) if 31<=ecart-s<=44.5); pos=(X0+W) if direction==180 else Y0+D
    for L in sommes[s]:
        r=box(pos+.05,iy-CW/2,pos+L,iy+CW/2) if direction==180 else box(ix-CW/2,pos+.05,ix+CW/2,pos+L)
        formes.append(r); a.add_patch(P(list(r.exterior.coords),fc="#8cc98c",ec="#264")); a.text(r.centroid.x,r.centroid.y,str(L),ha='center',va='center',fontsize=10); pos+=L
    q,b=came_a(ix,iy,ecart-s,direction); formes.append(q)
    a.add_patch(P(list(q.exterior.coords),fc=col,ec="#620",lw=1.3)); a.add_patch(Circle((ix,iy),5,fc="#444"))
    a.text(ix+(0 if direction!=180 else -2),iy-22 if direction==180 else iy+22,n,fontsize=14,weight='bold',ha='center',va='center'); print(n,"ecart",ecart,"cales",sommes[s],"came",round(ecart-s,1),b)
pose(135,-295,180,"1","#f6a04d"); pose(-45,-95,270,"2","#f6a04d")
for i,j in itertools.combinations(range(len(formes)),2):
    ar=formes[i].intersection(formes[j]).area; assert ar<30,(i,j,ar)
for p in ins:
    pass
a.annotate("pions",(-90,-345),(-150,-392),fontsize=12,color="#b00",arrowprops=dict(arrowstyle='->',color="#b00"))
a.annotate("came (vis M6 × 50\ndans un insert)",(-27,-95),(60,0),fontsize=12,arrowprops=dict(arrowstyle='->'))
a.annotate("cales",(-21,-165),(40,-165),fontsize=12,color="#264",arrowprops=dict(arrowstyle='->',color="#264"))
a.set_xlim(-280,280);a.set_ylim(-425,50);a.axis('off');a.set_title("Serrer 1 (côté droit) puis 2 (derrière), levier dans le sens horaire",fontsize=14)
plt.tight_layout();plt.savefig(out+"/images/mode_emploi.png",dpi=130)
# rendu 3D
import numpy as np
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
f=plt.figure(figsize=(9,6));ax=f.add_subplot(projection='3d')
import trimesh
m=trimesh.load(out+"/bride_jeu_complet.stl"); n=m.face_normals@np.array([.3,-.5,.81]); c=np.clip(.45+.55*n,.15,1)[:,None]*np.array([[.96,.6,.25]])
print("STL etanche",m.is_watertight,len(m.split()),"corps")
ax.add_collection3d(Poly3DCollection(m.triangles,facecolors=c)); b=m.bounds
for k,s in zip(range(3),(ax.set_xlim,ax.set_ylim,ax.set_zlim)): s(b[0][k],b[1][k])
ax.set_box_aspect(b[1]-b[0]);ax.view_init(55,-70);ax.axis('off');plt.savefig(out+"/images/pieces.png",dpi=130,bbox_inches='tight')
