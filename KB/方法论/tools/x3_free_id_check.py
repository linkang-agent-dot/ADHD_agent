# X3 跨分支空号检查：python x3_free_id_check.py '{"表__Sheet|列":[lo,hi]}'  —— 扫 origin/dev、dev_festival、qa、master_halloween 及在途 feature 分支(改 BR 列表)，打印区间内已占用值；建号前跑，防「谁后建谁改号」事故
import subprocess,csv,io,sys,json
csv.field_size_limit(10**9)
BR=['origin/dev','origin/dev_festival','origin/qa','origin/master_halloween','origin/feature/halloween-luckybox-adina-20260924','origin/feature/halloween-marble-adina-dev_festival-20261009','origin/feature/halloween-marble-box-nightrose-20261009','origin/feature/halloween-preorder-chain-20261008','origin/feature/guild-regatta-20261008','origin/feature/halloween-showcase-sbs-20261009']
def col_vals(table,col,br):
    try: s=subprocess.run(['git','-C','C:/x3-project','show',f'{br}:gdconfig/tsv/{table}.tsv'],capture_output=True).stdout.decode('utf-8','replace')
    except Exception: return set()
    R=list(csv.reader(io.StringIO(s,newline=''),delimiter='\t'))
    if len(R)<7: return set()
    hi=next((i for i in range(min(10,len(R))) if R[i] and R[i][0] in("ID","Id")),5)
    try: j=R[hi].index(col)
    except ValueError: return set()
    return {r[j] for r in R[hi+1:] if len(r)>j and r[j]}
def used(table,col):
    s=set()
    for b in BR: s|=col_vals(table,col,b)
    return s
if __name__=='__main__':
    q=json.loads(sys.argv[1])  # {"table|col":[lo,hi]}
    for k,(lo,hi) in q.items():
        t,c=k.split('|'); u=used(t,c)
        ints=sorted(int(x) for x in u if x.isdigit() and lo<=int(x)<=hi)
        print(k,'range',lo,hi,'used:',ints[:60] if len(ints)<60 else (ints[:20],'...',ints[-20:]), 'n',len(ints))
