"""Fresh acceptance lease; reuse immutable validated fixture, not old restore baselines."""
from pathlib import Path
import json,shutil
parent=Path(__file__).parent;old=parent/'runtime';root=parent/'ready-runtime-2010'
assert not root.exists();root.mkdir()
names=['prestige_runtime_20261120.py','prepare_prestige_overlay_20261120.py','apply_prestige_overlay_20261120.py','restore_prestige_overlay_20261120.py','restore_prestige_registry_20261120.py','build_local_test.py','start_local_servers.py','stop_owned_servers.py','wait_compiled.py','run_actions.py','record_prestige_runtime_20261120.py','screenshot.py','feed_prestige_fixture_20261120.py']
names += [p.name for p in old.glob('*.cs') if p.name!='fixture-CfgProtoTextEx.cs']
for name in names:
    source=old/name;assert source.is_file(),source
    s=source.read_text(encoding='utf-8').replace(str(old),str(root)).replace('leader11-20 16:17授权合流后补验；10:40授权最小源码及本地服重编','leader11-20 16:42续册最高优先，独占至做完；10:40授权最小源码与本地服重编')
    (root/name).write_text(s,encoding='utf-8',newline='')
for name in ['prepare_and_feed_off_book.py','import-and-reload-off.cs']:
    src=Path(r'D:\X3PrestigeCarryoverRuntime_20261120')/name;assert src.is_file()
    (root/name).write_text(src.read_text(encoding='utf-8').replace(str(src.parent),str(root)),encoding='utf-8',newline='')
fixture=old/'fixture-export';dest=root/'fixture-export';(dest/'ProtoGen/i18n').mkdir(parents=True)
names=['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes','AllTableDataMd5.txt']+['i18n/'+p.name for p in (fixture/'ProtoGen/i18n').glob('*.bytes')]
for name in names:shutil.copyfile(fixture/'ProtoGen'/name,dest/'ProtoGen'/name)
shutil.copytree(fixture/'python_pb',dest/'python_pb')
shutil.copyfile(old/'fixture-plan.json',root/'fixture-plan.json')
(root/'测试brief.md').write_text('''# 续册Ready前最终实机
目标：补齐开关关闭后的可见册页；顺带同一新QA快速串联R2=R3同2R、四资源、余卡、确认与三轮上限，连续录屏。
来源：现役df2e99/masterb6cc；已有完整矩阵及合流片。业务代码不再修改，正式开关保持0。
本地临时fixture开1，结束时通过配置热重载关0并重开册页，核库存/卡/已领状态与页面无续册入口；不把重连FTE当开关功能失败，不借遮挡图判通过。
服务端回滚直接恢复已备份的原DLL字节并按原命令重启，避免原代码重复编译再次改写基线。Unity仍重编并核原MVID；完整备份、偏好、HEAD/index/status均按本轮新基线。
''',encoding='utf-8')
print(root)
