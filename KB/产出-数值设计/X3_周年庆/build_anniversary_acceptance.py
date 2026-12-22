from __future__ import annotations

import base64
import html
import mimetypes
import subprocess
import sys
from pathlib import Path


SOURCE = Path(r"C:\Users\linkang\Pictures\X3验收\X3-9月周年庆\周年录屏")
OUTPUT = Path(r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\周年庆_验收_20260901_单文件版.html")


SECTIONS = [
    {
        "roman": "I",
        "title": "周年主会场",
        "desc": "主入口、双期开箱与两位周年英雄的核心大奖表现。",
        "items": [
            ("周年门头实机.png", "周年狂欢主入口", "HUB", "周年主会场门头、入口框架与整体包装。", ["主入口", "周年包装"]),
            ("新周年贴图主城.png", "星辉蛋糕城", "CITY", "二周年主城皮肤实机展示，核对新贴图、主体造型与属性入口。", ["二周年主城", "新外显"]),
            ("周年主城寻宝.png", "周年主城寻宝", "NEW · CITY", "转动外圈赢彩虹星，12 次内必得永久星辉蛋糕城。", ["主城抽取", "12次保底"]),
            ("开箱W1-W2.png", "周年福箱 · 凌霜期", "W1–W2", "第一期开箱主界面，核对凌霜主题、奖池入口与周年资源栏。", ["周年福箱", "凌霜期"]),
            ("W1-W2凌霜至尊皮肤.mp4", "鎏金纪年 · 凌霜", "VIDEO", "凌霜周年皮肤与至尊表现实机视频；排行榜、钥匙链路已在视频流程中覆盖。", ["传说皮肤", "至尊形态", "含榜单/钥匙"]),
            ("开箱W3-W4.png", "周年福箱 · 柳柳期", "W3–W4", "第二期开箱主界面，核对柳柳主题与后半程奖池切换。", ["周年福箱", "柳柳期"]),
            ("柳柳周年皮肤（周年皮肤W3-W4）.mp4", "盛宴礼服 · 柳柳", "VIDEO", "柳柳周年皮肤与后半程大奖表现实机视频。", ["传说皮肤", "W3–W4"]),
        ],
    },
    {
        "roman": "II",
        "title": "周年巡航",
        "desc": "航海之路、纪念卡、拼图与巡游通行证的同线验收。",
        "items": [
            ("大富翁W1凌霜.png", "航海之路 · 凌霜期", "W1", "凌霜主题棋盘与巡航玩法实机界面。", ["大富翁", "凌霜"]),
            ("纪念卡W1凌霜.png", "月下定心", "CARD", "凌霜周年纪念卡实机展示。", ["纪念卡", "凌霜"]),
            ("大富翁W2-赛米拉.png", "航海之路 · 赛米拉期", "W2", "赛米拉主题棋盘与第二期巡航表现。", ["大富翁", "赛米拉"]),
            ("纪念卡W2赛米拉.png", "星海私宴", "CARD", "赛米拉周年纪念卡实机展示。", ["纪念卡", "赛米拉"]),
            ("大富翁W3-柳柳.png", "航海之路 · 柳柳期", "W3", "柳柳主题棋盘与第三期巡航表现。", ["大富翁", "柳柳"]),
            ("纪念卡W3柳柳.png", "周年私誓", "CARD", "柳柳周年纪念卡最终动态卡面实机展示。", ["纪念卡", "柳柳"]),
            ("纪念卡W4海盗.png", "黑潮旗舰", "CARD · W4", "海盗期周年纪念卡最终动态卡面实机展示。", ["纪念卡", "海盗期"]),
            ("周年拼图.png", "星海拼图", "PUZZLE", "周年巡航拼图界面与主题框体。", ["免费参与", "配套活动"]),
            ("罗盘BP.png", "巡游通行证", "PASS", "免费、高级、至尊三轨的周年巡航通行证。", ["三轨通行证", "航海罗盘"]),
        ],
    },
    {
        "roman": "III",
        "title": "新玩法与通行证",
        "desc": "弹珠、扭蛋与三条专项通行证，集中看新增和重点改造内容。",
        "items": [
            ("弹珠gacha.mp4", "庆典弹弹乐", "NEW · VIDEO", "周年新增弹珠玩法实机流程，覆盖发射、碰撞与奖励反馈。", ["新玩法", "弹珠"]),
            ("扭蛋机.png", "周年扭蛋机", "GACHA", "周年扭蛋机主题界面与积分轨道。", ["扭蛋", "积分返利"]),
            ("福箱通行证.png", "福箱通行证", "PASS", "开箱积分驱动的免费、高级、至尊三轨奖励。", ["福箱", "三轨通行证"]),
            ("弹珠BP.png", "星光集结 · 弹珠期", "W2", "W2 星光集结专项通行证，按弹珠消耗推进。", ["星光集结", "弹珠消耗"]),
            ("门票BP.png", "星光集结 · 门票期", "W4", "后半程星光集结专项通行证，按门票消耗推进。", ["星光集结", "门票消耗"]),
        ],
    },
    {
        "roman": "IV",
        "title": "节日货架与参与模块",
        "desc": "付费货架、免费参与与入口包装，按玩家实际看到的界面集中验收。",
        "items": [
            ("累充.png", "周年累充", "TOP-UP", "周年礼包购买积分与阶段奖励界面。", ["付费货架", "周年钥匙"]),
            ("累充新增每日刷新4.99任务.mp4", "每日充值任务", "VIDEO", "每日刷新 $4.99 任务的触发、进度与领奖流程。", ["每日刷新", "$4.99"]),
            ("每日礼包.png", "周年每日礼包", "DAILY", "周年每日礼包轮换界面。", ["每日礼包", "连续购买"]),
            ("限时抢购.png", "周年限时抢购", "FLASH", "周年主题限时抢购货架与价格档位。", ["限时抢购", "节日货架"]),
            ("周卡.png", "周年节日周卡", "WEEKLY", "周年节日周卡界面与奖励展示。", ["周卡", "持续领取"]),
            ("许愿池.png", "周年许愿池", "WISH", "周年跨服许愿池主题界面。", ["许愿池", "跨服"]),
            ("签到.png", "周年签到", "CHECK-IN", "周年 7 日签到界面与终档奖励展示。", ["免费参与", "7日签到"]),
            ("最佳酒馆.png", "周年最佳酒馆", "RANK", "周年最佳酒馆跨服积分赛界面。", ["积分赛", "跨服"]),
            ("新周年门头拜访礼包.png", "周年拜访礼包", "VISIT", "新周年门头包装与拜访礼包实机界面。", ["拜访礼包", "门头"]),
        ],
    },
    {
        "roman": "V",
        "title": "分周外显与特惠",
        "desc": "Week 2 / Week 4 皮肤礼包与周年垂钓装饰线，集中核对分周货架和外显成品。",
        "items": [
            ("WEEK2-皮肤礼包.png", "周年皮肤特惠 · 赛米拉", "WEEK 2", "Week 2 赛米拉限定皮肤礼包，包含皮肤本体与周年配套资源。", ["赛米拉皮肤", "$99.99"]),
            ("WEEK4-皮肤礼包.png", "周年皮肤特惠 · 玛琳娜", "WEEK 4", "Week 4 玛琳娜限定皮肤礼包，包含皮肤本体与周年配套资源。", ["玛琳娜皮肤", "$99.99"]),
            ("装饰物.png", "周年垂钓 · 家具", "DECOR", "周年垂钓家具实机展示，核对模型、场景表现与属性加成。", ["周年家具", "人气上限+5"]),
            ("装饰礼包.png", "周年垂钓特惠", "DECOR PACK", "周年垂钓三档装饰礼包，核对商品组合、周年钥匙与价格展示。", ["装饰阶梯", "三档礼包"]),
        ],
    },
]


def as_data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def video_poster(path: Path) -> str:
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", "1",
        "-i", str(path), "-frames:v", "1",
        "-vf", "scale='min(960,iw)':-2", "-f", "image2pipe", "-vcodec", "mjpeg", "pipe:1",
    ]
    result = subprocess.run(command, capture_output=True, check=False)
    if result.returncode != 0 or not result.stdout:
        raise RuntimeError(f"无法从视频抽取封面：{path.name}\n{result.stderr.decode('utf-8', errors='replace')}")
    return f"data:image/jpeg;base64,{base64.b64encode(result.stdout).decode('ascii')}"


