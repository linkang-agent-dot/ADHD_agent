# -*- coding: utf-8 -*-
"""X3 节日活动 ServerMergeShield 政策修复 —— 把被误清的行恢复成 1。

## 背景（为什么这个脚本存在）
政策（2026-08-18 用户拍板）：**节日活动一律 shield=1，合服后各服独立玩**。
同一个误改（`X3NEW-节日活动合服后保留`，清掉 137 行的 shield）在 08-07 提了**三份**：
  - `be73a95c` 在 dev_festival
  - `d9ea4f75` + `17fdc0b8` 在 dev
08-18 的撤销 `8b0a5113` **只打在 dev_festival**，dev 上那两份从没撤过。
⇒ 之后每次 dev 合回 dev_festival，修复都被重新冲掉。到 2026-08-25 已经是第三次重演。

**所以：修必须两个分支一起修。只修 dev_festival = 保证第四次重演。**

## 判据（为什么是恢复成 1 而不是保留空）
「取最终最晚提交的版本」：`8b0a5113`(08-18) 晚于 `d9ea4f75`/`17fdc0b8`(08-07)。
且 08-18 之后碰过这 137 行 shield 的提交**全是那个误改本身和它的合并传播**，
没有任何一次是新的、有意的决策 —— 脚本会自己重跑这个核查，核查不过就拒绝改。

用法：
    python x3_shield_policy_restore.py --repo <worktree路径>            # 只报告
    python x3_shield_policy_restore.py --repo <worktree路径> --apply    # 真改
"""
import argparse, io, os, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8")

REL = "tsv/ActvOnline__ActvOnline.tsv"
SHIELD_COL = 43          # ServerMergeShield
FIX_COMMIT = "8b0a5113"  # 那次撤销；本脚本以它为「政策真源」


def sh(repo, *a):
    return subprocess.run(["git", "-C", repo] + list(a), capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stdout


def shield_map(repo, ref):
    out = sh(repo, "show", "%s:%s" % (ref, REL))
    d = {}
    for ln in out.split("\n"):
        f = ln.split("\t")
        if len(f) > SHIELD_COL and f[0].isdigit():
            d[f[0]] = (f[SHIELD_COL], f[1])
    return d


def target_ids(repo):
    """FIX_COMMIT 那次把哪些行从非 1 改成了 1 —— 这就是政策覆盖面"""
    before, after = shield_map(repo, FIX_COMMIT + "^"), shield_map(repo, FIX_COMMIT)
    return {k for k in after
            if after[k][0] == "1" and before.get(k, ("", ""))[0] != "1"}


def audit_no_later_intent(repo, ref, ids):
    """★核查：FIX_COMMIT 之后，有没有**新的、有意的**改动碰过这些行的 shield。
    有 → 拒绝一刀切恢复（那是别人后来的决策，不能覆盖）。
    只有误改本身及其合并传播 → 放行。"""
    BAD_SUBJECTS = ("节日活动合服后保留",)          # 已确认的误改标题
    log = [l for l in sh(repo, "log", "--format=%H %s", "%s..%s" % (FIX_COMMIT, ref),
                         "--", REL).strip().split("\n") if l.strip()]
    suspicious = []
    for line in log:
        h, _, msg = line.partition(" ")
        parents = sh(repo, "log", "-1", "--format=%P", h).split()
        if not parents:
            continue
        a, b = shield_map(repo, parents[0]), shield_map(repo, h)
        changed = {k for k in ids if a.get(k, ("", ""))[0] != b.get(k, ("", ""))[0]}
        if not changed:
            continue
        is_merge = len(parents) > 1 or msg.startswith("Merge ")
        is_known_bad = any(s in msg for s in BAD_SUBJECTS)
        tag = "误改" if is_known_bad else ("合并传播" if is_merge else "🔴 疑似新决策")
        print("    %s %-10s 改 %3d 行  %s" % (tag, h[:10], len(changed), msg[:46]))
        if not (is_merge or is_known_bad):
            suspicious.append((h[:10], msg))
    return suspicious


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    ref = sh(a.repo, "rev-parse", "--abbrev-ref", "HEAD").strip()
    ids = target_ids(a.repo)
    print("政策覆盖面（%s 那次恢复的行）: %d 行" % (FIX_COMMIT, len(ids)))

    print("\n[核查] %s 之后碰过这些行 shield 的提交：" % FIX_COMMIT)
    susp = audit_no_later_intent(a.repo, "HEAD", ids)
    if susp:
        print("\n🔴 存在疑似新决策的提交，**拒绝一刀切恢复**，请人工看：")
        for h, m in susp:
            print("   ", h, m)
        return 1
    print("    ⇒ 全是误改本身 + 合并传播，没有新决策 ⇒ 可以恢复")

    path = os.path.join(a.repo, REL.replace("/", os.sep))
    lines = io.open(path, encoding="utf-8", newline="").read().split("\n")
    todo, n = [], 0
    for i, ln in enumerate(lines):
        f = ln.split("\t")
        if len(f) > SHIELD_COL and f[0] in ids and f[SHIELD_COL] != "1":
            todo.append((f[0], f[1][:28], f[SHIELD_COL]))
            if a.apply:
                f[SHIELD_COL] = "1"
                lines[i] = "\t".join(f)
            n += 1
    print("\n分支 %s：这 %d 行里 shield 不是 1 的有 **%d** 行" % (ref, len(ids), n))
    for t in todo[:6]:
        print("    %-10s %-30s shield=%r → 1" % t)
    if len(todo) > 6:
        print("    ... 其余 %d 行同理" % (len(todo) - 6))

    if not a.apply:
        print("\n（只读模式。加 --apply 才真改）")
        return 0
    if n:
        io.open(path + ".tmp", "w", encoding="utf-8", newline="").write("\n".join(lines))
        os.replace(path + ".tmp", path)      # 原子写
        print("\n✓ 已写入 %d 行" % n)
        # 收工自查：改完总数应等于「原有 1 的数量 + n」，且不多不少
        after = sum(1 for ln in io.open(path, encoding="utf-8", newline="").read().split("\n")
                    for f in [ln.split("\t")] if len(f) > SHIELD_COL and f[0].isdigit()
                    and f[SHIELD_COL] == "1")
        still = [k for k in ids
                 if not any(ln.split("\t")[0] == k and ln.split("\t")[SHIELD_COL] == "1"
                            for ln in io.open(path, encoding="utf-8", newline="").read().split("\n")
                            if len(ln.split("\t")) > SHIELD_COL)]
        print("  自查：全表 shield=1 共 %d 行；政策覆盖面里仍非 1 的 %d 行" % (after, len(still)))
        assert not still, "仍有未修复行: %s" % still[:5]
    else:
        print("\n· 本分支已经是好的，无需改动")
    return 0


if __name__ == "__main__":
    sys.exit(main())
