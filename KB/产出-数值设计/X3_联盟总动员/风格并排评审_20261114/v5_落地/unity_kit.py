# -*- coding: utf-8 -*-
"""远航赛原生化：共享 Unity 静态档工具包（借 Unity 前备好，拿到后 1 小时内做完）。

  python unity_kit.py backup    # 记共享主仓 15 个目标文件的 SHA256 + 拷到 D:\\X3_v5_backup\\（不改主仓）
  python unity_kit.py overlay   # 把 WT 版本覆盖进共享主仓（先确认没人在用 Unity / 本地服）
  python unity_kit.py restore   # 逐字节拷回 + 比对 SHA256，打印回执
  python unity_kit.py status    # 只读：主仓这 15 个文件当前是基线 / WT 版 / 其他

截图：overlay 后在 Unity 里 Refresh，再用 render_prefabs.cs 的代码（UnityMCP execute_code）离屏渲 1080×1920 PNG，
输出到 D:\\X3_v5_shots\\，然后跑 build_sbs.py 出「定稿 vs Unity」并排图。
"""
import hashlib, json, shutil, subprocess, sys
from pathlib import Path

MAIN = Path(r"C:\x3-project")
WT = Path(r"D:\X3Worktrees\regatta-native-ui-df-20261116")
BK = Path(r"D:\X3_v5_backup")
MANIFEST = BK / "sha_baseline.json"


def files():
    out = subprocess.run(["git", "-C", str(WT), "diff", "--name-only", "origin/dev_festival...HEAD"], capture_output=True, text=True, check=True).stdout
    return [f for f in out.split() if f]


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).exists() else None


def main(cmd):
    fs = files()
    if cmd == "backup":
        BK.mkdir(parents=True, exist_ok=True)
        base = {}
        for f in fs:
            src = MAIN / f
            base[f] = sha(src)
            if src.exists():
                (BK / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, BK / f)
        branch = subprocess.run(["git", "-C", str(MAIN), "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
        MANIFEST.write_text(json.dumps({"main_branch": branch, "files": base}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"backup {len(fs)} files, main branch={branch} → {MANIFEST}")
    elif cmd == "overlay":
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for f in fs:
            assert sha(MAIN / f) == m["files"][f], f"主仓 {f} 已不是基线，先查谁动了再覆盖"
            (MAIN / f).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(WT / f, MAIN / f)
        print(f"overlay {len(fs)} files from WT")
    elif cmd == "restore":
        m = json.loads(MANIFEST.read_text(encoding="utf-8"))
        bad = []
        for f, h in m["files"].items():
            if h is None:
                (MAIN / f).unlink(missing_ok=True)
            else:
                shutil.copy2(BK / f, MAIN / f)
            if sha(MAIN / f) != h:
                bad.append(f)
        print("restore 回执:", "全部逐字节一致" if not bad else f"不一致 {bad}")
        print(subprocess.run(["git", "-C", str(MAIN), "status", "--short", "--"] + fs, capture_output=True, text=True).stdout or "(git status 这些文件无改动)")
    elif cmd == "status":
        m = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {"files": {}}
        for f in fs:
            s = sha(MAIN / f)
            print(("基线" if s == m["files"].get(f) else "WT版" if s == sha(WT / f) else "其他"), f)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "status")
