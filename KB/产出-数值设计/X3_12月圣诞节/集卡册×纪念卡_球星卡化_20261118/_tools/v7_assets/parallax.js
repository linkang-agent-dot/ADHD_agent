// ===== ⑤ 深度视差（改写自 X3 卡片视差陈列台 demo 的射线步进 Shader，加卡框遮罩：框不动） =====
(function(){
const PX = %%PX_JSON%%;
const cv = document.getElementById('pxCanvas'), still = document.getElementById('pxStill'), stage = document.getElementById('pxStage'), cardEl = document.getElementById('pxCard');
still.src = PX.color;
let mode = 0, steps = 12, hover = false; const ptr = {x:0,y:0}, sp = {x:0,y:0,vx:0,vy:0};
const VS = 'attribute vec2 p;varying vec2 uv;void main(){uv=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
const FS = [
'precision highp float;varying vec2 uv;uniform sampler2D colour,depth,frame;uniform vec2 size,pointer;uniform float strength,focus;uniform int mode,stepBudget;',
'float nr(vec2 p){return texture2D(depth,p).r;} vec3 art(vec2 p){return texture2D(colour,p).rgb;}',
'void main(){',
'  if(mode==3){gl_FragColor=vec4(vec3(nr(uv)),1.);return;}',
'  float fm=texture2D(frame,uv).r; vec3 base=art(uv);',
'  if(mode==2){gl_FragColor=vec4(base,1.);return;}',
'  float aspect=size.x/size.y; vec2 off=-pointer*strength*vec2(1./aspect,1.); float shiftPx=length(off*size);',
'  vec2 u=uv; vec3 col=base; vec2 hp=uv;',
'  if(mode==0 && shiftPx>.01){',
'    int st=int(clamp(ceil(shiftPx*2.),4.,float(stepBudget)));',
'    vec2 prev=u-off*(1.-focus); float pd=nr(prev); float pdiff=pd-1.; vec2 pt=prev; bool hole=false; float bg=0.;',
'    for(int i=1;i<=24;i++){ if(i>st)break; float layer=1.-float(i)/float(st); pt=u-off*(layer-focus); float n=nr(pt); float d=n-layer;',
'      if(d>=0.){ if(n-pd>.12){hole=true;bg=pd;pt=prev;} else {pt=mix(prev,pt,pdiff/(pdiff-d));} break; }',
'      prev=pt;pd=n;pdiff=d; }',
'    hp=pt;',
'    if(hole){ vec2 dir=normalize(off*size); vec2 ac=vec2(-dir.y,dir.x)/size; vec3 sm=vec3(0.); float w=0.;',
'      for(int k=-2;k<=2;k++){ vec2 q=pt+ac*float(k)*2.; if(nr(q)<=bg+.08){float ww=1./(1.+abs(float(k))*.35); sm+=art(q)*ww; w+=ww;} }',
'      col = w>0.? sm/w : art(pt);',
'    } else col=art(pt);',
'  }',
'  float mv=smoothstep(.015,.7,length(pointer));',
'  vec2 tx=1./size; float n0=nr(hp); vec2 nrm=vec2(nr(hp+vec2(tx.x,0.))-n0,nr(hp+vec2(0.,tx.y))-n0);',
'  float sweep=1.-smoothstep(.02,.30,abs(uv.x+uv.y*.38-.69+pointer.x*.55));',
'  float facet=mode==0? .35+.65*smoothstep(0.,.04,abs(dot(nrm,pointer))) : .7;',
'  vec3 tint=mix(vec3(.52,.69,.89),vec3(1.,.78,.47),uv.y);',
'  col+=tint*mv*sweep*facet*.18;',
'  col=mix(col,base+tint*mv*sweep*.10,fm);',
'  gl_FragColor=vec4(clamp(col,0.,1.),1.);',
'}'].join('\n');
let gl=null,U={};
function fail(msg){ cv.hidden=true; still.hidden=false; document.getElementById('pxHint').textContent=msg; }
try{ gl=cv.getContext('webgl',{alpha:false,antialias:false}); }catch(e){}
if(!gl){ fail('当前浏览器不支持 WebGL，显示静态原图'); return; }
function sh(t,src){const o=gl.createShader(t);gl.shaderSource(o,src);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(o));return o;}
let prog;
try{ prog=gl.createProgram(); gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS)); gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS)); gl.linkProgram(prog);
  if(!gl.getProgramParameter(prog,gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(prog)); }catch(e){ console.error(e); fail('Shader 编译失败，显示静态原图'); return; }
