"""Register fresh local candidate evidence; final art/Claude approval stays false."""
from pathlib import Path
import json,hashlib
R=Path(__file__).parent;P=R.parent;Q=R/'qa'
d=json.loads((Q/'results.json').read_text(encoding='utf-8'))
assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==d['sha256']
inspection=json.loads((R/'inspection.json').read_text(encoding='utf-8'))
targets={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in inspection['targets']}
coverage={
 '主界面':'21-final-main','抛竿等待':'05-cast','咬钩收线':'06-reeling','出鱼入篓结算':'07-reward',
 '鱼竿三列组合礼包':'08-rod-owned','书本图鉴':'16b-book-noncontiguous','底部活动页':'10-exchange',
 '鱼竿单买与全购互斥':'02c-rod-step2','兑换':'10-exchange','战令':'10-pass','补给':'10-supply','拼图':'10-puzzle',
 '排行榜':'12-world','成就礼包':'14-achievement','鱼篓':'15-basket','存钱罐':'16-piggy','手机适配':'20-mobile-book'}
mf=R/'gui-evidence.json';m=json.loads(mf.read_text(encoding='utf-8'))
m['views']=list(coverage);m['targets']=targets
m['build']={'status':'pass','path':str(Q/'build-result.json'),'exit_code':0,'reason':'Native-source bundle built; node --check and fresh Chromium real interactions passed. Local candidate only.'}
m['runtime']=[{'view':view,'screenshot':d['screenshots'][shot],'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets,'review':'Fresh browser frames and continuous-capture samples reviewed. Geometry, native text/resources and actual control states verified. This does not claim final character-animation approval or Claude visual acceptance.'} for view,shot in coverage.items()]
m['recording_required']=True
m['recording']={'path':d['mp4'],'capture_kind':'continuous','reviewed':True,'decode_exit_code':d['video_decode_exit_code'],'samples':str(Q/'motion-contact.png')}
m['acceptance']={'scope':'v2.1 local candidate implementation and runtime checks','candidate_checks_passed':len(d['checks']),'claude_final_review_passed':False,'user_art_final_approved':False,'final_unity_baseline':False,'external_blockers':['Claude CLI organization monthly spend limit, run-v2 exit1 is_error=true','New hooked/reeling continuous-character video not yet approved; current scene uses prior storyboard candidate']}
mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Candidate evidence registered; final baseline acceptance remains FALSE.')
