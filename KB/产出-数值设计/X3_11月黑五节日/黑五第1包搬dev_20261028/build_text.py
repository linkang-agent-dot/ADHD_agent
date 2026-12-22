import subprocess,sys,os,io,collections
R='C:/x3-project'; S=sys.argv[1]; B=os.path.join(S,'bfport2')
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf-8')
TF='gdconfig/tsv/i18n/Text__Text.tsv'; TIP='origin/dev_festival_11'; R2='da3550db4b3'
DEV=open(os.path.join(S,'final_base.txt')).read().strip(); M=g('merge-base',DEV,TIP).strip()
BF=set(l.strip()[:11] for l in open(os.path.join(S,'bf.txt')) if l.strip())
# 1) 其它表实际搬了哪些行
ported=set()
for fn in os.listdir(B):
    if not fn.endswith('.tsv') or 'Text__Text' in fn: continue
    f=fn.replace('gdconfig__tsv__','gdconfig/tsv/'); sheet=fn.split('__')[-1][:-4]
    dev=set(l for l in g('show',DEV+':'+f).split('\n') if l)
    for l in io.open(os.path.join(B,fn),encoding='utf-8').read().split('\n'):
        if l and l not in dev: ported.add((sheet,l.split('\t')[0]))
def kv(text):
    m={}; 
    for l in text.split('\n'):
        if not l or '\t' not in l: continue
        k,rest=l.split('\t',1)
        for x in k.split('|'): m.setdefault(x,rest)
    return m
devT=g('show',DEV+':'+TF); devL=devT.split('\n')
dv=kv(devT); tv=kv(g('show',TIP+':'+TF)); mv=kv(g('show',M+':'+TF)); rv=kv(g('show',R2+':'+TF))
# 2) 黑五提交里出现过的非 TXT_ key
bfother=set()
for c in [c[:11] for c in g('rev-list','--no-merges',M+'..'+TIP,'--',TF).split()]+['da3550db4b3']:
    if c not in BF: continue
    a=kv(g('show',c+'^:'+TF)); b=kv(g('show',c+':'+TF))
    for k in set(a)|set(b):
        if a.get(k)!=b.get(k) and not k.startswith('TXT_'): bfother.add(k)
def isbf(k):
    if k.startswith('TXT_'):
        p=k.split('_'); return (p[1],p[-1]) in ported
    return k in bfother
want={}; conf=[]; same=0
for k in set(tv)|set(rv):
    if not isbf(k): continue
    v=tv.get(k) if k in tv else rv.get(k)
    if k in rv and k not in tv: v=rv[k]
    d=dv.get(k)
    if v==d: same+=1; continue
    if d is None or d==mv.get(k): want[k]=v
    else: conf.append(k)
# 3) 写回：dev 打包行里被替换的 key 拆出去，新值按相同内容打包追加
out=[]; removed=0
for l in devL:
    if not l or '\t' not in l: out.append(l); continue
    k,rest=l.split('\t',1); ks=k.split('|'); keep=[x for x in ks if x not in want]
    if len(keep)==len(ks): out.append(l)
    elif keep: out.append('|'.join(keep)+'\t'+rest); removed+=len(ks)-len(keep)
    else: removed+=len(ks)
grp=collections.OrderedDict()
for k in sorted(want): grp.setdefault(want[k],[]).append(k)
tail=out[-1]=='' 
if tail: out=out[:-1]
out+=['|'.join(ks)+'\t'+v for v,ks in grp.items()]
if tail: out.append('')
io.open(os.path.join(B,'gdconfig__tsv__i18n__Text__Text.tsv'),'w',encoding='utf-8',newline='').write('\n'.join(out))
miss=[]
# 搬过来的行引用的 TXT key 是否都有值
for (sh,i) in ported:
    pass
print('ported rows',len(ported),'bf keys set',len(want),'same',same,'replaced-in-dev',removed,'lines',len(grp),'conflict',len(conf),conf[:10])
print('bfother',sorted(bfother)[:10],len(bfother))
