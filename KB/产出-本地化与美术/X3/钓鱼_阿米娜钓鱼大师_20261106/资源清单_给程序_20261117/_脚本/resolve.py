import subprocess, re, json
REF='origin/dev_festival'; G=['git','-C','C:/x3-project']
def run(*a): return subprocess.run(G+list(a),capture_output=True).stdout.decode('utf-8','replace')
dks=sorted(set(re.findall(r'DK_[A-Za-z0-9_]+',open('D:/AminaRes/rows.json',encoding='utf-8').read())))
dks=[d for d in dks if not d.endswith('90')]
ls=run('ls-tree','-r','--name-only',REF,'--','client/Assets/Editor/Config/DisplayKey','client/Assets/Res/Config/DisplayKey').split('\n')
disp={};path={}
for f in ls:
    if not f.endswith('.asset'): continue
    t=run('show',f'{REF}:{f}')
    if '/Editor/' in f:
        for m in re.finditer(r'- key: (\S+)\n\s+type: (\S*)\n\s+desc: ?(.*)\n\s+guid: (\w+)',t):
            disp.setdefault('DK_'+m.group(1),[]).append((f.split('/')[-1],m.group(4)))
    else:
        km=re.search(r'keys:\n((?:\s+- .*\n)+)',t); vm=re.search(r'values:\n((?:\s+- .*\n)+)',t)
        if km and vm:
            ks=[x.strip()[2:] for x in km.group(1).strip('\n').split('\n')]; vs=[x.strip()[2:] for x in vm.group(1).strip('\n').split('\n')]
            for k,v in zip(ks,vs): path.setdefault(k,[]).append((f.split('/')[-1],v))
out={}
guids=set()
for d in dks:
    out[d]={'display':disp.get(d,[]),'path':path.get(d,[])}
    for _,g in disp.get(d,[]): guids.add(g)
# guid -> asset path
args=['grep','-l']
for g in guids: args+=['-e','guid: '+g]
gp={}
for line in run(*args,REF,'--','*.meta').split('\n'):
    if not line: continue
    f=line.split(':',1)[1]; m=run('show',f'{REF}:{f}'); g=re.search(r'guid: (\w+)',m).group(1)
    gp[g]=f[:-5]
for d in out:
    out[d]['files']=[gp.get(g,'?'+g) for _,g in out[d]['display']]
json.dump(out,open('D:/AminaRes/dk.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for d,v in out.items(): print(d,'|',[x[0] for x in v['display']],'|',v['files'],'|',v['path'][:1])
