from snapshot import ROOT
import json
j=json.loads((ROOT/'inventory.json').read_text(encoding='utf-8'))
for r in j['items']:print(r['id'],r['status'],r['name'][:40],len(r['dks']),len(r['paths']))
s=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'));print('AUDIOKEYS',[k for k in s['dks'] if any(x in k.lower() for x in ['sound','audio','music','bgm','sfx'])]);print('skin model icon',s['selected_tables']['Personalize__PersonalizeAvatarFrameCfg'])
