"""STEP à insérer dans les groupes 3_chariot_X et 4_chariot_Z de CNC_machine_complete (repère local de ces groupes).

À lancer depuis le dossier aspiration. trajet_tuyau.json : ligne moyenne calculée du tuyau.
"""
import sys,json,os
sys.path.insert(0,'sources')
import cadquery as cq, support_tuyau as st, sabot_brosse as sb
V=cq.Vector; g,c,h=418.2,-288.9,-78.1; AX=-124.7; r=18
pl=lambda o,xd,n,s: s.val().moved(cq.Plane(o,xd,n).location)
def mv(s,z=0): return s.translate(V(g,c,z))
p=json.load(open('sources/trajet_tuyau.json'))['-81.6'][::4]
t=p[-1]; pts=p[::3]+([p[-1]] if (len(p)-1)%3 else [])
e=cq.Edge.makeSpline([V(*q) for q in pts],tangents=[V(0,0,1),V(0,0,1)])
def tige(r):
    a=cq.Workplane(cq.Plane(V(*p[0]),(1,0,0),(0,0,1))).circle(r).sweep(cq.Wire.assembleEdges([e]),isFrenet=False,transition='round').val()
    return a.fuse(cq.Solid.makeCylinder(r,130,V(*t),V(0,0,1))).clean()
tube=tige(r)
S=cq.Solid
body=S.makeBox(75,80,220,V(-162.2,609.4,230)).fuse(S.makeBox(12,110,165,V(-87.2,594.4,259.7))).fuse(S.makeCylinder(26,30,V(AX,649.4,200),V(0,0,1))).fuse(S.makeCylinder(17,20,V(AX,649.4,180),V(0,0,1)))
sab=lambda q: pl((AX,649.4,230),(0,1,0),(0,0,1),q)
C=cq.Color
F={'aspiration_chariot_X':[('support tuyau aspiration',mv(pl((-20.4,725.5,358),(1,0,0),(0,0,1),st.support())),C(.95,.45,.1))],
'aspiration_chariot_Z':[('PROVISOIRE sabot collier',mv(sab(sb.collier()),h),C(.2,.6,.35)),('PROVISOIRE sabot jupe',mv(sab(sb.jupe()),h),C(.25,.7,.4)),('broche RATTM (cotes annonce)',mv(body,h),C(.72,.73,.75))],
'aspiration_tuyau':[('tuyau 36 mm (exemple, suppose)',mv(tube),C(.25,.25,.28))]}
os.makedirs('fusion',exist_ok=True)
for n,l in F.items():
    a=cq.Assembly(name=n)
    for nm,s,col in l:
        assert s.isValid(),nm
        a.add(cq.Workplane().add(s),name=nm,color=col); b=s.BoundingBox(); print(nm,[round(x,1) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
    a.save(f'fusion/{n}.step')
