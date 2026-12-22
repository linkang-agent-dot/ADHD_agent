import argparse,hashlib,http.client,json,os,subprocess,sys,time
from datetime import datetime
from pathlib import Path
ROOT=Path('D:/SeaEntryRuntime_20261120_1412')
REPO=Path('C:/x3-project')
OWNER=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json')
SID='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'
FILES=['client/Assets/Scripts/UI/Player/UIPlayerInfo.cs','client/Assets/Scripts/UI/CardBook/UICardBookEntrance.cs','client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs','client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab']
def save(name,obj):(ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
def git(*a):return subprocess.check_output(['git','-C',str(REPO),*a],env=dict(os.environ,GIT_OPTIONAL_LOCKS='0'))
def call(code,name):
    conn=http.client.HTTPConnection('127.0.0.1',21891,timeout=60)
    payload={'type':'MCPForUnity.Editor.Tools.ExecuteCode','member':'HandleCommand','kind':'call','args':[{'action':'execute','code':code,'safety_checks':False}]}
    conn.request('POST','/invoke',json.dumps(payload).encode('utf-8'),{'Content-Type':'application/json','Connection':'close'});response=conn.getresponse();r=json.loads(response.read());conn.close();save(name+'.json',r)
    assert r.get('ok') and r.get('result',{}).get('success'),r
    value=r['result']['data'].get('result')
    assert not isinstance(value,str) or not value.startswith('ERROR'),value
    return value
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['claim','call','restorefiles','release']);ap.add_argument('--code');ap.add_argument('--name',default='call');a=ap.parse_args()
    if a.mode=='claim':
        ROOT.mkdir(parents=True,exist_ok=True);assert not (ROOT/'baseline.json').exists()
        owner=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert str(owner.get('current_owner')).startswith('leader'),owner.get('current_owner')
        (ROOT/'owner-before.json').write_bytes(OWNER.read_bytes())
        for n,args in [('status-before.bin',('status','--porcelain=v1','-z','--untracked-files=all')),('index-before.bin',('ls-files','-s','-z')),('head-before.txt',('rev-parse','HEAD'))]:(ROOT/n).write_bytes(git(*args))
        hashes={}
        for p in FILES:
            raw=(REPO/p).read_bytes();backup=ROOT/'original'/p;backup.parent.mkdir(parents=True,exist_ok=True);backup.write_bytes(raw);hashes[p]=hashlib.sha256(raw).hexdigest()
        log=Path(os.environ['LOCALAPPDATA'])/'Unity/Editor/Editor.log'
        save('baseline.json',{'at':datetime.now().isoformat(),'files':hashes,'log_path':str(log),'log_offset':log.stat().st_size,'branch':git('branch','--show-current').decode().strip()})
        owner.update(current_owner=SID,state='sea_entry_and_handbook_runtime',recording=False,live_written=False,backup=str(ROOT/'original'),evidence=str(ROOT),authority='leader linkang-25 13:59 handoff and explicit entry 2 C# + handbook prefab 17 + remove old3 overlay/recompile/record/restore authorization',at=datetime.now().isoformat());OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
        print(json.dumps({'claimed':SID,'backup':str(ROOT),'file_count':len(FILES),'head':git('rev-parse','HEAD').decode().strip()}))
    elif a.mode=='call':print(call(Path(a.code).read_text(encoding='utf-8'),a.name))
    elif a.mode=='restorefiles':
        assert git('rev-parse','HEAD')==(ROOT/'head-before.txt').read_bytes();assert git('ls-files','-s','-z')==(ROOT/'index-before.bin').read_bytes()
        overlay=json.loads((ROOT/'overlay.json').read_text(encoding='utf-8'))
        for p in FILES:assert hashlib.sha256((REPO/p).read_bytes()).hexdigest()==overlay['files'][p],p
        for p in FILES:(REPO/p).write_bytes((ROOT/'original'/p).read_bytes())
        status=git('status','--porcelain=v1','-z','--untracked-files=all');(ROOT/'status-restored.bin').write_bytes(status)
        receipt={'files_exact':all((REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes() for p in FILES),'status_exact':status==(ROOT/'status-before.bin').read_bytes(),'head_exact':True,'index_exact':True};save('restore-files.json',receipt);print(json.dumps(receipt));assert all(receipt.values())
    else:
        r=json.loads((ROOT/'restore-files.json').read_text(encoding='utf-8'));assert all(r.values())
        owner=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert owner['current_owner']==SID
        owner.update(current_owner='leader',state='sea_entry_handbook_restored_handed_to_leader',recording=False,live_written=False,at=datetime.now().isoformat(),receipt=str(ROOT/'restore-files.json'));OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8');print('released to leader')
