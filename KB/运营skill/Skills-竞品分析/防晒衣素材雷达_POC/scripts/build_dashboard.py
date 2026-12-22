import base64
import html
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_references" / "selected_10.json"
OUT = ROOT / "07_抖音素材雷达看板_FINAL.html"


def esc(value) -> str:
    return html.escape(str(value or "—"), quote=True)


def image_data(relative_path: str) -> str:
    path = ROOT / relative_path
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def hook_group(family: str) -> str:
    if family in {"痛点共鸣型", "反常识避雷型"}:
        return "痛点 / 避雷"
    if family in {"价格机会型", "价格锚定型", "低价反差型"}:
        return "价格 / 促单"
    if family in {"省钱揭秘型", "人群异议型", "适配范围型"}:
        return "知识 / 人群"
    return "审美 / 展示"


records = json.loads(DATA.read_text(encoding="utf-8"))
cards = []
for rank, item in enumerate(records, 1):
    hook = item["hook_analysis"]
    first15 = "".join(
        f"""<div class="beat">
          <time>{esc(row['time'])}</time>
          <div><b>{esc(row['line'])}</b><p>{esc(row['job'])}</p><small>画面：{esc(row['visual'])}</small></div>
        </div>"""
        for row in hook["first15"]
    )
    whole_timeline = "".join(
        f"<li><time>{esc(row['time'])}</time><span>{esc(row['content'])}</span></li>"
        for row in item["timeline"]
    )
    risks = "".join(f"<li>{esc(risk)}</li>" for risk in item["risks"])
    metrics = item.get("metrics", {})
    metric_text = " · ".join(
        f"{label}{metrics[key]}" for label, key in (("赞", "digg"), ("藏", "collect"), ("评", "comment"), ("转", "share"))
        if metrics.get(key) is not None
    )
    group = hook_group(item["hook_family"])
    cards.append(f"""
    <article class="card" data-group="{esc(group)}">
      <div class="visual">
        <img src="{image_data(item['cover'])}" alt="{esc(item['title'])}">
        <span class="rank">{rank:02d}</span><span class="duration">{esc(item['duration'])}</span>
        <div class="visual-label"><b>{esc(item['video_class'])}</b><span>{esc(item['hook_family'])}</span></div>
      </div>
      <div class="content">
        <div class="source"><span>{esc(item['account'])}</span><span>{esc(metric_text)}</span></div>
        <h2>{esc(item['title'])}</h2>
        <section class="hook-quote"><span>钩子开场原句</span><p>“{esc(item['hook'])}”</p></section>
        <div class="logic">
          <div><span>锁定谁</span><p>{esc(hook['target_user'])}</p></div>
          <div><span>核心矛盾</span><p>{esc(hook['core_conflict'])}</p></div>
          <div class="wide"><span>钩子公式</span><p>{esc(hook['formula'])}</p></div>
        </div>
        <section class="breakdown">
          <h3><span>0–15s</span> 每一段在完成什么</h3>
          {first15}
        </section>
        <section class="diagnosis">
          <div class="works"><b>为什么能留人</b><p>{esc(hook['why_it_stops'])}</p></div>
          <div class="weak"><b>当前短板</b><p>{esc(hook['weakness'])}</p></div>
        </section>
        <section class="template"><b>可复用钩子骨架</b><p>{esc(hook['reusable_template'])}</p></section>
        <div class="actions">
          <a href="{esc(item['url'])}" target="_blank" rel="noreferrer">原视频 ↗</a>
          <button type="button" onclick="toggleMore(this)">整片承接与风险</button>
        </div>
        <section class="more">
          <div class="core"><b>15秒后的承接逻辑</b><p>{esc(hook['core_logic'])}</p></div>
          <ol>{whole_timeline}</ol>
          <div class="risks"><b>表达风险</b><ul>{risks}</ul></div>
          <p class="evidence">完整本地视频 + 每2秒抽帧 + 本地转写 + 人工画面复核；天镜消耗待接入。</p>
        </section>
      </div>
    </article>""")

groups = ["全部", "痛点 / 避雷", "价格 / 促单", "知识 / 人群", "审美 / 展示"]
filters = "".join(
    f'<button class="{"active" if i == 0 else ""}" data-filter="{esc(group)}" onclick="filterCards(this)">{esc(group)}</button>'
    for i, group in enumerate(groups)
)

page = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>防晒衣前15秒钩子雷达</title>
<style>
:root{{--bg:#0b0d0f;--panel:#15191d;--panel2:#1b2025;--line:#303840;--text:#f3f5f6;--muted:#939da6;--acid:#d5ff35;--cyan:#62e6ff;--orange:#ffbf69;--red:#ff887a}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}} body{{margin:0;background:var(--bg);color:var(--text);font-family:"Microsoft YaHei UI","PingFang SC",sans-serif;overflow-x:hidden}}
button,a{{font:inherit}} .shell{{width:min(1480px,calc(100% - 36px));margin:auto;padding:24px 0 70px}}
header{{display:flex;justify-content:space-between;align-items:flex-end;gap:24px;padding:10px 0 22px;border-bottom:1px solid var(--line)}} h1{{font-size:clamp(30px,4vw,52px);letter-spacing:-.045em;line-height:1;margin:0}} h1 em{{font-style:normal;color:var(--acid)}}
.subtitle{{margin:10px 0 0;color:var(--muted);font-size:13px}} .rules{{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}} .rules span{{padding:8px 10px;border:1px solid var(--line);border-radius:7px;background:var(--panel);font-size:12px;color:var(--muted)}} .rules b{{color:var(--acid);margin-right:5px}}
.toolbar{{display:flex;justify-content:space-between;align-items:center;gap:18px;padding:17px 0 15px;position:sticky;top:0;z-index:20;background:rgba(11,13,15,.95);backdrop-filter:blur(12px)}} .filters{{display:flex;gap:8px;overflow-x:auto;scrollbar-width:none}} .filters button{{border:1px solid var(--line);background:var(--panel);color:var(--muted);border-radius:999px;padding:8px 13px;white-space:nowrap;cursor:pointer}} .filters button.active,.filters button:hover{{background:var(--acid);border-color:var(--acid);color:#111}} .counter{{color:var(--muted);font-size:12px;white-space:nowrap}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px;align-items:start}} .card{{min-width:0;border:1px solid var(--line);border-radius:12px;overflow:hidden;background:var(--panel)}} .card.hidden{{display:none}}
.visual{{height:238px;position:relative;overflow:hidden;background:#222}} .visual img{{width:100%;height:100%;object-fit:cover;object-position:center 25%;display:block}} .visual:after{{content:"";position:absolute;inset:42% 0 0;background:linear-gradient(transparent,rgba(0,0,0,.82))}}
.rank,.duration{{position:absolute;z-index:2;top:12px;padding:6px 8px;border-radius:5px;font-size:12px;font-weight:900}} .rank{{left:12px;background:var(--acid);color:#111}} .duration{{right:12px;background:rgba(0,0,0,.75)}} .visual-label{{position:absolute;z-index:2;left:14px;right:14px;bottom:13px;display:flex;align-items:end;justify-content:space-between;gap:10px}} .visual-label b{{font-size:18px}} .visual-label span{{padding:5px 8px;border:1px solid rgba(255,255,255,.35);border-radius:5px;background:rgba(0,0,0,.35);font-size:11px;color:var(--cyan)}}
.content{{padding:15px;min-width:0}} .source{{display:flex;justify-content:space-between;gap:12px;color:var(--muted);font-size:11px}} .source span:last-child{{text-align:right}} h2{{font-size:19px;line-height:1.35;margin:9px 0 12px;overflow-wrap:anywhere}}
.hook-quote{{border-left:4px solid var(--acid);padding:10px 12px;background:var(--panel2)}} .hook-quote span,.logic span,.template>b{{font-size:10px;color:var(--muted);letter-spacing:.08em}} .hook-quote p{{font-size:16px;line-height:1.5;font-weight:800;margin:5px 0 0}}
.logic{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:9px}} .logic>div{{padding:9px 10px;border:1px solid var(--line);border-radius:7px}} .logic .wide{{grid-column:1/-1;background:rgba(98,230,255,.045);border-color:rgba(98,230,255,.25)}} .logic p{{font-size:12px;line-height:1.5;margin:4px 0 0}} .logic .wide p{{color:var(--cyan);font-weight:700}}
.breakdown{{margin-top:14px}} .breakdown h3{{display:flex;align-items:center;gap:8px;font-size:12px;margin:0 0 8px}} .breakdown h3 span{{background:var(--acid);color:#111;padding:4px 6px;border-radius:4px}} .beat{{display:grid;grid-template-columns:48px 1fr;gap:9px;padding:9px 0;border-top:1px solid var(--line)}} .beat time{{font-size:11px;font-weight:900;color:var(--cyan)}} .beat b{{font-size:13px;line-height:1.45}} .beat p{{font-size:12px;line-height:1.45;color:#d3d8dc;margin:4px 0}} .beat small{{display:block;color:var(--muted);font-size:10px;line-height:1.4}}
.diagnosis{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:10px}} .diagnosis>div{{padding:10px;border-radius:7px;border:1px solid var(--line)}} .diagnosis b,.core b,.risks>b{{font-size:11px}} .diagnosis p,.core p{{font-size:12px;line-height:1.5;margin:5px 0 0}} .works b{{color:var(--acid)}} .weak b{{color:var(--orange)}}
.template{{margin-top:8px;padding:10px 11px;border:1px dashed rgba(213,255,53,.45);border-radius:7px;background:rgba(213,255,53,.035)}} .template>b{{color:var(--acid)}} .template p{{font-size:12px;line-height:1.55;margin:5px 0 0}}
.actions{{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:11px}} .actions a,.actions button{{min-width:0;text-align:center;text-decoration:none;border:1px solid var(--line);border-radius:7px;background:transparent;color:var(--text);padding:9px 4px;font-size:12px;cursor:pointer}} .actions a:hover,.actions button:hover{{color:var(--acid);border-color:var(--acid)}}
.more{{display:none;margin-top:13px;padding-top:12px;border-top:1px solid var(--line)}} .more.open{{display:block}} .core{{padding:10px;background:var(--panel2);border-radius:7px}} .core b{{color:var(--cyan)}} .more ol{{list-style:none;padding:0;margin:10px 0}} .more ol li{{display:grid;grid-template-columns:58px 1fr;gap:8px;padding:7px 0;border-top:1px dashed var(--line);font-size:11px;line-height:1.45}} .more ol time{{color:var(--cyan);font-weight:800}} .risks ul{{padding-left:17px;color:var(--red);font-size:11px;line-height:1.5}} .evidence{{font-size:10px;color:var(--muted);line-height:1.5}}
.footnote{{margin-top:18px;padding:13px 15px;border:1px solid var(--line);border-radius:9px;color:var(--muted);font-size:12px;line-height:1.6}} .footnote b{{color:var(--text)}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}}}
@media(max-width:620px){{.shell{{width:auto;margin:0 10px;padding-top:13px}} header{{align-items:flex-start;flex-direction:column}} .rules{{justify-content:flex-start}} .toolbar{{align-items:flex-start;flex-direction:column;gap:9px}} .counter{{display:none}} .filters{{width:100%}} .grid,.card{{width:calc(100vw - 20px);max-width:calc(100vw - 20px)}} .visual{{height:210px}} .source span:last-child{{display:none}} h2{{font-size:18px}} .logic,.diagnosis{{grid-template-columns:1fr}} .logic .wide{{grid-column:auto}} .visual-label b{{font-size:16px}}}}
</style>
</head>
<body>
<main class="shell">
  <header>
    <div><h1>防晒衣<em>前15秒</em>钩子雷达</h1><p class="subtitle">先看为什么停留，再看15秒后怎么承接；分类、矛盾、公式、逐秒任务全部落到单条视频。</p></div>
    <div class="rules"><span><b>10</b>真人短口播</span><span><b>0–15s</b>主分析区</span><span><b>待接入</b>天镜消耗</span></div>
  </header>
  <div class="toolbar"><div class="filters">{filters}</div><span class="counter">显示 <b id="visibleCount">{len(records)}</b> / {len(records)}</span></div>
  <section class="grid">{''.join(cards)}</section>
  <div class="footnote"><b>分类口径：</b>“视频分类”描述整条片子的内容形态；“钩子类型”只描述前15秒用什么机制抢停留。后续接入天镜后，应按钩子类型汇总消耗、3秒/5秒留存和转化，而不是用点赞替代投放表现。</div>
</main>
<script>
function filterCards(button){{document.querySelectorAll('.filters button').forEach(x=>x.classList.remove('active'));button.classList.add('active');const f=button.dataset.filter;let n=0;document.querySelectorAll('.card').forEach(card=>{{const ok=f==='全部'||card.dataset.group===f;card.classList.toggle('hidden',!ok);if(ok)n++}});document.getElementById('visibleCount').textContent=n}}
function toggleMore(button){{const more=button.closest('.content').querySelector('.more');more.classList.toggle('open');button.textContent=more.classList.contains('open')?'收起整片':'整片承接与风险'}}
</script>
</body>
</html>"""

OUT.write_text(page, encoding="utf-8")
print(f"WROTE {OUT} ({OUT.stat().st_size} bytes, {len(records)} cards)")
