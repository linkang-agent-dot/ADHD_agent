import re,sys
txt=open(sys.argv[1],encoding='utf-8').read()
docs=re.split(r'\n--- !u!(\d+) &(\d+)[^\n]*\n',txt)
objs={}
for i in range(1,len(docs),3):
    objs[docs[i+1]]=(docs[i],docs[i+2])
go={};rt={};comp={}
for fid,(cls,body) in objs.items():
    if cls=="1" and "m_Name:" in body:
        n=re.search(r'm_Name: (.*)',body).group(1); act=re.search(r'm_IsActive: (\d)',body).group(1)
        cs=re.findall(r'component: \{fileID: (\d+)\}',body); go[fid]=(n,act,cs)
    if cls in("224","4") and "m_GameObject: {fileID: " in body and "m_Father" in body:
        g=re.search(r'm_GameObject: \{fileID: (\d+)\}',body).group(1)
        f=re.search(r'm_Father: \{fileID: (\d+)\}',body).group(1)
        ch=re.findall(r'- \{fileID: (\d+)\}',body.split('m_Children:')[1].split('m_Father')[0]) if 'm_Children' in body else []
        def g2(k):
            m=re.search(k+r': \{x: ([-\d.e]+), y: ([-\d.e]+)',body); return (float(m.group(1)),float(m.group(2))) if m else None
        rt[fid]=dict(go=g,father=f,ch=ch,amin=g2('m_AnchorMin'),amax=g2('m_AnchorMax'),pos=g2('m_AnchoredPosition'),size=g2('m_SizeDelta'),piv=g2('m_Pivot'))
def ctypes(gid):
    out=[]
    for c in go.get(gid,('','',[]))[2]:
        cls,body=objs.get(c,('?',''))
        if cls=='114':
            m=re.search(r'm_Script: \{fileID: (-?\d+), guid: (\w+)',body); out.append('MB:'+(m.group(2)[:8] if m else '?'))
        elif cls!='224': out.append('c'+cls)
    return out
maxd=int(sys.argv[2]) if len(sys.argv)>2 else 4
def walk(r,d,path):
    x=rt[r]; n,act,_=go.get(x['go'],('?pi','?',[]))
    p=path+'/'+n
    if d<=maxd: print('  '*d+f"{n} act={act} amin={x['amin']} amax={x['amax']} pos={x['pos']} size={x['size']} piv={x['piv']} {ctypes(x['go'])}")
    for c in x['ch']:
        if c in rt: walk(c,d+1,p)
roots=[k for k,v in rt.items() if v['father']=='0']
for r in roots: walk(r,0,'')
