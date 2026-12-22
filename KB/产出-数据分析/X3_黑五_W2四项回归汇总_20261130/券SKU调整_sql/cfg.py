import csv
csv.field_size_limit(10**9)
def load(f):
    rows=list(csv.reader(open(f,encoding='utf-8'),delimiter='\t'))
    h=rows[5]; out={}
    for r in rows[6:]:
        if not r or not r[0].strip(): continue
        d={h[i]:(r[i] if i<len(r) else '') for i in range(len(h)) if h[i]}
        d['_note']=r[2] if len(r)>2 else ''
        out[r[0].strip()]=d
    return h,out
