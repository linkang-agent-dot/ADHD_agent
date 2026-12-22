import json,os,re,runpy,sys
from datetime import datetime
from pathlib import Path
os.environ['SEA_RUNTIME_ROOT']='D:/SeaSupplementRuntime_20261120_1630'
os.environ['SEA_RUNTIME_AUTHORITY']='leader16:18 queue after B actual restoration; three-point supplementary recording, 40-minute exclusive slot'
if __name__=='__main__':
    raise SystemExit('补录用户取消（leader16:42）：脚本留档，禁止接管/进入Play/写共享Unity。')
    owner=json.loads(Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/海妖拼图_20261030/共享Unity_20261102.json').read_text(encoding='utf-8'))
    if len(sys.argv)>1 and sys.argv[1]=='claim':
        assert owner['current_owner']=='leader' and not owner['live_written'] and not owner['recording'],'WAIT B still owns shared Unity'
        assert datetime.fromisoformat(owner['at'])>datetime.fromisoformat('2026-11-20T16:21:29'),'WAIT need new restoration, not earlier handoff'
        report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f1a8-9113-7120-acd3-c9bf2246cb81.md').read_text(encoding='utf-8')
        restored=[]
        for line in report.splitlines():
            match=re.match(r'- (2026-11-20 \d\d:\d\d) \[[^]]+\].*Unity 已还原交回',line)
            if match and datetime.strptime(match[1],'%Y-%m-%d %H:%M')>datetime.fromisoformat('2026-11-20T16:21:29'):restored.append(line)
        assert restored,'WAIT B has not reported this round Unity 已还原交回'
    else:
        assert owner['current_owner']=='01a1f6bb-04b3-7ba2-9ffb-dc6a147b1498','WAIT not our exclusive slot'
    runpy.run_path(str(Path(__file__).with_name('runtime_session3.py')),run_name='__main__')
else:
    import runtime_session3 as session3
    ROOT=session3.ROOT;FILES=session3.FILES;sr=session3.sr;save=session3.save
