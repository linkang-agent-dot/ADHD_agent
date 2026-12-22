"""轮询 MR 的 AI 审查评论（reopen 之后的新 note），最多 25 分钟。用法: poll_ai_review.py <mr_iid> <since_iso>"""
import json, os, sys, time, urllib.request, urllib.parse
iid, since = sys.argv[1], sys.argv[2]
tok = os.environ['GITLAB_TAP4FUN_TOKEN']
base = 'https://git.tap4fun.com/api/v4/projects/' + urllib.parse.quote('x3/x3-project', safe='') + f'/merge_requests/{iid}/notes?sort=desc&per_page=20'
deadline = time.time() + 25 * 60
while time.time() < deadline:
    notes = json.load(urllib.request.urlopen(urllib.request.Request(base, headers={'PRIVATE-TOKEN': tok}), timeout=60))
    for n in notes:
        if n['created_at'] < since or n.get('system') or n['author']['username'] != 'pf-robot':
            continue
        body = n['body']
        if '进行中' in body:
            continue
        if 'AI' in body or 'review' in body.lower() or '审查' in body or '无问题' in body:
            print('NOTE', n['id'], n['author']['username'], n['created_at'])
            print(body[:3000])
            sys.exit(0)
    time.sleep(60)
print('TIMEOUT no AI note')


