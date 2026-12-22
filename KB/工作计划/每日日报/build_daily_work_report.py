"""Render an archived daily work report as one offline HTML file."""
import argparse
from datetime import datetime
import hashlib
import html
import json
from pathlib import Path
import re

ap = argparse.ArgumentParser()
ap.add_argument('source', type=Path)
a = ap.parse_args()
source = a.source.resolve()
raw = source.read_text(encoding='utf-8-sig')
day = source.stem
out = source.with_name(day + '_工作日报_report.html')
esc = html.escape
_, rest = raw.split('【一句话版本】', 1)
short, body = rest.split('【详细版本】', 1)
summaries = [line for line in short.splitlines() if re.match(r'^\d+\. ', line)]
heading = re.compile(r'^(?:[一二三四五六七八九十]+、|今日 timeline 完成情况)')
sections = []
for line in body.splitlines():
    if heading.match(line):
        sections.append({'title': line, 'lines': []})
    elif sections and line.strip() and not line.startswith('═'):
        sections[-1]['lines'].append(line)
assert len(sections) == 12, len(sections)

nav, articles = [], []
for i, section in enumerate(sections, 1):
    ident = 'topic-' + str(i)
    title = section['title']
    nav.append(f'<a href="#{ident}"><span>{i:02}</span>{esc(title)}</a>')
    paragraphs = []
    for line in section['lines']:
        cls = 'subpoint' if line.startswith('  - ') else 'point'
        paragraphs.append(f'<p class="{cls}">{esc(line)}</p>')
    updated = ' updated' if title.startswith('四、') else ''
    badge = '<span class="badge">11.09 补记</span>' if updated else ''
    articles.append(f'<details class="topic{updated}" id="{ident}" open><summary><span class="number">{i:02}</span><h2>{esc(title)}</h2>{badge}<span class="toggle">＋</span></summary><div class="topic-body">{"".join(paragraphs)}</div></details>')

case = Path('C:/ADHD_agent/KB/产出-数值设计/X3_11月黑五节日/OAP网页累充/退款追回实测_20261105')
links = [(source.as_uri(), '更新后的日报原文'),
         ((case / 'OAP退款验证_完整用例与执行记录.html').as_uri(), 'OAP完整测试记录'),
         ((case / '真实部分退款复查_20261109.md').as_uri(), '真实退款证据说明')]
