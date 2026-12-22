"""第 6~7 步：在主工作区 Unity Editor 里导入资源、进游戏换上新版主城看实机（不改任何映射文件）。

子命令（Editor 调试桥 = DebugUtils 的 EditorDebugMCP，端口按工程路径自动找）:
  status                       Editor 端口 / 是否 Play / 本地 GameServer 是否在听
  stop                         退出 Play（导入、编译前必须先停）
  import <workdir> <变体>       逐个 ImportAsset 本变体生成的文件（不做全量刷新），并核对 GUID；Play 中拒绝执行
  play                         进 Play 并等登录（G.Player 非空）
  apply <workdir> <变体> [--clear-city-effect] [--no-map]
                               内存里把主城 DK 的 objPath 指向新 prefab、
                               没解锁就用 GM 永久解锁、穿上该皮肤、可选卸下主城特效（SkinType 6 换回默认空效）、进大地图、关登录弹窗
                               ⚠️ 改的是已加载的 Path_*.asset 资源对象本身（不是副本）：不写盘，但 Editor 内存里一直是改后的值，
                               Play 重开不保证还原；期间在 DK 面板点 Save 会把它写进 Path_*.asset。看完必须 revert
  revert <workdir>             把主城 DK 的 objPath 改回磁盘 Path_*.asset 里的原值（apply 的收尾）
  shot <名字> [--n 3] [--no-ui] 截游戏画面到 <workdir 无关> AIDocs/city-skin-video-shader/_shots/<名字>_<i>.png；--no-ui 临时关 UICamera
规矩（实测踩过）：Play 中别导入/编译；查 isPlaying 单独一条命令；别从 Unity Hub 再开同一工程（会弹 "another Unity instance"）；
别的会话重启本地服会把游戏踢回登录 → status 看 GS，恢复后 stop + play + apply 重来。
"""
import argparse
import configparser
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from _common import CLIENT, REPO, load_job, rpath, wait_file

DEBUG = REPO / ".agents/skills/DebugUtils/scripts"
SHOT_DIR = REPO / "AIDocs/city-skin-video-shader/_shots"
POPUPS = ("UIActvMainPanel", "UIGetSkin")


