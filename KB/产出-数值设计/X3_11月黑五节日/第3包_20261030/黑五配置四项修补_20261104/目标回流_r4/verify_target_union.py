"""Prove merge result is the fixed target plus only authorized configuration edits."""
from pathlib import Path
import collections
import csv
import datetime
import io
import json
import os
import subprocess

WT = Path(r'C:\x3p-wt-bf-four-items-20261104')
OUT = Path(__file__).resolve().parent
TARGET = '82fa53e7a13fa47a05e708de0998131263ef8d6d'

def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args], env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})

def raw(name, ref=None):
    path = 'gdconfig/tsv/' + name + '.tsv'
    return git('show', ref+':'+path) if ref else (WT/path).read_bytes()

def rows(name, ref=None):
    text = raw(name,ref).decode('utf-8-sig')
    return list(csv.reader(io.StringIO(text),delimiter='\t'))

def table(name, field, ref=None):
    rr = rows(name,ref)
    hi = next(i for i,r in enumerate(rr) if r and r[0]=='ID' and field in r)
    return rr[hi],{r[0]:r for r in rr[hi+1:] if r and r[0].isdigit()}

proof = {}
for name,field,key,edits in [
    ('ActvOnline__ActvOnline','ItemRecycle','101357',{'ItemRecycle':('1243,2102','1243,82062012')}),
    ('HeroClubInteract__HeroClubInteract','HeroCfgID','44',{'WhisperUnlockItem':('0','1230'),'IntimateUnlockItem':('0','1230')}),
]:
    h,before = table(name,field,TARGET)
    _,after = table(name,field)
    assert before.keys()==after.keys()
    expected = before[key].copy()
    for field,(old,new) in edits.items():
        index = h.index(field)
        assert expected[index]==old
        expected[index]=new
    assert expected==after[key]
    assert all(before[k]==after[k] for k in before if k!=key)
    proof[name]='仅授权字段变化，全部目标行及其它字段一致'

_,before=table('Pack__PackTypeInfo','MallType',TARGET)
_,after=table('Pack__PackTypeInfo','MallType')
assert after.keys()-before.keys()=={'2081001'} and not before.keys()-after.keys()
assert all(before[k]==after[k] for k in before)
proof['PackTypeInfo']='仅新增2081001，既有行不变'

def key_index(rr):
    result=collections.defaultdict(collections.Counter)
    for row in rr[4:]:
        if not row:
            continue
        values=row[1:]
        while values and values[-1]=='':
            values=values[:-1]
        for key in row[0].split('|'):
            result[key][tuple(values)]+=1
    return result

before=key_index(rows('i18n/Text__Text',TARGET))
after=key_index(rows('i18n/Text__Text'))
new_keys=sorted(after.keys()-before.keys())
lost_keys=sorted(before.keys()-after.keys())
changes=[key for key in before if before[key]!=after[key]]
diagnostic={'target':TARGET,'target_keys':len(before),'result_keys':len(after),'new_keys':new_keys,'lost_keys':lost_keys,'changed_existing_key_multisets':changes}
(OUT/'Text逐key全列多重集对账.json').write_text(json.dumps(diagnostic,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert new_keys==['TXT_PackTypeInfo_Name_2081001'] and not lost_keys
assert not changes,changes[:10]
assert after['TXT_PackTypeInfo_Name_2081001']==after['TXT_Pack_Name_2081001']
proof['Text']='既有全部key的所有列与重复出现次数均守恒，仅商城别名新增；仅忽略尾部空列padding'
assert raw('Reward__Reward')==raw('Reward__Reward',TARGET)
proof['Reward']='与目标整文件字节相同'
changed=git('diff','--name-only',TARGET).decode().splitlines()
assert set(changed)=={
    'gdconfig/tsv/ActvOnline__ActvOnline.tsv',
    'gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv',
    'gdconfig/tsv/Pack__PackTypeInfo.tsv',
    'gdconfig/tsv/i18n/Text__Text.tsv',
}
proof['whole_tree']='对目标仅原4表有差异；无C#/协议/资源/生成物差异'
report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'target':TARGET,'proof':proof}
(OUT/'相对最新目标完整保真.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(proof,ensure_ascii=False,indent=2))
