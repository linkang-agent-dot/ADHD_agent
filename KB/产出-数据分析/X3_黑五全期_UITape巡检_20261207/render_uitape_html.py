"""Render the two offline reports without querying the warehouse again."""
from datetime import datetime
import csv
import html
import json
import re
from pathlib import Path
import markdown

ROOT=Path(__file__).resolve().parent
SRC=ROOT/"web_source"

def txt(f):
    return f.read_text(encoding="utf-8")

def ev(name):
    d=json.loads(txt(ROOT/"evidence"/(name+".json")))
    assert type(d["data"]) is list and len(d["data"])==d["row_count"],name
    return d

def read_csv(name):
    with (ROOT/name).open(encoding="utf-8-sig",newline="") as f:
        return list(csv.DictReader(f))

def number(s):
    return int(s) if s not in (None,"") else None

def md(s):
    value=markdown.markdown(s,extensions=["tables","fenced_code","sane_lists"])
    return re.sub(r"(<table>.*?</table>)",r'<div class="tablebox" role="region" aria-label="巡检证据表" tabindex="0">\1</div>',value,flags=re.S)

labels={
 'UIActvMainPanel':'活动中心','UIActvCalendar':'通用活动日历','UIActvCrafting':'福箱','UIActvFlashSale':'限时抢购',
 'UIActvPuzzle':'拼图','UIActvResignLogin':'签到复用页','UIActvVoyage':'大富翁','UIActvWishingPool':'许愿池','UICardBookFestival':'鉴藏册',
 'UIActvPreorderPack':'预购礼包','UIActvSavingCard':'省省卡','UICombinationPack':'通用组合礼包窗','UIActvUnionRechargeBargainMain':'团购',
 'UIDigKeys':'挖孔主界面','UIDigKeysPack':'挖孔礼包','UIDigKeysShop':'挖孔兑换','UIDigKeysResult':'挖孔结算',
 'UIActivityFishGame':'钓鱼主界面','UIFishBasket':'鱼篓','UIFishingShop':'钓鱼兑换','UISlotMachine':'星辰命运轮','UISlotMachineDaily':'命运轮日常'
}
screens=[]
matched=[]
for p in ("w1","w2","w3"):
    screens.extend(dict(phase=p.upper(),**r) for r in ev("03_screens_os_"+p)["data"])
    matched.extend(dict(phase=p.upper(),**r) for r in ev("04_matched_cfg_"+p)["data"])
keys={(x["phase"],x["win"],x["os"]):x for x in screens}
match={(x["phase"],x["cfg"],x["os"]):x for x in matched}
activities=[]
for r in read_csv("activity_coverage.csv"):
    assert r["已查"]=="是"
    item=dict(cfg=r["cfg"],name=r["模块"],win=r["窗口"],servers=number(r["观测参与服数"]),
              start=r["实例最早开始_北京"],end=r["实例最晚结束_北京"],clicks=number(r["页签手动点击"]),tabs=number(r["页签总行"]))
    item["seen"]=bool(item["servers"] or item["tabs"])
    activities.append(item)
date_range=ev("01_exact_tabs_full")["range_bjt"]
mask=next(x for x in ev("06_hotspots_d1201_UIActvVoyage")["data"] if x["typ"]=="D" and x["path"]=="Root/Sp_Mask")
def interval(os):
    vals=[keys[p,"UICardBookFestival",os]["hitch_row_pct"] for p in ("W1","W2","W3")]
    return f"{min(vals):.2f}%–{max(vals):.2f}%"
