"""Local counter tests; no fabricated submissions, no AWM API calls/jobs."""
import json
from pathlib import Path
from datetime import datetime,timedelta
from competitor_awm_submission_counts_01a1f6a7 import workload_metrics,collect_registry_jobs,collect_device_batches,window_counts
tests=[];batches={'A':{str(i) for i in range(10)},'B':{str(i) for i in range(20)}}
m=workload_metrics({'jobs':[{'job':'A'},{'job':'A'},{'job':'B'},{'job':'utility'}]},batches);assert m['all_AWM_jobs']==3 and m['device_jobs']==2 and m['average_planned_skins_per_device_job']==15 and m['other_or_unclassified_jobs']==1;tests.append('distinct job IDs and10/20 skin batches =>15 average, utility excluded')
m=workload_metrics({'jobs':[]},batches);assert m['average_planned_skins_per_device_job'] is None and m['all_AWM_jobs']==0;tests.append('no device jobs =>not applicable, not zero skins/job')
m=workload_metrics({'jobs':[{'job':'unknown'}]},{'unknown':set()});assert m['device_unknown_batch_size_jobs']==['unknown'] and m['average_planned_skins_per_device_job'] is None;tests.append('missing batch size =>unknown, not invented1')
now=datetime.now().astimezone();hour=now.replace(minute=0,second=0,microsecond=0);jobs,files,errors=collect_registry_jobs();assert not errors;batches=collect_device_batches(files);closed=window_counts(now,hour-timedelta(hours=1),hour,jobs);opened=window_counts(now,hour,now,jobs);result={'at':now.isoformat(),'tests':tests,'last_closed_hour':workload_metrics(closed,batches),'current_hour':workload_metrics(opened,batches),'scope':'planned distinct IDs from native batch.json or own serial submission registry, deduplicated per job; old encode/utility excluded','AWM_jobs_submitted':0,'remote_API_calls':0};out=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/AWM限流_1710');(out/'均款计数验证_1740.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False))
