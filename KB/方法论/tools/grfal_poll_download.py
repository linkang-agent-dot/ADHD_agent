# -*- coding: utf-8 -*-
"""GRFal long_running 任务轮询+下载：python grfal_poll_download.py <保存目录> name1=<task_id> [name2=<task_id> ...]
输出 <目录>/<name>_cand_<i>.png。配合新版客户端 ~/.claude/skills/grfal-api/scripts/call_grfal.py（generate_image 提交只回 task_id）。
☠ .cursor 下旧版 call_grfal.py 调的 /api/call 已于 2026-09-16 退役；Windows 跑要设 PYTHONIOENCODING=utf-8。"""
import json, subprocess, os, sys, time, urllib.request, ssl
os.environ.pop('GRFAL_COOKIE', None)
TOKEN=json.load(open(os.path.expanduser('~/.config/grfal-api/token_store.json')))['access_token']
CALL=r'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
S=sys.argv[1]; jobs=dict(a.split('=') for a in sys.argv[2:])
done=set()
for _ in range(120):
    for name,tid in jobs.items():
        if name in done: continue
        r=subprocess.run(['python',CALL,'--check-task',tid],capture_output=True)
        out=r.stdout.decode('utf-8','replace'); 
        try: j=json.loads(out[out.find('{'):out.rfind('}')+1])
        except Exception: continue
        st=j.get('status'); res=j.get('result')
        if st in ('failed','error','cancelled'): print(name,'FAILED',out[:600]); done.add(name); continue
        if res:
            urls=res if isinstance(res,list) else (res.get('result') if isinstance(res,dict) else [])
            for i,p in enumerate(urls or []):
                u=p if p.startswith('http') else 'https://grfal.tap4fun.com'+p
                req=urllib.request.Request(u,headers={'Authorization':f'Bearer {TOKEN}'})
                with urllib.request.urlopen(req,context=ssl._create_unverified_context(),timeout=60) as resp: open(f'{S}/{name}_cand_{i}.png','wb').write(resp.read())
                print(name,'saved',i,flush=True)
            if not urls: print(name,'done but no urls',out[:800])
            done.add(name)
    if len(done)==len(jobs): break
    time.sleep(15)
print('END',done)
