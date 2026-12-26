import sys, xml.etree.ElementTree as ET
sys.path.insert(0,'.')
from parts import PARTS
t=ET.parse(sys.argv[1]).getroot()
got={}
for n in t.iter('net'):
    name=n.get('name').lstrip('/')
    for nd in n.iter('node'):
        if nd.get('ref').startswith('#'): continue
        got[(nd.get('ref'),nd.get('pin'))]=name
want={}
for ref,lib,val,fp,nets,pos,l,d in PARTS:
    for p,nn in nets.items(): want[(ref,p)]=nn
bad=0
for k,v in want.items():
    if got.get(k)!=v: print("DIFF",k,v,got.get(k)); bad+=1
for k,v in got.items():
    if k not in want and not v.startswith('unconnected'): print("EXTRA",k,v); bad+=1
# nets with single node
from collections import Counter
c=Counter(v for k,v in got.items())
for n,cnt in c.items():
    if cnt<2 and not n.startswith('unconnected'): print("NET 1 noeud:",n)
print("erreurs:",bad, "nets:",len(c))
