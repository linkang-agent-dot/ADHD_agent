# -*- coding: utf-8 -*-
r"""jolt 不可用时（「触发失败: 任务不存在: excel」/ 回落报 lastBuild）直接触发 Jenkins「X3导配置」并等结果。

用法: python x3_jenkins_export.py <branch> [--code-branch <b>] [--interval 30]
退出码: 0=SUCCESS 且 console 含 FLOW=new / 2=失败或 FLOW 不是 new
为什么不用 jenkins_api.trigger_build：它只等 300s 拿 executable，排在别人构建后就 exit 1，但队列项其实还在（10-13 实证）。
本工具无限轮询队列项，直到真正开跑；再核 console 的 FLOW=new（确认读的是 x3-project 真源，不是废弃老仓）。
"""
import argparse, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.path.insert(0, r'C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts')
import requests
import jenkins_api as j

JOB = 'X3导配置'
ap = argparse.ArgumentParser()
ap.add_argument('branch'); ap.add_argument('--code-branch'); ap.add_argument('--interval', type=int, default=30)
a = ap.parse_args()
s = requests.Session(); s.auth = j.AUTH
r = s.post(f"{j.JENKINS_URL}/job/{JOB}/buildWithParameters", headers=j._get_crumb(s), timeout=30,
           params={'branch': a.branch, 'code_branch': a.code_branch or a.branch, 'config_source': 'new'})
q = r.headers.get('Location', '').rstrip('/')
if r.status_code not in (200, 201) or not q: sys.exit(f"[FAIL] 触发 {r.status_code} {r.text[:200]}")
print('队列:', q, flush=True)
while True:
    d = s.get(f"{q}/api/json", timeout=15).json()
    if d.get('cancelled'): sys.exit('[FAIL] 队列项被取消')
    if (d.get('executable') or {}).get('number'): n = d['executable']['number']; break
    print('排队中:', d.get('why'), flush=True); time.sleep(a.interval)
print(f'构建 #{n} 开跑 {j.JENKINS_URL}/job/{JOB}/{n}', flush=True)
while True:
    d = s.get(f"{j.JENKINS_URL}/job/{JOB}/{n}/api/json", timeout=15).json()
    if d.get('result'): break
    time.sleep(a.interval)
con = s.get(f"{j.JENKINS_URL}/job/{JOB}/{n}/consoleText", timeout=60).text
flow = 'FLOW=new' in con
print(f"#{n} result={d['result']} 耗时{d.get('duration',0)//60000}分 FLOW=new:{flow}")
if d['result'] != 'SUCCESS': print('\n'.join(con.splitlines()[-30:]))
sys.exit(0 if d['result'] == 'SUCCESS' and flow else 2)
