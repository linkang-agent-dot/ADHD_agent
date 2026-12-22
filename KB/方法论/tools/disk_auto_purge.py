# -*- coding: utf-8 -*-
"""每天自动清 C/D 盘的「过期过程稿」（计划任务 ClaudeDiskAutoPurge 调用）。

只清用户已授权「过期直接删」的几类，规则来源见 memory：
 1. D:\\KB_录屏过程稿 下的 jpg/png（拆帧、评审截图帧），文件 mtime > FRAME_DAYS 天。mp4/webm/gif/fbx 等成品不动。
    （用户 2026-10-28 确认删旧 jpg+png，并要求做成自动；对应 feedback_recording_drafts_on_d）
 2. %TEMP%\\claude\\C--Users-linkang\\<会话id>：
    a. 整个会话闲置 > SESSION_IDLE_H 小时 → 整目录删。判闲 = 目录内最新文件 / 会话 jsonl / 目录本身 三者取最新
       （只看目录 mtime 会误判，10-21 差点删掉 13G 在跑会话的产物）。
    b. 还活着的会话：只删「图片 ≥ 20 张的拆帧目录」里 mtime > FRAME_DAYS 天的图片，散图不动。
 3. %TEMP%\\x3_protogen_bak：本地灌配置前的 ProtoGen 快照，保留最新 PROTOGEN_KEEP 份（每天约攒 1.5G）。
 4. %TEMP%\\x3_cfg_bak_*：改 tsv 前的临时备份，mtime > CFG_BAK_DAYS 天。
 5. 录屏过程稿（REC_ROOTS 全部根）里「整目录闲置 > FRAME_DAYS 天」的一级子目录：删编译 / 运行中间产物
    （INTERMEDIATE_EXT：dll/pdb/exe/bytes/xml/log…），mp4/md/html/json 等成品留在原处。
    （用户 2026-12-17「加一个过程稿监控删除的流程」；起因 E 盘 R2 目录攒了 5.7G 拆帧+编译产物没人管）
 6. agy（Antigravity CLI）对话目录 ~/.gemini/antigravity-cli/brain/<对话id>：整目录闲置 > AGY_IDLE_DAYS 天
    → 删截图 / 录屏 / 编译产物（AGY_MEDIA_EXT），jsonl/txt/json/md 文字记录保留。
    （用户 2026-12-17「对话目录可以精简一下就行」；当天 9.6G 里 6G+ 是 mp4/png/jpg）
    已搬到 D 留 junction 的对话目录照样处理（解析到真实目录再走，不跟进内部链接）。
 规则 1 / 5 共同护栏：
  - 一律不进链接（junction / symlink）：录屏目录里常有指回 X3 worktree 的 junction，
    跟进去会删到工作区源码（12-15 robocopy 事故同型）。
  - PROTECT_NAMES / PROTECT_PREFIX 命中的目录整棵跳过（R3 = 大富翁 demo 源，永不删；产出-* 是成品归档；保留成品 / _自动流水）。
  - _D盘直写 只是分组总目录，往下一层逐个判闲置。

用法：python disk_auto_purge.py [--dry-run]
产出：KB/_自动流水/磁盘清理/磁盘清理_latest.md + 追加日志 purge_log.txt
"""
import os, sys, time, shutil, argparse, datetime

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

REC_ROOT = r"D:\KB_录屏过程稿"
# 12-14 起录屏过程稿一部分搬到了 E，再有一部分从 E 搬回 D（E 上留 junction 指过去）
REC_ROOTS = [REC_ROOT, r"E:\KB_录屏过程稿_fromD", r"D:\E盘搬迁\KB_录屏过程稿_fromD"]
PROTECT_NAMES = ("异族大富翁实机录屏_R3", "保留成品", "_自动流水")   # 子串命中即整棵跳过
PROTECT_PREFIX = ("产出-",)                  # 一级子目录名前缀
CONTAINER_NAMES = ("_D盘直写",)              # 只是分组的总目录：往下一层逐个当过程稿目录看
AGY_BRAIN = os.path.join(os.path.expanduser("~"), ".gemini", "antigravity-cli", "brain")
AGY_IDLE_DAYS = 7
AGY_MEDIA_EXT = (".mp4", ".mov", ".webm", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".wav", ".mp3",
                 ".bytes", ".dll", ".pdb", ".exe", ".log")
INTERMEDIATE_EXT = (".dll", ".pdb", ".exe", ".bytes", ".xml", ".log", ".tmp", ".cache", ".obj")
TEMP = os.environ.get("TEMP") or os.path.expanduser(r"~\AppData\Local\Temp")
SESSION_ROOT = os.path.join(TEMP, "claude", "C--Users-linkang")
JSONL_ROOT = os.path.expanduser(r"~\.claude\projects\C--Users-linkang")
PROTOGEN_BAK = os.path.join(TEMP, "x3_protogen_bak")
OUT_DIR = r"C:\ADHD_agent\KB\_自动流水\磁盘清理"

