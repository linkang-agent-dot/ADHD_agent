# -*- coding: utf-8 -*-
"""Play 模式大地图截图（走 Editor 里 unity-editor-debug-mcp 的 HTTP /invoke）：可选临时关掉 UI 相机，截完一定恢复。

用法: python play_shot.py --port <Editor 端口> --out <png 绝对路径> [--hide-ui] [--wait 3]
  端口：先 client.py editors 查；域重载后发现列表可能是空的，到 Editor.log 里找「[EditorDebugMCP] 服务已启动，监听 http://127.0.0.1:<端口>/」。
  --hide-ui：UICamera 是 DontDestroyOnLoad 下的节点，停用后 GameObject.Find 找不回来，所以这里用
  Resources.FindObjectsOfTypeAll(Camera) 按名字定位、SetActive(false)，截完同样方式 SetActive(true) 并回读确认。
  只在 Play 里用；调用前先单独确认 EditorApplication.isPlaying 为 true。
（2026-12-03 生物船自检时逐步手工验证过这些调用；本脚本是把它们串起来，整段尚未在 Play 里一次跑过，首次使用请看输出确认 UI 已恢复。）
"""
import argparse
import json
import time
import urllib.request

CAMS = [{"member": "FindObjectsOfTypeAll", "kind": "call", "args": ["UnityEngine.Camera, UnityEngine.CoreModule"], "argTypes": ["System.Type"]}]


def post(port, payload, timeout=30):
    r = urllib.request.Request("http://127.0.0.1:%d/invoke" % port, data=json.dumps(payload).encode(),
                               headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=timeout).read())


def cam_steps(i):
    return CAMS + [{"member": "GetValue", "kind": "call", "args": [i], "argTypes": ["System.Int32"]}, {"member": "gameObject", "kind": "get"}]


def find_ui_camera(port):
    n = post(port, {"type": "UnityEngine.Resources, UnityEngine.CoreModule", "steps": CAMS + [{"member": "Length", "kind": "get"}]})["result"]
    for i in range(n or 0):
        name = post(port, {"type": "UnityEngine.Resources, UnityEngine.CoreModule", "steps": cam_steps(i) + [{"member": "name", "kind": "get"}]}).get("result")
        if name == "UICamera":
            return i
    return None


def set_active(port, i, flag):
    post(port, {"type": "UnityEngine.Resources, UnityEngine.CoreModule",
                "steps": cam_steps(i) + [{"member": "SetActive", "kind": "call", "args": [flag], "argTypes": ["System.Boolean"]}]})
    return post(port, {"type": "UnityEngine.Resources, UnityEngine.CoreModule", "steps": cam_steps(i) + [{"member": "activeSelf", "kind": "get"}]}).get("result")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--hide-ui", action="store_true")
    ap.add_argument("--wait", type=float, default=3.0)
    a = ap.parse_args()
    if not post(a.port, {"type": "UnityEditor.EditorApplication, UnityEditor.CoreModule", "member": "isPlaying", "kind": "get"}).get("result"):
        raise SystemExit("Editor 不在 Play：先进 Play、进大地图、放好船再截")
    ui = find_ui_camera(a.port) if a.hide_ui else None
    if a.hide_ui and ui is None:
        raise SystemExit("没找到 UICamera")
    try:
        if ui is not None:
            print("UICamera off ->", set_active(a.port, ui, False))
            time.sleep(1.0)
        print(post(a.port, {"type": "UnityEngine.ScreenCapture, UnityEngine.ScreenCaptureModule", "member": "CaptureScreenshot", "kind": "call",
                            "args": [a.out], "argTypes": ["System.String"]}))
        time.sleep(a.wait)   # 截图下一帧才写盘
    finally:
        if ui is not None:
            print("UICamera on ->", set_active(a.port, ui, True))
    print("OUT", a.out)


if __name__ == "__main__":
    main()
