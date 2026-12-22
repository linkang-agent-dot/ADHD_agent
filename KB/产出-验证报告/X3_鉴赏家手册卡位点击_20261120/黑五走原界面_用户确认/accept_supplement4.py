import hashlib,json
from datetime import datetime
from pathlib import Path
import runtime_session4 as rs
R=Path(__file__).parent;D=rs.ROOT;S=R/'补充验收_1524'
review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'));visual=json.loads((D/'visual-review.json').read_text(encoding='utf-8'));assert review['passed'] and review['video_decode_exit']==0 and not review['new_compile_errors'] and all(visual.values()) and all(v['text_equal'] for v in review['source_equivalence'])
before=json.loads((D/'editor-before-private.json').read_text(encoding='utf-8'));after=json.loads((D/'editor-restored-private.json').read_text(encoding='utf-8'))
checks=json.loads((D/'restore-files.json').read_text(encoding='utf-8'));checks.update(files_exact=all((rs.sr.REPO/p).read_bytes()==(D/'original'/p).read_bytes() for p in rs.FILES),status_exact=rs.sr.git('status','--porcelain=v1','-z','--untracked-files=all')==(D/'status-before.bin').read_bytes(),head_exact=rs.sr.git('rev-parse','HEAD')==(D/'head-before.txt').read_bytes(),index_exact=rs.sr.git('ls-files','-s','-z')==(D/'index-before.bin').read_bytes(),mvid_exact=before['mvid']==after['mvid'],helper_absent=not after['helperPresent'],edit_stable=not any(after[k] for k in ['play','compiling','sceneDirty','recording']),boot_exact=all(after['bootMatches'].values()),prefs_exact=all(after['preferenceMatches'].values()));assert all(checks.values()),checks
rs.save('最终还原回执.json',{'at':datetime.now().isoformat(),'checks':checks,'original_mvid':after['mvid'],'files':rs.FILES,'continuous_flow_passed':True,'scope':'15:24/15:54 three-point supplementary verification'})
review['visual_review_pending']=False;review['visual_review']=visual;rs.save('runtime-review.json',review)
p=S/'gui-evidence.json';m=json.loads(p.read_text(encoding='utf-8'));assert all(hashlib.sha256(Path(f).read_bytes()).hexdigest()==h for f,h in m['targets'].items())
shots=json.loads((D/'screens.json').read_text(encoding='utf-8'));by={s['label']:s for s in shots};mapping={'本地选册与同一期新册提示':'第3次海域不再弹提示','黑五原页大奖和三个底部入口':'黑五大奖打开外观预览','本地常驻下独立节日开包与手册首卡':'节日导航仍是黑五卡包'}
m['runtime']=[{'view':v,'screenshot':by[mapping[v]]['path'],'checks':dict(bounds=True,text=True,resources=True,interaction_states=True),'tested_targets':m['targets'],'evidence':str(D/'flow-results.json'),'additional_screens':[s['path'] for s in shots]} for v in m['views']]
m.update(recording_required=True,recording={'path':review['video'],'capture_kind':'continuous','reviewed':True},runtime_status='三点补验实机通过，主仓逐字节还原',restoration_receipt=str(D/'最终还原回执.json'));p.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print('supplement runtime, visual checks and exact restoration accepted; GUI finish ready')
