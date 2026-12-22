"""X3：核对一批已合入的 MR 在目标分支最新版上「还在不在」（防后续合并冲掉）。

用法: python x3_mr_survival_audit.py <目标分支,如 origin/dev_festival> <合入SHA1> [<合入SHA2> ...]
输出:
  - MISSING  : MR 加/改的文件在目标分支上已不存在
  - 二进制被后续提交替换（只列出；同批后续 MR 原地升级属正常）
  - 文本文件: MR 新增的行在目标分支上找不到的条数 + 每行「MR 当时 / 现在同首列 ID 的行」对照
判读：缺行多半是后续有意修改（改名、换 ID、重编号）——看对照行判断；
      对照为空＝整行没了，要查 git log -S<ID> 找是谁删的（2026-12-08 圣诞挖孔 7 MR 验收首用：
      查出 PlayerTitle 360 被海誓赛米拉占用、我方已挪 364；挚礼白名单少 15 包＝zhangli 重做成就礼包）。
只读，不碰工作区。2026-12-08 固化。
"""
import subprocess, sys

REPO = "C:/x3-project"
TEXT_EXT = (".tsv", ".asset", ".txt", ".cs", ".py", ".spriteatlas", ".json", ".prefab", ".meta")


def git(*a, check=True):
    r = subprocess.run(["git", "-C", REPO, *a], capture_output=True)
    if check and r.returncode:
        return None
    return r.stdout


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    head, shas = sys.argv[1], sys.argv[2:]
    seen_last = {}
    for s in shas:
        out = git("diff", "--name-status", f"{s}^1", s).decode("utf-8", "replace")
        for ln in out.splitlines():
            st, p = ln.split("\t", 1)
            if st != "D":
                seen_last[p] = s  # 记最后一个改它的 MR
            for_text = p.endswith(TEXT_EXT)
            if st == "D":
                continue
            now = git("rev-parse", "-q", "--verify", f"{head}:{p}")
            if not now:
                print(f"MISSING  {s[:10]} {p}")
                continue
            if not for_text:
                continue
            diff = git("diff", f"{s}^1", s, "--", p).decode("utf-8", "replace")
            added = {l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++") and l[1:].strip()}
            cur = git("show", f"{head}:{p}").decode("utf-8", "replace").splitlines()
            curset = set(cur)
            miss = [l for l in added if l not in curset]
            if miss:
                print(f"{len(miss)}/{len(added)} 行缺失  {s[:10]} {p}")
                if p.endswith(".tsv"):
                    idx = {}
                    for c in cur:
                        idx.setdefault(c.split("\t", 1)[0], c)
                    for l in miss[:15]:
                        k = l.split("\t", 1)[0]
                        print(f"    MR : {l[:200]}")
                        print(f"    NOW: {idx.get(k, '(同 ID 行已不存在)')[:200]}")
    for p, s in seen_last.items():
        if p.endswith(TEXT_EXT):
            continue
        a = git("rev-parse", f"{s}:{p}")
        b = git("rev-parse", "-q", "--verify", f"{head}:{p}")
        if b and a != b:
            print(f"二进制已被后续提交替换  {p}")


if __name__ == "__main__":
    main()
