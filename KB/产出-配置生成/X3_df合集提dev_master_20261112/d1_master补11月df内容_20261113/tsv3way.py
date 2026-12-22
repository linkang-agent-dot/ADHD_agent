import subprocess,sys,collections
R='C:/x3-project'; MB='3c85f25acd8'
def show(ref,p):
    r=subprocess.run(['git','-C',R,'show',f'{ref}:{p}'],capture_output=True)
    return r.stdout if r.returncode==0 else b''
def rows(b,text):
    d={}
    # naive line split; multiline quoted cells rare -> handle by joining lines with odd quote count
    buf=None
    for ln in b.split(b'\n'):
        if buf is not None:
            buf+=b'\n'+ln
            if buf.count(b'"')%2==0: ln=buf;buf=None
            else: continue
        elif ln.count(b'"')%2==1: buf=ln; continue
        c=ln.rstrip(b'\r').split(b'\t')
        k=c[0]
        if not k: continue
        if text:
            for kk in k.split(b'|'): d[kk]=ln
        else: d[k]=ln
    return d
out=[]
for p in sys.argv[1:]:
    t='Text__Text' in p
    m,f,b=(rows(show(x,p),t) for x in ('origin/master','origin/dev_festival',MB))
    for k in sorted(set(f)|set(b), key=lambda x:(len(x),x)):
        if f.get(k)==b.get(k): continue
        if f.get(k)==m.get(k): st='SAME'
        elif m.get(k)==b.get(k): st='DFONLY'
        else: st='BOTH'
        if st=='SAME': continue
        row=(f.get(k) or b'<DELETED in df>').decode('utf-8','replace')[:170].replace('\t',' | ')
        out.append(f'{p.split("/")[-1]}\t{st}\t{k.decode("utf-8","replace")}\t{row}')
print('\n'.join(out))
