import csv,io,sys
csv.field_size_limit(10**9)
T='C:/x3p-wt-hwvoy/gdconfig/tsv/'
def rows(name):
    with io.open(T+name+'.tsv',encoding='utf-8',newline='') as f:
        return list(csv.reader(f,delimiter='\t'))
def hdr(name):
    R=rows(name)
    # find row whose first col is a name-ish: print first 6 rows short
    return R
class Tab:
    def __init__(s,name):
        s.name=name; R=rows(name); s.R=R
        s.hi=next(i for i in range(10) if R[i] and R[i][0]=='ID') if any(R[i] and R[i][0]=='ID' for i in range(10)) else 5
        s.cols=R[s.hi]; s.refs=R[2]; s.data=R[s.hi+1:]
    def find(s,col,val):
        j=s.cols.index(col); return [r for r in s.data if len(r)>j and r[j]==str(val)]
    def get(s,id): 
        x=s.find('ID',id); return x[0] if x else None
    def show(s,r,all=False):
        return {s.cols[j] or f'#{j}':r[j] for j in range(min(len(r),len(s.cols))) if all or r[j]!=''}
