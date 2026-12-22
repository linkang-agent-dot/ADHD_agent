"""Continuous real-input browser recording; timestamps align to a visible sync pixel."""
from pathlib import Path
import json,hashlib,sys,threading,functools,http.server,subprocess,cv2
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
R=Path(__file__).parent;P=R.parents[1];V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v7c')
class H(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(P)));threading.Thread(target=server.serve_forever,daemon=True).start()
checks=[];errors=[];casts=[];shots={}
def check(ok,msg):
 assert ok,msg
 checks.append(msg);print('PASS',msg,flush=True)
def phase(p,k):p.wait_for_function('(k)=>fishingPrototype.getPhase()===k',arg=k)
def state(p):return p.evaluate('fishingPrototype.snapshot()')
def shot(p,k):
 dest=R/(k+'.png');p.screenshot(path=str(dest));shots[k]=str(dest)
try:
 with sync_playwright() as w:
  b=w.chromium.launch(channel='chrome',headless=True);c=b.new_context(viewport={'width':720,'height':1372},record_video_dir=str(V),record_video_size={'width':720,'height':1372});p=c.new_page();p.on('pageerror',lambda e:errors.append(str(e)));p.goto(f'http://127.0.0.1:{server.server_port}/index.html');p.wait_for_function("document.body.classList.contains('ready')")
  source=json.loads((R/'source-v7c.json').read_text(encoding='utf-8'))
  actual=p.evaluate('''async()=>{const v=document.querySelector('video[data-clip="reel"]');const a=await(await fetch(v.src)).arrayBuffer();const digest=await crypto.subtle.digest('SHA-256',a);return {hash:[...new Uint8Array(digest)].map(v=>v.toString(16).padStart(2,'0')).join(''),w:v.videoWidth,h:v.videoHeight,duration:v.duration}}''')
  check(actual['hash']==source['sha256'] and actual['w']==1080 and actual['h']==1920 and abs(actual['duration']-2.375)<.001,'browser embeds the exact V7c original at 1080x1920 / 2.375s')
  shot(p,'01-main')
  sync=p.evaluate('''()=>{const m=document.createElement('div');m.id='recordSync';m.style.cssText='position:fixed;right:10px;top:10px;width:8px;height:8px;background:rgb(255,0,255);z-index:9999';document.body.append(m);const n=document.createElement('span');n.id='recordNote';n.style.cssText='margin-left:18px;color:#ffe29a;font-size:12px';document.querySelector('#gmHeading').append(n);return performance.now()}''')
  for n,q in enumerate([1,1,1,4],1):
   p.evaluate('(s)=>document.querySelector("#recordNote").textContent=s',f'第{n}竿：'+('普通' if q==1 else '传奇'))
   before=state(p);start=p.evaluate('performance.now()');p.locator(f'#gmBar [data-action="gmcast"][data-id="{q}"]').click();phase(p,'bite')
   if q==4:shot(p,'04-legend-bite')
   phase(p,'reeling');v=p.locator('video[data-clip="reel"]');count=v.evaluate('v=>v.getVideoPlaybackQuality().totalVideoFrames');p.evaluate('()=>document.querySelector("#recordNote").textContent="验证两轮循环，等待操作约5秒"');p.wait_for_timeout(5200)
   check(v.evaluate('v=>v.getVideoPlaybackQuality().totalVideoFrames')-count>90,f'cast {n}: more than two V7c loops keep advancing')
   if n==1:shot(p,'02-reeling')
   p.evaluate('()=>document.querySelector("#recordNote").textContent="实际摆钩命中三次"')
   inputs=0
   while p.evaluate('fishingPrototype.getPhase()')=='reeling':
    assert inputs<8
    p.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56');p.locator('#reel .hit').dispatch_event('click');inputs+=1
    if p.evaluate('fishingPrototype.getPhase()')=='reeling':p.wait_for_timeout(650)
   check(v.evaluate('v=>!v.paused'),f'cast {n}: catch/basket video is not frozen')
   phase(p,'result');after=state(p);result=p.evaluate('fishingPrototype.lastResult()');check(after['spent']==before['spent']+1 and after['shell']==before['shell'] and result['quality']==q,f'cast {n}: real bait, shell and rarity settlement stays correct')
   shot(p,'03-normal-reward' if n==1 else f'cast{n}-reward');p.wait_for_timeout(500);p.locator('.rewardLayer').click(position={'x':650,'y':700});phase(p,'idle');p.wait_for_timeout(300);end=p.evaluate('performance.now()')
   casts.append({'cast':n,'quality':q,'start':start,'end':end,'inputs':inputs,'phases':[x for x in p.evaluate('fishingPrototype.phaseLog()') if start<=x['t']<=end]})
  motion=p.evaluate('fishingPrototype.motion()');starts=[x for x in motion['switches'] if x['key'] in ['hook','reel']];check(len(starts)==8 and all(x['startTime']<.001 and x['firstMediaTime']<.126 for x in starts),'all four casts rewind hook/reel to zero and present opening frames')
  check(not errors and not motion['errors'],'zero JavaScript or video errors')
  p.evaluate('()=>document.querySelector("#recordNote").textContent="四竿完成；短溶解已定稿"');p.wait_for_timeout(500);raw=p.video.path();c.close();b.close()
