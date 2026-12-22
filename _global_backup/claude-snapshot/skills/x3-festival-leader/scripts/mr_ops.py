# -*- coding: utf-8 -*-
"""leader 用的 GitLab MR 小工具（x3/x3-project）。把 11-04~05 踩过的坑固化：
  status [iid ...]       列出 MR：状态 / merge_status / draft / 最新 AI 审查结论（不给 iid 则列本人 opened）
  merge  <iid>           合并：PUT /merge → 不管返回什么都回读 merged 列表确认（500 可能已生效）
  close  <iid> | reopen <iid>   关 / 重开：同样回读确认
为什么：GitLab 对大 MR（Text 表）详情/写操作常返 500 但实际已生效；406=有冲突（GitLab 无 tsv3way driver）；
401=本账号无 dev/master 合并权限，找有权限同事（zhangli / 力总）。
用法：python mr_ops.py status 5085 5099 ; python mr_ops.py merge 5122
"""
import json, os, re, sys, time, urllib.request, urllib.parse, urllib.error

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
P = 'https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests'
H = {'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']}


def req(url, method='GET', data=None, timeout=120):
    r = urllib.request.Request(url, method=method, data=data, headers=H)
    return json.load(urllib.request.urlopen(r, timeout=timeout))


def by_iid(iid):
    """用列表接口查单个 MR（详情接口对大 MR 常 500）。"""
    for st in ('opened', 'merged', 'closed'):
        try:
            d = req(f'{P}?iids[]={iid}&state={st}', timeout=60)
            if d:
                return d[0]
        except urllib.error.HTTPError:
            continue
    return None


def ai(iid):
    try:
        n = req(f'{P}/{iid}/notes?per_page=30&sort=desc', timeout=60)
    except Exception as e:
        return f'notes ERR {e}'
    for x in n:
        if x['author']['username'] == 'pf-robot' and 'AI 代码审查' in x['body']:
            b = x['body']
            if '进行中' in b:
                return f"{x['created_at'][:16]} RUNNING"
            if '✅ 无问题' in b:
                return f"{x['created_at'][:16]} OK"
            m = re.search(r'问题概要\*\*：(.+)', b)
            return f"{x['created_at'][:16]} ISSUE {(m.group(1)[:140] if m else '')}"
    return 'AI none'


def status(iids):
    if not iids:
        iids = [m['iid'] for m in req(f'{P}?author_username=linkang&state=opened&per_page=100')]
    for i in iids:
        m = by_iid(int(i))
        if not m:
            print(i, 'NOT FOUND / 500'); continue
        print(f"!{i} {m['state']} {m['merge_status']} {'DRAFT ' if m.get('draft') or m.get('work_in_progress') else ''}"
              f"{m['source_branch']}→{m['target_branch']} {m['sha'][:11]} | {ai(i)} | {m['title'][:60]}")


def write_then_verify(iid, method, url, data, want):
    try:
        req(url, method=method, data=data, timeout=180)
        print('request ok')
    except urllib.error.HTTPError as e:
        body = e.read()[:200]
        print('request', e.code, body)
        if e.code == 401:
            print('→ 本账号无该目标分支合并权限，找有权限的同事'); return
        if e.code in (405, 406):
            print('→ 有冲突/不可合：打回执行窗口在最新 tip 上脚本重放重建（tsv 禁 cherry-pick）'); return
    for _ in range(4):
        time.sleep(5)
        m = by_iid(iid)
        if m and m['state'] == want:
            print(f'VERIFIED !{iid} state={want}', m.get('merge_commit_sha') or ''); return
    print(f'NOT VERIFIED: !{iid} 未变成 {want}（500 多半是 GitLab 不稳，稍后重试前先再 status 一次）')


def main():
    if len(sys.argv) < 2:
        print(__doc__); return
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == 'status':
        status(args)
    elif cmd == 'merge':
        i = int(args[0]); write_then_verify(i, 'PUT', f'{P}/{i}/merge', None, 'merged')
    elif cmd in ('close', 'reopen'):
        i = int(args[0])
        write_then_verify(i, 'PUT', f'{P}/{i}', urllib.parse.urlencode({'state_event': cmd}).encode(),
                          'closed' if cmd == 'close' else 'opened')
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
