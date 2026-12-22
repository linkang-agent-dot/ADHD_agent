from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import psutil
import subprocess
root=Path(r'D:\X3PrestigeRuntime_20261120');main=Path(r'C:\x3-project');case=Path(__file__).parent/'续册开发_20261120'
ownerpath=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
baseline=json.loads((root/'file-baseline.json').read_text(encoding='utf-8'));plan=json.loads((root/'restore-plan-v2.json').read_text(encoding='utf-8'))
bad=[rel for rel in plan['restore_from_backups'] if hashlib.sha256((main/rel).read_bytes()).hexdigest()!=baseline[rel]['sha256']];assert not bad,bad
def git(*args):return subprocess.check_output(['git','-C',str(main),*args],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
status=git('status','--porcelain=v1','-z','--untracked-files=all');(root/'status-final.bin').write_bytes(status)
assert status==(root/'status-original.bin').read_bytes()
assert git('rev-parse','HEAD')==(root/'head-original.bin').read_bytes()
assert git('ls-files','-s','-z')==(root/'index-original.bin').read_bytes()
editor=json.loads(json.loads((root/'final-editor-readonly.json').read_text(encoding='utf-8'))['result']['data']['result'])
assert not any(editor[k] for k in ['play','compiling','updating','sceneDirty','refreshHold','recording'])
assert all(editor['preferenceMatches'].values()) and all(editor['bootMatches'].values())
original=json.loads((root/'process-baseline-private.json').read_text(encoding='utf-8'))
processes=[]
for old in original:
    if old['name'] not in ['GameServer.exe','MapServer.exe','CenterServer.exe']:continue
    found=[]
    for p in psutil.process_iter(['pid','name','cmdline','cwd']):
        if p.info['name']==old['name'] and p.info['cmdline']==old['cmdline'] and p.info['cwd'].lower()==old['cwd'].lower():found.append(p.info)
    assert len(found)==1,(old['name'],len(found))
    processes.append({'name':old['name'],'pid':found[0]['pid'],'command_and_cwd_restored':True,'center_untouched':found[0]['pid']==old['pid'] if old['name']=='CenterServer.exe' else None})
for name in ['game','map']:
    log=(root/f'original-restored-{name}.stdout.log').read_text(encoding='utf-8',errors='replace')
    assert 'Server Start Success' in log and not any(x in log for x in ['Server Start Failed','InvalidProtocolBufferException','ReflectionTypeLoadException','Could not load type'])
receipt={'at':datetime.now().isoformat(),'files_restore':json.loads((root/'restore-files-receipt-v2.json').read_text()),'after_original_editor_recompile_111_overlay_files_mismatches':bad,'head_exact':True,'index_exact':True,'status_exact':True,'original_game_main_logic_mvid_restored':editor['mvid'],'editor':editor,'processes':processes,'prefs_registry':json.loads((root/'prefs-restore-receipt.json').read_text()),'network_protocol_overlay':False,'clock_GM_used':False,'test_qa_data_retained':32819,'owner_handoff':'leader(linkang-25) 待分配'}
dest=case/'共享环境最终还原回执_20261120.json';dest.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
owner=json.loads(ownerpath.read_text(encoding='utf-8-sig'));assert owner['current_owner']=='01a1f1a8-9113-7120-acd3-c9bf2246cb81'
owner.update(current_owner='leader(linkang-25) 待分配',state='cardbook_prestige_restored_handed_to_leader',at=receipt['at'],recording=False,live_written=False,receipt=str(dest),reason='续册实机及资源展示补验结束；源码/配置/二进制、Editor与登录偏好已还原；原Game/Map已起，Center未动')
owner['cardbook_prestige_handoff_20261120']=receipt
owner['last_observation']=editor
ownerpath.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
print('Shared environment restored and owner handed to leader:',dest)
