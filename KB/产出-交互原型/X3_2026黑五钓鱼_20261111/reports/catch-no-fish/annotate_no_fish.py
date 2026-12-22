from pathlib import Path
import json,subprocess,cv2
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).parent;j=json.loads((R/'results.json').read_text(encoding='utf-8'));V=Path(j['video']).parent;cards=V/'notes';cards.mkdir(exist_ok=True);font_path='C:/Windows/Fonts/msyh.ttc'
def font(n):return ImageFont.truetype(font_path,n)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','json',j['video']]));duration=float(info['format']['duration']);timeline=[];tables=[]
for f in j['flows']:
 def ph(k):return next(x['video_seconds'] for x in f['phases'] if x['phase']==k)
 def sw(k):return next(x['video_seconds'] for x in f['switches'] if x['key']==k)
 def ev(k):return next(x['video_seconds'] for x in f['lift_events'] if x['event']==k)
 land=next(x['video_seconds'] for x in f['basket_events'] if x['event']=='land')
 rows=[('抛竿',ph('casting')),('等待咬钩',ph('waiting')),('咬钩片',sw('hook')),('收线循环',sw('reel')),('拉线占位 · 淡入0.15s',sw('lift')),('实际UI鱼从钓点起飞',ev('handoff')),('占位段结束',ev('ended')),('待机片接入',sw('idle')),('落篓 +1',land),('奖励卡',ph('result'))];tables.append({'cast':f['cast'],'quality':f['quality'],'rows':rows})
 for idx,(label,t) in enumerate(rows):timeline.append({'cast':f['cast'],'quality':f['quality'],'index':idx,'label':label,'time':t,'rows':rows})
timeline.sort(key=lambda x:x['time']);paths=[]
for i,e in enumerate(timeline):
 im=Image.new('RGB',(704,1080),'#101b29');d=ImageDraw.Draw(im);d.text((26,38),f"第{e['cast']}竿 · {'传说鱼' if e['quality']==4 else '普通鱼'}",font=font(34),fill='#ffe3a1');d.text((26,102),'真实网页连续录制 · 无真鱼占位',font=font(23),fill='#b7c7d8');d.text((26,155),'当前：'+e['label'],font=font(27),fill='white');d.line((26,212,678,212),fill='#35516b',width=2)
 for n,(label,t) in enumerate(e['rows']):
  y=244+n*43
  if n==e['index']:d.rounded_rectangle((16,y-3,686,y+36),radius=6,fill='#294d65')
  d.text((30,y),f'{t:06.3f}s',font=font(23),fill='#8fd7f6');d.text((190,y),label,font=font(23),fill='#ffffff' if n==e['index'] else '#b7c7d8')
 for y,text in [(750,'收线末→拉线首：淡入0.15秒'),(791,'本竿图鉴鱼图起飞，落篓后冒+1'),(850,'占位0.5秒；视频不出现真鱼'),(902,'等待c6 V7d拉线片及精确起飞帧'),(950,'只有本竿实际鱼图，无视频银鱼'),(987,'入篓与奖励使用本竿实际鱼种')]:d.text((26,y),text,font=font(22 if y<900 else 20),fill='#c7bda7' if y>=900 else '#d5e5f4')
 path=cards/f'{i:02}.png';im.save(path);paths.append(path)
args=['ffmpeg','-v','error','-y','-filter_complex_threads','1','-i',j['video']]
for path in paths:args+=['-i',str(path)]
filters=['[0:v]scale=-2:1080,pad=1280:1080:0:0:color=0x101b29[v0]']
for i,e in enumerate(timeline):
 start=0 if i==0 else e['time'];end=timeline[i+1]['time']-.001 if i+1<len(timeline) else duration;filters.append(f"[v{i}][{i+1}:v]overlay=576:0:enable='between(t,{start:.3f},{end:.3f})'[v{i+1}]")
filterfile=V/'notes-filter.txt';filterfile.write_text(';\n'.join(filters),encoding='utf-8');marked=V/'ordinary-two-legend-one-marked.mp4';args+=['-filter_complex_script',str(filterfile),'-map',f'[v{len(timeline)}]','-an','-c:v','libx264','-threads','2','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(marked)];subprocess.run(args,check=True);subprocess.run(['ffmpeg','-v','error','-i',str(marked),'-f','null','-'],check=True)
j['marked_video']=str(marked);j['timeline_tables']=tables;j['annotation_decode_exit']=0;(R/'results.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');print(marked)
