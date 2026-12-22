import json
from snapshot import ROOT,Snapshot
j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'))
for k,v in j['dk_references'].items():
 if 'Spine' in k:print(k,v)
s=Snapshot('df')
print('packages', __import__('subprocess').check_output(['git','-C',r'C:\x3-project','ls-tree','-r','--name-only',s.sha,'client/Packages']).decode()[:1200])
print('manifest', __import__('subprocess').check_output(['git','-C',r'C:\x3-project','show',s.sha+':client/Packages/manifest.json']).decode()[:2200])
s.close()
