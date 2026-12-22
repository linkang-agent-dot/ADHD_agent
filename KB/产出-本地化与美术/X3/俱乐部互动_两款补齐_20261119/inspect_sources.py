import subprocess,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;F=R/'references';frames=[]
for f in F.glob('*.mp4'):
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(f)]));s=j['streams'][0];dur=float(j['format']['duration']);print(f.name,s['width'],s['height'],dur)
 for t in ([0,dur/2,max(0,dur-.12)] if 'entrance' in f.name else [0]):
  out=F/(f.stem+f'_{t:.2f}.png');subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',str(t),'-i',str(f),'-frames:v','1',str(out)],check=True)
  im=Image.open(out);w,h=im.size;c=im.crop((0,0,w//2,h)).convert('RGB');c.thumbnail((304,540));frames.append((f.stem+f' {t:.2f}s',c))
font=ImageFont.truetype(r'C:\Windows\Fonts\arial.ttf',15);sheet=Image.new('RGB',(304*5,570*2),'#555555');d=ImageDraw.Draw(sheet)
for n,(label,im) in enumerate(frames):x=(n%5)*304;y=(n//5)*570;sheet.paste(im,(x,y+30));d.text((x+5,y+4),label,font=font,fill='white')
sheet.save(F/'source_frames_sheet.png')