FRAME_DAYS = 3
SESSION_IDLE_H = 48
PROTOGEN_KEEP = 5
CFG_BAK_DAYS = 2
FRAME_DIR_MIN_IMAGES = 20
IMG_EXT = (".jpg", ".jpeg", ".png")

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()

now = time.time()
stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
stats = {}  # 类别 -> [文件数, 字节]
failures = []  # 删除失败/部分删除不冒充全部成功


def free(drive):
    try:
        return shutil.disk_usage(drive).free / 1024 ** 3
    except OSError:
        return -1


def add(cat, n, b):
    s = stats.setdefault(cat, [0, 0])
    s[0] += n
    s[1] += b


def rm_file(path, cat):
    try:
        size = os.path.getsize(path)
        if not args.dry_run:
            os.remove(path)
        add(cat, 1, size)
    except OSError as exc:
        failures.append((path, str(exc)))


def tree_stat(path):
    """返回 (文件数, 字节, 最新 mtime)。"""
    n = b = 0
    latest = os.path.getmtime(path)
    for dp, _, fs in os.walk(path):
        for f in fs:
            try:
                st = os.stat(os.path.join(dp, f))
            except OSError:
                continue
            n += 1
            b += st.st_size
            latest = max(latest, st.st_mtime)
    return n, b, latest


def rm_tree(path, cat):
    n, b, _ = tree_stat(path)
    if args.dry_run:
        add(cat, n, b)
        return
    try:
        shutil.rmtree(path)
    except OSError as exc:
        failures.append((path, "可能部分删除，未计入成功体积：" + str(exc)))
        return
    if os.path.exists(path):
        failures.append((path, "删除后目录仍存在，未计入成功体积"))
        return
    add(cat, n, b)


def prune_empty_dirs(root):
    if args.dry_run:
        return
    for dp, ds, fs in os.walk(root, topdown=False):
        if dp != root and not os.listdir(dp):
            try:
                os.rmdir(dp)
            except OSError:
                pass


RP_ATTR = 0x400  # FILE_ATTRIBUTE_REPARSE_POINT


def is_link(path):
    try:
        st = os.stat(path, follow_symlinks=False)
    except OSError:
        return True  # 读不到就当链接，宁可不进
    return bool(getattr(st, "st_file_attributes", 0) & RP_ATTR) or os.path.islink(path)


def walk_nolink(root):
    """os.walk 的替身：绝不进 junction / symlink，链接本身也不当文件返回。"""
    stack = [root]
    while stack:
        d = stack.pop()
        try:
            it = list(os.scandir(d))
        except OSError:
            continue
        files = []
        for e in it:
            if is_link(e.path):
                continue
            if e.is_dir(follow_symlinks=False):
                stack.append(e.path)
            else:
                files.append(e.name)
        yield d, files


def protected(name):
    return any(k in name for k in PROTECT_NAMES) or name.startswith(PROTECT_PREFIX)


def rec_subdirs(root):
    """录屏根下可处理的一级子目录（跳过链接与保护目录）。"""
    for name in os.listdir(root):
        p = os.path.join(root, name)
        if not os.path.isdir(p) or is_link(p) or protected(name):
            continue
        if name in CONTAINER_NAMES:
            yield from rec_subdirs(p)
        else:
            yield p


def prune_empty_nolink(root):
    if args.dry_run:
        return
    dirs = [d for d, _ in walk_nolink(root)]
    for d in sorted(dirs, key=len, reverse=True):
        if d != root:
            try:
                if not os.listdir(d):
                    os.rmdir(d)
            except OSError:
                pass


def newest_mtime(root):
    latest = os.path.getmtime(root)
    for dp, fs in walk_nolink(root):
        for f in fs:
            try:
                latest = max(latest, os.path.getmtime(os.path.join(dp, f)))
            except OSError:
                pass
    return latest


before = {"C": free("C:\\"), "D": free("D:\\"), "E": free("E:\\")}

# 1. 录屏过程稿里的旧图（各根；保护目录与链接不进）
# 5. 闲置过程稿目录里的编译 / 运行中间产物
cut = now - FRAME_DAYS * 86400
for root in REC_ROOTS:
    if not os.path.isdir(root) or is_link(root):
        continue
    for sub in rec_subdirs(root):
        idle = newest_mtime(sub) < cut
        for dp, fs in walk_nolink(sub):
            for f in fs:
                p = os.path.join(dp, f)
                low = f.lower()
                try:
                    if low.endswith(IMG_EXT) and os.path.getmtime(p) < cut:
                        rm_file(p, "录屏过程稿旧图")
                    elif idle and low.endswith(INTERMEDIATE_EXT):
                        rm_file(p, "过程稿编译中间产物")
                except OSError:
                    pass
        prune_empty_nolink(sub)

