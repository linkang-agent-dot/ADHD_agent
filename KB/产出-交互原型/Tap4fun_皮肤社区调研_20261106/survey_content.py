"""Current survey markup and behavior. All player-facing strings live in survey_locales.py."""
BODY = r'''
<img class="world-backdrop" data-art="background" alt="" aria-hidden="true">
<header><div class="wrap header-row"><div class="identity"><div class="brand" aria-label="Tavern Legend">Tavern Legend</div><div class="brand-sub" data-t="brandSub"></div></div><div class="header-tools"><span class="tag" data-t="tag"></span><label class="language-picker"><span class="sr-only" data-t="language"></span><select id="locale" data-aria="language"><option value="zh-CN">简体中文</option><option value="en">English</option><option value="es">Español</option><option value="fr">Français</option><option value="id">Bahasa Indonesia</option><option value="de">Deutsch</option><option value="ko">한국어</option><option value="zh-TW">繁體中文</option><option value="ru">Русский</option><option value="uk">Українська</option></select></label></div></div></header>
<main class="wrap">
<section class="intro fade-in" aria-labelledby="title"><div><div class="eyebrow">TAVERN LEGEND · HALLOWEEN COLLECTION</div><h1 id="title"><span class="hero-first" data-t="hero1"></span><br><span data-t="hero2"></span></h1><p data-t="heroDesc"></p></div><aside class="intro-aside"><strong data-t="asideTitle"></strong><p data-t="asideText"></p></aside></section>
<section aria-labelledby="compare-title"><div class="section-head"><h2 id="compare-title"><span class="num">01</span><span data-t="compareTitle"></span></h2><button class="text-btn" id="open-sheet" type="button" data-t="viewConcepts"></button></div>
<div class="comparison">
<article class="concept" aria-labelledby="concept-a-title"><div class="card-title"><div class="letter">A</div><div><h3 id="concept-a-title" data-t="aTitle"></h3><p data-t="aDesc"></p></div></div>
<div class="stage"><div class="figure"><img class="base-img" data-art="base" data-alt="baseOutfit" alt=""><span class="caption" data-t="baseColor"></span></div><div class="figure current" id="preview-a"><img class="base-img" data-art="base" data-alt="baseOutfit" alt=""><div class="sprite" data-index="0" role="img"></div><span class="caption" id="caption-a"></span></div></div>
<div class="controls"><div class="control-top"><span data-t="tryA"></span><span data-t="sameShape"></span></div><div class="choice-tabs" role="group" data-aria="aTitle"><button class="variant" type="button" data-group="a" data-value="original" aria-pressed="false"><i class="dot" aria-hidden="true"></i><span data-t="original"></span></button><button class="variant" type="button" data-group="a" data-value="palette1" aria-pressed="true"><i class="dot coordinated-one" aria-hidden="true"></i><span data-t="palette1"></span></button><button class="variant" type="button" data-group="a" data-value="palette2" aria-pressed="false"><i class="dot coordinated-two" aria-hidden="true"></i><span data-t="palette2"></span></button></div><p class="change-note" id="note-a"></p></div></article>
<article class="concept" aria-labelledby="concept-b-title"><div class="card-title"><div class="letter">B</div><div><h3 id="concept-b-title" data-t="bTitle"></h3><p data-t="bDesc"></p></div></div>
<div class="stage"><div class="figure"><img class="base-img" data-art="base" data-alt="baseOutfit" alt=""><span class="caption" data-t="baseOutfit"></span></div><div class="figure current" id="preview-b"><img class="base-img" data-art="base" data-alt="baseOutfit" alt=""><div class="sprite" data-index="3" role="img"></div><span class="caption" id="caption-b"></span></div></div>
<div class="controls"><div class="control-top"><span data-t="tryB"></span><span data-t="sameOther"></span></div><div class="choice-tabs" role="group" data-aria="bTitle"><button class="variant" type="button" data-group="b" data-value="original" aria-pressed="false"><span class="mini-icon" aria-hidden="true">◇</span><span data-t="baseOutfit"></span></button><button class="variant" type="button" data-group="b" data-value="top" aria-pressed="true"><span class="mini-icon" aria-hidden="true">♧</span><span data-t="top"></span></button></div><p class="change-note" id="note-b"></p></div></article>
</div><p class="fair-note" data-t="fairNote"></p></section>
<form id="survey" class="survey" novalidate><p id="restored" class="restored" data-t="restored" hidden></p>
<fieldset class="question" id="preference-field"><legend><span class="num">02</span><span data-t="qPreference"></span><span class="required" data-t="required"></span></legend><p class="help" data-t="preferenceHelp"></p><div class="vote-grid"><label class="vote"><input type="radio" name="preference" value="a"><span><strong>A · <span data-t="aTitle"></span></strong><small data-t="aVoteSub"></small></span></label><label class="vote"><input type="radio" name="preference" value="b"><span><strong>B · <span data-t="bTitle"></span></strong><small data-t="bVoteSub"></small></span></label></div><div class="vote-secondary"><label class="minor-vote"><input type="radio" name="preference" value="equal"><span data-t="equal"></span></label><label class="minor-vote"><input type="radio" name="preference" value="neither"><span data-t="neither"></span></label><label class="minor-vote"><input type="radio" name="preference" value="unsure"><span data-t="unsure"></span></label></div></fieldset>
<fieldset class="question" id="reason-field"><legend><span class="num">03</span><span data-t="qReason"></span><span class="required" data-t="chooseReasons"></span><span class="reason-count" id="reason-count" aria-live="polite"></span></legend><p class="help" data-t="reasonHelp"></p><div class="reasons">__REASONS__</div></fieldset>
<label class="field-label" for="feedback"><span data-t="qFeedback"></span><small data-t="optional"></small></label><div class="feedback-wrap"><textarea id="feedback" name="feedback" maxlength="300" data-placeholder="placeholder"></textarea><span class="char-count" id="char-count">0 / 300</span></div><p id="form-error" class="error" role="alert" hidden></p><div class="submit-row"><p data-t="submitNote"></p><button class="primary" type="submit"><span data-t="save"></span><span aria-hidden="true">→</span></button></div></form>
<section id="completion" class="completion" hidden tabindex="-1" aria-labelledby="completion-title"><div class="checkmark" aria-hidden="true">✓</div><div class="eyebrow">THANK YOU FOR SHARING</div><h2 id="completion-title" data-t="savedTitle"></h2><p data-t="savedDesc"></p><dl class="answer-card"><dt data-t="summaryPref"></dt><dd id="summary-preference"></dd><dt data-t="summaryReasons"></dt><dd id="summary-reasons"></dd><dt data-t="summaryFeedback"></dt><dd id="summary-feedback"></dd><dt data-t="receiptLabel"></dt><dd id="receipt-value"></dd><dt data-t="submittedAtLabel"></dt><dd id="submitted-time"></dd></dl><div class="completion-actions"><button type="button" class="primary" id="download-answer"><span data-t="download"></span><span aria-hidden="true">↓</span></button><button type="button" class="secondary" id="edit-answer" data-t="edit"></button><button type="button" class="secondary" id="restart" data-t="restart"></button></div><p id="storage-note" class="help"></p></section>
</main>
<footer><div class="wrap footer-row"><span>Tavern Legend · <span data-t="brandSub"></span></span><span data-t="footer"></span></div></footer>
<dialog id="sheet-dialog" aria-labelledby="sheet-title"><div class="dialog-title"><h2 id="sheet-title" data-t="sheetTitle"></h2><button class="dialog-close" type="button" data-aria="close">×</button></div><div class="gallery-art"><div class="gallery-item"><div class="sprite" data-index="0" role="img" data-aria="palette1"></div><p>A · <span data-t="palette1"></span></p></div><div class="gallery-item"><div class="sprite" data-index="1" role="img" data-aria="palette2"></div><p>A · <span data-t="palette2"></span></p></div><div class="gallery-item"><div class="sprite" data-index="3" role="img" data-aria="top"></div><p>B · <span data-t="top"></span></p></div></div><p class="dialog-foot" data-t="sheetNote"></p></dialog>
'''
BODY = BODY.replace('__REASONS__', ''.join(f'<label class="reason"><input type="checkbox" name="reason" value="{key}"><span data-t="r_{key}"></span></label>' for key in ['color','part','cohesion','custom','simple','design','unclear','other']))

