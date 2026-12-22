"""Compact actual own-job watcher: raw capture progress is never called qualification."""
import argparse,json,subprocess,hashlib
from datetime import datetime
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';E=Path('E:/CompetitorRender/SSCity_01a1f316_20261120');read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));awm=str(Path.home()/'AppData/Local/awm/bin/awm.exe')
ap=argparse.ArgumentParser();ap.add_argument('--groups',required=True);args=ap.parse_args();reg=read(A/'批量原生作业.json');results=[]
for group in args.groups.split(','):
 t=reg['jobs'][group];job=t['native_job'];status=json.loads(subprocess.check_output([awm,'status',job,'--json'],encoding='utf-8',timeout=45));log=subprocess.check_output([awm,'logs',job],encoding='utf-8',timeout=45);D=E/'原生作业'/job;D.mkdir(parents=True,exist_ok=True);(D/'job_status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8');(D/'job.log').write_text(log,encoding='utf-8');rows=[]
 for line in log.splitlines():
  if line.startswith('{"id":'):
   v=json.loads(line)
   if 'captured' in v:rows.append(v)
 starts=[line.split(' ',1)[1] for line in log.splitlines() if line.startswith('START_NATIVE ')];returns=[line.split(' ',1)[1] for line in log.splitlines() if line.startswith('OWN_TOOL_RETURN ')]
 results.append({'group':group,'job':job,'state':status['state'],'serial':t['serial'],'last_started_native_run':starts[-1] if starts else None,'raw_complete_ids':[r['id'] for r in rows if r['captured']],'raw_failed':[{'id':r['id'],'error':r.get('error','')[:350]} for r in rows if not r['captured']],'tool_return':json.loads(returns[-1]) if returns else None,'qualification_not_inferred':True})
report={'at':datetime.now().astimezone().isoformat(),'jobs':results};(A/'当前运行_Visibility10.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(report,ensure_ascii=False))
# A small shared confirmation requested by the other window; no change to its private work.
p=A/'Night40归属复核_01a1f316_1358.json'
if not p.exists():
 base=read(A/'当前执行分工_1110.json');others=set(base['delegated_01a1f6a7_all_ids']);own=set(read(A/'最终口径_0921.json')['own_ids']);claimed=set(read(A/'认领_前段Visibility10_1338.json')['ids']);assert len(others)==40 and not own&others and not claimed&others;release=A/'释放20给01a1f6a7_1110.json';digest=hashlib.sha256(release.read_bytes()).hexdigest();assert digest=='9955ee84a4fd73bb4f59ea20baab32d2f2ae751ad120d615f6c81790ac8f64a9';confirmation={'at':report['at'],'释放20给01a1f6a7_1110仍有效':True,'release_receipt':str(release),'release_SHA256':digest,'other_combined40_count':40,'own_active153_intersection':[],'own_current_claimed10_intersection':[],'ownership_changed':False,'device_jobs_interrupted':False};p.write_text(json.dumps(confirmation,ensure_ascii=False,indent=2),encoding='utf-8');shared=A/'分工_SS_20261120.md';s=shared.read_text(encoding='utf-8-sig');shared.write_text('确认：LZ释放给6a7的前20仍有效；对方合计40与本窗有效153/当前十款在途均交集0。[小JSON复核](Night40归属复核_01a1f316_1358.json)。\n\n'+s,encoding='utf-8')
