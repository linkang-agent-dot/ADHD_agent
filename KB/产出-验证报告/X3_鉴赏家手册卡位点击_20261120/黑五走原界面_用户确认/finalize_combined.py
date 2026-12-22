import hashlib,json,sys
from datetime import datetime
from pathlib import Path
import runtime_session3 as rs
R=Path(__file__).parent;D=rs.ROOT
review=json.loads((D/'runtime-review.json').read_text(encoding='utf-8'));assert review['passed'] and review['video_decode_exit']==0 and not review['new_compile_errors'] and all(x['text_equal'] for x in review['source_equivalence'])
visual=json.loads((D/'visual-review.json').read_text(encoding='utf-8'));assert all(visual.values()),visual
before=json.loads((D/'editor-before-private.json').read_text(encoding='utf-8'));after=json.loads((D/'editor-restored-private.json').read_text(encoding='utf-8'))
checks=json.loads((D/'restore-files.json').read_text(encoding='utf-8'));checks.update(files_exact=all((rs.sr.REPO/p).read_bytes()==(D/'original'/p).read_bytes() for p in rs.FILES),status_exact=rs.sr.git('status','--porcelain=v1','-z','--untracked-files=all')==(D/'status-before.bin').read_bytes(),head_exact=rs.sr.git('rev-parse','HEAD')==(D/'head-before.txt').read_bytes(),index_exact=rs.sr.git('ls-files','-s','-z')==(D/'index-before.bin').read_bytes(),mvid_exact=before['mvid']==after['mvid'],helper_absent=not after['helperPresent'],edit_stable=not any(after[k] for k in ['play','compiling','sceneDirty','recording']),boot_exact=all(after['bootMatches'].values()),prefs_exact=all(after['preferenceMatches'].values()));assert all(checks.values()),checks
rs.save('最终还原回执.json',{'at':datetime.now().isoformat(),'checks':checks,'original_mvid':after['mvid'],'files':rs.FILES,'continuous_flow_passed':True})
review['visual_review_pending']=False;review['visual_review']=visual;rs.save('runtime-review.json',review)
mfile=R/'gui-evidence.json';m=json.loads(mfile.read_text(encoding='utf-8'));assert all(hashlib.sha256(Path(p).read_bytes()).hexdigest()==sha for p,sha in m['targets'].items())
shots=json.loads((D/'screens.json').read_text(encoding='utf-8'));shotmap={s['label']:s for s in shots};mapping={'原册默认入口与普通章节':'普通册_原章节详情','原页选黑五与六章原详情':'海域内选黑五_原主书架','切回普通册与再次海域入口':'再进海域藏品_仍原主书架','独立节日入口与手册首卡':'手册黑金页_第1张卡'}
m['runtime']=[{'view':v,'screenshot':shotmap[mapping[v]]['path'],'checks':dict(bounds=True,text=True,resources=True,interaction_states=True),'tested_targets':m['targets'],'evidence':str(D/'flow-results.json'),'additional_screens':[s['path'] for s in shots]} for v in m['views']]
m['recording']={'path':review['video'],'capture_kind':'continuous','reviewed':True};m['runtime_status']='组合最终态连续实机通过，主仓已还原';m['restoration_receipt']=str(D/'最终还原回执.json');mfile.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('fresh combined runtime, visual review, source hashes and exact restoration verified; GUI ledger ready for finish')
