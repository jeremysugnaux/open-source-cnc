#!/usr/bin/env python3
"""Verifie un .nc (commentaires, ASCII, limites) et dessine un apercu SVG vu de dessus."""
import sys, re, math
COURSE = (700, 520, 100); R_OUTIL = 3.0
def run(path, svg_out):
    x=y=0.0; z=None; mode=None; segs=[]; zmin=1e9; zmax=-1e9; err=[]
    xs=[];ys=[]
    for n,l in enumerate(open(path,encoding='ascii'),1):
        if l.count('(')!=l.count(')') or re.search(r'\([^)]*\(',l): err.append(f"l{n} commentaire imbrique")
        code=re.sub(r'\([^)]*\)','',l).upper().strip()
        w=dict((k,float(v)) for k,v in re.findall(r'([A-Z])(-?[\d.]+)',code))
        if 'G' in w and int(w['G']) in (0,1,2,3): mode=int(w['G'])
        if not any(k in w for k in 'XYZ') or mode is None: continue
        nx,ny,nz=w.get('X',x),w.get('Y',y),w.get('Z',z)
        if nz is not None: zmin=min(zmin,nz); zmax=max(zmax,nz)
        coupe = nz is not None and nz<=0.0 if 'essai' not in path else nz is not None and nz<=20.0
        if mode in (2,3):
            cx,cy=x+w.get('I',0),y+w.get('J',0); r=math.hypot(x-cx,y-cy)
            if abs(math.hypot(nx-cx,ny-cy)-r)>0.005: err.append(f"l{n} arc incoherent")
            a0=math.atan2(y-cy,x-cx); a1=math.atan2(ny-cy,nx-cx)
            if mode==2:
                d=a0-a1
                while d<=1e-9: d+=2*math.pi
                angs=[a0-d*k/48 for k in range(49)]
            else:
                d=a1-a0
                while d<=1e-9: d+=2*math.pi
                angs=[a0+d*k/48 for k in range(49)]
            pts=[(cx+r*math.cos(a),cy+r*math.sin(a)) for a in angs]
        else: pts=[(x,y),(nx,ny)]
        segs.append((mode,coupe,pts)); 
        for px,py in pts: xs.append(px); ys.append(py)
        x,y,z=nx,ny,nz
    print(path, "| X", round(min(xs)-R_OUTIL,2), "->", round(max(xs)+R_OUTIL,2),
          "| Y", round(min(ys)-R_OUTIL,2), "->", round(max(ys)+R_OUTIL,2), "| Z", zmin, "->", zmax,
          "| erreurs:", err or "aucune")
    s=4; W,H=170*s,115*s
    o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H+40}" font-family="sans-serif">',
       f'<rect width="{W}" height="{H+40}" fill="#fff"/>',
       f'<rect x="{0}" y="{H-110*s}" width="{160*s}" height="{110*s}" fill="#e8d9b5" stroke="#a08850"/>']
    for gx in range(0,161,10):
        o.append(f'<line x1="{gx*s}" y1="{H}" x2="{gx*s}" y2="{H-110*s}" stroke="#d6c69c" stroke-width="0.5"/>')
    for m,c,pts in segs:
        d=" ".join(f"{px*s:.1f},{H-py*s:.1f}" for px,py in pts)
        if c: o.append(f'<polyline points="{d}" fill="none" stroke="#6b4a1b" stroke-opacity="0.55" stroke-width="{2*R_OUTIL*s}" stroke-linecap="round" stroke-linejoin="round"/>')
        o.append(f'<polyline points="{d}" fill="none" stroke="{"#c00" if m==0 else "#036"}" stroke-width="1" {"stroke-dasharray=\"4 3\"" if m==0 else ""}/>')
    o.append(f'<circle cx="0" cy="{H}" r="6" fill="#0a0"/>')
    o.append(f'<text x="8" y="{H+18}" font-size="13">Vue de dessus, brut 160 x 110 mm, zero piece = point vert (coin avant-gauche).</text>')
    o.append(f'<text x="8" y="{H+35}" font-size="13">Brun = matiere enlevee (fraise D6), bleu = trajectoire, rouge pointille = rapides.</text>')
    o.append('</svg>'); open(svg_out,'w').write("\n".join(o))
    return not err
ok=run(sys.argv[1], sys.argv[2]); sys.exit(0 if ok else 1)
