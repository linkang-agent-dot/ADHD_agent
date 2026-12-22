"""Scope exact memorial dialogue ranges; retain archived generic dependencies separately."""
import json
from snapshot import ROOT
p=ROOT/'audit_resources.py';src=p.read_text(encoding='utf-8');src=src.replace("r['_id'].startswith(('10101','10102'))", "len(r['_id'])==7 and r['_id'].startswith(('10101','10102'))");p.write_text(src,encoding='utf-8')
for label in ['df','audit']:
 p=ROOT/('scan_'+label+'.json');j=json.loads(p.read_text(encoding='utf-8'))
 for k in ['DK_Role_Spine_20','DK_Role_Spine_21']:j['dks'].pop(k,None);j['dk_references'].pop(k,None)
 for k in ['10101','10102']:j['selected_tables']['Dialogue__Dialogue'].pop(k,None)
 j['counts']['dks']=len(j['dks']);p.write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
 p=ROOT/('dependencies_'+label+'.json');d=json.loads(p.read_text(encoding='utf-8'));d['excluded_unrelated_roots']=[x for x in d['roots'] if 'Role_Spine_' in x];d['roots']=[x for x in d['roots'] if x not in d['excluded_unrelated_roots']];reachable=set(d['roots'])
 for i in range(5):
  for e in d['edges']:
   if any(r['source'] in reachable for r in e['refs']):reachable.add(e['path'])
 d['edges']=[e for e in d['edges'] if e['path'] in reachable and any(r['source'] in reachable for r in e['refs'])];d['unresolved']={g:[r for r in refs if r['source'] in reachable] for g,refs in d['unresolved'].items() if any(r['source'] in reachable for r in refs)};d['files']=sorted({e['path'] for e in d['edges']});p.write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8');print(label,'DK',j['counts']['dks'],'serialized refs',len(d['files']),'unresolved',len(d['unresolved']))
