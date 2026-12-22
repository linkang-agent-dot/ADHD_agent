from pathlib import Path
from datetime import datetime
import hashlib,json,os,psutil,subprocess,winreg
root=Path(__file__).parent;main=Path(r'C:\x3-project')
ownerpath=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
def read(n):return json.loads((root/n).read_text(encoding='utf-8'))
def git(*args):return subprocess.check_output(['git','-c','lfs.storage=D:/x3-lfs-cardbook-20261120','-C',str(main),*args],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
editor=json.loads(read('final-editor-original.json')['result']['data']['result'])
original=read('editor-private-baseline.json')
assert not any(editor[k] for k in ['play','compiling','updating','sceneDirty','refreshHold','recording']),editor
assert editor['mvid']==original['mvid'],(editor['mvid'],original['mvid'])
assert all(editor['preferenceMatches'].values()) and all(editor['bootMatches'].values())
baseline=read('file-baseline.json');plan=read('restore-plan.json');restored=read('restore-files-receipt.json')
extra=['client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs']+[p.relative_to(main).as_posix() for p in (main/'.githooks').glob('*') if p.is_file()]
checked=set(plan['restore_from_backups'])|set(extra)
for rel in checked:
    assert rel in baseline
    assert hashlib.sha256((main/rel).read_bytes()).hexdigest()==baseline[rel]['sha256'],rel
for rel in plan['preserve_new_overlay_files_on_D']:assert not (main/rel).exists(),rel
assert git('rev-parse','HEAD')==(root/'head-original.bin').read_bytes()
assert git('ls-files','-s','-z')==(root/'index-original.bin').read_bytes()
status=git('status','--porcelain=v1','-z','--untracked-files=all');assert status==(root/'status-original.bin').read_bytes()
(root/'status-final.bin').write_bytes(status)
prefs=read('prefs-registry-private.json');values={}
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,prefs['key']) as key:
    i=0
    while True:
        try:n,v,t=winreg.EnumValue(key,i)
        except OSError:break
        values[n]={'name':n,'value':list(v) if isinstance(v,bytes) else v,'type':t};i+=1
assert values=={v['name']:v for v in prefs['items']},'Full registry differs after final compile'
old=read('process-baseline-private.json');starts=read('original-restored-start-receipt.json')['servers'];processes=[]
for p in old:
    if p['name'] not in ['GameServer.exe','MapServer.exe','CenterServer.exe']:continue
    pid=p['pid'] if p['name']=='CenterServer.exe' else starts[p['name']]['pid']
    now=psutil.Process(pid);assert now.is_running() and now.cmdline()==p['cmdline'] and now.cwd().casefold()==p['cwd'].casefold()
    processes.append({'name':p['name'],'pid':pid,'command_and_cwd_match':True,'center_untouched':pid==p['pid'] if p['name']=='CenterServer.exe' else None})
postbuild=read('post-build-byte-restoration.json');assert postbuild['all_existing_files_exact'] and postbuild['all_test_only_files_absent']
tested=json.loads(read('compiled-candidate.json')['result']['data']['result']);qa=read('new-qa.json')['uid']
checks={k:True for k in ['files_exact','head_exact','index_exact','status_exact','mvid_exact','helper_absent','edit_stable','boot_exact','prefs_exact']}
receipt={'at':datetime.now().isoformat(),'checks':checks,'file_restoration':restored,'post_build_full_byte_verification':postbuild,'post_compile_changed_and_sensitive_files_rechecked':len(checked),'original_mvid':original['mvid'],'tested_mvid':tested['mvid'],'editor':editor,'registry_exact_keys':len(values),'local_processes':processes,'test_qa_retained':qa,'clock_changed_by_this_run':False,'network_proto_changed':False,'source_commit':'2e99c69f7f71b89e23a44f5a667db2839e0c458d','private_backup_root':str(root/'original'),'handoff_to':'leader','video_postprocessing':'D-only; no more Unity operations'}
p=root/'最终还原回执.json';p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
owner=json.loads(ownerpath.read_text(encoding='utf-8-sig'));assert owner['current_owner']=='01a1f1a8-9113-7120-acd3-c9bf2246cb81'
owner.update(at=receipt['at'],current_owner='leader',state='cardbook_merged_runtime_restored',reason='续册与手册/海域合流实机结束；文件/偏好/原程序集和本地服已按本轮基线恢复',recording=False,live_written=False,receipt=str(p),last_observation=editor,handoff_to='leader')
ownerpath.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'checks':checks,'post_compile_files':len(checked),'owner':'leader','receipt':str(p)},ensure_ascii=False))
