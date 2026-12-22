# -*- coding: utf-8 -*-
"""开 df MR，然后 close→reopen 触发 AI 审查。用法：python mr_voice4.py <branch> <title> <desc_file>"""
import json, os, sys, io, time, urllib.request
br, title, df = sys.argv[1:4]
desc = io.open(df, encoding='utf-8').read()
H = {'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN'], 'Content-Type': 'application/json'}
API = 'https://git.tap4fun.com/api/v4/projects/x3%2Fx3-project/merge_requests'
def call(url, body, method):
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), method=method, headers=H)))
r = call(API, dict(source_branch=br, target_branch='dev_festival', title=title, description=desc, remove_source_branch=True), 'POST')
iid = r['iid']; print('created', iid, r['web_url'])
time.sleep(3)
print('close', call(f'{API}/{iid}', {'state_event': 'close'}, 'PUT')['state'])
time.sleep(3)
print('reopen', call(f'{API}/{iid}', {'state_event': 'reopen'}, 'PUT')['state'])
