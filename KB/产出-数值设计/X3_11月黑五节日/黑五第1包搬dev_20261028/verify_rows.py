import subprocess,sys,collections
R='C:/x3-project'
def g(*a): return subprocess.run(['git','-C',R]+list(a),capture_output=True).stdout.decode('utf-8')
base=open(sys.argv[1]).read().strip(); C=open(sys.argv[2]).read().strip()
files=[l for l in g('diff','--name-only',base,C,'--','gdconfig/tsv').split('\n') if l]
for f in files:
    res=[l for l in g('show',C+':'+f).split('\n') if l]
    dev=set(l for l in g('show',base+':'+f).split('\n') if l)
    tip=g('show','origin/dev_festival_11:'+f).split('\n'); tipset=set(l for l in tip if l)
    tipk={}
    for l in tip:
        if l: tipk.setdefault(l.split('\t')[0],l)
    odd=[l for l in res if l not in dev and l not in tipset]
    # dev 行被替换掉的
    resk=collections.Counter(l.split('\t')[0] for l in res)
    lost=[l for l in dev if l not in set(res)]
    if odd or lost:
        print('==',f,'odd=%d lost_dev_rows=%d'%(len(odd),len(lost)))
        for l in odd[:8]:
            k=l.split('\t')[0]; t=tipk.get(k)
            print('   ODD',l[:100]); print('       tip same key:',(t or 'NONE')[:100])
        for l in lost[:8]: print('   LOST',l[:100])