def render_card(item: tuple[str, str, str, str, list[str]], number: int) -> str:
    filename, title, badge, description, chips = item
    source = SOURCE / filename
    if not source.exists():
        raise FileNotFoundError(source)
    cap = html.escape(title)
    chip_html = "".join(f'<span class="chip">{html.escape(chip)}</span>' for chip in chips)
    if source.suffix.lower() == ".mp4":
        media = (
            f'<button class="media media-video" type="button" aria-label="播放 {cap}" data-cap="{cap}">'
            f'<video src="{as_data_uri(source)}" poster="{video_poster(source)}" preload="metadata" muted playsinline></video>'
            '<span class="play-icon" aria-hidden="true"><i></i></span><span class="media-note">点击播放实机视频</span></button>'
        )
    else:
        media = (
            f'<button class="media media-image" type="button" aria-label="查看 {cap}" data-cap="{cap}">'
            f'<img src="{as_data_uri(source)}" alt="{cap}" loading="lazy">'
            '<span class="media-note">点击查看原图</span></button>'
        )
    return f"""
    <article class="ticket reveal">
      <div class="stub"><span>NO.{number:02d}</span></div>
      <div class="ticket-body">
        <div class="badge">{html.escape(badge)}</div>
        {media}
        <div class="copy">
          <h3>{cap}</h3>
          <p>{html.escape(description)}</p>
          <div class="chips">{chip_html}</div>
        </div>
      </div>
    </article>"""