def editor_port():
    p = subprocess.run([sys.executable, str(DEBUG / "client.py"), "editors"], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        eds = json.loads(p.stdout)["result"]["editors"]
    except Exception:
        eds = []
    want = (CLIENT / "Assets").resolve().as_posix().lower()
    for e in eds:
        if Path(e["project_path"]).resolve().as_posix().lower() == want:
            return e["port"]
    raise SystemExit(f"没找到打开 {CLIENT} 的 Unity Editor（调试桥未连上）。Editor 没开就用 WMI 方式启动，别从 Hub 重复打开")


def inv(payload, port=None):
    port = port or editor_port()
    req = urllib.request.Request(f"http://127.0.0.1:{port}/invoke", data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.loads(r.read().decode("utf-8", errors="replace"))
    return d.get("ok"), d.get("result"), (d.get("error") or {}).get("message")


def step(member, kind, args=None, types=None):
    s = {"member": member, "kind": kind}
    if args is not None:
        s["args"] = args
    if types is not None:
        s["argTypes"] = types
    return s


def is_playing(port=None):
    return inv({"type": "UnityEditor.EditorApplication, UnityEditor", "member": "isPlaying", "kind": "get"}, port)[1]


def skin_meta(*steps):
    return inv({"type": "Logic.G, GameMainLogic", "steps": [step("Player", "get"),
                                                            step("GetMeta", "call", ["SkinMeta"], ["System.String"]),
                                                            *steps]})


def windows():
    return inv({"type": "GameMainLogicEditor.SirenTracking.SirenTrackingE2E", "member": "DumpWindows", "kind": "call"})[1] or ""


def gs_port():
    """本地 GameServer telnet 端口 = 23000 + sid；sid 读 server/Tools/local_conf.ini，读不到按 220。"""
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.read(REPO / "server/Tools/local_conf.ini", encoding="utf-8")
    return 23000 + cp.getint("server", "sid", fallback=220)


def gs_listening(port):
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def default_city_effect_id():
    tsv = (REPO / "gdconfig/tsv/Skin__Skin.tsv").read_text(encoding="utf-8").splitlines()
    for ln in tsv:
        c = ln.split("\t")
        if len(c) > 4 and c[0].isdigit() and c[2] == "6" and c[3] == "0":
            return int(c[0])
    return None


def cmd_status(a):
    port = editor_port()
    gp = gs_port()
    print(json.dumps({"editor_port": port, "isPlaying": is_playing(port), "gs_port": gp, "gs_listening": gs_listening(gp)}))


def cmd_stop(a):
    r = subprocess.run([sys.executable, str(DEBUG / "editor_reload.py"), "stop", "--port", str(editor_port())])
    if r.returncode != 0:
        raise SystemExit(f"editor_reload.py stop 失败（{r.returncode}），Editor 可能仍在 Play")


def cmd_import(a):
    port = editor_port()
    if is_playing(port):
        raise SystemExit("Editor 在 Play，先 unity_preview.py stop")
    wd, job = load_job(a.workdir)
    rec = job.get("unity", {}).get(a.variant)
    if not rec:
        raise SystemExit(f"job.unity 里没有 {a.variant}，先跑 to_unity.py")
    shader = CLIENT / "Assets/Res/Shader/X3/World/X3_World_CityVideoFx.shader"
    paths = [shader] + [rpath(f) for f in rec["files"]]
    for pth in paths:
        ap = Path(pth).resolve().relative_to(CLIENT.resolve()).as_posix()
        ok, _, err = inv({"type": "UnityEditor.AssetDatabase, UnityEditor", "member": "ImportAsset", "kind": "call",
                          "args": [ap], "argTypes": ["System.String"]}, port)
        _, g, _ = inv({"type": "UnityEditor.AssetDatabase, UnityEditor", "member": "AssetPathToGUID", "kind": "call",
                       "args": [ap], "argTypes": ["System.String"]}, port)
        meta_g = re.search(r"^guid: ([0-9a-f]{32})", Path(str(pth) + ".meta").read_text(encoding="utf-8"), re.M).group(1)
        print(("OK  " if ok and g == meta_g else "BAD ") + ap, g, "" if g == meta_g else f"(meta {meta_g}) {err}")


def cmd_play(a):
    port = editor_port()
    r = subprocess.run([sys.executable, str(DEBUG / "editor_reload.py"), "start", "--port", str(port), "--ready", "http",
                        "--play-timeout", "240"])
    if r.returncode != 0:  # 没进 Play 就别再等登录，免得空等到超时才报「登录超时」
        raise SystemExit(f"editor_reload.py start 失败（{r.returncode}），没进 Play")
    deadline = time.time() + a.timeout
    while time.time() < deadline:
        try:
            ok, res, _ = inv({"type": "Logic.G, GameMainLogic", "member": "Player", "kind": "get"})
            if ok and res:
                print("PLAYER_READY")
                return
        except (Exception, SystemExit):     # 进 Play 的 domain reload 期间调试桥会断，editor_port() 抛 SystemExit，继续等
            pass
        time.sleep(5)
    raise SystemExit("登录超时：status 看本地 GameServer 是否在听")


def disk_obj_path(dk):
    """磁盘上 Path_*.asset 里该 DK 的 objPath，即 apply 之前的原值。"""
    for f in sorted((CLIENT / "Assets/Res/Config/DisplayKey").glob("Path_*.asset")):
        m = re.search(rf"- key: {re.escape(dk)}\r?\n\s+objPath: (\S+)", f.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    raise SystemExit(f"Path_*.asset 里找不到 {dk}")


def cmd_revert(a):
    _, job = load_job(a.workdir)
    dk = job["homeland_dk"]
    orig = disk_obj_path(dk)
    print("DK revert:", orig, inv({"type": "TFW.DisplayKeyExtension, GameMainLogic", "steps": [
        step("DisplayKeyAsset", "get"), step("Item", "index", [dk]),
        step("objPath", "set", [orig], ["System.String"])]}))


def cmd_apply(a):
    wd, job = load_job(a.workdir)
    rec = job.get("unity", {}).get(a.variant)
    if not rec:
        raise SystemExit(f"job.unity 里没有 {a.variant}")
    dk, sid = job["homeland_dk"], job["skin_id"]
    print("DK override:", inv({"type": "TFW.DisplayKeyExtension, GameMainLogic", "steps": [
        step("DisplayKeyAsset", "get"), step("Item", "index", [dk]),
        step("objPath", "set", [rec["prefab_asset_path"]], ["System.String"])]}))
    if not skin_meta(step("IsUnlockSkin", "call", [sid], ["System.Int32"]))[1]:
        print("unlock:", inv({"type": "GMDebug.GMDebug, GameMainLogic", "member": "RemoteGM", "kind": "call",
                              "args": [f"gmunlockskin {sid} -1"], "argTypes": ["System.String"]}))
        time.sleep(2)
    if skin_meta(step("UsedSkinCfgId", "call", [1], ["System.Int32"]))[1] != sid:
        print("wear:", skin_meta(step("ReqUseSkin", "call", [sid], ["System.Int32"])))
        time.sleep(2)
    if a.clear_city_effect:
        cur = skin_meta(step("UsedSkinCfgId", "call", [6], ["System.Int32"]))[1]
        dft = default_city_effect_id()
        if dft and cur not in (0, dft):
            print(f"city effect {cur} -> {dft}:", skin_meta(step("ReqUseSkin", "call", [dft], ["System.Int32"])))
    if not a.no_map:
        print("enter map:", inv({"type": "Logic.G, GameMainLogic", "steps": [
            step("Player", "get"), step("GetMeta", "call", ["scene"], ["System.String"]), step("TryEnterWorldMap", "call")]}))
        time.sleep(10)
    for w in POPUPS:
        if w in windows():
            print("hide", w, inv({"type": "UI.WndMgr, Framework", "member": "Hide", "kind": "call",
                                   "args": [w, False], "argTypes": ["System.String", "System.Boolean"]}))
    print("used skin:", skin_meta(step("UsedSkinCfgId", "call", [1], ["System.Int32"]))[1])


def cmd_shot(a):
    SHOT_DIR.mkdir(parents=True, exist_ok=True)

    def ui_cam(on):
        return inv({"type": "UnityEngine.GameObject, UnityEngine.CoreModule", "steps": [
            step("Find", "call", ["UICamera"], ["System.String"]),
            step("GetComponent", "call", ["Camera"], ["System.String"]),
            step("enabled", "set", [on], ["System.Boolean"])]})

    if a.no_ui:
        ui_cam(False)
        time.sleep(0.4)
    try:
        for i in range(a.n):
            p = SHOT_DIR / f"{a.name}_{i}.png"
            p.unlink(missing_ok=True)
            inv({"type": "UnityEngine.ScreenCapture, UnityEngine.ScreenCaptureModule", "member": "CaptureScreenshot",
                 "kind": "call", "args": [str(p)], "argTypes": ["System.String"]})
            print(p if wait_file(p, 20) else f"没写出 {p}")
            time.sleep(0.8)
    finally:
        if a.no_ui:
            ui_cam(True)


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("status")
    sp.add_parser("stop")
    p = sp.add_parser("import")
    p.add_argument("workdir")
    p.add_argument("variant")
    p = sp.add_parser("play")
    p.add_argument("--timeout", type=int, default=300)
    p = sp.add_parser("apply")
    p.add_argument("workdir")
    p.add_argument("variant")
    p.add_argument("--clear-city-effect", action="store_true")
    p.add_argument("--no-map", action="store_true")
    p = sp.add_parser("revert")
    p.add_argument("workdir")
    p = sp.add_parser("shot")
    p.add_argument("name")
    p.add_argument("--n", type=int, default=1)
    p.add_argument("--no-ui", action="store_true")
    a = ap.parse_args()
    {"status": cmd_status, "stop": cmd_stop, "import": cmd_import, "play": cmd_play, "apply": cmd_apply,
     "revert": cmd_revert, "shot": cmd_shot}[a.cmd](a)


if __name__ == "__main__":
    main()
