#!/usr/bin/env python3
r"""PostToolUse hook: git push 后自动注入远端真相，杜绝"谎报已 push"。

背景（2026-08-12 建，2026-08-25 大修）：Codex 多次声称"已 push"但远端没有 / 推错分支。

2026-08-25 审计（近 14 天 112 次 push）暴露三个洞，本版逐条堵死：
  ① 覆盖率只有 63%——旧正则要求 `"workdir"` 带引号，但 Codex 写 JS 对象常用不带引号的
     `workdir:`，不匹配就 `if not repo: return` 静默退出，一个字都不注入。
     → 本版支持：git -C / "workdir" / workdir(裸键) / Set-Location / cd / payload 里的 cwd。
  ② `HEAD:<目标>` 形式比对错对象——旧版拿 `rev-parse <目标分支>` 解**本地同名旧分支**，
     导致 "远端≠本地（本地领先 0 个提交）" 这种自相矛盾的误报，狼来了叫多了模型就不信了。
     → 本版按 refspec 正确拆 src:dst，本地侧一律解 src（缺省 HEAD）。
  ③ **推错分支照样报 ✅**——`git push -u origin HEAD` 在 worktree 里会推到当前的
     codex/xxx 分支。旧 hook 只验"实际推的那条推成功没有"，不知道任务目标是哪条，于是盖 ✅ 章。
     实锤：08-14 supreme preview 配置推到 codex/frost-crafting-config-20260813，
     11 天后仍不在 dev/dev_festival。
     → 本版额外报告**主线归属**：该提交在不在 origin/dev / dev_festival / master，
       推到非主线分支时明确提示"若任务目标是主线，则本次 push 未达目标"。

Fail-open：任何异常都不阻塞任务，只注警告。
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

MAINLINE = ("dev_festival", "dev", "master", "qa")


def collect_strings(node, out: list[str]) -> None:
    """递归收集 payload 里所有字符串叶子。

    关键：不能用 json.dumps(payload) 再正则——那样引号会被转义成 \\" ，
    `workdir: "C:\\x3"` 变成 `workdir: \\"C:\\\\x3\\"`，正则全部失配。
    旧版 63% 覆盖率的真实死因就在这里。
    """
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for v in node.values():
            collect_strings(v, out)
    elif isinstance(node, (list, tuple)):
        for v in node:
            collect_strings(v, out)


def run_git(repo: str, *args: str, timeout: int = 8) -> str:
    try:
        r = subprocess.run(
            ["git", "-C", repo, *args],
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace",
        )
        return (r.stdout or "").strip()
    except Exception:
        return ""


# --------------------------------------------------------------------------- #
# ① repo 定位：多写法兼容
# --------------------------------------------------------------------------- #
def find_repo(blob: str) -> str | None:
    pats = (
        # git -C <path> ... push
        r"git\s+-C\s+['\"]?([A-Za-z]:[\\/][^'\"\s,;]+|/[^'\"\s,;]+)['\"]?[^;\n]*?\spush\b",
        # "workdir": "..."  /  workdir: "..."  /  workdir:'...'  （引号可有可无）
        r"['\"]?workdir['\"]?\s*:\s*['\"]([^'\"]+)['\"]",
        # Set-Location [-LiteralPath|-Path] '<path>'
        r"Set-Location\s+(?:-LiteralPath\s+|-Path\s+)?['\"]([^'\"]+)['\"]",
        # cd '<path>' / cd "<path>"
        r"(?:^|[;&\n])\s*cd\s+['\"]([^'\"]+)['\"]",
        # payload 自带的 cwd
        r"['\"]cwd['\"]\s*:\s*['\"]([^'\"]+)['\"]",
    )
    for p in pats:
        m = re.search(p, blob)
        if m:
            path = m.group(1).replace("\\\\", "\\")
            if os.path.isdir(path):
                return path
    return None


# --------------------------------------------------------------------------- #
# ② refspec 解析：src:dst 正确拆开
# --------------------------------------------------------------------------- #
def parse_refspec(blob: str, repo: str) -> tuple[str, str | None]:
    """返回 (本地要推的 ref, 远端目标分支名)。目标未知时返回 None。"""
    m = re.search(
        r"git\s+(?:-C\s+\S+\s+)?push\b((?:\s+(?:-u|--set-upstream|-f|--force"
        r"|--force-with-lease(?:=\S+)?|--tags|--no-verify|--porcelain|-q|--quiet))*)"
        r"(?:\s+(\S+))?(?:\s+([\w./:+^~-]+))?",
        blob,
    )
    if not m:
        return "HEAD", None
    remote, refspec = m.group(2), m.group(3)
    # `git push`（裸）或 `git push origin`：目标 = 当前分支的 upstream / 同名分支
    if not refspec:
        cur = run_git(repo, "branch", "--show-current")
        up = run_git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
        target = up.split("/", 1)[1] if up.startswith("origin/") else (cur or None)
        return "HEAD", target
    if ":" in refspec:
        src, dst = refspec.split(":", 1)
        return (src or "HEAD"), dst.replace("refs/heads/", "") or None
    # `git push origin <ref>`：src=dst=<ref>；<ref>=HEAD 时目标是当前分支
    if refspec == "HEAD":
        return "HEAD", (run_git(repo, "branch", "--show-current") or None)
    return refspec, refspec.replace("refs/heads/", "")


# --------------------------------------------------------------------------- #
# ③ 校验 + 主线归属
# --------------------------------------------------------------------------- #
def verify(repo: str, src: str, target: str | None) -> str:
    if not target:
        target = run_git(repo, "branch", "--show-current") or "HEAD"
    local = run_git(repo, "rev-parse", src) or run_git(repo, "rev-parse", "HEAD")

    # 一次网络往返把目标分支 + 主线分支的远端 SHA 全取回来
    refs = [f"refs/heads/{target}"] + [f"refs/heads/{b}" for b in MAINLINE if b != target]
    lines = run_git(repo, "ls-remote", "origin", *refs, timeout=12).splitlines()
    remote_sha: dict[str, str] = {}
    for ln in lines:
        parts = ln.split("\t")
        if len(parts) == 2:
            remote_sha[parts[1].replace("refs/heads/", "")] = parts[0]

    tgt_sha = remote_sha.get(target, "")
    if not tgt_sha:
        state = f"❌ 远端不存在分支 {target}（push 未生效或推错分支）"
    elif tgt_sha == local:
        state = f"✅ 远端 {target} = 本地 {src}({local[:10]})，push 已生效"
    else:
        ahead = run_git(repo, "rev-list", "--count", f"{tgt_sha}..{local}")
        if ahead == "0":
            state = (f"✅ 远端 {target}={tgt_sha[:10]} 已包含本地 {src}({local[:10]})"
                     f"（远端更靠前，别人有新提交）")
        else:
            state = (f"❌ 远端 {target}={tgt_sha[:10]} ≠ 本地 {src}({local[:10]})"
                     f"，本地领先 {ahead or '?'} 个提交未上去")

    # —— 主线归属：这次推的提交，到底进没进主线 ——
    mainline_bits = []
    for b in MAINLINE:
        sha = remote_sha.get(b)
        if not sha:
            continue
        if sha == local:
            mainline_bits.append(f"{b}=命中")
            continue
        # 对象可能不在本地（没 fetch），此时如实说未知，不瞎判
        if subprocess.run(["git", "-C", repo, "cat-file", "-e", f"{sha}^{{commit}}"],
                          capture_output=True).returncode != 0:
            mainline_bits.append(f"{b}=未知(本地无该对象,需 fetch)")
            continue
        rc = subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", local, sha],
                            capture_output=True).returncode
        mainline_bits.append(f"{b}={'已含' if rc == 0 else '不含'}")
    mainline = "；主线归属: " + " / ".join(mainline_bits) if mainline_bits else ""

    warn = ""
    if target not in MAINLINE:
        warn = (f"\n⚠️ 本次推的是非主线分支 {target}。若任务目标是 dev/dev_festival 等主线，"
                f"则**本次 push 未达目标**——需改推 `HEAD:<目标分支>` 或明确走 MR 并告知用户。")

    dirty = run_git(repo, "status", "--porcelain")
    n = len([l for l in dirty.splitlines() if l.strip()])
    extra = f"；工作区未提交文件 {n} 个" if n else "；工作区干净"
    return f"[PUSH-VERIFY] repo={repo} target={target}: {state}{mainline}{extra}{warn}"


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    parts: list[str] = []
    collect_strings(payload, parts)
    blob = "\n".join(parts)
    if not re.search(r"git(\s+-C\s+\S+)?\s+push\b", blob):
        return

    repo = find_repo(blob)
    if not repo:
        # ① 的兜底：定位不到也**必须出声**，绝不静默放行
        msg = ("[PUSH-VERIFY] ⚠️ 无法从命令中定位仓库目录，本次 push 未做远端核验。"
               "禁止据此声称已推送——请手动跑 "
               "`git -C <repo> ls-remote origin refs/heads/<目标分支>` 与本地 SHA 比对后再汇报。")
    else:
        try:
            src, target = parse_refspec(blob, repo)
            msg = verify(repo, src, target)
        except Exception as exc:
            msg = f"[PUSH-VERIFY] 校验异常（不影响任务）：{exc}"

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": msg
                    + "\n汇报 push 结果时必须引用本行结论；❌ 或 ⚠️ 时不得声称已推送，先修复再验证。",
                }
            },
            ensure_ascii=True,
        )
    )


if __name__ == "__main__":
    main()
