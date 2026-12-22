import json,os,subprocess,sys,tempfile
from pathlib import Path
root=Path(__file__).parent;temp=root/'compose-temp';temp.mkdir(exist_ok=True)
os.environ['TMP']=str(temp);os.environ['TEMP']=str(temp);tempfile.tempdir=str(temp)
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_review_rec as rr
original_run=subprocess.run
def run(args,*a,**kw):
    args=list(args)
    if str(args[0]).lower()=='ffmpeg' and 'libx264' in args:
        args[args.index('libx264')]='h264_nvenc'
        if '-crf' in args:args[args.index('-crf')]='-cq'
        if 'veryfast' in args:args[args.index('veryfast')]='p4'
        args[-1:-1]=['-b:v','0']
    return original_run(args,*a,**kw)
rr.subprocess.run=run
j=json.loads((root/'recording-timeline-v2.json').read_text(encoding='utf-8'))
video=root/'集卡册续册_合流交叉点补验_阶段标注版.mp4';assert not video.exists()
print(rr.compose(str(root/'prestige-raw.mp4'),j['steps'],str(video),title='黑五续册 · 手册与原书架合流回归',rules=['新QA32840 / 本地3080；GM仅造前提','本片补验R1→R2、原书架、页奖与手册首卡','R3/防重/重连未在本片重跑；正式开关0']),flush=True)
(root/'compose-v2-finished.json').write_text(json.dumps({'path':str(video),'backend':'h264_nvenc','temp_root':str(temp)},ensure_ascii=False,indent=2),encoding='utf-8')
