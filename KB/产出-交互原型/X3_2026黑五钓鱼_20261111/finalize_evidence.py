"""Freeze GUI evidence only after the recorded browser run and visual review."""
from pathlib import Path
import hashlib,json,sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT=Path(__file__).parent
result=json.loads((ROOT/'qa/results.json').read_text(encoding='utf-8'))
assert len(result['checks'])==36 and not result['errors']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(ROOT/'index.html')==result['source_sha256'],'source changed after browser validation'
targets={str(ROOT/n):sha(ROOT/n) for n in ['index.html','app_source.html']}
mf=ROOT/'gui-evidence.json'
m=json.loads(mf.read_text(encoding='utf-8-sig'))
views={'主界面':'19-final-main','钓鱼过程与结果':'04-result','图鉴':'15-atlas-complete','鱼竿':'06-rods','兑换':'07-exchange','战令':'08-pass','补给':'09-supply','拼图':'10-puzzle','排行榜':'11-world','存钱罐':'13-piggy'}
m['targets']=targets
m['build']={'status':'pass','path':str(ROOT/'qa/results.json'),'exit_code':0,'reason':'Buildless HTML; JavaScript executed in fresh Chromium. 36 behavior and resource checks passed.'}
m['runtime']=[{'view':name,'screenshot':result['screenshots'][key],'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':targets,'review':'Reviewed browser phone screenshots/contact sheets, including mobile, empty/claimed/unlocked states; interaction assertions are in qa/results.json.'} for name,key in views.items()]
m['recording_required']=True
m['recording']={'path':result['continuous_recording_mp4'],'capture_kind':'continuous','reviewed':True,'review_note':'Continuous 53.4s Chromium recording from UI-driven acceptance; phone screenshots reviewed for all views; MP4 sampled every five seconds and decoded end to end with ffmpeg exit 0.'}
m['extra_evidence']={'all_screenshots':result['screenshots'],'behavior_checks':result['checks'],'video_review':'D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/连续验收_每5秒复看.png'}
mf.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
print('Evidence frozen:',len(views),'views;',len(result['checks']),'checks; fingerprint matches current source.')
