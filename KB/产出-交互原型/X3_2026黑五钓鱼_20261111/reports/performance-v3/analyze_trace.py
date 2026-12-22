from pathlib import Path
import json,collections,argparse
R=Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('label');a=ap.parse_args()
for perf_file in sorted((R/a.label).glob('run-*.json')):
 if '.trace.' in perf_file.name or '-analysis' in perf_file.name:continue
 p=json.loads(perf_file.read_text(encoding='utf-8'));trace=json.loads(Path(p['trace']).read_text(encoding='utf-8'))['traceEvents']
 mark=next(e for e in trace if e['name']=='bench.cast');zero=mark['ts']-p['startTime']*1000;pid=mark['pid'];tid=mark['tid']
 def at(e):return (e['ts']-zero)/1000
 def phase(t):
  return next((x['phase'] for x in reversed(p['phases']) if x['t']<=t),'startup')
 flow=[e for e in trace if p['startTime']<=at(e)<=p['endTime']]
 costs=collections.defaultdict(list)
 for e in flow:
  if e.get('ph')=='X' and 'dur' in e and (any(s in e['name'].lower() for s in ['decode','raster','paint','layout']) or e['name']=='FunctionCall'):
   costs[(phase(at(e)),e['name'])].append(e['dur']/1000)
 rows=[{'phase':k[0],'event':k[1],'count':len(v),'sum_ms':round(sum(v),3),'max_ms':round(max(v),3)} for k,v in costs.items()]
 rows.sort(key=lambda x:x['max_ms'],reverse=True)
 gaps=[]
 for f in p['frames']:
  if f['ms']<=25:continue
  events=[e for e in flow if e.get('ph')=='X' and f['t']-f['ms']<=at(e)<=f['t'] and 'dur' in e and (e.get('pid')==pid or any(s in e['name'].lower() for s in ['raster','decode','paint']))]
  events.sort(key=lambda e:e['dur'],reverse=True)
  gaps.append({'phase':f['phase'],'relative_ms':round(f['t']-p['startTime'],2),'gap_ms':round(f['ms'],2),'events':[{'name':e['name'],'ms':round(e['dur']/1000,3),'main_thread':e.get('pid')==pid and e.get('tid')==tid} for e in events[:6]]})
 main=[e for e in flow if e.get('pid')==pid and e.get('tid')==tid and e['name']=='RunTask' and e.get('dur')]
 decoding=[{'name':e['name'],'ms':round(e['dur']/1000,3),'phase':phase(at(e))} for e in flow if e.get('dur') and 'decode' in e['name'].lower()]
 out={'source_sha256':p['source_sha256'],'renderer_main':{'pid':pid,'tid':tid},'max_main_thread_task_ms':max((e['dur']/1000 for e in main),default=0),'phase_costs':rows,'frame_gaps':gaps,'decode_event_names':dict(collections.Counter(x['name'] for x in decoding)),'top_decode':sorted(decoding,key=lambda e:e['ms'],reverse=True)[:12]}
 dest=perf_file.with_name(perf_file.stem+'-analysis.json');dest.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
 print(perf_file.name,'main longest',round(out['max_main_thread_task_ms'],2),'ms; costs',rows[:10]);print('gaps',gaps)
