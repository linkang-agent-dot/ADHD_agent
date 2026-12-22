"""X3 网页版节日活动 · 本地调试网关

把 H5 活动页和本地 GameServer 的网页活动调试口（WebActivityService，http://localhost:{24000+nid}/webactv/rpc）接起来，
用 H5 自带的「本机 HTTP bridge」通道（?bridge=/rpc&channel=<玩家>），浏览器里直接玩真服务端数据。

  python x3_webactv_devgw.py --uid 29002 [--nid 3080] [--port 8770] [--activity 101410]
  浏览器开: http://localhost:8770/  （自动跳到带 bridge 参数的活动页）

- 静态文件：本地缓存目录没有就从 demo 站拉一份存下（--cache，默认脚本旁 _webactv_cache/）。
- /rpc：H5 发 {id,method,params,session}，网关补上 playerId 转给 GameServer，原样回给 H5。
- activity.js：自动套 x3_webactv_patch.py 的前端补丁（--no-patch 关闭）。
- 多语言：?lang=en|jp|… 指定页面语言（游戏语言码）；不带时用玩家上次登录游戏的语言（向服务端问一次）。
  H5 内嵌中文由 /lang.js（x3_webactv_lang.py 生成）在解析时换掉；服务端文案（标题/任务/报错）按同一语言码出。
- /events：H5 每 200ms 轮询推送，本版服务端没有主动推送，恒回 []。
- 只监听 127.0.0.1；H5 要求 bridge 与页面同源且主机名是 localhost/127.0.0.1。
规格与方案：KB\\产出-交互原型\\X3_节日活动H5兜底_20261026\\
"""
import argparse
import importlib
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_webactv_patch  # noqa: E402  H5 前端补丁
import x3_webactv_lang  # noqa: E402  多语言包

DEMO_BASE = "https://demo.tap4fun.com/x3-halloween-h5_80b84023/app/"
BRIDGE_TIMEOUT = 200  # 秒；H5 购买类动作最长等 190s


