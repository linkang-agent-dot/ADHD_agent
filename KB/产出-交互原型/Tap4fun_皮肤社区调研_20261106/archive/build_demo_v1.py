"""Build the offline survey demo from the archived original and concept sheet."""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parent

def data_uri(name):
    return 'data:image/png;base64,' + base64.b64encode((ROOT / 'assets' / name).read_bytes()).decode('ascii')

HTML = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#f6f4f0">
<title>下一套皮肤，由你定义 · Tap4fun 社区调研</title>
<style>
:root{--paper:#f6f4f0;--ink:#272322;--muted:#746e68;--line:#ded8d0;--red:#c83e32;--soft:#efe5de;--sheet:url('__SHEET__');font-family:'Microsoft YaHei UI','PingFang SC',sans-serif;color:var(--ink);font-synthesis:none}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper)}button,input,textarea{font:inherit}button,a,input,label{-webkit-tap-highlight-color:transparent}button{cursor:pointer}button:disabled{cursor:default}button:focus-visible,a:focus-visible,input:focus-visible,textarea:focus-visible{outline:3px solid #8f271f;outline-offset:4px}a{color:inherit}button{color:inherit}button svg{flex-shrink:0}button:disabled{opacity:.4}.wrap{max-width:1220px;padding:0 40px;margin:0 auto}
header{border-bottom:1px solid var(--line)}.header-row{height:84px;display:flex;align-items:center;justify-content:space-between}.brand{font-family:Georgia,serif;font-size:31px;font-weight:900;letter-spacing:-1.7px;line-height:1}.brand em{font-style:normal;color:var(--red)}.brand-sub{border-left:1px solid #cfc5bb;margin-left:23px;padding-left:23px;font-size:14px;letter-spacing:2px;font-weight:500}.identity{display:flex;align-items:center}.tag{font-size:14px;color:var(--muted);display:flex;align-items:center;gap:8px}.tag:before{content:'';display:block;width:6px;height:6px;background:var(--red);border-radius:50%}
.intro{padding-top:54px;padding-bottom:37px;display:grid;grid-template-columns:1fr 275px;gap:30px;align-items:end}.eyebrow{font-size:13px;font-weight:700;letter-spacing:2.5px;color:var(--red);margin:0 0 19px}.intro h1{font-size:clamp(35px,3.4vw,49px);letter-spacing:-1.6px;line-height:1.32;margin:0;font-weight:750}.intro h1 span{font-family:Georgia,serif;color:var(--red);font-weight:500}.intro p{font-size:16px;line-height:1.9;color:var(--muted);margin:18px 0 0}.intro-aside{border-left:2px solid var(--line);padding:0 0 2px 23px}.intro-aside strong{display:block;font-size:15px;margin-bottom:10px}.intro-aside p{font-size:14px;line-height:1.85;margin:0}.small-label{font-size:12px;letter-spacing:1.5px;color:var(--muted)}
.section-head{display:flex;justify-content:space-between;gap:20px;align-items:center;margin:0 0 18px}.section-head h2{font-size:19px;margin:0;font-weight:650}.num{font-family:Georgia,serif;font-size:16px;color:var(--red);margin-right:12px}.text-btn{border:0;padding:7px 0;background:transparent;font-size:14px;color:var(--muted);text-decoration:underline;text-underline-offset:4px}.comparison{display:grid;grid-template-columns:1fr 1fr;gap:24px}.concept{border:1px solid var(--line);border-radius:9px;overflow:hidden;background:#fffefa}.card-title{display:flex;align-items:flex-start;gap:14px;padding:22px 24px 18px}.letter{display:grid;place-items:center;width:39px;height:42px;border:1px solid #c7bfb4;font-family:Georgia,serif;font-size:27px;flex-shrink:0;border-radius:3px}.card-title h3{font-size:22px;margin:1px 0 8px;font-weight:650}.card-title p{font-size:14px;color:var(--muted);margin:0;line-height:1.65}.stage{position:relative;display:flex;justify-content:center;gap:3px;height:408px;overflow:hidden;background:#f4f1ec;padding:22px 24px 13px}.figure{width:50%;height:100%;position:relative;display:flex;justify-content:center;align-items:center}.figure .base-img{width:100%;height:100%;object-fit:contain;display:block}.sprite{height:100%;max-width:100%;aspect-ratio:1/2;background-image:var(--sheet);background-size:400% 100%;background-repeat:no-repeat;background-position:0 0}.sprite[data-index="1"]{background-position:33.333333% 0}.sprite[data-index="2"]{background-position:66.666667% 0}.sprite[data-index="3"]{background-position:100% 0}.caption{position:absolute;bottom:0;left:50%;transform:translateX(-50%);font-size:12px;white-space:nowrap;background:rgba(255,254,250,.94);padding:5px 10px;border-radius:3px;color:#5a5149}.figure.current:before{content:'概念示意';position:absolute;top:0;right:0;font-size:11px;color:#85796c;z-index:1}.stage:after{content:'→';position:absolute;left:50%;top:48%;transform:translate(-50%,-50%);font-size:17px;color:#a09487;background:#f4f1ec;border-radius:50%;width:26px;text-align:center}.figure.current .base-img{display:none}.figure.current.is-original .base-img{display:block}.figure.current.is-original .sprite{display:none}
.controls{padding:18px 24px 21px}.control-top{display:flex;justify-content:space-between;gap:8px;align-items:center;margin-bottom:12px;font-size:14px}.control-top span:last-child{color:var(--muted);font-size:13px}.choice-tabs{display:flex;gap:8px}.variant{border:1px solid var(--line);border-radius:5px;padding:10px 12px;background:transparent;display:flex;align-items:center;justify-content:center;gap:8px;font-size:14px;min-height:43px;flex:1;white-space:nowrap}.variant[aria-pressed="true"]{border-color:var(--ink);background:#efebe5;box-shadow:inset 0 0 0 1px var(--ink)}.dot{width:13px;height:13px;border:1px solid #c9c2b7;border-radius:50%;background:#272624}.dot.white{background:#ece7db}.dot.blue{background:#7198bd}.mini-icon{font-size:17px;line-height:1;color:#6c6258}.change-note{margin:13px 0 0;font-size:13px;color:var(--muted);line-height:1.6;min-height:21px}.fair-note{font-size:14px;line-height:1.8;color:var(--muted);padding:15px 0 33px;margin:0;border-bottom:1px solid var(--line)}
.survey{padding:34px 0 0;max-width:950px;margin:0 auto}.question{border:0;margin:0;padding:0 0 28px;min-width:0}.question legend{padding:0;width:100%;font-size:19px;line-height:1.6;font-weight:650}.question .help{font-size:14px;font-weight:400;color:var(--muted);margin:8px 0 17px;line-height:1.7}.required{color:var(--red);font-size:13px;font-weight:400;margin-left:9px}.vote-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}.vote{position:relative;cursor:pointer;display:flex;align-items:center;gap:13px;background:#fffefa;padding:18px;border:1px solid var(--line);border-radius:6px;min-height:79px;transition:border-color .15s,background .15s}.vote input{accent-color:var(--red);width:18px;height:18px;flex-shrink:0;margin:0}.vote strong{font-size:16px;display:block;font-weight:650}.vote small{display:block;font-size:13px;color:var(--muted);margin-top:6px;line-height:1.5}.vote:has(input:checked){border-color:var(--red);background:#f7eae5;box-shadow:inset 0 0 0 1px var(--red)}.vote-secondary{display:flex;flex-wrap:wrap;gap:12px 24px;margin-top:18px}.minor-vote{display:flex;align-items:center;gap:8px;font-size:14px;cursor:pointer;line-height:1.7}.minor-vote input{width:17px;height:17px;margin:0;accent-color:var(--red)}.reasons{display:grid;grid-template-columns:1fr 1fr;gap:10px}.reason{display:flex;align-items:center;gap:10px;border:1px solid var(--line);background:#fffefa;padding:14px;border-radius:5px;cursor:pointer;font-size:14px;line-height:1.6}.reason input{margin:0;flex-shrink:0;width:17px;height:17px;accent-color:var(--red)}.reason:has(input:checked){border-color:#8e7365;background:#ede7df}.reason:has(input:disabled){opacity:.5;cursor:default}.reason-count{font-size:13px;color:var(--muted);font-weight:400;float:right;margin-top:6px}.reason-count.at-limit{color:var(--red)}.field-label{display:block;font-size:19px;font-weight:650;margin:0 0 10px}.field-label small{font-size:13px;font-weight:400;color:var(--muted);margin-left:8px}.feedback-wrap{position:relative}textarea{display:block;width:100%;padding:16px 16px 30px;min-height:114px;resize:vertical;border:1px solid var(--line);border-radius:6px;background:#fffefa;line-height:1.8;font-size:15px;color:var(--ink)}textarea::placeholder{color:#92887d}.char-count{position:absolute;bottom:10px;right:13px;font-size:12px;color:var(--muted)}.submit-row{display:flex;align-items:center;justify-content:space-between;gap:20px;border-top:1px solid var(--line);padding:25px 0 32px;margin-top:25px}.submit-row p{font-size:13px;color:var(--muted);line-height:1.8;margin:0}.primary{display:inline-flex;justify-content:center;align-items:center;gap:25px;background:var(--red);border:1px solid var(--red);border-radius:5px;padding:15px 28px;color:#fff;font-size:16px;min-height:52px;white-space:nowrap;font-weight:550}.primary:hover{background:#aa3228}.secondary{border:1px solid var(--line);background:#fffefa;border-radius:5px;font-size:15px;padding:14px 22px;min-height:49px}.secondary:hover{border-color:#998b80}.error{color:#a22d24;background:#f5e0da;padding:12px 15px;border-radius:4px;font-size:14px;line-height:1.7;margin:14px 0 0}.error[hidden]{display:none}footer{border-top:1px solid var(--line);padding:23px 0 30px}.footer-row{display:flex;justify-content:space-between;font-size:12px;color:var(--muted);line-height:1.8;gap:25px}.footer-row a{text-underline-offset:4px}.completion{max-width:720px;margin:0 auto;padding:70px 0 75px;text-align:center}.checkmark{width:62px;height:62px;border-radius:50%;border:1px solid #c1b0a0;margin:0 auto 24px;display:grid;place-items:center;font-size:27px;color:var(--red);background:#efe5db}.completion h2{font-size:32px;font-weight:650;margin:0 0 14px}.completion p{font-size:15px;color:var(--muted);line-height:1.9}.answer-card{text-align:left;background:#fffefa;border:1px solid var(--line);padding:24px;border-radius:8px;margin:30px 0 25px}.answer-card dt{font-size:12px;color:var(--muted);margin:0 0 9px}.answer-card dd{font-size:17px;margin:0 0 23px;line-height:1.8;overflow-wrap:anywhere}.answer-card dd:last-child{margin-bottom:0}.completion-actions{display:flex;gap:12px;justify-content:center;flex-wrap:wrap}.completion[hidden],.survey[hidden]{display:none}
dialog{border:1px solid var(--line);border-radius:9px;width:min(1220px,94vw);padding:23px;background:var(--paper);color:var(--ink);max-height:94vh}dialog::backdrop{background:#19130ed9}.dialog-title{display:flex;align-items:center;justify-content:space-between;gap:15px;margin-bottom:17px}.dialog-title h2{font-size:20px;margin:0}.dialog-close{width:36px;height:36px;border:1px solid var(--line);background:transparent;font-size:24px;border-radius:50%;line-height:1}.sheet-img{width:100%;height:auto;display:block}.sheet-labels{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;text-align:center;font-size:14px;padding-top:14px;line-height:1.6}.dialog-foot{font-size:13px;color:var(--muted);line-height:1.8;margin:18px 0 0}.restored{font-size:13px;color:#66564c;margin:0 0 15px}body:has(dialog[open]){overflow:hidden}.fade-in{animation:reveal .5s ease both}@keyframes reveal{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}
@media(min-width:1500px){.wrap{max-width:1310px}.stage{height:445px}}
@media(max-width:980px){.wrap{padding:0 26px}.intro{grid-template-columns:1fr 230px}.stage{height:345px;padding-left:12px;padding-right:12px}.card-title{padding:20px}.controls{padding:17px 16px}.variant{padding:9px 7px;font-size:13px}.card-title h3{font-size:20px}}
@media(max-width:760px){.wrap{padding:0 20px}.header-row{height:70px}.brand{font-size:28px}.brand-sub{font-size:12px;margin-left:14px;padding-left:14px;letter-spacing:1px}.tag{font-size:12px}.intro{display:block;padding-top:33px;padding-bottom:30px}.intro h1{font-size:35px;letter-spacing:-1px}.intro p{font-size:15px;margin-top:14px}.intro-aside{margin-top:22px;padding-left:14px}.intro-aside strong{font-size:14px;margin-bottom:5px}.intro-aside p{font-size:13px;margin:0}.eyebrow{font-size:11px;margin-bottom:14px}.section-head{align-items:flex-start;gap:10px}.section-head h2{font-size:17px}.text-btn{font-size:12px;padding-top:1px;white-space:nowrap}.comparison{grid-template-columns:1fr;gap:18px}.stage{height:385px;padding:16px 25px 11px}.card-title{padding:19px 19px 16px}.card-title h3{font-size:21px}.controls{padding:17px 19px 20px}.variant{font-size:14px;min-height:44px}.fair-note{padding:16px 0 26px;font-size:13px}.survey{padding-top:27px}.question legend,.field-label{font-size:17px}.vote-grid{grid-template-columns:1fr;gap:9px}.vote{padding:15px;min-height:73px}.vote-secondary{gap:13px 17px}.minor-vote{font-size:14px}.reasons{grid-template-columns:1fr;gap:9px}.reason{font-size:14px;min-height:49px}.submit-row{display:block}.submit-row .primary{width:100%;margin-top:17px}.footer-row{display:block}.footer-row span{display:block;margin-bottom:7px}.completion{padding:45px 0}.completion h2{font-size:27px}.completion-actions>*{width:100%}.sheet-labels{font-size:12px}.dialog-title h2{font-size:17px}dialog{padding:15px}.reason-count{font-size:12px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<header><div class="wrap header-row"><div class="identity"><div class="brand" aria-label="Tap4fun">tap<em>4</em>fun</div><div class="brand-sub">玩家共创计划</div></div><span class="tag">社区调研 · DEMO</span></div></header>
<main class="wrap">
<section class="intro fade-in" aria-labelledby="title">
<div><div class="eyebrow">YOUR STYLE. YOUR VOICE.</div><h1 id="title">下一套皮肤，<br>由你的<span>偏好</span>定义。</h1><p>整套换个颜色，还是只换一件？<br>用约 1 分钟，告诉我们你更期待的皮肤设计。</p></div>
<aside class="intro-aside"><strong>同一套皮肤，两种新可能</strong><p>以万圣节「夜玫瑰」为示例。<br>请假设价格与获取难度相同，<br>只比较你更喜欢的变化方式。</p></aside>
</section>
<section aria-labelledby="compare-title">
<div class="section-head"><h2 id="compare-title"><span class="num">01</span>先试试，两种新变化</h2><button class="text-btn" id="open-sheet" type="button">查看四款概念图 ↗</button></div>
<div class="comparison">
<article class="concept" aria-labelledby="concept-a-title">
<div class="card-title"><div class="letter">A</div><div><h3 id="concept-a-title">同款皮肤，多种配色</h3><p>保留服装款式，切换整套配色。</p></div></div>
<div class="stage"><div class="figure"><img class="base-img" src="__BASE__" alt="夜玫瑰现有万圣节黑银礼服完整立绘"><span class="caption">现有配色</span></div><div class="figure current" id="preview-a"><img class="base-img" src="__BASE__" alt="现有黑银配色"><div class="sprite" data-index="0" role="img" aria-label="月光白银配色概念图"></div><span class="caption" id="caption-a">月光白银</span></div></div>
<div class="controls"><div class="control-top"><span>试着切换配色</span><span>款式保持一致</span></div><div class="choice-tabs" role="group" aria-label="方案A配色预览"><button class="variant" type="button" data-group="a" data-value="original" aria-pressed="false"><i class="dot" aria-hidden="true"></i>原版黑银</button><button class="variant" type="button" data-group="a" data-value="white" aria-pressed="true"><i class="dot white" aria-hidden="true"></i>月光白银</button><button class="variant" type="button" data-group="a" data-value="blue" aria-pressed="false"><i class="dot blue" aria-hidden="true"></i>冰蓝银辉</button></div><p class="change-note" id="note-a">仅改变服装配色，保留原有款式与配件。</p></div>
</article>
<article class="concept" aria-labelledby="concept-b-title">
<div class="card-title"><div class="letter">B</div><div><h3 id="concept-b-title">同款皮肤，部件可换</h3><p>保留套装主题，只替换选中的部件。</p></div></div>
<div class="stage"><div class="figure"><img class="base-img" src="__BASE__" alt="夜玫瑰现有万圣节黑银礼服完整立绘"><span class="caption">现有套装</span></div><div class="figure current" id="preview-b"><img class="base-img" src="__BASE__" alt="现有黑银套装"><div class="sprite" data-index="2" role="img" aria-label="仅将原头饰替换为银色玫瑰月冠的概念图"></div><span class="caption" id="caption-b">仅换头饰</span></div></div>
<div class="controls"><div class="control-top"><span>试着替换部件</span><span>其余部分保持原样</span></div><div class="choice-tabs" role="group" aria-label="方案B部件预览"><button class="variant" type="button" data-group="b" data-value="original" aria-pressed="false"><span class="mini-icon" aria-hidden="true">◇</span>原版套装</button><button class="variant" type="button" data-group="b" data-value="head" aria-pressed="true"><span class="mini-icon" aria-hidden="true">♧</span>只换头饰</button><button class="variant" type="button" data-group="b" data-value="skirt" aria-pressed="false"><span class="mini-icon" aria-hidden="true">♤</span>只换裙装</button></div><p class="change-note" id="note-b">仅更换头饰；服装配色与裙装保留原版。</p></div>
</article>
</div>
<p class="fair-note">说明：新配色与替换部件均为 AI 辅助制作的概念示意，非游戏现有功能或上线承诺。方案 B 仅演示同套装内的部件替换。</p>
</section>
<form id="survey" class="survey" novalidate>
<p id="restored" class="restored" hidden>已恢复你在本机保存的演示回答，可继续修改。</p>
<fieldset class="question" id="preference-field"><legend><span class="num">02</span>如果优先推出一种，你更期待哪种？<span class="required">必选</span></legend><p class="help">预览操作不会自动投票，请在这里选择你的偏好。</p>
<div class="vote-grid"><label class="vote"><input type="radio" name="preference" value="a"><span><strong>A · 同款皮肤，多种配色</strong><small>我更期待整套服装的色彩变化</small></span></label><label class="vote"><input type="radio" name="preference" value="b"><span><strong>B · 同款皮肤，部件可换</strong><small>我更期待对局部造型做调整</small></span></label></div>
<div class="vote-secondary"><label class="minor-vote"><input type="radio" name="preference" value="equal">两种都喜欢，无明显偏向</label><label class="minor-vote"><input type="radio" name="preference" value="neither">两种都不太感兴趣</label><label class="minor-vote"><input type="radio" name="preference" value="unsure">目前还不好判断</label></div></fieldset>
<fieldset class="question" id="reason-field"><legend><span class="num">03</span>你主要考虑什么？<span class="required">选 1–2 项</span><span class="reason-count" id="reason-count" aria-live="polite">已选 0 / 2</span></legend><p class="help">选择最能代表你想法的原因。</p>
<div class="reasons"><label class="reason"><input type="checkbox" name="reason" value="color">能找到更符合自己审美的颜色</label><label class="reason"><input type="checkbox" name="reason" value="part">能调整套装中自己不喜欢的部件</label><label class="reason"><input type="checkbox" name="reason" value="cohesion">希望保持整套造型的协调感</label><label class="reason"><input type="checkbox" name="reason" value="custom">希望有更多自己搭配的空间</label><label class="reason"><input type="checkbox" name="reason" value="simple">希望切换方便，不用花太多时间搭配</label><label class="reason"><input type="checkbox" name="reason" value="design">更看重皮肤本身的设计</label><label class="reason"><input type="checkbox" name="reason" value="unclear">示意图还不足以帮助我判断</label><label class="reason"><input type="checkbox" name="reason" value="other">其他原因（可在下方补充）</label></div></fieldset>
<label class="field-label" for="feedback">还有什么想法？<small>选填</small></label><div class="feedback-wrap"><textarea id="feedback" name="feedback" maxlength="300" placeholder="例如：想要一套深蓝配色；喜欢原裙装，但希望头饰更简洁。"></textarea><span class="char-count" id="char-count">0 / 300</span></div>
<p id="form-error" class="error" role="alert" hidden></p>
<div class="submit-row"><p>感谢你参与皮肤设计共创。<br>本页为演示版，回答仅保存在当前浏览器，不会上传。</p><button class="primary" type="submit">保存我的选择 <span aria-hidden="true">→</span></button></div>
</form>
<section id="completion" class="completion" hidden tabindex="-1" aria-labelledby="completion-title"><div class="checkmark" aria-hidden="true">✓</div><div class="eyebrow">THANK YOU FOR SHARING</div><h2 id="completion-title">你的选择，已在本机保存。</h2><p>每一种偏好，都让下一套皮肤更有方向。<br>这是演示反馈，尚未提交至 Tap4fun。</p><dl class="answer-card"><dt>你的优先选择</dt><dd id="summary-preference"></dd><dt>你的主要考虑</dt><dd id="summary-reasons"></dd><dt>补充想法</dt><dd id="summary-feedback"></dd></dl><div class="completion-actions"><button type="button" class="primary" id="download-answer">下载我的回答 ↓</button><button type="button" class="secondary" id="edit-answer">修改回答</button><button type="button" class="secondary" id="restart">重新体验</button></div><p id="storage-note" class="help"></p></section>
</main>
<footer><div class="wrap footer-row"><span>tap4fun · 玩家共创计划</span><span>万圣节皮肤概念调研 / 本地演示版 · 不含真实投票统计</span></div></footer>
<dialog id="sheet-dialog" aria-labelledby="sheet-title"><div class="dialog-title"><h2 id="sheet-title">夜玫瑰 · 四款概念示意</h2><button class="dialog-close" type="button" aria-label="关闭概念图">×</button></div><img class="sheet-img" src="__SHEET__" alt="从左到右：月光白银配色、冰蓝银辉配色、仅更换头饰、仅更换裙装。四款均基于夜玫瑰原版万圣节黑银礼服。"><div class="sheet-labels"><span>A · 月光白银</span><span>A · 冰蓝银辉</span><span>B · 仅换头饰</span><span>B · 仅换裙装</span></div><p class="dialog-foot">以游戏内立绘为参考制作的概念图，仅用于帮助理解两种设计方向；细节以正式美术设计为准。</p></dialog>
<script>
'use strict';
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const storageKey = 'tap4fun-skin-survey-demo-v1';
const labels = {a:'A · 同款皮肤，多种配色',b:'B · 同款皮肤，部件可换',equal:'两种都喜欢，无明显偏向',neither:'两种都不太感兴趣',unsure:'目前还不好判断'};
const reasonLabels = {color:'能找到更符合自己审美的颜色',part:'能调整套装中自己不喜欢的部件',cohesion:'希望保持整套造型的协调感',custom:'希望有更多自己搭配的空间',simple:'希望切换方便，不用花太多时间搭配',design:'更看重皮肤本身的设计',unclear:'示意图还不足以帮助我判断',other:'其他原因'};
let answer = null;
let storageWorked = true;
const previewData = {
 a:{original:{name:'原版黑银',note:'当前游戏内原版配色，尚未切换新配色。'},white:{name:'月光白银',index:0,note:'仅改变服装配色，保留原有款式与配件。'},blue:{name:'冰蓝银辉',index:1,note:'仅改变服装配色，保留原有款式与配件。'}},
 b:{original:{name:'原版套装',note:'当前游戏内原版套装，尚未替换部件。'},head:{name:'仅换头饰',index:2,note:'仅更换头饰；服装配色与裙装保留原版。'},skirt:{name:'仅换裙装',index:3,note:'仅更换下半裙装；头饰、上衣与配色保留原版。'}}
};
$$('.variant').forEach(btn => btn.addEventListener('click', () => {
 const {group,value} = btn.dataset;
 const data = previewData[group][value];
 $$(`.variant[data-group="${group}"]`).forEach(b => b.setAttribute('aria-pressed',String(b === btn)));
 const preview = $(`#preview-${group}`);
 preview.classList.toggle('is-original',value === 'original');
 if(data.index !== undefined){preview.querySelector('.sprite').dataset.index = String(data.index);preview.querySelector('.sprite').setAttribute('aria-label',data.name+'概念图');}
 $(`#caption-${group}`).textContent = data.name;
 $(`#note-${group}`).textContent = data.note;
}));
function updateReasons(){
 const inputs = $$('input[name="reason"]');
 const count = inputs.filter(i => i.checked).length;
 inputs.forEach(i => i.disabled = count >= 2 && !i.checked);
 $('#reason-count').textContent = `已选 ${count} / 2`;
 $('#reason-count').classList.toggle('at-limit',count >= 2);
}
$$('input[name="reason"]').forEach(i => i.addEventListener('change',updateReasons));
$('#feedback').addEventListener('input',() => $('#char-count').textContent = `${$('#feedback').value.length} / 300`);
function formError(message,selector){
 $('#form-error').textContent = message;
 $('#form-error').hidden = false;
 $(selector).focus();
}
function fillSummary(){
 $('#summary-preference').textContent = labels[answer.preference];
 $('#summary-reasons').textContent = answer.reasons.map(r => reasonLabels[r]).join('；');
 $('#summary-feedback').textContent = answer.feedback || '暂时没有补充';
 $('#storage-note').textContent = storageWorked ? '回答保存在当前浏览器；你也可以下载一份留存。' : '浏览器未允许本地存储。本次回答仍可下载，但刷新后不会保留。';
 $('#survey').hidden = true;
 $('#completion').hidden = false;
 $('#completion').focus({preventScroll:true});
 $('#completion').scrollIntoView({block:'start'});
}
$('#survey').addEventListener('submit',event => {
 event.preventDefault();
 const pref = $('input[name="preference"]:checked');
 const reasons = $$('input[name="reason"]:checked').map(i => i.value);
 if(!pref) return formError('请先选择一种偏好，也可以选择“无明显偏向”或“目前还不好判断”。','input[name="preference"]');
 if(reasons.length < 1 || reasons.length > 2) return formError('请选择 1–2 项主要原因。','input[name="reason"]');
 answer = {version:1,demo:true,submittedToServer:false,preference:pref.value,reasons,feedback:$('#feedback').value.trim(),savedAt:new Date().toISOString()};
 try{localStorage.setItem(storageKey,JSON.stringify(answer));storageWorked = true;}catch{storageWorked = false;}
 $('#form-error').hidden = true;
 fillSummary();
});
$('#edit-answer').addEventListener('click',()=>{
 $('#completion').hidden = true;$('#survey').hidden = false;$('#preference-field').scrollIntoView({block:'start'});$('input[name="preference"]:checked')?.focus({preventScroll:true});
});
$('#restart').addEventListener('click',()=>{
 try{localStorage.removeItem(storageKey);}catch{}
 answer = null;$('#survey').reset();updateReasons();$('#char-count').textContent = '0 / 300';$('#restored').hidden = true;$('#form-error').hidden = true;$('#completion').hidden = true;$('#survey').hidden = false;window.scrollTo({top:0});
});
$('#download-answer').addEventListener('click',()=>{
 if(!answer) return;
 const exported = {...answer,preferenceLabel:labels[answer.preference],reasonLabels:answer.reasons.map(r => reasonLabels[r])};
 const blob = new Blob([JSON.stringify(exported,null,2)],{type:'application/json;charset=utf-8'});
 const url = URL.createObjectURL(blob);const a = document.createElement('a');a.href = url;a.download = 'Tap4fun_皮肤偏好_我的回答.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
$('#open-sheet').addEventListener('click',()=>$('#sheet-dialog').showModal());
$('.dialog-close').addEventListener('click',()=>$('#sheet-dialog').close());
$('#sheet-dialog').addEventListener('click',e=>{if(e.target === e.currentTarget){const r=e.currentTarget.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.currentTarget.close();}});
try{
 const previous = JSON.parse(localStorage.getItem(storageKey) || 'null');
 if(previous && previous.version===1 && Object.hasOwn(labels,previous.preference) && Array.isArray(previous.reasons) && previous.reasons.length>=1 && previous.reasons.length<=2 && previous.reasons.every(r=>Object.hasOwn(reasonLabels,r)) && typeof previous.feedback==='string'){
  $$('input[name="preference"]').forEach(i=>i.checked=i.value===previous.preference);
  $$('input[name="reason"]').forEach(i=>i.checked=previous.reasons.includes(i.value));
  $('#feedback').value=previous.feedback.slice(0,300);$('#char-count').textContent=`${$('#feedback').value.length} / 300`;$('#restored').hidden=false;
 }
}catch{}
updateReasons();
</script>
</body>
</html>'''

if __name__ == '__main__':
    # Keep each bitmap only once in the standalone HTML; reuse the data URI in DOM.
    html = HTML.replace('src="__BASE__"', 'data-art="base"').replace('src="__SHEET__"', 'data-art="sheet"')
    html = html.replace("--sheet:url('__SHEET__');", '--sheet:none;')
    art_setup = "const embeddedArt = {base:'__BASE__',sheet:'__SHEET__'};\n" + "$$('img[data-art]').forEach(img => img.src = embeddedArt[img.dataset.art]);\n$$('.sprite').forEach(el => {const img = document.createElement('img');img.src = embeddedArt.sheet;img.alt = '';img.setAttribute('aria-hidden','true');el.appendChild(img);});\n"
    html = html.replace("const storageKey =", art_setup + "const storageKey =")
    html = html.replace('</style>', '.change-note,.control-top span:last-child,.fair-note,.vote small,.submit-row p,.dialog-foot,.restored{font-size:14px}.intro p{font-size:16px}.sprite{position:relative;overflow:hidden;background-image:none}.sprite img{position:absolute;display:block;top:0;left:0;width:400%;height:100%;max-width:none}.sprite[data-index="1"] img{left:-100%}.sprite[data-index="2"] img{left:-200%}.sprite[data-index="3"] img{left:-300%}@media(max-width:760px){.stage{height:calc(100vw - 65px);max-height:385px}}</style>')
    html = html.replace('</style>', '.figure .base-img{width:auto;max-width:none;flex-shrink:0}.caption{bottom:-23px}.stage{padding-bottom:36px}</style>')
    html = html.replace('__BASE__', data_uri('nightrose-original.png')).replace('__SHEET__', data_uri('nightrose-four-variants.png'))
    path = ROOT / '皮肤偏好调研_Demo.html'
    path.write_text(html, encoding='utf-8')
    print(f'Built: {path} ({path.stat().st_size:,} bytes)')
