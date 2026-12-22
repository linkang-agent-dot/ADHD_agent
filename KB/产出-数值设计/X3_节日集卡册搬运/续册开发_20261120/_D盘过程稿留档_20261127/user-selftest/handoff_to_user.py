from datetime import datetime
from pathlib import Path
import csv,hashlib,json,psutil,sys
from prestige_runtime_20261120 import ROOT,MAIN,OWNER,SESSION,WT
def read(n):return json.loads((ROOT/n).read_text(encoding='utf-8'))
editor=json.loads(read('user-edit-ready.json')['result']['data']['result'])
assert not any(editor[k] for k in ['play','compiling','updating','sceneDirty','refreshHold'])
assert editor['server']==3080 and editor['loginInvoked'] is False
old=Path(r'D:\X3PrestigeCarryoverRuntime_20261120');expected=json.loads(json.loads((old/'compiled-feature-live.json').read_text(encoding='utf-8'))['result']['data']['result'])['mvid']
assert editor['mvid']==expected,(editor['mvid'],expected)
overlay=read('overlay-applied.json');assert len(overlay)==23
for rel,item in overlay.items():assert hashlib.sha256((MAIN/rel).read_bytes()).hexdigest()==item['sha256'],rel
build=read('test-build-receipt.json');assert all(v['exit_code']==0 for v in build.values()) and len(build)==2
feed=read('fixture-feed-receipt.json');assert len(feed['targets'])==4
for target in feed['targets']:
    for name,digest in target['hashes'].items():assert hashlib.md5((Path(target['target'])/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(old/'fixture-export/python_pb'));import CardGallaryBook_pb2
values=[]
for target in feed['targets']:
    b=CardGallaryBook_pb2.CCardGallaryBook();b.ParseFromString((Path(target['target'])/'CardGallaryBook.bytes').read_bytes());cfg=b.Configs[1081002]
    assert cfg.PrestigeOpen==1 and cfg.PrestigeMaxRounds==3 and list(cfg.PrestigeBookRewards)==[826188,826188]
    values.append({'surface':target['target'],'open':1,'max_rounds':3})
with (WT/'gdconfig/tsv/CardGallaryBook__CardGallaryBook.tsv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.reader(f,delimiter='\t'))
headers=next(r for r in rows[:6] if 'PrestigeOpen' in r);idx=headers.index('PrestigeOpen');data=[r for r in rows[6:] if r and r[0].strip().isdigit()]
assert data and all(len(r)>idx and r[idx].strip()=='0' for r in data),'Formal flag changed'
processes=[];starts=read('test-start-receipt.json')['servers']
for oldprocess in read('process-baseline-private.json'):
    if oldprocess['name'] not in ['GameServer.exe','MapServer.exe','CenterServer.exe']:continue
    pid=oldprocess['pid'] if oldprocess['name']=='CenterServer.exe' else starts[oldprocess['name']]['pid'];p=psutil.Process(pid)
    assert p.is_running() and p.cmdline()==oldprocess['cmdline'] and p.cwd().casefold()==oldprocess['cwd'].casefold()
    processes.append({'name':oldprocess['name'],'pid':pid,'command_and_cwd_match':True})
owner=json.loads(OWNER.read_text(encoding='utf-8-sig'));assert owner['current_owner']==SESSION
receipt={'at':datetime.now().isoformat(),'ready':True,'source':'17:04 carryover eeda3e7b23-file snapshot','source_files_exact':23,'editor':editor,'local_config':values,'formal_flags_all_zero':True,'builds':build,'processes':processes,'agent_entered_play':False,'agent_logged_in':False,'test_instructions':str(ROOT/'用户测试说明.md'),'backup_for_later_restore':str(ROOT/'original'),'restore_only_after_user_says':'可以还原'}
(ROOT/'用户接管回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
owner.update(at=receipt['at'],current_owner='用户(linkang) 自测·续册',state='cardbook_user_selftest_ready',reason='17:32用户要求自己实机测试，不还原；23文件和私有开关1已恢复，Edit稳定/本地服已起，未Play未登录',recording=False,live_written=True,handoff_to='用户(linkang) 自测·续册',handoff_receipt=str(ROOT/'用户接管回执.json'),evidence=str(ROOT),backup=str(ROOT/'original'),restore_requires='用户明确说可以还原',last_observation=editor)
OWNER.write_text(json.dumps(owner,ensure_ascii=False,indent=2),encoding='utf-8')
report=Path(r'C:\ADHD_agent\CodexDispatch\reports\01a1f1a8-9113-7120-acd3-c9bf2246cb81.md');assert report.is_file()
instructions=(ROOT/'用户测试说明.md').read_text(encoding='utf-8');assert len(instructions.splitlines())<=10
with report.open('a',encoding='utf-8') as f:f.write('\n### 用户自测说明（17:32最新口径，环境保留）\n'+instructions+'\n')
print('环境已就绪；owner=用户(linkang) 自测·续册；Edit稳定，Game/Map已起，未Play/未登录；仅等用户自测和明确还原指令')
