from ml import *
out=Path('C:/ADHD_agent/tmp/club103005')
out.mkdir(exist_ok=True)
tip=local('rev-parse','origin/master').strip()
fs={p:x.split()[2] for line in git('ls-tree','-rz',tip).decode().split(chr(0)) if line for x,p in [line.split('\t',1)] if ' blob ' in x}
ps=[p for p in fs if ('103005' in p or 'fletcher_skin05' in p or (p.endswith('.cs') and re.search('HeroClub|VideoPlayer|VideoMgr|VideoView|VideoDownload|HeroSkin|ClubInteract',p)) or p.endswith(('Path_Video.asset','Display_Video.asset')) or ('1030/103004' in p and 'idle' in p)) and p.startswith('client/')]
get([fs[p] for p in ps])
for p in ps:
 f=out/Path(p).name
 if not f.exists():f.write_bytes(git('show',tip+':'+p))
print(len(ps),flush=True)
