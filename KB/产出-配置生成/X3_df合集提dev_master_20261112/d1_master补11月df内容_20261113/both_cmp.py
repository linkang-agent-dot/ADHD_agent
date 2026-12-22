import subprocess,sys
sys.path.insert(0,r'C:/Users/linkang/AppData/Local/Temp/claude/0f011dc563f1abbd/d4fa0529-250b-4796-af36-a5a1e1935e24/scratchpad')
R='C:/x3-project'; MB='3c85f25acd8'
def show(ref,p): return subprocess.run(['git','-C',R,'show',f'{ref}:{p}'],capture_output=True).stdout
def rows(b,text):
    d={};buf=None
    for ln in b.split(b'\n'):
        if buf is not None:
            buf+=b'\n'+ln
            if buf.count(b'"')%2==0: ln=buf;buf=None
            else: continue
        elif ln.count(b'"')%2==1: buf=ln;continue
        c=ln.rstrip(b'\r').split(b'\t')
        if not c[0]: continue
        for kk in (c[0].split(b'|') if text else [c[0]]): d[kk]=c
    return d
p=sys.argv[1]; t='Text' in p
m,f,b=(rows(show(x,p),t) for x in ('origin/master','origin/dev_festival',MB))
hdr=None
for k in sys.argv[2:]:
    k=k.encode(); mm,ff,bb=m.get(k),f.get(k),b.get(k)
    print('==',k.decode())
    n=max(len(x or []) for x in (mm,ff,bb))
    for i in range(1 if t else 0,n):
        g=lambda r:(r[i] if r and i<len(r) else b'').decode('utf-8','replace')[:60]
        if g(mm)!=g(ff) or g(bb)!=g(ff): print(f'  col{i}: MB={g(bb)!r} master={g(mm)!r} df={g(ff)!r}')
print('--- strict check')
def norm(r):
    if r is None: return None
    x=[c.rstrip(b'\r') for c in r[1:]] if t else [c.rstrip(b'\r') for c in r]
    while x and x[-1]==b'': x.pop()
    return x
for k in sorted(set(f)|set(b)):
    if f.get(k)==b.get(k) or f.get(k)==m.get(k): continue
    if norm(f.get(k))==norm(m.get(k)): continue
    print('REALDIFF',k.decode(), 'master_has' if k in m else 'master_missing')
