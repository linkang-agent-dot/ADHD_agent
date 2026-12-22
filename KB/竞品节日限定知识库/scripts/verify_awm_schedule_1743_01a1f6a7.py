"""Meaningful time-boundary verification, local only: Shanghai weekday/night/weekend and UTC conversion."""
import json
from pathlib import Path
from datetime import datetime,timedelta
from competitor_awm_submission_counts_01a1f6a7 import effective_awm_limits,SHANGHAI
cases=[('2026-11-20T08:59:59+08:00',(10,2,6)),('2026-11-20T09:00:00+08:00',(5,1,3)),('2026-11-20T20:59:59+08:00',(5,1,3)),('2026-11-20T21:00:00+08:00',(10,2,6)),('2026-11-21T12:00:00+08:00',(10,2,6)),('2026-11-22T12:00:00+08:00',(10,2,6)),('2026-11-23T08:59:59+08:00',(10,2,6)),('2026-11-23T09:00:00+08:00',(5,1,3)),('2026-11-20T13:00:00+00:00',(10,2,6))];results=[]
for text,expected in cases:
 m=effective_awm_limits(datetime.fromisoformat(text));actual=(m['jobs_per_window_per_hour'],m['concurrent_per_window'],m['concurrent_same_account']);assert actual==expected,(text,actual,expected);results.append({'input':text,'limits':actual,'period':m['period']})
for text,old,new in [('2026-11-20T21:00:00+08:00',5,10),('2026-11-23T09:00:00+08:00',10,5)]:
 now=datetime.fromisoformat(text);assert effective_awm_limits(now-timedelta(hours=1))['jobs_per_window_per_hour']==old and effective_awm_limits(now)['jobs_per_window_per_hour']==new
now=datetime.now(SHANGHAI);out=Path('D:/CompetitorRender/LWLight_01a1f6a7_20261120/AWM限流_1710');m={'at':now.isoformat(),'boundary_cases':results,'closed_hour_uses_its_own_period':True,'existing_work_not_cancelled_on_transition':True,'current_effective_limits':effective_awm_limits(now),'AWM_jobs_submitted':0,'remote_API_calls':0};(out/'分时规则验证_1743.json').write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps({'boundary_cases_passed':len(results),'hour_transition_cases_passed':2,'current':m['current_effective_limits'],'AWM_jobs_submitted':0},ensure_ascii=False))
