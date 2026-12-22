import sys,subprocess,json,csv,io,re
from pathlib import Path
root=Path(__file__).parent;sys.path.insert(0,str(root));from snapshot import Snapshot,PINS
PINS['df']='e72133eba54ac5abba867689e20a010dd5cc77df';r2=root/'第二轮_20261119';s=Snapshot('df')
paths=subprocess.check_output(['git','-C',r'C:\x3-project','ls-tree','-r','--name-only',s.sha,'client']).decode().splitlines();names=[p for p in paths if any(x in p.rsplit('/',1)[-1] for x in ['BuildConfigValidator','ValidatorSettings','BundleMark','build-config'])];print('BUILDNAMES',names[:40]);(r2/'package_candidates.json').write_text(json.dumps(names,ensure_ascii=False,indent=2),encoding='utf-8')
raw=s.text('gdconfig/tsv/i18n/Text__Text.tsv');rows=list(csv.reader(io.StringIO(raw,newline=''),delimiter='\t'));langs=rows[0][3:19];out={}
for row in rows[4:]:
 if row and (any(k in row[0].split('|') for k in ['TXT_Hero_Name_1020','Text_FishingGame_EVENT_actv_fishing_title','TXT_MemorialCard_Name_100','TXT_Item_Desc_180111','TXT_MemorialCard_GetTips_100'])):
  wanted=[k for k in row[0].split('|') if k in ['TXT_Hero_Name_1020','Text_FishingGame_EVENT_actv_fishing_title','TXT_MemorialCard_Name_100','TXT_Item_Desc_180111','TXT_MemorialCard_GetTips_100']];out['|'.join(wanted)]=dict(zip(langs,row[3:19]))
print('STYLE',json.dumps(out,ensure_ascii=False));(r2/'translation_style.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
# dump shader resolving the actual material reference
prev=json.loads((root/'dependencies_df.json').read_text(encoding='utf-8'))
for e in prev['edges']:
 if e['guid']=='22e6759de01da2c44b25110417e57ffa':
  p=e['path'];print('SHADER',p);dst=r2/'source'/'df'/p;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(s.get(p))
s.close()
