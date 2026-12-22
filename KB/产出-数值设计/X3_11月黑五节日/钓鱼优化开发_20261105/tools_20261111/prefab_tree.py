import re,io,sys
p=sys.argv[1]; maxd=int(sys.argv[2]); only=sys.argv[3] if len(sys.argv)>3 else None
s=io.open(p,encoding='utf-8').read()
docs=re.split(r'(?m)^--- ',s)
go={}; rt={}; act={}
for d in docs:
    m=re.match(r'!u!(\d+) &(\d+)',d)
    if not m: continue
    t,i=m.group(1),m.group(2)
    if t=='1':
        n=re.search(r'm_Name: (.*)',d); go[i]=n.group(1).strip() if n else '?'
        a=re.search(r'm_IsActive: (\d)',d); act[i]=a.group(1) if a else '1'
    if t=='224':
        g=re.search(r'm_GameObject: \{fileID: (\d+)\}',d)
        if not g: continue
        f=re.search(r'm_Father: \{fileID: (\d+)\}',d).group(1)
        ch=d.split('m_Children:')[1].split('m_Father')[0] if 'm_Children:' in d else ''
        kids=re.findall(r'- \{fileID: (\d+)\}',ch)
        g2=lambda k: (re.search(k+r': \{([^}]*)\}',d) or [None,''])[1].replace('x: ','').replace('y: ','').replace('z: ','')
        rt[i]=dict(go=g.group(1),father=f,kids=kids,amin=g2('m_AnchorMin'),amax=g2('m_AnchorMax'),pos=g2('m_AnchoredPosition'),size=g2('m_SizeDelta'),pivot=g2('m_Pivot'),scale=g2('m_LocalScale'))
def dump(i,dep):
    r=rt[i]; nm=go.get(r['go'],'?')
    print('  '*dep+nm+('' if act.get(r['go'])=='1' else ' [off]'),'| a',r['amin'],'~',r['amax'],'pos',r['pos'],'size',r['size'],'piv',r['pivot'],'' if r['scale']=='1, 1, 1' else 'scale '+r['scale'])
    if dep<maxd:
        for k in r['kids']:
            if k in rt: dump(k,dep+1)
if only:
    for i,r in rt.items():
        if go.get(r['go'])==only: dump(i,0)
else:
    dump([i for i,r in rt.items() if r['father']=='0'][0],0)
