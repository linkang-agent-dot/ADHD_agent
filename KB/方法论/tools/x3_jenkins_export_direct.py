# 直连 Jenkins 触发「X3导配置」并等结果（jolt 报「任务不存在: excel」时用）。用法: python -u x3_jenkins_export_direct.py <branch> [code_branch] > log 2>&1
# 传 config_source=new；最多等 60 分钟拿 build 号，结束后打印 FLOW/GDCONFIG_DIR/推送行。退出码 0 完成，2 队列被取消，3 没拿到 build 号。
import sys, time, importlib.util
spec = importlib.util.spec_from_file_location('jk', r'C:\Users\linkang\.claude\skills\test-env-prepare-x3\scripts\jenkins_api.py')
jk = importlib.util.module_from_spec(spec); spec.loader.exec_module(jk)
import requests
JOB = 'X3导配置'
B = sys.argv[1]; CB = sys.argv[2] if len(sys.argv) > 2 else B
s = requests.Session(); s.auth = jk.AUTH; h = jk._get_crumb(s)
r = s.post(f"{jk.JENKINS_URL}/job/{JOB}/buildWithParameters", headers=h,
           params={'branch': B, 'code_branch': CB, 'config_source': 'new'}, timeout=30)
print('trigger', r.status_code, r.headers.get('Location'), flush=True)
q = r.headers.get('Location', '').rstrip('/')
num = None
for _ in range(240):  # 最多等 60 分钟拿 build 号
    d = s.get(q + '/api/json', timeout=15).json()
    if d.get('executable'):
        num = d['executable']['number']; break
    if d.get('cancelled'):
        print('queue cancelled'); sys.exit(2)
    time.sleep(15)
print('build', num, flush=True)
if not num: sys.exit(3)
res = jk.watch_build(JOB, num, interval=30)
txt = s.get(f"{jk.JENKINS_URL}/job/{JOB}/{num}/consoleText", timeout=60).text
for l in txt.splitlines():
    if any(k in l for k in ('FLOW=', 'GDCONFIG_DIR', 'HEAD -> ', 'ERROR', 'Exception')):
        print('  ', l[:200])
print('RESULT', res)
