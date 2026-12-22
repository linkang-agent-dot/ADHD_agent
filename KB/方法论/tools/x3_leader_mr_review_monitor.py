# -*- coding: utf-8 -*-
"""leader 用：监控本人账号（默认 linkang）开着的 MR 的钉钉 AI 审查（pf-robot「AI 代码审查报告」）和可合状态。
每轮只在状态变化时输出一行事件，给 Claude Monitor 工具当事件流用：
  READY  !N  AI=无问题 且 can_be_merged 且非 WIP         → leader 直接合
  ISSUE  !N  AI 报问题（附问题概要）                      → 打回该 MR 的窗口自查
  CONFLICT !N  cannot_be_merged                           → 打回该窗口在最新 tip 重建
  WIP    !N  AI 无问题但仍 WIP                            → 提醒窗口去 WIP
用法：python x3_leader_mr_review_monitor.py [--author linkang] [--interval 60] [--exclude 4876]
为什么：用户 11-04「挂一个监控，监控一下审查，有新的就直接给反馈」「没问题就合，有问题就打回去改」「你让那个窗口自己去查」。
"""
import argparse, json, os, re, sys, time, urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace', line_buffering=True)
API = 'https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests'


def get(url):
    req = urllib.request.Request(url, headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
    return json.load(urllib.request.urlopen(req, timeout=60))


def ai_verdict(iid, head_sha):
    notes = get(f'{API}/{iid}/notes?per_page=50&sort=desc&order_by=created_at')
    for n in notes:
        if n['author']['username'] != 'pf-robot' or 'AI 代码审查' not in n['body']:
            continue
        b = n['body']
        if '进行中' in b:
            return 'running', ''
        if '✅ 无问题' in b:
            return 'ok', ''
        m = re.search(r'问题概要\*\*：(.+)', b)
        f = re.search(r'文件：`([^`]+)`', b)
        return 'issue', ((f.group(1).split('/')[-1] + '：') if f else '') + (m.group(1).strip()[:160] if m else '')
    return 'none', ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--author', default='linkang')
    ap.add_argument('--interval', type=int, default=60)
    ap.add_argument('--exclude', default='')
    a = ap.parse_args()
    excl = {int(x) for x in a.exclude.split(',') if x.strip()}
    seen = {}
    while True:
        try:
            mrs = get(f'{API}?author_username={a.author}&state=opened&per_page=100')
            for m in mrs:
                iid = m['iid']
                if iid in excl:
                    continue
                v, why = ai_verdict(iid, m['sha'])
                st = m.get('merge_status', '')
                wip = m.get('work_in_progress')
                if v in ('running', 'none') and st != 'cannot_be_merged':
                    continue
                if st == 'cannot_be_merged':
                    ev = 'CONFLICT'
                elif v == 'issue':
                    ev = 'ISSUE'
                elif v == 'ok' and wip:
                    ev = 'WIP'
                elif v == 'ok' and st == 'can_be_merged':
                    ev = 'READY'
                else:
                    continue
                key = (m['sha'], ev)
                if seen.get(iid) == key:
                    continue
                seen[iid] = key
                print(f"{ev} !{iid} {m['source_branch']}→{m['target_branch']} sha={m['sha'][:11]} {why}".strip(), flush=True)
        except Exception as e:
            print(f'POLL_ERROR {type(e).__name__}: {str(e)[:120]}', file=sys.stderr, flush=True)
        time.sleep(a.interval)


if __name__ == '__main__':
    main()
