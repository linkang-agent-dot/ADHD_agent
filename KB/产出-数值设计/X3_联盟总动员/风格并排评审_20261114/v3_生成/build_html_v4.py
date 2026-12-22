# -*- coding: utf-8 -*-
"""v4 自包含 HTML：主页（B2 定稿）+ 任务/排名/奖励/船队通行证，每页「现状｜v4｜原生标杆」+ 部件清单。"""
import base64, json, html
from pathlib import Path
H = Path(__file__).parent
pm = json.loads((H / "parts_main.json").read_text(encoding="utf-8"))
p4 = json.loads((H / "parts_v4.json").read_text(encoding="utf-8"))
p43 = json.loads((H / "parts_v43.json").read_text(encoding="utf-8"))
p45 = json.loads((H / "parts_v45.json").read_text(encoding="utf-8"))
PAGES = [("主页（底栏 B2 ✅ 已定）", "v3_main_并排.png", pm["B2"]["parts"]),
         ("任务页 · 背景不改，里面的 UI/字体换原生", "v4_task_并排.png", p4["task"]),
         ("排名页 · 背景和前三领奖台不改，只换第4名起的行和本人条", "v4_rank_并排.png", p4["rank"]),
         ("奖励页 · 背景不改，行和汇总条换原生（照 排名獎勵）", "v4_reward_并排.png", p4["reward"]),
         ("__SEP__", None, None),
         ("船队通行证（BP）页 · 照 公會集結令：等级条 + 铜银金船表头，列顺序 等级→免费→远航→船长", "v4_fleet_并排.png", p4["fleet"]),
                  ("功勋页 · 背景不改，军衔卡/行换原生", "v43_merit_并排.png", p43["merit"]),
         ("段位介绍弹窗 ⚠底板会换（弹窗面板）", "v43_league_并排.png", p43["league"]),
         ("名次奖励弹窗 ⚠底板会换（弹窗面板），照 排名獎勵", "v43_rankreward_并排.png", p43["rankreward"]),
         ("军衔晋升弹窗（未实机·prefab 静态拼）· 标题横幅换 VIP 升级同款，去南瓜灯", "v45_meritup_并排.png", p45["meritup"]),
         ("本期功勋弹窗（未实机·prefab 静态拼）⚠底板会换 · 段位横幅保留", "v45_seasonmerit_并排.png", p45["seasonmerit"])]
def uri(n): return "data:image/png;base64," + base64.b64encode((H / n).read_bytes()).decode()
def table(rows): return "<table><tr><th>部件</th><th>来源</th><th>说明</th></tr>" + "".join(
    f"<tr><td>{html.escape(r['部件'])}</td><td>{html.escape(r['来源'])}</td><td>{html.escape(r['说明'])}</td></tr>" for r in rows) + "</table>"
PAGES = [x for x in PAGES if x[0] != "__SEP__"]
sec = "".join(f'<section><h2>{html.escape(t)}</h2><img src="{uri(f)}" alt="{html.escape(t)}">{table(p)}</section>' for t, f, p in PAGES)
sec += """<section><h2>已是原生、不改</h2><ul>
<li><b>通行证购买弹窗：保持现状</b>（用户 11-16 定，含原插画底图；v4.3 的原生弹窗方案撤回）。</li>
<li>活动说明（主页右上「!」）：原生羊皮纸规则窗（截图 S01）。</li>
<li>参赛次数「+」→ 钻石购买确认：原生确认窗（截图 S08）。</li>
<li>推荐任务 / 进界面领奖提示：走通用 UIHelper.ShowMsgBoxOptions。</li>
<li>公会/个人排名切换钮、各页「名次奖励」「查看个人功勋榜」金按钮。</li></ul>
<h2>说明</h2><ul>
<li>军衔晋升、本期功勋两个弹窗在实机上触发不了（要跨过军衔门槛、要等活动结束），「现状」和「新版」都按 prefab 节点坐标和切图静态拼出，图上标了「未实机」，落地后补实机截图对照。</li>
<li>军衔晋升弹窗现在的标题横幅 img_regatta_shop_title 两端挂着南瓜灯，换掉后就没有了。</li>
<li>登船票 UIActvGuildRegattaJoin：票面是远航赛主题插画，建议保留，只换关闭钮/按钮——待用户定。</li></ul></section>"""
body = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>远航赛效果图 v4.5</title>
<style>:root{{--bg:#1c1e22;--fg:#e8e8e8;--mute:#a9adb5;--acc:#ffd678}}body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 "Microsoft YaHei",sans-serif}}
main{{max-width:1400px;margin:0 auto;padding:16px}}img{{max-width:100%;height:auto;border-radius:6px;display:block}}h2{{color:var(--acc);font-size:18px;margin-top:32px}}
table{{border-collapse:collapse;width:100%;font-size:13px;margin:8px 0 20px}}td,th{{border:1px solid #3a3d44;padding:4px 8px;text-align:left;vertical-align:top}}th{{background:#2a2d33}}</style></head><body><main>
<h1>远航赛优化效果图 v4.5 · 背景不改，只把里面的 UI 换成 X3 原生件</h1>
<p>按 11-16 的意见：所有页面<b>背景都不改</b>（v4 奖励页铺的羊皮纸大面板已退回），只把里面的格子、标题、面板、行和字体换成原生件；奖励页照 X3 现役「排名獎勵」的行样式，船队通行证页照「公會集結令」BP，列顺序是 等级 → 免费 → 远航 → 船长。每页三栏：现状｜v4｜原生标杆（都是 MuMu 实机截图）。部件全部复用 X3 现役切图，没有生成件；道具、会徽、头像等数据图从实机截图原样取用；文字用游戏字体，米色底上用棕字，深色底上用奶油字加描边。各页的信息和交互都不变。</p>
{sec}<p style="color:var(--mute)">脚本 build_v4_native.py / build_html_v4.py；标杆截图在 mumu_实机_20261116/N0*。v1/v2/v3 保留。</p></main></body></html>"""
(H.parent / "远航赛优化效果图_v4.5.html").write_text(body, encoding="utf-8"); print("ok")
