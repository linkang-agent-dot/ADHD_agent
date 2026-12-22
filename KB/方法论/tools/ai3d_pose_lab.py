# -*- coding: utf-8 -*-
r"""AI 3D 人物「调参台」：浏览器里边播动作边拖滑块调手臂/摆幅，所见即所得，调好一键导出 GLB。
用法: python ai3d_pose_lab.py --root <放 glb 的目录> [--port 8765]
打开 http://localhost:8765/  （页面=同目录 ai3d_pose_lab.html）
- GET  /api/list           列 root 下全部 .glb（相对路径）
- POST /api/save?name=xx   把导出的 glb/json/png 存到 root\调参台导出\xx
导出的 GLB 转 FBX：Blender 照常 import glb → export fbx（ai3d_retarget_mixamo.py 的导出段）。
"""
import argparse, json, os, re, sys
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

HERE = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--root', required=True); ap.add_argument('--port', type=int, default=8765)
A = ap.parse_args(); ROOT = os.path.abspath(A.root); OUT = os.path.join(ROOT, '调参台导出')


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a): pass

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode('utf-8')
        self.send_response(code); self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/index.html'):
            b = open(os.path.join(HERE, 'ai3d_pose_lab.html'), 'rb').read()
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        if u.path == '/api/list':
            L = []
            for d, _, fs in os.walk(ROOT):
                for f in fs:
                    if f.lower().endswith('.glb'):
                        p = os.path.join(d, f); L.append({'path': os.path.relpath(p, ROOT).replace('\\', '/'), 'mtime': os.path.getmtime(p)})
            L.sort(key=lambda x: -x['mtime']); return self._json(L)
        return super().do_GET()

    def do_POST(self):
        u = urlparse(self.path)
        if u.path != '/api/save': return self._json({'err': 'bad path'}, 404)
        name = parse_qs(u.query).get('name', [''])[0]
        name = re.sub(r'[\\/:*?"<>|]', '_', name).strip()
        if not name: return self._json({'err': 'no name'}, 400)
        n = int(self.headers.get('Content-Length', '0')); data = self.rfile.read(n)
        os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name)
        with open(p, 'wb') as f: f.write(data)
        return self._json({'saved': p})


print(f'调参台: http://localhost:{A.port}/   root={ROOT}', flush=True)
ThreadingHTTPServer(('127.0.0.1', A.port), H).serve_forever()
