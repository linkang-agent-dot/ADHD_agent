import subprocess,sys,os,re,collections
R='C:/x3-project'; S=sys.argv[1]; OUT=os.path.join(S,'bfport')
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf-8')
bf=set(l.strip()[:11] for l in open(os.path.join(S,'bf.txt')) if l.strip())
only=set(l.strip()[:11] for l in open(os.path.join(S,'df11only.txt')) if l.strip())|{'84a9fa25b93'}
M=g('merge-base','origin/dev','origin/dev_festival_11').strip()
def parse(t,path):
    ls=t.split('\n')
    if '/Display_' in path:
        i=ls.index('  values:'); head=ls[:i+1]; blocks=collections.OrderedDict(); cur=None; tail=[]
        for l in ls[i+1:]:
            if l.startswith('  - key: '): cur=l[9:]; blocks[cur]=[l]
            elif l.startswith('    ') and cur is not None: blocks[cur].append(l)
            else: tail.append(l)
        return ('D',head,blocks,tail)
    i=ls.index('    keys:'); j=ls.index('    values:')
    keys=[l[6:] for l in ls[i+1:j] if l.startswith('    - ')]
    vals=collections.OrderedDict(); cur=None; tail=[]
    for l in ls[j+1:]:
        if l.startswith('    - key: '): cur=l[11:]; vals[cur]=[l]
        elif l.startswith('      ') and cur is not None: vals[cur].append(l)
        else: tail.append(l)
    return ('P',ls[:i+1],keys,ls[i+1:j],ls[j],vals,tail)
def bmap(t,path):
    p=parse(t,path)
    return {k:'\n'.join(v) for k,v in (p[2] if p[0]=='D' else p[5]).items()}
files=[l.strip() for l in open(os.path.join(S,'dkfiles.txt')) if l.strip()]
for f in files:
    cs=[c[:11] for c in g('rev-list','--reverse','--topo-order','--no-merges',M+'..origin/dev_festival_11','--',f).split() if c[:11] in only]
    own=collections.defaultdict(list)
    for c in cs:
        a=bmap(g('show',c+'^:'+f),f); b=bmap(g('show',c+':'+f),f)
        for k in set(a)|set(b):
            if a.get(k)!=b.get(k): own[k].append('BF' if c in bf or c=='84a9fa25b93' else 'EX')
    tip=bmap(g('show','origin/dev_festival_11:'+f),f)
    dt=g('show','origin/dev:'+f); dp=parse(dt,f); dm=bmap(dt,f)
    add=[]; rep=[]
    for k,os_ in own.items():
        if 'BF' not in os_: continue
        if os_[-1]!='BF' or 'EX' in os_: rep.append(('MIXED',k,os_))
        if k not in tip: rep.append(('BF-DELETED',k)); continue
        if k in dm:
            if dm[k]!=tip[k]: rep.append(('DIFF-IN-DEV',k))
            continue
        add.append(k)
    tipk=[k for k in tip]  # 按 tip 顺序追加
    add.sort(key=tipk.index)
    if dp[0]=='D':
        _,head,blocks,tail=dp
        out=head+[l for v in blocks.values() for l in v]+[l for k in add for l in tip[k].split('\n')]+tail
    else:
        _,head,keys,_,vh,vals,tail=dp
        out=head+['    - '+k for k in keys+add]+[vh]+[l for v in vals.values() for l in v]+[l for k in add for l in tip[k].split('\n')]+tail
    txt='\n'.join(out)
    op=os.path.join(OUT,f.replace('/','__')); open(op,'w',encoding='utf-8',newline='').write(txt)
    print('%-40s add=%d %s'%(f.split('/')[-1],len(add),rep[:6]))