EXTRA_CSS = r'''
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
.header-tools{display:flex;align-items:center;gap:20px;min-width:0}.language-picker select{font:inherit;font-size:14px;padding:9px 30px 9px 12px;border:1px solid var(--line);border-radius:5px;background:#fffefa;color:var(--ink);max-width:170px;min-height:40px;cursor:pointer}.header-row{gap:16px}.header-row .identity{flex-shrink:0}.intro h1 .hero-first{font-family:inherit;color:var(--ink);font-weight:750}.intro p{font-size:16px;overflow-wrap:anywhere}.intro h1{overflow-wrap:anywhere;font-size:clamp(33px,3.2vw,46px)}.intro-aside p{font-size:14px}.concept{display:flex;flex-direction:column}.card-title{min-height:135px}.card-title h3{font-size:20px;line-height:1.45;overflow-wrap:anywhere}.card-title p{line-height:1.7}.stage{flex-shrink:0}.controls{flex:1}.variant{white-space:normal;line-height:1.45;min-width:0;min-height:57px;padding:10px 8px;overflow-wrap:anywhere}.variant>i,.mini-icon{flex-shrink:0}.dot.coordinated-one{background:conic-gradient(#e8e3d6 0 60%,#7191ae 60% 90%,#adb4bd 90%)}.dot.coordinated-two{background:conic-gradient(#202b47 0 60%,#7c3444 60% 90%,#c5a982 90%)}.dot{width:15px;height:15px}.control-top{align-items:flex-start;line-height:1.6}.control-top span{max-width:53%}.control-top span:last-child{text-align:right}.change-note{min-height:45px;font-size:14px}.figure.current:before{content:attr(data-concept)}.sprite{background:none;position:relative;overflow:hidden}.sprite img{position:absolute;top:0;left:0;width:300%;height:100%;max-width:none;display:block}.sprite[data-index="1"] img{left:-100%}.sprite[data-index="2"] img{left:-200%}.figure .base-img{width:auto;max-width:none;flex-shrink:0}.caption{bottom:-23px;max-width:145%;white-space:normal;text-align:center;line-height:1.4;font-size:13px}.stage{padding-bottom:40px}.change-note,.control-top span:last-child,.fair-note,.vote small,.submit-row p,.dialog-foot,.restored{font-size:14px}.reason-count{float:none;display:inline-block;margin-left:10px;font-size:13px}.minor-vote{align-items:flex-start}.minor-vote input{margin-top:3px;flex-shrink:0}.reason{align-items:flex-start}.reason input{margin-top:3px}.primary{white-space:normal;line-height:1.6;text-align:center}.section-head{align-items:flex-start}.section-head h2{line-height:1.7}.text-btn{line-height:1.7;max-width:40%;text-align:right}.sheet-labels{grid-template-columns:repeat(3,1fr)}.footer-row>span{display:block}.submit-row p{max-width:65%}.sheet-labels>span{min-width:0;overflow-wrap:anywhere}.question legend{overflow-wrap:anywhere}.answer-card dd{overflow-wrap:anywhere}.field-label{line-height:1.7}
@media(max-width:980px){.brand-sub{display:none}.tag{max-width:190px;line-height:1.5}.header-tools{gap:12px}}
@media(max-width:760px){.tag{display:none}.language-picker select{max-width:160px;font-size:14px}.header-row{height:76px}.intro h1{font-size:34px}.intro p{font-size:16px}.intro-aside p{font-size:14px}.card-title{min-height:0}.card-title h3{font-size:20px}.stage{height:calc(100vw - 65px);max-height:385px}.submit-row p{max-width:none}.choice-tabs{gap:6px}.variant{font-size:13px}.control-top{font-size:14px}.caption{font-size:12px}.text-btn{font-size:13px;white-space:normal}.completion h2{line-height:1.5;font-size:27px}.reason-count{display:block;margin-left:0;margin-top:8px}.completion-actions>*{width:100%}.brand{font-size:28px}}
'''

