"""Read-only audit of R6 replay against its fixed new target; optional fresh bytes."""
from pathlib import Path
import collections
import csv
import datetime
import io
import json
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-bf-four-items-20261104')
BASE='f83797ddd7fed9250663a89b59f5a7f701e415bb'
SOURCE='f96db25f1dc0d0bf92521f23eb2d16c84db1fc9f'
ADDS=[str(i) for i in range(130195,130200)]

def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args],env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})

def raw(name,ref=None):
    path='gdconfig/tsv/'+name+'.tsv'
    return git('show',ref+':'+path) if ref else (WT/path).read_bytes()

def rows(name,ref=None):
    text=raw(name,ref).decode('utf-8-sig')
    return list(csv.reader(io.StringIO(text),delimiter='\t'))

def table(name,field,ref=None):
    rr=rows(name,ref)
    hi=next(i for i,row in enumerate(rr) if row and row[0].lower()=='id' and field in row)
    h=rr[hi]
    data={row[0]:row for row in rr[hi+1:] if row and row[0].isdigit()}
    return h,data

head=git('rev-parse','HEAD').decode().strip()
assert git('show','-s','--format=%P','HEAD').decode().strip()==BASE
assert git('branch','--show-current').decode().strip()=='fix/bf-config-five-items-df-r6-20261104'
proof={}
h,b=table('ActvOnline__ActvOnline','ItemRecycle',BASE)
_,a=table('ActvOnline__ActvOnline','ItemRecycle')
assert a.keys()==b.keys()
expected={key:row.copy() for key,row in b.items()}
idx=h.index('ItemRecycle')
assert expected['101357'][idx]=='1243,2102'
expected['101357'][idx]='1243,82062012'
idx=h.index('RechargePointPackWhitelist')
counts={}
for i in range(100652,100657):
    key=str(i)
    old=expected[key][idx].split('|')
    if i!=100652:
        assert not set(ADDS)&set(old)
        expected[key][idx]+='|'+'|'.join(ADDS)
    current=expected[key][idx].split('|')
    assert len(current)==len(set(current))==217 and set(ADDS)<=set(current)
    counts[key]=[len(old),len(current)]
assert a==expected
assert all(set(a[str(i)][idx].split('|'))==set(a['100652'][idx].split('|')) for i in range(100653,100657))
proof['AO_only_five_rows_authorized_fields_target_others_preserved']=True
proof['minute_reward_and_four_pure_append_100652_unchanged']=True
h,b=table('HeroClubInteract__HeroClubInteract','HeroCfgID',BASE)
_,a=table('HeroClubInteract__HeroClubInteract','HeroCfgID')
expected={key:row.copy() for key,row in b.items()}
for field in ['WhisperUnlockItem','IntimateUnlockItem']:
    ix=h.index(field)
    assert expected['44'][ix]=='0'
    expected['44'][ix]='1230'
assert a==expected
proof['HCI_only_two_cells_target_others_preserved']=True
h,b=table('Pack__PackTypeInfo','MallType',BASE)
_,a=table('Pack__PackTypeInfo','MallType')
_,source=table('Pack__PackTypeInfo','MallType',SOURCE)
assert a.keys()-b.keys()=={'2081001'} and not b.keys()-a.keys()
assert all(a[key]==b[key] for key in b) and a['2081001']==source['2081001']
proof['PTI_one_approved_row_no_old_row_change']=True

def text_index(rr):
    out=collections.defaultdict(collections.Counter)
    for row in rr[4:]:
        if not row:continue
        values=row[1:]
        while values and values[-1]=='':values=values[:-1]
        for key in row[0].split('|'):out[key][tuple(values)]+=1
    return out

b=text_index(rows('i18n/Text__Text',BASE))
a=text_index(rows('i18n/Text__Text'))
assert a.keys()-b.keys()=={'TXT_PackTypeInfo_Name_2081001'} and not b.keys()-a.keys()
assert all(a[key]==b[key] for key in b)
assert a['TXT_PackTypeInfo_Name_2081001']==a['TXT_Pack_Name_2081001']
proof['Text_all_target_key_values_and_duplicate_counts_preserved_one_alias_added']=True
expected_files={'gdconfig/tsv/ActvOnline__ActvOnline.tsv','gdconfig/tsv/HeroClubInteract__HeroClubInteract.tsv','gdconfig/tsv/Pack__PackTypeInfo.tsv','gdconfig/tsv/i18n/Text__Text.tsv'}
assert set(git('diff','--name-only',BASE,head).decode().splitlines())==expected_files
assert raw('Reward__Reward')==raw('Reward__Reward',BASE)
assert raw('Hero__HeroSkin')==raw('Hero__HeroSkin',BASE)
proof['whole_tree_only_four_TSV_no_code_resource_protocol_outputs']=True

