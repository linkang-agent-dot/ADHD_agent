(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const ACTIVE = new Set(['waiting','hook','reel']);
  const params = new URLSearchParams(location.search);
  const cfg = {wait:2.6,hook:1.9,stable:4.5,reelLimit:16,tight:0.95,loose:0.055};
  let state='opening', age=0, held=false, paused=false, tension=.52, progress=0;
  let extreme=0, pressed=false, perfect=false, last=performance.now(), modalKind='', raf;
  const events=[], control=$('control'), dialogs=[$('pauseDialog'),$('exitDialog'),$('skinDialog')];
  const idle=$('idleVideo'), success=$('successVideo');
  function log(type,detail=''){events.push({type,detail,at:performance.now(),state});}
  function announce(text){$('announcer').textContent=text;}
  function layout(){const rect=$('stage').getBoundingClientRect();const width=Math.min(rect.width,rect.height*9/16);$('portrait').style.width=width+'px';$('portrait').style.height=width*16/9+'px';}
  new ResizeObserver(layout).observe($('stage'));
  function stopVideos(){idle.pause();success.pause();}
  function play(video){if(!video.getAttribute('src'))return;video.play().catch(()=>log('video-play-blocked'));}
  function idleView(){success.pause();success.classList.remove('show');if(MEDIA.idle){idle.classList.add('show');if(!paused)play(idle);}else idle.classList.remove('show');}
  function resultVideo(){idle.pause();idle.classList.remove('show');if(MEDIA.success){success.currentTime=0;success.classList.add('show');if(!paused)play(success);}else success.classList.remove('show');}
  const heading=(step,title,speech)=>`<div class="stage-kicker">${step}</div><h2>${title}</h2><p class="speech">${speech}</p>`;
  const button=(action,label,extra='')=>`<button class="action" data-action="${action}" ${extra}>${label}</button>`;
  function render(){
    $('phone').dataset.state=state;
    $('floatCue').classList.toggle('active',state==='hook'&&!paused);
    $('floatCue').disabled=state!=='hook'||paused;
    $('cueTag').textContent=state==='waiting'?'看右边的浮漂':state==='hook'?'现在，提竿！':state==='reel'?'跟着她，一松一紧':'';
    if(state==='opening')control.innerHTML=heading('专属时刻 · 阿米娜','这一竿，和她一起。','“坐近一点。浮漂动的时候，我会告诉你。”')+button('start','陪她钓一会儿')+'<p class="hint">约20秒 · 点击提竿，再长按收线</p>';
    else if(state==='waiting')control.innerHTML=heading('01 / 03 · 等待','先听一听海风。','“别急。眼睛看浮漂，手先稳住。”')+button('early','等浮漂亮起…')+'<p class="hint">浮漂亮起后再点；现在点击不会结束这一轮</p>';
    else if(state==='hook')control.innerHTML=heading('02 / 03 · 提竿','鱼咬钩了！','“就是现在——握紧。”')+button('hook','点击提竿','id="hookButton"')+'<div class="progress-track"><div class="progress-fill" id="hookClock"></div></div><p class="hint">点击按钮、浮漂圆环，或按一下空格键</p>';
    else if(state==='reel')control.innerHTML='<div class="stage-kicker">03 / 03 · 一松一紧</div><h2>她握着竿，你来收线。</h2><div class="tension-head"><span>太松</span><span id="tensionLabel">张力 52%</span><span>太紧</span></div><div class="tension-rail" role="meter" aria-label="鱼线张力" aria-valuemin="0" aria-valuemax="100" aria-valuenow="52" id="tensionMeter"><span class="safe-zone"></span><i class="needle" id="needle"></i></div><div class="holding-help" id="holdingHelp">长按收线，松手卸力，保持在青色区域</div><button class="action" id="holdButton" data-action="hold">按住收线 · 松开卸力</button><div class="progress-track" role="progressbar" aria-label="收线进度" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="reelProgress"><div class="progress-fill" id="reelFill"></div></div>';
    else if(state==='success')control.innerHTML=heading('同钓完成 · '+(perfect?'默契十足':'稳稳接住'),'这一次，她先笑了。','“不错。下次，也坐我旁边。”')+'<div class="button-row">'+button('restart','再陪她一会儿')+'<button class="secondary" data-action="skin">看皮肤</button></div><p class="hint">专属互动演出 · 不消耗鱼饵、不额外投奖</p>';
    else if(state==='failure')control.innerHTML=heading('这一竿 · 再来一次','这一竿，没关系。','“松一点，我在呢。我们再试一次。”')+button('restart','重新同钓')+'<button class="small-link" data-action="leave">回到码头</button>';
    else if(state==='closed')control.innerHTML=heading('已回到码头','海风还在。','想再见她时，随时可以回来。')+button('start','再去船上')+'<button class="small-link" data-action="skin">查看英雄皮肤</button>';
    announce(control.querySelector('h2')?.textContent||state);
  }
  function setState(next,reason=''){held=false;state=next;age=0;extreme=0;log('state',next+':'+reason);if(next==='success')resultVideo();else idleView();render();}
  function start(){closeDialogs();paused=false;tension=.52;progress=0;pressed=false;perfect=false;setState('waiting');}
  function hook(){if(paused||state!=='hook')return;perfect=age<.65;tension=.52;progress=0;pressed=false;setState('reel');}
  function fail(reason){log('failure',reason);setState('failure',reason);}
  function closeDialogs(){dialogs.forEach(d=>{if(d.open)d.close();});modalKind='';}
  function openModal(kind){if(modalKind)return;held=false;paused=true;modalKind=kind;stopVideos();$('floatCue').classList.remove('active');$(kind+'Dialog').showModal();log('pause',kind);}
  function resume(){const kind=modalKind;closeDialogs();paused=false;last=performance.now();state==='success'?play(success):idleView();render();log('resume',kind);}
  function leave(){closeDialogs();paused=false;held=false;setState('closed');stopVideos();}
  document.addEventListener('click',e=>{
    const b=e.target.closest('[data-action]');if(!b||b.disabled)return;
    const action=b.dataset.action;
    if(action==='start'||action==='restart')start();
    else if(action==='hook')hook();
    else if(action==='early'&&state==='waiting'){$('cueTag').textContent='再等一等，她还没发出信号。';log('early-tap');}
    else if(action==='pause')openModal('pause');
    else if(action==='exit')openModal('exit');
    else if(action==='skin')openModal('skin');
    else if(['resume','cancel-exit','close-skin'].includes(action))resume();
    else if(['leave','confirm-exit'].includes(action))leave();
  });
  document.addEventListener('pointerdown',e=>{if(e.target.closest('[data-action="hold"]')&&state==='reel'&&!paused){e.preventDefault();held=true;pressed=true;e.target.setPointerCapture?.(e.pointerId);log('hold-start');}});
  const release=()=>{if(held)log('hold-end');held=false;};
  ['pointerup','pointercancel','lostpointercapture'].forEach(name=>document.addEventListener(name,release));
  document.addEventListener('keydown',e=>{if(e.code!=='Space'||modalKind)return;if(ACTIVE.has(state)){e.preventDefault();if(e.repeat)return;if(state==='hook')hook();else if(state==='reel'){held=true;pressed=true;log('key-hold');}}});
  document.addEventListener('keyup',e=>{if(e.code==='Space')release();});
  document.addEventListener('visibilitychange',()=>{if(document.hidden&&(ACTIVE.has(state)||state==='success'))openModal('pause');});
  window.addEventListener('blur',()=>{release();if(ACTIVE.has(state)||state==='success')openModal('pause');});
  dialogs.forEach(d=>d.addEventListener('cancel',e=>{e.preventDefault();resume();}));
  idle.addEventListener('error',()=>{idle.classList.remove('show');log('idle-error');});
  success.addEventListener('error',()=>{success.classList.remove('show');log('success-error');});
  success.addEventListener('ended',()=>log('success-video-ended'));
  function tick(now){const dt=Math.min(.08,(now-last)/1000);last=now;
    if(!paused){
      age+=dt;
      if(state==='waiting'&&age>=cfg.wait)setState('hook');
      else if(state==='hook'){
        const clock=$('hookClock');if(clock)clock.style.width=Math.max(0,100-age/cfg.hook*100)+'%';
        if(age>cfg.hook)fail('missed_hook');
      }else if(state==='reel'){
        tension=Math.max(0,Math.min(1,tension+dt*(held ? .255 : -.185)+dt*.025*Math.sin(age*4.2)));
        const inBand=tension>=.36&&tension<=.74;
        if(inBand&&pressed)progress+=dt;
        if(tension>=cfg.tight||tension<=cfg.loose)extreme+=dt;else extreme=0;
        $('needle').style.left=(tension*100)+'%';
        $('tensionLabel').textContent='张力 '+Math.round(tension*100)+'%';
        $('tensionMeter').setAttribute('aria-valuenow',Math.round(tension*100));
        $('holdButton').classList.toggle('holding',held);
        $('holdingHelp').textContent=inBand?'很好，跟着这个节奏。':tension>.74?'太紧了，松一下手。':'线松了，按住收一点。';
        $('holdingHelp').style.color=inBand?'#b8e3cb':'#f0bf88';
        const percent=Math.min(100,progress/cfg.stable*100);$('reelFill').style.width=percent+'%';$('reelProgress').setAttribute('aria-valuenow',Math.round(percent));
        if(progress>=cfg.stable)setState('success');
        else if(extreme>=.65)fail(tension>cfg.tight?'line_too_tight':'line_too_loose');
        else if(age>=cfg.reelLimit)fail('reel_timeout');
      }
    }
    raf=requestAnimationFrame(tick);
  }
  if(params.get('test')==='1')Object.defineProperty(window,'QTE_REVIEW',{value:{snapshot:()=>({state,age,held,paused,tension,progress,perfect,modalKind,events:events.slice()}),config:{...cfg}},writable:false});
  window.addEventListener('pagehide',()=>{cancelAnimationFrame(raf);release();stopVideos();});
  render();layout();idleView();raf=requestAnimationFrame(tick);
})();
