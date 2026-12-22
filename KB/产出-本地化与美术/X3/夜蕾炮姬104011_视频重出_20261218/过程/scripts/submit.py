# -*- coding: utf-8 -*-
"""提交一个 seadance25 首尾帧锁生成任务。每个任务独立子目录、params 按任务名落盘；提交前打印 prompt 前 120 字核对。
用法: python submit.py <name> <prompt.txt> <首帧.png> <aspect> <duration>"""
import sys, json, os, re, subprocess, shutil, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
name, pf, ff, ar, dur = sys.argv[1:6]
OUT = r"C:/ADHD_agent/KB/产出-本地化与美术/X3/夜蕾炮姬104011_视频重出_20261218/过程"
SCR = r"C:/Users/linkang/AppData/Local/Temp/claude/s/392546827123/scratchpad/tasks"
d = os.path.join(SCR, name); os.makedirs(d, exist_ok=True)
prompt = open(pf, encoding="utf-8").read().strip()
ref = os.path.join(d, f"ff_{name}.png"); shutil.copy(ff, ref)
params = dict(prompt=prompt, model="seadance25", ref_types="首帧图像,尾帧图像", aspect_ratio=ar,
              duration=int(dur), resolution="1080p", skip_prompt_enhance=True)
pj = os.path.join(d, f"params_{name}.json"); json.dump(params, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"[{name}] prompt[:120] = {prompt[:120]}")
i = prompt.find("Action"); i = i if i >= 0 else prompt.find("Almost"); print(f"[{name}] 动作段 = {prompt[i:i+120]}")
print(f"[{name}] ref = {os.path.basename(ref)}  ar={ar} dur={dur}")
r = subprocess.run([sys.executable, r"C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py", "--tool", "generate_video",
                    "--params-file" if False else "--params", json.dumps(params, ensure_ascii=False),
                    "--file", f"reference_images={ref}", "--file", f"reference_images={ref}", "--submit-only"],
                   capture_output=True)
txt = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
open(os.path.join(d, f"submit_{name}.log"), "w", encoding="utf-8").write(txt)
m = re.search(r"(generate_video_[0-9a-f]+_\d+)", txt)
tid = m.group(1) if m else None
print(f"[{name}] task_id = {tid}")
if not tid: print(txt[-1500:])
with open(os.path.join(OUT, "tasks.jsonl"), "a", encoding="utf-8") as fo:
    fo.write(json.dumps(dict(name=name, task_id=tid, time=datetime.datetime.now().isoformat(timespec="seconds"), prompt=prompt, params_file=pj), ensure_ascii=False) + "\n")
