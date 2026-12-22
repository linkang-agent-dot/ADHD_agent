"""Native provider submission UI; the parent never guesses submission success."""
BODY=r'''
<section id="google-survey" aria-labelledby="form-title">
 <div class="section-head"><h2 id="form-title"><span class="num">02</span><span data-t="formTitle"></span></h2><a id="open-google-form" class="text-btn" target="_blank" rel="noopener noreferrer" data-t="openForm"></a></div>
 <p class="collection-note" data-t="formNotice"></p>
 <p class="switch-note" data-t="switchNotice"></p>
 <iframe id="google-form" title="Tavern Legend survey" loading="lazy" referrerpolicy="strict-origin-when-cross-origin"></iframe>
</section>
'''
CSS=r'''
#google-survey{max-width:880px;margin:30px auto 50px;padding:24px;border:1px solid #68593d;border-radius:6px;background:#101823}
#google-survey .section-head{margin-bottom:12px}#google-survey h2{font-size:22px;line-height:1.6}
.collection-note{font-size:16px;line-height:1.8;margin:0;color:#e9dbbe}.switch-note{font-size:14px;line-height:1.7;margin:10px 0 20px;color:#bdb19c}
#google-form{display:block;width:100%;height:1550px;border:0;border-radius:5px;background:#f0ebf8}
@media(max-width:760px){#google-survey{padding:16px 10px;margin-top:24px}#google-survey h2{font-size:19px}#google-form{height:1750px}.collection-note{padding:0 6px}.switch-note{padding:0 6px}}
'''
SCRIPT=r'''
const formLinks=__FORM_LINKS__;
function setLanguage(next,source='manual'){
 if(!Object.hasOwn(copy,next))return;
 locale=next;document.documentElement.lang=locale;document.documentElement.dataset.languageSource=source;document.title=t('pageTitle');$('#locale').value=locale;
 $$('[data-t]').forEach(el=>el.textContent=t(el.dataset.t));
 $$('[data-aria]').forEach(el=>el.setAttribute('aria-label',t(el.dataset.aria)));
 $$('[data-alt]').forEach(el=>el.alt=t(el.dataset.alt));
 for(const group of ['a','b'])renderPreview(group);
 const url=new URL(formLinks[locale]);url.searchParams.set('hl',locale);
 $('#open-google-form').href=url.href;
 url.searchParams.set('embedded','true');
 if($('#google-form').getAttribute('src')!==url.href)$('#google-form').src=url.href;
 $('#google-form').title='Tavern Legend · '+t('formTitle');
 if(source==='manual'){try{localStorage.setItem(languageKey,locale);}catch{}}
}
$('#locale').addEventListener('change',event=>setLanguage(event.target.value));
$$('.variant').forEach(btn=>btn.addEventListener('click',()=>{previewState[btn.dataset.group]=btn.dataset.value;renderPreview(btn.dataset.group);}));
$('#open-sheet').addEventListener('click',()=>$('#sheet-dialog').showModal());$('.dialog-close').addEventListener('click',()=>$('#sheet-dialog').close());
$('#sheet-dialog').addEventListener('click',e=>{if(e.target===e.currentTarget){const r=e.currentTarget.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)e.currentTarget.close();}});
const initialLanguage=chooseInitialLanguage();setLanguage(initialLanguage.value,initialLanguage.source);
'''
