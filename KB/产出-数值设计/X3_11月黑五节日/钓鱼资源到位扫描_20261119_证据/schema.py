import sys,json,yaml,re
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from snapshot import Snapshot,ROOT
s=Snapshot('df')
for p in ['client/Assets/Editor/Config/DisplayKey/Display_Video.asset','client/Assets/Res/Config/DisplayKey/Path_Video.asset']:
 t=s.text(p);d=yaml.safe_load(t[t.index('MonoBehaviour:'):])['MonoBehaviour'];print(p,list(d));print(str(d)[:1100])
print('TABLES',*[p for p in s.tree if p.startswith('gdconfig/tsv/') and any(x in p for x in ['Battle','ActvTask','Dialogue','Text__Text','Personalize'])],sep='\n')
j=json.loads((ROOT/'skin_checklist.json').read_text(encoding='utf-8'));print('SHAPE',type(j),list(j));print(str(j)[:800])
s.close()