EXTRA_CSS += r'''
@media(max-width:760px){.variant{flex-direction:column;gap:5px;justify-content:center}.variant>span:not(.mini-icon){width:100%;overflow-wrap:normal;word-break:normal;hyphens:auto}.variant .mini-icon{font-size:16px}}
'''

SCRIPT = r'''
'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const copy=__LOCALES__;
const embeddedArt={base:'__BASE__',sheet:'__SHEET__',background:'__X3_BACKGROUND__',button:'__X3_BUTTON__'};
$$('img[data-art]').forEach(img=>img.src=embeddedArt[img.dataset.art]);
$$('.primary').forEach(btn=>btn.style.backgroundImage='url("'+embeddedArt.button+'")');
$$('.sprite').forEach(el=>{const img=document.createElement('img');img.src=embeddedArt.sheet;img.alt='';img.setAttribute('aria-hidden','true');el.appendChild(img);});
const storageKey='tavern-legend-skin-survey-v1',languageKey='tap4fun-skin-survey-language-v2';
const reasonKeys=['color','part','cohesion','custom','simple','design','unclear','other'];
const preferences=['a','b','equal','neither','unsure'];
const previewState={a:'palette1',b:'top'};
const previewData={a:{original:{label:'original',note:'noteOriginalA'},palette1:{label:'palette1',note:'notePalette1',index:0},palette2:{label:'palette2',note:'notePalette2',index:1}},b:{original:{label:'baseOutfit',note:'noteOriginalB'},top:{label:'top',note:'noteTop',index:3}}};
let locale='en',answer=null,storageWorked=true,errorKey=null;
function matchLocale(input){
 if(typeof input!=='string') return null;
 const raw=input.trim();
 const gameCodes={CN:'zh-CN',EN:'en',SP:'es',FR:'fr',ID:'id',DE:'de',KR:'ko',ZH:'zh-TW',RU:'ru',UA:'uk'};
 if(Object.hasOwn(gameCodes,raw))return gameCodes[raw];
 const code=raw.replaceAll('_','-').toLowerCase();
 if(code==='zh'||code.startsWith('zh-'))return /(?:hant|tw|hk|mo|cht)/.test(code)?'zh-TW':'zh-CN';
 const alias={cn:'zh-CN',kr:'ko',sp:'es',ua:'uk'};
 const first=code.split('-')[0];
 if(Object.hasOwn(alias,first))return alias[first];
 return Object.hasOwn(copy,first)?first:null;
}
function chooseInitialLanguage(){
 const params=new URLSearchParams(location.search);
 const playerCandidates=[params.get('player_lang'),params.get('lang'),params.get('locale'),window.TAP4FUN_PLAYER_LANGUAGE];
 for(const candidate of playerCandidates){const value=matchLocale(candidate);if(value)return {value,source:'player'};}
 try{const value=matchLocale(localStorage.getItem(languageKey));if(value)return {value,source:'saved'};}catch{}
 for(const candidate of [...(navigator.languages||[]),navigator.language]){const value=matchLocale(candidate);if(value)return {value,source:'browser'};}
 return {value:'en',source:'fallback'};
}
function t(key){return copy[locale][key];}
function preferenceLabel(key){return key==='a'?'A · '+t('aTitle'):key==='b'?'B · '+t('bTitle'):t(key);}
function renderPreview(group){
 const key=previewState[group],data=previewData[group][key],node=$('#preview-'+group);
 $$(`.variant[data-group="${group}"]`).forEach(btn=>btn.setAttribute('aria-pressed',String(btn.dataset.value===key)));
 node.classList.toggle('is-original',key==='original');node.dataset.concept=t('concept');
 if(data.index!==undefined)node.querySelector('.sprite').dataset.index=String(data.index);
 node.querySelector('.sprite').setAttribute('aria-label',t(data.label)+' · '+t('concept'));
 $('#caption-'+group).textContent=t(data.label);$('#note-'+group).textContent=t(data.note);
}
function updateReasons(){
 const inputs=$$('input[name="reason"]'),n=inputs.filter(i=>i.checked).length;
 inputs.forEach(i=>i.disabled=n>=2&&!i.checked);
 $('#reason-count').textContent=t('count').replace('{n}',n);$('#reason-count').classList.toggle('at-limit',n>=2);
}
function renderSummary(){
 if(!answer)return;
 $('#summary-preference').textContent=preferenceLabel(answer.preference);
 $('#summary-reasons').textContent=answer.reasons.map(r=>t('r_'+r)).join(' / ');
 $('#summary-feedback').textContent=answer.feedback||t('noFeedback');
 $('#receipt-value').textContent=answer.responseId||'';
 $('#submitted-time').textContent=answer.submittedAt?new Intl.DateTimeFormat(locale,{dateStyle:'medium',timeStyle:'short'}).format(new Date(answer.submittedAt)):'';
 $('#storage-note').textContent=t(storageWorked?'storageOk':'storageFail');
}
function setLanguage(next,source='manual'){
 if(!Object.hasOwn(copy,next))return;
 locale=next;document.documentElement.lang=locale;document.documentElement.dataset.languageSource=source;document.title=t('pageTitle');$('#locale').value=locale;
 $$('[data-t]').forEach(el=>el.textContent=t(el.dataset.t));
 $$('[data-aria]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.aria)));
 $$('[data-alt]').forEach(el=>el.alt=t(el.dataset.alt));
 $$('[data-placeholder]').forEach(el=>el.placeholder=t(el.dataset.placeholder));
 for(const group of ['a','b'])renderPreview(group);
 updateReasons();if(errorKey)$('#form-error').textContent=t(errorKey);renderSummary();
 if(source==='manual'){try{localStorage.setItem(languageKey,locale);}catch{}}
}
$('#locale').addEventListener('change',event=>setLanguage(event.target.value));
$$('.variant').forEach(btn=>btn.addEventListener('click',()=>{previewState[btn.dataset.group]=btn.dataset.value;renderPreview(btn.dataset.group);}));
$$('input[name="reason"]').forEach(input=>input.addEventListener('change',updateReasons));
$('#feedback').addEventListener('input',()=>$('#char-count').textContent=`${$('#feedback').value.length} / 300`);
function formError(key,selector){errorKey=key;$('#form-error').textContent=t(key);$('#form-error').hidden=false;$(selector).focus();}
__SUBMIT_HANDLER__
$('#edit-answer').addEventListener('click',()=>{$('#completion').hidden=true;$('#survey').hidden=false;$('#preference-field').scrollIntoView({block:'start'});$('input[name="preference"]:checked')?.focus({preventScroll:true});});
$('#restart').addEventListener('click',()=>{
 try{localStorage.removeItem(storageKey);}catch{}
 answer=null;pendingRequest=null;errorKey=null;$('#survey').reset();updateReasons();$('#char-count').textContent='0 / 300';$('#restored').hidden=true;$('#form-error').hidden=true;$('#completion').hidden=true;$('#survey').hidden=false;window.scrollTo({top:0});
});
$('#download-answer').addEventListener('click',()=>{
 if(!answer)return;
 const exported={...answer,exportLanguage:locale,preferenceLabel:preferenceLabel(answer.preference),reasonLabels:answer.reasons.map(r=>t('r_'+r))};
 const url=URL.createObjectURL(new Blob([JSON.stringify(exported,null,2)],{type:'application/json;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download='Tavern_Legend_skin_survey_'+locale+'.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
});
$('#open-sheet').addEventListener('click',()=>$('#sheet-dialog').showModal());$('.dialog-close').addEventListener('click',()=>$('#sheet-dialog').close());
$('#sheet-dialog').addEventListener('click',e=>{if(e.target===e.currentTarget){const r=e.currentTarget.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.currentTarget.close();}});
try{
 const prev=JSON.parse(localStorage.getItem(storageKey)||'null');
 if(prev&&prev.version===5&&preferences.includes(prev.preference)&&Array.isArray(prev.reasons)&&prev.reasons.length>=1&&prev.reasons.length<=2&&prev.reasons.every(r=>reasonKeys.includes(r))&&typeof prev.feedback==='string'){
  if(prev.requestId&&/^[0-9a-f-]{36}$/i.test(prev.requestId))pendingRequest={id:prev.requestId,signature:JSON.stringify({preference:prev.preference,reasons:prev.reasons,feedback:prev.feedback.trim(),language:prev.language})};
  $$('input[name="preference"]').forEach(i=>i.checked=i.value===prev.preference);$$('input[name="reason"]').forEach(i=>i.checked=prev.reasons.includes(i.value));$('#feedback').value=prev.feedback.slice(0,300);$('#char-count').textContent=`${$('#feedback').value.length} / 300`;$('#restored').hidden=false;
 }
}catch{}
const initialLanguage=chooseInitialLanguage();setLanguage(initialLanguage.value,initialLanguage.source);
'''
