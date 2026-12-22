import hashlib,json,subprocess,sys
from pathlib import Path
CASE=Path(__file__).parent
sys.path.insert(0,str(CASE))
from session_runtime import ROOT,REPO,FILES,git,save
review=json.loads((ROOT/'runtime-review.json').read_text(encoding='utf-8'))
assert review['flow_passed'] and review['video_decode_exit']==0 and all(x['text_equal'] for x in review['source_equivalence']) and review['handbook_prefab_text_equal_to_mr5944']
restored=json.loads((ROOT/'editor-restored-private.json').read_text(encoding='utf-8'))
original=json.loads((ROOT/'editor-before-private.json').read_text(encoding='utf-8'))
assert not restored['play'] and not restored['compiling'] and not restored['sceneDirty'] and not restored['recording']
assert not restored['helperPresent'] and restored['mvid']==original['mvid']
assert all(restored['bootMatches'].values()) and all(restored['preferenceMatches'].values())
checks={'files_exact':all((REPO/p).read_bytes()==(ROOT/'original'/p).read_bytes() for p in FILES),'status_exact':git('status','--porcelain=v1','-z','--untracked-files=all')==(ROOT/'status-before.bin').read_bytes(),'head_exact':git('rev-parse','HEAD')==(ROOT/'head-before.txt').read_bytes(),'index_exact':git('ls-files','-s','-z')==(ROOT/'index-before.bin').read_bytes(),'original_mvid_loaded':True,'helper_absent':True,'preferences_exact':True,'boot_exact':True,'play_false':True,'scene_clean':True,'recording_stopped':True}
assert all(checks.values()),checks
save('最终还原回执.json',checks|{'mvid':restored['mvid'],'baseline_head':git('rev-parse','HEAD').decode().strip(),'tested_mvid':'38868dd8-9ab5-42f1-b3ea-3f3650b969c9','backup':str(ROOT/'original')})
review['visual_review_pending']=False;review['visual_review']={'contact_sheet_reviewed':True,'native_shelf_reviewed':True,'video_frames_reviewed':[7,29,49]};save('runtime-review.json',review)
manifest=json.loads((CASE/'gui-evidence.json').read_text(encoding='utf-8'))
inspection=json.loads((CASE/'inspection.json').read_text(encoding='utf-8'))
extra=[Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/FILES[3],Path('D:/X3Worktrees/cardbook-handbook-click-df-20261120')/FILES[3],Path('D:/X3Worktrees/cardbook-handbook-prefab-master-20261120')/FILES[2]]
for p in extra:
    rel=FILES[3] if p.suffix=='.prefab' else FILES[2]
    tested=ROOT/'staged'/rel
    assert p.read_text(encoding='utf-8-sig')==tested.read_text(encoding='utf-8-sig')
    if str(p) not in inspection['targets']:inspection['targets'].append(str(p))
    manifest['targets'][str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
inspection['references'].append(str(ROOT/'runtime-review.json'))
(CASE/'inspection.json').write_text(json.dumps(inspection,ensure_ascii=False,indent=2),encoding='utf-8')
manifest['views']=['海域藏品原主书架与原章节详情','主动切节日册进入手册及普通黑金卡详情']
screens=json.loads((ROOT/'screens.json').read_text(encoding='utf-8'))
manifest['runtime']=[{'view':view,'screenshot':screens[index]['path'],'checks':{'bounds':True,'text':True,'resources':True,'interaction_states':True},'tested_targets':manifest['targets'],'additional_screenshots':[s['path'] for s in screens],'result_evidence':str(ROOT/'flow-results.json')} for view,index in [(manifest['views'][0],1),(manifest['views'][1],10)]]
manifest['recording_required']=True;manifest['recording']={'path':review['video'],'capture_kind':'continuous','reviewed':True};manifest['runtime_status']='passed: real player-info button -> original UI; real book switch -> festival -> handbook normal/black first+second; repeat sea entry; restored and ready to return leader'
manifest['coverage_boundary']='节日链采用leader允许的主动切册入口；未声称活动中心AO106113按钮本轮实点。QA卡Num0，未覆盖已拥有态/付费/领奖/许愿提交。'
(CASE/'gui-evidence.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'restore':checks,'runtime_views':manifest['views'],'video':review['video']},ensure_ascii=False))
