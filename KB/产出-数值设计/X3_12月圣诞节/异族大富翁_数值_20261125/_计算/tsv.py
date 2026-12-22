import subprocess,csv,io,sys
sys.stdout.reconfigure(encoding='utf-8')
REF='origin/dev_festival'
def load(name,ref=REF,repo='C:/x3-project'):
    raw=subprocess.run(['git','-C',repo,'show',f'{ref}:gdconfig/tsv/{name}.tsv'],capture_output=True).stdout.decode('utf-8','replace')
    recs=list(csv.reader(io.StringIO(raw),delimiter='\t'))
    hi=next(i for i,r in enumerate(recs) if r and r[0] in ('ID','Id'))
    hdr=recs[hi]; rows=[]
    for r in recs[hi+1:]:
        if not r or not ''.join(r).strip(): continue
        r=r+['']*(len(hdr)-len(r)); d={}
        for k,v in zip(hdr,r):
            if k not in d: d[k]=v
        rows.append(d)
    return hdr,rows,recs[:hi]
def find(rows,key,val): return [r for r in rows if r.get(key)==str(val)]
def nz(d): return {k:v for k,v in d.items() if v not in ('','0')}