def build_handler(args):
    cache_root = os.path.abspath(args.cache)
    rpc_url = f"http://localhost:{24000 + args.nid}/webactv/rpc"
    patched_cache = {}
    lang_cache = {}

    def player_lang():
        """没指定语言时取玩家上次登录游戏的语言（服务端快照的 lang 字段）"""
        body = json.dumps({"playerId": args.uid, "request": {"id": "lang", "method": "snapshot", "params": {}}}).encode("utf-8")
        try:
            req = urllib.request.Request(rpc_url, data=body, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return (json.loads(r.read()).get("data") or {}).get("lang") or "cn"
        except Exception:
            return "cn"

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            if args.verbose:
                sys.stderr.write("[gw] " + (fmt % a) + "\n")

        def _send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/":
                q = parse_qs(urlsplit(self.path).query)
                act = q.get("activity", [args.activity])[0]
                lang = q.get("lang", [""])[0] or player_lang()
                target = f"/app/index.html?bridge=/rpc&channel={args.uid}&activity={act}&lang={lang}"
                if q.get("raw", ["0"])[0] == "1":  # 不套手机框，直接铺满窗口（截图/录屏工具用）
                    self.send_response(302)
                    self.send_header("Location", target)
                    self.end_headers()
                    return
                # 手机外框：H5 按自身窗口宽高排版，直接在电脑浏览器里开会被拉宽；
                # 套一层固定手机比例的 iframe（默认 9:19.5，?ratio=9:16 可改），与游戏内分辨率一致
                ratio = q.get("ratio", ["9:19.5"])[0]
                rw, rh = (float(v) for v in ratio.split(":"))
                shell = f"""<!doctype html><html lang=zh-CN><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>X3 网页活动 · 手机预览</title>
<style>html,body{{margin:0;height:100%;background:#0b0c10}}body{{display:flex;align-items:center;justify-content:center}}
iframe{{border:0;display:block;background:#000;height:100vh;width:calc(100vh*{rw}/{rh});max-width:100vw;max-height:calc(100vw*{rh}/{rw})}}
@media (max-aspect-ratio:{rw}/{rh}){{iframe{{width:100vw;height:calc(100vw*{rh}/{rw})}}}}</style></head>
<body><iframe src="{target}" allow="autoplay"></iframe></body></html>"""
                self._send(200, shell.encode("utf-8"), "text/html; charset=utf-8")
                return
            if path == "/host.js":  # 宿主外壳脚本（金砖不足弹窗等），见 x3_webactv_host.js
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "x3_webactv_host.js"), "rb") as f:
                    self._send(200, f.read(), "application/javascript; charset=utf-8")
                return
            if path == "/lang.js":  # 目标语言包（H5 解析内嵌数据时套用，见补丁 P0）
                lang = parse_qs(urlsplit(self.path).query).get("l", ["cn"])[0]
                if lang not in lang_cache:
                    importlib.reload(x3_webactv_lang)
                    lang_cache[lang] = x3_webactv_lang.build(lang, os.path.join(cache_root, "activity.js"), args.i18n)[0].encode("utf-8")
                self._send(200, lang_cache[lang], "application/javascript; charset=utf-8")
                return
            if path == "/events":
                self._send(200, b"[]", "application/json")
                return
            if not path.startswith("/app/"):
                self._send(404, b"not found", "text/plain")
                return
            rel = path[len("/app/"):] or "index.html"
            local = os.path.normpath(os.path.join(cache_root, rel))
            if not local.startswith(cache_root):
                self._send(403, b"forbidden", "text/plain")
                return
            if not os.path.isfile(local):
                try:
                    with urllib.request.urlopen(DEMO_BASE + rel, timeout=60) as r:
                        data = r.read()
                except urllib.error.HTTPError as e:
                    self._send(e.code, b"", "text/plain")
                    return
                os.makedirs(os.path.dirname(local), exist_ok=True)
                with open(local, "wb") as f:
                    f.write(data)
            with open(local, "rb") as f:
                data = f.read()
            if rel == "activity.js" and not args.no_patch:  # 套前端补丁（x3_webactv_patch.py），原文件不动
                key = (os.path.getmtime(local), os.path.getmtime(x3_webactv_patch.__file__))
                if patched_cache.get("key") != key:
                    patched_cache["key"] = key
                    importlib.reload(x3_webactv_patch)  # 改了补丁表不用重启网关
                    patched_cache["data"] = x3_webactv_patch.apply(data.decode("utf-8")).encode("utf-8")
                data = patched_cache["data"]
            if rel == "index.html":  # 注入语言包 + 宿主外壳，必须在 activity.js（defer）之前
                lang = parse_qs(urlsplit(self.path).query).get("lang", ["cn"])[0] or "cn"
                inject = f'<head><script src="/lang.js?l={lang}"></script><script src="/host.js"></script>'.encode("utf-8")
                data = data.replace(b"<head>", inject, 1)
            ctype = mimetypes.guess_type(local)[0] or "application/octet-stream"
            self._send(200, data, ctype)

        def do_POST(self):
            if urlsplit(self.path).path != "/rpc":
                self._send(404, b"not found", "text/plain")
                return
            raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            msg = json.loads(raw or b"{}")
            player = msg.pop("session", None) or args.uid
            ref_q = parse_qs(urlsplit(self.headers.get("Referer") or "").query)
            if ref_q.get("lang", [""])[0]:  # 页面语言带给服务端，服务端文案（标题/任务/报错）同语言
                msg.setdefault("params", {})["lang"] = ref_q["lang"][0]
            if msg.get("method") == "snapshot":  # 入口带的 cfgId 作默认选中（H5 只在当前没选中时才采用）
                # 页面地址带 ?activity=<cfgId> 时优先（从 Referer 取），否则用启动参数
                select = int(ref_q.get("activity", [args.activity])[0])
                msg.setdefault("params", {}).setdefault("selectCfgId", select)
            body = json.dumps({"playerId": int(player), "request": msg}).encode("utf-8")
            req = urllib.request.Request(rpc_url, data=body, headers={"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(req, timeout=BRIDGE_TIMEOUT) as r:
                    out = r.read()
            except Exception as e:  # 服务端没起/超时：按 H5 的失败应答格式回
                out = json.dumps({"id": msg.get("id"), "ok": False,
                                  "error": {"code": "TRANSPORT", "message": f"连不上本地服: {e}"}}).encode("utf-8")
            if args.verbose:
                sys.stderr.write(f"[rpc] {msg.get('method')} {json.dumps(msg.get('params'), ensure_ascii=False)[:160]} -> {out[:200]!r}\n")
            self._send(200, out, "application/json; charset=utf-8")

    return Handler


def main():
    ap = argparse.ArgumentParser(description="X3 网页活动本地调试网关")
    ap.add_argument("--uid", type=int, required=True, help="测试号 uid（或真实 playerID）")
    ap.add_argument("--nid", type=int, default=3080, help="GameServer 的 nid，调试口端口 = 24000+nid")
    ap.add_argument("--port", type=int, default=8770)
    ap.add_argument("--activity", type=int, default=101410, help="打开时默认选中的活动 cfgId")
    ap.add_argument("--cache", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "_webactv_cache"))
    ap.add_argument("--i18n", default=x3_webactv_lang.DEFAULT_I18N, help="游戏多语言 bytes 目录（ProtoGen/i18n）")
    ap.add_argument("--no-patch", action="store_true", help="不套前端补丁（对比原包用）")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), build_handler(args))
    print(f"open http://localhost:{args.port}/   (uid={args.uid}, game rpc=localhost:{24000 + args.nid})")
    srv.serve_forever()


if __name__ == "__main__":
    main()
