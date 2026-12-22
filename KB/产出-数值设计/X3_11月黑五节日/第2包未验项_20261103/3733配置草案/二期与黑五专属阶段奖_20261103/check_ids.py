"""四分支按表命名空间查固定候选号，不以全表max+1建号。只读。"""
from pathlib import Path
import csv, io, json, subprocess, datetime
WT = Path(r'D:/X3Worktrees/bf-flashsale-p2-20261103')
OUT = Path(__file__).parent
SPEC = {
 'ActvOnline__ActvOnline.tsv': {'0':['101051']},
 'ActvFlashSale__ActvFlashSale.tsv': {'0':['8212']},
 'ActvFlashSale__ActvFlashSalePack.tsv': {'0':[str(x) for x in range(821201,821210)],'Group':['82121']},
 'Pack__Pack.tsv': {'0':[str(x) for x in range(211240,211249)]},
 'Reward__Reward.tsv': {'0':[str(x) for x in range(16134000,16134028)], 'RewardID':[str(x) for x in range(211240,211249)]+['8212201','8212202','8212203']},
 'i18n/Text__Text.tsv': {'0':['TXT_ActvOnline_ActvName_101051','TXT_ActvOnline_ActvDesc_101051']+['TXT_Pack_Name_'+str(x) for x in range(211240,211249)]},
}
result = {}
for branch in ['dev','dev_festival','dev_festival_11','qa']:
 sha = subprocess.check_output(['git','-C',str(WT),'rev-parse','origin/'+branch]).decode().strip()
 collisions = {}
 for name, fields in SPEC.items():
  blob = subprocess.check_output(['git','-C',str(WT),'show',sha+':gdconfig/tsv/'+name])
  rows = list(csv.reader(io.StringIO(blob.decode('utf-8-sig')),delimiter='\t'))
  for field, ids in fields.items():
   idx = 0 if field=='0' else rows[5].index(field)
   hits = []
   for row in rows[3 if name.startswith('i18n/') else 6:]:
    if len(row)<=idx: continue
    vals=row[idx].split('|') if name.startswith('i18n/') else [row[idx]]
    if set(vals)&set(ids): hits.append({'row_id':row[0],'value':row[idx]})
   collisions[name+':'+field] = hits
 result[branch] = {'sha':sha,'collisions':collisions}
doc={'at':datetime.datetime.now().astimezone().isoformat(),'purpose':'固定功能候选块，非max+1；StageReward组专用，内部行预留16134000～16134027','spec':SPEC,'result':result}
ok=all(not hits for r in result.values() for hits in r['collisions'].values())
doc['all_clear']=ok
(OUT/'四分支建号预查.json').write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'all_clear':ok,'branches':{k:v['sha'] for k,v in result.items()},'checks':sum(len(x) for x in SPEC.values())},ensure_ascii=False))
assert ok, 'Candidate collision; choose another fixed block before writing TSV'
