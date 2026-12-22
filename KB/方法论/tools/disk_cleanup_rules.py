# -*- coding: utf-8 -*-
"""disk_cleanup.py 的规则表。改规则只改这里，不用动引擎代码。

三档：auto = 可直接删（`disk_cleanup.py auto --execute` 才会真删）
      confirm = 需确认（只进清单，给用户勾）
      keep = 保留（列出来说明为什么不动）

全局保护（任何规则都先过这一层，命中即 keep）：见 PROTECT。
规则来源：memory reference_x3_worktree_cleanup / reference_disk_migration_20260713 /
feedback_recording_drafts_on_d / feedback_recording_drafts_on_d，以及 2026-11-17 三轮人工清理。
"""
import os

HOME = os.path.expanduser("~")
TEMP = os.environ.get("TEMP") or os.path.join(HOME, r"AppData\Local\Temp")
TODAY_FMT = "%Y%m%d"          # 名字/分支里带今天日期 → 保留

# ---------------------------------------------------------------- 预警线（GB）
THRESHOLDS_GB = {"C:": 15, "D:": 20, "E:": 20}
ALERT_TOP_N = 10
C_MEDIA_ALERT_GB = 1.0        # C 盘上检测到的录屏/拆帧超过这个量，即使盘没到线也报

# ---------------------------------------------------------------- 全局保护
PROTECT = {
    "recent_days": 2,                 # 目录内最新文件 / git HEAD / reflog 2 天内有写入 → 保留
    "active_session_hours": 6,        # jsonl 6 小时内有写入的会话算活跃
    "session_tail_bytes": 2_000_000,  # 只读活跃会话 jsonl 末尾这么多字节找路径
    "broad_session_max_units": 30,    # 一个会话的操作里提到 >30 个候选单位 = 盘点/清理类会话，忽略它的路径
    "session_roots": [                # 活跃会话 jsonl 所在根（Claude + Codex）
        os.path.join(HOME, r".claude\projects"),
        os.path.join(HOME, r".codex\sessions"),
    ],
    # 共享 Unity 归属文件：current_*/request/backup/receipt 等「当前态」字段 + 2 天内的条目里出现的路径一律保留
    "owner_files": [
        r"C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\海妖拼图_20261030\共享Unity_20261102.json",
    ],
    "owner_always_keys_regex": r"^(current_|request$|backup$|receipt$|runtime_config_source$|evidence$|pending$|last_observed_editor$)",
    # 永不触碰（自身、祖先、子孙都不动）
    "never_touch": [
        r"C:\x3-project", r"C:\ADHD_agent", r"C:\Windows", r"C:\Program Files", r"C:\Program Files (x86)",
        os.path.join(HOME, r".claude\projects\C--Users-linkang\memory"),
        r"D:\UGit", r"D:\MuMuPlayer", r"D:\DingTalkAppData", r"D:\ADHD_agent_冷存", r"D:\Tools", r"D:\SteamLibrary",
        r"E:\P2", r"E:\D盘搬迁", r"E:\C盘搬迁", r"E:\Docker",
        r"E:\x3-lfs-store",  # x3-project 主仓 LFS 存储，删了主仓拉不到 LFS 资源（2026-12-07 加）
        r"D:\CodexEvidence\AutoCleanupRecovery", r"E:\CodexWorktreeEvidence\AutoCleanupRecovery",    ],
    # 名字像备份/回滚/冻结现场的：最多到「需确认」，绝不自动删
    "confirm_name_regex": r"(?i)(备份|backup|rollback|freeze|inflight|recovery|keep)",
}

# 安全删除只允许落在这些根下面（且路径深度 ≥ 2 层）
DELETE_ALLOWED_ROOTS = [
    "D:\\", "E:\\", TEMP, r"C:\x3p-wt-", os.path.join(HOME, r".config\superpowers\worktrees"),
]

# ---------------------------------------------------------------- 规则
X3_REPO = r"C:\x3-project"
GITLAB = {"api": "https://git.tap4fun.com/api/v4", "project": 2859, "token_env": "GITLAB_TAP4FUN_TOKEN"}
HOOK_NOISE_REGEX = r"^(\.githooks/|git-hooks/|\.merge_file_)"   # install_hooks 改的，不算真改动

