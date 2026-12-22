import re,sys
def info(fn):
    t=open(fn,encoding='utf-8').read(); hdr={}
    for d in re.split(r'(?m)^--- ',t)[1:]:
        m=re.match(r'!u!(\d+) &(-?\d+)',d); hdr[m.group(2)]=(m.group(1),d)
    root=[k for k,(c,d) in hdr.items() if c=='4' and 'm_Father: {fileID: 0}' in d][0]
    go=re.search(r'm_GameObject: \{fileID: (-?\d+)',hdr[root][1]).group(1)
    out=[]
    for c in re.findall(r'component: \{fileID: (-?\d+)',hdr[go][1]):
        cls,d=hdr[c]; s=re.search(r'm_Script: .*guid: (\w+)',d); out.append((cls,s.group(1) if s else ''))
    kids=re.findall(r'- \{fileID: (-?\d+)\}',hdr[root][1].split('m_Children:')[1].split('m_Father')[0])
    names=[]
    for k in kids:
        g=re.search(r'm_GameObject: \{fileID: (-?\d+)',hdr[k][1]); 
        names.append(re.search(r'm_Name: (.*)',hdr[g.group(1)][1]).group(1) if g and g.group(1) in hdr else k)
    return out,names
for fn in sys.argv[1:]: print(fn.split('/')[-1],*info(fn))
