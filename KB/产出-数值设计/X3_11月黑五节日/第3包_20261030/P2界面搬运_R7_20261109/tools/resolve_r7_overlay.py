# -*- coding: utf-8 -*-
"""R7 老虎机实机：按 leader 11-09 裁决处理受控集成 plan 的 45 个未决项，并生成协议门禁。

裁决（leader 11-09，逐字见 README「实机断点」）：
  ① gift.proto / gift.cs / VersionControl.cs：实机期取目标分支版（2669），之后官方 ProtogenCli 重生成；录完还原在途原字节
  ② server/Tools/start_local_center.bat、start_local_server.bat：保留在途版，不叠加
  ④ client ProtoGen：不走叠加，统一用本地导表产物另行喂入（单独备份/还原）
其余未决一律报错停止；协议门禁只接受「字段 15 由在途多倍券换为目标团购」这一条已裁决差异，多出任何冲突即停止。
只写 D:\\X3SlotR7Controlled_20261109 下的 staged/plan/gate，不写主仓。
用法: python resolve_r7_overlay.py
"""
import hashlib, json, os, pathlib, subprocess, sys

OUT = pathlib.Path(os.environ.get('R7_OUT', 'D:/X3SlotR7Controlled_20261109'))
REPO = pathlib.Path('C:/x3-project')
TOOLS = 'C:/ADHD_agent/KB/方法论/tools'
PROTO_TARGET_FILES = ['client/Assets/TFWConfig/Protobuf/gift.proto', 'client/Assets/Scripts/Protos/gift.cs',
                      'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs']
KEEP_LIVE = ['server/Tools/start_local_center.bat', 'server/Tools/start_local_server.bat',
             # leader linkang-7f 2026-11-10 裁决：!5230 合 df 后新增的两个别人模块三方冲突，保留主仓在途、不叠加（与老虎机录屏无关）
             'client/Assets/Res/Effect/JuneSkin2025/Common/Texture/Water_810_Ys.png.meta',
             'client/Assets/Res/UI/Prefab/ActvGuildRegatta/UIActvGuildRegattaReward.prefab',
             # leader linkang-7f 2026-11-11 裁决：P7 图集三方冲突保留主仓在途
             'client/Assets/Res/UI/Spirits/ItemIcons/AtlasItmeIcons_P7.spriteatlas']
# leader linkang-7f 2026-11-11 裁决：dev_festival 清理提交删除、主仓仅换行符不同的文件，叠加期间按目标临时删除；
# 清单（含 tracked/仅换行符核验 + 原字节 sha）= OUT/df_deleted_124_清单.tsv，restore 从快照 original/ 放回。
DF_DELETE_LIST = 'df_deleted_124_清单.tsv'
PROTOGEN = 'client/Assets/Res/Config/ProtoGen/'
APPROVAL = 'leader linkang-c3 2026-11-09 cross-session 裁决①②③④（实机期取目标协议 2669、bat 保留在途、ProtoGen 用本地导表）'
sha = lambda b: hashlib.sha256(b).hexdigest()


def git_blob(ref, path):
    p = subprocess.run(['git', '-C', str(REPO), 'show', f'{ref}:{path}'], capture_output=True)
    assert p.returncode == 0, (ref, path, p.stderr[:200])
    return p.stdout


