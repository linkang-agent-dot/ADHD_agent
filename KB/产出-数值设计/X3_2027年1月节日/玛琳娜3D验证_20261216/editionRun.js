import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
const $=id=>document.getElementById(id),cv=document.querySelector('canvas'),r=new T.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true}),scene=new T.Scene(),bg=new T.Scene(),cam=new T.PerspectiveCamera(32,1,.02,150),V=(...a)=>new T.Vector3(...a),pi=Math.PI,{sin,cos,abs}=Math
const rt=new T.WebGLRenderTarget(800,500,{samples:2});const blur={value:.006},back=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{tex:{value:rt.texture},radius:blur},vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,.99999,1.);}',fragmentShader:`uniform sampler2D tex;uniform float radius;varying vec2 p;void main(){
vec3 c=vec3(0.);
for(int i=0;i<16;i++){float a=2.4*float(i);c+=texture2D(tex,p+vec2(cos(a),sin(a))*radius*sqrt(float(i)/16.)).rgb;}
float sun=pow(max(0.,1.-length((p-vec2(.04,1.02))*vec2(1.1,1.))),4.);
gl_FragColor=vec4(c/16.+vec3(.87,.55,.21)*sun,1.);
#include <colorspace_fragment>
}`,depthTest:false,depthWrite:false}));back.frustumCulled=false;back.renderOrder=-10;scene.add(back)
function size(){let w=innerWidth,h=innerHeight;cam.aspect=w/h;cam.updateProjectionMatrix();r.setPixelRatio(Math.min(devicePixelRatio*1.25,2,2300/w));r.setSize(w,h);rt.setSize(Math.round(w*.72),Math.round(h*.72))}
size();onresize=size
let seed=19,rand=()=> (seed=seed*16807%2147483647)/2147483647
function mesh(g,m,x,y,z,s=bg){let a=new T.Mesh(g,m);a.position.set(x,y,z);s.add(a);return a}
const basic=c=>new T.MeshBasicMaterial({color:c}),box=new T.BoxGeometry(),sphere=new T.SphereGeometry(1,16,12),pieces=[]
function part(g,c,x,y,z,w,h,d,ry=0,rz=0){let a=g.toNonIndexed(),v=a.attributes.position,col=new T.Color(c),arr=[];a.scale(w,h,d);a.rotateZ(rz);a.rotateY(ry);a.translate(x,y,z)
for(let i=0;i<v.count;i++)arr.push(col.r,col.g,col.b);a.setAttribute('color',new T.Float32BufferAttribute(arr,3));pieces.push(a)}
const block=(...a)=>part(box,...a)
bg.fog=new T.FogExp2(0xffebdc,.012)
bg.add(new T.HemisphereLight(0xfffaff,0xd7d8ff,1.86))
let sun=new T.DirectionalLight(0xffebbe,2.1);sun.position.set(-6,7,-3);bg.add(sun)
let sky=mesh(new T.SphereGeometry(105,48,32),new T.ShaderMaterial({side:T.BackSide,vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:`varying vec3 d;void main(){vec3 n=normalize(d);float s=max(0.,dot(n,normalize(vec3(-.55,.32,-1))));gl_FragColor=vec4(mix(vec3(1.,.87,.69),vec3(.055,.46,.89),smoothstep(-.08,.24,n.y))+vec3(1.,.64,.27)*(pow(s,18.)*.61+pow(s,600.)*3.),1.);
#include <colorspace_fragment>
}`}),0,0,0)
for(let i=0;i<22;i++){let a=i*2.4,h=6+rand()*17;for(let j=0;j<9;j++)part(sphere,0xfff9ed,cos(a)*48+rand()*11,h+rand()*2,sin(a)*48+rand()*6,3+rand()*4,1+rand()*2,3)}
for(let i=-20;i<=20;i++)block(i%2?0x69b862:0x76c56b,i*2,-.07,0,2,.1,80)
let dirt=mesh(new T.CircleGeometry(2.1,96),basic(0xe6a57a),0,-.013,0);dirt.rotation.x=-pi/2
for(let k of [-1,1]){block(0xfff7df,k*7,-.006,-6.4,.07,.008,20,-k*.785);for(let x of [.48,1.13])block(0xfff8dc,k*x,0,0,.035,.008,1.65)}
for(let i=0;i<48;i++){let a=i*pi/24,x=sin(a),z=-cos(a),b=(c,y,w,h,d=0.1,off=0)=>block(c,x*(13+off),y,z*(13+off),w,h,d,-a)
b(0x15637a,.7,1.74,1.45);b(0xffbf44,1.45,1.74,.08);b(0xc6dae1,2.6,.04,2.25);b(0x7ba6b2,3.66,1.74,.035)
for(let j=0;j<5;j++)b([0x5896b1,0x75b2c1,0xfff2cf,0xe56e54,0xf58964][j],1.5+j*.39,2.45,.45,.66,2+j*.61)
if(i%4===1){b(0x526f89,3,.11,6,.12,2);b(0xfff6dc,5.8,7.99,.19,4,3);b(0x25547c,5.62,8,.21,.2,1)}
if(i%6===3){b(0x47617d,5,.16,10,.2,6);b(0x375674,10,3.4,1.65,.22,6)
for(let j=-3;j<4;j++)for(let m=-1;m<2;m++)part(sphere,0xffffed,x*18.8+j*.46*cos(a),10+m*.48,z*18.8+j*.46*sin(a),.2,.2,.2)}
if(i%2===0){b(0xeae5d8,4,.045,8,.06,4);b(i%4?0xff5b46:0x1d90c6,7.42,1.45,.82,.04,4)}
for(let j=0;j<4;j++)part(new T.IcosahedronGeometry(1,1).index?sphere:treeGeo(),[0x2a936e,0x7db453,0xbcd566,0x418661][j],x*24+rand()*6,3+rand()*4,z*24,3,3,3)}
function treeGeo(){return new T.SphereGeometry(1,7,5)}
let stands=mesh(mergeGeometries(pieces),new T.MeshLambertMaterial({vertexColors:true}),0,0,0)
stands.scale.set(1.94,.81,1.94)
let fans=[],colors=[]
for(let i=0;i<9800;i++){let a=rand()*pi*2,t=rand()*5,r=29+t*1.02;fans.push(r*sin(a),1.46+t*.32,-r*cos(a));colors.push(...new T.Color([0xffefb3,0x509bd4,0xf46842,0xfafafa,0x194269][i%5]).toArray())}
let crowd=new T.BufferGeometry();crowd.setAttribute('position',new T.Float32BufferAttribute(fans,3));crowd.setAttribute('color',new T.Float32BufferAttribute(colors,3));bg.add(new T.Points(crowd,new T.PointsMaterial({size:.44,map:null,vertexColors:true})))
function texture(w,h,fn){let c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'));let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;return t}
const board=texture(1024,384,c=>{c.fillStyle='#113355';c.fillRect(0,0,1024,384);c.strokeStyle='#8edadd';c.lineWidth=10;c.strokeRect(10,10,1004,364);c.fillStyle='#ffdf78';c.font='bold italic 90px Arial';c.fillText('SUMMER LEAGUE',100,119);c.fillStyle='white';c.font='bold 69px monospace';c.fillText('HOME   0 1 0 0 2   3',80,230);c.fillText('AWAY   1 0 0 1 0   2',80,320)})
mesh(new T.PlaneGeometry(7,2.625),new T.MeshBasicMaterial({map:board}),-6,3.61,-21.4)
const glow=texture(128,128,c=>{let g=c.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'white');g.addColorStop(.5,'#ffffff80');g.addColorStop(1,'#fff0');c.fillStyle=g;c.fillRect(0,0,128,128)})
let shadow=mesh(new T.PlaneGeometry(1.65,.77),new T.MeshBasicMaterial({color:0x502d3b,map:glow,transparent:true,opacity:.64}),.07,.001,0,scene);shadow.rotation.x=-pi/2
let motes=new T.BufferGeometry();motes.setAttribute('position',new T.Float32BufferAttribute(Array.from({length:420},(_,i)=>rand()*6-(i%3===1?1:3)),3))
let dust=new T.Points(motes,new T.PointsMaterial({color:0xffed92,transparent:true,opacity:.75,size:.026,map:glow,depthWrite:false,blending:T.AdditiveBlending}));scene.add(dust)
let leather=texture(1024,512,c=>{c.fillStyle='#fffae9';c.fillRect(0,0,1024,512);c.strokeStyle='#c4312c';c.lineWidth=4;for(let k of [-1,1])for(let i=0;i<1024;i+=11){let y=256+k*(115+68*cos(i*pi/256));c.beginPath();c.moveTo(i-6,y-10);c.lineTo(i,y);c.lineTo(i-6,y+10);c.stroke()}})
let ball=mesh(new T.SphereGeometry(.037,48,32),new T.MeshStandardMaterial({map:leather}),0,0,0,scene)
scene.add(new T.HemisphereLight(0xfffaff,0xe5ada2,1.65),sun.clone())

let face={value:new T.Vector4()},bones={},base={},world={},actor
function setup(g){actor=g.scene;scene.add(actor);actor.updateMatrixWorld(true)
actor.traverse(o=>{if(o.isBone){bones[o.name]=o;base[o.name]=o.quaternion.clone();world[o.name]=o.parent.getWorldQuaternion(new T.Quaternion())}
if(!o.isSkinnedMesh)return
o.frustumCulled=false
let mat=o.material;mat.map.anisotropy=8;mat.normalScale.set(.22,.22);mat.metalness=0;mat.roughness=.89
mat.onBeforeCompile=s=>{s.uniforms.face=face
s.vertexShader='uniform vec4 face; varying vec3 localP;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
localP=position;
vec2 lip=(position.xy-vec2(-.0005,1.458))/.026;
if(position.z>.08){
 transformed.y+=face.w*.005*exp(-5.*pow(abs(abs(lip.x)-.86),2.)-6.*lip.y*lip.y);
 transformed.x+=face.w*.002*lip.x*exp(-dot(lip,lip));}
`)
s.fragmentShader='uniform vec4 face; varying vec3 localP;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
vec2 p=vec2((abs(localP.x)-.032)*4000.,(localP.y-1.515)*4000.);
float x=p.x/54., y=p.y-.18*p.x;
if(localP.z>.087&&abs(x)<1.55&&abs(y)<59.){
 float shut=face.x;
 vec3 skin=vec3(.91,.466,.336);
 float wipe=(1.-smoothstep(27.,54.,abs(y)))*(1.-smoothstep(1.,1.46,abs(x)));
 diffuseColor.rgb=mix(diffuseColor.rgb,skin*.92,shut*wipe);
 float w=max(0.,1.-x*x);
 float top=mix(26.*w-5.,-13.*w-4.,shut);
 float bottom=mix(-19.*w-5.,-13.*w-4.,shut);
 float mask=smoothstep(-1.8,1.8,min(top-y,y-bottom))*(1.-smoothstep(.91,1.,abs(x)))*(1.-shut);
 vec2 iris=vec2(p.x*sign(localP.x)-face.y*13.,p.y-3.-face.z*8.)/25.;
 float a=length(iris);
 vec3 ink=vec3(.031,.012,.022);
 vec3 col=mix(vec3(.035,.09,.125),vec3(.10,.48,.49),(1.-smoothstep(-.82,.48,iris.y)));
 col+=vec3(.18,.14,.04)*pow(max(0.,1.-abs(a-.61)*6.),2.);
 col=mix(ink,col,smoothstep(.39,.48,a)*(1.-smoothstep(.82,1.,a)));
 col=mix(col,vec3(.95,.87,.83),smoothstep(.98,1.05,a));
 col*=.65+.35*smoothstep(0.,15.,top-y);
 col+=vec3(1.7)*(1.-smoothstep(.123,.2,length(iris-vec2(-.29,.31))))+vec3(.9)*(1.-smoothstep(.045,.10,length(iris-vec2(.36,-.39))));
 diffuseColor.rgb=mix(diffuseColor.rgb,col,mask);
 float lash=(1.-smoothstep(2.,5.,abs(y-top-1.)))*(1.-smoothstep(.93,1.23,abs(x)));
 diffuseColor.rgb=mix(diffuseColor.rgb,ink,lash);
}`).replace('#include <opaque_fragment>',`
vec3 light=normalize(vec3(-.55,.7,.46));
float nd=dot(normal,light);
float rim=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),3.);
vec3 beauty=diffuseColor.rgb*(vec3(.76,.73,.8)+vec3(.36,.325,.28)*smoothstep(-.24,.34,nd));
outgoingLight=mix(beauty,outgoingLight,.25)+rim*vec3(.73,.46,.24)*smoothstep(-.48,.33,nd);
outgoingLight+=vec3(.08,.034,.012)*max(0.,normal.y);
#include <opaque_fragment>`.replace('vec3 light=', 'vec3 keyDir=').replace('normal,light','normal,keyDir').replace('smoothstep(.48,-.82,iris.y)','(1.-smoothstep(-.82,.48,iris.y))'))
}
});addCharacter(actor.getObjectByName('char1'));evening();start=performance.now();requestAnimationFrame(loop)}
function rot(n,x,y,z){let q=world[n],delta=new T.Quaternion().setFromEuler(new T.Euler(x*pi/180,y*pi/180,z*pi/180));bones[n].quaternion.copy(q).invert().multiply(delta).multiply(q).multiply(base[n])}
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=v=>clamp(v)**2*(3-2*clamp(v)),pulse=(t,a,b,c,d)=>ease((t-a)/(b-a))*ease((d-t)/(d-c))
let start,last=0,mode='intro',since=0,dist=3.65,target=1.03,yaw=-.62,goal=-.09,zoom=1.49,height=1.316,mx=0,my=0,down,drag,touch=0,count=0
let ac,gain
$('audio').onclick=()=>{if(!ac){ac=new AudioContext();gain=ac.createGain();gain.connect(ac.destination);gain.gain.value=0
let buf=ac.createBuffer(1,ac.sampleRate*4,ac.sampleRate),a=buf.getChannelData(0),v=0;for(let i=0;i<a.length;i++){v=.985*v+.015*(Math.random()-.5);a[i]=v*(.5-.3*cos(i/a.length*pi*4))}let src=ac.createBufferSource();src.buffer=buf;src.loop=true;src.connect(gain);src.start()}
ac.resume();gain.gain.value=gain.gain.value?0:.55;$('audio').textContent=gain.gain.value?'声音 · 开':'声音 · 关';tone(870,.13)}
function tone(f,d){if(!gain)return;let o=ac.createOscillator(),v=ac.createGain(),t=ac.currentTime;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.41,t+d);v.gain.setValueAtTime(.16,t);v.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(v);v.connect(gain);o.start();o.stop(t+d)}
function play(m){mode=m;since=performance.now();goal=m==='hit'?-.29:m==='bat'?-.27:m==='view'?.18:m==='near'?.115:-.075;zoom=m==='hit'?2.37:m==='bat'?2.08:m==='view'?4.18:m==='near'?.88:m==='toss'?2.16:1.53;height=m==='hit'?1.16:m==='bat'?1.159:m==='view'?.82:m==='near'?1.465:m==='toss'?1.17:1.315;touch=0
if(m==='intro'){batMix=0;yaw=-.62;dist=3.65;target=1.03;zoom=1.49;height=1.316}
if(m==='toss'){count++;tone(310,.18)}}
$('compare').onclick=()=>{newLook=!newLook;(newLook?env1:env0)();$('compare').textContent=newLook?'对照旧版':'返回新版';if(!newLook&&mode==='hit')play('bat')}
$('wink').onclick=()=>{if(!newLook)$('compare').click();play('near');winkT=(performance.now()-start)/1000+.74}
$('clean').onclick=()=>document.body.classList.toggle('clean')
onkeydown=e=>{if(e.code==='Space'){e.preventDefault();$('compare').click()}if(e.key==='Escape')document.body.classList.remove('clean')}
for(let m of ['view','near','toss','bat','hit'])$(m).onclick=()=>{if((m==='bat'||m==='hit')&&!newLook)$('compare').click();play(m)}
$('reset').onclick=()=>play('intro')
$('shot').onclick=()=>{let a=document.createElement('a');a.download='Marina-33.png';a.href=cv.toDataURL();a.click();tone(950,.09)}
cv.onpointerdown=e=>{down=[e.clientX,e.clientY,goal];drag=false;cv.setPointerCapture(e.pointerId)}
cv.onpointermove=e=>{mx=e.clientX/innerWidth*2-1;my=1-e.clientY/innerHeight*2;if(!down)return;let dx=e.clientX-down[0];if(abs(dx)>5)drag=true;if(drag){goal=down[2]-dx*5/innerWidth;touch=1}}
cv.onpointercancel=()=>down=null
cv.onpointerup=e=>{down=null;if(drag)return;let p=ball.position.clone().project(cam);play(ball.visible&&Math.hypot((p.x+1)*innerWidth/2-e.clientX,(1-p.y)*innerHeight/2-e.clientY)<Math.max(44,innerHeight*.06)?'toss':'wave')}
cv.onwheel=e=>{zoom=clamp(zoom+e.deltaY*.001,.76,4.6);height=clamp(1.68-zoom*.218,.88,1.49);touch=1}

