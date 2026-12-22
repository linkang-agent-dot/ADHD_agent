# -*- coding: utf-8 -*-
"""x3_media_batch_poll.py -- 批量轮询 x3-media 已提交任务（worker 交回 pending_poll 后用）
用法: set PYTHONIOENCODING=utf-8 & python x3_media_batch_poll.py <task_id1,task_id2,...>
读 ~/.claude/skills/x3-media/state/tasks/<id>.json 的 params._grfal_task_id，已落盘跳过、无 gid 报「未提交」，其余并发调 poll_grfal.py。
☠ Windows 控制台 GBK：poll_grfal 输出含 ✔，不设 PYTHONIOENCODING=utf-8 会在打印时崩、后续轮询全断（2026-11-10 阿米娜五语片实踩）。
"""
import sys
try: sys.stdout.reconfigure(encoding='utf-8',errors='replace')
except Exception: pass
import json,os,subprocess,sys,glob
T=os.path.expanduser(r"~\.claude\skills\x3-media\state\tasks")
ids=sys.argv[1].split(",")
POLL=os.path.expanduser(r"~\.claude\skills\x3-media\scripts\poll_grfal.py")
procs=[]
for t in ids:
    d=json.load(open(os.path.join(T,t+".json"),encoding="utf-8")); p=d["params"]; g=p.get("_grfal_task_id")
    out=os.path.join(p["output_dir"],p["output_filename"])
    if os.path.exists(out): print(t,"已落盘"); continue
    if not g: print(t,"未提交(无gid)"); continue
    procs.append((t,subprocess.Popen([sys.executable,POLL,g,p["output_dir"],p["output_filename"],"80"],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")))
for t,pr in procs:
    o=pr.communicate()[0].strip().splitlines(); print(t,(o[-1] if o else "")[:160])