# 6. agy 对话目录精简
if os.path.isdir(AGY_BRAIN):
    acut = now - AGY_IDLE_DAYS * 86400
    for name in os.listdir(AGY_BRAIN):
        p = os.path.join(AGY_BRAIN, name)
        if not os.path.isdir(p):
            continue
        real = os.path.realpath(p) if is_link(p) else p
        if not os.path.isdir(real) or is_link(real) or newest_mtime(real) >= acut:
            continue
        for dp, fs in walk_nolink(real):
            for f in fs:
                if f.lower().endswith(AGY_MEDIA_EXT):
                    rm_file(os.path.join(dp, f), "agy旧对话媒体")
        prune_empty_nolink(real)

# 2. 会话 scratchpad
if os.path.isdir(SESSION_ROOT):
    cut = now - FRAME_DAYS * 86400
    for sid in os.listdir(SESSION_ROOT):
        sp = os.path.join(SESSION_ROOT, sid)
        if not os.path.isdir(sp):
            continue
        _, _, latest = tree_stat(sp)
        jl = os.path.join(JSONL_ROOT, sid + ".jsonl")
        if os.path.exists(jl):
            latest = max(latest, os.path.getmtime(jl))
        if (now - latest) / 3600 > SESSION_IDLE_H:
            rm_tree(sp, "闲置会话目录")
            continue
        # 活会话：只清拆帧目录里的旧帧
        for dp, _, fs in os.walk(sp):
            imgs = [f for f in fs if f.lower().endswith(IMG_EXT)]
            if len(imgs) < FRAME_DIR_MIN_IMAGES or os.path.normpath(dp) == os.path.normpath(sp):
                continue
            for f in imgs:
                p = os.path.join(dp, f)
                try:
                    if os.path.getmtime(p) < cut:
                        rm_file(p, "活会话旧拆帧")
                except OSError:
                    pass

# 3. ProtoGen 快照留最新 N 份
if os.path.isdir(PROTOGEN_BAK):
    snaps = [os.path.join(PROTOGEN_BAK, d) for d in os.listdir(PROTOGEN_BAK)
             if os.path.isdir(os.path.join(PROTOGEN_BAK, d))]
    snaps.sort(key=os.path.getmtime, reverse=True)
    for d in snaps[PROTOGEN_KEEP:]:
        rm_tree(d, "ProtoGen快照")

# 4. 配置临时备份
for d in os.listdir(TEMP):
    p = os.path.join(TEMP, d)
    if d.startswith("x3_cfg_bak_") and os.path.isdir(p) and now - os.path.getmtime(p) > CFG_BAK_DAYS * 86400:
        rm_tree(p, "配置临时备份")

after = {"C": free("C:\\"), "D": free("D:\\"), "E": free("E:\\")}

# 报告
os.makedirs(OUT_DIR, exist_ok=True)
total = sum(b for _, b in stats.values())
lines = ["# 磁盘自动清理 %s%s" % (stamp, "（dry-run）" if args.dry_run else ""), "",
         "C 盘可用：%.1fG → %.1fG　D 盘可用：%.1fG → %.1fG　E 盘可用：%.1fG → %.1fG" % (before["C"], after["C"], before["D"], after["D"], before["E"], after["E"]), "",
         "| 类别 | 文件数 | 体积 |", "|---|---|---|"]
for cat, (n, b) in stats.items():
    lines.append("| %s | %d | %.2fG |" % (cat, n, b / 1024 ** 3))
lines += ["| **合计** | | **%.2fG** |" % (total / 1024 ** 3), "",
          "规则：录屏过程稿 jpg/png >%d天 · agy 旧对话(>7天)删媒体 · 闲置过程稿目录编译产物 · 闲置会话 >%dh · 活会话拆帧 >%d天 · ProtoGen 留 %d 份 · cfg_bak >%d天"
          % (FRAME_DAYS, SESSION_IDLE_H, FRAME_DAYS, PROTOGEN_KEEP, CFG_BAK_DAYS)]
lines += ["", "口径：%s；体积为文件逻辑大小，磁盘净变化以上方空闲为准。" %
          ("预览候选，未删除" if args.dry_run else "已确认完成删除的文件；部分删除另列")]
if failures:
    lines += ["", "失败/部分完成 %d 项（未计入成功体积）：" % len(failures)]
    lines += ["- %s：%s" % pair for pair in failures[:20]]
report_name = "磁盘清理_preview_latest.md" if args.dry_run else "磁盘清理_latest.md"
log_name = "purge_preview_log.txt" if args.dry_run else "purge_log.txt"
with open(os.path.join(OUT_DIR, report_name), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
with open(os.path.join(OUT_DIR, log_name), "a", encoding="utf-8") as fh:
    fh.write("%s%s total=%.2fG %s C=%.1f D=%.1f\n" % (
        stamp, " dry" if args.dry_run else "", total / 1024 ** 3,
        " ".join("%s=%d/%.2fG" % (k, v[0], v[1] / 1024 ** 3) for k, v in stats.items()), after["C"], after["D"]) + " E=%.1f" % after["E"])
print("\n".join(lines))
