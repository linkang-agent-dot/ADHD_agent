from snapshot import Snapshot,ROOT
import json,re
s=Snapshot('df');t=s.text('client/Assets/Editor/Config/DisplayKey/Display_Video.asset');i=t.index('values:');print(repr(t[i:i+400]));print('regex count',len(re.findall(r'^  - key:',t,re.M)))
j=json.loads((ROOT/'scan_df.json').read_text(encoding='utf-8'));print('top',j['counts']);print('skin DK',j['dks']['DK_img_heroclub_amina_102004_interact_whisper_locked_firstframe']);print('QTEpaths',[p for p in j['direct_paths'] if 'qte' in p]);print('tables',[(n,len(v)) for n,v in j['selected_tables'].items()])
print('skin rows')
skin=json.loads((ROOT/'skin_checklist.json').read_text(encoding='utf-8'))
for rr in skin['tables'][0]['rows']:
 if len(rr['cells'])>1:print(rr['row'],rr['cells'][1][:120],rr['cells'][2][:350])
s.close()
