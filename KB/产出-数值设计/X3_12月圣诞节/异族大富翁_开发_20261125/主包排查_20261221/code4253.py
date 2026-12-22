from ml import *
out=Path('C:/ADHD_agent/tmp/X3NEW4253')
tip=(out/'tip').read_text()
fs={p:x.split()[2] for line in git('ls-tree','-rz',tip).decode().split(chr(0)) if line for x,p in [line.split('\t',1)] if ' blob ' in x}
ps=[p for p in fs if p.endswith('.cs') and re.search('Battle|Fight|Damage|BeHead|Kill|WarSkill',p,re.I) and not p.startswith(('AIDocs','docs'))]
ps+=['CLAUDE.md','.gitattributes']+[p for p in fs if p.startswith('client/Assets/Res/Config/ProtoGen/i18n/') and not p.endswith('meta')]
print(len(ps),flush=True)
get([fs[p] for p in ps])
r=sp.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
for p in ps:
 r.stdin.write((fs[p]+'\n').encode());r.stdin.flush()
 b=r.stdout.read(int(r.stdout.readline().split()[2]));r.stdout.read(1)
 if p.endswith('.cs') and not re.search('航海屏障|9014\b|一击必杀|OneHitKill',b.decode(errors='ignore')):continue
 f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
print('done')