def build() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    all_files = {path.name for path in SOURCE.iterdir() if path.is_file()}
    declared = {item[0] for section in SECTIONS for item in section["items"]}
    if all_files != declared:
        missing = sorted(all_files - declared)
        stale = sorted(declared - all_files)
        raise RuntimeError(f"素材与页面清单不一致；未收录={missing}，不存在={stale}")

    sections_html = []
    nav_html = ['<a href="#schedule"><b>⌁</b>投放排期</a>']
    number = 1
    for index, section in enumerate(SECTIONS, start=1):
        section_id = f"section-{index}"
        nav_html.append(f'<a href="#{section_id}"><b>{section["roman"]}</b>{html.escape(section["title"])}</a>')
        cards = []
        for item in section["items"]:
            cards.append(render_card(item, number))
            number += 1
        sections_html.append(f"""
        <section id="{section_id}" class="content-section">
          <div class="section-head">
            <div class="section-index">{section["roman"]}</div>
            <div><h2>{html.escape(section["title"])}</h2><p>{html.escape(section["desc"])}</p></div>
            <div class="section-count">{len(section["items"]):02d}</div>
          </div>
          <div class="grid">{''.join(cards)}</div>
        </section>""")

    document = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>X3 二周年庆 · 实机验收速览</title>
<style>
:root{{--night:#07101d;--navy:#0b1b31;--panel:#10233d;--gold:#e9bd66;--gold2:#9d6f27;--paper:#f5e8cc;--blue:#5fbad0;--line:rgba(233,189,102,.25);--muted:rgba(245,232,204,.62)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;color:var(--paper);font-family:"Microsoft YaHei","PingFang SC","Noto Serif SC",sans-serif;line-height:1.65;background:radial-gradient(circle at 50% -10%,#19385d 0,#0b1b31 34%,#07101d 72%);min-height:100vh}}
body:before{{content:"";position:fixed;inset:0;pointer-events:none;opacity:.22;background-image:radial-gradient(circle at 15% 22%,#fff 0 1px,transparent 1.5px),radial-gradient(circle at 78% 12%,#e9bd66 0 1px,transparent 1.5px),radial-gradient(circle at 62% 68%,#fff 0 .8px,transparent 1.2px);background-size:127px 127px,173px 173px,91px 91px;z-index:0}}
body:after{{content:"";position:fixed;inset:0;pointer-events:none;z-index:20;opacity:.13;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='3'/%3E%3C/filter%3E%3Crect width='120' height='120' filter='url(%23n)' opacity='.35'/%3E%3C/svg%3E")}}
.mast{{position:relative;z-index:1;min-height:520px;padding:92px 24px 58px;text-align:center;overflow:hidden;border-bottom:1px solid var(--line)}}
.mast:before{{content:"Ⅱ";position:absolute;left:50%;top:-145px;transform:translateX(-50%);font:700 500px/1 Georgia,serif;color:transparent;-webkit-text-stroke:1px rgba(233,189,102,.11);letter-spacing:-.16em}}
.mast:after{{content:"";position:absolute;left:50%;bottom:-230px;width:560px;height:560px;transform:translateX(-50%);border:1px solid rgba(233,189,102,.2);border-radius:50%;box-shadow:0 0 0 24px rgba(233,189,102,.025),0 0 0 48px rgba(233,189,102,.018)}}
.eyebrow{{position:relative;letter-spacing:.46em;color:var(--gold);font-size:12px;text-transform:uppercase}}
h1{{position:relative;margin:10px 0 4px;font-family:"Bodoni MT","Didot","Songti SC","SimSun",serif;font-size:clamp(48px,9vw,104px);line-height:1;letter-spacing:.06em;text-shadow:0 8px 32px rgba(0,0,0,.55)}}
.edition{{position:relative;color:var(--blue);font-size:clamp(17px,2.4vw,25px);letter-spacing:.34em}}
.lead{{position:relative;max-width:680px;margin:22px auto 0;color:var(--muted);font-size:15px}}
.stats{{position:relative;display:flex;justify-content:center;flex-wrap:wrap;gap:10px;margin:30px auto 0}}
.stat{{min-width:128px;padding:12px 18px;border:1px solid var(--line);background:rgba(7,16,29,.54);backdrop-filter:blur(10px)}}
.stat strong{{display:block;color:var(--gold);font:700 27px/1.15 Georgia,serif}}.stat span{{font-size:11px;letter-spacing:.16em;color:var(--muted)}}
.nav-wrap{{position:sticky;top:0;z-index:12;border-bottom:1px solid var(--line);background:rgba(7,16,29,.88);backdrop-filter:blur(16px)}}
.nav{{max-width:1240px;margin:auto;display:flex;gap:8px;overflow:auto;padding:10px 18px}}
.nav a{{flex:1;min-width:180px;color:var(--paper);text-decoration:none;border:1px solid transparent;padding:9px 14px;font-size:12px;letter-spacing:.08em;white-space:nowrap;transition:.2s}}
.nav a:hover{{border-color:var(--line);background:rgba(233,189,102,.06)}}.nav b{{color:var(--gold);font-family:Georgia,serif;margin-right:10px}}
main{{position:relative;z-index:1;max-width:1240px;margin:auto;padding:10px 22px 80px}}
.schedule{{scroll-margin-top:82px;padding-top:34px}}
.schedule-card{{border:1px solid var(--line);background:linear-gradient(120deg,rgba(18,41,70,.92),rgba(9,24,43,.94));box-shadow:0 18px 46px rgba(0,0,0,.28);padding:22px 24px}}
.schedule-heading{{display:flex;align-items:baseline;gap:14px;margin-bottom:14px}}.schedule-heading h2{{margin:0;font:500 clamp(22px,3vw,30px)/1.1 "Bodoni MT","Songti SC",serif;letter-spacing:.1em}}.schedule-heading span{{color:var(--muted);font-size:12px;letter-spacing:.1em}}
.schedule-table{{width:100%;border-collapse:collapse;font-size:13px}}.schedule-table th,.schedule-table td{{padding:11px 12px;border-bottom:1px solid rgba(233,189,102,.14);text-align:left;vertical-align:top}}.schedule-table th{{color:var(--gold);font-size:11px;letter-spacing:.16em;font-weight:600}}.schedule-table td:first-child{{width:90px;color:var(--blue);font:700 15px/1 Georgia,serif}}.schedule-table tr:last-child td{{border-bottom:0}}.schedule-table .ok{{color:#b7e5c5}}.schedule-table .partial{{color:var(--gold)}}.schedule-table .wait{{color:#f39b89}}
.schedule-note{{margin:14px 0 0;padding-top:12px;border-top:1px solid var(--line);color:var(--muted);font-size:12px}}.schedule-note b{{color:var(--gold);font-weight:600}}
.content-section{{scroll-margin-top:82px;padding-top:58px}}
.section-head{{display:grid;grid-template-columns:54px 1fr auto;gap:18px;align-items:center;margin-bottom:24px}}
.section-index{{font:italic 42px/1 Georgia,serif;color:var(--gold)}}
.section-head h2{{margin:0;font:500 clamp(23px,3vw,31px)/1.1 "Bodoni MT","Songti SC",serif;letter-spacing:.1em}}
.section-head p{{margin:7px 0 0;color:var(--muted);font-size:13px}}
.section-count{{font:700 38px/1 Georgia,serif;color:rgba(233,189,102,.22);padding-left:22px;border-left:1px solid var(--line)}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:22px}}
.ticket{{position:relative;display:flex;min-width:0;border:1px solid var(--line);background:linear-gradient(155deg,rgba(18,41,70,.94),rgba(9,24,43,.96));box-shadow:0 18px 46px rgba(0,0,0,.3);overflow:hidden;transition:transform .28s ease,border-color .28s ease,box-shadow .28s ease}}
.ticket:hover{{transform:translateY(-6px);border-color:rgba(233,189,102,.66);box-shadow:0 25px 56px rgba(0,0,0,.46)}}
.stub{{width:36px;flex:none;border-right:1px dashed rgba(233,189,102,.34);display:flex;align-items:center;justify-content:center;background:repeating-linear-gradient(180deg,rgba(233,189,102,.05) 0 8px,transparent 8px 16px)}}
.stub span{{writing-mode:vertical-rl;color:var(--gold2);font:700 10px/1 Georgia,serif;letter-spacing:.24em}}
.ticket-body{{position:relative;flex:1;min-width:0}}
.badge{{position:absolute;z-index:3;left:12px;top:12px;padding:4px 9px;background:var(--gold);color:#102038;font:700 10px/1.2 Georgia,serif;letter-spacing:.12em;box-shadow:0 5px 12px rgba(0,0,0,.35)}}
button.media{{display:block;position:relative;width:100%;height:264px;padding:0;border:0;background:#07101d;overflow:hidden;cursor:zoom-in;color:inherit}}
.media img,.media video{{display:block;width:100%;height:100%;object-fit:contain;background:#07101d;transition:transform .45s ease}}
.ticket:hover .media img,.ticket:hover .media video{{transform:scale(1.025)}}
.media-note{{position:absolute;right:10px;bottom:9px;padding:3px 8px;background:rgba(7,16,29,.76);border:1px solid var(--line);font-size:10px;color:var(--gold);letter-spacing:.08em}}
.play-icon{{position:absolute;left:50%;top:50%;width:58px;height:58px;transform:translate(-50%,-50%);border-radius:50%;border:2px solid var(--gold);background:rgba(7,16,29,.7);box-shadow:0 8px 24px rgba(0,0,0,.5)}}
.play-icon i{{position:absolute;left:23px;top:17px;width:0;height:0;border-top:10px solid transparent;border-bottom:10px solid transparent;border-left:15px solid var(--gold)}}
.copy{{padding:16px 17px 19px}}
.copy h3{{margin:0 0 7px;font:600 18px/1.25 "Bodoni MT","Songti SC",serif;letter-spacing:.04em}}
.copy p{{min-height:46px;margin:0 0 13px;color:rgba(245,232,204,.76);font-size:13px}}
.chips{{display:flex;gap:6px;flex-wrap:wrap}}.chip{{padding:2px 7px;border:1px solid var(--line);color:var(--gold);background:rgba(233,189,102,.05);font-size:10.5px}}
.pending{{margin-top:58px;border:1px dashed rgba(233,189,102,.5);background:linear-gradient(90deg,rgba(233,189,102,.08),transparent);padding:22px 24px;display:flex;gap:18px;align-items:center}}
.pending strong{{font:600 20px/1.2 "Bodoni MT","Songti SC",serif;color:var(--gold)}}.pending p{{margin:4px 0 0;color:var(--muted);font-size:13px}}.pending-mark{{font:700 36px/1 Georgia,serif;color:var(--gold)}}
footer{{position:relative;z-index:1;border-top:1px solid var(--line);padding:24px;text-align:center;color:var(--muted);font-size:12px;letter-spacing:.08em}}
#lightbox{{position:fixed;inset:0;z-index:50;display:none;background:rgba(3,8,15,.96);backdrop-filter:blur(8px);padding:26px;align-items:center;justify-content:center}}
#lightbox.on{{display:flex}}#lightbox .stage{{max-width:100%;max-height:calc(100vh - 76px);display:flex;align-items:center;justify-content:center}}
#lightbox img,#lightbox video{{display:block;max-width:100%;max-height:calc(100vh - 92px);width:auto;height:auto;object-fit:contain;background:#000;box-shadow:0 0 0 1px var(--line),0 30px 80px rgba(0,0,0,.75)}}
#lightbox .caption{{position:absolute;left:24px;right:24px;bottom:12px;text-align:center;color:var(--gold);font-size:12px;letter-spacing:.12em}}
#lightbox .close{{position:absolute;right:18px;top:14px;width:40px;height:40px;border:1px solid var(--line);background:rgba(7,16,29,.75);color:var(--paper);font-size:24px;cursor:pointer}}
@media(max-width:640px){{.mast{{padding-top:68px;min-height:470px}}.grid{{grid-template-columns:1fr}}.section-head{{grid-template-columns:40px 1fr}}.section-count{{display:none}}button.media{{height:235px}}.pending{{align-items:flex-start}}}}
@media(prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}}.ticket,.media img,.media video{{transition:none}}}}
</style>
</head>
<body>
<header class="mast">
  <div class="eyebrow">X3 · 2026 · Anniversary Acceptance</div>
  <h1>二周年庆</h1>
  <div class="edition">实机验收速览</div>
  <p class="lead">面向策划、美术与程序的一页式验收入口。所有图片与视频均来自本地实机验收目录，点击卡片可查看原图或直接播放视频。</p>
  <div class="stats"><div class="stat"><strong>34</strong><span>已录入项</span></div><div class="stat"><strong>30</strong><span>实机截图</span></div><div class="stat"><strong>4</strong><span>实机视频</span></div><div class="stat"><strong>2</strong><span>排期待补</span></div></div>
</header>
<div class="nav-wrap"><nav class="nav">{''.join(nav_html)}</nav></div>
<main>
  <section id="schedule" class="schedule">
    <div class="schedule-card">
      <div class="schedule-heading"><h2>投放排期</h2><span>W1–W4 · 以当前排期图为准</span></div>
      <table class="schedule-table"><thead><tr><th>周次</th><th>本周内容</th><th>状态</th></tr></thead><tbody>
        <tr><td>W1</td><td>英雄皮肤·传说 / 至尊、节日纪念卡第一期、门头三件套礼包</td><td class="ok">已完成</td></tr>
        <tr><td>W2</td><td>行军皮肤、行军航迹、节日纪念卡第二期、99.99 皮肤礼包第一期</td><td class="ok">已完成</td></tr>
        <tr><td>W3</td><td>第二批英雄皮肤·传说 / 至尊、节日纪念卡第三期、装饰礼包</td><td class="ok">已完成</td></tr>
        <tr><td>W4</td><td>主城皮肤、节日纪念卡第四期、99.99 皮肤礼包第二期；挖孔、海妖</td><td class="partial">已录前 3 项 · <span class="wait">挖孔 &amp; 海妖待补</span></td></tr>
      </tbody></table>
    </div>
  </section>
{''.join(sections_html)}
  <aside class="pending"><div class="pending-mark">02</div><div><strong>待补：W4 挖孔 &amp; 海妖</strong><p>W1–W3 已完成；W4 的主城皮、第四期纪念卡、第二期皮肤礼包已录入，剩余两项待补实机验收素材。</p></div></aside>
</main>
<footer>X3 二周年庆 · 验收素材归档 · 更新至 2026-09-02 · 单文件可转发版本</footer>
<div id="lightbox" aria-hidden="true"><button class="close" type="button" aria-label="关闭">×</button><div class="stage"></div><div class="caption"></div></div>
<script>
const lb=document.querySelector('#lightbox'),stage=lb.querySelector('.stage'),caption=lb.querySelector('.caption');
function closeLightbox(){{const v=stage.querySelector('video');if(v)v.pause();stage.replaceChildren();lb.classList.remove('on');lb.setAttribute('aria-hidden','true');}}
document.querySelectorAll('.media').forEach(media=>media.addEventListener('click',()=>{{const source=media.querySelector('video,img');const node=source.tagName==='VIDEO'?document.createElement('video'):document.createElement('img');node.src=source.currentSrc||source.src;if(node.tagName==='VIDEO'){{node.controls=true;node.autoplay=true;node.playsInline=true;}}else{{node.alt=media.dataset.cap||'';}}stage.replaceChildren(node);caption.textContent=media.dataset.cap||'';lb.classList.add('on');lb.setAttribute('aria-hidden','false');}}));
lb.querySelector('.close').addEventListener('click',closeLightbox);lb.addEventListener('click',e=>{{if(e.target===lb)closeLightbox();}});document.addEventListener('keydown',e=>{{if(e.key==='Escape')closeLightbox();}});
</script>
</body>
</html>"""
    OUTPUT.write_text(document, encoding="utf-8")
    print(f"WROTE {OUTPUT}")
    print(f"SIZE_BYTES {OUTPUT.stat().st_size}")
    print(f"CARDS {number - 1}")


if __name__ == "__main__":
    build()
