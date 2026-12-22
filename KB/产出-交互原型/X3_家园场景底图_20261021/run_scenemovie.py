# -*- coding: utf-8 -*-
"""run_scenemovie.py —— 跑 QLobbySceneShot.RunMovie：Q 版序列帧人物在 3D 房间里走动，出 PNG 序列 + mp4。

用法：
    python run_scenemovie.py <输出目录> [--chibi 目录1 [目录2 ...]] [--script movie_script.json] [--keep]

  --chibi   形象目录（里面有 chibi.json + 各动作帧目录）。不给就用爱莉希雅小样帧；
            给 1 个 = 两个人物都用它；脚本里 actor.chibi 是下标。
  --script  行为脚本 JSON（格式见 README「录像」一节 / movie_script_example.json）；不给用默认脚本。
拷入 / 编译 / 删除 / 核 git status 的流程和 run_sceneshot.py 完全一样（复用它的函数）。
Unity 里没找到 ffmpeg 时，这里会在 Unity 外用本机 ffmpeg 补合成 mp4。
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_sceneshot as R  # noqa: E402

DEFAULT_CHIBI = r"C:\ADHD_agent\KB\产出-交互原型\X3_Q版家园小样_20261020\04_序列帧"


def find_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    hits = glob.glob(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Packages", "*FFmpeg*", "**", "ffmpeg.exe"), recursive=True)
    return hits[0] if hits else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--chibi", nargs="+", default=[DEFAULT_CHIBI])
    ap.add_argument("--script")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()

    for d in a.chibi:
        if not os.path.isfile(os.path.join(d, "chibi.json")):
            sys.exit("[停] 形象目录里没有 chibi.json：" + d)

    R.B.find_port()
    if R.get("UnityEditor.EditorApplication", "isPlaying"):
        sys.exit("[停] Unity 在 Play（多半是别的会话在用），本工具只在 Edit 模式跑")
    if R.get("UnityEditor.EditorApplication", "isCompiling"):
        sys.exit("[停] Unity 正在编译，稍后再试")
    if os.path.exists(R.DST) and not a.keep:
        sys.exit("[停] 目标位置已有 QLobbySceneShot.cs（上次没删干净？）：" + R.DST)

    base = R.git_count()
    print("主工程 git status 基线 %d 条" % base)
    added = not os.path.exists(R.DST)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    try:
        shutil.copyfile(R.SRC, R.DST)
        print("已拷入", R.DST)
        R.inv({"type": "UnityEditor.AssetDatabase", "member": "ImportAsset", "kind": "call",
               "args": [R.DST_REL, 1], "argTypes": ["System.String", "UnityEditor.ImportAssetOptions"]}, timeout=300)
        R.refresh()
        print("等编译 / 域重载 ...")
        t0 = time.time()
        ver = None
        while time.time() - t0 < 600:
            R.wait_idle(600)
            ver = R.get(R.TYPE, "Version")
            if ver and "movie" in str(ver):
                break
            time.sleep(3)
        if not ver or "movie" not in str(ver):
            print("[失败] 10 分钟内没拿到带 RunMovie 的新版本（Version=%r）：看 Unity Console 有无编译错误" % ver)
            return 1
        print("类型就绪 Version=%s（%.0fs）" % (ver, time.time() - t0))

        script = open(a.script, encoding="utf-8").read() if a.script else ""
        body = {"type": R.TYPE, "member": "RunMovie", "kind": "call",
                "args": [out, json.dumps(a.chibi, ensure_ascii=False), script],
                "argTypes": ["System.String", "System.String", "System.String"]}
        t1 = time.time()
        r = R.inv(body, timeout=1800)
        res = r.get("result") if r.get("ok") else "✗ " + str(r.get("error"))
        print("—— 运行结果（%.0fs）——" % (time.time() - t1))
        print(res)
        ok = r.get("ok") and not str(res).startswith("ERROR")
    finally:
        if not a.keep and added:
            for p in (R.DST, R.DST + ".meta"):
                if os.path.exists(p):
                    os.remove(p)
            R.refresh()
            R.wait_idle(600)
            now = R.git_count()
            print("已删除临时脚本；git status %d 条（基线 %d）%s" % (now, base, "" if now == base else "  ⚠ 不一致，人工核对（也可能是别的会话同时在改）"))

    # Unity 里没合成 mp4 的，在这里补
    ff = find_ffmpeg()
    for fdir in sorted(glob.glob(os.path.join(out, "frames_*"))):
        view = os.path.basename(fdir)[len("frames_"):]
        mp4 = os.path.join(out, "movie_%s.mp4" % view)
        if os.path.exists(mp4) and os.path.getmtime(mp4) >= os.path.getmtime(fdir):
            continue
        if not glob.glob(os.path.join(fdir, "*.png")):
            continue
        if not ff:
            print("没找到 ffmpeg，%s 只有 PNG 序列" % fdir)
            continue
        fps = 30
        if a.script:
            try:
                fps = int(json.load(open(a.script, encoding="utf-8")).get("fps", 30))
            except Exception:
                pass
        cmd = [ff, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", os.path.join(fdir, "%04d.png"),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", mp4]
        rc = subprocess.run(cmd).returncode
        print("补合成 %s → %s" % (mp4, "OK" if rc == 0 else "失败 exit=%d" % rc))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
