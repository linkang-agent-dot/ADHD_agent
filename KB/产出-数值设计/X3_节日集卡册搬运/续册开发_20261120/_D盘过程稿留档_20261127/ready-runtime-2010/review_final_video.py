from pathlib import Path
import hashlib,json,subprocess,sys
suffix='-v2' if '--v2' in sys.argv else ''
root=Path(__file__).parent;video=root/('集卡册续册_三轮与关闭开关_连续实机_边界标注版.mp4' if suffix else '集卡册续册_三轮与关闭开关_连续实机.mp4')
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames','-of','json',str(video)]))
v=meta['streams'][0];duration=float(meta['format']['duration']);assert v['codec_name']=='h264' and v['width']==2000 and v['height']==1740 and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1'
assert 350<duration<370
j=json.loads((root/'recording-timeline.json').read_text(encoding='utf-8'));out=root/('final-video-review'+suffix);out.mkdir(exist_ok=True);frames=[]
for name in ['r2-confirm','r2-resource-row','r3-resource-row','r3-cap','off-r3-visible','off-final-visible']:
    t=(root/(name+'.png')).stat().st_mtime-j['started_wall'];assert 0<t<duration
    p=out/(name+'.png');assert not p.exists()
    subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-frames:v','1',str(p)],check=True)
    frames.append({'name':name,'t':t,'path':str(p)})
r={'video':str(video),'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'meta':meta,'source_frames':7938,'source_seconds':358.0,'source_fps':22.2,'previews':frames,'reviewed':False,'full_decode_exit':None}
(root/('video-review'+suffix+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
with (root/('video-full-decode'+suffix+'.log')).open('w',encoding='utf-8') as f:p=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],stdout=f,stderr=subprocess.STDOUT)
r['full_decode_exit']=p.returncode;(root/('video-review'+suffix+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8');assert p.returncode==0
print('Final decode0; keyframes ready for visual review; duration',duration)
