import os,hashlib,sys,json
demo=r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\典藏皮肤系统_C059\demo\assets\x3ui'
roots=[r'C:\x3-project\client\Assets\Res']
def md5(p):
    return hashlib.md5(open(p,'rb').read()).hexdigest()
d={}
for f in os.listdir(demo):
    p=os.path.join(demo,f); d[f]=(os.path.getsize(p),md5(p))
sizes={}
for f,(s,h) in d.items(): sizes.setdefault(s,[]).append(f)
hits={f:[] for f in d}
for r in roots:
    for dp,dn,fn in os.walk(r):
        for n in fn:
            if n.endswith('.meta'):continue
            p=os.path.join(dp,n)
            try:s=os.path.getsize(p)
            except:continue
            if s in sizes:
                h=md5(p)
                for f in sizes[s]:
                    if d[f][1]==h: hits[f].append(p.replace(r'C:\x3-project\client\Assets\Res\\',''))
for f in sorted(d):
    print(f, d[f][0], '=>', hits[f][:3] if hits[f] else 'NO EXACT MATCH')
