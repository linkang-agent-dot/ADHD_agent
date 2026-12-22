from ml import *
out=Path('C:/ADHD_agent/tmp/X3NEW4253')
out.mkdir(exist_ok=True)
tip=api('/repository/branches/master')['commit']['id']
print(tip,flush=True)
git('fetch','--quiet','--no-tags','--depth=1','--filter=blob:none','origin','+refs/heads/master:refs/remotes/origin/master')
fs={p:x.split()[2] for line in git('ls-tree','-rz',tip).decode().split(chr(0)) if line for x,p in [line.split('\t',1)] if p.startswith('gdconfig/tsv/') and p.endswith('.tsv')}
(out/'tip').write_text(tip)
(out/'files.json').write_text(json.dumps(fs))
ps=[p for p in fs if 'i18n/' in p or re.search('Skin|Skill|Pack|Sail',p)]
print(len(ps),flush=True)
get([fs[p] for p in ps])
for p in ps:
 b=git('show',tip+':'+p)
 f=out/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
print('done')
