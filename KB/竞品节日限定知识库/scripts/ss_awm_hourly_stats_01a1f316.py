"""Count recorded submissions, never infer submission time from a job ID."""
import json
from pathlib import Path
from datetime import datetime,timedelta
from zoneinfo import ZoneInfo

def summarize(events,start,end):
    jobs={};conflicts=[]
    for row in events:
        job=row.get('job');stamp=row.get('submitted_at')
        if not job or not stamp:continue
        at=datetime.fromisoformat(stamp)
        if at.tzinfo is None or not start<=at<end:continue
        if job in jobs:
            if row.get('root_ids') and jobs[job].get('root_ids') and set(row['root_ids'])!=set(jobs[job]['root_ids']):conflicts.append(job)
            if row.get('root_ids'):jobs[job]=row
        else:jobs[job]=row
    device=[row for row in jobs.values() if row.get('kind')=='device']
    plans=[len(set(map(str,row['root_ids']))) for row in device if row.get('root_ids')]
    return {'total_jobs':len(jobs),'device_jobs':len(device),'device_planned_ids':sum(plans),
            'device_average':sum(plans)/len(device) if device and len(plans)==len(device) else None,
            'missing_device_plans':len(device)-len(plans),'conflicting_jobs':sorted(set(conflicts)),
            'job_ids':sorted(jobs)}

def collect(assignment,start,end):
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    policy=read(assignment/'AWM_本窗规则_最新.json')
    journal=Path(policy['hourly_reporting']['new_job_journal']);events=[]
    if journal.exists():events=[json.loads(line) for line in journal.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
    registry=read(assignment/'批量原生作业.json')
    for group,row in registry['jobs'].items():
        if not row.get('submitted_at') or not row.get('native_job'):continue
        at=datetime.fromisoformat(row['submitted_at'])
        if not start<=at<end:continue
        entry={'job':row['native_job'],'submitted_at':row['submitted_at'],'kind':'device','group':group}
        root=Path(row.get('data_root','E:/CompetitorRender/SSCity_01a1f316_20261120'))
        batch=root/'原生输入'/row['native_input']/'batch.json'
        if batch.exists():entry['root_ids']=[str(r['id']) for r in read(batch)['runs']]
        events.append(entry)
    result=summarize(events,start,end)
    coverage_file=journal.parent/'AWM_计数登记范围.json'
    coverage=read(coverage_file) if coverage_file.exists() else {}
    since=coverage.get('tracking_since')
    complete=bool(since and start>=datetime.fromisoformat(since))
    result['coverage']='全量登记' if complete else '可核登记；此前历史未全量'
    result['journal']=str(journal)
    local=(end-timedelta(microseconds=1)).astimezone(ZoneInfo('Asia/Shanghai'))
    night=local.weekday()>=5 or local.hour>=21 or local.hour<9
    period='night_21_09_and_weekends' if night else 'weekday_day_09_21'
    result['limits']=policy['active_limits_by_period'][period]
    result['period']=period
    average='不适用' if not result['device_jobs'] else ('待补计划' if result['device_average'] is None else f"{result['device_average']:.1f}款/job")
    result['text']=f"AWM本小时去重提交{result['total_jobs']}job、device{result['device_jobs']}job、device平均计划{average}（{result['coverage']}）；该时段每窗{result['limits']['jobs_per_hour']}job/h、窗并发{result['limits']['window_concurrent']}/账号{result['limits']['account_concurrent']}。"
    if result['conflicting_jobs']:result['text']+='[台账冲突]'+','.join(result['conflicting_jobs'])+'。'
    return result
