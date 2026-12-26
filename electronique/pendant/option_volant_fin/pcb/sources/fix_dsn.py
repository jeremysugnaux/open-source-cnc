import sys,re
s=open(sys.argv[1]).read()
POWER=["+3V3","+5V","GND","5V_ZERO"]
m=re.search(r'\(class kicad_default "" (.*?)\n\s*\(circuit',s,re.S)
nets=m.group(1).split()
sig=[n for n in nets if n not in POWER]
new=('(class kicad_default "" '+" ".join(sig)+'\n      (circuit (use_via Via[0-1]_800:400_um))\n      (rule (width 250) (clearance 200.1))\n    )\n'
     '    (class Alim '+" ".join('"%s"'%n for n in POWER)+'\n      (circuit (use_via Via[0-1]_800:400_um))\n      (rule (width 500) (clearance 250))\n    )\n  )\n  (wiring')
s=re.sub(r'\(class kicad_default "".*?\)\s*\)\s*\)\s*\(wiring',new,s,flags=re.S)
open(sys.argv[2],'w').write(s)
