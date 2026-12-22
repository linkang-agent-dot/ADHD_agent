"""Headless installed Chrome CDP Performance trace + real inputs, no desktop control."""
from pathlib import Path
import argparse,json,sys,hashlib,time,threading,http.server,functools,base64,subprocess,shutil,statistics
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
R=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4/performance');R.mkdir(exist_ok=True);P=Path(r'C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111')
V=Path('D:/KB_录屏过程稿/产出-交互原型/X3_2026黑五钓鱼_20261111/v4')
INIT=r'''(()=>{
 const data={frames:[],longtasks:[],phases:[],imageLoads:[],sceneRequests:[],paint:[],running:false};window.__perf=data;
 new PerformanceObserver(list=>{for(const e of list.getEntries())data.longtasks.push({t:e.startTime,ms:e.duration,name:e.name})}).observe({type:'longtask',buffered:true});
 new PerformanceObserver(list=>{for(const e of list.getEntries())data.paint.push({t:e.startTime,name:e.name})}).observe({type:'paint',buffered:true});
 document.addEventListener('load',e=>{if(e.target instanceof HTMLImageElement&&e.target.id.startsWith('scene'))data.imageLoads.push({t:performance.now(),id:e.target.id,key:e.target.dataset.key,w:e.target.naturalWidth,h:e.target.naturalHeight})},true);
 const src=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
 Object.defineProperty(HTMLImageElement.prototype,'src',{...src,set(value){if(this.id.startsWith('scene'))data.sceneRequests.push({t:performance.now(),id:this.id});return src.set.call(this,value)}});
 let last=0,phase='';function frame(t){if(data.running){if(last)data.frames.push({t,ms:t-last,phase:window.fishingPrototype?.getPhase()});last=t;let p=window.fishingPrototype?.getPhase();if(p!==phase){phase=p;data.phases.push({t,phase:p,scene:document.querySelector('#scene')?.dataset.key})}}else last=0;requestAnimationFrame(frame)}requestAnimationFrame(frame);
 data.start=()=>{data.startTime=performance.now();data.running=true;performance.mark('bench.cast')};
 data.stop=()=>{data.endTime=performance.now();data.running=false;performance.mark('bench.end')};
})();'''
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def percentile(xs,q):
 xs=sorted(xs);return xs[min(len(xs)-1,int((len(xs)-1)*q))] if xs else 0
