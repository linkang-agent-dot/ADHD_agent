# -*- coding: utf-8 -*-
"""x3_unity_bridge.py —— 直接问「正在跑的 Unity Editor」，不用 MCP、不用截图。

## 为什么要它（2026-09-21 实证，之前靠猜浪费了两轮）
X3 客户端工程自带内部包 `com.tfw.unity-editor-debug-mcp`，Editor 一开就起一个
**HTTP 服务：`http://127.0.0.1:21891/invoke`**（被占则 fallback 21892…21896）。
它能 get/set/call **任意 Unity 类型的静态成员**，于是可以：
  - 查资源到底导入没：`UnityEditor.AssetDatabase.LoadAssetAtPath(path, UnityEngine.Sprite)`
  - 查运行时 DK 解析：`TFW.DisplayKeyExtension.HasDisplayKeyAsset / ToDisplayKeyAssetPath`
  - 触发重导入：`AssetDatabase.ImportAsset(folder, 1)`、`AssetDatabase.Refresh()`
  - 查状态：`UnityEditor.EditorApplication.isPlaying / isCompiling`

☠ 与 `reference_x3_unity_mcp` 那条路的区别：unity-mcp 要求 **cc 必须在 `C:\\x3-project` 起**
（local scope 绑工程），会话起在别处就没有 MCP 工具；**本桥是纯 HTTP，任何 cwd 都能用**。

☠ **类型名必须带命名空间**：`DisplayKeyExtension` 报「无法解析类型」，得写 **`TFW.DisplayKeyExtension`**。
   Unity 自家的 `UnityEditor.*` / `UnityEngine.*` 直接写全名即可。

## 用法
    python x3_unity_bridge.py probe                       # 找端口 + 打 Unity 版本/isPlaying
    python x3_unity_bridge.py dk DK_icon_card_image_92    # 查一个 DK 的 Has / Path
    python x3_unity_bridge.py asset Assets/....png        # 查资源是否已导入成 Sprite
    python x3_unity_bridge.py reimport Assets/Res/UI/Spirits/ItemIcons
当库用：`from x3_unity_bridge import inv, find_port`
"""
import json
import sys
import urllib.request

PORTS = (21891, 21892, 21893, 21894, 21895, 21896)
_port = None


def inv(body, port=None, timeout=90):
    p = port or find_port()
    req = urllib.request.Request('http://127.0.0.1:%d/invoke' % p,
                                 data=json.dumps(body, ensure_ascii=False).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'}, method='POST')
    try:
        return json.load(urllib.request.urlopen(req, timeout=timeout))
    except Exception as e:
        return {'ok': False, 'error': {'message': repr(e)[:200]}}


def find_port():
    global _port
    if _port:
        return _port
    for p in PORTS:
        r = inv({'type': 'UnityEngine.Application', 'member': 'unityVersion', 'kind': 'get'}, port=p, timeout=8)
        if r.get('ok'):
            _port = p
            return p
    raise SystemExit('[停] 21891-21896 都没应答：Unity Editor 没开，或 EditorDebugMCP 没起。')


def _r(r):
    return r.get('result') if r.get('ok') else '✗ ' + str((r.get('error') or {}).get('message', ''))[:120]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:] or ['probe']
    cmd = a[0]
    if cmd == 'probe':
        p = find_port()
        print('桥端口 %d' % p)
        for t, m in (('UnityEngine.Application', 'unityVersion'),
                     ('UnityEditor.EditorApplication', 'isPlaying'),
                     ('UnityEditor.EditorApplication', 'isCompiling')):
            print('  %-38s %s' % (t + '.' + m, _r(inv({'type': t, 'member': m, 'kind': 'get'}))))
    elif cmd == 'dk':
        for k in a[1:]:
            h = inv({'type': 'TFW.DisplayKeyExtension', 'member': 'HasDisplayKeyAsset',
                     'kind': 'call', 'args': [k], 'argTypes': ['System.String']})
            p = inv({'type': 'TFW.DisplayKeyExtension', 'member': 'ToDisplayKeyAssetPath',
                     'kind': 'call', 'args': [k], 'argTypes': ['System.String']})
            print('%-34s Has=%-6s Path=%r' % (k, _r(h), _r(p)))
            if _r(h) is True and not _r(p):
                print('    ★ Has=True 但 Path 空 ⇒ 键注册了、路径没解析出来（见 workflow_x3_dk_registration）')
    elif cmd == 'asset':
        for path in a[1:]:
            print('%-58s %s' % (path, _r(inv({'type': 'UnityEditor.AssetDatabase',
                                              'member': 'LoadAssetAtPath', 'kind': 'call',
                                              'args': [path, 'UnityEngine.Sprite'],
                                              'argTypes': ['System.String', 'System.Type']}))))
    elif cmd == 'reimport':
        for folder in a[1:]:
            print('ImportAsset %-46s %s' % (folder, _r(inv({'type': 'UnityEditor.AssetDatabase',
                                                            'member': 'ImportAsset', 'kind': 'call',
                                                            'args': [folder, 1],
                                                            'argTypes': ['System.String', 'UnityEditor.ImportAssetOptions']},
                                                           timeout=300))))
        print('Refresh %s' % _r(inv({'type': 'UnityEditor.AssetDatabase', 'member': 'Refresh',
                                     'kind': 'call', 'args': []}, timeout=300)))
    else:
        print(__doc__)


if __name__ == '__main__':
    main()
