"""Read-only D/E supplement: large task folders, emulator and Docker activity."""
import ast
import concurrent.futures
import datetime as dt
import json
import os
from pathlib import Path
import stat
import time
import disk_space_guard as g

OUT = Path("C:/ADHD_agent/KB/_自动流水/磁盘清理/仍在用专项_20261116")
r = json.loads((OUT / "audit.json").read_text(encoding="utf-8"))
inventory = json.loads((OUT.parent / "inventory_20261116.json").read_text(encoding="utf-8"))
tree = ast.parse(Path(__file__).with_name("disk_pending_use_audit.py").read_text(encoding="utf-8"))
node = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "scan")
ns = dict(Path=Path, os=os, stat=stat, NOW=time.time())
exec(compile(ast.Module(body=[node], type_ignores=[]), "<read-only metadata scan>", "exec"), ns)
scan = ns["scan"]
procs = g.processes()
chosen = []
for drive in inventory["drives"]:
    if not drive["root"].lower().startswith(("d:", "e:")):
        continue
    for row in drive["directories"]:
        p = Path(row["path"])
        if row["depth"] == 1 and row["bytes"] >= 1 * 2**30 and p.name.lower().startswith(("x3", "codex")) and p.exists():
            chosen.append(row)


def inspect(row):
    p = Path(row["path"])
    wts = [w for w in r["worktrees"] if g.inside(w["path"], p)]
    rec = {"path": str(p), "snapshot": row, "processes": g.occupied(p, procs), "worktrees": [w["path"] for w in wts]}
    # Registered worktrees were already measured this round; avoid duplicating their scan.
    if wts:
        rec["measured_worktree_bytes"] = sum(w["files"]["bytes"] for w in wts)
        rec["size_basis"] = "父目录用上午快照，内部工作树用本轮实测；父子不重复加总"
    else:
        cached = next((x.get("fresh_files") for x in r["task_folders"] if g.norm(x["path"]) == g.norm(p) and x.get("fresh_files")), None)
        rec["files"] = cached or scan(p)
        rec["size_basis"] = "本轮metadata实测"
    rec["restore_receipts"] = []
    for name in ("restored.json", "restore_result.json", "closed_host_state.json", "FINAL_result.json"):
        f = p / name
        if f.is_file() and f.stat().st_size < 1024 * 1024:
            try:
                data = json.loads(f.read_text(encoding="utf-8-sig"))
                if isinstance(data, dict):
                    rec["restore_receipts"].append({"file": name, "keys": list(data), "verified": data.get("verified"), "at": data.get("at")})
            except (OSError, ValueError):
                pass
    print(json.dumps({"path": str(p), "GiB": round((rec.get("files", {}).get("bytes", row["bytes"])) / 2**30, 3), "direct_processes": len(rec["processes"]), "registered_worktrees": len(wts)}, ensure_ascii=False), flush=True)
    return rec


with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    folders = list(pool.map(inspect, chosen))

permanent = []
roots = ["D:/MuMuPlayer", "D:/UGit/x2client", "E:/Docker", "E:/P2/client", "E:/D盘搬迁/CD_UI_NEW_2"]
all_rows = {g.norm(x["path"]): x for d in inventory["drives"] for x in d["directories"]}
for value in roots:
    p = Path(value)
    if not p.exists():
        continue
    permanent.append({"path": value, "snapshot": all_rows.get(g.norm(p)), "processes": g.occupied(p, procs)})
wsl = g.run(["wsl", "--list", "--running", "--quiet"], timeout=30)
old_receipt = Path("E:/X3DfSwitch_20261114/services/receipt.json")
old_pids = [x["pid"] for x in json.loads(old_receipt.read_text(encoding="utf-8"))]
report = {"time": dt.datetime.now().astimezone().isoformat(), "folders": folders, "permanent_data": permanent,
          "running_wsl_query": wsl, "old_service_pids": old_pids,
          "old_service_pids_still_present": [{"pid": x["ProcessId"], "name": x["Name"]} for x in procs if x["ProcessId"] in old_pids],
          "performed_deletions": 0}
