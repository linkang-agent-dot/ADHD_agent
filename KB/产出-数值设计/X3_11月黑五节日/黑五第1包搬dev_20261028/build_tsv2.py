# v2：以 df11 tip 为准，git blame 定每行来源
import subprocess,sys,collections,os,io,re
R='C:/x3-project'; S=sys.argv[1]; OUT=os.path.join(S,'bfport2'); os.makedirs(OUT,exist_ok=True)
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf-8')
def lines(rev,f):
    t=g('show',rev+':'+f); return t.split('\n') if t else []
def keyed(ls):
    cnt=collections.Counter(); out=collections.OrderedDict()
    for l in ls:
        if l=='': continue
        k=l.split('\t')[0]; cnt[k]+=1; out[k if cnt[k]==1 else k+'#%d'%cnt[k]]=l
    return out
rest=lambda l:l.split('\t',1)[1] if '\t' in l else ''
BF=set(l.strip()[:11] for l in open(os.path.join(S,'bf.txt')) if l.strip())
EX=set(l.strip()[:11] for l in open(os.path.join(S,'excl.txt')) if l.strip())
TIP=g('rev-parse','origin/dev_festival_11').strip(); DEV=open(os.path.join(S,'final_base.txt')).read().strip()
M=g('merge-base',DEV,TIP).strip()
ONLY=set(l.strip()[:11] for l in open(os.path.join(S,'df11only.txt')) if l.strip())
indev_cache={}
def indev(c):
    if c not in indev_cache: indev_cache[c]=subprocess.run(['git','-C',R,'merge-base','--is-ancestor',c,DEV]).returncode==0
    return indev_cache[c]
SKIP={'gdconfig/tsv/ConstConfig__ConstCfg.tsv'}
files=sorted(set(l.strip() for l in open(os.path.join(S,'bf_files.txt')) if l.startswith('gdconfig/tsv/'))-SKIP)
rep=io.open(os.path.join(OUT,'_report.txt'),'w',encoding='utf-8')
def P(s): rep.write(s+'\n')
summary=[]
for f in files:
    # 黑五提交（非合并）产生过的 key / 行内容 —— 用于判断合并提交里改的行是不是黑五的
    cs=[c[:11] for c in g('rev-list','--reverse','--topo-order','--no-merges',M+'..'+TIP,'--',f).split() if c[:11] in ONLY]
    bfkeys=set(); bfrests=set(); exch=collections.defaultdict(list)
    for c in cs:
        a=keyed(lines(c+'^',f)); b=keyed(lines(c,f))
        for k in set(a)|set(b):
            if a.get(k)!=b.get(k):
                if c in BF:
                    bfkeys.add(k)
                    if b.get(k): bfrests.add(rest(b[k]))
                else: exch[k].append((c,a.get(k),b.get(k)))
    tipL=lines(TIP,f); devL=lines(DEV,f); baseK=keyed(lines(M,f)); devK=keyed(devL); tipK=keyed(tipL)
    devset=set(l for l in devL if l)
    bl=g('blame','-s','-l',M+'..'+TIP,'--',f).split('\n')
    shas=[]
    for l in bl:
        if not l: continue
        sha=l.split(' ',1)[0].lstrip('^')[:11]; shas.append((l.startswith('^'),sha))
    tl=[l for l in tipL]
    if tl and tl[-1]=='': tl=tl[:-1]
    assert len(shas)==len(tl),(f,len(shas),len(tl))
    cnt=collections.Counter(); keyof={}
    res=collections.OrderedDict(devK); cls=collections.Counter(); notes=[]
    for (bnd,sha),line in zip(shas,tl):
        if line=='': continue
        k=line.split('\t')[0]; cnt[k]+=1; kk=k if cnt[k]==1 else k+'#%d'%cnt[k]
        if line in devset: continue
        if bnd: cls['boundary']+=1; continue
        if sha in BF: c='BF'
        elif sha in EX: c='EXMIX' if kk in bfkeys else 'EX'
        elif indev(sha): cls['indev']+=1; continue
        else:
            c='MERGE-BF' if (kk in bfkeys or rest(line) in bfrests) else 'MERGE-OTHER'
        cls[c]+=1
        if c in ('EX','MERGE-OTHER'):
            if c=='MERGE-OTHER': notes.append('MERGE-OTHER %s %s'%(sha,line[:90]))
            continue
        t=line
        if c=='EXMIX':   # 还原排除功能改的格
            for (ec,ea,eb) in exch.get(kk,[]):
                if not ea or not eb: continue
                A,B,T=ea.split('\t'),eb.split('\t'),t.split('\t')
                n=max(len(A),len(B),len(T)); A+=['']*(n-len(A)); B+=['']*(n-len(B)); T+=['']*(n-len(T))
                for i in range(n):
                    if A[i]!=B[i] and T[i]==B[i]: T[i]=A[i]
                while len(T)>len(t.split('\t')) and T[-1]=='': T.pop()
                t='\t'.join(T)
            notes.append('EXMIX %s -> reverted EX cells'%kk)
        d=devK.get(kk); b0=baseK.get(kk)
        if d is not None and d!=b0:
            # dev 也改了这行：格级三方
            bc,oc,tc=(b0 or '').split('\t'),d.split('\t'),t.split('\t'); n=max(len(bc),len(oc),len(tc))
            bc+=['']*(n-len(bc)); oc+=['']*(n-len(oc)); tc+=['']*(n-len(tc)); out=[]; bad=b0 is None
            for x,y,z in zip(bc,oc,tc):
                if y==z or z==x: out.append(y)
                elif y==x: out.append(z)
                else: bad=True; out.append(y)
            if bad: notes.append('COLLISION keep-dev %s | dev=%s | bf=%s'%(kk,d[:70],t[:70])); cls['collision']+=1; continue
            while out and out[-1]=='' and len(out)>max(len(d.split('\t')),len(t.split('\t'))): out.pop()
            t='\t'.join(out)
        res[kk]=t
    # Text 打包行：BF 新增的打包 key 覆盖了 dev 的单 key 行（且 dev 行未改动）→ 删 dev 单行
    if f.endswith('Text__Text.tsv'):
        covered=set()
        for kk,l in res.items():
            if kk not in devK or res[kk]!=devK[kk]:
                ks=l.split('\t')[0].split('|')
                if len(ks)>1: covered|=set(ks)
        for kk in list(res):
            if kk in devK and res[kk]==devK[kk] and '|' not in kk and kk in covered and devK[kk]==baseK.get(kk) and devK[kk] not in set(tipL):
                del res[kk]; cls['text-unpacked-del']+=1
    final=[k for k in devK if k in res]; tipk=list(tipK.keys()); pos={k:i for i,k in enumerate(final)}
    for k in [k for k in res if k not in devK]:
        p=None
        if k in tipK:
            i=tipk.index(k)
            for j in range(i-1,-1,-1):
                if tipk[j] in res and tipk[j] in final: p=final.index(tipk[j])+1; break
        final.insert(p if p is not None else len(final),k)
    text='\n'.join(res[k] for k in final)+('\n' if devL and devL[-1]=='' else '')
    io.open(os.path.join(OUT,f.replace('/','__')),'w',encoding='utf-8',newline='').write(text)
    s='%-48s %s'%(f.split('/')[-1],dict(cls)); summary.append(s); P('== '+s)
    for n in notes: P('   '+n)
print('\n'.join(summary))