gl.useProgram(prog);
const buf=gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER,buf); gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
const loc=gl.getAttribLocation(prog,'p'); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
['colour','depth','frame','size','pointer','strength','focus','mode','stepBudget'].forEach(n=>U[n]=gl.getUniformLocation(prog,n));
gl.uniform1i(U.colour,0); gl.uniform1i(U.depth,1); gl.uniform1i(U.frame,2);
gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE);
function tex(unit,img){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,t);
  [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER].forEach(k=>gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR));
  [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T].forEach(k=>gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE));
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);}
const load=src=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=no;i.src=src;});
let ready=false, W=510, H=768;
Promise.all([load(PX.color),load(PX.depth),load(PX.mask)]).then(([c,d,m])=>{W=c.naturalWidth;H=c.naturalHeight;tex(0,c);tex(1,d);tex(2,m);ready=true;}).catch(()=>fail('图片解码失败'));
stage.addEventListener('pointermove',e=>{const r=cardEl.getBoundingClientRect();hover=true;
  ptr.x=Math.max(-1,Math.min(1,(e.clientX-(r.left+r.width/2))/(r.width*.6)));ptr.y=Math.max(-1,Math.min(1,(e.clientY-(r.top+r.height/2))/(r.height*.55)));});
stage.addEventListener('pointerleave',()=>{hover=false;});
document.querySelectorAll('[data-pxm]').forEach(b=>b.addEventListener('click',()=>{mode=+b.dataset.pxm;document.querySelectorAll('[data-pxm]').forEach(x=>x.classList.toggle('on',x===b));}));
document.querySelectorAll('[data-pxq]').forEach(b=>b.addEventListener('click',()=>{steps=+b.dataset.pxq;document.querySelectorAll('[data-pxq]').forEach(x=>x.classList.toggle('on',x===b));}));
const str=document.getElementById('pxStr');
str.addEventListener('input',()=>{const v=+str.value;document.getElementById('pxStrV').textContent=v.toFixed(1)+'%';
  const h=document.getElementById('pxStrHint');h.textContent=v>5?'超过 5% 轮廓露底明显':'建议 2%~4%';h.style.color=v>5?'#ff988e':'';});
let last=0,fc=0,fs=0;
function frame(now){
  const t=now*.001, dt=Math.min(.05,Math.max(0,t-last)); last=t;
  const tg = hover? ptr : {x:.5*Math.sin(t*1.3), y:.32*Math.sin(t*1.05+1)};
  const dec=Math.exp(-16*dt);
  ['x','y'].forEach(a=>{const v='v'+a,dx=sp[a]-tg[a],r=sp[v]+16*dx; sp[a]=tg[a]+(dx+r*dt)*dec; sp[v]=(sp[v]-16*r*dt)*dec;});
  const tilt = mode===2||mode===3 ? 0 : 8;
  cardEl.style.setProperty('--rx',(-tilt*sp.y).toFixed(2)+'deg'); cardEl.style.setProperty('--ry',(tilt*sp.x).toFixed(2)+'deg');
  if(ready){
    const dpr=Math.min(window.devicePixelRatio||1,1.6), w=Math.min(W,Math.round(cv.clientWidth*dpr)), h=Math.min(H,Math.round(cv.clientHeight*dpr));
    if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;gl.viewport(0,0,w,h);}
    gl.uniform2f(U.size,w,h); gl.uniform2f(U.pointer,sp.x,sp.y); gl.uniform1f(U.strength,(+str.value)/100); gl.uniform1f(U.focus,.55);
    gl.uniform1i(U.mode,mode); gl.uniform1i(U.stepBudget,steps); gl.drawArrays(gl.TRIANGLE_STRIP,0,4);
    if(!fs)fs=now; fc++; if(now-fs>=500){document.getElementById('pxFps').textContent=Math.round(fc*1000/(now-fs));fc=0;fs=now;}
  }
  requestAnimationFrame(frame);
}
requestAnimationFrame(frame);
})();