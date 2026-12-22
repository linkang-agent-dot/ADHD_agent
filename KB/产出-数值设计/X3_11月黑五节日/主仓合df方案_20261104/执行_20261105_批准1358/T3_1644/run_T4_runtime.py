"""Continue the approved main upgrade after source export has completed."""
import datetime,json,subprocess
from pathlib import Path

S=Path(__file__).parent
R=Path(r'C:\x3-project')
profile=S/'runtime_profile.json'
p=json.loads(profile.read_text(encoding='utf-8'))
source=json.loads((S/'T3_source_applied.json').read_text(encoding='utf-8'))
head=subprocess.check_output(['git','-C',str(R),'rev-parse','HEAD']).decode().strip()
assert head==source['head']
def run(argv,label):
    assert json.loads(Path(p['owner_file']).read_text(encoding='utf-8-sig'))['current_owner']=='01a1a18e'
    start=datetime.datetime.now().astimezone().isoformat()
    with (S/(label+'.log')).open('xb') as f:
        result=subprocess.run(argv,cwd=R,stdout=f,stderr=subprocess.STDOUT)
    receipt={'argv':argv,'started':start,'ended':datetime.datetime.now().astimezone().isoformat(),'exit':result.returncode,'head':head}
    (S/(label+'.receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(label,result.returncode,flush=True)
    assert result.returncode==0,label

targets=[R/'client/Assets/Res/Config/ProtoGen']+[R/'server'/name/'bin/Debug/net8.0/Assets/Res/Config/ProtoGen' for name in ['GameServer','MapServer','CenterServer']]
argv=['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\x3_protogen_feed_check.py','--export',str(R),'--feed','--backup-dir',str(S/'T3_feed_preimages')]
for t in targets:argv+=['--target',str(t)]
run(argv,'T3_four_copies')
for phase in ['build','start','verify']:
    run(['python','-X','utf8',r'C:\ADHD_agent\KB\方法论\tools\x3_main_maintenance_runtime.py','--profile',str(profile),'--phase',phase],'T4_'+phase)
print('RUNTIME_LOGIN_VERIFIED',head,flush=True)