link_html = ''.join(f'<a href="{esc(url, quote=True)}">{esc(label)} ↗</a>' for url, label in links)
summary_html = ''.join(f'<li>{esc(re.sub(r"^\d+\. ", "", line))}</li>' for line in summaries)
template = r'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>11月6日工作日报 · 更新版</title>
<style>
:root{--ink:#172e35;--muted:#536b70;--paper:#f3f3ed;--line:#d5deda;--green:#146357;--warm:#b46034}*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:26px}body{margin:0;color:var(--ink);background:var(--paper);font:16px/1.85 "Microsoft YaHei","PingFang SC",sans-serif}a{color:var(--green);text-underline-offset:4px}button,input{font:inherit}button{cursor:pointer;border:1px solid #b9c9c3;border-radius:5px;padding:8px 15px;color:var(--ink);background:transparent}button:hover{background:#e4ece7}aside{position:fixed;inset:0 auto 0 0;width:265px;border-right:1px solid var(--line);padding:32px 23px;overflow:auto;background:#eaf0e9}.brand{font-size:17px;font-weight:bold;letter-spacing:2px;margin-bottom:30px}.issue{font-size:14px;letter-spacing:2px;color:var(--muted)}nav{display:grid;gap:8px}nav a{display:flex;gap:10px;font-size:14px;line-height:1.55;color:var(--muted);text-decoration:none;padding:9px 0}nav span{font-family:monospace;color:var(--green);padding-top:1px}nav a:hover{color:var(--green)}main{margin-left:265px;max-width:1260px;padding:38px 66px 80px}.topline{display:flex;justify-content:space-between;align-items:center;gap:20px;border-bottom:1px solid var(--line);padding-bottom:20px}.eyebrow{font:14px/1.5 monospace;letter-spacing:2px;color:var(--green)}.hero{padding:42px 0 27px}.hero-head{display:flex;align-items:center;gap:28px}.date{font:70px/1 Georgia,"Times New Roman",serif;letter-spacing:-4px;color:var(--green)}h1{font-family:"Noto Serif CJK SC",SimSun,serif;font-size:38px;line-height:1.4;margin:0 0 5px}.subtitle{margin:0;color:var(--muted);font-size:15px}.notice{background:var(--ink);color:#f0f6f0;border-left:5px solid #77b99c;padding:20px 25px;margin:20px 0 28px}.notice strong{font-size:19px}.notice p{margin:7px 0 0;color:#d0e2da}.notice a{color:#c9e9d5}.quick{background:#fff;border:1px solid var(--line);padding:24px 30px;margin-bottom:28px}h2{font-size:21px;margin:0;line-height:1.6}.quick ol{padding-left:24px;margin:12px 0 0;columns:2;column-gap:35px}.quick li{break-inside:avoid;margin:0 0 9px;padding-left:4px}.tools{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:22px;align-items:center}.tools input{min-width:200px;flex:1;border:1px solid #b9c9c3;padding:9px 14px;border-radius:5px;background:#fff}.count{font-size:14px;color:var(--muted);white-space:nowrap}.topic{background:#fff;border:1px solid var(--line);margin:0 0 18px;scroll-margin-top:22px}.topic.updated{border-top:4px solid var(--green)}summary{list-style:none;cursor:pointer;padding:22px 25px;display:flex;gap:14px;align-items:flex-start}summary::-webkit-details-marker{display:none}.number{color:var(--green);font:16px/2 monospace}summary h2{flex:1}.toggle{font-size:24px;line-height:1.4;color:var(--muted)}details[open] .toggle{transform:rotate(45deg)}.badge{background:#e8f1e8;color:var(--green);font-size:14px;white-space:nowrap;padding:2px 9px;border-radius:3px}.topic-body{padding:0 28px 23px 57px;border-top:1px solid #edf0ed}.point{margin:15px 0;overflow-wrap:anywhere}.subpoint{margin:8px 0 8px 18px;padding-left:14px;border-left:2px solid #d6e2da;overflow-wrap:anywhere}.links{display:flex;gap:20px;flex-wrap:wrap;font-size:14px;margin:28px 0}.empty{padding:30px;background:#fff;border:1px solid var(--line);color:var(--muted)}[hidden]{display:none!important}footer{border-top:1px solid var(--line);padding-top:20px;font-size:14px;color:var(--muted)}.archive-note{margin-top:12px;font-size:14px;color:var(--muted)}
@media(max-width:1050px){aside{width:220px;padding:25px 17px}main{margin-left:220px;padding:30px}.quick ol{columns:1}.date{font-size:60px}h1{font-size:32px}}@media(max-width:700px){aside{position:static;width:auto;padding:18px 22px;border-right:0;border-bottom:1px solid var(--line)}.brand{margin:0}aside .issue,nav{display:none}main{margin:0;padding:23px 18px 45px}.hero{padding:28px 0 12px}.hero-head{gap:18px}.date{font-size:53px;letter-spacing:-3px}h1{font-size:27px}.subtitle{font-size:14px}.topline{gap:12px}.topline .eyebrow{font-size:14px;letter-spacing:0}.notice{padding:17px}.quick{padding:20px}.quick ol{font-size:16px}summary{padding:18px 15px;flex-wrap:wrap;gap:9px}summary h2{font-size:19px;min-width:210px}.badge{margin-left:25px}.toggle{display:none}.topic-body{padding:0 18px 18px}.subpoint{margin-left:8px}.tools input{width:100%}.links{gap:12px}}
@media print{aside,.tools,.topline button{display:none}main{margin:0;max-width:none;padding:0}body{background:#fff;font-size:12pt}.hero{padding:15px 0}.notice{background:#eff4ed;color:#172e35}.notice p{color:#172e35}.quick ol{columns:1}.topic{break-inside:auto}.topic summary{break-after:avoid}.topic-body{padding-left:20px}.links{display:none}a{color:inherit}.date{font-size:50px}}
</style></head><body>
<aside><div class="brand">WORK / JOURNAL</div><p class="issue">2026 · NOVEMBER · 06</p><nav>@@NAV@@</nav></aside>
<main><div class="topline"><span class="eyebrow">X3 · DAILY WORK REPORT</span><button id="print">打印 / 保存 PDF</button></div>
<header class="hero"><div class="hero-head"><div class="date">11.06</div><div><h1>工作日报</h1><p class="subtitle">2026 年 11 月 6 日 · 周五</p></div></div><p class="archive-note">更新于 @@GENERATED@@ · 保留当日工作记录，补入 OAP 后续验证结果。</p></header>
<div class="notice"><strong>OAP 旧结论已纠正</strong><p>欠款正常下线冷加载复验通过；真实买领及部分退款处理已取证。$99.99 本金已回收，剩累计 600、金砖 755、欠款 0。失去支撑档位的返利追回仍待实测。</p><p>补记日期：11 月 9 日。其他事项沿用 11 月 6 日收工口径。</p></div>
<section class="quick"><h2>当日工作速览</h2><ol>@@SUMMARIES@@</ol></section>
<div class="tools"><input id="search" type="search" aria-label="搜索日报" placeholder="搜索主题、编号或内容"><button id="expand">全部展开</button><button id="collapse">全部收起</button><span class="count" id="count"></span></div>
<div id="topics">@@ARTICLES@@</div><div class="empty" id="empty" hidden>没有匹配内容，试试 OAP、老虎机或补偿。</div>
<div class="links">@@LINKS@@</div><footer>原始日报已备份，更新后的 TXT 与本页内容同源。网页完全离线可读，无外部字体、脚本或图片依赖。</footer>
<script id="report-source" type="application/json">@@SOURCE_JSON@@</script>
<script>(()=>{const items=[...document.querySelectorAll('.topic')],search=document.querySelector('#search'),count=document.querySelector('#count');function filter(){let n=0;const q=search.value.toLowerCase().trim();items.forEach(x=>{x.hidden=!!q&&!x.textContent.toLowerCase().includes(q);if(!x.hidden){n++;if(q)x.open=true}});count.textContent=`显示 ${n} / ${items.length} 个主题`;document.querySelector('#empty').hidden=n!==0}search.addEventListener('input',filter);document.querySelector('#expand').onclick=()=>items.filter(x=>!x.hidden).forEach(x=>x.open=true);document.querySelector('#collapse').onclick=()=>items.forEach(x=>x.open=false);document.querySelectorAll('nav a').forEach(a=>a.onclick=()=>{search.value='';filter();document.querySelector(a.hash).open=true});document.querySelector('#print').onclick=()=>window.print();let saved;window.addEventListener('beforeprint',()=>{saved={q:search.value,open:items.map(x=>x.open)};search.value='';filter();items.forEach(x=>x.open=true)});window.addEventListener('afterprint',()=>{if(saved){search.value=saved.q;filter();items.forEach((x,i)=>x.open=saved.open[i])}});filter()})();</script></main></body></html>'''
values = {'NAV': ''.join(nav), 'SUMMARIES': summary_html, 'ARTICLES': ''.join(articles),
          'LINKS': link_html, 'GENERATED': datetime.now().strftime('%Y-%m-%d %H:%M'),
          'SOURCE_JSON': json.dumps({'source': str(source), 'text': raw}, ensure_ascii=False).replace('<', '\\u003c')}
rendered = re.sub(r'@@([A-Z_]+)@@', lambda m: values[m[1]], template)
assert not re.search(r'@@[A-Z_]+@@', rendered)
out.write_text(rendered, encoding='utf-8')
print(json.dumps({'html': str(out), 'bytes': out.stat().st_size, 'sections': len(sections),
                  'sha256': hashlib.sha256(out.read_bytes()).hexdigest()}, ensure_ascii=False))