hp,packs=table('Pack__Pack','Price',BASE)
hpr,prices=table('Pack__PackPrice','Dollar',BASE)
cash=[]
for key in ADDS:
    pack=dict(zip(hp,packs[key]));price=dict(zip(hpr,prices[pack['Price']]))
    assert pack['IsOn']=='1' and int(price['Dollar'])>0
    cash.append({'id':int(key),'priceId':pack['Price'],'cents':int(price['Dollar'])})
proof['cash_five_target_packs_enabled_positive']=True

if '--bytes' in sys.argv:
    pb=WT/'gdconfig/temp_dev'
    sys.path.insert(0,str(pb/'python_pb'))
    from ActvOnline_pb2 import CActvOnline
    from Reward_pb2 import CReward
    from Item_pb2 import CItem
    from HeroClubInteract_pb2 import CHeroClubInteract
    from PackTypeInfo_pb2 import CPackTypeInfo
    from HeroSkin_pb2 import CHeroSkin
    from Pack_pb2 import CPack
    from PackPrice_pb2 import CPackPrice
    from CustomMessage_pb2 import CDictStringStringInnerMessage
    def load(cls,name):
        msg=cls();msg.ParseFromString((pb/'ProtoGen'/(name+'.bytes')).read_bytes());return msg
    ao=load(CActvOnline,'ActvOnline')
    for i in range(100652,100657):
        values=list(ao.Configs[i].RechargePointPackWhitelist)
        assert len(values)==len(set(values))==217 and set(map(int,ADDS))<=set(values)
    assert list(ao.Configs[101357].ItemRecycle)==[1243,82062012]
    reward=load(CReward,'Reward');rr=[v for v in reward.Configs.values() if v.RewardID==82062012]
    assert len(rr)==1
    r=rr[0];assert (r.ItemType,r.ItemID,list(r.NumList),r.DropType,r.DropParaVal)==(1,11001,[1],1,10000)
    item=load(CItem,'Item').Configs[11001];assert item.SubType==1 and list(item.UseParameter)==[60]
    club=load(CHeroClubInteract,'HeroClubInteract').Configs[44]
    assert club.WhisperUnlockItem==club.IntimateUnlockItem==1230
    mall=load(CPackTypeInfo,'PackTypeInfo').Configs[2081001]
    assert mall.MallType==9 and list(mall.Content)==[2081001]
    assert load(CHeroSkin,'HeroSkin').Configs[104405].IsHide
    packs_pb=load(CPack,'Pack');prices_pb=load(CPackPrice,'PackPrice')
    for record in cash:
        pack=packs_pb.Configs[record['id']]
        assert pack.Price==record['priceId'] and not pack.UseGem
        assert prices_pb.Configs[record['priceId']].Dollar==record['cents']
    tr=rows('i18n/Text__Text')
    row=next(row for row in tr[4:] if row and 'TXT_Pack_Name_2081001' in row[0].split('|'))
    for col,lang in enumerate(tr[0][3:19],3):
        msg=CDictStringStringInnerMessage();msg.ParseFromString((pb/'ProtoGen/i18n'/(lang+'.bytes')).read_bytes())
        assert msg.Vals['TXT_PackTypeInfo_Name_2081001']==msg.Vals['TXT_Pack_Name_2081001']==row[col]
    proof['fresh_eight_containers_full_recycle_cash_five_rows_and_other_items']=True
    proof['fresh_sixteen_language_alias_bytes']=True

report={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':head,'base':BASE,'approved_source':SOURCE,'checks':proof,'whitelist_counts':counts,'cash_packs':cash,'Text_target_keys':len(b),'Text_result_keys':len(a),'scope':'重放增量审查，未作运行/支付/部署或整体业务放行'}
(ROOT/('源与bytes增量核验.json' if '--bytes' in sys.argv else '源增量核验.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
