r"""X3：把一个 MR（或任意提交）的净改动「逐行重放」到目标分支最新 tip 上，生成一个新提交（不碰工作区、不开 worktree）。

用途：GitLab 报 cannot_be_merged，但其实是「同表不同行」的假冲突（目标分支当天别人在相邻位置加了行；GitLab 服务端没有 tsv3way 驱动，只会按文本行判）。
2026-10-21 实证：!4109（dev_festival→dev 回合）被 dev 上塞德娜 Reward 9 行卡住 → 重放成 !4152。

做法：
- base = merge-base(src, target)；只处理 base→src 改过的文件。
- tsv（首列 ID 唯一）：按 ID 重放 —— 改/删按 ID 替换，新增按 src 文件里的前一行定位插入；
  断言「两边都改且值不同」的行 = 0（否则是真冲突，退出 2），并校验结果里 src 改的行 = src 值、目标改的行 = 目标值。
- tsv 首列有重复 key（如 i18n Text）：先比较「只在 base / 只在 src」的行（忽略行尾 \r 和末尾空列）。若差异只是挪位，就保留目标版本；
  否则退出 3，打印差异行，需要人工处理（10-21 那次是「两行合一行」，手工处理的）。
- 非 tsv 文件：目标分支自 base 起没改过这个文件，就直接用 src 的 blob；改过就退出 4。
- 用 plumbing 生成提交（父 = 目标 tip）。--push <分支名> 会推到 origin，否则只打印提交号。

用法：python x3_mr_replay_on_tip.py --src <sha或分支> --target dev [--push feature/xxx-v2] [--message "X3NEW-..."]
之后：gitlab_mr.py create 建新 MR，旧 MR 留 note 后关闭。
"""
import argparse, collections, os, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True); ap.add_argument("--target", required=True)
ap.add_argument("--repo", default=r"C:\x3-project"); ap.add_argument("--push"); ap.add_argument("--message")
a = ap.parse_args()
R = a.repo


def git(*x, env=None, inp=None):
    p = subprocess.run(["git", "-C", R] + list(x), capture_output=True, env=env, input=inp)
    if p.returncode != 0:
        sys.exit("git %s 失败: %s" % (" ".join(x[:3]), p.stderr.decode("utf-8", "replace")[:300]))
    return p.stdout


subprocess.run(["git", "-C", R, "fetch", "-q", "origin", a.target], capture_output=True)
src = git("rev-parse", a.src).decode().strip()
tip = git("rev-parse", "origin/" + a.target).decode().strip()
mb = git("merge-base", src, tip).decode().strip()
files = [l for l in git("diff", "--name-only", mb, src).decode("utf-8").split("\n") if l]
tgt_changed = set(l for l in git("diff", "--name-only", mb, tip).decode("utf-8").split("\n") if l)
print("src=%s target=%s@%s base=%s  文件 %d 个" % (src[:11], a.target, tip[:11], mb[:11], len(files)))

key = lambda l: l.split(b"\t")[0]
norm = lambda l: l.rstrip(b"\r").rstrip(b"\t")
blobs = {}
for f in files:
    exists_src = subprocess.run(["git", "-C", R, "cat-file", "-e", "%s:%s" % (src, f)]).returncode == 0
    if not f.endswith(".tsv"):
        if f in tgt_changed:
            print("❌ 非 tsv 文件两边都改过：%s" % f); sys.exit(4)
        blobs[f] = git("rev-parse", "%s:%s" % (src, f)).decode().strip() if exists_src else None
        continue
    show = lambda r: subprocess.run(["git", "-C", R, "show", "%s:%s" % (r, f)], capture_output=True).stdout.split(b"\n")
    B, M, D = show(mb), show(src), show(tip)
    isrow = lambda l: bool(key(l)) and not key(l).startswith((b"ID", b"#")) and key(l) not in (b"cs", b"c", b"s", b"int", b"string")
    rowsB = [l for l in B if isrow(l)]; rowsM = [l for l in M if isrow(l)]
    dup = len({key(l) for l in rowsB}) != len(rowsB) or len({key(l) for l in rowsM}) != len(rowsM)
    if dup:
        cb, cm = collections.Counter(norm(l) for l in B), collections.Counter(norm(l) for l in M)
        if cb == cm:
            blobs[f] = git("rev-parse", "%s:%s" % (tip, f)).decode().strip()
            print("  %-34s 首列有重复 key，只是挪位/行尾差异，保留目标版本" % f.split("/")[-1]); continue
        print("❌ %s 首列有重复 key 且有实质改动，需人工处理：" % f)
        for l in (cb - cm).elements(): print("   -", l[:150].decode("utf-8", "replace"))
        for l in (cm - cb).elements(): print("   +", l[:150].decode("utf-8", "replace"))
        sys.exit(3)
    bm = {key(l): l for l in rowsB}; mm = {key(l): l for l in rowsM}; dm = {key(l): l for l in D if isrow(l)}
    changed = {k for k in set(bm) | set(mm) if bm.get(k) != mm.get(k)}
    devchg = {k for k in set(bm) | set(dm) if bm.get(k) != dm.get(k)}
    clash = [k for k in changed & devchg if mm.get(k) != dm.get(k)]
    if clash:
        print("❌ 真冲突 %s：%s" % (f, [c.decode() for c in clash[:10]])); sys.exit(2)
    res = [mm[key(l)] if (isrow(l) and key(l) in changed and key(l) in mm) else l
           for l in D if not (isrow(l) and key(l) in changed and key(l) not in mm)]
    have = {key(l) for l in res if isrow(l)}; order = [key(l) for l in rowsM]
    for i, k in enumerate(order):
        if k in changed and k not in have:
            pos = len(res)
            for j in range(i - 1, -1, -1):
                loc = [n for n, l in enumerate(res) if isrow(l) and key(l) == order[j]]
                if loc: pos = loc[0] + 1; break
            res.insert(pos, mm[k]); have.add(k)
    rm = {key(l): l for l in res if isrow(l)}
    bad = [k for k in changed if rm.get(k) != mm.get(k)] + [k for k in devchg - changed if rm.get(k) != dm.get(k)]
    if bad:
        print("❌ 校验失败 %s：%s" % (f, bad[:5])); sys.exit(5)
    blobs[f] = git("hash-object", "-w", "--stdin", inp=b"\n".join(res)).decode().strip()
    print("  %-34s src改 %3d 行 / 目标改 %3d 行 / 撞行 0 / 校验 OK" % (f.split("/")[-1], len(changed), len(devchg)))

idx = os.path.join(tempfile.gettempdir(), "x3_replay_idx_%d" % os.getpid())
env = dict(os.environ, GIT_INDEX_FILE=idx)
git("read-tree", tip, env=env)
for f, b in blobs.items():
    if b is None: git("update-index", "--force-remove", f, env=env)
    else: git("update-index", "--cacheinfo", "100644,%s,%s" % (b, f), env=env)
tree = git("write-tree", env=env).decode().strip(); os.remove(idx)
msg = a.message or "X3NEW-重放 %s 的净改动到 %s 最新 tip（非 cherry-pick，原 MR 为同表不同行的假冲突）" % (src[:11], a.target)
c = git("commit-tree", tree, "-p", tip, inp=msg.encode("utf-8")).decode().strip()
if not c: sys.exit("空提交号")
print("commit=%s" % c)
print(git("diff", "--numstat", tip, c).decode("utf-8"))
if a.push:
    out = subprocess.run(["git", "-C", R, "push", "origin", "%s:refs/heads/%s" % (c, a.push)], capture_output=True)
    print(out.stderr.decode("utf-8", "replace")[-300:])
