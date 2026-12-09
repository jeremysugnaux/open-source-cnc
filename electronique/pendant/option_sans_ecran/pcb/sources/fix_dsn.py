import sys,re
s=open(sys.argv[1]).read()
POWER=["+3V3","+5V","GND","VIN","VIN_P"]
m=re.search(r'\(class kicad_default "" (.*?)\n\s*\(circuit',s,re.S)
nets=m.group(1).split()
sig=[n for n in nets if n not in POWER]
new=('(class kicad_default "" '+" ".join(sig)+'\n      (circuit (use_via Via[0-1]_800:400_um))\n      (rule (width 300) (clearance 250.1))\n    )\n'
     '    (class Alim '+" ".join('"%s"'%n for n in POWER)+'\n      (circuit (use_via Via[0-1]_800:400_um))\n      (rule (width 600) (clearance 300))\n    )\n  )\n  (wiring')
s=re.sub(r'\(class kicad_default "".*?\)\s*\)\s*\)\s*\(wiring',new,s,flags=re.S)
s=s.replace('    (via "Via[0-1]_800:400_um")','    (keepout "antenne" (rect signal 166400 -134000 170000 -113400))\n    (via "Via[0-1]_800:400_um")',1)
open(sys.argv[2],'w').write(s)
