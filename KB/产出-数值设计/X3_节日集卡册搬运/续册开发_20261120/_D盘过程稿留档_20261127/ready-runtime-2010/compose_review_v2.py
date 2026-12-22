from pathlib import Path
import json,os,subprocess,sys,tempfile
root=Path(__file__).parent;tmp=root/'compose-v2-temp';tmp.mkdir(exist_ok=True)
os.environ['TMP']=str(tmp);os.environ['TEMP']=str(tmp);tempfile.tempdir=str(tmp)
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools');import x3_review_rec as rr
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
j=json.loads((root/'recording-timeline-final.json').read_text(encoding='utf-8'))
j['steps'][0]['verdict']='ok'
t=(root/'off-new-role-confirm.json').stat().st_mtime-j['started_wall']
j['steps'].append({'t':round(t,2),'state':'附加换号未成功，不计验收','note':'仍为QA32842；检疫开场遮挡不计首轮关闭态；323秒回到无遮挡册页','verdict':'warn','issue':'本段只保留尝试过程，首轮关闭态沿用此前数据证据'})
j['steps'].sort(key=lambda s:s['t'])
(root/'recording-timeline-v2.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8')
video=root/'集卡册续册_三轮与关闭开关_连续实机_边界标注版.mp4';assert not video.exists()
print(rr.compose(str(root/'prestige-raw.mp4'),j['steps'],str(video),title='黑五续册 · 三轮养成奖励与开关补验',rules=['新QA32842 / 本地3080；GM只造前提','R2=R3同2R，无外显；余卡与限时券保留','正式开关始终0；本片只改本地开关1→0']),flush=True)
(root/'compose-v2-finished.json').write_text(json.dumps({'path':str(video),'backend':'h264_nvenc'},ensure_ascii=False,indent=2),encoding='utf-8')
