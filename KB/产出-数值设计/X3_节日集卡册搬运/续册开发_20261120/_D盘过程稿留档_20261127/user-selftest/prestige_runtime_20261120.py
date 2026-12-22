"""Controlled shared-Editor session. No mouse/keyboard or production operations."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import urllib.error
import time

ROOT = Path(r'D:\X3PrestigeMerge_Handbook_20261120\user-selftest')
ROOT.mkdir(exist_ok=True)
MAIN = Path(r'C:\x3-project')
WT = Path(r'D:\X3Worktrees\cardbook-prestige-20261120')
OWNER = Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json')
SESSION = '01a1f1a8-9113-7120-acd3-c9bf2246cb81'
def git(*args):
    return subprocess.check_output(['git', '-c', 'lfs.storage=D:/x3-lfs-cardbook-20261120', '-C', str(MAIN), *args], env=dict(os.environ, GIT_OPTIONAL_LOCKS='0'))
def call(code, name):
    payload = {'type':'MCPForUnity.Editor.Tools.ExecuteCode', 'member':'HandleCommand', 'kind':'call',
               'args':[{'action':'execute','code':code,'safety_checks':False}]}
    req = urllib.request.Request('http://127.0.0.1:21891/invoke', data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'})
    deadline=time.time()+75
    while True:
        try:
            with urllib.request.urlopen(req, timeout=60) as response: result=json.load(response)
            break
        except urllib.error.URLError as ex:
            # Only a refused connection proves no command was sent. Never replay a timed-out mutation.
            if not isinstance(ex.reason,ConnectionRefusedError) or time.time()>=deadline:raise
            time.sleep(4)
    (ROOT/(name+'.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(result,ensure_ascii=False))
    return result
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('mode',choices=['probe','exec','claim','backup']); ap.add_argument('--code-file'); ap.add_argument('--name',default='exec'); a=ap.parse_args()
    if a.mode=='probe':
        call('return "project="+UnityEngine.Application.dataPath+" play="+UnityEditor.EditorApplication.isPlaying+" compiling="+UnityEditor.EditorApplication.isCompiling+" updating="+UnityEditor.EditorApplication.isUpdating+" scene="+UnityEngine.SceneManagement.SceneManager.GetActiveScene().path+" dirty="+UnityEngine.SceneManagement.SceneManager.GetActiveScene().isDirty;',a.name)
    elif a.mode=='exec':
        assert json.loads(OWNER.read_text(encoding='utf-8-sig'))['current_owner']==SESSION,'Shared Editor not owned by this session'
        code=Path(a.code_file).read_text(encoding='utf-8')
        if '32819' in code:
            qa=json.loads((ROOT/'new-qa.json').read_text(encoding='utf-8'))['uid']
            assert qa>0 and qa!=32819
            code=code.replace('32819',str(qa))
        call(code,a.name)
    elif a.mode=='claim':
        previous=json.loads(OWNER.read_text(encoding='utf-8-sig'))
        assert previous['current_owner']=='leader',previous['current_owner']
        receipt=json.loads(Path(previous['receipt']).read_text(encoding='utf-8-sig'))
        assert receipt['checks'] and all(v is True for v in receipt['checks'].values()),receipt['checks']
        assert not (ROOT/'owner-original.json').exists(), 'Existing session backup: do not overwrite'
        (ROOT/'owner-original.json').write_bytes(OWNER.read_bytes())
        for name,args in [('head',('rev-parse','HEAD')),('status',('status','--porcelain=v1','-z','--untracked-files=all')),('index',('ls-files','-s','-z'))]:
            (ROOT/(name+'-original.bin')).write_bytes(git(*args))
        assert OWNER.read_bytes()==(ROOT/'owner-original.json').read_bytes(),'Owner changed while saving main baseline'
        owner=json.loads(OWNER.read_text(encoding='utf-8-sig'))
        owner.update(current_owner=SESSION,state='cardbook_prestige_runtime_verification',reason='集卡册续册实机验证',authority='leader11-20 17:32用户自测：重新叠17:04快照，Edit编译完成后交用户；用户说可以还原前禁止还原',at=datetime.now().isoformat(),recording=False)
        OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
        print('Owner claimed; main HEAD/index/status baseline saved. No main source written.')
    elif a.mode=='backup':
        assert json.loads(OWNER.read_text(encoding='utf-8'))['current_owner']==SESSION
        assert not (ROOT/'file-baseline.json').exists()
        changed=subprocess.check_output(['git','-C',str(WT),'diff','--name-only','a176f65a7e757c2acc59253c0553190a7f8fa181','HEAD']).decode().splitlines()
        allowed=set(json.loads((ROOT.parent/'df/stage-receipt.json').read_text(encoding='utf-8'))['net_feature_files']) | {'client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/CardGroupItem.cs','client/Assets/Scripts/UI/CardBook/UICardBook.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'}
        paths={p for p in changed if p in allowed and (p.startswith('client/') or p.startswith('server/GameServer.Hotfix/'))}
        # Builds can overwrite all runtime binaries and copy resources. Back them up, excluding logs and temp caches.
        for rel in ['server/GameServer/bin/Debug/net8.0','server/MapServer/bin/Debug/net8.0','server/Resource/Hotfix/Debug']:
            directory=MAIN/rel
            assert directory.exists(),rel
            for path in directory.rglob('*'):
                if path.is_file() and not any(part.lower() in ['logs','crashreports'] for part in path.relative_to(directory).parts):
                    paths.add(path.relative_to(MAIN).as_posix())
        # Manifest and fixture-only Reward bytes, plus local preference files written through Editor separately.
        for rel in ['client/Assets/Res/Config/ProtoGen/Reward.bytes','client/Assets/Res/Config/ProtoGen/CardGallaryGroup.bytes']:
            paths.add(rel)
        manifest={}
        for rel in sorted(paths):
            path=MAIN/rel
            item={'exists':path.exists()}
            if path.exists():
                item.update(sha256=sha(path),size=path.stat().st_size)
                dest=ROOT/'original'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
            manifest[rel]=item
        (ROOT/'file-baseline.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'backed_up':len(manifest),'bytes':sum(x.get('size',0) for x in manifest.values())}))
