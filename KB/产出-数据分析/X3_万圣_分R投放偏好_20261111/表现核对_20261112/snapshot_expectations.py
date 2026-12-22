"""只读MR固定提交的表现预期，不读取运行中Unity、不修改任何配置。"""
from pathlib import Path
import csv,io,json,subprocess
REPO=r'C:\x3-project'
REF='562d44faf8fe7492c557b483498656f1fc27d8e8'
HERE=Path(__file__).resolve().parent
def rows(name):
    raw=subprocess.check_output(['git','-C',REPO,'show',REF+':gdconfig/tsv/'+name])
    return list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
def table(name):
    data=rows(name);header=data[5]
    return {row[0]:dict(zip(header,row)) for row in data[6:] if row and row[0]}
texts={}
for row in rows('i18n/Text__Text.tsv')[4:]:
    if row and row[0]:
        for key in row[0].split('|'):texts[key]=row
def cn(key):return texts.get(key,['','','','<MISSING>'])[3]
ao=table('ActvOnline__ActvOnline.tsv')
task=table('ActvKVKTask__ActvKvkTask.tsv')
types=table('TaskType__TaskType.tsv')
reward=table('Reward__Reward.tsv')
item=table('Item__Item.tsv')
relation=table('ActvOnline__ActvEmbeddedTask.tsv')
price=table('Pack__PackPrice.tsv')
source={
 'ref':REF,
 'activities':{ident:{k:v for k,v in ao[ident].items() if k in ['ID','ActvType','ContentID','UIOverride','ActvName','ActvDesc','ItemRecycle']} for ident in ['100652','100653','100654','100655','100656','103911','103912']},
 'tasks':{ident:task[ident] for ident in ['119','121','122','123']},
 'task_types':{ident:{'fields':{k:v for k,v in types[ident].items() if k in ['ID','EnumName','ItemObtain','JumpType','TaskTarget','EventTxt','EventTxt2']},'event_cn':cn('TXT_TaskType_EventTxt_'+ident),'event2_cn':cn('TXT_TaskType_EventTxt2_'+ident)} for ident in ['901','902']},
 'rewards':{group:[{k:v for k,v in row.items() if k in ['ID','RewardID','ItemID','MinNum','MaxNum','DropType','DropPara']} for row in reward.values() if row.get('RewardID')==group] for group in ['67130','67131','15720004',task['119']['Reward']]},
 'items':{ident:{'fields':{k:v for k,v in item[ident].items() if k in ['ID','Name','Desc','DK_Icon','DK_Background','UseParameter']},'name_cn':cn('TXT_Item_Name_'+ident)} for ident in ['1243','180200','1242','1057']},
 'host_relations':[row for row in relation.values() if row.get('ChildActvID') in ['103911','103912']],
 'pack_price_105':price.get('105'),
 'descriptions_cn':{ident:cn('TXT_ActvOnline_ActvDesc_'+ident) for ident in ['103911','103912']},
 'progress_formats':{key:cn(key) for key in ['Text_Actv_Wonder_Task_Green','Text_Actv_Wonder_Task_Red','Text_Actv_Task_Not_Finish']},
}
(HERE/'配置与显示预期快照.json').write_text(json.dumps(source,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'ref':REF,'task_types':source['task_types'],'rewards':source['rewards'],'output':str(HERE/'配置与显示预期快照.json')},ensure_ascii=False,indent=2))
