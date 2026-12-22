"""Render the read-only pending-use audit without another directory scan."""
import datetime as dt
import json
from pathlib import Path

OUT = Path("C:/ADHD_agent/KB/_自动流水/磁盘清理/仍在用专项_20261116")
r = json.loads((OUT / "audit.json").read_text(encoding="utf-8"))
wts = {x["path"]: x for x in r["worktrees"]}
eligible_names = ["C:\\x3p-wt-d1-5509-df", "D:\\X3Merge_df2dev_20261111\\wt",
                  "D:\\X3Worktrees\\bf-flashsale-p2-20261103", "C:\\x3p-wt-bf-coupon-3740-df-20261109"]
eligible = [wts[p] for p in eligible_names]
summary = {"time": r["time"], "performed_deletions": 0,
           "directly_occupied_worktrees": sum(bool(w["processes"]) for w in r["worktrees"]),
           "inspected_worktrees": len(r["worktrees"]), "gitlab_api": r["gitlab_api"],
           "idle_next_candidates": [{"path": x["path"], "bytes": x["files"]["bytes"]} for x in eligible],
           "idle_candidate_logical_GiB": round(sum(x["files"]["bytes"] for x in eligible) / 2**30, 3),
           "auto_cleanup_gap": "Claude temp uses hash project directories; legacy disk_auto_purge only scans claude/C--Users-linkang"}
(OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
lines = ["# 后续清理项 · 当前使用证据专项核对", "", "核对时间：" + r["time"], "",
         "受众关心：哪些内容确实仍在用、哪些只是未收尾，以及释放条件和后续可清规模。", "",
         "**这轮只读，未删除文件。27棵剩余工作树均未发现进程直接引用；不能把未提交、软链或未结案一概叫作在用。** GitLab API已从约定用户环境加载并验证HTTP200，MR状态为本轮查询。", "",
         "## 确实在用或仍活跃的可重建内容", "", "|位置|当前逻辑GiB|使用证据|后续释放条件|", "|---|---:|---|---|"]
for x in r["special_caches"]:
    p, size = x["path"], x["files"]["bytes"] / 2**30
    if p.endswith("/Library"):
        evidence = "Unity.exe PID9072使用该client；SpriteAtlasDatabase在10:50继续写入"
    elif "/uv/" in p:
        evidence = "mcp-for-unity.exe PID28376及Python PID4488/19312从缓存目录运行；uv/uvx也在运行"
    elif p.endswith("/Temp"):
        evidence = "Claude活动任务输出10:53仍在写；另有浏览器/终端等进程使用Temp。2.41GiB是整个Temp逻辑值，并非全可删"
    else:
        evidence = "Unity包缓存10:02有写入；未获得该目录当前进程直接占用证据，单独列作近期使用"
    lines.append(f'|`{p}`|{size:.3f}|{evidence}|{x["release_condition"]}|')
lines += ["", "Library/uv也不是整目录的体积都能直接算收益；需在对应服务释放后，用原生工具/维护流程评估可重建或无用部分。Temp扫描有1项访问失败、16个重解析点未跟随，不把未知部分算收益。", "",
          "## 已闲置的下一批候选，约5.83GiB，不属于进程忙占用", "", "|目录|GiB|闭环证据|还差什么|", "|---|---:|---|---|"]
why = [
    ("!5572 merged，MR源SHA与本地HEAD一致，工作区干净", "含8处服务端软链；保全ignored与链接映射，核目标后再移除，禁止跟随软链删共享目标"),
    ("!5446 merged，源SHA与本地HEAD一致，工作区干净", "含服务端软链和资源链接；按同样链接保全流程处理"),
    ("!4996 merged，源SHA与本地HEAD一致，无业务差异", "4个本机hook差异需先归档处理，再走干净树普通移除；不强删"),
    ("!5417 merged，源SHA与本地HEAD一致", "仅6个未跟踪的临时导表proto/C#文件，先保全这些和ignored，再移除"),
]
for x, (proof, condition) in zip(eligible, why):
    lines.append(f'|`{x["path"]}`|{x["files"]["bytes"] / 2**30:.3f}|{proof}|{condition}|')
lines += ["", "这里给的是目录逻辑上限；备份ignored后实际释放要扣除保留副本。不能按候选量宣称已经回收。", "",
          "## 没有直接占用证据，但确有未收尾事项", "",
          "- `C:\\x3p-wt-d1-elina-master`约1.275GiB：!5571已合，但本地HEAD与MR源SHA不同，必须先比对额外提交，不直接按MR已合判可删；另有服务端软链。",
          "- `C:\\x3p-wt-regatta-tier`约1.017GiB：24项差异，含6张TSV及导表日志；`C:\\x3p-wt-regatta-ui`还留3个客户端C#修改。需确认这些修改的承接位置。",
          "- `D:\\X3Merge_df2dev_20261111\\fresh`约0.944GiB：MERGE_HEAD仍存在、556项差异，属于未结束合并状态。",
          "- `D:\\x3p-wt-e9-elina-legend-20261113`约0.945GiB：!5563仍opened，尚未结案；不是当前进程占用。",
          "- 两棵E盘钓鱼工作树的!5532/!5516虽已合，但本地分别仍有Reward.tsv差异与2319项残留、17项ProtoGen/i18n变化；先保全和确认承接。",
          "- 其余源码、配置、资源或演练分支差异逐棵见下表；没有把大量差异自动当作垃圾或真实新增业务。", "",
          "## E盘旧服务目录的澄清", "",
          "`E:\\X3DfSwitch_20261114`约3.359GiB，最近写入是09:47的旧GameServer stdout。原启动receipt里的PID52160/41496/30752均已不在；当前三服PID3724/14084/30880在C盘运行。因此这份旧服务日志/备份不能仅凭今天写过就标为仍在用。待确认当前恢复链已不依赖旧baseline后，可归档这份目录；本轮未删除。", "",
          "## 自动规则漏项：Claude新临时目录", "",
          "当前目录是`%TEMP%\\claude\\0f011dc563f1abbd`、`9519414f725d5b3e`等哈希项目目录；活跃会话的tasks输出仍在写。旧`disk_auto_purge.py`第26行只设`claude/C--Users-linkang`，本机这一路径已不存在，**新哈希目录的48小时闲置回收没有覆盖**。", "",
          "后续需补哈希目录发现，同时继续用会话JSONL和全部子项最近写入判闲，不能只看目录mtime；活跃会话整目录仍保留。这轮是只读核对，未修改清理脚本。", "",
          "## 27棵剩余工作树台账", "", "|目录|GiB|进程引用|差异(业务/hook)|中间态|MR状态|", "|---|---:|---|---|---|---|"]
for w in r["worktrees"]:
    mr = w.get("mrs")
    mr_text = ", ".join("!" + str(m["iid"]) + " " + str(m["state"]) for m in mr) if isinstance(mr, list) else "未匹配/未核"
    lines.append(f'|`{w["path"]}`|{w["files"]["bytes"] / 2**30:.3f}|{len(w["processes"])}|{len(w["business_changes"])}/{len(w["hook_changes"])}|{", ".join(w["midstate"]) or "无"}|{mr_text or "未匹配"}|')
lines += ["", "## 不列为后续整目录删除", "",
          "主仓源码/素材、ADHD_agent知识库和两份Git对象库是持久内容，不是临时目录；只能另行评估Git维护/去重/冷热存储。上午快照中的Git体积不能当成可回收量。本轮未重跑耗时的LFS全引用预览，也没有执行GC。", "",
          "机器证据同目录audit.json、summary.json。task_folders里的部分体积复用09:56快照，已经清过输出的父目录不按旧大小计算本轮候选；上面工作树和四类缓存均为本轮新鲜扫描。"]
(OUT / "核对结果.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False))
