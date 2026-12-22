import json
import os
import pathlib
import urllib.parse
import urllib.request
import winreg

root = pathlib.Path(__file__).parent
token = os.environ.get('GITLAB_TAP4FUN_TOKEN')
if not token:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as key:
        token = winreg.QueryValueEx(key, 'GITLAB_TAP4FUN_TOKEN')[0]
assert token
base = 'https://git.tap4fun.com/api/v4'


def api(path, body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    request = urllib.request.Request(base + path, data=data, headers={
        'PRIVATE-TOKEN': token, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


project = api('/projects/' + urllib.parse.quote('x3/x3-project', safe=''))
assert project['path_with_namespace'] == 'x3/x3-project'
project_id = project['id']
branch = 'fix/marble-sea-rank-20261102'
query = urllib.parse.urlencode({'source_branch': branch, 'target_branch': 'master', 'state': 'opened'})
existing = api(f'/projects/{project_id}/merge_requests?{query}')
assert len(existing) <= 1
description = '''庆典弹珠的“海排名”入口传入海域榜 ID，但 ActivityMarbleCondition 继承的默认路由忽略该参数，最终仍打开世界榜。现在在弹珠条件类中保留入口指定的榜单 ID；无参数仍使用活动主榜，通用基类及榜单计分、奖励配置保持不变。

验证：
- 基于 master 888ec34f0f6d8d0eb9a42e67705430c504319b25。
- 同一真实方法回归：修前点击 2033 却打开 2032；修后 9 场景通过，覆盖世界/海域入口反复切换、默认主榜、null 参数、配置主榜变化、UIRankDataEx、活动缺失。
- C# 9 完整 ActivityMarbleCondition + 真实点击/UIHelper/ActivityMeta/base 路由方法编译执行；配置、玩家及窗口基础设施为测试壳。
- _SERVERLOGIC_ 条件隔离编译通过，服务端有效代码 token 前后相同；git diff --check 通过，只有本文件新增 25 行。

尚未完成 Unity 实机及 DLC 验收，未操作共享 Editor。合入后需客户端热更，进入庆典弹珠分别点击世界榜与海域榜核对榜名、玩家范围和上榜门槛。竞技场未修改。'''
if existing:
    mr = existing[0]
else:
    mr = api(f'/projects/{project_id}/merge_requests', {
        'source_branch': branch, 'target_branch': 'master',
        'title': '修复庆典弹珠海排名入口跳到世界榜', 'description': description})
confirmed = api(f'/projects/{project_id}/merge_requests/{mr["iid"]}')
assert confirmed['source_branch'] == branch
assert confirmed['target_branch'] == 'master'
assert confirmed['state'] == 'opened'
assert confirmed['sha'] == 'd4c6627a997912ed1ab66ab7e35b981ec123ae5b'
(root / 'merge_request.json').write_text(json.dumps(confirmed, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({key: confirmed.get(key) for key in ['iid', 'web_url', 'state', 'source_branch', 'target_branch', 'sha']}, ensure_ascii=False))
