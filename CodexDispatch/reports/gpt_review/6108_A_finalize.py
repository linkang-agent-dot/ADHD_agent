import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

root = Path(__file__).parent
for iid in (6108, 6109):
    label = f'{iid}_A'
    snapshot = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    report = root / (label + '.md')
    text = report.read_text(encoding='utf-8')
    assert snapshot['head'] in text and '阻断 P1' in text
    for target in re.findall(r'\]\(([^)]+)\)', text):
        assert (root / target).is_file(), 'missing report evidence: ' + target
    current = queue.get(f'/projects/{queue.PROJ}/merge_requests/{iid}')
    assert current['sha'] == snapshot['head'], 'head moved; do not register new head'
    assert current.get('merge_commit_sha') == snapshot.get('merge_commit_sha'), 'merge status changed'
    sys.argv = ['x3_gpt_review_queue.py', 'done', str(iid), '阻断']
    queue.main()
    recorded = queue.load()[str(iid)]
    assert recorded['sha'] == snapshot['head'] and recorded['verdict'] == '阻断'
    message = (f'!{iid} A复审完成，head {snapshot["head"][:11]}，结论不可：原冷启动P1已堵；新增P1为官方旧客户端+A服务端fresh预约交SDK后仍能被旧SDK取消证明释放，B抢券后A晚到guard拒发。'
        f'作者31/31、原探针4项、路由2项通过，实际BSON共用5项通过；20秒锁券不阻断，无需B握手。报告 reports/gpt_review/{label}.md。只读未改项目/MR。')
    subprocess.run([sys.executable, '-X', 'utf8', 'C:/ADHD_agent/CodexDispatch/dispatch.py', 'report',
        '--session', '01a20761-b1d6-7790-ab41-bec62e9f2d17', '--status', 'blocked', '--msg', message], check=True)
    receipt = {'iid':iid, 'head':current['sha'], 'state':current['state'], 'target_branch':current['target_branch'],
        'blocking':1, 'suggestions':2, 'ledger':recorded, 'reported_status':'blocked',
        'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest()}
    (root / (label + '_completion.json')).write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
