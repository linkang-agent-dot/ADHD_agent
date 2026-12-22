r"""X3 两个 git ref 之间 tsv 表逐行对比（按首列 ID：新增/删除/改了哪些列）。
用途: 判断某分支内容是否已在线上 DLC（提交 sha 不同但内容可能已搬过去，别只看 rev-list）。
用法(在 C:\x3-project 下): python x3_tsv_row_diff.py <旧ref> <新ref> ActvOnline__ActvOnline Pack__Pack ...
"""
import csv,subprocess,sys,io
F,B=sys.argv[1],sys.argv[2]
def load(ref,t):
    try: s=subprocess.run(['git','show',f'{ref}:gdconfig/tsv/{t}.tsv'],capture_output=True,check=True).stdout.decode('utf-8','replace')
    except Exception: return None,{}
    rows=list(csv.reader(io.StringIO(s),delimiter='\t'))
    return rows[5] if len(rows)>5 else [], {r[0]:r for r in rows[6:] if r and r[0]}
for t in sys.argv[3:]:
    H,a=load(F,t); H2,b=load(B,t)
    add=[k for k in b if k not in a]; dele=[k for k in a if k not in b]
    ch=[k for k in b if k in a and b[k]!=a[k]]
    print(f'=== {t}: +{len(add)} -{len(dele)} ~{len(ch)}')
    for tag,ks,src in (('+',add,b),('-',dele,a)):
        for k in ks: print(' ',tag,k,'|'.join(x for x in src[k][1:4] if x)[:110])
    for k in ch:
        cols=[H2[i] for i in range(min(len(H2),len(b[k]))) if i>=len(a[k]) or a[k][i]!=b[k][i]]
        print('  ~',k,'|'.join(x for x in b[k][1:3] if x)[:70],'::',','.join(cols)[:90])
