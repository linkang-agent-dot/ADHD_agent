# -*- coding: utf-8 -*-
"""
逐级流程版预览页 → 自包含单文件 HTML。

用法：python build-flow-final.py
输入：index-flow.html（开发源，引用 assets/）
输出：memorial-card-preview-flow-final.html（可单独转发，图片/视频全部 base64 内嵌）

两个坑（踩过，别再踩）：
1. html_inline_assets.py 只吃静态 src。JS 模板串或注释里出现 src="${...}" 会让它报
   「存在无法处理的引用」并中止不写输出。所以 index-flow.html 里位图统一走
   顶部隐藏资源池 <img id="art_xxx" src="...">，配置只填 key，渲染后用 data-from 取 src。
2. 那个工具不处理 <video poster="...">，这里单独把 poster 压成 webp 再内嵌。
"""
import base64, io, pathlib, re, subprocess, sys
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
TOOL = pathlib.Path(r"C:\ADHD_agent\KB\方法论\tools\html_inline_assets.py")
SRC = ROOT / "index-flow.html"
OUT = ROOT / "memorial-card-preview-flow-final.html"
POSTER = ROOT / "assets" / "card_lv6_poster.png"

r = subprocess.run([sys.executable, str(TOOL), str(SRC), "-o", str(OUT)],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
print(r.stdout.strip())
if not OUT.exists() or "无法处理" in (r.stdout + r.stderr):
    sys.exit("内嵌失败：检查是否有 JS 动态拼接的 src")

buf = io.BytesIO()
Image.open(POSTER).convert("RGB").resize((600, 904), Image.LANCZOS).save(buf, "WEBP", quality=80)
html = OUT.read_text(encoding="utf-8").replace(
    'poster="assets/card_lv6_poster.png"',
    'poster="data:image/webp;base64,' + base64.b64encode(buf.getvalue()).decode() + '"')
OUT.write_text(html, encoding="utf-8", newline="")

local = [m for m in re.findall(r'(?:src|poster|href)="([^"]{0,80})', html) if m.startswith(("assets", "./", "../"))]
checks = {
    "本机路径残留": local,
    "节点模板数": len(re.findall(r"LevelNodeItem", html)),
    "unity 节点数": len(re.findall(r"data-unity-name=", html)),
    "体积MB": round(OUT.stat().st_size / 1048576, 2),
}
print(checks)
if local or checks["体积MB"] > 15:
    sys.exit("自检未通过")
print("OK ->", OUT)