RULES = [
    # ① 旧会话 jsonl：搬到 D 盘归档（不删），归档再删由用户定
    {"id": "claude_jsonl", "kind": "claude_jsonl", "tier": "auto",
     "desc": "~/.claude/projects 下 >7 天没写入的会话 jsonl + 同名 tool-results 目录 → 搬 D 盘归档",
     "root": os.path.join(HOME, r".claude\projects"), "idle_days": 7,
     "archive_to": r"D:\_claude_archive\projects"},

    # ② Claude 后台任务/ scratchpad 目录：%TEMP%\claude\<hash>\<会话id>
    {"id": "claude_temp_session", "kind": "claude_temp_sessions", "tier": "auto",
     "desc": "%TEMP%\\claude\\<hash>\\<会话> 闲置 >48h 整目录删（判闲=目录内最新文件 / 会话 jsonl 取最新）",
     "root": os.path.join(TEMP, "claude"), "idle_hours": 48,
     "skip_regex": r"^(bash-edit-diff|fswatch-probe-.*)$",
     # 活会话里的拆帧目录：图片 ≥20 张的目录里 >3 天的 jpg/png 删掉
     "frame_dir_min_images": 20, "frame_days": 3},

    # ③ Agent 过程目录（D:/E: 根下 + 几个容器目录下）
    {"id": "agent_process_dir", "kind": "process_dirs",
     "desc": "D:/E: 根下 X3*/x3_*/Codex*/tmp_* 等 agent 过程目录，及 X3Export/CodexEvidence/X3Worktrees 下的非 worktree 子目录",
     "top_roots": ["D:\\", "E:\\"],
     "top_name_regex": r"(?i)^(x3|codex|tmp_|gui[-_]sop|wt_backup|fishing)",
     # 这些顶层目录是「容器」：不整体判，改为逐个子目录判
     "containers": [r"D:\X3Export", r"E:\X3Export", r"D:\CodexEvidence", r"E:\CodexWorktreeEvidence",
                    r"D:\X3Worktrees", r"D:\x3wt", r"E:\X3Worktrees"],
     "idle_days_auto": 3,            # 最新文件 >3 天 → 可直接删；2~3 天 → 需确认；<2 天 → 保留
     "nested_git_tier": "confirm"},  # 目录里有非登记的 .git（独立 clone / 孤儿 worktree）→ 需确认

    # ④ x3-project 登记的 worktree（任何盘）
    {"id": "x3_worktree", "kind": "worktrees", "repo": X3_REPO,
     "desc": "x3-project worktree：干净(忽略 .githooks)+无中间态+无未推提交+MR 已合/已关(或内容全在远端)+闲置 ≥2 天 → git worktree remove",
     "idle_days_auto": 2,
     "orphan_roots": [os.path.join(HOME, r".config\superpowers\worktrees")]},

    # ⑤ 录屏过程稿：raw/tmp 片段目录
    {"id": "rec_raw_tmp", "kind": "rec_dirs", "tier": "auto",
     "desc": "D:\\KB_录屏过程稿 下 raw*/tmp* 片段目录，最新文件 >3 天 → 整目录删（成片不在这类目录）",
     "root": r"D:\KB_录屏过程稿", "dir_regex": r"(?i)^(raw|tmp)([_-].*)?$|^tmp_", "idle_days": 3,
     "confirm_dir_regex": r"(?i)^(backup|staged)$",   # 灌本地服前的 ProtoGen 备份：需确认
     "skip_regex": r"^_桌面审片$"},
    # ⑥ 录屏过程稿：拆帧图片（沿用 ClaudeDiskAutoPurge 规则）
    {"id": "rec_frames", "kind": "rec_frames", "tier": "auto",
     "desc": "D:\\KB_录屏过程稿 下 >3 天的 jpg/png（拆帧、评审截图帧），mp4 等成品不动",
     "root": r"D:\KB_录屏过程稿", "days": 3, "ext": [".jpg", ".jpeg", ".png"],
     # 11-26 护栏：美术源图/交付对比图不是帧。路径段命中 skip → 不报；<min_images 张且目录名不像拆帧 → 降需确认
     "skip_seg_regex": r"(?i)^(sources?|_桌面审片|refs?|reference|参考|定稿|final)$",
     "frame_dir_regex": r"(?i)(frame|帧|shot|_shots|raw|tmp)", "min_images": 20},

    # ⑦ 写到 C 盘的录屏/拆帧：只报不动，给出 D 盘同名目的地
    {"id": "c_media", "kind": "c_media", "tier": "confirm",
     "desc": "C 盘上的录屏/拆帧（图片 ≥20 张的目录、≥50MB 的视频）→ 建议搬 D:\\KB_录屏过程稿 同名路径",
     "roots": {r"C:\ADHD_agent\KB": r"D:\KB_录屏过程稿",
               os.path.join(HOME, "Desktop"): r"D:\KB_录屏过程稿\_桌面审片",
               os.path.join(HOME, "Videos"): r"D:\KB_录屏过程稿\_C盘搬来\Videos",
               os.path.join(HOME, "Downloads"): r"D:\KB_录屏过程稿\_C盘搬来\Downloads"},
     "scan_active_scratchpads": True,     # 活跃会话 scratchpad 里的帧也报（闲置的会被②删）
     "min_images": 20, "min_video_mb": 50,   # 一个目录里视频合计 ≥50MB 才报
     # 这些根下任何视频都算过程稿（桌面/Videos/会话 scratchpad）；KB/Downloads 里只认「目录名像录屏」的
     "any_video_roots": [os.path.join(HOME, "Desktop"), os.path.join(HOME, "Videos"), os.path.join(TEMP, "claude")],
     # 「像录屏过程稿」的判据（KB 里大量美术交付图，只看张数会误报）：目录名像录屏，或 ≥60% 图片是连号帧文件名。
     # 视频只在「目录名像录屏」时才算过程稿（KB 里的成片 mp4 不报）。
     "rec_dir_regex": r"(?i)(录屏|拆帧|frames?|(^|[_-])rec([_\d]|$)|take\d|flow[A-Z]|raw_t\d|review_out)",
     "frame_name_regex": r"(?i)^(frame|f)?[_-]?\d{3,}\.(jpe?g|png)$",
     "frame_name_min_ratio": 0.6,
     "time_budget_s": 120},

    # ⑧ 本地灌配置/改 tsv 前的备份
    {"id": "protogen_bak", "kind": "keep_newest", "tier": "auto",
     "desc": "%TEMP%\\x3_protogen_bak 只留最新 5 份", "root": os.path.join(TEMP, "x3_protogen_bak"), "keep": 5},
    {"id": "cfg_bak", "kind": "glob_age", "tier": "auto",
     "desc": "%TEMP%\\x3_cfg_bak_* >2 天", "root": TEMP, "name_regex": r"^x3_cfg_bak_", "idle_days": 2},

    # ⑨ 老归档：D:\_claude_archive* 超过 30 天 → 需确认（删了查不回历史会话）
    {"id": "claude_archive_old", "kind": "glob_age", "tier": "confirm",
     "desc": "D 盘旧会话归档 >30 天（删了查不回历史会话）", "root": "D:\\", "name_regex": r"^_claude_archive",
     "idle_days": 30},
]

