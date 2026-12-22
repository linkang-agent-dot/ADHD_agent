# -*- coding: utf-8 -*-
"""v3 汇总自包含 HTML：主页（B2 已定）+ 任务/排名/奖励，每页并排图 + 部件清单。后续页面追加到 PAGES。"""
import base64, json, html
from pathlib import Path
H = Path(__file__).parent
pm = json.loads((H / "parts_main.json").read_text(encoding="utf-8"))
pp = json.loads((H / "parts_pages.json").read_text(encoding="utf-8"))
PAGES = [("主页（底栏 B2 ✅ 用户 11-16 定）", "v3_main_并排.png", pm["B2"]["parts"]),
         ("任务页", "v3_task_并排.png", pp["task"]), ("排名页", "v3_rank_并排.png", pp["rank"]), ("奖励页", "v3_reward_并排.png", pp["reward"])]
def uri(n): return "data:image/png;base64," + base64.b64encode((H / n).read_bytes()).decode()
def table(rows): return "<table><tr><th>部件</th><th>来源</th><th>说明</th></tr>" + "".join(
    f"<tr><td>{html.escape(r['部件'])}</td><td>{html.escape(r['来源'])}</td><td>{html.escape(r['说明'])}</td></tr>" for r in rows) + "</table>"
sec = "".join(f'<section><h2>{html.escape(t)}</h2><img src="{uri(f)}" alt="{html.escape(t)}">{table(p)}</section>' for t, f, p in PAGES)
body = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>远航赛效果图 v3</title>
<style>:root{{--bg:#1c1e22;--fg:#e8e8e8;--mute:#a9adb5;--acc:#ffd678}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1300px;margin:0 auto;padding:16px}}img{{max-width:100%;height:auto;border-radius:6px;display:block}}h2{{color:var(--acc);font-size:18px;margin-top:32px}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0 20px}}td,th{{border:1px solid #3a3d44;padding:4px 8px;text-align:left;vertical-align:top}}th{{background:#2a2d33}}</style></head><body><main>
<h1>远航赛优化效果图 v3（先复用 → 缺了再生成 → 拼上去）</h1>
<p>底图是 MuMu 实机（11-16，繁中测试包）。部件全部来自 X3 现役切图，<b>目前没有生成件</b>；文字用游戏字体 AlibabaPuHuiTi 渲染。每页的结构、信息和交互都不变，v1 改过逻辑的地方全部退回。底栏按用户定的 B2（IPO 切角牌 + 图标 + 文字，横滑），每页选中自己的页签。标「未实机」的是按 prefab 静态拼的状态。</p>
{sec}<p style="color:var(--mute)">脚本 build_v3_main.py / build_v3_pages.py / build_html_v3.py；整页单图 v3_*.png。v1/v2 保留。</p></main></body></html>"""
(H.parent / "远航赛优化效果图_v3.html").write_text(body, encoding="utf-8"); print("ok")
