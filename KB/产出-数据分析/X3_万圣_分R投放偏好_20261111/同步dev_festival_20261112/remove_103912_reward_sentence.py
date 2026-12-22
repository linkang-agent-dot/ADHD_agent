"""仅删除103912现有16语种中含1500的整句；产生官方add/import输入及MR原文对照。"""
from pathlib import Path
import csv,io,json,subprocess

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
KEY='TXT_ActvOnline_ActvDesc_103912'
assert subprocess.check_output(['git','-C',str(ROOT),'branch','--show-current'],text=True).strip()=='feature/daily-recharge-slot-whitelist-df-20261112'
with (ROOT/'gdconfig/tsv/i18n/Text__Text.tsv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.reader(f,delimiter='\t'))
hits=[row for row in rows if row and KEY in row[0].split('|')]
assert len(hits)==1 and hits[0][0]==KEY
row=hits[0]
langs='cn en sp fr id de kr zh ru ua jp it pl po tr th'.split()
change=[];entry={'key':KEY}
for column,lang in enumerate(langs,3):
    before=row[column]
    assert before.count('1500')==1
    if lang=='cn':start=before.index('每日购买节日礼包');end=before.index('次日刷新。')
    elif lang=='zh':start=before.index('每日購買節日禮包');end=before.index('次日刷新。')
    elif lang=='jp':start=before.index('当日の祭典パック購入で');end=before.index('毎日リセットされます。')
    elif lang=='th':start=before.index('สะสมคะแนนเติมเงิน');end=before.index('รีเซ็ตทุกวัน')
    else:start=before.index('. ')+2;end=before.rindex('. ')+2
    removed=before[start:end]
    after=before[:start]+before[end:]
    assert '1500' in removed and '1500' not in after and '500' not in after and after.strip()
    entry[lang]=after
    change.append({'language':lang,'before':before,'removed':removed,'after':after})
(HERE/'103912_16语种删句对照.json').write_text(json.dumps(change,ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'103912_CN_add.json').write_text(json.dumps([{'key':KEY,'cn':entry['cn']}],ensure_ascii=False,indent=2),encoding='utf-8')
(HERE/'103912_16语种_import.json').write_text(json.dumps([entry],ensure_ascii=False,indent=2),encoding='utf-8')
lines=['## 11-12补充：仅删除103912奖励句（16语种原文对照）','','不改成新的奖励名称；保留原钥匙说明和日刷新句，全部仍为非空。ItemRecycle不改，团购5050101~106不补，目标仅dev_festival。','']
for record in change:
    lines += [f"### {record['language']}",'',f"改前：{record['before']}",'',f"改后：{record['after']}",'']
(HERE/'103912_MR文案原文对照.md').write_text('\n'.join(lines),encoding='utf-8')
# 中文配置格子同时删同一片段，防下次采集时把已删句带回；其余AO字段逐字节不动。
path=ROOT/'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
raw=path.read_bytes();parsed=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
header=next(r for r in parsed if r and r[0]=='ID');col=header.index('ActvDesc')
physical=raw.splitlines(keepends=True);seen=0
for index,line in enumerate(physical):
    body=line.rstrip(b'\r\n');fields=body.split(b'\t')
    if fields[0]==b'103912':
        assert fields[col].decode('utf-8')==change[0]['before']
        fields[col]=entry['cn'].encode('utf-8');physical[index]=b'\t'.join(fields)+line[len(body):];seen+=1
assert seen==1
path.write_bytes(b''.join(physical))
print(json.dumps({'key':KEY,'languages':16,'nonempty_languages':16,'cn_before':change[0]['before'],'cn_after':entry['cn'],'new_text_created':False},ensure_ascii=False))
