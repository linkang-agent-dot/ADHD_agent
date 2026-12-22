"""One continuous actual GameView recording with evidence-driven timeline markers."""
import argparse
import json
from pathlib import Path
import sys
import time
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_game_rec as rec
import x3_review_rec as rr
from prestige_runtime_20261120 import ROOT,call
ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['start','mark','stop']);ap.add_argument('--run',default='');ap.add_argument('--name',default='');ap.add_argument('--note',default='');ap.add_argument('--verdict',default='warn',choices=['ok','warn','bug']);a=ap.parse_args()
if a.run:
    assert a.run.isascii() and all(c.isalnum() or c in '-_' for c in a.run)
    ROOT=ROOT/a.run;ROOT.mkdir(exist_ok=True)
ledger=ROOT/'recording-timeline.json'
if a.mode=='start':
    assert not ledger.exists()
    result=rec.start(str(ROOT/'continuous-frames'),fps=24,width=540)
    assert 'rec started' in str(result),result
    value={'started_wall':time.time(),'steps':[],'capture_kind':'continuous','fps_target':24,'qa':json.loads((ROOT/'new-qa.json').read_text(encoding='utf-8'))['uid'],'sid':3080,'test_config':'fixture-plan.json'}
    print(result)
else:value=json.loads(ledger.read_text(encoding='utf-8'))
if a.mode in ['start','mark']:
    value['steps'].append({'t':round(time.time()-value['started_wall'],2),'state':a.name or '未集齐整册','note':a.note or '新QA；官方2R/2R资源奖励；未集齐没有续册入口','verdict':a.verdict,'issue':''})
    ledger.write_text(json.dumps(value,ensure_ascii=False,indent=2),encoding='utf-8')
    print(value['steps'][-1])
elif a.mode=='stop':
    result=rec.stop();print(result,flush=True);assert 'rec stopped' in str(result),result
    (ROOT/'recording-stopped.json').write_text(json.dumps({'stopped_wall':time.time(),'result':str(result)},indent=2),encoding='utf-8')
    result=rec.build(str(ROOT/'continuous-frames'),str(ROOT/'prestige-raw.mp4'));print(result,flush=True)
    (ROOT/'recording-build-info.txt').write_text(str(result),encoding='utf-8')
    video_name='续册资源奖展示补验.mp4' if a.run else '集卡册续册_三轮实机.mp4'
    title='续册资源奖 · 时长数量与三页补验' if a.run else '黑五集卡册 · 三轮续册实机'
    rr.compose(str(ROOT/'prestige-raw.mp4'),value['steps'],str(ROOT/video_name),title=title,rules=['新QA32832 / 本地3080；GM仅造收集前提','R2=R3同2R；本地临时开关1，正式配置0','每卡扣1、余卡和券保留；首次/BP不重领；上限3轮'])
    print('Continuous review video built; visual review still required.')
