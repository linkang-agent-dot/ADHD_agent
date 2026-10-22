#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Build the October Halloween page with the exact September page structure."""
from __future__ import annotations

import base64
import mimetypes
from pathlib import Path

ROOT = Path(r"C:\ADHD_agent\KB\产出-本地化与美术\X3\周年+万圣皮肤首帧图")
OUT = Path(r"C:\ADHD_agent\KB\产出-交互原型\X3_英雄系统\周年限定品质方案\X3_10月万圣皮肤品质提升方案.html")

ASSETS = {
    "adina_video": ROOT / "展示视频" / "Adina_102202_月夜猎魔人_静态档展示_v1.mp4",
    "night_video": ROOT / "展示视频" / "Nightrose_104201_橙金万圣舞会礼服_进场动态档_v2.mp4",
    "supreme_idle": ROOT / "至尊_夜玫瑰_橙金万圣礼服" / "夜玫瑰至尊_白底静态待机展示_v1.mp4",
    "supreme_entry": ROOT / "至尊_夜玫瑰_橙金万圣礼服" / "夜玫瑰至尊_白底华丽进场展示_v1.mp4",
    "interaction_ui": ROOT / "至尊_夜玫瑰_橙金万圣礼服" / "夜玫瑰至尊_女仆俱乐部互动界面_v2.png",
    "interaction_scene": ROOT / "至尊_夜玫瑰_橙金万圣礼服" / "至尊_互动场景_橙金假面私宴_首帧_v1.png",
}


def data_uri(path: Path) -> str:
    if not path.is_file():
        raise FileNotFoundError(path)
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def build() -> None:
    data = {key: data_uri(path) for key, path in ASSETS.items()}
    page = r'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 10月万圣皮肤品质提升方案</title><style>