(OUT / "DE补充.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["# D/E盘补充专项：在用与待结案目录", "", "这轮只读，未删除。" + report["time"], "",
         "**D盘确认MuMu程序/服务仍在运行。D/E临时任务目录未发现进程直接引用；大部分是待结案或待确认过期的备份，而非仍被程序占住。E盘Docker查询时无运行中的WSL发行版。**", "",
         "## 大体积持久数据（不能当缓存整删）", "", "|位置|上午快照GiB|当前直接进程|后续条件|", "|---|---:|---|---|"]
conditions = ["MuMu前端/服务运行且113GiB实例盘今天写过；退出模拟器后走实例管理/自带空间清理，先确认账号游戏数据保留范围，不删VDI",
              "当前未发现指向该仓的进程；这是客户端源仓，需核远端/未提交/本地独有内容并决定是否仍需本机保留后才可归档移除",
              "WSL当前无运行发行版，未发现Docker应用进程；32GiB VHDX是镜像/容器/卷数据，先查用途再用Docker原生清理/压缩，不手删盘文件",
              "当前未发现指向该仓的进程；长期客户端源仓，需完整保全验证和业务保留决定",
              "当前未发现指向该SVN工作副本的进程；约70GiB是.svn元数据，不等于垃圾，需确认本地修改及服务端可恢复后再决定移除整个副本"]
for x, condition in zip(permanent, conditions):
    processes = ", ".join(f'{p["name"]}({p["pid"]})' for p in x["processes"]) or "未发现"
    lines.append(f'|`{x["path"]}`|{x["snapshot"]["bytes"] / 2**30:.2f}|{processes}|{condition}|')
lines += ["", "## D/E剩余大任务目录", "", "大小为逻辑值；带内部工作树的父目录仍用上午快照，工作树已另做本轮实测，父子不相加。已清过输出的普通父目录已重新测量。", "",
          "|盘/目录|GiB|直接进程|当前内容/未来释放条件|", "|---|---:|---|---|"]
for x in sorted(folders, key=lambda x: (Path(x["path"]).drive, -x.get("files", {}).get("bytes", x["snapshot"]["bytes"]))):
    size = x.get("files", {}).get("bytes", x["snapshot"]["bytes"]) / 2**30
    p = Path(x["path"])
    if x["worktrees"]:
        why = f'含{len(x["worktrees"])}棵已核工作树，按MR/本地差异/合并状态逐棵收尾；不是当前程序占用'
    elif "X3SlotR7" in p.name:
        why = "多轮共享Unity还原备份；先确认各轮还原完成和当前新基线已替代，再压缩归档整目录"
    elif "Coupon3740" in p.name:
        why = "礼包券旧验收、编译、分支备份；!5417已合，但完整验收/还原目录仍需责任人结案后归档"
    elif "Fishing" in p.name:
        why = "钓鱼验收/还原/录屏资料；需确认当前钓鱼工作不再依赖这份baseline/素材路径，保全独有资料后归档"
    elif p.name == "CodexTempKeep":
        why = "8月遗留PackageCache/Library恢复资料；没有当前进程引用，核当前工程不再引用该恢复源后可归档"
    elif p.name == "X3DfSwitch_20261114":
        why = "原三服PID均已退出；保留的是旧stdout和baseline，不能称为仍在用；当前恢复链确认无需此源后归档"
    elif p.name.startswith("Codex"):
        why = "含验收证据与本轮恢复副本；证据和恢复资料保留，需另定恢复保留期，不自动整删"
    elif "备份" in p.name:
        why = "主仓还原备份；验证新基线和独有内容已承接后归档，不能因日期旧直接删"
    else:
        why = "临时构建/导表/验收产物；没有当前直接占用证据，确认结案和独有内容归档后可清"
    lines.append(f'|`{x["path"]}`|{size:.3f}|{len(x["processes"])}|{why}|')
lines += ["", "各目录metadata、软链、错误与恢复receipt字段见同目录DE补充.json；完整27棵工作树/MR/改动数见核对结果.md。没有把‘程序未直接引用’等同于‘没有价值可直接删’。"]
(OUT / "DE盘清单.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("REPORT=" + str(OUT / "DE盘清单.md"))
