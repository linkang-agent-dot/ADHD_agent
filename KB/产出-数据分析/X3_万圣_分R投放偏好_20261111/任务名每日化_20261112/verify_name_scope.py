from pathlib import Path
import subprocess,csv,io,json
WT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
def blob(path):return subprocess.check_output(['git','-C',str(WT),'show','HEAD:'+path])
def rows(raw):return list(csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t'))
rel='gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv';old=rows(blob(rel));new=rows((WT/rel).read_bytes())
assert len(old)==len(new)
delta=[]
for i,(a,b) in enumerate(zip(old,new)):
 assert len(a)==len(b)
 for c,(x,y) in enumerate(zip(a,b)):
  if x!=y:delta.append({'row':i,'ID':b[0],'column':c,'before':x,'after':y})
assert len(delta)==9 and all(x['column']==9 for x in delta)
assert {x['ID'] for x in delta if x['row']>=6}=={'119','121','122','123'}
assert new[4][9].startswith('TXT_') and new[5][9]=='TaskNameFormat'
rel='gdconfig/tsv/i18n/Text__Text.tsv';before=blob(rel);after=(WT/rel).read_bytes()
assert after.startswith(before),'不能重写或回退旧Text'
texts=rows(after);newrow=texts[-1]
assert set(newrow[0].split('|'))=={'TXT_ActvKvkTask_TaskNameFormat_'+i for i in ['119','121','122','123']}
assert all(newrow[texts[0].index(l)].count('{0}')==1 for l in ['cn','en','sp','fr','id','de','kr','zh','ru','ua','jp','it','pl','po','tr','th'])
for rel in ['gdconfig/tsv/TaskType__TaskType.tsv','gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/Reward__Reward.tsv','gdconfig/tsv/Item__Item.tsv']:
 assert (WT/rel).read_bytes()==blob(rel),rel
result={'passed':True,'task_cell_delta':delta,'Text_old_bytes_retained':True,'16_language_placeholders_retained':True,
 'shared_TaskType_unchanged':True,'AO_Reward_Item_unchanged':True,'runtime_tested':False}
(HERE/'范围审计.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('Scope passed: only 4 daily task name formats; 16 locales; original Text and task logic unchanged.')
