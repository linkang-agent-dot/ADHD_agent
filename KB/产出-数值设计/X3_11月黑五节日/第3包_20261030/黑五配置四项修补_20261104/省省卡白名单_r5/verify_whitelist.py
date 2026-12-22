"""Verify the exact append-only source delta and freshly exported cash-pack chain."""
from pathlib import Path
import csv
import datetime
import hashlib
import io
import json
import os
import subprocess
import sys

OUT=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-bf-four-items-20261104')
BASE='eaa1a994b793a3147dde36168547253319dbb836'
TARGET='82fa53e7a13fa47a05e708de0998131263ef8d6d'
ADDS=[str(i) for i in range(130195,130200)]
REL='gdconfig/tsv/ActvOnline__ActvOnline.tsv'

def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args],env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})

def table(name,field,ref=None):
    rel='gdconfig/tsv/'+name+'.tsv'
    raw=git('show',ref+':'+rel) if ref else (WT/rel).read_bytes()
    txt=raw.decode('utf-8-sig')
    rows=list(csv.reader(io.StringIO(txt),delimiter='\t'))
    hi=next(i for i,row in enumerate(rows) if row and row[0].lower()=='id' and field in row)
    return {row[0]:dict(zip(rows[hi],row)) for row in rows[hi+1:] if row and row[0].isdigit()}

head=git('rev-parse','HEAD').decode().strip()
assert git('diff','--name-only',BASE,head).decode().splitlines()==[REL]
old=git('show',BASE+':'+REL)
new=(WT/REL).read_bytes()
old_lines=old.splitlines(keepends=True)
lines=new.splitlines(keepends=True)
assert len(old_lines)==len(lines)
header=next(line.decode().rstrip('\r\n').split('\t') for line in lines if line.startswith(b'ID\t') and b'RechargePointPackWhitelist' in line)
col=header.index('RechargePointPackWhitelist')
changes=[]
for before,after in zip(old_lines,lines):
    if before==after:
        continue
    b=before.split(b'\t')
    a=after.split(b'\t')
    key=b[0].decode()
    assert a[0]==b[0] and key in {'100653','100654','100655','100656'}
    assert a[col]==b[col]+('|'+'|'.join(ADDS)).encode()
    a[col]=b[col]
    assert b'\t'.join(a)==before
    changes.append(key)
assert set(changes)=={'100653','100654','100655','100656'}
checks={'only_one_file_four_cells_changed':True,'pure_tail_append_no_other_byte_changes':True,'no_new_regatta_or_other_ids':True}
ao=table('ActvOnline__ActvOnline','RechargePointPackWhitelist')
before_ao=table('ActvOnline__ActvOnline','RechargePointPackWhitelist',BASE)
assert ao['100652']==before_ao['100652']
members={}
counts={}
for i in range(100652,100657):
    key=str(i)
    values=ao[key]['RechargePointPackWhitelist'].split('|')
    assert len(values)==len(set(values))==217 and set(ADDS)<=set(values)
    members[key]=values
    counts[key]={'before':len(before_ao[key]['RechargePointPackWhitelist'].split('|')),'after':len(values)}
assert all(set(v)==set(members['100652']) for v in members.values())
assert ao['101357']['ItemRecycle']=='1243,82062012'
checks.update(AO100652_unchanged=True,five_rows_same_217_members_no_duplicates=True,medal_one_minute_unchanged=True)

packs=table('Pack__Pack','Price',TARGET)
prices=table('Pack__PackPrice','Dollar',TARGET)
pack_proof=[]
for key in ADDS:
    pack=packs[key]
    price=prices[pack['Price']]
    assert pack['IsOn']=='1' and int(price['Dollar'])>0
    pack_proof.append({'PackID':int(key),'name':pack['Name'],'IsOn':1,'PriceId':pack['Price'],'priceCents':int(price['Dollar'])})
checks['five_target_packs_enabled_positive_cash_prices']=True

pb=WT/'gdconfig/temp_dev'
sys.path.insert(0,str(pb/'python_pb'))
from ActvOnline_pb2 import CActvOnline
from Pack_pb2 import CPack
from PackPrice_pb2 import CPackPrice
from Reward_pb2 import CReward
from Item_pb2 import CItem

def load(cls,name):
    msg=cls()
    msg.ParseFromString((pb/'ProtoGen'/(name+'.bytes')).read_bytes())
    return msg

a=load(CActvOnline,'ActvOnline')
pack_bytes=load(CPack,'Pack')
price_bytes=load(CPackPrice,'PackPrice')
for key,values in members.items():
    actual=list(a.Configs[int(key)].RechargePointPackWhitelist)
    assert actual==[int(value) for value in values]
for p in pack_proof:
    key=p['PackID']
    actual=pack_bytes.Configs[key]
    assert actual.Price==p['PriceId']
    assert price_bytes.Configs[p['PriceId']].Dollar==p['priceCents']
assert list(a.Configs[101357].ItemRecycle)==[1243,82062012]
rw=load(CReward,'Reward')
group=[row for row in rw.Configs.values() if row.RewardID==82062012]
assert len(group)==1
one=group[0]
assert (one.ItemType,one.ItemID,list(one.NumList),one.DropType,one.DropParaVal)==(1,11001,[1],1,10000)
item=load(CItem,'Item').Configs[11001]
assert item.SubType==1 and list(item.UseParameter)==[60]
checks.update(five_whitelist_bytes_exact_source=True,pack_cash_price_bytes_chain=True,medal_bytes_reward_item_full_chain_unchanged=True)
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':head,'base':BASE,'target_snapshot':TARGET,'checks':checks,'counts':counts,'five_pack_cash_proof':pack_proof,'AO_source_sha256':hashlib.sha256(new).hexdigest(),'list_order_note':'只在四行末尾追加；五行成员相同，100652原顺序及整行原样，不为字符串顺序一致重排任何旧包','boundary':'只核本地源/bytes；不声称线上已生效、实际支付累计已运行验收'}
(OUT/'白名单纯追加与bytes反查.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
