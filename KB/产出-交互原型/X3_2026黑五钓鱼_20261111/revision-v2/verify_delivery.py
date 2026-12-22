"""Verify the delivered bundle and turn the genuine browser capture into MP4."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil,math
from PIL import Image,ImageDraw,ImageFont
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;Q=R/'qa';P=R.parent
data=json.loads((Q/'results.json').read_text(encoding='utf-8'))
assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==data['sha256'],'Bundle changed after browser QA'
assert not data['errors']
def run(args,name):
 p=subprocess.run(args,capture_output=True)
 (Q/name).write_bytes(p.stdout+p.stderr)
 assert p.returncode==0,(name,p.returncode)
 return p
run([shutil.which('node'),'--check',str(R/'native.js')],'javascript-check.log')
video=Path(data['video']);mp4=video.with_suffix('.mp4')
run([shutil.which('ffmpeg'),'-y','-i',str(video),'-c:v','libx264','-preset','fast','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)],'video-encode.log')
probe=run([shutil.which('ffprobe'),'-v','error','-show_format','-show_streams','-of','json',str(mp4)],'video-probe.json')
run([shutil.which('ffmpeg'),'-v','error','-i',str(mp4),'-f','null','-'],'video-decode.log')
data['mp4']=str(mp4);data['duration']=float(json.loads(probe.stdout)['format']['duration']);data['video_decode_exit_code']=0
(Q/'results.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
font=ImageFont.load_default(size=15)
shots=list(data['screenshots'].items())
for start in range(0,len(shots),14):
 group=shots[start:start+14];sheet=Image.new('RGB',(7*184,2*352),'#111a24');draw=ImageDraw.Draw(sheet)
 for k,(name,path) in enumerate(group):
  im=Image.open(path).convert('RGB');im.thumbnail((176,321))
  x=(k%7)*184+4;y=(k//7)*352
  draw.text((x,y+3),name,fill='white',font=font);sheet.paste(im,(x,y+25))
 sheet.save(Q/f'contact-v2-{start//14+1}.png')
# Review frames from the continuous browser recording, not a screenshot movie.
run([shutil.which('ffmpeg'),'-y','-i',str(mp4),'-vf','fps=2,crop=562:1000:269:0,scale=176:312','-frames:v','28',str(Q/'motion-%02d.png')],'motion-frames.log')
sheet=Image.new('RGB',(7*184,4*344),'#111a24');draw=ImageDraw.Draw(sheet)
for k,path in enumerate(sorted(Q.glob('motion-*.png'))):
 im=Image.open(path).convert('RGB');x=(k%7)*184+4;y=(k//7)*344
 draw.text((x,y+3),f'{k/2:.1f}s',fill='white',font=font);sheet.paste(im,(x,y+25))
sheet.save(Q/'motion-contact.png')
(Q/'build-result.json').write_text(json.dumps({'status':'pass','exit_code':0,'bundle_sha256':data['sha256'],'javascript_check':'javascript-check.log','browser_checks':len(data['checks']),'browser_errors':data['errors'],'recording':str(mp4),'decode_exit_code':0},ensure_ascii=False,indent=2),encoding='utf-8')
print('VERIFIED',len(data['checks']),'checks;',len(shots),'views;',data['duration'],'seconds;',mp4)