:root{--bg:#0d0e11;--card:#17181d;--line:#343238;--txt:#f2eee6;--muted:#aaa398;--gold:#d7b36a}*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 80% 0,#3c2018 0,transparent 25%),var(--bg);color:var(--txt);font:17px/1.55 "Microsoft YaHei",sans-serif}main{width:min(1180px,calc(100% - 32px));margin:auto;padding:54px 0 90px}header{margin-bottom:54px}header small{color:var(--gold);letter-spacing:.18em}h1{font-size:clamp(36px,6vw,64px);margin:8px 0 0;line-height:1.08}section{margin-top:58px}.month{display:flex;align-items:end;gap:16px;border-bottom:1px solid var(--line);padding-bottom:12px;margin-bottom:22px}.month h2{font-size:32px;margin:0}.month span{color:var(--muted)}.skins{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}.skin,.supreme{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden}.skin img,.skin video{display:block;width:100%;aspect-ratio:3/4;object-fit:contain;background:#090a0c}.bar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:18px 20px}.name{font-size:20px;font-weight:700}.price{white-space:nowrap;color:#19140a;background:var(--gold);font-weight:800;border-radius:999px;padding:6px 12px}.content{color:var(--muted);font-size:14px;padding:0 20px 18px}.supreme{margin-top:22px;border-color:#74582d}.supreme-head{display:flex;align-items:center;justify-content:space-between;padding:20px 22px;border-bottom:1px solid var(--line);background:linear-gradient(90deg,#2a2114,#18191e)}.supreme-head .name{font-size:24px}.assets{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:var(--line)}.state-block{padding:20px 20px 0}.state-block:last-child{padding-bottom:20px}.state-title{display:flex;align-items:center;gap:12px;margin:0 0 12px;color:var(--gold);font-size:18px}.state-title:after{content:"";height:1px;flex:1;background:var(--line)}.impl-note{margin:-2px 0 14px;padding:10px 12px;border:1px dashed #5f4a28;border-radius:10px;color:var(--muted);font-size:13px;background:#18150f}.impl-note strong{color:var(--gold)}.asset{background:#111217;position:relative}.asset .step{position:absolute;z-index:2;left:12px;top:12px;width:30px;height:30px;display:grid;place-items:center;border-radius:50%;background:var(--gold);color:#1d160b;font-weight:900;box-shadow:0 3px 12px #0008}.asset em{display:block;padding:0 16px 16px;color:var(--muted);font-size:13px;font-style:normal}.asset img,.asset video{display:block;width:100%;height:620px;object-fit:contain;background:#090a0d}.asset b{display:block;padding:14px 16px;font-size:16px}.status-pill{position:absolute;z-index:4;right:12px;top:12px;border:1px solid #d2a552;border-radius:999px;background:#21150de8;color:#f0ce85;padding:6px 10px;font-size:11px;font-weight:800}@media(max-width:760px){.skins,.assets{grid-template-columns:1fr}.asset img{height:auto;max-height:720px}.month{align-items:start;flex-direction:column;gap:4px}.bar{align-items:start;flex-direction:column}.supreme-head{align-items:start;flex-direction:column;gap:10px}}
/* interaction-module-v2: copied from the September review format */
.interaction-module{margin:24px 20px 20px;border:1px solid #74582d;border-radius:14px;overflow:hidden;background:#0e0f13;box-shadow:0 18px 42px #0005}.interaction-module-head{padding:20px 22px;background:linear-gradient(100deg,#352713,#17181d 72%);border-bottom:1px solid #74582d}.interaction-module-head small{display:block;color:#ba9451;font:700 11px Georgia,serif;letter-spacing:.18em}.interaction-module-head h3{margin:5px 0 4px;color:#f1ca70;font-size:23px}.interaction-module-head p{margin:0;color:var(--muted);font-size:13px}.interaction-group{padding:18px 18px 20px}.interaction-group+.interaction-group{border-top:1px solid #3b3426}.interaction-group-title{display:flex;align-items:center;gap:12px;margin:0 0 12px}.interaction-group-title span{display:grid;place-items:center;min-width:34px;height:25px;padding:0 8px;border:1px solid #916f36;border-radius:999px;color:#f0c96e;background:#201a11;font-size:12px;font-weight:900}.interaction-group-title b{color:#f0d598;font-size:17px}.interaction-group-title em{margin-left:auto;color:#887a61;font-size:12px;font-style:normal}.interaction-group .assets{grid-template-columns:repeat(2,minmax(0,1fr));border:1px solid #302c24}.lock-preview{position:relative}.lock-preview>img{height:620px!important}.lock-layer{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;background:radial-gradient(circle,#120b08b8 0,#0503048a 48%,#0004 72%);color:#f5d78f;text-align:center}.lock-icon{width:48px;height:48px;display:grid;place-items:center;border:1px solid #d5aa58;border-radius:50%;background:#24170fe8;font-weight:900;box-shadow:0 0 18px #d19b3f66}.lock-layer b{padding:0!important;font-size:17px!important}.lock-layer small{max-width:230px;color:#cfba91;font-size:11px;line-height:1.5}.interaction-rule{margin:14px 0 0;padding:11px 13px;border-left:3px solid #c99843;background:#16140f;color:#a99a7d;font-size:12px;line-height:1.65}.interaction-rule strong{color:#edcd83}@media(max-width:860px){.interaction-group .assets{grid-template-columns:1fr}.interaction-group-title{align-items:flex-start;flex-wrap:wrap}.interaction-group-title em{width:100%;margin-left:46px}}
</style></head><body><main><header><small>X3 · HERO SKINS</small><h1>10 月万圣皮肤品质提升方案</h1></header><section id="oct"><div class="month"><h2>10 月 · 万圣节</h2><span>橙金假面私宴</span></div><div class="skins"><article class="skin"><video autoplay loop muted playsinline preload="metadata" aria-label="阿迪娜月夜猎魔人静态展示视频" src="__ADINA_VIDEO__"></video><div class="bar"><div class="name">阿迪娜 · 月夜猎魔人</div><div class="price">$19.99</div></div><div class="content">特有内容：人物皮肤＋静态展示视频</div></article><article class="skin"><video autoplay loop muted playsinline preload="metadata" aria-label="夜玫瑰橙金万圣舞会礼服进场动态展示视频" src="__NIGHT_VIDEO__"></video><div class="bar"><div class="name">夜玫瑰 · 橙金万圣舞会礼服</div><div class="price">约 $500</div></div><div class="content">特有内容：人物皮肤＋动态表现</div></article></div><article class="supreme"><div class="supreme-head"><div><div class="name">夜玫瑰 · 橙金黑万圣至尊形态</div><div class="content" style="padding:4px 0 0">英雄展示与专属互动分模块验收；当前互动 UI 与场景已出，动作视频待补</div></div><div class="price">$1000 排行榜</div></div><div class="state-block"><h3 class="state-title">至尊英雄展示</h3><div class="impl-note"><strong>实现侧独立素材：</strong>白底待机、至尊进场与互动界面继续分开交付；以下资源用于逐项验收，不把多种状态塞进同一段视频。</div><div class="assets"><div class="asset"><span class="step">1</span><video autoplay loop muted playsinline preload="metadata" aria-label="夜玫瑰至尊白底待机视频" src="__SUPREME_IDLE__"></video><b>英雄白底动图</b><em>5 秒人物 idle，完整全身循环展示</em></div><div class="asset"><span class="step">2</span><video autoplay loop muted playsinline preload="metadata" aria-label="夜玫瑰至尊华丽进场视频" src="__SUPREME_ENTRY__"></video><b>至尊华丽进场</b><em>10 秒旗舰档获得与展示反馈</em></div><div class="asset"><span class="step">3</span><img loading="lazy" aria-label="夜玫瑰至尊互动UI" src="__INTERACTION_UI__"><b>橙金假面私宴 · 互动 UI</b><em>完整界面概念，用于确认主题空间与按钮承载</em></div></div></div><section class="interaction-module"><header class="interaction-module-head"><small>SUPREME EXCLUSIVE INTERACTION</small><h3>至尊专属互动模块</h3><p>沿用 9 月的“真实首帧锁态＋正式视频”结构；本期正式互动动作视频尚未产出，先保留锁态入口与界面效果。</p></header><div class="interaction-group"><h4 class="interaction-group-title"><span>4A/4B</span><b>橙金假面私宴</b><em>场景首帧锁态＋互动视频待补</em></h4><div class="assets"><div class="asset"><span class="step">4A</span><div class="lock-preview"><img loading="lazy" aria-label="橙金假面私宴场景首帧锁定预览" src="__INTERACTION_SCENE__"><div class="lock-layer"><span class="lock-icon">锁</span><b>至尊互动尚未解锁</b><small>可预览专属场景；解锁后点击同一入口播放互动剧情</small></div></div><b>互动场景首帧 · 锁定预览</b><em>橙金哥特私宴厅，保留人物动作与交互按钮空间</em></div><div class="asset"><span class="step">4B</span><span class="status-pill">动作视频待补</span><img loading="lazy" aria-label="橙金假面私宴互动界面" src="__INTERACTION_UI__"><b>专属互动 · 当前界面效果</b><em>当前只能评审界面与场景；正式动作、镜头与反馈节奏待视频到位后验收。</em></div></div><div class="interaction-rule"><strong>当前边界：</strong>至尊独占主题主页、专属场景与互动入口；未完成的互动视频不以静态图冒充完成态。</div></div></section></article></section></main></body></html>'''

    replacements = {
        "__ADINA_VIDEO__": data["adina_video"],
        "__NIGHT_VIDEO__": data["night_video"],
        "__SUPREME_IDLE__": data["supreme_idle"],
        "__SUPREME_ENTRY__": data["supreme_entry"],
        "__INTERACTION_UI__": data["interaction_ui"],
        "__INTERACTION_SCENE__": data["interaction_scene"],
    }
    for token, value in replacements.items():
        page = page.replace(token, value)
    if "__" in page:
        raise RuntimeError("Unresolved template token")
    OUT.write_text(page, encoding="utf-8")
    print(f"OK {OUT} ({OUT.stat().st_size / 1024 / 1024:.2f} MB)")


if __name__ == "__main__":
    build()
