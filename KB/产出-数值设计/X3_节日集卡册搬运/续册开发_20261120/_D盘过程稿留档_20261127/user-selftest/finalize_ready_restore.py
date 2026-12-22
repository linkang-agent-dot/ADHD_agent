from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,psutil,winreg
from prestige_runtime_20261120 import ROOT,MAIN,OWNER,SESSION,git
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8'))
editor=json.loads(read('final-editor-original.json')['result']['data']['result']);original=read('editor-private-baseline.json')
assert not any(editor[k] for k in ['play','compiling','updating','sceneDirty','refreshHold','recording'])
assert editor['mvid']==original['mvid']
assert all(editor['preferenceMatches'].values()) and all(editor['bootMatches'].values())
baseline=read('file-baseline.json')
def verify(entry):
    rel,item=entry;p=MAIN/rel
    if item['exists']:assert p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],rel
    else:assert not p.exists(),rel
with ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(verify,baseline.items()))
for name,args in [('head',('rev-parse','HEAD')),('index',('ls-files','-s','-z')),('status',('status','--porcelain=v1','-z','--untracked-files=all'))]:assert git(*args)==(ROOT/(name+'-original.bin')).read_bytes(),name
prefs=read('prefs-registry-private.json');values={}
with winreg.OpenKey(winreg.HKEY_CURRENT_USER,prefs['key']) as key:
    i=0
    while True:
        try:n,v,t=winreg.EnumValue(key,i)
        except OSError:break
        values[n]={'name':n,'value':list(v) if isinstance(v,bytes) else v,'type':t};i+=1
assert values=={v['name']:v for v in prefs['items']}
starts=read('original-restored-start-receipt.json')['servers'];processes=[]
for old in read('process-baseline-private.json'):
    if old['name'] not in ['GameServer.exe','MapServer.exe','CenterServer.exe']:continue
    pid=old['pid'] if old['name']=='CenterServer.exe' else starts[old['name']]['pid'];p=psutil.Process(pid)
    assert p.is_running() and p.cmdline()==old['cmdline'] and p.cwd().casefold()==old['cwd'].casefold()
    processes.append({'name':old['name'],'pid':pid,'command_and_cwd_exact':True,'center_untouched':pid==old['pid'] if old['name']=='CenterServer.exe' else None})
checks={k:True for k in ['files_exact','head_exact','index_exact','status_exact','mvid_exact','helper_absent','edit_stable','boot_exact','prefs_exact']}
receipt={'at':datetime.now().isoformat(),'checks':checks,'baseline_files_checked':len(baseline),'registry_exact_keys':len(values),'editor':editor,'original_mvid':original['mvid'],'local_processes':processes,'test_qa_retained':read('new-qa.json')['uid'],'source_commit':'2e99c69f7f71b89e23a44f5a667db2839e0c458d','restoration_method':'Restore backed-up original DLL bytes and restart original Game/Map commands; no redundant original-code build','handoff_to':'leader'}
p=ROOT/'最终还原回执.json';p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
owner=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert owner['current_owner']==SESSION
owner.update(at=receipt['at'],current_owner='leader',state='cardbook_ready_runtime_restored',reason='续册Ready前补验结束，主仓/本地服/偏好逐字节归还本轮基线',recording=False,live_written=False,receipt=str(p),last_observation=editor,handoff_to='leader')
OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'checks':checks,'receipt':str(p),'owner':'leader'},ensure_ascii=False))
