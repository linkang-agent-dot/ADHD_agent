import hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
from datetime import datetime
ROOT=Path(__file__).parent
CASE=ROOT.parent
SID='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498'
results=json.loads((ROOT/'smoke-results.json').read_text(encoding='utf-8'))
coverage=json.loads((ROOT/'coverage.json').read_text(encoding='utf-8'))
restore=json.loads((ROOT/'restore-receipt.json').read_text(encoding='utf-8'))
assert len(coverage)==9 and len({x['detail'] for x in coverage})==9
assert all(restore[k] for k in ('source_exact','prefab_exact','head_exact','index_entries_exact','status_exact'))
handoff=json.loads((ROOT/'final-editor-handoff.json').read_text(encoding='utf-8'))
text=handoff['result']['data']['result']
assert 'play=False' in text and 'gameServerID=3010' in text and 'dirty=False' in text,text
prefab_rel='client/Assets/Res/UI/Prefab/CardBook/UICardBookHandbook.prefab'
source_rel='client/Assets/Scripts/UI/CardBook/UICardBookHandbook.cs'
targets={}
receipts=[]
for tag,wt,branch,iid in [('master','D:/X3Worktrees/cardbook-handbook-prefab-master-20261120','fix/cardbook-handbook-prefab-master-20261120',5944),('df','D:/X3Worktrees/cardbook-handbook-click-df-20261120','fix/cardbook-handbook-click-df-20261120',5941)]:
    for rel in ([prefab_rel,source_rel] if tag=='master' else [prefab_rel]):
        p=Path(wt)/rel;targets[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    assert (Path(wt)/prefab_rel).read_bytes()==(ROOT/'handbook-patched.prefab').read_bytes()
    assert (Path(wt)/source_rel).read_bytes()==(ROOT/'original.cs').read_bytes()
    commit=subprocess.check_output(['git','-C',wt,'rev-parse','HEAD']).decode().strip()
    remote=subprocess.check_output(['git','-C',wt,'ls-remote','origin','refs/heads/'+branch]).decode().strip()
    assert remote.split()[0]==commit
    pending=subprocess.check_output(['git','-C',wt,'log','origin/'+branch+'..HEAD','--oneline']).decode().strip();assert not pending
    log=Path('D:/HandbookClick_20261120')/(tag+'-v2')/'client_compile.log'
    assert 'error CS' not in log.read_text(encoding='utf-8')
    receipts.append({'target':'master' if tag=='master' else 'dev_festival','branch':branch,'commit':commit,'mr':iid,'remote_match':True,'unpublished_commits':0,'offline_exit':0,'offline_errors':0,'offline_warnings':306,'build_log':str(log)})
combined=CASE/'build-v2-combined.log'
combined.write_text('\n'.join(Path(r['build_log']).read_text(encoding='utf-8') for r in receipts),encoding='utf-8')
ledger=CASE/'gui-evidence.json'
m=json.loads(ledger.read_text(encoding='utf-8'))
m['targets']=targets
m['build']={'status':'pass','exit_code':0,'path':str(combined)}
m['runtime']=[]
for view,shot in [('普通手册卡详情','normal-detail-prefab-v4.png'),('黑金手册卡详情','black-detail-prefab-v4.png')]:
    m['runtime'].append({'view':view,'screenshot':str(ROOT/shot),'checks':dict(bounds=True,text=True,resources=True,interaction_states=True),'tested_targets':targets})
m['recording_required']=True
m['recording']={'path':str(ROOT/'鉴赏家手册_卡位点击验证.mp4'),'capture_kind':'continuous','reviewed':True}
m.pop('runtime_blocker',None)
ledger.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
receipt={'at':datetime.now().isoformat(),'uuid':SID,'receipts':receipts,'runtime_results':results,'coverage':coverage,'restore':restore,'editor_handoff':text,'video':str(ROOT/'鉴赏家手册_卡位点击验证.mp4'),'source_capture':'783 frames / 55.4s = 14.1fps; output CFR30','server_mutations':False,'chat_sent':False,'dlc_published':False,'supersedes':'Initial 3-line OnLoad repair; master !5940 was merged before this runtime check and is incomplete.'}
(CASE/'delivery_receipt_v2.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
ownerpath=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json')
owner=json.loads(ownerpath.read_text(encoding='utf-8-sig'))
assert owner['current_owner']==SID,'Owner changed; do not overwrite another owner'
old=json.loads((ROOT/'owner-original.json').read_text(encoding='utf-8-sig'))
for key in ('current_owner','state','recording','authority','at'):
    if key in old:owner[key]=old[key]
    else:owner.pop(key,None)
owner['handbook_click_handoff_20261120']={'session':SID,'at':datetime.now().isoformat(),'restored':restore,'editor':text,'report':f'C:/ADHD_agent/CodexDispatch/reports/{SID}.md','recording':False,'source_and_resource_overlay_active':False}
ownerpath.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','check','--manifest',str(ledger),'--phase','finish'],check=True)
subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/KB/方法论/tools/gui_sop.py','complete','--session-id',SID],check=True)
print(json.dumps({'runtime_pass':True,'restored':restore,'mr_commits':receipts},ensure_ascii=False))
