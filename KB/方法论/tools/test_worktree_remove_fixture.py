"""Integration-test D-drive ancestor verification and ignored-file recovery.

Creates and removes only disposable local Git fixtures, with no network service.
"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HELPER = Path("C:/ADHD_agent/CodexMemory/scripts/worktree_verified_remove.py")
REPORT = Path("C:/ADHD_agent/KB/_自动流水/磁盘清理/DE任务目录_20261116/removal-fixture-result.json")


def run(*cmd):
    p = subprocess.run(list(cmd), capture_output=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"), timeout=120,
                       creationflags=subprocess.CREATE_NO_WINDOW)
    assert p.returncode == 0, p.stderr
    return p.stdout.strip()


with tempfile.TemporaryDirectory(prefix="space-guard-fixture-", dir="D:/CodexEvidence") as temp:
    base = Path(temp)
    seed, remote, wt, evidence = [base / x for x in ("seed", "remote.git", "candidate", "recovery")]
    run("git", "init", "--bare", str(remote))
    run("git", "init", "-b", "dev", str(seed))
    for key, value in (("user.name", "Cleanup Test"), ("user.email", "test@localhost"), ("core.hooksPath", "")):
        run("git", "-C", str(seed), "config", key, value)
    (seed / ".gitignore").write_text("unique.dat\n", encoding="utf-8")
    (seed / "source.txt").write_text("fixture", encoding="utf-8")
    run("git", "-C", str(seed), "add", ".")
    run("git", "-C", str(seed), "commit", "-m", "fixture initial")
    run("git", "-C", str(seed), "remote", "add", "origin", str(remote))
    run("git", "-C", str(seed), "worktree", "add", "-b", "review-fixture", str(wt))
    head = run("git", "-C", str(wt), "rev-parse", "HEAD")
    (seed / "later.txt").write_text("remote mainline advanced", encoding="utf-8")
    run("git", "-C", str(seed), "add", ".")
    run("git", "-C", str(seed), "commit", "-m", "fixture later mainline")
    run("git", "-C", str(seed), "push", "origin", "dev")
    remote_head = run("git", "-C", str(seed), "rev-parse", "HEAD")
    assert remote_head != head
    payload = b"unique ignored fixture content"
    (wt / "unique.dat").write_bytes(payload)
    gd = Path(run("git", "-C", str(wt), "rev-parse", "--absolute-git-dir"))
    old = time.time() - 3 * 86400
    for root in (wt, gd):
        for dp, dirs, files in os.walk(root, topdown=False):
            for name in files:
                os.utime(Path(dp, name), (old, old))
            os.utime(dp, (old, old))
    evidence.mkdir()
    inv = {"roots": [str(seed)], "allowed_drives": ["D:"], "worktrees": [
        {"path": str(wt), "head": head, "branch": "review-fixture", "reasons": []}]}
    plan = {"path": str(wt), "root": str(seed), "head": head, "branch": "review-fixture",
            "remote_branch": "dev", "remote_mode": "ancestor"}
    (evidence / "inventory.json").write_text(json.dumps(inv), encoding="utf-8")
    (evidence / "removal-plan.json").write_text(json.dumps(plan), encoding="utf-8")
    preview = run(sys.executable, "-X", "utf8", str(HELPER), str(evidence))
    assert wt.exists()
    actual = run(sys.executable, "-X", "utf8", str(HELPER), str(evidence), "--execute")
    receipt = json.loads((evidence / "removal-result.json").read_text(encoding="utf-8"))
    backup = evidence / "preserved-ignored" / wt.name / "unique.dat"
    assert receipt["verified_removed"] and backup.read_bytes() == payload and not wt.exists()
    result = {"passed": True, "drive": "D:", "ancestor_not_exact": remote_head != head,
              "preview_preserved_candidate": True, "removed_verified": True,
              "ignored_sha256": hashlib.sha256(backup.read_bytes()).hexdigest(),
              "preview": preview, "execution": actual}
    REPORT.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result))
