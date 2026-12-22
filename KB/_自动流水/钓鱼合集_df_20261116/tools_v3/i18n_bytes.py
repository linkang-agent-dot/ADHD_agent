import sys,io
def rv(b,i):
    r=s=0
    while True:
        c=b[i]; i+=1; r|=(c&0x7f)<<s; s+=7
        if c<0x80: return r,i
def parse(b):
    i=0; out=[]
    while i<len(b):
        assert b[i]==0x0A,(i,b[i]); n,i=rv(b,i+1); e=b[i:i+n]; i+=n
        j=0; assert e[j]==0x0A; kl,j=rv(e,1); k=e[j:j+kl]; j+=kl
        v=b''
        if j<len(e):
            assert e[j]==0x12; vl,j=rv(e,j+1); v=e[j:j+vl]; j+=vl
        assert j==len(e); out.append((k.decode('utf-8'),v))
    return out
if __name__=='__main__':
    b=open(sys.argv[1],'rb').read(); ents=parse(b); print('entries',len(ents))
    d=dict(ents)
    for k in sys.argv[2:]:
        v=d.get(k); print(k, None if v is None else (len(v), b'\n' in v, b'\n' in v, v[:80].decode('utf-8','replace')))
