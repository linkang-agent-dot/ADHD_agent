"""Trace direct serialized image/material/prefab references from fishing prefabs."""
import re,json,subprocess
from snapshot import Snapshot,ROOT,REPO

def find_guids(s,guids):
 if not guids:return {}
 pat=ROOT/('guid_patterns_'+s.label+'.txt');pat.write_text('\n'.join('guid: '+g for g in sorted(guids)),encoding='ascii')
 proc=subprocess.run(['git','-C',str(REPO),'grep','-n','-F','-f',str(pat),s.sha,'--',':(glob)client/Assets/Res/**/*.meta'],capture_output=True)
 if proc.returncode not in [0,1]:raise RuntimeError(proc.stderr.decode('utf-8','replace'))
 out={}
 for l in proc.stdout.decode('utf-8').splitlines():
  m=re.match(r'[^:]+:(.+\.meta):\d+:guid: ([0-9a-f]{32})',l)
  if m:out[m.group(2)]=m.group(1)[:-5]
 return out
for label in ['df','audit']:
 s=Snapshot(label);j=json.loads((ROOT/('scan_'+label+'.json')).read_text(encoding='utf-8'));roots={p for p in j['direct_paths'] if p.endswith('.prefab')};roots|={r['path'] for d in j['dks'].values() for r in d['paths'] if r['path'].endswith('.prefab')}
 edges=[];seen=set();queue=roots;mapping={};missing={}
 for depth in range(3):
  wants={};nextqueue=set()
  for p in queue-seen:
   seen.add(p);t=s.text(p) or ''
   # Sprite/image/material/mesh/prefab refs; component scripts are code, excluded from media inventory.
   for i,l in enumerate(t.splitlines(),1):
    if 'm_Script:' in l:continue
    for g in re.findall(r'guid: ([0-9a-f]{32})',l):
     if g.startswith('0000000000000000'):continue
     wants.setdefault(g,[]).append({'source':p,'line':i,'depth':depth+1})
  mapping.update(find_guids(s,set(wants)-set(mapping)))
  for g,refs in wants.items():
   p=mapping.get(g)
   if p:
    edges.append({'guid':g,'path':p,'exists':p in s.tree,'blob':s.tree.get(p),'refs':refs})
    if p.endswith(('.prefab','.mat','.asset')):nextqueue.add(p)
   else:missing[g]=refs
  queue=nextqueue
 out={'branch':label,'sha':s.sha,'roots':sorted(roots),'depth':3,'edges':edges,'unresolved':missing,'files':sorted({x['path'] for x in edges}),'all_dk_whitelisted':all(d['whitelist'] for d in j['dks'].values())}
 (ROOT/('dependencies_'+label+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(label,'roots',len(roots),'files',len(out['files']),'unresolved',len(missing),'whitelist',out['all_dk_whitelisted']);print('unresolved samples',list(missing.items())[:3]);s.close()
