# -*- coding: utf-8 -*-
"""run_sceneshot.py —— 把 QLobbySceneShot.cs 临时放进主工程、经直连桥在 Edit 模式跑一次、再删掉。

用法（在任意 cwd）：
    python run_sceneshot.py <输出目录> [--layout layout.json] [--keep]

流程（任何一步失败都会走到「删文件 + Refresh」）：
  1. 探桥：Unity 必须开着、不在 Play、不在编译（否则停，不抢别人的会话）
  2. 记主工程 git status 条数（基线）
  3. 拷 worktree 里的 .cs → C:\\x3-project\\client\\Assets\\Editor\\QLobbySceneShot.cs，ImportAsset + Refresh，等编译 / 域重载
  4. 轮询 X3.QLobby.EditorTools.QLobbySceneShot.Version 能取到 = 类型可用
  5. 调 RunDefault(outDir) 或 Run(outDir, json)
  6. 删 .cs 和 .cs.meta → Refresh → 等编译完 → 核 git status 条数回到基线
--keep：跑完不删（连续调参时用；最后一定要再跑一次不带 --keep 的，或手动删）。
"""
import argparse
import os
import subprocess
import sys
import time

sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
import x3_unity_bridge as B  # noqa: E402

SRC = r"C:\x3-wt-qhome\client\Assets\Editor\QLobby\QLobbySceneShot.cs"
REPO = r"C:\x3-project"
DST_REL = "Assets/Editor/QLobbySceneShot.cs"
DST = os.path.join(REPO, "client", "Assets", "Editor", "QLobbySceneShot.cs")
TYPE = "X3.QLobby.EditorTools.QLobbySceneShot"


def inv(body, timeout=90):
    r = B.inv(body, timeout=timeout)
    if not r.get("ok"):
        B._port = None  # 域重载后端口可能换，下次重新找
    return r


def get(t, m):
    r = inv({"type": t, "member": m, "kind": "get"}, timeout=10)
    return r.get("result") if r.get("ok") else None


def git_count():
    out = subprocess.run(["git", "-C", REPO, "status", "--porcelain"], capture_output=True, text=True, encoding="utf-8").stdout
    return len([l for l in out.splitlines() if l.strip()])


def wait_idle(limit=600):
    t0 = time.time()
    while time.time() - t0 < limit:
        try:
            B._port = None
            B.find_port()
            if get("UnityEditor.EditorApplication", "isCompiling") is False and get("UnityEditor.EditorApplication", "isUpdating") is not True:
                return True
        except SystemExit:
            pass  # 域重载中桥暂时不在
        time.sleep(3)
    return False


def refresh():
    inv({"type": "UnityEditor.AssetDatabase", "member": "Refresh", "kind": "call", "args": []}, timeout=300)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--layout")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()

    B.find_port()
    if get("UnityEditor.EditorApplication", "isPlaying"):
        sys.exit("[停] Unity 在 Play（多半是别的会话在用），本工具只在 Edit 模式跑")
    if get("UnityEditor.EditorApplication", "isCompiling"):
        sys.exit("[停] Unity 正在编译，稍后再试")
    if os.path.exists(DST) and not a.keep:
        sys.exit("[停] 目标位置已有 QLobbySceneShot.cs（上次没删干净？）：" + DST)

    base = git_count()
    print("主工程 git status 基线 %d 条" % base)
    added = not os.path.exists(DST)
    try:
        with open(SRC, "rb") as f:
            data = f.read()
        with open(DST, "wb") as f:
            f.write(data)
        print("已拷入", DST)
        inv({"type": "UnityEditor.AssetDatabase", "member": "ImportAsset", "kind": "call",
             "args": [DST_REL, 1], "argTypes": ["System.String", "UnityEditor.ImportAssetOptions"]}, timeout=300)
        refresh()
        print("等编译 / 域重载 ...")
        t0 = time.time()
        ver = None
        while time.time() - t0 < 600:
            wait_idle(600)
            ver = get(TYPE, "Version")
            if ver:
                break
            time.sleep(3)
        if not ver:
            print("[失败] 10 分钟内类型不可用：看 Unity Console 是不是有编译错误（也可能是别人的 WIP 让整个工程编不过）")
            return 1
        print("类型就绪 Version=%s（%.0fs）" % (ver, time.time() - t0))

        out = os.path.abspath(a.out)
        if a.layout:
            js = open(a.layout, encoding="utf-8").read()
            body = {"type": TYPE, "member": "Run", "kind": "call", "args": [out, js], "argTypes": ["System.String", "System.String"]}
        else:
            body = {"type": TYPE, "member": "RunDefault", "kind": "call", "args": [out], "argTypes": ["System.String"]}
        t1 = time.time()
        r = inv(body, timeout=600)
        print("—— 运行结果（%.0fs）——" % (time.time() - t1))
        print(r.get("result") if r.get("ok") else "✗ " + str(r.get("error")))
        return 0 if r.get("ok") and not str(r.get("result", "")).startswith("ERROR") else 1
    finally:
        if not a.keep and added:
            for p in (DST, DST + ".meta"):
                if os.path.exists(p):
                    os.remove(p)
            refresh()
            wait_idle(600)
            now = git_count()
            print("已删除临时脚本；git status %d 条（基线 %d）%s" % (now, base, "" if now == base else "  ⚠ 不一致，人工核对（也可能是别的会话同时在改）"))


if __name__ == "__main__":
    sys.exit(main())
