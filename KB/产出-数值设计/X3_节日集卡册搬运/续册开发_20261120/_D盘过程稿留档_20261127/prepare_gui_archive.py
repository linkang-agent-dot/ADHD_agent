"""Freeze the exact tested overlay as GUI evidence before shared main is restored."""
from pathlib import Path
import json,hashlib
root=Path(__file__).parent;run=root/'runtime';p=root/'gui-evidence.json'
m=json.loads(p.read_text(encoding='utf-8'));ins=json.loads((root/'inspection.json').read_text(encoding='utf-8'))
targets={}
for name,value in m['targets'].items():
    path=Path(name)
    if name.startswith('C:\\x3-project\\') or name.startswith('C:/x3-project/'):
        path=run/'overlay'/path.relative_to(Path(r'C:\x3-project'))
        assert path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==value,name
    targets[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
ins['targets']=list(targets)
ins['source_archive_reason']='Shared main is restored after verification. These immutable overlay copies are byte-identical to the main sources actually compiled and tested, proven by overlay-applied.json and tested-source-fingerprints.json. Do not replace them with restored main source fingerprints.'
ins['references'] += [str(run/'tested-source-fingerprints.json'),str(run/'original-page3-r2-binding-state.json'),str(run/'handbook-r2-all-bindings.json')]
(root/'inspection.json').write_text(json.dumps(ins,ensure_ascii=False,indent=2),encoding='utf-8')
m['targets']=targets;m['views']=['原书架呈现与续轮页奖','手册首卡与续轮页奖']
notes={m['views'][0]:'New QA32840, actual native chapter click and two native next-page clicks. KeepOriginalUI=true, Album_bg_Normal02 unchanged, presentation1081001; R1 GID826155, R2 GID826182/826184; page3 couponx1 + winex2 visible. Native return succeeded.',m['views'][1]:'Nine actual listeners bound. First slot pointerDown/up/click opened UIFirstGetCard with retainedx4. Native footer icon opened actual UIBubbleTip Data.rewardID826182; visible tooltip matches. First54/BP0 retained.'}
files={m['views'][0]:'original-page3-r2.png',m['views'][1]:'handbook-r2-preview.png'}
m['runtime']=[{'view':v,'screenshot':str(run/files[v]),'checks':dict(bounds=True,text=True,resources=True,interaction_states=True),'tested_targets':targets,'notes':notes[v]} for v in m['views']]
m['build']={'status':'pass','path':str(root/'df/client-build.log'),'exit_code':0,'actual_editor_compile':str(run/'compiled-candidate.json')}
m['runtime_source_mapping']=str(run/'tested-source-fingerprints.json')
m['verification_limits']=['This fresh clip covers the integration surfaces and R1→R2 only. R3, replay, reconnect, disabled-switch full flow were not repeated; prior video and current30/30 tests are separate evidence.','Old DLC binary, purchased BP and natural expiry still not fresh runtime verified.','Independent quarantine intro was closed before recording; this clip does not validate tutorial completion.']
m.pop('runtime_pending_reason',None)
p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Reviewed live screenshots and exact tested source copies archived; recording review still pending')
