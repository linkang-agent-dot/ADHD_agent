"""Assemble each locale from native spoken takes and real silent action shots.

Keep the video, dialogue audio and UI timeline as independent deliverables.
No generated frames, retiming, synthetic ending stills or baked UI.
"""
from pathlib import Path
import argparse,json,math,subprocess

ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'首段视频_至QTE1_20261109'
TEXT=json.loads((ROOT/'台词_五语候选.json').read_text(encoding='utf-8'))
def run(args):
    p=subprocess.run(args,capture_output=True)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf-8','replace')[-3000:])
    return p.stdout
def probe(p):return json.loads(run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))
ap=argparse.ArgumentParser();ap.add_argument('--languages',default='zh,en,ru,de,fr');args=ap.parse_args()
entries=json.loads((ROOT/'视频任务.json').read_text(encoding='utf-8'));bykey={e['key']:e for e in entries}
for code in args.languages.split(','):
    es=[bykey[f'{code}-L{i:02d}'] for i in range(1,4)]
    if not all(Path(e['clip']).is_file() for e in es):
        print(code,'waiting for spoken clips',flush=True);continue
    out=ROOT/'成片'/code;out.mkdir(parents=True,exist_ok=True)
    plans=[('L01',Path(es[0]['clip']),0,es[0]['cut_seconds'],True,0),
           ('引手',OLD/'镜头/S02_引手扶腰_F候选.mp4',0,1.5,False,None),
           ('L02',Path(es[1]['clip']),0,es[1]['cut_seconds'],True,1),
           ('玩家回应',OLD/'镜头/S03R_QTE1等待_F候选.mp4',.5,2.5,False,None),
           ('L03',Path(es[2]['clip']),0,es[2]['cut_seconds'],True,2),
           ('QTE等待',OLD/'镜头/S03R_QTE1等待_F候选.mp4',5,3,False,None)]
    segments=[];cues=[];cursor=0
    for index,(label,src,start,length,spoken,lineidx) in enumerate(plans):
        # Round the planned cut up to the next native frame; never slow the voice.
        length=math.ceil(length*24-1e-5)/24
        dst=out/f'{index+1:02d}_{label}.mp4'
        actual=probe(src);has_audio=any(s['codec_type']=='audio' for s in actual['streams'])
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(start),'-i',str(src)]
        if not (spoken and has_audio):cmd+=['-f','lavfi','-i','anullsrc=r=48000:cl=mono']
        cmd+=['-t',str(length),'-map','0:v:0','-map','0:a:0' if spoken and has_audio else '1:a:0',
              '-vf','scale=720:1280:flags=lanczos,setsar=1,fps=24','-af','aresample=48000,apad',
              '-c:v','libx264','-preset','veryfast','-crf','20','-profile:v','high','-pix_fmt','yuv420p',
              '-c:a','aac','-b:a','128k','-ac','1','-ar','48000','-movflags','+faststart',str(dst)]
        run(cmd)
        n=next(s for s in probe(dst)['streams'] if s['codec_type']=='video');length=int(n['nb_frames'])/24
        segments.append({'label':label,'source':str(src),'source_start':start,'duration':length,'start':cursor,'end':cursor+length,'file':str(dst),'spoken':spoken})
        if spoken:
            text=TEXT[code]['lines'][lineidx]
            # ASR independently confirms a natural equivalent in this English take.
            if code=='en' and lineidx==2:text='Should I move forward a little bit?'
            cues.append({'start':cursor+.1,'end':cursor+length,'speaker':TEXT[code]['speaker'],'text':text,'spoken':True})
        if label=='玩家回应':cues.append({'start':cursor+.1,'end':cursor+length,'speaker':TEXT[code]['player'],'text':TEXT[code]['player_line'],'spoken':False})
        if label=='QTE等待':qte={'start':cursor,'end':cursor+length,'x':218,'y':990,'render_only':True,'text_button':False}
        cursor+=length
    concat=out/'concat.txt';concat.write_text('\n'.join("file '"+Path(s['file']).name+"'" for s in segments),encoding='utf-8')
    voiced=out/f'{code}_开场至QTE1_有声无UI.mp4'
    # Decode to a single clock: packet-copy concatenation accumulates AAC priming
    # timestamps and is unsuitable for a separate runtime audio track.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y']
    graph=[]
    for i,s in enumerate(segments):
        cmd+=['-i',s['file']]
        graph += [f'[{i}:v]setpts=PTS-STARTPTS[v{i}]',f'[{i}:a]apad,atrim=duration={s["duration"]},asetpts=PTS-STARTPTS[a{i}]']
    graph.append(''.join(f'[v{i}][a{i}]' for i in range(len(segments)))+f'concat=n={len(segments)}:v=1:a=1[v][a]')
    cmd+=['-filter_complex',';'.join(graph),'-map','[v]','-map','[a]','-t',str(cursor),'-c:v','libx264','-preset','veryfast','-crf','20','-profile:v','high','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',str(voiced)]
    run(cmd)
    video=out/f'{code}_视频层_无声无UI.mp4';audio=out/f'{code}_独立对白轨.wav'
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(voiced),'-an','-c:v','copy','-movflags','+faststart',str(video)])
    run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(voiced),'-vn','-t',str(cursor),'-ar','48000','-ac','1','-c:a','pcm_s16le',str(audio)])
    for p in [voiced,video,audio]:run(['ffmpeg','-hide_banner','-loglevel','error','-i',str(p),'-f','null','-'])
    timeline={'lang':code,'duration':cursor,'video':str(video),'audio':str(audio),'voiced_no_ui':str(voiced),'dialogue':cues,'qte':qte,'segments':segments,'status':'candidate_user_pending','logical_size':[720,1280]}
    (out/'时间轴_UI侧.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding='utf-8')
    print(code,round(cursor,3),voiced,flush=True)
