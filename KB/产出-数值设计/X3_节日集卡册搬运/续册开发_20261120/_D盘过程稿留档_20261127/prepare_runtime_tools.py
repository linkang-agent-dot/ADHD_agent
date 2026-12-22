"""Copy validated helpers to a fresh run; never modify previous evidence or shared files."""
from pathlib import Path
import json
root=Path(__file__).parent; dst=root/'runtime';dst.mkdir(exist_ok=True)
src=Path(r'D:\X3PrestigeCarryoverRuntime_20261120')
c=json.loads((root/'context-before.json').read_text(encoding='utf-8'))['contexts']['df']
sha=json.loads((root/'df/commit-receipt.json').read_text(encoding='utf-8'))['head']
names=['prestige_runtime_20261120.py','prepare_prestige_overlay_20261120.py','apply_prestige_overlay_20261120.py','restore_prestige_overlay_20261120.py','restore_prestige_registry_20261120.py','restore_prestige_worktree_hooks_20261120.py','prepare_official_fixture.py','feed_prestige_fixture_20261120.py','prepare_center_feed_and_build.py','build_local_test.py','start_local_servers.py','wait_editor_bridge.py','run_actions.py','record_prestige_runtime_20261120.py','screenshot.py','finalize_environment_handoff.py']
names += [p.name for p in src.glob('*.cs') if p.name!='fixture-CfgProtoTextEx.cs']
old=str(src); new=str(dst)
for name in names:
    p=src/name; assert p.is_file(),p
    out=dst/name;assert not out.exists(),out
    s=p.read_text(encoding='utf-8').replace(old,new)
    s=s.replace('eeda3e7b5b99e36d107da6220be99854068daa3d',sha)
    s=s.replace('leader11-20 15:45交回，10:40授权最小源码及本地服重编；余卡与资源奖补验','leader11-20 16:17授权合流后补验；10:40授权最小源码及本地服重编')
    s=s.replace('codex_prestige_carryover_20261120_1545','codex_prestige_merged_20261120_1830')
    # Restrict the historical broad base diff to our feature plus the merged handbook/sea fix files.
    if name=='prestige_runtime_20261120.py':
        oldline="        paths={p for p in changed if (p.startswith('client/') or p.startswith('server/GameServer.Hotfix/'))}"
        assert oldline in s
        s=s.replace(oldline,"        allowed=set(json.loads((ROOT.parent/'df/stage-receipt.json').read_text(encoding='utf-8'))['net_feature_files']) | {'client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'}\n        paths={p for p in changed if p in allowed and (p.startswith('client/') or p.startswith('server/GameServer.Hotfix/'))}")
    if name=='prepare_prestige_overlay_20261120.py':
        oldline="paths=[p for p in paths if p.endswith(('.cs','.cs.meta','.proto','.prefab')) and not p.startswith('server/Tests/')]"
        assert oldline in s
        s=s.replace(oldline,oldline+"\nallowed=set(json.loads((root.parent/'df/stage-receipt.json').read_text(encoding='utf-8'))['net_feature_files']) | {'client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'}\npaths=[p for p in paths if p in allowed]")
    out.write_text(s,encoding='utf-8',newline='')
(dst/'测试brief.md').write_text('''# 合流版实机补验
目标：证明已合海域 KeepOriginalUI 与续轮页奖并存，手册首卡仍可点击。
来源：本目录上层 df/master commit 回执；旧连续录像只作历史，不替代本轮源指纹。
按既有配方新 QA、GM仅造前提，原书架真实进入书页并显示首轮/第二轮页奖，保原入口背景；节日手册首卡点击。
只叠续册及目标手册/海域四文件，所有协议字段不变；完整备份与逐字节还原。正式开关仍0。
''',encoding='utf-8')
print('Fresh runtime helper directory',dst,'source',sha,'shared files untouched')
