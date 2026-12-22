"""Combine real dialogue, SE settling and SS wait on one media clock.

This is a media-only proof. No dialogue/QTE UI is baked into the video.
Original native outputs remain untouched; UI implementation is not changed.
"""
from pathlib import Path
import json,math,subprocess

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'样片';OUT.mkdir(exist_ok=True)
def run(args):
    p=subprocess.run(args,capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace')[-2500:])
    return p.stdout
def probe(p):return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
plan=json.loads((ROOT/'剪点计划.json').read_text(encoding='utf-8'))
paths=[ROOT/'视频/zh_L03_主界面同款_原生说话.mp4',ROOT/'视频/说话收口_到QTE实际首帧_SE接段.mp4',ROOT/'视频/QTE1_主界面同款_SS等待.mp4']
for p in paths:
    if not p.is_file():raise FileNotFoundError(p)
# Keep every frame of the generated endpoint-controlled shots, including their
# true last frame. Do not drop the target ending frame to force 5.000 seconds.
durations=[plan['spoken_cut_seconds']]
for p in paths[1:]:
    v=next(s for s in probe(p)['streams'] if s['codec_type']=='video')
    durations.append(int(v['nb_frames'])/24)
cmd=['ffmpeg','-hide_banner','-loglevel','error','-y']
for p in paths:cmd+=['-i',str(p)]
cmd+=['-f','lavfi','-i','anullsrc=r=48000:cl=mono']
graph=['[3:a]asplit=2[s1][s2]']
for i,d in enumerate(durations):
    graph.append(f'[{i}:v]trim=duration={d},setpts=PTS-STARTPTS,scale=720:1280:flags=lanczos,setsar=1,fps=24[v{i}]')
    audio='0:a' if i==0 else f's{i}'
    graph.append(f'[{audio}]aresample=48000,apad,atrim=duration={d},asetpts=PTS-STARTPTS[a{i}]')
graph.append('[v0][a0][v1][a1][v2][a2]concat=n=3:v=1:a=1[v][a]')
voiced=OUT/'主界面同款_末句至QTE_首尾衔接样片.mp4'
cmd+=['-filter_complex',';'.join(graph),'-map','[v]','-map','[a]','-c:v','libx264','-preset','veryfast','-crf','19','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(voiced)]
run(cmd)
video=OUT/'主界面同款_末句至QTE_视频层_无声无UI.mp4'
audio=OUT/'主界面同款_末句至QTE_独立对白.wav'
run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(voiced),'-an','-c:v','copy','-movflags','+faststart',str(video)])
run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(voiced),'-vn','-c:a','pcm_s16le','-ar','48000','-ac','1',str(audio)])
for p in [voiced,video,audio]:run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-f','null','-'])
cursor=0;segments=[]
for label,route,p,d in zip(['完整末句对白','实际尾帧到统一等待姿势','同源首尾QTE等待'],['F_trim','SE','SS'],paths,durations):
    segments.append({'label':label,'route':route,'start':cursor,'end':cursor+d,'source':str(p),'source_range':[0,d]});cursor+=d
meta={'status':'candidate_user_pending','scope':'Only final Chinese line to QTE wait; old five-language review not replaced.','video':str(video),'audio':str(audio),'voiced_no_ui':str(voiced),'duration':cursor,'segments':segments,'dialogue':{'start':.1,'end':durations[0],'speaker':'阿米娜','text':'那我往前一点？'},'qte_wait_start':sum(durations[:2]),'ui':'None baked in. Dialogue/QTE UI stays independent. This sample checks wardrobe/pose/tail only.','cut_reason':plan['bridge_reason']}
(OUT/'时间轴_接段验证.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
e=OUT/'核验帧';e.mkdir(exist_ok=True)
times=[.8,durations[0]-1/24,durations[0]+1/24,sum(durations[:2])-1/24,sum(durations[:2])+1/24,cursor-1/24]
for i,t in enumerate(times):run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(t),'-i',str(voiced),'-frames:v','1',str(e/f'{i+1:02d}_{t:.3f}s.png')])
(OUT/'媒体规格.json').write_text(json.dumps({'voiced':probe(voiced),'video':probe(video),'audio':probe(audio),'decode_exit_code':0},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'video':str(voiced),'duration':cursor,'segments':segments,'frames':[str(p) for p in e.glob('*.png')]},ensure_ascii=False))
