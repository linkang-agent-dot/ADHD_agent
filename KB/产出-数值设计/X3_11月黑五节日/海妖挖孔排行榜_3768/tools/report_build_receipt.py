"""One-shot dispatch report when an already-running build monitor saves a receipt.

Does not trigger/cancel builds, merge MRs, edit a worktree or change WIP status.
"""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--evidence', type=Path, required=True)
    ap.add_argument('--session', required=True)
    ap.add_argument('--timeout', type=int, default=5400)
    a = ap.parse_args()
    receipt = a.evidence / '4739_jenkins_final_proof.json'
    marker = a.evidence / 'build_dispatch_report_receipt.json'
    deadline = time.monotonic() + a.timeout
    while time.monotonic() < deadline:
        if marker.exists():
            print('Already reported; no duplicate report.')
            return 0
        try:
            j = json.loads(receipt.read_text(encoding='utf-8'))
        except (FileNotFoundError, json.JSONDecodeError):
            time.sleep(45)
            continue
        good = (j.get('result') == 'SUCCESS' and j.get('flow_new') is True
                and j.get('parameters', {}).get('branch') == 'dev_festival_11'
                and j.get('parameters', {}).get('code_branch') == 'dev_festival_11')
        status = '已提交' if good else '阻塞'
        message = (f"海妖!4739合后导表本轮#{j.get('build')}结果={j.get('result')}，"
                   f"FLOW=new={j.get('flow_new')}，branch/code_branch=dev_festival_11；"
                   f"机器证据={receipt}；{j.get('url')}。"
                   "仅报告远端构建，不扩大为实机或阶段投放通过；!4878仍WIP，"
                   "正式阈值/本期礼包边界/配套链/连续MP4及leader抽查未完成。")
        argv = [sys.executable, r'C:\ADHD_agent\CodexDispatch\dispatch.py',
                'report', '--session', a.session, '--status', status, '--msg', message]
        p = subprocess.run(argv, capture_output=True, env=dict(os.environ, PYTHONUTF8='1'))
        if p.returncode:
            print(p.stderr.decode('utf-8', errors='replace'))
            return p.returncode
        # Read-before-write; each owner uses one evidence directory.
        if marker.exists():
            print('Receipt appeared concurrently; no overwrite.')
            return 0
        marker.write_text(json.dumps({'build_receipt': j, 'status': status,
            'dispatch_return_code': 0, 'message': message}, ensure_ascii=False, indent=2), encoding='utf-8')
        print(message, flush=True)
        return 0
    print('No final build receipt yet; no success reported.', flush=True)
    return 3


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
