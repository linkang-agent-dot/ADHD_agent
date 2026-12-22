"""Read-only own-submission accounting. Job IDs are UTC; de-duplicate registry histories, exclude source_job references."""
import json,re,os,subprocess
from pathlib import Path
from datetime import datetime,timedelta,timezone
SHANGHAI=timezone(timedelta(hours=8),'Asia/Shanghai')
def effective_awm_limits(at):
 assert at.tzinfo is not None,'Use an aware timestamp'
 local=at.astimezone(SHANGHAI);offhours=local.weekday()>=5 or local.hour>=21 or local.hour<9
 return {'at_Shanghai':local.isoformat(),'timezone':'Asia/Shanghai','period':'offhours_or_weekend' if offhours else 'weekday_daytime','jobs_per_window_per_hour':10 if offhours else 5,'concurrent_per_window':2 if offhours else 1,'concurrent_same_account':6 if offhours else 3,'skins_per_device_job':[1 if offhours else 10,20],'recommended_skins_per_device_job':[10,20],'night_tail_allowed':offhours,'policy_authority':'leader00:37统一原文，夜间>=1尾单允许','encoding':'local_only','transition':'new submissions use current limits; existing work finishes without forced cancellation'}
ROOTS=[Path('E:/CompetitorRender')/n for n in ['C_01a1f6a7_20261120','LWLight_01a1f6a7_20261120','SS_01a1f6a7_20261120','WOS_01a1f6a7_20261120','WOSLive_01a1f6a7_20261120']]+[Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120'),Path('D:/CompetitorRender/SSHard15_01a1f6a7_20261120'),Path('D:/CompetitorRender/SSNightSound4_01a1f6a7_20261121')]
JOB=re.compile(r'^\d{8}-\d{6}-[0-9a-f]{6}$');KEYS={'job','job_id','jobId'};SKIP={'native_results','encode_results','result','out','results','sources','immutable_bundles','原生束缓存','原生输入','native_inputs','encode_inputs','导出输入','来源证据','只读盘点'}
def collect_registry_jobs():
 jobs={};files=[];errors=[]
 def walk(value,path):
  if isinstance(value,dict):
   for k,v in value.items():
    if k in KEYS and isinstance(v,str) and JOB.fullmatch(v):jobs.setdefault(v,set()).add(str(path))
    if isinstance(v,(dict,list)):walk(v,path)
  elif isinstance(value,list):
   for v in value:
    if isinstance(v,(dict,list)):walk(v,path)
 for root in ROOTS:
  if not root.is_dir():continue
  for parent,dirs,names in os.walk(root,followlinks=False):
   dirs[:]=[n for n in dirs if n not in SKIP and not n.startswith(('UnityProject','冻结','leader已批')) and not (Path(parent)/n).is_junction() and not (Path(parent)/n).is_symlink()]
   for name in names:
    if not (name in ['job.json','jobs.json','encode_jobs.json'] or name.endswith('_jobs.json')):continue
    p=Path(parent)/name
    try:value=json.loads(p.read_text(encoding='utf-8-sig'));walk(value,p);files.append(str(p))
    except (OSError,ValueError) as ex:errors.append({'path':str(p),'error':str(ex)})
 return jobs,files,errors
def window_counts(now,start,end,jobs=None):
 if jobs is None:jobs,_,_=collect_registry_jobs()
 selected=[]
 for job,paths in jobs.items():
  at=datetime.strptime(job[:15],'%Y%m%d-%H%M%S').replace(tzinfo=timezone.utc).astimezone(now.tzinfo)
  if start<=at<end:selected.append({'job':job,'submitted_at_from_UTC_job_id':at.isoformat(),'registry_files':sorted(paths)})
 return {'start':start.isoformat(),'end':end.isoformat(),'count':len(selected),'jobs':sorted(selected,key=lambda r:r['job']),'scope':'this window owned submission registries; job/job_id only, exclude source_job and foreign source artifacts','registries_are_evidence_not_account_total':True}
def collect_device_batches(files):
 batches={}
 def visit(value,sid=None):
  if isinstance(value,dict):
   job=value.get('job')
   if isinstance(job,str) and JOB.fullmatch(job) and value.get('serial'):
    raw_targets=value.get('skin_ids') or value.get('ids') or [];raw_targets=raw_targets if isinstance(raw_targets,list) else [raw_targets];targets=set(str(x) for x in raw_targets if isinstance(x,(str,int)))
    # A lone registry key is not proof of the complete device batch size.
    inp=value.get('input');batch=Path(inp)/'batch.json' if isinstance(inp,str) else None
    if batch and batch.is_file():
     data=json.loads(batch.read_text(encoding='utf-8-sig'));runs=(data.get('runs') or []) if isinstance(data,dict) else [];planned={str(r['id']) for r in runs if isinstance(r,dict) and r.get('id') is not None}
     if planned:targets=planned
    batches.setdefault(job,set()).update(targets)
   for key,child in value.items():
    if isinstance(child,(dict,list)):visit(child,str(key) if re.fullmatch(r'\d{5}|\d{8}',str(key)) else sid)
  elif isinstance(value,list):
   for child in value:visit(child,sid)
 for name in files:
  p=Path(name)
  if p.name=='encode_jobs.json':continue
  visit(json.loads(p.read_text(encoding='utf-8-sig')))
 return batches
def workload_metrics(window,batches):
 selected={r['job'] for r in window['jobs']};device=selected&set(batches);known={j for j in device if batches[j]};total=sum(len(batches[j]) for j in known)
 return {'all_AWM_jobs':len(selected),'device_jobs':len(device),'device_jobs_with_known_batch_size':len(known),'device_planned_skin_count':total,'average_planned_skins_per_device_job':round(total/len(known),3) if known else None,'device_unknown_batch_size_jobs':sorted(device-known),'other_or_unclassified_jobs':len(selected-device),'average_scope':'distinct planned skins per identified device job; old encoding/resource utility jobs excluded, no device => null, not zero','per_device_job_skin_counts':{j:len(batches[j]) for j in sorted(device)}}
if __name__=='__main__':
 now=datetime.now(SHANGHAI);hour=now.replace(minute=0,second=0,microsecond=0);jobs,files,errors=collect_registry_jobs();AWM=str(Path.home()/'AppData/Local/awm/bin/awm.exe');p=subprocess.run([AWM,'ls','--json','--limit','300'],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True);raw=json.loads(p.stdout);rows=raw if isinstance(raw,list) else raw['jobs'];owned=[r for r in rows if r.get('id') in jobs];active=[r for r in owned if r.get('state') not in ['passed','failed','cancelled','error','lost']]
 result={'at':now.isoformat(),'current_hour':window_counts(now,hour,now,jobs),'last_closed_hour':window_counts(now,hour-timedelta(hours=1),hour,jobs),'own_active_jobs_visible':active,'recent_job_rows_checked':len(rows),'known_own_jobs_visible':len(owned),'registry_files_checked':len(files),'registry_parse_errors':errors,'remote_query_was_read_only':True,'AWM_jobs_submitted_by_this_audit':0}
 batches=collect_device_batches(files);result['current_hour']['workload']=workload_metrics(result['current_hour'],batches);result['last_closed_hour']['workload']=workload_metrics(result['last_closed_hour'],batches)
 result['current_hour']['limits']=effective_awm_limits(now);result['last_closed_hour']['limits']=effective_awm_limits(hour-timedelta(hours=1))
 out=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/AWM限流_1710');out.mkdir(exist_ok=True);target=out/'当前提交计数与在途核对.json';target.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'path':str(target),'current_hour_jobs':result['current_hour']['count'],'last_closed_hour_jobs':result['last_closed_hour']['count'],'own_active_jobs_visible':len(active),'recent_rows_checked':len(rows),'registry_parse_errors':errors},ensure_ascii=False))
