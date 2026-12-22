import io,sys
p=sys.argv[1]; START=41006001
GROUPS=['30481','30482','30483','30491','30492','30493','30494','30495','30496']
L=io.open(p,encoding='utf-8',newline='').read().split('\n')
ids=set(l.split('\t',1)[0] for l in L)
assert not any(str(START+k) in ids for k in range(60))
out=[]; seq=START; done=set(); i=0
# 每组的行在原位置；逐行扫，遇到目标组的行就重编号，皮肤行后插信物
for l in L:
    c=l.split('\t')
    if len(c)>=15 and c[1] in GROUPS:
        g=c[1]
        c[0]=str(seq); c[14]=str(seq); seq+=1; out.append('\t'.join(c))
        if c[3]=='5302301':
            assert c[2]=='1' and c[5]=='1' and c[7]=='1' and c[8]=='10000'
            n=list(c); n[0]=str(seq); n[14]=str(seq); n[3]='51023'; n[4]='信物-克利欧佩特拉'; n[5]='10'; seq+=1
            out.append('\t'.join(n)); done.add(g)
    else: out.append(l)
assert done==set(GROUPS), set(GROUPS)-done
io.open(p,'w',encoding='utf-8',newline='').write('\n'.join(out))
# 全表校验：每组 seq 连续 + DisplayOrder 组内唯一
from collections import defaultdict
gs=defaultdict(list); do=defaultdict(list)
for l in out:
    c=l.split('\t')
    if len(c)>=15 and c[0].isdigit() and c[1].isdigit(): gs[c[1]].append(int(c[0])); do[c[1]].append(c[14])
bad=[g for g,v in gs.items() if max(v)-min(v)!=len(v)-1]
dup=[g for g,v in do.items() if len(v)!=len(set(v))]
allseq=[s for v in gs.values() for s in v]
print('rows used',START,'..',seq-1,'| 不连续组',bad[:5],'| DisplayOrder重复组',dup[:5],'| 全表seq重复',len(allseq)-len(set(allseq)))
