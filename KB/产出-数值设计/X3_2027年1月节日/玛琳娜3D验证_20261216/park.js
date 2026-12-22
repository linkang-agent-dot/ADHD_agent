import * as T from 'three'
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js'
import {mergeGeometries} from 'three/examples/jsm/utils/BufferGeometryUtils.js'
const $=id=>document.getElementById(id),cv=document.querySelector('canvas'),r=new T.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true}),scene=new T.Scene(),bg=new T.Scene(),cam=new T.PerspectiveCamera(32,1,.02,150),V=(...a)=>new T.Vector3(...a),pi=Math.PI,{sin,cos,abs}=Math
const rt=new T.WebGLRenderTarget(800,500,{samples:2});const blur={value:.006},back=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({uniforms:{tex:{value:rt.texture},radius:blur},vertexShader:'varying vec2 p;void main(){p=uv;gl_Position=vec4(position.xy,.99999,1.);}',fragmentShader:`uniform sampler2D tex;uniform float radius;varying vec2 p;void main(){
vec3 c=vec3(0.);
for(int i=0;i<32;i++){float a=2.4*float(i);c+=texture2D(tex,p+vec2(cos(a),sin(a))*radius*sqrt(float(i)/32.)).rgb;}
float sun=pow(max(0.,1.-length((p-vec2(.04,1.02))*vec2(1.1,1.))),4.);
gl_FragColor=vec4(c/32.+vec3(.87,.55,.21)*sun,1.);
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
});start=performance.now();requestAnimationFrame(loop)}
function rot(n,x,y,z){let q=world[n],delta=new T.Quaternion().setFromEuler(new T.Euler(x*pi/180,y*pi/180,z*pi/180));bones[n].quaternion.copy(q).invert().multiply(delta).multiply(q).multiply(base[n])}
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=v=>clamp(v)**2*(3-2*clamp(v)),pulse=(t,a,b,c,d)=>ease((t-a)/(b-a))*ease((d-t)/(d-c))
let start,last=0,mode='intro',since=0,dist=3.65,target=1.03,yaw=-.62,goal=-.09,zoom=1.49,height=1.316,mx=0,my=0,down,drag,touch=0,count=0
let ac,gain
$('audio').onclick=()=>{if(!ac){ac=new AudioContext();gain=ac.createGain();gain.connect(ac.destination);gain.gain.value=0
let buf=ac.createBuffer(1,ac.sampleRate*4,ac.sampleRate),a=buf.getChannelData(0),v=0;for(let i=0;i<a.length;i++){v=.985*v+.015*(Math.random()-.5);a[i]=v*(.5-.3*cos(i/a.length*pi*4))}let src=ac.createBufferSource();src.buffer=buf;src.loop=true;src.connect(gain);src.start()}
ac.resume();gain.gain.value=gain.gain.value?0:.55;$('audio').textContent=gain.gain.value?'声音 · 开':'声音 · 关';tone(870,.13)}
function tone(f,d){if(!gain)return;let o=ac.createOscillator(),v=ac.createGain(),t=ac.currentTime;o.frequency.setValueAtTime(f,t);o.frequency.exponentialRampToValueAtTime(f*.41,t+d);v.gain.setValueAtTime(.16,t);v.gain.exponentialRampToValueAtTime(.0001,t+d);o.connect(v);v.connect(gain);o.start();o.stop(t+d)}
function play(m){mode=m;since=performance.now();goal=m==='view'?.18:m==='near'?.115:-.075;zoom=m==='view'?4.18:m==='near'?.88:m==='toss'?2.16:1.53;height=m==='view'?.82:m==='near'?1.465:m==='toss'?1.17:1.315;touch=0
if(m==='intro'){yaw=-.62;dist=3.65;target=1.03}
if(m==='toss'){count++;tone(310,.18)}}
for(let m of ['view','near','toss'])$(m).onclick=()=>play(m)
$('reset').onclick=()=>play('intro')
$('shot').onclick=()=>{let a=document.createElement('a');a.download='Marina-33.png';a.href=cv.toDataURL();a.click();tone(950,.09)}
cv.onpointerdown=e=>{down=[e.clientX,e.clientY,goal];drag=false;cv.setPointerCapture(e.pointerId)}
cv.onpointermove=e=>{mx=e.clientX/innerWidth*2-1;my=1-e.clientY/innerHeight*2;if(!down)return;let dx=e.clientX-down[0];if(abs(dx)>5)drag=true;if(drag){goal=down[2]-dx*5/innerWidth;touch=1}}
cv.onpointercancel=()=>down=null
cv.onpointerup=e=>{down=null;if(drag)return;let p=ball.position.clone().project(cam);play(Math.hypot((p.x+1)*innerWidth/2-e.clientX,(1-p.y)*innerHeight/2-e.clientY)<Math.max(44,innerHeight*.06)?'toss':'wave')}
cv.onwheel=e=>{zoom=clamp(zoom+e.deltaY*.001,.76,4.6);height=clamp(1.68-zoom*.218,.88,1.49);touch=1}

let prev=-1
function loop(now){
let t=(now-start)/1000,u=(now-(since||start))/1000,dt=clamp((now-last)/1000,0,.12);last=now
if(window.freeze!=null){u=window.freeze;t=u;dt=1};let intro=mode==='intro',greet=intro||mode==='wave',pass=mode==='toss',near=mode==='near',a=pass?u:-1
let wave=greet?pulse(u,.25,1.08,2.36,3.35):0,arm=pulse(a,0,.74,1.84,2.56),catching=pulse(a,.82,1.1,1.37,1.83),push=pulse(a,1.47,1.82,1.87,2.38),lean=near?pulse(u,.05,1.12,2.24,3.43):0
let b=sin(t*2.36),s=sin(t*1.64),flourish=sin(u*9)*wave
let k=1-Math.exp(-dt*(intro&&!touch?1.42:4.3))
yaw+=(goal-yaw)*k;dist+=(zoom-dist)*k;target+=(height-target)*k
let d=dist*(cam.aspect<.75?(pass?1.55:1.1):1),phi=yaw+.016*sin(t*.88),tilt=-.065+.025*sin(t*.72)
cam.position.set(sin(phi)*d,target+tilt*d,cos(phi)*d);cam.lookAt(0,target+.005*b,.03)
cam.updateMatrixWorld()
let look=clamp(Math.atan2(sin(phi),cos(phi)),-.68,.68),follow=1-ease((abs(Math.atan2(sin(phi),cos(phi)))-1.5)/.88)
let turn=look*follow,shift=sin(t*1.35)
rot('Hips',0,4*s-8*arm,1.15*shift)
rot('Spine02',1.6*b+4*lean,turn*14-4*s,1.6*s)
rot('Spine01',-1.4*b,5*catching,-1.1*s)
rot('Spine',1.15*b-1.5*wave,turn*10-6*wave+10*push,2.8*wave-2*lean)
rot('neck',-2+lean*2,turn*5,1.3*s)
rot('Head',3.5+b*1.6-my*3+arm*17+4*sin(u*6)*wave,turn*26+mx*5+5*wave-15*arm,-7*wave+7*lean-2*s)
rot('LeftArm',-4+s,-4,-20-b*2);rot('LeftForeArm',-12,0,-7)
rot('RightArm',-4-15*wave-35*arm-16*push,2+8*arm,18-38*wave-7*arm)
rot('RightForeArm',-10-118*wave-49*arm-21*catching+20*push,10*wave,3+14*wave+5*flourish+9*arm)
rot('RightHand',-12*arm,76*wave-28*arm,12*flourish)
let blink=Math.max(pulse(t%3.69,2.3,2.391,2.421,2.556),pulse(t%8.9,4.86,4.94,4.96,5.08),pulse(u,.42,.52,.55,.69))
face.value.set(blink,clamp(turn*.72+mx*.52-.55*arm,-1,1),my*.48-.87*arm,.38+.2*s+.42*wave+.58*lean)
actor.updateMatrixWorld(true)
let hand=bones.RightHand.localToWorld(V(0,0,0)),dir=hand.clone().sub(bones.RightForeArm.getWorldPosition(V())).normalize()
hand.addScaledVector(dir,.067);hand.y+=.044;hand.z+=.062;hand.x+=.031
let home=V(.165*cam.aspect,-.086,-.79).applyMatrix4(cam.matrixWorld)
if(cam.aspect<1)home=V(.052,-.103,-.78).applyMatrix4(cam.matrixWorld)
ball.visible=!near;let f=clamp(a/.87)*clamp((2.49-a)/.69)
ball.scale.setScalar(cam.aspect<.75?.58+.42*f:1);ball.position.copy(home).lerp(hand,f);ball.position.y+=.23*4*f*(1-f)+.009*b*(1-f);ball.rotation.set(.31+t*.24+f*9,t*.57,.8+f*3)
if(a>=.87&&prev<.87)tone(177,.16);if(a>1.81&&prev<=1.81)tone(375,.18);if(a>=2.49&&prev<2.49)tone(204,.18);prev=a
let line=pass?(u<.87?'往这儿扔！':u<1.8?'接到了！':u<2.52?'轮到你啦！':'第 '+count+' 球，配合得不错嘛。'):near?'嘘，听见看台的欢呼声了吗？':mode==='wave'?'嘿！我在这儿。':mode==='view'?'三十三号，准备上场！':u<3.3?'你来啦！今天陪我练球吗？':'把球传给我，试试你的准头。'
if($('line').textContent!==line)$('line').textContent=line
dust.rotation.y=t*.054;dust.position.y=.17*b
blur.value=.003+.009*clamp(2.2-dist);r.setRenderTarget(rt);r.render(bg,cam);r.setRenderTarget(null);r.render(scene,cam)
window.ready=true;requestAnimationFrame(loop)}
let raw=Uint8Array.fromBase64?Uint8Array.fromBase64(window.asset):Uint8Array.from(atob(window.asset),c=>c.charCodeAt(0))
new GLTFLoader().parse(raw.buffer,'',setup,err=>{$('line').textContent=String(err);console.error(err)})

