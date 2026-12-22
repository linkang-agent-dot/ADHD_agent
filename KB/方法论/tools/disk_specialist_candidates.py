"""Read-only confirmation-tier report for the 2026-11-20 cleanup specialist."""
import datetime as dt
import json
from pathlib import Path
import time
from disk_cleanup import walk_meta

OUT = Path(r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口")
data = json.loads((OUT / "scan_latest.json").read_text(encoding="utf-8-sig"))
rows = [dict(x) for x in data["candidates"] if x["tier"] == "confirm" and str(x["path"]).startswith(("D:", "E:"))]
for p, owner, suggestion in [
    (r"D:\CodexEvidence\AutoCleanupRecovery", "主仓自动清理恢复备份", "保留；需用户明确批准才能处理"),
    (r"D:\_claude_archive", "Claude历史会话归档", "保留；可另批迁移/删旧归档"),
]:
    path = Path(p)
    if path.is_dir() and not any(x["path"].lower() == p.lower() for x in rows):
        m = walk_meta(p, deadline=time.time() + 45)
        rows.append({"path": p, "bytes": m["bytes"], "newest": m["newest"],
                     "rule": "explicit_confirmation_only", "reason": suggestion,
                     "owner": owner, "truncated": m["truncated"], "reparse_count": len(m["reparse"])})

lines = ["# 磁盘清理第三档：待 leader 转用户确认", "",
         "受众关心：哪些空间能补足D/E目标、涉及谁的内容、哪些绝对不能动。", "",
         "本清单只读，未删除/移动任何需确认项。体积来自本轮scan；补测的两个保护目录遇junction即跳过，截断则仅为下界。", "",
         "优先建议：若D仍不足10GiB，可先批准下面两项闲置过程目录（合计约0.71GiB）；执行前仍需复核最近写入/占用/链接。", "",
         "- `D:\\X3Export\\coupon-v2-20261117`：约0.46GiB，旧导表输出；本轮仅因闲置未满3天列需确认。",
         "- `D:\\X3AWM`：约0.25GiB，旧AWM过程资料；本轮仅因闲置未满3天列需确认。",
         "- E盘仍不足15GiB时，另外申请 `E:\\X3FishingHitFeedback_20261117`约0.64GiB及 `E:\\X3LocalRestart_20261116`约0.45GiB（两项均因闲置未满3天需确认）。",
         "`D:\\X3_v5_round5`另有约0.18GiB，但实查包含backup/orig，不纳入上述优先删除建议。", "",
         "`D:\\x3wt_parked\\x3p-wt-regatta-tier`（6个未提交TSV）、`D:\\x3wt_parked\\x3p-wt-webactv`（13个未推提交）强制保留；不拿父目录3.82GiB当可删空间。", "",
         "| 路径 | GiB | 最新文件时间 | 归属/负责人 | 建议与理由 |",
         "|---|---:|---|---|---|"]
for r in sorted(rows, key=lambda x: -x["bytes"]):
    newest = dt.datetime.fromtimestamp(r["newest"]).strftime("%Y-%m-%d %H:%M:%S") if r.get("newest") else "未核"
    owner = r.get("owner") or r.get("branch") or "具体认领者待leader核对；类别=" + r.get("rule", "")
    reason = r.get("reason", "").replace("|", " / ")
    suggestion = "保留" if r.get("owner") or any(s in reason for s in ("未提交", "不在任何远端", "worktree", "备份", "恢复")) else "候选删除，须批准后复核"
    lines.append(f'| `{r["path"]}` | {r["bytes"]/2**30:.3f}'+("+" if r.get("truncated") else "")+
                 f' | {newest} | {owner} | {suggestion}；{reason} |')
lines += ["", "永久保护：E:\\x3-lfs-store、C:\\x3-project、D:\\CompetitorRender_fromE及其E盘junction、KB成品、开放MR/未提交/未推worktree、活跃作业、所有宿主/脚本/manifest与最终媒体。", "",
          "已授权操作及30分钟巡检结果：CodexDispatch/reports/01a1f7eb-1d55-7731-937f-cadfe60351f4.md。"]
md = OUT / "specialist_需确认清单_20261120.md"
md.write_text("\n".join(lines) + "\n", encoding="utf-8")
(OUT / "specialist_需确认清单_20261120.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"report": str(md), "items": len(rows), "protected_extra": [r for r in rows if r.get("owner")]}, ensure_ascii=False))
