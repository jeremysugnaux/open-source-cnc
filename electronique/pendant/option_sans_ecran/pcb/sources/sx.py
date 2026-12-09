import re
def parse(s):
    toks = re.findall(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', s)
    stack=[[]]
    for t in toks:
        if t=='(':
            stack.append([])
        elif t==')':
            x=stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0]
def dump(x, ind=0):
    if isinstance(x,list):
        inner=' '.join(dump(y,ind+1) for y in x)
        return '('+inner+')'
    return x
def find_symbol(path, name):
    d=parse(open(path).read())[0]
    for e in d:
        if isinstance(e,list) and e[0]=='symbol' and e[1]=='"%s"'%name:
            return e
def pins(sym):
    out=[]
    def walk(e):
        if isinstance(e,list):
            if e and e[0]=='pin':
                at=[x for x in e if isinstance(x,list) and x[0]=='at'][0]
                num=[x for x in e if isinstance(x,list) and x[0]=='number'][0][1].strip('"')
                nm=[x for x in e if isinstance(x,list) and x[0]=='name'][0][1].strip('"')
                ln=[x for x in e if isinstance(x,list) and x[0]=='length'][0][1]
                out.append((num,nm,float(at[1]),float(at[2]),float(at[3]) if len(at)>3 else 0.0,float(ln),e[1]))
            for y in e: walk(y)
    walk(sym); return out
