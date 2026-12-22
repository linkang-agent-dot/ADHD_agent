# -*- coding: utf-8 -*-
"""生成 远航赛优化效果图_v2.html（单文件自包含，图片 data URI 内嵌）。读 v2_work/v2_notes.json + 三张四栏图。"""
import base64, json, html
from pathlib import Path
R = Path(__file__).parent; W = R / "v2_work"
notes = json.loads((W / "v2_notes.json").read_text(encoding="utf-8"))["notes"]
items = [("v2_01_底栏页签_四栏.png", "tabbar", "① 底栏页签（远航赛自带 6 页签，公会入口进入时显示）"),
         ("v2_02_主页5入口_四栏.png", "topnav", "② 主页 5 个功能入口"),
         ("v2_03_任务页_四栏.png", "board", "③ 任务页（v1 的逻辑改动全部退回）")]
def uri(p): return "data:image/png;base64," + base64.b64encode((W / p).read_bytes()).decode()
sec = []
for f, k, t in items:
    li = "".join(f"<li>{html.escape(n)}</li>" for n in notes[k])
    sec.append(f'<section><h2>{t}</h2><img src="{uri(f)}" alt="{html.escape(t)}"><ul>{li}</ul></section>')
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>远航赛效果图 v2</title><style>
:root{{--bg:#1c1e22;--fg:#e8e8e8;--mute:#a9adb5;--acc:#ffd678}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1500px;margin:0 auto;padding:16px}} h1{{font-size:22px}} h2{{font-size:18px;color:var(--acc);margin-top:28px}}
img{{width:100%;height:auto;border-radius:6px;display:block}} ul{{color:var(--mute)}} .tag{{background:#4a3b12;color:var(--acc);padding:2px 8px;border-radius:4px}}
</style></head><body><main>
<h1>远航赛优化效果图 v2 · 第一部分三处 <span class="tag">待用户定方向</span></h1>
<p>每张图四栏：现状（MuMu 实机 11-16，繁中测试包 0.10.4742）｜v1（11-14）｜<b>v2</b>｜标杆＝联盟IPO 现役（MuMu 实机）。原则：节点、位置、交互、信息都不动，只换材质和底图；所用切图全部是 X3 现役件，文字用正黑体示意。按推荐先做：6 页签压窄切角牌、5 入口改黑胶囊，这两点都待用户定。</p>
<p>实机发现：从「酒馆活动」进入时，底部显示的是活动中心公共页签（各活动共用），远航赛自带的 6 页签只在从<b>公会界面 → 公会远航赛</b>进入时才显示。①改的是后者；活动中心公共页签属于共用件，不在本次范围。</p>
{''.join(sec)}
<p style="color:var(--mute)">生成：build_effects_v2.py → build_html_v2.py；实机截图 mumu_实机_20261116/；prefab 实测 v2_work/inspection.json。v1 保留不覆盖。</p>
</main></body></html>"""
out = R / "远航赛优化效果图_v2.html"; out.write_text(page, encoding="utf-8"); print(out, len(page) // 1024, "KB")
