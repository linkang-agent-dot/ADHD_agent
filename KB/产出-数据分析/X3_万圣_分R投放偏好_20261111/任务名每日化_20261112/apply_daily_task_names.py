"""仅为两组每日充值任务加名称前缀；保留默认任务文案及动态本地价格。"""
from pathlib import Path
import subprocess,csv,io,json,hashlib
WT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
assert subprocess.check_output(['git','-C',str(WT),'branch','--show-current'],text=True).strip()=='feature/daily-recharge-slot-whitelist-df-20261112'
ids={'119','121','122','123'}
names={
 'cn':'每日{0}','en':'Daily: {0}','sp':'Diario: {0}','fr':'Chaque jour : {0}',
 'id':'Harian: {0}','de':'Täglich: {0}','kr':'매일: {0}','zh':'每日{0}',
 'ru':'Ежедневно: {0}','ua':'Щодня: {0}','jp':'毎日：{0}','it':'Ogni giorno: {0}',
 'pl':'Codziennie: {0}','po':'Diariamente: {0}','tr':'Her gün: {0}','th':'รายวัน: {0}',
}
task=WT/'gdconfig/tsv/ActvKVKTask__ActvKvkTask.tsv'
raw=task.read_bytes();rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
assert rows[5][9]=='' and all(not(r[9] if len(r)>9 else '') for r in rows[6:])
assert len([r for r in rows[6:] if r and r[0] in ids])==4
# 原来第10列为空预留列，复用它，不改其他字段/行的字节。
edits={0:'c',1:'string',2:'',3:'空时使用原任务名；非空以{0}代表原任务名（含动态价格）',4:'TXT_任务名称格式',5:'TaskNameFormat'}
for i,r in enumerate(rows):
 if i>=6 and r and r[0] in ids:edits[i]='每日{0}'
physical=raw.splitlines(keepends=True)
reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),delimiter='\t')
pieces=[];start=0
for index,row in enumerate(reader):
 end=reader.line_num;record=b''.join(physical[start:end]);start=end
 if index in edits:
  assert len(row)>9
  row[9]=edits[index]
  ending='\r\n' if record.endswith(b'\r\n') else '\n'
  buf=io.StringIO(newline='');csv.writer(buf,delimiter='\t',lineterminator=ending).writerow(row)
  record=buf.getvalue().encode('utf-8')
 pieces.append(record)
new_task=b''.join(pieces)
text=WT/'gdconfig/tsv/i18n/Text__Text.tsv';text_raw=text.read_bytes()
text_rows=list(csv.reader(io.StringIO(text_raw.decode('utf-8-sig')),delimiter='\t'))
keys=['TXT_ActvKvkTask_TaskNameFormat_'+i for i in sorted(ids,key=int)]
existing={key for r in text_rows[4:] if r for key in r[0].split('|')}
assert not(existing & set(keys))
width=max(map(len,text_rows));entry=['']*width;entry[0]='|'.join(keys);entry[1]='AI'
for lang,value in names.items():entry[text_rows[0].index(lang)]=value
buf=io.StringIO(newline='');csv.writer(buf,delimiter='\t',lineterminator='\n').writerow(entry)
new_text=text_raw+(b'' if text_raw.endswith(b'\n') else b'\n')+buf.getvalue().encode('utf-8')
rel='client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivityKvkTaskCondition.cs'
source=subprocess.check_output(['git','-C',str(WT),'show','HEAD:'+rel])
old=b'            return UI.UIHelper.GetTaskDesc(cfg);'
assert source.count(old)==1
replacement=b'''            var taskName = UI.UIHelper.GetTaskDesc(cfg);
            return string.IsNullOrEmpty(cfg.TaskNameFormat)
                ? taskName
                : TFW.Localization.LocalizationMgr.Format(cfg.TaskNameFormat, taskName);'''
newline=b'\r\n' if b'\r\n' in source else b'\n'
new_source=source.replace(old,replacement.replace(b'\n',newline))
# 全部断言通过后才落盘；不写主仓。
task.write_bytes(new_task);text.write_bytes(new_text)
out=WT/rel;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(new_source)
partial='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs'
out=WT/partial;out.parent.mkdir(parents=True,exist_ok=True)
out.write_bytes(subprocess.check_output(['git','-C',str(WT),'show','HEAD:'+partial]))
record={'task_ids':sorted(ids,key=int),'field':'TaskNameFormat','languages':names,'keys':keys,
 'cn_examples':['每日购买1个$4.99及以上价位的礼包','每日通过节日礼包获取充值积分200','每日通过节日礼包获取充值积分500'],
 'unchanged':['宿主标题/描述','共享TaskType文案','奖励和门槛','动态本地货币价格','其他任务'],
 'source_rel':rel,'task_before_sha256':hashlib.sha256(raw).hexdigest(),'text_before_sha256':hashlib.sha256(text_raw).hexdigest()}
(HERE/'变更说明.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(record,ensure_ascii=False))
