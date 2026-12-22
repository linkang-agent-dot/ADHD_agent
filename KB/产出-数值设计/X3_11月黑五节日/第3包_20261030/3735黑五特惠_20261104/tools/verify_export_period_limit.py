"""11-04 本期限购版：用本人稀疏WT官方导出反解bytes，核三AO PackDailyRefresh=false + 原链路/日弹/白名单/33条固定奖不变。"""
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from google.protobuf import descriptor_pb2, descriptor_pool, message_factory, json_format

out = Path(__file__).resolve().parents[1]
OUTDIR = Path(r'D:/X3Export/bf-special-cfg-20261104')
repo = Path(r'C:\x3p-wt-bf-special-cfg-20261104')
exporter = repo/'gdconfig/Tools/table_exporter'
sys.path.insert(0,str(exporter))
import Const
proto = OUTDIR/'official_export/Proto'
data = OUTDIR/'official_export/ProtoGen'
descriptor = OUTDIR/'3735-descriptors.pb'
run = subprocess.run([Const.PTOTOC_PATH,'-I',str(proto),'--include_imports',
                       '--descriptor_set_out='+str(descriptor),
                       *[str(proto/(n+'.proto')) for n in ['ActvOnline','ChainPack','Pack','Reward']]],capture_output=True)
assert run.returncode == 0, run.stderr.decode('utf-8','replace')
files = descriptor_pb2.FileDescriptorSet.FromString(descriptor.read_bytes())
pool = descriptor_pool.DescriptorPool()
remaining = list(files.file)
while remaining:
    progress = False
    for f in remaining[:]:
        try:
            pool.Add(f)
        except TypeError:
            continue
        remaining.remove(f)
        progress = True
    assert progress,[f.name for f in remaining]
decoded = {}
objects = {}
for name in ['ActvOnline','ChainPack','Pack','Reward']:
    cls = message_factory.GetMessageClass(pool.FindMessageTypeByName('GameCommon.Cfg.C'+name))
    obj = cls.FromString((data/(name+'.bytes')).read_bytes())
    objects[name] = obj
    ids = {'ActvOnline':list(range(106150,106153))+list(range(100652,100657)),
           'ChainPack':list(range(950,953)),'Pack':list(range(3735001,3735010)),
           'Reward':list(range(16135000,16135033))}[name]
    decoded[name] = {str(i):json_format.MessageToDict(obj.Configs[i],preserving_proto_field_name=True)
                     for i in ids}
checks = []
for i in range(3):
    ao = objects['ActvOnline'].Configs[106150+i]
    chain = objects['ChainPack'].Configs[950+i]
    assert ao.TimeController == 0 and ao.ChainPackID == 950+i and not ao.PackDailyRefresh
    assert not ao.DailyPopup and not ao.UIOverride and not ao.ActivityBoundPacks and ao.ShopID == 0
    assert chain.MainBtn and list(chain.CustomParameters) == [5,0,0,0,2]
    assert list(chain.PackList) == list(range(3735001+i*3,3735004+i*3))
    for j,pid in enumerate(chain.PackList):
        pack = objects['Pack'].Configs[pid]
        assert pack.BuyCount == 1
        assert list(pack.PopUp) == ([1] if j == 0 else [])
    checks.append(f'period_{i+1}_no_daily_refresh_chain_popup_cap_pass')
for aid in range(100652,100657):
    whitelist = set(objects['ActvOnline'].Configs[aid].RechargePointPackWhitelist)
    assert set(range(3735001,3735010)) <= whitelist
    assert set(range(211241,211249)) <= whitelist
    checks.append(f'whitelist_{aid}_both_additions_pass')
rows = list(csv.reader((repo/'gdconfig/tsv/Reward__Reward.tsv').open(encoding='utf-8-sig',newline=''),delimiter='\t'))
headers = rows[5]
original = json.loads((out/'原稿审计/audit.json').read_text(encoding='utf-8'))
expected = {x['id']:x['quantity'] for x in original['targets']}
for pid in range(3735001,3735010):
    pack = objects['Pack'].Configs[pid]
    members = [r for r in rows[6:] if r and len(r)>1 and r[1] == str(pack.Content)]
    quantity = {}
    for row in members:
        r = dict(zip(headers,row))
        actual = objects['Reward'].Configs[int(r['ID'])]
        assert actual.ItemID == int(r['ItemID']) and list(actual.NumList) == [int(r['MinNum'])]
        assert actual.ItemType == 1 and actual.DropType == 1 and actual.DropParaVal == 10000
        quantity[str(actual.ItemID)] = quantity.get(str(actual.ItemID),0)+actual.NumList[0]
    assert quantity == expected[str(pid)], (pid,quantity,expected[str(pid)])
    checks.append(f'pack_{pid}_full_reward_pass')
result = {'passed':True,'checks':checks,'decoded':decoded,
          'bytes_sha256':{name:hashlib.sha256((data/(name+'.bytes')).read_bytes()).hexdigest()
                          for name in objects},
          'source_sha256':{name:hashlib.sha256((repo/'gdconfig/tsv'/name).read_bytes()).hexdigest()
                           for name in ['ActvOnline__ActvOnline.tsv','Pack__ChainPack.tsv','Pack__Pack.tsv','Reward__Reward.tsv']}}
(out/'bytes反解验证_本期限购_20261104.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS',len(checks),'source-to-bytes checks')