# ---------------------------------------------------------------- 只给建议的大项（不扫体积，手动核）
MANUAL_HINTS = [
    # E:\P2 用户 2026-12-08 明确：别清，也别再建议（已在 never_touch）
    ("E:\\pagefile.sys", "系统托管 ~35G，峰值只用 ~12G；改自定义上限 16~24G 重启后回收 10~18G"),
    ("D:\\UGit\\x2client", "`git lfs prune --dry-run` 估 3~4G"),
    ("E:\\D盘搬迁\\CD_UI_NEW_2\\.svn", "~70G pristine，可 `svn cleanup --vacuum-pristines`，别手删"),
    ("D:\\MuMuPlayer", "只能在 MuMu 多开器 GUI 里磁盘瘦身"),
    ("C:\\x3-project\\.git\\lfs", "`git lfs prune --verify-remote --dry-run` 先看量；盘满时别跑 gc"),
    ("~\\.codex\\sessions", "按月 robocopy 到 E:\\C盘搬迁\\home\\.codex\\sessions + junction（11-02/11-04 做过）"),
]

REPORT_DIR = r"C:\ADHD_agent\KB\_自动流水\磁盘清理\统一入口"
DINGTALK_SCRIPT = r"C:\ADHD_agent\KB\方法论\tools\x3_dingtalk_report.py"
SCAN_REUSE_HOURS = 3     # report 子命令复用多新的 scan 结果
