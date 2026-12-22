"""限定本MR的双向丢行审计：源93行全在，目标原行零丢失且未授权列零变化。"""
from pathlib import Path
from collections import defaultdict
import csv,io,json,subprocess,sys

ROOT=Path(r'D:\x3p-wt-daily-recharge-df-20261112')
HERE=Path(__file__).resolve().parent
BASE='892730d087aa2f88c06da8e631cf0bbef1e44673'
SRC_BASE='5edf40c000bd8369a6678a2225a779c4106e42b5'
SRC='225630ebb9c1e6a2cec1d9e73481fa1ddc8cbabf'
DK='DK_icon_memorial_card_choice_chest'
desc_path=HERE/'103912_16语种删句对照.json'
desc_changes=json.loads(desc_path.read_text(encoding='utf-8')) if desc_path.exists() else []
def blob(ref,path):
    return subprocess.check_output(['git','-C',str(ROOT),'show',ref+':'+path])
def parse(raw,is_text):
    rows=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
    start=4 if is_text else next(i+1 for i,row in enumerate(rows) if row and row[0]=='ID')
    header=rows[start-1]
    data=defaultdict(list)
    for row in rows[start:]:
        if row and row[0]:data[row[0]].append(row)
    return rows[:start],header,dict(data)
reports=[]
for name in ['ActvOnline__ActvOnline.tsv','ActvKVKTask__ActvKvkTask.tsv','Item__Item.tsv','Reward__Reward.tsv','i18n/Text__Text.tsv']:
    path='gdconfig/tsv/'+name
    text=name.startswith('i18n/')
    bh,h,before=parse(blob(BASE,path),text)
    ah,h2,after=parse((ROOT/path).read_bytes(),text)
    _,_,source_before=parse(blob(SRC_BASE,path),text)
    _,_,source_after=parse(blob(SRC,path),text)
    assert bh==ah and h==h2,name+' header changed'
    changes={key for key in source_before.keys()|source_after.keys() if source_before.get(key)!=source_after.get(key)}
    assert not (before.keys()-after.keys()),name+' target row lost'
    assert after.keys()-before.keys()==source_after.keys()-source_before.keys(),name+' unexpected new keys'
    for key in changes:
        expected=source_after[key]
        if name=='Item__Item.tsv' and key=='180200':
            expected=[row.copy() for row in expected]
            expected[0][h.index('DK_Icon')]=DK
        if desc_changes and name=='ActvOnline__ActvOnline.tsv' and key=='103912':
            expected=[row.copy() for row in expected]
            expected[0][h.index('ActvDesc')]=desc_changes[0]['after']
        if desc_changes and text and key=='TXT_ActvOnline_ActvDesc_103912':
            expected=[row.copy() for row in expected]
            expected[0][2]=desc_changes[0]['before']  # 官方add留存的历史中文备份，不显示给玩家。
            expected[0][3:19]=[record['after'] for record in desc_changes]
        assert after[key]==expected,(name,key,'source delta missing/changed')
    additional=set(map(str,range(100653,100657))) if name=='ActvOnline__ActvOnline.tsv' else set()
    for key in before:
        if key in changes:continue
        if key in additional:
            old=before[key][0];new=after[key][0];col=h.index('RechargePointPackWhitelist')
            expected=old.copy();expected[col]=after['100652'][0][col]
            assert new==expected
            assert set(new[col].split('|'))-set(old[col].split('|'))==set(map(str,[3791101,3791102,3791103,3791104,3791105,3791106,3791201,3791202]))
        else:assert after[key]==before[key],(name,key,'unrelated target row changed')
    reports.append({'table':name,'source_delta_rows_verified':len(changes),'target_keys_before':len(before),'target_keys_after':len(after),'target_rows_lost':0,'source_delta_rows_missing':0,'unrelated_target_rows_changed':0,'extra_authorized_whitelist_rows':sorted(additional)})
    del before,after,source_before,source_after
result={'passed':True,'target_base':BASE,'source_config':SRC,'audit_scope':'本功能逐行搬运、四期白名单及11-12明确授权103912删奖励句','source_to_result_missing':0,'target_to_result_lost':0,'unauthorized_changes':0,'authorized_103912_description_languages_changed':len(desc_changes),'tables':reports}
report_name=sys.argv[1] if len(sys.argv)>1 else '双向丢行审计.json'
(HERE/report_name).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
