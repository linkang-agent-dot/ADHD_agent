"""Verify exactly two exchange-currency recycle replacements and fresh bytes."""
from pathlib import Path
import csv
import datetime
import hashlib
import io
import json
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
WT=Path(r'C:\x3p-wt-bf-four-items-20261104')
BASE='29eabcfd6a54bb1490a8d140c952454e03c5ca6f'
REL='gdconfig/tsv/ActvOnline__ActvOnline.tsv'
EXPECTED={
    '106911':('230015,2100','230015,82062012'),
    '102818':('1057,4200100|1058,4200101|1202,2100','1057,4200100|1058,4200101|1202,82062012'),
}

def git(*args):
    return subprocess.check_output(['git','-C',str(WT),*args],env={**os.environ,'GIT_OPTIONAL_LOCKS':'0'})

head=git('rev-parse','HEAD').decode().strip()
assert git('show','-s','--format=%P','HEAD').decode().strip()==BASE
assert git('diff','--name-only',BASE,head).decode().splitlines()==[REL]
old=git('show',BASE+':'+REL)
new=(WT/REL).read_bytes()
before=old.splitlines(keepends=True)
after=new.splitlines(keepends=True)
assert len(before)==len(after)
h=next(line.decode().rstrip('\r\n').split('\t') for line in before if line.startswith(b'ID\t') and b'ItemRecycle' in line)
col=h.index('ItemRecycle')
found=[]
for b,a in zip(before,after):
    if a==b:continue
    bv=b.split(b'\t');av=a.split(b'\t');key=bv[0].decode()
    assert key in EXPECTED and av[0]==bv[0]
    assert (bv[col].decode(),av[col].decode())==EXPECTED[key]
    av[col]=bv[col]
    assert b'\t'.join(av)==b
    found.append(key)
assert set(found)==set(EXPECTED)
for name in ['Reward__Reward','Item__Item']:
    rel='gdconfig/tsv/'+name+'.tsv'
    assert git('show',BASE+':'+rel)==(WT/rel).read_bytes()
checks={'one_file_only_two_authorized_cells':True,'all_other_rows_fields_and_draw_mappings_byte_identical':True,'shared_Reward_and_Item_byte_identical':True}
result={'at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'commit':head,'base':BASE,'checks':checks,'edits':{k:{'before':v[0],'after':v[1]} for k,v in EXPECTED.items()},'AO_source_sha256':hashlib.sha256(new).hexdigest()}
if '--bytes' in sys.argv:
    pb=WT/'gdconfig/temp_dev'
    sys.path.insert(0,str(pb/'python_pb'))
    from ActvOnline_pb2 import CActvOnline
    from Reward_pb2 import CReward
    from Item_pb2 import CItem
    def load(cls,name):
        msg=cls();msg.ParseFromString((pb/'ProtoGen'/(name+'.bytes')).read_bytes());return msg
    ao=load(CActvOnline,'ActvOnline')
    actual={str(key):list(ao.Configs[key].ItemRecycle) for key in [106911,102818,101357]}
    assert actual['106911']==[230015,82062012]
    assert actual['102818']==[1057,4200100,1058,4200101,1202,82062012]
    assert actual['101357']==[1243,82062012]
    reward=load(CReward,'Reward');group=[row for row in reward.Configs.values() if row.RewardID==82062012]
    assert len(group)==1
    r=group[0]
    assert (r.ItemType,r.ItemID,list(r.NumList),r.DropType,r.DropParaVal)==(1,11001,[1],1,10000)
    it=load(CItem,'Item').Configs[11001]
    assert (it.Type,it.SubType,it.UseEffect,list(it.UseParameter))==(5,1,7,[60])
    for key in range(100652,100657):
        values=list(ao.Configs[key].RechargePointPackWhitelist)
        assert len(values)==len(set(values))==217 and set(range(130195,130200))<=set(values)
    checks.update(fresh_two_AO_recycle_bytes_exact=True,shared_reward_one_item_guaranteed_universal_60_seconds=True,old_medal_and_five_whitelist_bytes_preserved=True)
    result['ItemRecycle_bytes']=actual
    result['per_item_compensation']={'ItemID':11001,'count':1,'universal_speedup_seconds':60}
    result['native_exposure']='每种兑换币N个→N个1分钟通用加速；不虚构钻石等价或期末余额'
result['scope']='只核源与本地导出bytes；未操作实际回收/邮件/部署，不称整案业务通过'
(ROOT/('源与bytes核验.json' if '--bytes' in sys.argv else '源增量核验.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
