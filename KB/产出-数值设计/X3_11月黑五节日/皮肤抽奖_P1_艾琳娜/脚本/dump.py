# 用法: python dump.py <表名.tsv> <列号> <值>[,值...]   打印命中行（列号:表头=值，空值省略）
import io,sys
sys.stdout.reconfigure(encoding="utf-8")
T=r"C:\x3-wt-bf202611\gdconfig\tsv\\"
f,col,vals=sys.argv[1],int(sys.argv[2]),set(sys.argv[3].split(","))
L=io.open(T+f,encoding="utf-8",newline="").read().split("\n")
H=L[0].split("\t")
for ln in L:
    c=ln.split("\t")
    if len(c)>col and c[col] in vals:
        print("--",f,"row",c[0],"ncol",len(c))
        print("  "+" | ".join("%d:%s=%s"%(i,H[i] if i<len(H) else "?",v) for i,v in enumerate(c) if v!=""))