let prev=-1
function loop(now){
let t=(now-start)/1000,u=(now-(since||start))/1000,dt=clamp((now-last)/1000,0,.12);last=now
if(window.freeze!=null){u=window.freeze;t=u;dt=10};if(window.angle!=null)yaw=goal=window.angle;let intro=mode==='intro',greet=intro||mode==='wave',pass=mode==='toss',near=mode==='near',a=pass?u:-1
let hit=mode==='hit',h=hit?u:-1,contact=1.98
let track=pulse(h,.9,1.95,2.41,3.45);let drive=pulse(h,1.48,1.96,2.35,3.65),finish=pulse(h,2.13,2.46,2.82,3.55),ready=pulse(h,.6,1.34,1.52,1.98),cameraBeat=pulse(h,1.45,1.99,2.18,3.48)
swing.set(ready,drive,finish)
let pose=hit||mode==='bat'||intro&&u>3.7
batMix=newLook?(pose?Math.max(batMix,ease((intro?u-3.7:u)/.95)):Math.max(0,batMix-dt*3.6)):0
let wave=greet?pulse(u,.25,1.08,2.36,3.35):0,arm=pulse(a,0,.74,1.84,2.56),catching=pulse(a,.82,1.1,1.37,1.83),push=pulse(a,1.47,1.82,1.87,2.38),lean=near?pulse(u,.05,1.12,2.24,3.43):0
if(pass&&newLook)arm*=ease((u-.29)/.25);if(newLook&&greet)wave*=ease((u-.27)/.22);let b=sin(t*2.36),s=sin(t*1.64),flourish=sin(u*9)*wave
let k=window.freeze!=null?1:1-Math.exp(-dt*(intro&&!touch?1.42:4.3))
yaw+=(goal-yaw)*k;dist+=(zoom-dist)*k;target+=(height-target)*k
if(intro&&!touch&&newLook){zoom=1.49+.59*ease((u-3.08)/1.47);height=1.316-.152*ease((u-3.08)/1.47);goal=-.09-.18*ease((u-3.08)/1.47)}
let d=(dist+.08*cameraBeat)*(cam.aspect<.75?(hit?1.74:pass||mode==="bat"?1.58:intro&&newLook?1.1+.48*ease((u-3.06)/1.47):1.1):1),phi=yaw+.43*cameraBeat+.12*finish+.016*sin(t*.88),tilt=-.065+.025*sin(t*.72)
cam.position.set(sin(phi)*d,target+tilt*d,cos(phi)*d);cam.lookAt((cam.aspect<.75?.214:.145)*cameraBeat,target+.005*b+.079*cameraBeat,.03)
cam.rotateZ(-.077*cameraBeat+.024*finish);cam.updateMatrixWorld()
let look=clamp(Math.atan2(sin(phi),cos(phi)),-.68,.68),follow=1-ease((abs(Math.atan2(sin(phi),cos(phi)))-1.5)/.88)
let turn=window.angle==null?look*follow:0,shift=sin(t*1.35)
rot('Hips',0,4*s-8*arm,1.15*shift)
rot('Spine02',1.6*b+4*lean,turn*14-4*s,1.6*s)
rot('Spine01',-1.4*b,5*catching,-1.1*s)
rot('Spine',1.15*b-1.5*wave,turn*10+7*batMix-6*wave-16*ready+21*drive+17*finish+10*push,2.8*wave-2*lean)
rot('neck',-2+lean*2,turn*5,1.3*s)
rot('Head',3.5+5*batMix+11*track+b*1.6-14*finish-my*3+arm*17+4*sin(u*6)*wave,turn*26+20*track-6*batMix+13*ready-18*drive+mx*5+5*wave-15*arm,-7*wave+7*lean-2*s)
rot('LeftArm',-4+s,-4,-20-b*2);rot('LeftForeArm',-12,0,-7)
if(batMix>0){
rot('RightArm',-4-16*batMix-41*drive-14*finish,7*batMix+32*finish,18-42*batMix+29*drive)
rot('RightForeArm',-10-124*batMix+107*drive,10*batMix,3+37*batMix+13*drive)
rot('RightHand',-2*batMix,64*batMix,-29*batMix)
rot('LeftArm',-4+9*batMix,-4,-20+28*batMix-9*drive)
rot('LeftForeArm',-12-26*batMix,0,-7-62*batMix+40*drive)
rot('LeftHand',0,-57*batMix,13*batMix)
}else{
rot('RightArm',-4-15*wave-35*arm-16*push,2+8*arm,18-38*wave-7*arm)
rot('RightForeArm',-10-118*wave-49*arm-21*catching+20*push,10*wave,3+14*wave+5*flourish+9*arm)
rot('RightHand',-12*arm,76*wave-28*arm,12*flourish)
}let blink=Math.max(pulse(t%3.69,2.3,2.391,2.421,2.556),pulse(t%8.9,4.86,4.94,4.96,5.08),pulse(u,.42,.52,.55,.69))
face.value.set(blink,clamp(turn*.72+mx*.52-.55*arm+.82*track,-1,1),my*.48-.87*arm-.78*drive+.93*finish,.38+.2*s+.42*wave+.58*lean)
actor.updateMatrixWorld(true);detail(t,blink);poseBat(t)
let hand=bones.RightHand.localToWorld(V(0,0,0)),dir=hand.clone().sub(bones.RightForeArm.getWorldPosition(V())).normalize()
hand.addScaledVector(dir,.067);hand.y+=.044;hand.z+=.062;hand.x+=.031
let home=V(.165*cam.aspect,-.086,-.79).applyMatrix4(cam.matrixWorld)
if(cam.aspect<1)home=V(.052,-.103,-.78).applyMatrix4(cam.matrixWorld)
ball.visible=!near&&(!newLook||pass);let f=clamp(a/.87)*clamp((2.49-a)/.69)
ball.scale.setScalar(cam.aspect<.75?.58+.42*f:1);ball.position.copy(home).lerp(hand,f);ball.position.y+=.23*4*f*(1-f)+.009*b*(1-f);ball.rotation.set(.31+t*.24+f*9,t*.57,.8+f*3)
hitFX(h,contact,home)
if(a>=.87&&prev<.87)tone(177,.16);if(a>1.81&&prev<=1.81)tone(375,.18);if(a>=2.49&&prev<2.49)tone(204,.18);prev=a
let line=hit?(u<1.55?'最后一球，看好了。':u<2.33?'就是现在！':u<3.49?'飞出去啦！':'这支全垒打，送给你。'):newLook&&pose?'这次，换我来打。':pass?(u<.87?'往这儿扔！':u<1.8?'接到了！':u<2.52?'轮到你啦！':'第 '+count+' 球，配合得不错嘛。'):near?'再靠近一点，帮我看看帽子歪没歪？':mode==='wave'?'嘿！我在这儿。':mode==='view'?'三十三号，准备上场！':u<3.3?'你来啦！今天陪我练球吗？':'把球传给我，试试你的准头。'
if($('line').textContent!==line)$('line').textContent=line
dust.rotation.y=t*.054;dust.position.y=.17*b
blur.value=.003+.009*clamp(2.2-dist);r.setRenderTarget(rt);r.render(bg,cam);r.setRenderTarget(null);r.render(scene,cam)
window.ready=true;window.drawE=loop;if(window.freeze==null)requestAnimationFrame(loop)}
let newLook=true,headParts,character,stock,enhanced,animateEyes=[],tails=[],bat,batMix=0,env0,env1,lights=[],winkT=-50,photo=false
const swing=V();let grip={value:0},gripPos={value:V()},gripAxis={value:V()},wrist={value:V()}
const rich={value:1},wind={value:0}
function addCharacter(o){
 character=o;stock=o.material;enhanced=stock.clone()
 enhanced.onBeforeCompile=s=>{
 Object.assign(s.uniforms,{grip,gripPos,gripAxis,wrist});s.uniforms.face=face;s.uniforms.wind=wind
 s.vertexShader='uniform vec4 face;uniform float wind,grip;uniform vec3 gripPos,gripAxis,wrist; varying vec3 point;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
 point=position;
 vec2 lip=(position.xy-vec2(-.0005,1.458))/.026;
 if(position.z>.074){
 transformed.y+=face.w*.004*exp(-5.*pow(abs(abs(lip.x)-.86),2.)-6.*lip.y*lip.y);
 transformed.x+=face.w*.002*lip.x*exp(-dot(lip,lip));
 float cheek=exp(-pow(abs((abs(position.x)-.039)/.022),2.)-pow(abs((position.y-1.492)/.015),2.));
 transformed.z+=.002*face.w*cheek;}
 float hair=(1.-smoothstep(-.093,-.048,position.z))*(1.-smoothstep(-.1,-.03,position.x))*smoothstep(1.29,1.35,position.y)*(1.-smoothstep(1.38,1.62,position.y));
 transformed.x+=hair*.011*sin(wind*2.7+position.y*15.);
 `)
 s.vertexShader=s.vertexShader.replace('#include <skinning_vertex>',`#include <skinning_vertex>
 if(grip>.001&&position.x<-.335&&position.y<1.02){
 vec3 rel=position-vec3(-.381,.971,.057);
 float lengthwise=dot(rel,vec3(-.481,-.858,.179));
 float along=dot(rel,vec3(-.261,-.055,-.964));
 float deep=dot(rel,vec3(.837,-.51,-.198));
 vec3 up=normalize(cross(vec3(0,0,1),gripAxis));
 vec3 towards=cross(gripAxis,up);
 float thumb=1.-smoothstep(-.059,-.043,along);
 float a=(lengthwise-.055)*34.;
 float radius=clamp(.028-deep*.54,.016,.04);
 vec3 to=gripPos+gripAxis*(along+.007)+radius*(-cos(a)*towards+sin(a)*up);
 to=mix(to,gripPos-gripAxis*.034+(.026+deep*.22)*(-up*cos(a*.72)+towards*sin(a*.72)),thumb);
 transformed=mix(transformed,(inverse(modelMatrix)*vec4(to,1.)).xyz,grip*smoothstep(.002,.061,lengthwise));
 }
 `)
 s.fragmentShader='varying vec3 point;uniform vec4 face;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 vec3 p=point*1000.;
 vec2 q=vec2((abs(p.x)-32.)/16.,(p.y-1515.-(abs(p.x)-32.)*.164)/8.);
 if(p.z>57.&&p.y>1420.){
 float orbit=1.-smoothstep(.88,1.57,length(q*vec2(.94,1.)));
 vec3 lid=mix(vec3(.56,.169,.11),vec3(.96,.52,.38),smoothstep(-.3,1.45,-q.y));
 diffuseColor.rgb=mix(diffuseColor.rgb,lid,orbit);
 float blush=exp(-length(vec2((abs(p.x)-43.)/15.,(p.y-1496.)/7.))*1.3);
 diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.,.18,.15),blush*.34);
 float lip=1.-smoothstep(.65,1.,length(vec2((p.x+.5)/24.,(p.y-1459.)/11.)));
 diffuseColor.rgb*=1.-lip*vec3(.02,.28,.17)*(1.-smoothstep(.47,.74,diffuseColor.g));
 }
 `).replace('#include <opaque_fragment>',`
 vec3 key=normalize(vec3(-.62,.54,.57));
 float sunlight=dot(normal,key),facing=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
 float edge=pow(1.-facing,2.35);
 vec3 paint=diffuseColor.rgb;
 float isSkin=smoothstep(.04,.19,paint.r-paint.g)*smoothstep(.22,.5,paint.r);
 vec3 lightMix=mix(vec3(.49,.43,.62),vec3(1.19,1.04,.96),smoothstep(-.39,.42,sunlight));
 vec3 h=normalize(key+normalize(vViewPosition));
 float gloss=pow(max(0.,dot(normal,h)),37.);
 vec3 warm=mix(vec3(.16,.51,1.25),vec3(1.9,.92,.29),smoothstep(-.3,.55,-normal.x));
 vec3 finalPaint=paint*lightMix+edge*warm*(.19+.65*smoothstep(-.35,.4,normal.y))+.055*gloss*isSkin;
 outgoingLight=mix(finalPaint,outgoingLight,.13);
 #include <opaque_fragment>`)
 }
 o.material=enhanced
 headParts=new T.Group();headParts.matrixAutoUpdate=false;headParts.matrix.copy(bones.Head.matrixWorld).invert();bones.Head.add(headParts)
 // Rasterise the actual orbital surface in bind space at 0.25 mm.
 const W=480,H=144,depth=new Float32Array(W*H),P=o.geometry.attributes.position,I=o.geometry.index.array
 for(let j=0;j<I.length;j+=3){
 let a=I[j],b=I[j+1],c=I[j+2];if(P.getZ(a)<.048||Math.abs(P.getY(a)-1.515)>.024||Math.abs(P.getX(a))>.065)continue
 let ax=P.getX(a)*4000+240,ay=(P.getY(a)-1.515)*4000+72,bx=P.getX(b)*4000+240,by=(P.getY(b)-1.515)*4000+72,cx=P.getX(c)*4000+240,cy=(P.getY(c)-1.515)*4000+72
 let den=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(abs(den)<1e-7)continue
 for(let y=Math.max(0,Math.floor(Math.min(ay,by,cy)));y<=Math.min(H-1,Math.max(ay,by,cy));y++)for(let x=Math.max(0,Math.floor(Math.min(ax,bx,cx)));x<=Math.min(W-1,Math.max(ax,bx,cx));x++){
 let u=((by-cy)*(x-cx)+(cx-bx)*(y-cy))/den,v=((cy-ay)*(x-cx)+(ax-cx)*(y-cy))/den
 if(u>=0&&v>=0&&u+v<=1)depth[y*W+x]=Math.max(depth[y*W+x],P.getZ(a)*u+P.getZ(b)*v+P.getZ(c)*(1-u-v))}}
 function z(x,y){let i=x*4+240,j=(y-1515)*4+72,l=Math.floor(i),k=Math.floor(j),f=i-l,g=j-k,h=k*W+l;return ((depth[h]*(1-f)+depth[h+1]*f)*(1-g)+(depth[h+W]*(1-f)+depth[h+W+1]*f)*g)*1000}
 for(let side of [-1,1]){
 let eye=new T.ShaderMaterial({side:T.DoubleSide,uniforms:{face,side:{value:side}},vertexShader:`varying vec2 v;void main(){v=position.xy*1000.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,fragmentShader:`varying vec2 v;uniform vec4 face;uniform float side;void main(){
 vec2 p=(v-vec2(side*31.5+face.y*3.25,1515.11+face.z*1.7))/vec2(6.96,7.02);
 float r=length(p),a=atan(p.y,p.x);
 float strand=sin(59.*a+2.*sin(11.*a)+r*4.)*.06+sin(39.*a-r*6.)*.07;
 vec3 iris=mix(vec3(.012,.026,.057),vec3(.098,.54,.50),smoothstep(-.43,.81,-p.y))+vec3(.10,.105,.01)*(1.-smoothstep(.12,.29,abs(r-.55)));
 iris*=1.+strand;iris=mix(vec3(.009,.005,.021),iris,(1.-smoothstep(.77,1.,r))*smoothstep(.36,.45,r));
 vec3 color=mix(iris,vec3(.77,.65,.60),smoothstep(.98,1.05,r));
 color*=1.-.68*smoothstep(-.32,.79,p.y);color*=1.-.22*smoothstep(.74,1.1,abs(abs(v.x)-32.)/15.);
 color+=vec3(1.7)*(1.-smoothstep(.115,.184,length(p-vec2(-.27,.32))))+vec3(.93)*(1.-smoothstep(.052,.101,length(p-vec2(.39,-.43))))+vec3(.25,.32,.4)*(1.-smoothstep(.03,.19,abs(r-.72)))*smoothstep(.28,.67,-p.y);
 gl_FragColor=vec4(color,1.);
 #include <colorspace_fragment>
 }`})
 let strips=[]
 function strip(n,m,material,fn){
 let g=new T.PlaneGeometry(1,1,n,m),attr=g.attributes.position
 let a=mesh(g,material,0,0,0,headParts);a.frustumCulled=false
 strips.push(b=>{for(let i=0;i<=n;i++)for(let j=0;j<=m;j++){
 let [x,y,h]=fn(i/n,j/m,b);x*=side;attr.setXYZ(j*(n+1)+i,x*.001,y*.001,(z(x,y)+h)*.001)}
 attr.needsUpdate=true});return a}
 function line(t,b){let k=t*2-1,w=Math.max(0,1-k*k),lo=1514+2.75*k-4.35*w,hi=1514+2.75*k+6.26*w
 return [32.55+15.4*k,lo,hi*(1-b)+(lo+.05)*b,w]}
 let black=basic(0x28121f);black.side=T.DoubleSide
 let white=strip(48,13,eye,(t,u,b)=>{let [x,l,h,w]=line(t,b);return [x,l+(h-l)*u,.4+.87*w*sin(pi*u)*(1-b)]})
 strip(48,2,black,(t,u,b)=>{let [x,l,h,w]=line(t,b);return [x,h+(u-.18)*(.38+2.12*t+.65*w),.75]})
 strip(40,1,black,(t,u,b)=>{let [x,l,h,w]=line(t,b);return [x,l-u*(.21+.55*t),.57]})
 for(let i=0;i<11;i++)strip(7,1,black,(t,u,b)=>{let [x,l,h]=line(.59+i*.041,b);return [x+t*(1.2+i*.37)+u*(1-t)*1.24,h+1.1+t*(2.86-i*.12)+1.1*t*t,.94+t*1.45]})
 animateEyes.push(b=>{white.visible=b<.985;strips.forEach(f=>f(b))})}
 addLocks();addBat()
}

function addLocks(){
 const paths=[
 [[-.036,1.605,.078],[-.061,1.565,.065],[-.071,1.507,.041],[-.059,1.46,.065],[-.076,1.412,.089]],
 [[.054,1.594,.062],[.072,1.554,.039],[.073,1.506,.033],[.063,1.468,.049],[.075,1.441,.051]],
 [[-.033,1.665,-.063],[-.093,1.61,-.083],[-.103,1.51,-.061],[-.156,1.406,-.087],[-.158,1.315,-.12]],
 [[-.044,1.665,-.067],[-.107,1.57,-.102],[-.124,1.474,-.11],[-.18,1.385,-.095],[-.159,1.327,-.11]],
 [[-.01,1.66,-.069],[-.105,1.623,-.122],[-.158,1.529,-.152],[-.142,1.452,-.161],[-.179,1.388,-.14]]]
 for(let [i,path] of paths.entries())for(let j=0;j<7;j++){
 let curve=new T.CatmullRomCurve3(path.map(([x,y,z],k)=>V(x*(i>=2?.77:.965)+(j-3)*.00135*sin(k*1.1+.4),y+.0015*j,z+.0008*j+(i>1?.022:0))))
 let g=new T.PlaneGeometry(1,1,4,40),p=g.attributes.position
 for(let k=0;k<=40;k++){let f=k/40,v=curve.getPoint(f),t=curve.getTangent(f),n=V(-t.y,t.x,0).normalize(),w=(j===0?(i<2?.0027:.004):.00025+rand()*.00036)*(.03+Math.pow(sin(pi*f),.69))
 for(let l=0;l<=4;l++){let h=l/2-1;p.setXYZ(k*5+l,v.x+h*w*n.x,v.y+h*w*n.y,v.z+w*(1-h*h)*.52)}}
 g.computeVertexNormals();let m=new T.MeshStandardMaterial({emissive:j===0?0x997047:0x76502c,color:[0xffd497,0xffdd97,0xb97846,0xf2bb70,0xf7da9e,0x945333,0xffedbe][j],side:T.DoubleSide,roughness:.32})
 let lock=mesh(g,m,0,0,0,headParts);lock.frustumCulled=false;tails.push([p,p.array.slice(),i,j])}
 for(let side of [-1,1]){
 let hoop=mesh(new T.TorusGeometry(.010,.00145,10,36),new T.MeshStandardMaterial({color:0xffbb4e,emissive:0x996115,roughness:.18,metalness:.32}),side*.068,1.468,.023,headParts);hoop.rotation.y=side*.58
 }
}
function addBat(){
 bat=new T.Group();scene.add(bat)
 const wood=texture(512,1024,c=>{
 let g=c.createLinearGradient(0,0,0,1024);g.addColorStop(0,'#be6329');g.addColorStop(1,'#ffce87');c.fillStyle=g;c.fillRect(0,0,512,1024)
 for(let i=0;i<214;i++){let x=rand()*512;c.strokeStyle=i%2?'#fff9c141':'#5a272018';c.beginPath();c.moveTo(x,0);c.bezierCurveTo(x+10,380,x-16,700,x+4,1024);c.stroke()}
 c.fillStyle='#132443';c.fillRect(0,650,512,341);c.fillRect(0,89,512,13);c.fillRect(0,113,512,5)
 c.fillStyle='#ffcb74';for(let y=652;y<990;y+=22)c.fillRect(0,y,512,2)
 c.font='italic 900 66px Arial';c.fillStyle='#192949';for(let k=0;k<3;k++)c.fillText('33',k*169+32,231)})
 let v=[[0,-.152],[.019,-.152],[.023,-.148],[.023,-.138],[.014,-.132],[.014,.11],[.016,.17],[.03,.376],[.036,.51],[.036,.616],[.033,.628],[.026,.632],[0,.633]].map(([x,y])=>new T.Vector2(x,y))
 let g=new T.LatheGeometry(v,64);for(let j=0;j<g.attributes.uv.count;j++)g.attributes.uv.setY(j,(g.attributes.position.getY(j)+.152)/.785)
 mesh(g,new T.MeshStandardMaterial({map:wood,roughness:.29}),0,0,0,bat)
}
function poseBat(t){
 grip.value=batMix;bat.visible=batMix>.015
 if(!bat.visible)return
 let h=bones.RightHand.getWorldPosition(V()),el=bones.RightForeArm.getWorldPosition(V())
 bat.position.copy(h).addScaledVector(h.clone().sub(el).normalize(),.055);bat.position.z+=.012;bat.position.y-=.035
 let a=V(.06,1.491+.008*sin(t*1.7),-.171).sub(bat.position).normalize()
 a.lerp(V(-.24,.96,-.2).normalize(),swing.x).lerp(V(.98,-.055,.12).normalize(),swing.y).lerp(V(.82,.49,-.18).normalize(),swing.z).normalize()
 gripPos.value.copy(bat.position);gripAxis.value.copy(a);wrist.value.copy(h);bat.quaternion.setFromUnitVectors(V(0,1,0),a);bat.scale.setScalar(batMix)
}
function detail(t,b){
 headParts.visible=newLook;character.material=newLook?enhanced:stock
 wind.value=t
 if(!newLook)return
 animateEyes.forEach((f,i)=>f(Math.max(b,i?pulse(t-winkT,.11,.27,.62,.88):0)))
 for(let [p,o,i,j] of tails){for(let k=0;k<p.count;k++){
 let f=Math.floor(k/5)/40,m=f*f*(i<2?.004:.014)
 p.setX(k,o[k*3]+m*(.64*sin(t*2.13-f*4+i)+.36*cos(t*3.8-f+j*.15)))
 p.setZ(k,o[k*3+2]+.45*m*sin(t*2.49-f*3+i))}
 p.needsUpdate=true}
}
function evening(){
 let sky0=sky.material,fog=bg.fog,night=new T.FogExp2(0x725371,.013)
 let sky1=sky0.clone();sky1.fragmentShader=sky0.fragmentShader.replace('vec3(1.,.87,.69)','vec3(.92,.28,.115)').replace('vec3(.055,.46,.89)','vec3(.037,.059,.229)').replace('-.08,.24','-.02,.345').replace('-.55,.32','-.37,.134').replace('*.61','*.83')
 let bulbs=new T.Group();bg.add(bulbs)
 const boardLights=[]
 for(let i=0;i<14;i++){let a=(i+.54)*2*pi/14,x=sin(a)*24,z=-cos(a)*24
 let mast=new T.Group();bulbs.add(mast);mast.position.set(x,0,z);mast.rotation.y=-a
 mesh(new T.BoxGeometry(.115,6.1,.15),basic(0x24304a),0,3,z*0,mast)
 mesh(new T.BoxGeometry(3.18,1.36,.2),basic(0x21314b),0,6.41,0,mast)
 for(let j=-3;j<=3;j++)for(let k=-1;k<=1;k++){let pt=V(j*.427,6.41+k*.405,.139).applyAxisAngle(V(0,1,0),-a).add(mast.position);boardLights.push(...pt.toArray())}
 let lamp=new T.Sprite(new T.SpriteMaterial({map:glow,transparent:true,opacity:.73,depthWrite:false,blending:T.AdditiveBlending,color:i%2?0xffd48e:0xabe6ff}));mast.add(lamp);lamp.position.set(0,6.4,.34);lamp.scale.set(8,5,1)
 }
 let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(boardLights,3));bulbs.add(new T.Points(g,new T.PointsMaterial({size:.44,color:0xfffaf2})))
 let garland=new T.BufferGeometry();garland.setAttribute('position',new T.Float32BufferAttribute(Array.from({length:3600},(_,k)=>{let a=Math.floor(k/3)*pi/600;return [24.63*sin(a),1.13,-24.63*cos(a)][k%3]}),3));bulbs.add(new T.Points(garland,new T.PointsMaterial({color:0xffbf61,size:.153})))
 let hemi=bg.children.find(x=>x.isHemisphereLight)
 env0=()=>{bg.fog=fog;sky.material=sky0;bulbs.visible=false;hemi.intensity=1.86;sun.intensity=2.1}
 env1=()=>{bg.fog=night;sky.material=sky1;bulbs.visible=true;hemi.intensity=.61;sun.intensity=.66}
 env1()
}

let spray=[],mark=V(),oldH=-1
for(let i=0;i<45;i++){
 let m=new T.MeshBasicMaterial({color:[0xffc570,0xfff9bd,0xff8f33][i%3],transparent:true,depthWrite:false,blending:T.AdditiveBlending})
 let ray=mesh(box,m,0,0,0,scene);ray.visible=false
 let a=i*2.4,e=rand()*.6+.36
 spray.push({ray,v:V(cos(a)*e,sin(a)*e,rand()*.55-.18),l:rand()*.145+.05})}
let flash=new T.Sprite(new T.SpriteMaterial({map:glow,color:0xffe8a5,blending:T.AdditiveBlending,transparent:true,depthWrite:false}));scene.add(flash)
function hitFX(h,c,home){
 let elapsed=h-c,contact=bat.position.clone().addScaledVector(gripAxis.value,.482);contact.z+=.068
 if(h>=0){
 if(elapsed<0||oldH<c||oldH>h)mark.copy(contact)
 if(elapsed>=0&&oldH<c){tone(1100,.11);tone(180,.29);setTimeout(()=>tone(560,.3),220)}
 ball.visible=h>.86&&elapsed<.72;ball.scale.setScalar(1)
 let f=clamp((h-.86)/1.12)
 if(elapsed<0){let dest=V(.415,1.251,.47).lerp(mark,ease((h-1.77)/.21));ball.position.copy(home).lerp(dest,f);ball.position.y+=.27*sin(pi*f)}
 else{let r=elapsed*.46+Math.max(0,elapsed-.165)*1.72;ball.position.copy(mark).addScaledVector(V(.51,1.32,1.28),r);ball.position.y-=r*r*.22}
 ball.rotation.x=h*8}
 oldH=h
 let e=clamp(elapsed/.57),on=elapsed>=0&&e<1
 flash.visible=on;flash.position.copy(mark);flash.scale.setScalar(.38+.65*e);flash.material.opacity=.92*(1-e)**3
 for(let {ray,v,l} of spray){ray.visible=on;if(!on)continue
 ray.position.copy(mark).addScaledVector(v,.085+.73*(1-(1-e)**2));ray.position.y-=.19*e*e
 ray.quaternion.setFromUnitVectors(V(0,1,0),v.clone().normalize());ray.scale.set(.006*(1-e),l*(1-e),.004);ray.material.opacity=(1-e)**1.2}
 $('fx').style.opacity=pulse(h,2.26,2.48,3.39,3.79)
}

let raw=Uint8Array.fromBase64?Uint8Array.fromBase64(window.asset):Uint8Array.from(atob(window.asset),c=>c.charCodeAt(0))
new GLTFLoader().parse(raw.buffer,'',setup,err=>{$('line').textContent=String(err);console.error(err)})

