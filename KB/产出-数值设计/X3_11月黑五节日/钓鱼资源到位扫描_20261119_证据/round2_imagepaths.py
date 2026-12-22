import sys,json,re,subprocess
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';s=Snapshot('df');j=json.loads((r2/'packaging_and_literals.json').read_text(encoding='utf-8'));missing=j['df']['uncovered'];guidpaths={}
for p in missing:
 m=re.search(r'^guid: (\w+)',s.text(p+'.meta'),re.M);guidpaths[m.group(1)]=p
pat=r2/'path_image_guid_patterns.txt';pat.write_text('\n'.join(guidpaths),encoding='ascii');cmd=['git','-C',r'C:\x3-project','grep','-l','-F','-f',str(pat),s.sha,'--',':(glob)client/Assets/Res/**/*.prefab',':(glob)client/Assets/Res/**/*.spriteatlas',':(glob)client/Assets/Res/**/*.asset'];p=subprocess.run(cmd,capture_output=True);candidates=[l.split(':',1)[1] for l in p.stdout.decode('utf-8').splitlines()];out={}
for g,ip in guidpaths.items():
 refs=[]
 for path in candidates:
  t=s.text(path)
  if t and g in t:refs.append({'path':path,'line':t.count('\n',0,t.index(g))+1,'blob':s.tree[path]})
 siblings=[p for p in s.tree if p.startswith(ip.rsplit('/',1)[0]+'/') and p.endswith('.spriteatlas')];out[ip]={'guid':g,'references':refs,'same_folder_atlases':siblings};print(ip,'refs',len(refs),[r['path'] for r in refs[:4]],'atlas',siblings)
(r2/'path_image_reference_followup.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');s.close()
