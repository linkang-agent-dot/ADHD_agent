# -*- coding: utf-8 -*-
"""run_qlobby3d.py —— 跑 QLobbySceneShot 的 3D 入口（拷入 → 编译 → 调用 → 删 → 核 git status，同 run_sceneshot.py）。

    python run_qlobby3d.py movie3d <输出目录> [--script movie3d_script.json] [--keep]
        → RunMovie3D：现役 3D 英雄在房间里按脚本走 / 坐 / 反应，出 frames3d_<机位>/ + movie3d_<机位>.mp4 + compare_3d_vs_2d.png
    python run_qlobby3d.py heroref <输出目录> [--heroes heroes.json] [--opts opts.json] [--keep]
        → RunHeroRef：每个英雄 idle / 坐 / walk(右下+左上) / 点击反应，透明 alpha 版 + 带场景版，1024²，附 frames.json 像素坐标

heroes.json 例：[{"name":"krystal","prefab":"Assets/Res/Unit/Role/OutsourcingRes/Gem/Role_Gem.prefab"},
                 {"name":"elysia","prefab":"Assets/Res/Unit/Role/OutsourcingRes/Role_M_40/Role_M_40.prefab"}]
（不给 = 就是这两个；克里斯塔尔 1008 的 HeroSkin DK_Model = DK_Role_Gem，不是 Role_M_8）
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_sceneshot as R  # noqa: E402
from run_scenemovie import find_ffmpeg  # noqa: E402

NEED_TAG = "3d"  # Version 里带这个才是有 RunMovie3D / RunHeroRef 的版本


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("entry", choices=["movie3d", "heroref"])
    ap.add_argument("out")
    ap.add_argument("--script")
    ap.add_argument("--heroes")
    ap.add_argument("--opts")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()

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
    ok = False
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
            if ver and NEED_TAG in str(ver):
                break
            time.sleep(3)
        if not ver or NEED_TAG not in str(ver):
            print("[失败] 10 分钟内没拿到新版本（Version=%r）：看 Unity Console 有无编译错误" % ver)
            return 1
        print("类型就绪 Version=%s（%.0fs）" % (ver, time.time() - t0))

        rd = lambda p: open(p, encoding="utf-8").read() if p else ""
        if a.entry == "movie3d":
            body = {"type": R.TYPE, "member": "RunMovie3D", "kind": "call",
                    "args": [out, rd(a.script)], "argTypes": ["System.String", "System.String"]}
        else:
            body = {"type": R.TYPE, "member": "RunHeroRef", "kind": "call",
                    "args": [out, rd(a.heroes), rd(a.opts)], "argTypes": ["System.String", "System.String", "System.String"]}
        t1 = time.time()
        r = R.inv(body, timeout=3600)
        res = r.get("result") if r.get("ok") else "✗ " + str(r.get("error"))
        print("—— 运行结果（%.0fs）——" % (time.time() - t1))
        print(res)
        ok = bool(r.get("ok")) and not str(res).startswith("ERROR")
    finally:
        if not a.keep and added:
            for p in (R.DST, R.DST + ".meta"):
                if os.path.exists(p):
                    os.remove(p)
            R.refresh()
            R.wait_idle(600)
            now = R.git_count()
            print("已删除临时脚本；git status %d 条（基线 %d）%s" % (now, base, "" if now == base else "  ⚠ 不一致，人工核对（也可能是别的会话同时在改）"))

    # Unity 里没合成的 mp4 在这里补
    if a.entry == "movie3d":
        ff = find_ffmpeg()
        for fdir in sorted(glob.glob(os.path.join(out, "frames3d_*"))):
            mp4 = os.path.join(out, "movie3d_%s.mp4" % os.path.basename(fdir)[len("frames3d_"):])
            if os.path.exists(mp4) or not glob.glob(os.path.join(fdir, "*.png")) or not ff:
                continue
            rc = subprocess.run([ff, "-y", "-loglevel", "error", "-framerate", "30", "-i", os.path.join(fdir, "%04d.png"),
                                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", mp4]).returncode
            print("补合成 %s → %s" % (mp4, "OK" if rc == 0 else "失败 exit=%d" % rc))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
