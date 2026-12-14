from xml.sax.saxutils import escape
class S:
    def __init__(s,w,h):
        s.w,s.h=w,h; s.o=[]
    def add(s,x): s.o.append(x)
    def rect(s,x,y,w,h,fill="#fff",stroke="#333",sw=1.5,rx=4,dash=None,op=None):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        o=f' fill-opacity="{op}"' if op is not None else ''
        s.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')
    def circle(s,x,y,r,fill="#fff",stroke="#333",sw=1.5,dash=None):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def text(s,x,y,t,size=12,anchor="start",bold=False,fill="#222",italic=False,rot=None):
        tr=f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
        st=' font-style="italic"' if italic else ''
        s.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{"bold" if bold else "normal"}" fill="{fill}"{st}{tr}>{escape(t)}</text>')
    def lines(s,x,y,ls,size=12,lh=None,**k):
        lh=lh or size*1.35
        for i,t in enumerate(ls): s.text(x,y+i*lh,t,size,**k)
    def pl(s,pts,color="#333",sw=2,dash=None,arrow=False):
        d=f' stroke-dasharray="{dash}"' if dash else ''
        a=' marker-end="url(#arr)"' if arrow else ''
        p=" ".join(f"{x:.1f},{y:.1f}" for x,y in pts)
        s.add(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round"{d}{a}/>')
    def dot(s,x,y,c="#333",r=3.5): s.add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}"/>')
    def save(s,path):
        hdr=f'<svg xmlns="http://www.w3.org/2000/svg" width="{s.w}" height="{s.h}" viewBox="0 0 {s.w} {s.h}" font-family="DejaVu Sans, Helvetica, Arial, sans-serif">\n<defs><marker id="arr" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#333"/></marker></defs>\n<rect x="0" y="0" width="{s.w}" height="{s.h}" fill="#fff"/>\n'
        open(path,"w").write(hdr+"\n".join(s.o)+"\n</svg>\n")
