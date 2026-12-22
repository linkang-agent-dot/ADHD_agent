# 跨分支空号：python alloc.py <branches.txt> '<json spec>'
# spec = [[表名, 列号, 起点, 需要个数, 连续(1/0)], ...]  打印每项从起点往后第一段可用号（并集=分支表 + 本 worktree）
import subprocess,io,sys,json,functools
sys.stdout.reconfigure(encoding="utf-8")
BR=[l.strip() for l in open(sys.argv[1]) if l.strip()]
WT=r"C:\x3-wt-bf202611\gdconfig\tsv\\"
@functools.lru_cache(None)
def blob(br,t):
    p=subprocess.run(['git','-C','C:/x3-project','show',f'{br}:gdconfig/tsv/{t}'],capture_output=True)
    return p.stdout.decode('utf-8','replace') if p.returncode==0 else ""
def vals(t,col):
    s=set()
    srcs=[blob(b,t) for b in BR]+[io.open(WT+t,encoding='utf-8',newline='').read()]
    for txt in srcs:
        for ln in txt.split("\n"):
            c=ln.split("\t")
            if len(c)>col and c[col].strip().isdigit(): s.add(int(c[col]))
    return s
for t,col,start,need,contig in json.loads(sys.argv[2]):
    u=vals(t,col); x=start
    if contig:
        while any((x+i) in u for i in range(need)): x+=1
        print(f"{t}[c{col}] 起点{start} → {x}..{x+need-1}  (区间内已占 {sorted(v for v in u if start<=v<start+need+50)[:15]})")
    else:
        out=[];
        while len(out)<need:
            if x not in u: out.append(x)
            x+=1
        print(f"{t}[c{col}] 起点{start} → {out}")
