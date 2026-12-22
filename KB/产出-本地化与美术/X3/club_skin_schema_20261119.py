import json,sys,collections,re
from pathlib import Path
ROOT=Path(r'C:\ADHD_agent\KB\产出-本地化与美术\X3\俱乐部互动_皮肤资源盘点_20261119_证据');j=json.loads((ROOT/'intake.json').read_text(encoding='utf-8'))['df'];skins={r['ID']:r for r in j['skins']};missing=[r for r in j['skins'] if r['ID']!=r['Group'] and not r.get('ObtainItemID')];mapped={}
for item in j['skin_items']:
 k=re.split(r'[|,]',item.get('UseParameter',''))[0];mapped.setdefault(k,[]).append(item['ID'])
print('no obtain item',[(r['ID'],r['Name'],mapped.get(r['ID'])) for r in missing][:25]);print('fields union',sorted({k for r in j['skins'] for k in r}));print('high quality',[(r['ID'],r['Name'],r.get('CollectTxt'),r.get('AdvanceFromSkinID')) for r in j['skins'] if r.get('CollectTxt') in ['至尊','私密','黑金']])
print('club skins exact rows',[(r['ID'],r['HeroCfgID'],r.get('DressCfgID')) for r in j['interact'] if r.get('DressCfgID','0')!='0'])
