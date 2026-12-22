"""只读：核首次引入提交的父前/父后，以及当前master显示链。"""
from pathlib import Path
import subprocess,csv,io,json,hashlib
HERE=Path(__file__).resolve().parent
REPO=r'D:\x3p-wt-daily-recharge-df-20261112'
LANGS='cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()
KEY='TXT_ActvOnline_ActvDesc_103912'
KEYS={KEY,'TXT_ActvOnline_ActvDesc_103911','TXT_Item_Name_1243','TXT_Item_Name_180200','TXT_Item_Desc_180200',
 'TXT_ActvOnline_ActvName_100652','TXT_ActvOnline_ActvDesc_100652','TXT_ActvOnline_ActvName_100653','TXT_ActvOnline_ActvDesc_100653',
 'TXT_TaskType_EventTxt2_901','TXT_TaskType_EventTxt2_902'}
def git(*args):return subprocess.check_output(['git','-C',REPO,*args])
def rows(ref,name):return list(csv.reader(io.StringIO(git('show',ref+':gdconfig/tsv/'+name).decode('utf-8-sig'),newline=''),delimiter='\t'))
def select(ref,name,fields,ids=None,groups=None):
 r=rows(ref,name);h=r[5];result={}
 for line in r[6:]:
  if not line or not line[0]:continue
  row=dict(zip(h,line))
  if ids is not None and row.get('ID') not in ids:continue
  if groups is not None and row.get('RewardID') not in groups:continue
  result[row['ID']]={f:row.get(f) for f in fields}
 return result
def content(ref):
 task=select(ref,'ActvKVKTask__ActvKvkTask.tsv',['ID','Group','TaskType','Count','Parameter1','PreTrace','Reward'],ids={'119','121','122','123'})
 reward=select(ref,'Reward__Reward.tsv',['ID','RewardID','ItemID','MinNum','MaxNum','DropType','DropPara'],groups={'67130','67131','67132'})
 item=select(ref,'Item__Item.tsv',['ID','Name','Desc','DK_Icon','UseEffect','UseParameter'],ids={'180200','1243'})
 ao=select(ref,'ActvOnline__ActvOnline.tsv',['ID','ContentID','ActvType','ActvName','ActvDesc','UIOverride'],ids={'103911','103912','100652','100653'})
 rel=select(ref,'ActvOnline__ActvEmbeddedTask.tsv',['ID','HostActvID','ChildActvID','HideChildEntry'],ids={'15','20','21','22','23'})
 r=rows(ref,'i18n/Text__Text.tsv');text={}
 for line in r[4:]:
  if not line:continue
  for key in set(line[0].split('|'))&KEYS:text[key]={l:line[r[0].index(l)] for l in LANGS}
 return {'ref':ref,'task':task,'Reward':reward,'Item':item,'AO':ao,'embedded':rel,'Text':text}
intro=json.loads((HERE/'首次进入分支_任务行证据.json').read_text(encoding='utf-8'))
refs={'dev':git('rev-parse','origin/dev').decode().strip(),'master':git('rev-parse','origin/master').decode().strip(),'df':git('rev-parse','origin/dev_festival').decode().strip(),
 'dev_first':intro['dev']['sha'],'master_first':intro['master']['sha'],'master_from_dev':intro['master']['parents'].split()[1]}
snap={name:content(ref) for name,ref in refs.items()}
for branch in ['dev','master']:
 parent=intro[branch]['parents'].split()[0]
 old=select(parent,'ActvKVKTask__ActvKvkTask.tsv',['ID'],ids={'121','122','123'})
 assert not old,(branch,'parent task row already exists')
 old=select(parent,'Reward__Reward.tsv',['ID'],groups={'67130','67131','67132'})
 assert not old,(branch,'parent Reward rows already exist')
 old=select(parent,'Item__Item.tsv',['ID'],ids={'180200'})
 assert not old,(branch,'parent Item row already exists')
 assert len(snap[branch+'_first']['Reward'])==83
 assert all(x in snap[branch+'_first']['task'] for x in ['121','122','123'])
for field in ['task','Reward','Item','AO','Text']:
 assert snap['master_first'][field]==snap['master_from_dev'][field],field+' master首入不等于dev父快照'
records=json.loads((HERE.parent/'同步dev_festival_20261112/103912_16语种删句对照.json').read_text(encoding='utf-8'))
for r in records:
 for branch in ['dev_first','master_first','dev','master']:assert snap[branch]['Text'][KEY][r['language']]==r['before'],(branch,r['language'])
 assert snap['df']['Text'][KEY][r['language']]==r['after']
master=snap['master'];master_ref=refs['master']
resource={}
for rel in ['client/Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png','client/Assets/Res/UI/Spirits/ItemIcons/icon_memorial_card_choice_chest.png.meta']:
 p=subprocess.run(['git','-C',REPO,'cat-file','-e',master_ref+':'+rel],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 resource[rel]=p.returncode==0
path=git('show',master_ref+':client/Assets/Res/Config/DisplayKey/Path_Chest&Key.asset').decode()
resource['path_registered']='DK_icon_memorial_card_choice_chest' in path
resource['whitelisted']=b'DK_icon_memorial_card_choice_chest' in git('show',master_ref+':client/Assets/Editor/Config/tableResInfo.txt')
codefiles=['client/Assets/Scripts/UI/Actv/UIActvTaskTemplate.cs','client/Assets/Scripts/UI/Actv/UIExpdTask.cs','client/Assets/Scripts/UI/Tools/UIHelper.Activity.cs','client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs']
code_evidence={}
for rel in codefiles:
 code=git('show',master_ref+':'+rel).decode();lines=code.splitlines();need=['SetActivityBaseInfo(mActivityId','GetEmbeddedTaskRelations','InsertRange(0','desc.text = cfg.ActvDesc','var endTime = activityData?.endTime','return UI.UIHelper.GetTaskDesc(cfg);','TaskNameFormat']
 code_evidence[rel]={'sha256':hashlib.sha256(code.encode()).hexdigest(),'lines':[{'line':i+1,'text':s.strip()} for i,s in enumerate(lines) if any(k in s for k in need)]}
assert all(resource.values()),resource
assert not any('TaskNameFormat' in x['text'] for x in code_evidence[codefiles[-1]]['lines'])
(HERE/'内容来源与当前显示依据.json').write_text(json.dumps({'snapshots':snap,'master_resource_chain':resource,'master_code_evidence':code_evidence,'wrong_key':KEY,'wrong_locale_count':16,'normal_host_does_not_read_child_description':True,'runtime_tested':False},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'refs':refs,'cohort_first_introduction_verified':True,'master_first_exactly_matches_dev_parent':True,'wrong_key':KEY,'wrong_locale_count':16,'wrong_CN':master['Text'][KEY]['cn'],'actual_item_name':master['Text']['TXT_Item_Name_1243']['cn'],'master_resource_chain':resource,'runtime_tested':False},ensure_ascii=False))