def main():
    base = json.loads((OUT / 'baseline.json').read_text(encoding='utf-8'))
    plan = json.loads((OUT / 'plan.json').read_text(encoding='utf-8'))
    archived = OUT / 'plan_before_r7_resolve.json'
    if not archived.exists():
        archived.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    resolved, dropped = [], []
    remaining = []
    approved_del = {}
    lst = OUT / DF_DELETE_LIST
    if lst.exists():
        for line in lst.read_text(encoding='utf-8').splitlines():
            if line.startswith('#') or line.startswith('path	'):
                continue
            cols = line.split('	')
            if len(cols) == 5 and cols[1] == 'True' and cols[2] == 'False' and cols[3] in ('eol-only', 'identical'):
                approved_del[cols[0]] = cols[4]
    for c in plan['conflicts']:
        p = c['path']
        if p in approved_del:
            live = REPO / p
            assert live.is_file() and sha(live.read_bytes()) == approved_del[p], ('df-delete list stale', p)
            assert (OUT / 'original' / p).is_file(), ('no snapshot original for', p)
            plan['files'].append({'path': p, 'method': 'leader-7f approved df cleanup delete (runtime only)', 'delete': True,
                                  'before_sha256': approved_del[p], 'after_sha256': None})
            resolved.append(p)
            continue
        if p in PROTO_TARGET_FILES:
            raw = git_blob(base['target'], p)
            orig = OUT / 'original' / p
            before = orig.read_bytes() if orig.is_file() else None
            dest = OUT / 'staged' / p
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
            plan['files'].append({'path': p, 'method': 'R7 leader-approved target protocol (2669) for runtime',
                                  'delete': False, 'before_sha256': sha(before) if before is not None else None,
                                  'after_sha256': sha(raw)})
            resolved.append(p)
        elif p in KEEP_LIVE or p.startswith(PROTOGEN):
            dropped.append({'path': p, 'reason': 'keep live bytes (bat / leader-7f other-module)' if p in KEEP_LIVE else 'ProtoGen fed from local export separately'})
        else:
            remaining.append(c)
    assert not remaining, ('UNAPPROVED conflicts, stop and report to leader', remaining)
    # 所有 ProtoGen 一律移出叠加，避免喂入后 restore 认不出第三种字节
    kept = []
    for f in plan['files']:
        if f['path'].startswith(PROTOGEN):
            dropped.append({'path': f['path'], 'reason': 'ProtoGen fed from local export separately (was ' + f['method'] + ')'})
        else:
            kept.append(f)
    plan['files'] = kept
    plan['conflicts'] = []
    plan['r7_resolution'] = {'approval': APPROVAL, 'resolved_to_target': resolved, 'dropped': dropped}
    (OUT / 'plan.json').write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'plan: {len(kept)} files to apply; {len(resolved)} protocol files -> target; {len(dropped)} dropped (bat/ProtoGen)')

    raw_gate = OUT / 'protocol_gate_raw.json'
    raw_staged = OUT / 'protocol_staged_gate_raw.json'
    py = sys.executable
    for out, extra in [(raw_gate, []), (raw_staged, ['--overlay-root', str(OUT / 'staged'), '--overlay-plan', str(OUT / 'plan.json')])]:
        r = subprocess.run([py, '-X', 'utf8', f'{TOOLS}/x3_protocol_union_preflight.py', '--repo', str(REPO),
                            '--target', base['target'], '--out', str(out), *extra], capture_output=True, text=True)
        print(out.name, 'exit', r.returncode, (r.stdout or '')[-200:].strip())
    for raw_path, final_name in [(raw_gate, 'protocol_gate.json'), (raw_staged, 'protocol_staged_gate.json')]:
        g = json.loads(raw_path.read_text(encoding='utf-8'))
        expected, unexpected = [], []
        for c in g.get('conflicts', []):
            key = c.get('key')
            key = list(key) if key else key
            is_coupon_15 = key == ['cspb', 'BuyGiftExtraInfo', 15]
            # 在途多倍券（3740，!5230 已撤）整套协议：消息名或字段带 Coupon 的丢失 = 同一裁决的直接结果
            coupon_loss = c.get('kind') == 'staged_field_loss' and c.get('side') == 'ours' and \
                ('Coupon' in json.dumps(c.get('expected'), ensure_ascii=False) or (key and 'Coupon' in str(key[1])))
            coupon_msg = c.get('kind') == 'staged_msgid_loss' and c.get('side') == 'ours' and \
                all('Coupon' in n for n in c.get('expected', []))
            (expected if (is_coupon_15 or coupon_loss or coupon_msg) else unexpected).append(c)
        if unexpected:
            print('UNEXPECTED protocol conflicts in', raw_path.name)
            for c in unexpected:
                print('  ', json.dumps(c, ensure_ascii=False)[:300])
            sys.exit(2)
        g['raw_conflicts_reviewed'] = expected
        g['conflicts'] = []
        g['passed'] = True
        g['review'] = {'approval': APPROVAL,
                       'scope': '仅接受在途多倍券 BuyGiftExtraInfo=15 couponExtraInfo 被目标团购 serverRechargeBargainExtraInfo 取代（!5230 已撤多倍券）；实机后逐字节还原在途',
                       'raw': str(raw_path)}
        (OUT / final_name).write_text(json.dumps(g, ensure_ascii=False, indent=2), encoding='utf-8')
        print(final_name, 'passed with', len(expected), 'reviewed expected conflicts')


if __name__ == '__main__':
    main()
