let newLook=true,headParts,character,stock,enhanced,animateEyes=[],tails=[],bat,batMix=0,env0,env1,lights=[],winkT=-50,photo=false
let grip={value:0},gripPos={value:V()},gripAxis={value:V()},wrist={value:V()}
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
 let a=V(.06,1.483+.008*sin(t*1.7),-.171).sub(bat.position).normalize()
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
