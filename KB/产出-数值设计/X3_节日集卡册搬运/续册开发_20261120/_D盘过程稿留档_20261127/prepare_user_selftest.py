from pathlib import Path
import hashlib,json,shutil
parent=Path(__file__).parent;src=parent/'ready-runtime-2010';old=Path(r'D:\X3PrestigeCarryoverRuntime_20261120');root=parent/'user-selftest'
assert not root.exists();root.mkdir()
files=['prestige_runtime_20261120.py','backup_parallel.py','apply_prestige_overlay_20261120.py','stop_owned_servers.py','build_local_test.py','feed_prestige_fixture_20261120.py','start_local_servers.py','wait_compiled.py','snapshot-editor.cs','hold-editor.cs','release-editor.cs','compiled-feature.cs','restore_prestige_overlay_20261120.py','restore_prestige_registry_20261120.py','hold-restore.cs','release-original.cs','restore-editor-preferences.cs','final-editor-readonly.cs','finalize_ready_restore.py']
for name in files:
    p=src/name;assert p.is_file(),p
    data=p.read_text(encoding='utf-8').replace(str(src),str(root))
    data=data.replace('leader11-20 16:42续册最高优先，独占至做完；10:40授权最小源码与本地服重编','leader11-20 17:32用户自测：重新叠17:04快照，Edit编译完成后交用户；用户说可以还原前禁止还原')
    (root/name).write_text(data,encoding='utf-8')
plan=json.loads((old/'source-overlay-plan.json').read_text(encoding='utf-8'));assert not plan['conflicts'] and len(plan['prepared'])==23
for rel,item in plan['prepared'].items():
    p=old/'overlay'/rel;assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],rel
    d=root/'requested-overlay'/rel;d.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,d)
(root/'requested-overlay-plan.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf-8')
fixture=old/'fixture-export/ProtoGen';dest=root/'fixture-export/ProtoGen';dest.mkdir(parents=True)
for name in ['CardGallaryBook.bytes','CardGallaryGroup.bytes','Reward.bytes','AllTableDataMd5.txt']:
    p=fixture/name;assert p.is_file(),p;shutil.copy2(p,dest/name)
(dest/'i18n').mkdir()
for p in (fixture/'i18n').glob('*.bytes'):shutil.copy2(p,dest/'i18n'/p.name)
assert len(list((dest/'i18n').glob('*.bytes')))==16
shutil.copy2(old/'fixture-plan.json',root/'fixture-plan.json')
shutil.copy2(src/'inspection.json',root/'inspection.json')
(root/'AUTHORITY.md').write_text('''# 用户自测环境（17:32指令）

恢复D:/X3PrestigeCarryoverRuntime_20261120已实测23文件快照及同批官方私有导表结果，书1081002私有开关1、正式0。只到Edit稳定和本地服就绪，不进Play、不登录；归属交“用户(linkang) 自测·续册”。用户说“可以还原”前禁止调用任何restore或stop测试服。新的原始备份与归属回执在本目录，不复用旧备份还原。
''',encoding='utf-8')
print('User selftest helpers/23 requested source snapshots/private official fixture prepared on D; main untouched')
