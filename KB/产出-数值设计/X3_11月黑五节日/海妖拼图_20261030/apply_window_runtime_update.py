"""以明确窗口交接和旧SHA为前置，应用仅卡111媒体/翻译的运行覆盖。

默认只读预检。不含Reward.bytes，不改共享TSV/代码，不操作Play/GM/录屏。
"""
import argparse, hashlib, json, shutil, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

CASE=Path(__file__).resolve().parent
MAIN=Path(r'C:\x3-project')
SID='01a186ac-44c8-7522-8575-072a35499d88'
BRIDGE=MAIN/'.agents/skills/DebugUtils/scripts/client.py'
ap=argparse.ArgumentParser()
ap.add_argument('--candidate',type=Path,required=True)
ap.add_argument('--handoff-evidence',type=Path)
ap.add_argument('--apply',action='store_true')
args=ap.parse_args()
sha=lambda data:hashlib.sha256(data).hexdigest()
report=json.loads((args.candidate/'preflight.json').read_text(encoding='utf-8'))
assert len(report['media'])==7 and len(report['locales'])==16
ops=[]
for item in report['media']:
    src=Path(item['source']);dst=MAIN/item['path']
    assert dst.resolve().is_relative_to((MAIN/'client/Assets/Res').resolve())
    assert sha(src.read_bytes())==item['after_sha256']
    assert sha(dst.read_bytes())==item['before_sha256'],f'共享资源已变化，请重建候选：{dst}'
    assert sha(Path(str(dst)+'.meta').read_bytes())==item['meta_sha256']
    ops.append((src,dst,item['before_sha256'],item['after_sha256']))
cfg=MAIN/'client/Assets/Res/Config/ProtoGen'
for item in report['locales']:
    src=args.candidate/item['relative'];dst=cfg/item['relative']
    assert src.suffix=='.bytes' and src.parent.name=='i18n'
    assert sha(src.read_bytes())==item['after_sha256']
    assert sha(dst.read_bytes())==item['before_sha256'],f'共享翻译已变化，请重建候选：{dst}'
    ops.append((src,dst,item['before_sha256'],item['after_sha256']))
md5file=cfg/'AllTableDataMd5.txt';oldmd5=md5file.read_bytes()
assert sha(oldmd5)==report['shared_md5_manifest_sha256'],'共享MD5清单已变化，请重建候选，禁止覆盖其他人的更新'
want={r['lang']+'.bytes':r['after_md5'] for r in report['locales']}
lines=oldmd5.decode('utf-8-sig').splitlines(keepends=True);hits=set()
for i,line in enumerate(lines):
    if ' : ' not in line:continue
    key,value=line.rstrip('\r\n').split(' : ',1)
    if key.strip() in want:
        assert key.strip() not in hits
        hits.add(key.strip());ending='\r\n' if line.endswith('\r\n') else '\n' if line.endswith('\n') else ''
        lines[i]=key+' : '+want[key.strip()]+ending
assert hits==set(want),f'16语MD5条目不完整：{set(want)-hits}'
newmd5=(b'\xef\xbb\xbf' if oldmd5.startswith(b'\xef\xbb\xbf') else b'')+''.join(lines).encode('utf-8')

if not args.apply:
    print(json.dumps({'status':'DRY_RUN_OK','media':7,'i18n_files':16,'md5_rows':16,'Reward_bytes_included':False,'shared_updated':False,'next':'Only apply after explicit shared-window handoff and Play stopped; before hashes are rechecked.'},ensure_ascii=False,indent=2))
    sys.exit(0)

assert args.handoff_evidence and args.handoff_evidence.is_file(),'需明确交接证据，不将排队/静默视为接管'
lease=json.loads(args.handoff_evidence.read_text(encoding='utf-8-sig'))
assert lease['owner_session']==SID and lease['authorization_text'].strip()
assert lease['granted_by'] in ['user','01a187ae-17f5-79c0-af96-d9ce0300a774','01a1862b-747f-7c50-8e7a-24bf9d0326cd']
assert datetime.fromisoformat(lease['valid_until'])>datetime.now(timezone.utc),'交接窗口已过期'

def invoke(typ,member):
    r=subprocess.run([sys.executable,'-X','utf8',str(BRIDGE),'--port','21891','invoke','--type',typ,'--member',member,'--kind','get'],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=20)
    assert r.returncode==0,r.stdout+r.stderr
    result=json.loads(r.stdout);assert result['ok'],result
    return result['result']

assert str(invoke('UnityEngine.Application','dataPath')).replace('\\','/').lower()=='c:/x3-project/client/assets'
assert invoke('UnityEditor.EditorApplication','isPlaying') is False,'先由窗口持有者正常退Play；本工具不抢停'
assert invoke('UnityEditor.EditorApplication','isCompiling') is False
backup=args.candidate/('before_apply_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
assert not backup.exists()
needed=sum(dst.stat().st_size for _,dst,_,_ in ops)+len(oldmd5)
assert shutil.disk_usage(args.candidate).free>needed+100*1024*1024,'备份空间不足'
# Revalidate the entire batch before the first write, then back up all current content.
for src,dst,before,after in ops:assert sha(dst.read_bytes())==before and sha(src.read_bytes())==after
assert md5file.read_bytes()==oldmd5
for src,dst,before,after in ops:
    bak=backup/dst.relative_to(MAIN);bak.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(dst,bak)
bak=backup/md5file.relative_to(MAIN);bak.parent.mkdir(parents=True,exist_ok=True);bak.write_bytes(oldmd5)
for src,dst,before,after in ops:shutil.copyfile(src,dst)
md5file.write_bytes(newmd5)
for src,dst,before,after in ops:assert sha(dst.read_bytes())==after
result={'status':'APPLIED_FILES_ONLY','backup':str(backup),'media':7,'i18n_files':16,'md5_rows':16,'handoff_evidence':str(args.handoff_evidence),'Reward_bytes_included':False,'shared_runtime_restarted':False,'in_game_verified':False,'recording_started':False,'next':'Window owner refresh/import/reenter Play, inject existing8DK runtime recipe, then verify card111 through real UI.'}
(args.candidate/'apply_result.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False,indent=2))