def main():
 ap=argparse.ArgumentParser();ap.add_argument('label');ap.add_argument('--html',default='index.html');ap.add_argument('--runs',type=int,default=1);ap.add_argument('--offset',type=int,default=0);ap.add_argument('--trace-profile',choices=['detailed','standard'],default='detailed');a=ap.parse_args()
 out=R/a.label;out.mkdir(exist_ok=True);V.mkdir(parents=True,exist_ok=True)
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(P)))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 url=f'http://127.0.0.1:{server.server_port}/'+a.html
 results=[]
 try:
  with sync_playwright() as w:
   for trial in range(a.offset,a.offset+a.runs):
    browser=w.chromium.launch(channel='chrome',headless=True)
    record=trial==0
    context=browser.new_context(viewport={'width':720,'height':1372},device_scale_factor=1,**({'record_video_dir':str(V/a.label),'record_video_size':{'width':720,'height':1372}} if record else {}))
    page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.add_init_script(INIT)
    cdp=context.new_cdp_session(page);cdp.send('Performance.enable')
    trace_done=[];cdp.on('Tracing.tracingComplete',lambda event:trace_done.append(event))
    cats='toplevel,blink,cc,viz,gpu,benchmark,devtools.timeline,blink.user_timing,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.frame'
    if a.trace_profile=='standard':cats='toplevel,devtools.timeline,blink.user_timing,disabled-by-default-devtools.timeline,disabled-by-default-devtools.timeline.frame'
    cdp.send('Tracing.start',{'categories':cats,'transferMode':'ReturnAsStream','options':'record-as-much-as-possible'})
    page.goto(url,wait_until='load');page.wait_for_function("window.fishingPrototype&&document.body.classList.contains('ready')")
    page.wait_for_timeout(500)
    dom=page.evaluate("""()=>({videos:document.querySelectorAll('video').length,images:document.images.length,scene:{w:document.querySelector('#scene').naturalWidth,h:document.querySelector('#scene').naturalHeight},reelMarker:getComputedStyle(document.querySelector('#reelMarker')).cssText,nodes:['#camera','#scene','#reel','#reelMarker','#reelProgress','#overlay','#stage'].map(s=>{let e=document.querySelector(s),c=getComputedStyle(e),b=e.getBoundingClientRect();return {selector:s,parent:e.parentElement.id,box:{x:b.x,y:b.y,w:b.width,h:b.height},position:c.position,transform:c.transform,transition:c.transition,willChange:c.willChange}})})""")
    before={x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    page.evaluate('__perf.start()');page.locator('#cast').click()
    page.wait_for_function("fishingPrototype.getPhase()==='reeling'")
    inputs=[]
    while page.evaluate('fishingPrototype.getPhase()')=='reeling':
     assert len(inputs)<8,'Input driver could not complete reel'
     page.wait_for_function('fishingPrototype.needle()>.44&&fishingPrototype.needle()<.56')
     page.locator('#reel .hit').dispatch_event('click')
     inputs.append(page.evaluate('({needle:fishingPrototype.needle(),progress:fishingPrototype.progress(),misses:fishingPrototype.misses()})'))
     if page.evaluate('fishingPrototype.getPhase()')=='reeling':page.wait_for_timeout(650)
    page.wait_for_function("fishingPrototype.getPhase()==='result'");page.wait_for_timeout(700)
    page.locator('.rewardLayer').click(position={'x':650,'y':700})
    page.wait_for_function("fishingPrototype.getPhase()==='idle'");page.wait_for_timeout(500);page.evaluate('__perf.stop()')
    perf=page.evaluate("(()=>{const {start,stop,...rest}=__perf;return {...rest,phaseLog:fishingPrototype.phaseLog(),state:fishingPrototype.snapshot()}})()")
    after={x['name']:x['value'] for x in cdp.send('Performance.getMetrics')['metrics']}
    perf['cdp_metrics_delta']={k:after[k]-before.get(k,0) for k in after if k in ['TaskDuration','ScriptDuration','LayoutDuration','RecalcStyleDuration','LayoutCount','RecalcStyleCount']}
    perf['dom']=dom;perf['browser']=browser.version;perf['errors']=errors;perf['recording']=record;perf['reel_inputs']=inputs;perf['trace_categories']=cats
    perf['source_sha256']=hashlib.sha256((P/a.html).read_bytes()).hexdigest()
    fps=[x['ms'] for x in perf['frames']];long=[x for x in perf['longtasks'] if perf['startTime']<=x['t']<=perf['endTime']]
    perf['summary']={'flow_ms':perf['endTime']-perf['startTime'],'frame_count':len(fps),'max_frame_ms':max(fps),'p95_frame_ms':percentile(fps,.95),'p99_frame_ms':percentile(fps,.99),'median_frame_ms':statistics.median(fps),'frame_gaps_gt25ms':sum(x>25 for x in fps),'estimated_missed_60hz_frames':sum(max(0,round(x/(1000/60))-1) for x in fps),'longtasks_gt50ms':len(long),'max_longtask_ms':max([x['ms'] for x in long],default=0),'startup_longtasks':[x for x in perf['longtasks'] if x['t']<perf['startTime']]}
    cdp.send('Tracing.end')
    deadline=time.time()+30
    while not trace_done and time.time()<deadline:page.wait_for_timeout(100)
    assert trace_done,'Chrome trace did not finish'
    stream=trace_done[0]['stream'];trace_path=out/f'run-{trial+1}.trace.json'
    with trace_path.open('wb') as file:
     while True:
      chunk=cdp.send('IO.read',{'handle':stream,'size':1048576});file.write(base64.b64decode(chunk['data']) if chunk.get('base64Encoded') else chunk['data'].encode('utf-8'))
      if chunk.get('eof'):break
    cdp.send('IO.close',{'handle':stream})
    if record:
     video=page.video.path();context.close();mp4=V/f'{a.label}-one-cast.mp4'
     enc=subprocess.run([shutil.which('ffmpeg'),'-y','-i',str(video),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',str(mp4)],capture_output=True)
     (out/'encode.log').write_bytes(enc.stderr);assert enc.returncode==0
     perf['video']=str(mp4)
    else:context.close()
    browser.close();perf['trace']=str(trace_path);(out/f'run-{trial+1}.json').write_text(json.dumps(perf,ensure_ascii=False,indent=2),encoding='utf-8');results.append(perf['summary']);print(a.label,trial+1,json.dumps(perf['summary'],ensure_ascii=False),flush=True)
  (out/'summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
 finally:server.shutdown()
if __name__=='__main__':main()