finally:server.shutdown()
plain=V/'V7c-four-casts-raw.mp4';subprocess.run(['ffmpeg','-v','error','-n','-i',str(raw),'-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(plain)],check=True)
cap=cv2.VideoCapture(str(plain));sync_frame=None
while True:
 ok,f=cap.read()
 if not ok:break
 blue,green,red=[int(x) for x in f[14,706]]
 if blue>180 and red>180 and green<90:sync_frame=cap.get(cv2.CAP_PROP_POS_MSEC)/1000;break
cap.release();assert sync_frame is not None,'sync marker absent'
offset=sync_frame-sync/1000
timeline=[]
for row in casts:
 for event in row['phases']:timeline.append({'cast':row['cast'],'kind':event['phase'],'start':round(event['t']/1000+offset,3)})
 hook=next(x for x in starts if x['key']=='hook' and row['start']<=x['t']<=row['end']);t=hook['t']/1000+offset+40/24-hook['firstMediaTime'];timeline.append({'cast':row['cast'],'kind':'dissolve','start':round(t,3),'end':round(t+4/24,3)})
timeline.sort(key=lambda x:x['start'])
def ass_time(t):
 t=max(0,round(t*100));return f'{t//360000}:{t//6000%60:02}:{t//100%60:02}.{t%100:02}'
ass='''[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1372
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Marker,Microsoft YaHei,14,&H00B0E8FF,&H00FFFFFF,&H00101822,&H80101822,0,0,0,0,100,100,0,0,3,1,0,9,6,20,6,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
for event in timeline:
 if event['kind']=='dissolve':ass+=f"Dialogue: 0,{ass_time(event['start']-.12)},{ass_time(event['end']+.5)},Marker,,0,0,0,,第{event['cast']}竿：短溶解0.17秒\\N用户定稿：短溶解衔接\n"
(V/'markers.ass').write_text(ass,encoding='utf-8-sig');annotated=V/'V7c-four-casts-marked.mp4';subprocess.run(['ffmpeg','-v','error','-n','-i',str(plain),'-vf','subtitles=markers.ass','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p','-movflags','+faststart',str(annotated)],cwd=str(V),check=True)
out={'checks':checks,'errors':errors,'casts':casts,'motion':motion,'timeline':timeline,'sync_video_seconds':sync_frame,'sync_performance_ms':sync,'timing_tolerance_seconds':.05,'raw_video':str(plain),'marked_video':str(annotated),'screenshots':shots,'source_v7c_sha256':source['sha256'],'html_sha256':hashlib.sha256((P/'index.html').read_bytes()).hexdigest()};(R/'results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('RECORDED',str(annotated),flush=True);print('DISSOLVES',[x for x in timeline if x['kind']=='dissolve'],flush=True)
