# -*- coding: utf-8 -*-
"""v8 定稿落地后反查导出 bytes：九包奖励逐项 = 用户定稿；Pack→Content 链不变；三 AO 本期限购/海妖等级；五白名单含 3735 且项数。
用法: python -X utf8 verify_export_v8.py  （读 D:/X3Export/bf-special-cfg-20261104b/official_export）"""
import json, hashlib, subprocess, sys
from pathlib import Path
from google.protobuf import descriptor_pb2, descriptor_pool, message_factory, json_format

W = Path(r"D:\X3Worktrees\bf-special-cfg-20261104b")
D = Path(r"D:\X3Export\bf-special-cfg-20261104b")
OUT = Path(__file__).resolve().parents[1] / "bytes反解验证_v8定稿_20261104.json"
sys.path.insert(0, str(W / "gdconfig/Tools/table_exporter"))
import Const

proto = D / "official_export/Proto"; data = D / "official_export/ProtoGen"; desc = D / "3735-v8-descriptors.pb"
run = subprocess.run([Const.PTOTOC_PATH, "-I", str(proto), "--include_imports", "--descriptor_set_out=" + str(desc),
                      *[str(proto / (n + ".proto")) for n in ["ActvOnline", "ChainPack", "Pack", "Reward"]]], capture_output=True)
assert run.returncode == 0, run.stderr.decode("utf-8", "replace")
files = descriptor_pb2.FileDescriptorSet.FromString(desc.read_bytes())
pool = descriptor_pool.DescriptorPool(); rem = list(files.file)
while rem:
    prog = False
    for f in rem[:]:
        try: pool.Add(f)
        except TypeError: continue
        rem.remove(f); prog = True
    assert prog
obj = {n: message_factory.GetMessageClass(pool.FindMessageTypeByName("GameCommon.Cfg.C" + n)).FromString((data / (n + ".bytes")).read_bytes())
       for n in ["ActvOnline", "ChainPack", "Pack", "Reward"]}
GEM = [10000, 25000, 50000]; VIP = [100, 250, 500]
EXP = {}
for i in range(3):
    EXP[3735001 + i] = {1142: [560000, 1400000, 2800000][i], 1143: [14, 35, 70][i], 1002: GEM[i], 2022: VIP[i]}
    EXP[3735004 + i] = {52003: [56, 140, 280][i], 19003: [12, 30, 60][i], 1008: [12000, 30000, 60000][i], 1002: GEM[i], 2022: VIP[i]}
    EXP[3735007 + i] = {55015: [24, 60, 120][i], 55100: [300, 800, 1700][i], 55004: [33, 83, 166][i], 1002: GEM[i], 2022: VIP[i]}
checks = []; decoded = {}
rew = obj["Reward"].Configs
by_group = {}
for rid in range(16135000, 16135042):
    r = rew[rid]
    assert r.ItemType == 1 and r.DropType == 1 and r.DropParaVal == 10000, rid
    by_group.setdefault(r.RewardID, []).append((rid, r.ItemID, list(r.NumList)))
assert 16135042 not in rew or rew[16135042].RewardID not in range(826735, 826744)
for pid, exp in EXP.items():
    pack = obj["Pack"].Configs[pid]
    assert pack.BuyCount == 1, pid
    rows = by_group[pack.Content]
    ids = [x[0] for x in rows]; assert ids == list(range(ids[0], ids[0] + len(ids))), (pid, "行号不连续")
    got = {x[1]: x[2][0] for x in rows}
    assert got == exp, (pid, got, exp)
    decoded[str(pid)] = {"Content": pack.Content, "rows": ids, "items": got}
    checks.append(f"pack_{pid}_v8_items_pass")
for i in range(3):
    ao = obj["ActvOnline"].Configs[106150 + i]
    assert not ao.PackDailyRefresh and ao.ChainPackID == 950 + i
    assert list(ao.PlayerLv) == ([14, 99] if i == 0 else [6, 99]), list(ao.PlayerLv)
    assert list(obj["ChainPack"].Configs[950 + i].PackList) == list(range(3735001 + i * 3, 3735004 + i * 3))
    checks.append(f"ao_{106150 + i}_period_limit_chain_pass")
wl = {}
for aid in range(100652, 100657):
    w = list(obj["ActvOnline"].Configs[aid].RechargePointPackWhitelist)
    assert set(range(3735001, 3735010)) <= set(w) and len(w) == len(set(w)); wl[aid] = len(w)
    checks.append(f"whitelist_{aid}_{len(w)}_pass")
res = {"passed": True, "checks": checks, "whitelist_counts": wl, "decoded": decoded,
       "bytes_sha256": {n: hashlib.sha256((data / (n + ".bytes")).read_bytes()).hexdigest() for n in obj},
       "source_sha256": {n: hashlib.sha256((W / "gdconfig/tsv" / n).read_bytes()).hexdigest() for n in ["ActvOnline__ActvOnline.tsv", "Pack__ChainPack.tsv", "Pack__Pack.tsv", "Reward__Reward.tsv"]}}
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
print("PASS", len(checks), "checks; whitelist", wl)
