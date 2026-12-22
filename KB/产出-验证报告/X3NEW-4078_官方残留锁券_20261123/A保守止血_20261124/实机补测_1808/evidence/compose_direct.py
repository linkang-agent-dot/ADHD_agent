import json,subprocess,time,sys,psutil
from pathlib import Path
from driver import ROOT
OUT=Path(r'C:\ADHD_agent\KB\产出-验证报告\X3NEW-4078_官方残留锁券_20261123\A保守止血_20261124\实机补测_1808')
WORK=OUT/'compose_2'/'tmptaszat6s'
raw=OUT/'4078_A2_2_连续原录.mp4';mode=sys.argv[1]
meta=json.loads((ROOT/'recording-after-cold.json').read_text(encoding='utf-8'))
steps=list(meta['steps']);calls=[json.loads(x) for x in (ROOT/'calls.jsonl').read_text(encoding='utf-8').splitlines()]
for label,title,note in [('cold-late-paid-client-reward','真实可靠收件箱晚到结算','券1→0；57005数量240→1640，永久Paid收据；QA通知无SDK扣款'),('cold-late-replay-client-reward','相同订单重复通知幂等','新可靠消息ID重投相同order；券、奖励、收据数均不再变化')]:
 row=next(x for x in calls if x['label']==label);steps.append({'t':round(row['at']-meta['start_epoch'],2),'state':title,'note':note,'verdict':'ok','issue':'通过；按真实回读时间补标'})
steps.sort(key=lambda x:x['t']);assert len(steps)==11
sys.path.insert(0,r'C:\ADHD_agent\KB\方法论\tools')
import x3_review_video as rv
PANEL=OUT/'direct-panels';PANEL.mkdir(exist_ok=True)
titles=['4078 A2 实机补测','冷态：复用T后关窗','复用关窗不释放','晚到付款结算','重复通知幂等','20秒取消窗口','正常金砖付款','金砖付款通过','4075退出后Ack','20秒取消窗口','20秒守卫通过']
display=[dict(s,state=titles[i],shot='blank.png') for i,s in enumerate(steps)]
spec={'title':'4078 A2 · 连续实机 2/2','rules':['9文件受控叠加：master cdad94ef765，本地服3080新QA32899','冷域重载分两段连续录屏；各段不剪切、不加速','真SDK/网页回调、活动宽限期和DB写失败本轮未核'],'steps':display}
for i in range(len(steps)):rv.render(spec,str(WORK),i,[s['t'] for s in steps]).save(PANEL/('p%03d.png'%i))
(OUT/'direct-panels-spec.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2),encoding='utf-8')
output=OUT/('direct_30s_probe.mp4' if mode=='probe' else '4078_A2_2_连续实机说明.mp4')
args=['ffmpeg','-hide_banner','-v','warning','-y','-filter_complex_threads','1','-threads','1','-i',str(raw)]
for i in range(len(steps)):args+=['-threads','1','-i',str(PANEL/('p%03d.png'%i))]
graph=['[0:v]scale=938:1668:in_range=auto:out_range=tv,format=yuv420p,pad=2000:1740:0:36:color=0x171719[v0]']
for i,s in enumerate(steps):
 graph.append('[%d:v]crop=1062:1740:938:0,format=yuv420p[p%d]'%(i+1,i))
 start=0 if i==0 else s['t'];end=steps[i+1]['t'] if i+1<len(steps) else 100000
 graph.append("[v%d][p%d]overlay=938:0:eof_action=repeat:shortest=0:enable='gte(t,%.3f)*lt(t,%.3f)'[v%d]"%(i,i,start,end,i+1))
args+=['-filter_complex',';'.join(graph),'-map','[v%d]'%len(steps),'-an','-c:v','libx264','-pix_fmt','yuv420p','-color_range','tv','-crf','22','-preset','veryfast','-threads','4']
if mode=='probe':args+=['-t','30']
args+=['-progress',str(ROOT/('direct-'+mode+'-progress.txt')),str(output)]
(ROOT/('direct-'+mode+'-command.json')).write_text(json.dumps(args,ensure_ascii=False,indent=2),encoding='utf-8')
samples=[];peak=0;started=time.time()
with (ROOT/('direct-'+mode+'.log')).open('wb') as f:
 p=subprocess.Popen(args,cwd=WORK,stdout=f,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);proc=psutil.Process(p.pid)
 while p.poll() is None:
  try:mem=proc.memory_info().rss;peak=max(peak,mem);samples.append({'elapsed':round(time.time()-started,1),'rss':mem})
  except psutil.NoSuchProcess:pass
  if peak>4*1024**3:p.terminate();p.wait();break
  time.sleep(1)
result={'exit_code':p.returncode,'peak_rss':peak,'elapsed':time.time()-started,'samples':samples,'output':str(output)}
(ROOT/('direct-'+mode+'-stats.json')).write_text(json.dumps(result,indent=2),encoding='utf-8');print({k:v for k,v in result.items() if k!='samples'},flush=True);assert p.returncode==0
if mode!='probe':
 j={'source_metadata':str(ROOT/'recording-after-cold.json'),'raw_dir':meta['raw_dir'],'raw_video':str(raw),'video':str(output),'steps':steps,'at':time.time(),'reviewed':False,'encoding_note':'Raw30fps game is sole master timeline, uncut and original speed; same canonical rendered right-side panels are single-frame image inputs repeated by time-enabled overlays. PNG sparse concat/fps intermediate eliminated after ENOMEM; decoder/filter threads capped1, encoder4, RSS cap4GiB.','memory_stats':str(ROOT/'direct-full-stats.json')}
 (ROOT/'video-2.json').write_text(json.dumps(j,ensure_ascii=False,indent=2),encoding='utf-8');(OUT/'4078_A2_2_连续实机说明_steps.json').write_text(json.dumps({'steps':steps,'encoding_note':j['encoding_note']},ensure_ascii=False,indent=2),encoding='utf-8')
