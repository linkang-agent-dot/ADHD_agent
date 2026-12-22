from pathlib import Path
import sys,importlib,json,hashlib,datetime
W=Path(r'D:/X3Worktrees/bf3733-merged-df11-20261103')
O=Path(__file__).parent
P=W/'gdconfig/temp_dev'
sys.path.insert(0,str(P/'python_pb'))
def load(name):
    m=importlib.import_module(name+'_pb2')
    x=getattr(m,'C'+name)()
    x.ParseFromString((P/'ProtoGen'/(name+'.bytes')).read_bytes())
    return x
ao,fs,shelf,pack,reward=[load(x) for x in ['ActvOnline','ActvFlashSale','ActvFlashSalePack','Pack','Reward']]
assert ao.Configs[101051].ContentID==8212
assert list(ao.Configs[101051].TopResource)==[1057]
assert list(ao.Configs[101051].PlayerLv)==[6,99]
assert ao.Configs[101051].TimeController==0
for id in [8210,8212]:
    c=fs.Configs[id]
    assert list(c.StageThresholds)==[2,5,10]
    assert list(c.StageRewardIds)==[8212201,8212202,8212203]
    assert c.PersonalLimitPerWindow==1
assert fs.Configs[8212].PackGroup==82121
assert len([c for c in shelf.Configs.values() if c.Group==82121])==9
for i in range(9):
    c=shelf.Configs[821201+i]
    assert (c.Group,c.PackId,c.Sort)==(82121,211240+i,i+1)
    assert pack.Configs[c.PackId].Content==c.PackId
for id in range(100652,100657):
    whitelist=set(ao.Configs[id].RechargePointPackWhitelist)
    assert set(range(211241,211249))<=whitelist
    assert 211240 not in whitelist
for packid in range(211241,211249):
    assert packid in ao.RechargePointPackToContentIds
for group,item in [(8212201,230012),(8212202,230013),(8212203,52003)]:
    rows=[r for r in reward.Configs.values() if r.RewardID==group]
    assert len(rows)==1
    r=rows[0]
    assert (r.ItemType,r.ItemID,r.DropType,r.DropParaVal)==(1,item,1,10000)
    assert list(r.NumList)==[1]
for group,item,num in [(211201,1242,25),(211204,1242,500),(211241,1057,12),(211246,1057,250)]:
    rows=[r for r in reward.Configs.values() if r.RewardID==group and r.ItemID==item]
    assert len(rows)==1 and list(rows[0].NumList)==[num]
assert not [r for r in reward.Configs.values() if 211240<=r.RewardID<=211248 and r.ItemID==1242]
assert all(id in reward.Configs for id in range(16134000,16134028))
e=json.loads((O/'export_result.json').read_text(encoding='utf-8'))
assert e['exit_code']==0 and not e['errors'] and e['sources_unchanged']
assert all(hashlib.sha256((W/'gdconfig/tsv'/n).read_bytes()).hexdigest()==v for n,v in e['source_sha256'].items())
d={'at':datetime.datetime.now().astimezone().isoformat(),'passed':True,'scope':'exported bytes and same six source SHA; not runtime','checks':['AO101051->8212->82121->nine Pack/Reward','both phases 2/5/10 -> blue/purple boxes and legendary token','eight cash whitelist and reverse map','first phase keys25/500 untouched; phase2 compass12/250; no keys','28 new Reward internal rows','source SHA unchanged since exit0 export'],'bytes_sha256':{n:hashlib.sha256((P/'ProtoGen'/(n+'.bytes')).read_bytes()).hexdigest() for n in ['ActvOnline','ActvFlashSale','ActvFlashSalePack','Pack','Reward']}}
(O/'exported_bytes_verify.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(d,ensure_ascii=False,indent=2))
