import json,re,time
from datetime import datetime
from pathlib import Path
if __name__=='__main__':
    raise SystemExit('补录用户取消（leader16:42）：停止等待B交回，不再接共享Unity。')
R=Path(__file__).parent;S=R/'补充验收_1524'
ownerpath=Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json')
reportpath=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f1a8-9113-7120-acd3-c9bf2246cb81.md')
deadline=time.monotonic()+48;out={}
while True:
    try:
        o=json.loads(ownerpath.read_text(encoding='utf-8'));matches=[]
        for line in reportpath.read_text(encoding='utf-8').splitlines():
            m=re.match(r'- (2026-11-20 \d\d:\d\d) \[[^]]+\].*Unity 已还原交回',line)
            if m and datetime.strptime(m[1],'%Y-%m-%d %H:%M')>datetime.fromisoformat('2026-11-20T16:21:29'):matches.append(line)
        ready=o['current_owner']=='leader' and not o['live_written'] and not o['recording'] and datetime.fromisoformat(o['at'])>datetime.fromisoformat('2026-11-20T16:21:29') and bool(matches)
        out={'ready':ready,'owner':o['current_owner'],'state':o.get('state'),'live_written':o['live_written'],'report':matches[-1] if matches else None,'receipt':o.get('receipt'),'observed_at':datetime.now().isoformat()}
        if ready:break
    except (OSError,ValueError,KeyError) as e:out={'ready':False,'transient_read_error':str(e)}
    if time.monotonic()>=deadline:break
    time.sleep(6)
(S/'handoff-observation.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(out,ensure_ascii=False))
