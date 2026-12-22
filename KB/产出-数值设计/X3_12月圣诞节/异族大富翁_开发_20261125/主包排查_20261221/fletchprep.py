from ml import *
out=Path('C:/ADHD_agent/tmp/Fletcher1221')
out.mkdir(exist_ok=True)
git('fetch','--quiet','--no-tags','--depth=1','--filter=blob:none','origin','+refs/heads/master:refs/remotes/origin/master')
tip=local('rev-parse','origin/master').strip()
(out/'tip').write_text(tip)
fs={p:x.split()[2] for line in git('ls-tree','-rz',tip).decode().split(chr(0)) if line for x,p in [line.split('\t',1)] if ' blob ' in x}
ps=[p for p in fs if (p.endswith('.cs') and re.search('HeroClub|HeroSkinChroma|TieredPack|GiftMeta|ChainPack|HeroSkin.cs',p)) or p.startswith(('gdconfig/tsv/','qa/ClientRules.Tests/')) or p in ('CLAUDE.md','AGENTS.md','.gitattributes')]
get([fs[p] for p in ps])
r=sp.Popen(['git','-C',str(repo),'cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
for p in ps:
 r.stdin.write((fs[p]+'\n').encode());r.stdin.flush()
 b=r.stdout.read(int(r.stdout.readline().split()[2]));r.stdout.read(1)
 f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
print('done',tip)