v={
 "days": (datetime.fromisoformat(date_range[1])-datetime.fromisoformat(date_range[0])).days,
 "activity_ids":len(activities),"mask_events":mask["events"],"mask_users":mask["users"],
 "card_android":interval("android"),"card_ios":interval("ios"),
 "checkin_panel":keys["W3","UIActvResignLogin","android"]["dead_tap_pct"],
 "checkin_matched":match["W3","101412","android"]["dead_tap_pct"],
}
gt={"range_bjt":date_range,"headlines":v,"window_labels":labels,"screens":screens,"matched":matched,"activities":activities}
(ROOT/"html_ground_truth.json").write_text(json.dumps(gt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
mdsrc=txt(ROOT/"README.md")
seg=mdsrc.split("## 分段数据",1)[1]
scope,more=seg.split("## 归因和录像",1)
attrib,replays=more.split("### 录像看到了什么",1)
replays,method=replays.split("## 口径与复跑",1)
graphic="""<svg class="hero-graphic" aria-hidden="true" viewBox="0 0 350 272" fill="none">
<path d="M60 179h255M60 196h255M60 212h255" stroke="#bfdacc" opacity=".33"/>
<circle cx="240" cy="130" r="95" stroke="#f1c65e" opacity=".55"/><circle cx="240" cy="130" r="68" stroke="#f1c65e" opacity=".65"/>
<circle cx="240" cy="130" r="34" stroke="#a4ead1" stroke-dasharray="3 5"/><path d="M240 13v234M129 130h220" stroke="#b3e0ce" opacity=".45"/>
<path d="M58 178l34-17 25 9 32-42 28 7 32-32 31 27 29-75 32 21 19-18" stroke="#f1c65e" stroke-width="2"/>
<path d="M60 194l50-12 31 4 30-16 25 3 27-10 17 7 35-20 42 5" stroke="#76c9a9" stroke-width="1.5"/><circle cx="240" cy="130" r="5" fill="#f1c65e"/>
</svg>"""
icon="""<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6m0 6v6M3 12h6m6 0h6"/></svg>"""
flash=next(a for a in activities if a["cfg"]=="101049")
cl={
 "FLASH_SERVERS":str(flash["servers"]),"FLASH_CLICKS":f"{flash['clicks']:,}",
 "GRAPHIC":graphic,"DAYS":str(v["days"]),"CFG_COUNT":str(len(activities)),
 "MASK_COUNT":f"{v['mask_events']:,}","MASK_USERS":f"{v['mask_users']:,}",
 "CARD_A_RANGE":v["card_android"],"CARD_I_RANGE":v["card_ios"],
 "CHECKIN_PANEL":f"{v['checkin_panel']:.2f}%","CHECKIN_MATCH":f"{v['checkin_matched']:.2f}%",
 "ATTRIBUTION":md(attrib.replace("### 活动 ID 对账结果","").replace("实例窗见上文","实例窗见下方活动清单").strip()),
 "REPLAYS":md(replays.strip()),"METHODOLOGY":md(method.strip()),
 "ORIGINAL_TABLES":md(scope.strip()),
}

def combined_fragment():
    report=txt(SRC/"report.fragment.html")
    plan=txt(SRC/"plan.fragment.html")
    report=report.replace("Telemetry review · 2026 / 11—12","01 / 黑五巡检 · 02 / 圣诞方案 · 2026")
    report=report.replace(
        "签到和礼包等复用窗口保留活动 ID 边界。</p></div>",
        '签到和礼包等复用窗口保留活动 ID 边界。</p><div class="plan-jump"><a class="main-cta" href="#plan-start">直接看优化方案</a><a href="#wheel">转盘和外层礼包怎么验</a></div></div>',
        1)
    for source,target,cta in (
        ("tape","voyage","看遮罩方案"),
        ("metrics","book","看鉴藏册方案"),
        ("attribution","reuse","看签到与福箱方案"),
    ):
        pattern=rf'<a class="decision" href="#{source}">(.*?)</a>'
        html_ctas=f'<div class="decision-actions"><a href="#{source}">看证据</a><a href="#{target}">{cta}</a></div>'
        report,n=re.subn(pattern,lambda m:'<article class="decision">'+m[1]+html_ctas+'</article>',report,count=1,flags=re.S)
        assert n==1,(source,target)
    pre,method=report.split('<section id="method">',1)
    method='<section id="method">'+method
    method,ending=method.split('<footer class="foot">',1)
    extra_ending=ending.split('</footer>',1)[1]
    intro="""<section id="plan-start" class="part-break" aria-labelledby="plan-heading">
      <div class="eyebrow">02 / Evidence → Actions</div>
      <h2 id="plan-heading">体验优化与验收</h2>
      <p>黑五观测用来排优先级。圣诞按实际开场和复现定改法，黑五鱼篓、挖孔和命运轮等保留为独立专项。</p>
      <div class="plan-jump"><a href="#priority">判定先做什么</a><a href="#work">查看修改与验收</a><a href="#check">看上线复查</a><a href="#tape">回看黑五路径证据</a></div>
      </section>"""
    plan=plan[plan.index('<section id="priority">'):plan.index('<footer class="foot">')]
    for key,source in (("大富翁只在必要时挡输入","tape"),("鉴藏册首开先能操作，再补重资源","metrics"),("福箱和日历先分清页面与活动","attribution")):
        prefix=plan.index(key)
        pos=plan.index('</article>',prefix)
        plan=plan[:pos]+f'<div class="task-source"><a href="#{source}">回看巡检证据</a></div>'+plan[pos:]
    return (pre+'<div class="plan">'+intro+plan+'</div>'+method+
        '<footer class="foot">X3 · 黑五 UI Tape 巡检与圣诞优化 · Datain 聚合快照 · 2026-12-07</footer>'+extra_ending)

CSS=txt(SRC/"shared.css")
for kind,filename,title,subtitle,links in (
 ("report","X3_BlackFriday_UITape_Report.html","黑五全期 UI Tape 巡检","24 天 · 北京时间",[
  ("overview","总览"),("metrics","窗口指标"),("attribution","活动归因"),("tape","录像路径"),("method","口径说明")]),
 ("plan","X3_Christmas_W1_UITape_Optimization.html","圣诞 W1 体验优化方案","执行建议 · 方案未上线",[
  ("plan-start","方案总览"),("priority","优先级"),("work","修改与验收"),("bf-followup","黑五专项"),("check","上线复看"),("plan-sources","证据范围")]),
 ("combined","X3_UITape_BlackFriday_Review_and_Optimization.html","黑五 UI Tape 巡检与优化","黑五全期 · 圣诞 W1",[
  ("overview","总览"),("metrics","窗口指标"),("attribution","活动归因"),("tape","录像证据"),
  ("plan-start","优化方案"),("work","修改与验收"),("bf-followup","黑五专项"),("check","上线复看"),("method","数据口径")])
):
    fragment=combined_fragment() if kind=="combined" else txt(SRC/(kind+".fragment.html"))
    fragment=re.sub(r"%%([A-Z0-9_]+)%%",lambda m:cl[m[1]],fragment)
    sidebar="".join(f'<a href="#{ref}"><span class="nav-no">{i:02d}</span>{name}</a>' for i,(ref,name) in enumerate(links))
    scripts=""
    if kind in ("report","combined"):
        payload=json.dumps(gt,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c")
        scripts=f'<script type="application/json" id="report-data">{payload}</script><script>{txt(SRC/"report.js")}</script>'
    t=html.escape(title)
    page=f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><style>{CSS}</style></head>
<body class="{kind}"><a class="skip" href="#content">跳至内容</a><div class="shell">
<aside class="rail"><div class="brand"><span class="brand-mark">{icon}</span><div>X3 / UI TAPE<small class="brand-sub">体验质量档案</small></div></div>
<nav aria-label="报告章节">{sidebar}</nav><p class="rail-note">X3 · 2026 体验回归<br>Data snapshot / 12.07</p></aside>
<div class="main"><header class="top"><span class="top-label">{t}</span><span class="top-status mono">{subtitle}</span></header>
<main id="content" class="wrap">{fragment}</main></div></div>{scripts}</body></html>"""
    (ROOT/filename).write_text(page,encoding="utf-8")
    print(filename,len(page.encode("utf-8")),"bytes")
