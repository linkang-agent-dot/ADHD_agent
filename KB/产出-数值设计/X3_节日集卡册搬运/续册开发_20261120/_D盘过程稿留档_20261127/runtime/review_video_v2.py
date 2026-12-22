import json,hashlib,subprocess
from pathlib import Path
root=Path(__file__).parent;video=root/'集卡册续册_合流交叉点补验_阶段标注版.mp4'
assert video.is_file() and video.stat().st_size>0
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames','-of','json',str(video)]))
v=meta['streams'][0];duration=float(meta['format']['duration'])
assert v['codec_name']=='h264' and v['width']==2000 and v['height']==1740 and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1'
assert 620<duration<635
timeline=json.loads((root/'recording-timeline-v2.json').read_text(encoding='utf-8'))
events=[('start',1.0)]
for name,file in [('r1','original-page-r1.png'),('r2','original-page-r2.png'),('two-rewards','original-page3-r2.png'),('handbook','handbook-r2-before-click.png'),('first-card','handbook-first-card-clicked.png'),('tip','handbook-r2-preview.png')]:
    t=(root/file).stat().st_mtime-timeline['started_wall'];assert 0<t<duration
    events.append((name,t))
out=root/'video-review-v2';out.mkdir(exist_ok=True)
frames=[]
for name,t in events:
    p=out/(name+'.png');assert not p.exists()
    subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',str(video),'-frames:v','1',str(p)],check=True)
    frames.append({'name':name,'t':t,'path':str(p)})
receipt={'video':str(video),'sha256':hashlib.sha256(video.read_bytes()).hexdigest(),'meta':meta,'source_frames':10785,'source_seconds':626.4,'source_fps':17.2,'previews':frames,'reviewed':False,'full_decode_exit':None}
(root/'video-review-v2.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
with (root/'video-v2-full-decode.log').open('w',encoding='utf-8') as log:
    p=subprocess.run(['ffmpeg','-v','error','-i',str(video),'-f','null','-'],stdout=log,stderr=subprocess.STDOUT)
receipt['full_decode_exit']=p.returncode
(root/'video-review-v2.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
assert p.returncode==0
print('Final artifact decode0; previews ready; duration',duration,'bytes',video.stat().st_size)
