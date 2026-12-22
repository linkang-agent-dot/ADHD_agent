# -*- coding: utf-8 -*-
"""run_ai3d_movie.py —— 把 AI 生成的 3D 克里斯塔尔（Tripo P2 + Blender 重定向动作）临时导入主工程，在家园房间里录走动。

    python run_ai3d_movie.py <输出目录> [--script 模板.json] [--src 素材目录] [--keep]

做了什么（每一步失败都会走到「清理」）：
  1. 探桥：Unity 开着、不在 Play、不在编译，否则停
  2. 记主工程 git status 条数（基线）
  3. 拷 QLobbySceneShot.cs → Assets/Editor/QLobbySceneShot.cs；
     拷 4 个动作 FBX（模型 + 动作同文件）→ Assets/Editor/QLobbyTmp/kr_{idle,walk,sit,greet}.fbx
  4. ImportAsset + Refresh，等编译；C# 里把 QLobbyTmp 下的 FBX 设成 Generic + 循环（只动临时目录）
  5. 调 RunMovie3D(outDir, 脚本)：默认脚本 = 门口走进 → 地毯中间停下 → greet 挥手 → 走到绯梦沙发坐下；单人近景跟随
     同时出 compare_sit_role_vs_ai.png（现役 Role_M_40 坐沙发 vs AI 克里斯塔尔坐沙发，同机位）
  6. 清理：删 QLobbyTmp 整个目录（含 Unity 抽出来的 .fbm 贴图目录）+ QLobbyTmp.meta + .cs/.meta → Refresh → 核 git status 回到基线
--script：自定义脚本模板，里面写 {TMP} 会替换成 Assets/Editor/QLobbyTmp
--keep：跑完不清理（连续调参用；最后必须再跑一次不带 --keep 的或手动删）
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
from run_scenemovie import find_ffmpeg  # noqa: E402

SRC_DEFAULT = r"C:\ADHD_agent\KB\产出-交互原型\X3_AI三维人物试做_20261021\20_干净首帧_自然下垂\retarget"
TMP_REL = "Assets/Editor/QLobbyTmp"
TMP_ABS = os.path.join(R.REPO, "client", "Assets", "Editor", "QLobbyTmp")
NEED_TAG = "-ai"
ACTIONS = ["idle", "walk", "sit", "greet"]


def default_script():
    t = TMP_REL
    return {
        "camera": "follow",
        "lighting": "orig",
        "extra3d": {"compareChibi": "", "compareSitFurniture": 31001052, "followFill": 0.55},
        "actors": [{
            "name": "krystal_ai",
            "fbx": t + "/kr_idle.fbx",
            "clipIdle": t + "/kr_idle.fbx", "clipWalk": t + "/kr_walk.fbx",
            "clipSit": t + "/kr_sit.fbx", "clipGreet": t + "/kr_greet.fbx",
            "heightM": 1.54, "material": "lit",
            "startX": 19.5, "startZ": 25.5, "flip": -1,
            "steps": [
                {"op": "walk", "x": 19.5, "z": 21},
                {"op": "walk", "x": 10, "z": 21},
                {"op": "walk", "x": 10, "z": 14},
                {"op": "idle", "t": 1},
                {"op": "react"},
                {"op": "walk", "furniture": 31001052},
                {"op": "sit", "furniture": 31001052, "t": 5},
            ],
        }],
    }


def cleanup(base):
    for p in (R.DST, R.DST + ".meta", TMP_ABS + ".meta"):
        if os.path.exists(p):
            os.remove(p)
    if os.path.isdir(TMP_ABS):
        shutil.rmtree(TMP_ABS)
    R.refresh()
    R.wait_idle(600)
    now = R.git_count()
    print("已清理临时脚本与 QLobbyTmp；git status %d 条（基线 %d）%s" % (now, base, "" if now == base else "  ⚠ 不一致，人工核对（也可能是别的会话同时在改）"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--script")
    ap.add_argument("--src", default=SRC_DEFAULT)
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()

    srcs = {k: os.path.join(a.src, "kr_natural_%s_rt.fbx" % k) for k in ACTIONS}
    miss = [p for p in srcs.values() if not os.path.isfile(p)]
    if miss:
        sys.exit("[停] 素材缺失：" + "；".join(miss))

    R.B.find_port()
    if R.get("UnityEditor.EditorApplication", "isPlaying"):
        sys.exit("[停] Unity 在 Play（多半是别的会话在用），本工具只在 Edit 模式跑")
    if R.get("UnityEditor.EditorApplication", "isCompiling"):
        sys.exit("[停] Unity 正在编译，稍后再试")
    if (os.path.exists(R.DST) or os.path.exists(TMP_ABS)) and not a.keep:
        sys.exit("[停] 上次的临时文件还在（%s / %s），先确认后手动删" % (R.DST, TMP_ABS))

    base = R.git_count()
    print("主工程 git status 基线 %d 条" % base)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    ok = False
    try:
        shutil.copyfile(R.SRC, R.DST)
        os.makedirs(TMP_ABS, exist_ok=True)
        for k, p in srcs.items():
            shutil.copyfile(p, os.path.join(TMP_ABS, "kr_%s.fbx" % k))
        print("已拷入", R.DST, "和", TMP_ABS)
        R.inv({"type": "UnityEditor.AssetDatabase", "member": "ImportAsset", "kind": "call",
               "args": [R.DST_REL, 1], "argTypes": ["System.String", "UnityEditor.ImportAssetOptions"]}, timeout=300)
        R.refresh()
        print("等导入 / 编译 / 域重载 ...")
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

        if a.script:
            script = open(a.script, encoding="utf-8").read().replace("{TMP}", TMP_REL)
        else:
            script = json.dumps(default_script(), ensure_ascii=False)
        with open(os.path.join(out, "script_used.json"), "w", encoding="utf-8") as f:
            f.write(script)
        body = {"type": R.TYPE, "member": "RunMovie3D", "kind": "call",
                "args": [out, script], "argTypes": ["System.String", "System.String"]}
        t1 = time.time()
        r = R.inv(body, timeout=3600)
        res = r.get("result") if r.get("ok") else "✗ " + str(r.get("error"))
        print("—— 运行结果（%.0fs）——" % (time.time() - t1))
        print(res)
        ok = bool(r.get("ok")) and not str(res).startswith("ERROR")
    finally:
        if not a.keep:
            cleanup(base)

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
