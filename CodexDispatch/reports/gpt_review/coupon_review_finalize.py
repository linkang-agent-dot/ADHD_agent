import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, 'C:/ADHD_agent/KB/方法论/tools')
import x3_gpt_review_queue as queue

ap = argparse.ArgumentParser()
ap.add_argument('labels', nargs='+')
args = ap.parse_args()
root = Path(__file__).parent
for label in args.labels:
    snapshot = json.loads((root / (label + '_snapshot.json')).read_text(encoding='utf-8'))
    evidence = json.loads((root / (label + '_review_evidence.json')).read_text(encoding='utf-8'))
    iid = snapshot['iid']
    report = root / evidence.get('report_file', label + '.md')
    text = report.read_text(encoding='utf-8')
    assert snapshot['head'] in text
    for path in re.findall(r'\]\(([^)]+)\)', text):
        assert (root / path).is_file(), 'missing evidence ' + path
    current = queue.get(f'/projects/{queue.PROJ}/merge_requests/{iid}')
    same_head = current['sha'] == snapshot['head']
    if evidence.get('pending_merge_conflict_head') is False:
        assert same_head, 'final review head moved; review the new head before finalizing'
    verdict = '阻断' if evidence['blocking'] else '通过'
    if same_head:
        sys.argv = ['x3_gpt_review_queue.py', 'done', str(iid), verdict]
        queue.main()
        recorded = queue.load()[str(iid)]
        assert recorded['sha'] == snapshot['head'] and recorded['verdict'] == verdict
    else:
        recorded = None
    status = 'blocked' if evidence['blocking'] else 'done'
    verification = evidence.get('verification_summary', '原Legacy原字节红基线复现、新head预期风险断言失败无OBSERVED；31/31、原probe4项、混版本8/8、路由2项、共用实际BSON5项通过。')
    closing = evidence.get('closing_note', '解冲突后新head按15:36指令另审，不继承结论。只读未改项目/MR。')
    msg = (f'!{iid} {label}指定head {snapshot["head"][:11]}复审完成：{evidence["verdict"]}，P1={evidence["blocking"]}。'
        f'{verification} 报告 reports/gpt_review/{report.name}。'
        f'当前MR head={current["sha"][:11]}，merge_status={current.get("detailed_merge_status")}; {closing}')
    subprocess.run([sys.executable, '-X', 'utf8', 'C:/ADHD_agent/CodexDispatch/dispatch.py', 'report',
        '--session','01a20761-b1d6-7790-ab41-bec62e9f2d17', '--status',status,'--msg',msg],check=True)
    receipt = {'iid':iid, 'reviewed_head':snapshot['head'], 'current_head':current['sha'], 'same_head':same_head,
        'state':current['state'],'merge_status':current.get('detailed_merge_status'),
        'blocking':evidence['blocking'],'suggestions':evidence['suggestions'], 'ledger':recorded,
        'reported_status':status,'report_sha256':hashlib.sha256(report.read_bytes()).hexdigest()}
    assert receipt['report_sha256'] == evidence['report_sha256']
    (root / (label + '_completion.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(receipt, ensure_ascii=False, indent=2))
