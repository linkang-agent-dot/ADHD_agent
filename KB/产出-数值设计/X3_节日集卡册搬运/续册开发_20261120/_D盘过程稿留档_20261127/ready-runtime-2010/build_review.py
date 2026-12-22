import json,os,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).parent;tmp=root/'compose-temp';tmp.mkdir(exist_ok=True)
os.environ['TMP']=str(tmp);os.environ['TEMP']=str(tmp);tempfile.tempdir=str(tmp)
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_game_rec as rec;import x3_review_rec as rr
assert (root/'recording-stopped.json').is_file()
raw=root/'prestige-raw.mp4';assert not raw.exists()
print(rec.build(str(root/'continuous-frames'),str(raw)),flush=True)
run=subprocess.run
def nvenc(args,*a,**kw):
    args=list(args)
    if str(args[0]).lower()=='ffmpeg' and 'libx264' in args:
        args[args.index('libx264')]='h264_nvenc'
        if '-crf' in args:args[args.index('-crf')]='-cq'
        if 'veryfast' in args:args[args.index('veryfast')]='p4'
        args[-1:-1]=['-b:v','0']
    return run(args,*a,**kw)
rr.subprocess.run=nvenc
j=json.loads((root/'recording-timeline.json').read_text(encoding='utf-8'))
# Mark actual visible responses; leave earlier failed assertion attempt in source logs.
events=[('r2-confirm.png','续册确认原文','每种卡扣1；余卡、券、币、未开包保留；首次和鉴赏证不重置'),('r2-resource-row.png','第2轮四资源展示','蓝64/紫26/橙18/1h×4；无铭牌或家具'),('r2-rewards-after.json','第2轮真实到账已复核','7项净增吻合；原券11+新奖4=15，同到期键聚合'),('r3-resource-row.png','第3轮四资源展示','与第2轮完全相同；首卡余卡4→3'),('r3-cap.png','第3轮已达上限','实际领奖同2R，重放请求不多发，不开放第4轮'),('off-r3-visible.png','关闭开关后存档保留','服务端及客户端均0；已续R3和已领状态保留，无入口'),('off-final-visible.png','关闭页无遮挡','已续玩家关闭态画面补齐；首轮关闭态数据沿用前轮，未冒称新号补验')]
for file,title,note in events:
    t=(root/file).stat().st_mtime-j['started_wall']
    j['steps'].append({'t':round(t,2),'state':title,'note':note,'verdict':'ok','issue':''})
j['steps'].sort(key=lambda s:s['t']);(root/'recording-timeline-final.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
video=root/'集卡册续册_三轮与关闭开关_连续实机.mp4';assert not video.exists()
print(rr.compose(str(raw),j['steps'],str(video),title='黑五续册 · 三轮养成奖励与开关补验',rules=['新QA32842 / 本地3080；GM只造前提','R2=R3同2R，无外显；余卡与限时券保留','正式开关始终0；本片只改本地开关1→0']),flush=True)
(root/'compose-finished.json').write_text(json.dumps({'path':str(video),'backend':'h264_nvenc'},ensure_ascii=False,indent=2),encoding='utf-8')
