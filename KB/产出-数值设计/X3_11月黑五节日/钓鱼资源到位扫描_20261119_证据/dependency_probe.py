import json
from snapshot import ROOT,Snapshot
j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'));d=json.loads((ROOT/'dependencies_df.json').read_text(encoding='utf-8'));print('not whitelist',[(k,j['dk_references'][k][:2]) for k,v in j['dks'].items() if not v['whitelist']]);print('unresolved',d['unresolved']);s=Snapshot('df')
for g,refs in d['unresolved'].items():
 r=refs[0];lines=s.text(r['source']).splitlines();print(g,r,lines[max(0,r['line']-2):r['line']+1])
s.close()
