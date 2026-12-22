from pathlib import Path
import json,collections,subprocess
R=Path(__file__).parent/'performance-recheck';runs=[]
for label in ['before','after']:
 for path in sorted((R/label).glob('run-?.json')):
  p=json.loads(path.read_text(encoding='utf-8'));events=json.loads(Path(p['trace']).read_text(encoding='utf-8'))['traceEvents'];mark=next(e for e in events if e.get('name')=='bench.cast');zero=mark['ts']-p['startTime']*1000;pid=mark['pid'];tid=mark['tid']
  def at(e):return (e.get('ts',0)-zero)/1000
  def phase(t):return next((e['phase']for e in reversed(p['phases'])if e['t']<=t),'cast-input')
  flow=[e for e in events if p['startTime']<=at(e)<=p['endTime']];main=[e for e in flow if e.get('pid')==pid and e.get('tid')==tid and e.get('ph')=='X' and e.get('dur')];tasks=sorted([e for e in main if e['name']=='RunTask'],key=lambda e:e['dur'],reverse=True);longs=[e for e in p['longtasks']if p['startTime']<=e['t']<=p['endTime']];gaps=[]
  for frame in sorted((x for x in p['frames']if x['ms']>25),key=lambda e:e['ms'],reverse=True):
   window=[e for e in main if at(e)<frame['t'] and at(e)+e['dur']/1000>frame['t']-frame['ms']];window.sort(key=lambda e:e['dur'],reverse=True);gaps.append({**frame,'relative_ms':round(frame['t']-p['startTime'],2),'main_events':[{'event':e['name'],'ms':round(e['dur']/1000,3),'function':e.get('args',{}).get('data',{}).get('functionName'),'line':e.get('args',{}).get('data',{}).get('lineNumber')}for e in window[:6]]})
  detail=[]
  for task in tasks[:3]:
   nested=[e for e in main if e is not task and task['ts']<=e['ts']<task['ts']+task['dur']];nested.sort(key=lambda e:e['dur'],reverse=True);detail.append({'phase':phase(at(task)),'relative_ms':round(at(task)-p['startTime'],2),'ms':round(task['dur']/1000,3),'nested':[{'name':e['name'],'ms':round(e['dur']/1000,3),'data':{k:v for k,v in e.get('args',{}).get('data',{}).items()if k in ['functionName','lineNumber','columnNumber','scriptId']}}for e in nested[:8]]})
  before={e['key']:e for e in p['video_quality_before']};video=[{'key':e['key'],'presented_delta':e['total']-before[e['key']]['total'],'dropped_delta':e['dropped']-before[e['key']]['dropped']}for e in p['video_quality_after']];cost=collections.defaultdict(list)
  for e in flow:
   if e.get('dur')and any(k in e.get('name','').lower()for k in ['decode','raster','layout','paint']):cost[e['name']].append(e['dur']/1000)
  result={'label':label,'run':path.name,'source_sha256':p['source_sha256'],'browser':p['browser'],'summary':p['summary'],'longtasks':[{'phase':phase(e['t']),'relative_ms':e['t']-p['startTime'],'ms':e['ms']}for e in longs],'main_tasks':detail,'frame_gaps':gaps,'video_deltas':video,'costs':sorted([{'name':n,'count':len(v),'max_ms':round(max(v),3),'sum_ms':round(sum(v),3)}for n,v in cost.items()],key=lambda x:x['max_ms'],reverse=True),'errors':p['errors'],'trace':p['trace'],'video':p.get('video')};(path.parent/(path.stem+'-analysis.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');runs.append(result);print(label,path.name,'tasks',detail[:1],'video',video,flush=True)
(R/'comparison.json').write_text(json.dumps(runs,ensure_ascii=False,indent=2),encoding='utf-8')
for label in ['before','after']:
 video=next(r['video']for r in runs if r['label']==label and r['video']);p=subprocess.run(['ffmpeg','-v','error','-i',video,'-f','null','-'],capture_output=True,text=True);assert p.returncode==0,p.stderr
print('Both continuous comparison MP4 streams fully decoded')
