# -*- coding: utf-8 -*-
"""线上节日监控的健康检查（只读）。给项目工作台看板和管线用。
查四件事：①两个计划任务有没有按时跑、网页多久没更新 ②累充白名单里有没有礼包没归到模块（会掉进「其他节日礼包」）
③本周/下周要开的活动，礼包有没有进白名单 ④BUG 汇总的确证单数。
用法：python -X utf8 _festmon_health.py [节日脚本名，默认 x3_xmas_daily]
输出：<OUTPUT_DIR>\\_monitor_health.json；有问题时 issues 非空。"""
import importlib, json, os, subprocess, sys, time, datetime as dt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
mod_name = sys.argv[1] if len(sys.argv) > 1 else "x3_xmas_daily"
M = importlib.import_module(mod_name)
TASKS = {"x3_xmas_daily": ["ClaudeX3XmasMonitor", "ClaudeX3FestivalMonitor"]}.get(mod_name, ["ClaudeX3FestivalMonitor"])
now = dt.datetime.now()
issues, out = [], {"festival": M.FESTIVAL_NAME, "script": mod_name, "checked_at": now.strftime("%Y-%m-%d %H:%M")}

# ① 计划任务 + 网页新鲜度
tasks = []
for t in TASKS:
    ps = (f"$t=Get-ScheduledTask -TaskName '{t}' -ErrorAction SilentlyContinue; if($t){{$i=$t|Get-ScheduledTaskInfo;"
          f"'{{0}}|{{1}}|{{2}}|{{3}}' -f $t.State,$i.LastRunTime.ToString('yyyy-MM-dd HH:mm'),$i.LastTaskResult,$i.NextRunTime.ToString('yyyy-MM-dd HH:mm')}}")
    r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
    if not r:
        tasks.append({"name": t, "state": "缺失"}); issues.append(f"计划任务 {t} 不存在"); continue
    st, last, rc, nxt = r.split("|")
    tasks.append({"name": t, "state": st, "last": last, "rc": rc, "next": nxt})
    if rc not in ("0", "267009"): issues.append(f"计划任务 {t} 上次退出码 {rc}")
    if st == "Disabled": issues.append(f"计划任务 {t} 已停用")
out["tasks"] = tasks
latest = os.path.join(M.OUTPUT_DIR, f"X3{M.FESTIVAL_NAME}日报_latest.html")
if os.path.exists(latest):
    age_h = (time.time() - os.path.getmtime(latest)) / 3600
    out["page"] = {"path": latest, "updated": dt.datetime.fromtimestamp(os.path.getmtime(latest)).strftime("%Y-%m-%d %H:%M"), "age_h": round(age_h, 1)}
    end = dt.datetime.strptime(M.FESTIVAL_END_TS, "%Y-%m-%d %H:%M:%S")
    if age_h > 2.5 and now < end + dt.timedelta(days=1):
        issues.append(f"网页 {age_h:.1f} 小时没更新（应每小时更新）")
else:
    out["page"] = None; issues.append("最新网页不存在")

# ② 白名单礼包归模块
try:
    ids, pm = M.load_festival_packs()
    prows = M._gd_tsv_rows("Pack__Pack.tsv")
    names = {r[0]: (r[1] if len(r) > 1 else "") for r in prows if r and r[0].isdigit()}
    unm = [p for p in ids if pm.get(p) == M.HW_UNMAPPED_MODULE]
    out["packs"] = {"total": len(ids), "unmapped": len(unm), "unmapped_list": [[p, names.get(p, "")[:40]] for p in unm[:60]]}
    if unm: issues.append(f"白名单有 {len(unm)} 个礼包没归到模块（收入会算进「其他节日礼包」）")
    # 映射里有、白名单里却没有的（下架或漏进白名单）
    extra = [p for p in M.XM_OVERRIDE if p not in ids] if hasattr(M, "XM_OVERRIDE") else []
    out["packs"]["mapped_not_in_whitelist"] = len(extra)
except Exception as e:
    out["packs"] = None; issues.append(f"读配置失败：{e}")

# ③ 近两周排期里的活动（看板缓存）
try:
    cache = json.load(open(r"C:\ADHD_agent\KB\产出-工具与可视化\项目工作台\cache.json", encoding="utf-8"))
    soon = []
    for k, v in (cache.get("plans") or {}).items():
        if M.FESTIVAL_NAME[:2] not in k and "圣夜" not in k: continue
        s = str(v)[:10]
        try:
            d0 = dt.datetime.strptime(s, "%Y-%m-%d")
        except Exception:
            continue
        if now - dt.timedelta(days=1) <= d0 <= now + dt.timedelta(days=8): soon.append([k.split(" / ")[-1], str(v)])
    out["upcoming"] = soon
except Exception:
    out["upcoming"] = []

# ④ BUG
try:
    bc = json.load(open(os.path.join(HERE, "_xmas_bug_cache.json"), encoding="utf-8"))
    out["bugs"] = {k: bc.get(k) for k in ("t1", "t2", "fetched_at") if k in bc} or {"raw_keys": list(bc)[:8]}
except Exception:
    out["bugs"] = None

out["issues"] = issues
out["ok"] = not issues
p = os.path.join(M.OUTPUT_DIR, "_monitor_health.json")
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: out[k] for k in ("ok", "issues")}, ensure_ascii=False))
print("unmapped:", (out.get("packs") or {}).get("unmapped_list", [])[:40])
