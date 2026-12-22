// Run from project root: node work/art.js. 8-bit noninterlaced RGB(A).
const fs=require("node:fs"),zlib=require("node:zlib")
const refNames=
[
  "Furniture_Door_Skin06.png",
  "Furniture_Door_Skin15.png",
  "Furniture_Door_Skin_10.png",
  "Furniture_Floor_14.png",
  "Furniture_wallpaper_Base_14.png",
  "Furniture_Wall_Column_Skin06.png",
  "Furniture_Wall_Column_Skin10.png",
  "Furniture_Wall_Column_Skin15.png",
  "icon_global_bf_invitation.png",
  "icon_jiaju_bf26_1.png",
  "icon_jiaju_bf26_2.png",
  "icon_jiaju_bf26_3.png",
  "icon_jiaju_Christmas01.png",
  "icon_jiaju_Christmas02.png",
  "icon_jiaju_Christmas03.png",
  "img_Activity_bf_visit_bg.png",
  "img_Activity_bf_visit_pack.png",
  "img_ui_visit_bg02.png"
]
function rd(index){
 let b=fs.readFileSync('ref/'+refNames[index]),width=b.readUInt32BE(16),height=b.readUInt32BE(20),ch=b[25]===2?3:4,idat=[]
 if(b[24]!==8||b[28]!==0||![2,6].includes(b[25]))throw Error('Unexpected PNG format')
 for(let i=8;i<b.length;){let n=b.readUInt32BE(i);if(b.toString('ascii',i+4,i+8)==='IDAT')idat.push(b.subarray(i+8,i+8+n));i+=n+12}
 let data=Buffer.alloc(width*height*4,255),src=zlib.inflateSync(Buffer.concat(idat)),k=0
 for(let y=0;y<height;y++){let f=src[k++];for(let x=0;x<width;x++)for(let c=0;c<ch;c++){let j=4*(y*width+x)+c,l=x?data[j-4]:0,u=y?data[j-4*width]:0,lu=x&&y?data[j-4*width-4]:0,a=Math.abs(u-lu),b=Math.abs(l-lu),d=Math.abs(u+l-2*lu),t=a<=b&&a<=d?l:b<=d?u:lu;data[j]=src[k++]+(f===0?0:f===1?l:f===2?u:f===3?(u+l)>>1:t)}}
 return {width,height,data}
}
function word(n){let b=Buffer.alloc(4);b.writeUInt32BE(n>>>0);return b}
function chunk(id,data){let a=Buffer.concat([Buffer.from(id),data]),crc=-1;for(let v of a){crc^=v;for(let k=0;k<8;k++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}return Buffer.concat([word(data.length),a,word(~crc)])}
function save(p,file){
 let {width:w,height:h,data}=p,ch=data.some((v,k)=>k%4===3&&v<255)?4:3,pix=Buffer.alloc((w*ch+1)*h),n=0
 for(let y=0;y<h;y++){pix[n++]=1;for(let x=0;x<w;x++)for(let k=0;k<ch;k++){let j=(y*w+x)*4+k;pix[n++]=data[j]-(x?data[j-4]:0)}}
 fs.writeFileSync(file,Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),chunk('IHDR',Buffer.concat([word(w),word(h),Buffer.from([8,ch===4?6:2,0,0,0])])),chunk('IDAT',zlib.deflateSync(pix,{level:7})),chunk('IEND',Buffer.alloc(0))]))
}
// Coordinates in source pixels, no atlas resampling.
const names=['Furniture_Door_Skin16','Furniture_Wall_Column_Skin16','Furniture_Floor_15','Furniture_wallpaper_Base_15','icon_jiaju_xmas26_1','icon_jiaju_xmas26_2','icon_jiaju_xmas26_3','img_Activity_xmas26_visit_pack','img_Activity_xmas26_visit_bg','icon_global_xmas26_invitation','preview'].map(n=>'out/'+n+'.png')
const {sin,cos,exp,sqrt,abs,round,floor,min,max,hypot,PI,atan2,pow}=Math, tau=2*PI, sat=x=>min(1,max(0,x)), cl=x=>min(255,max(0,round(x))), C=s=>[0,2,4].map(i=>parseInt(s.slice(i,i+2),16)),mix=(a,b,t)=>[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t],mul=(a,t)=>[a[0]*t,a[1]*t,a[2]*t],plus=(a,b,t=1)=>[a[0]+t*b[0],a[1]+t*b[1],a[2]+t*b[2]],lut=s=>{let cs=s.split(' ').map(C);return Array.from({length:256},(_,i)=>{let k=i*(cs.length-1)/255,j=min(cs.length-2,floor(k));return mix(cs[j],cs[j+1],k-j)})}
const ice=lut('040b27 0c2351 174586 267bb5 48bcda 9beaf6 c7f7ff ecffff ffffff'), metal=lut('080e30 182d61 304689 406ca2 72acd6 a7dbf2 d2f6ff edffff ffffff'), abyss=lut('050921 0c2056 163e89 2367b7 38accd 66dce5 bbf5ff ffffff'),night=C('071438'),white=C('ffffff'),teal=C('48fdef'),lilac=C('a28aff'),blue=C('399ffb'),warm=C('ffc757'),silver=C('cdfaff')
let seed=87152;function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const ix=(p,x,y)=>4*(y*p.width+x),get=(p,x,y)=>{let k=ix(p,x,y);return [p.data[k],p.data[k+1],p.data[k+2]]}
function put(p,x,y,c,a=1){let j=ix(p,x,y);p.data[j]=cl(c[0]);p.data[j+1]=cl(c[1]);p.data[j+2]=cl(c[2]);p.data[j+3]=cl(255*a)}
function over(p,x,y,c,a=1,lock=false){if(x<0||y<0||x>=p.width||y>=p.height||a<=0)return;let j=ix(p,x,y),b=p.data[j+3]/255,o=a+b*(1-a);if(lock&&!b)return;put(p,x,y,mix(get(p,x,y),c,lock?a:a/o),lock?b:o)}
function rect(p,x,y,w,h,fn){for(let j=max(0,floor(y));j<=min(p.height-1,y+h);j++)for(let i=max(0,floor(x));i<=min(p.width-1,x+w);i++)fn(i,j)}
function all(p,fn){rect(p,0,0,p.width,p.height,fn)}
function dot(p,x,y,r,c,a=1,lock=false){rect(p,x-r-1,y-r-1,2*r+2,2*r+2,(i,j)=>over(p,i,j,c,a*sat(r+.5-hypot(i-x,j-y)),lock))}
function light(p,x,y,r,c,a=1,lock=true){rect(p,x-r,y-r,r*2,r*2,(i,j)=>{let t=max(0,1-hypot(i-x,j-y)/r)**2*a;let k=ix(p,i,j);if(!lock&&!p.data[k+3])over(p,i,j,c,t);else if(p.data[k+3])put(p,i,j,plus(get(p,i,j),c,t),p.data[k+3]/255)})}
function line(p,x,y,u,v,w,c,a=1,lock=false){let dx=u-x,dy=v-y;rect(p,min(x,u)-w-1,min(y,v)-w-1,abs(dx)+w*2+2,abs(dy)+w*2+2,(i,j)=>{let t=sat(((i-x)*dx+(j-y)*dy)/(dx*dx+dy*dy||1));over(p,i,j,c,a*sat(.5+w/2-hypot(i-x-t*dx,j-y-t*dy)),lock)})}
function path(p,pts,w,c,a=1,loop=true){pts.forEach(([x,y],i)=>{let t=pts[(i+1)%pts.length];if(loop||i<pts.length-1)line(p,x,y,...t,w,c,a)})}
function poly(p,pts,c,a=1){let xs=pts.map(t=>t[0]),ys=pts.map(t=>t[1]);rect(p,min(...xs),min(...ys),max(...xs)-min(...xs),max(...ys)-min(...ys),(x,y)=>{let inside=false;for(let i=0,j=pts.length-1;i<pts.length;j=i++){let [u,v]=pts[i],[m,n]=pts[j];if((v>y)!=(n>y)&&x<(m-u)*(y-v)/(n-v)+u)inside=!inside}if(inside)over(p,x,y,typeof c=='function'?c(x,y):c,a)})}
function glint(p,x,y,r,a=1){light(p,x,y,2.6*r,teal,.55*a);for(let i=0;i<4;i++){let v=tau*i/4+.15;for(let j=0;j<r;j++)dot(p,x+cos(v)*j,y+sin(v)*j,.35+1.2*(1-j/r)**4,white,a*(1-j/r)**.8,true)}}
function snow(p,x,y,r,ang=0,opacity=1){let w=r*.071
for(let k=0;k<3;k++){let shade=[night,blue,white][k],width=[w*2.35,w*1.7,w][k],off=[.045,.01,-.012][k]*r
 for(let i=0;i<6;i++){let a=tau*i/6+ang-PI/2,u=cos(a)*r,v=sin(a)*r,P=(s,t=0)=>[x+s*u-t*v,y+s*v+t*u+off],L=(s,t,m,n,f=1)=>line(p,...P(s,t),...P(m,n),width*f,shade,opacity*[.7,.84,1][k]);L(.08,0,.98,0);for(let b of [-1,1]){L(.55,0,.75,.177*b,.87);L(.71,0,.84,.105*b,.65);L(.19,0,.38,.22*b,.83);L(.38,.22*b,.34,0,.58)}dot(p,...P(.97),width*.75,shade,opacity)}
}
dot(p,x,y,r*.155,silver,opacity);dot(p,x,y,r*.094,teal,opacity);light(p,x,y,r*.72,teal,opacity*.37)}
function crystal(p,x,y,r){let pts=Array.from({length:6},(_,i)=>[x+r*.74*sin(tau*i/6),y-r*cos(tau*i/6)]);path(p,pts,r*.32,night);path(p,pts,r*.17,silver);for(let i=0;i<6;i++)poly(p,[pts[i],pts[(i+1)%6],[x-r*.15,y-r*.25]],[white,teal,blue,C('463ddb'),C('0677bd'),silver][i]);glint(p,x-r*.21,y-r*.53,r*.5)}
function frost(p,x,y,u,v,size,drips=true){let l=hypot(u-x,v-y),step=(u-x)/l,dy=(v-y)/l,s=rand()*40
 for(let t=0;t<l;t+=.53){let i=x+step*t,j=y+dy*t,h=size*(.58+.18*sin(t/5+s)+.15*sin(t/1.83+s)+.1*rand())*min(1,t/size,(l-t)/size)
 if(drips&&rand()<.075){let d=size*(.7+rand()*2.7);line(p,i,j,i-.3,j+d,1.3,blue,.85);line(p,i+.45,j,i,j+d,.74,silver)}
 dot(p,i,j+size*.26,h,C('418ed1'),.8);dot(p,i,j,h,silver);dot(p,i,j-h*.44,h*.65,white)}
}
function enamel(p,x,y,r){dot(p,x,y,r*1.13,night);dot(p,x,y,r*1.04,white);dot(p,x,y,r*.97,C('357499'));dot(p,x,y,r*.91,silver);dot(p,x,y,r*.84,night);light(p,x,y+r*.36,r*1.4,blue,.7);snow(p,x,y,r*.76,.05);glint(p,x-r*.7,y-r*.65,r*.37)}
function tint(c,x,y,mode=0){let [r,g,b]=c,h=(r*.53+g*.36+b*.11),gold=sat((r-b-3)/23),v=cl(h*.94),k=sin(x*.021+y*.014+sin(y*.018))+sin(y*.047-x*.0165)*.38,t=sat(.5+k*.39),a=abyss[cl(6+h*1.87+9*k)],m=metal[v];a=plus(a,[28,1,42],(1-t)**3);a=plus(a,[0,36,25],t**4);let f=mix(a,m,gold);if(mode===1)f=mix(f,c,.97);if(mode===2)f=mix(f,mix(ice[cl(v*1.04)],lilac,.17),.4);return f}
function recolor(p,fn){all(p,(x,y)=>{let a=p.data[ix(p,x,y)+3];if(a)put(p,x,y,tint(get(p,x,y),x,y,fn(x,y)),a/255)});return p}

function banner(p,pts,x,y,r,rot=0,phase=0){
 path(p,pts,3.7,night);poly(p,pts,(i,j)=>{let u=(i-x)/r,v=(j-y)/r,t=.5+.5*sin(phase+u*1.1+v*1.6);let col=mix(C('2d218e'),C('0088ad'),t);let f=.7+.23*cos(u*5)+.28*sin(v*4+u);return plus(mul(col,f),[5,48,60],max(0,1-abs(u+v*.65)))})
 path(p,pts,3.3,blue);path(p,pts,1.88,silver);path(p,pts.map(([a,b])=>[x+(a-x)*.87,y+(b-y)*.87]),.95,teal,.86)
 for(let [a,b] of pts)dot(p,a,b,1.8,white)
 snow(p,x,y,r,rot);glint(p,x+r*.81,y-r*.52,4)
}
function atlas(wall){let p=rd(wall?7:1),template=rd(wall?5:0)
 recolor(p,(x,y)=>{if(wall){let v=[112,376,638,900].map(c=>abs(y-c)).reduce((a,b)=>min(a,b));return x>50&&x<214&&v<55&&x>48+v*1.09?1:0}
 return (x>=645&&x<=787&&y>=674&&y<=961)||(x>48&&x<255&&abs(y-875)<72&&x<256-.94*abs(y-875))?1:0})
 // Preserve Skin06 relief in the narrow mouldings outside the patterned areas.
 all(p,(x,y)=>{
 let relief=wall?(x>252&&x<652||y<202&&x>652||x>811&&y>433&&y<832):
 (x>82&&x<551&&y<501||x<315&&y>=501&&y<770||x>359&&x<795&&y>503&&y<670||x>804&&x<920&&y>425&&y<710)
 if(!relief||x<2||y<2||x>1021||y>1021)return
 let c=get(template,x,y)[1],m=(get(template,x-2,y)[1]+get(template,x+2,y)[1]+get(template,x,y-2)[1]+get(template,x,y+2)[1])/4
 put(p,x,y,plus(get(p,x,y),[.51,.77,.83],c-m))
 })
 if(wall){
 banner(p,[[655,329],[704,225],[752,328]],704,299,24);banner(p,[[715,216],[804,214],[760,321]],761,249,22,.03,2);banner(p,[[925,419],[971,318],[1012,419]],972,388,23)
 let fan=[[827,844],[1000,838],[1006,853],[1002,883],[993,912],[978,938],[957,965],[934,985],[910,999],[883,1010],[856,1020],[830,1017]];banner(p,fan,895,907,42,PI/12)
 for(let r of [41,70,116,147]){let arc=Array.from({length:65},(_,i)=>[826+r*cos(i*PI/128),840+r*sin(i*PI/128)]);path(p,arc,r===147?3:1.3,silver,r===147?.89:.54,false)}
 for(let i=0;i<5;i++){let a=.15+.31*i;crystal(p,826+132*cos(a),840+132*sin(a),7)}
 snow(p,895,907,42,PI/12)
 for(let y of [112,376,638,900]){light(p,140,y,82,warm,.28);snow(p,187,y,22,PI/6);glint(p,70,y-32,9);glint(p,218,y+68,6)}
 for(let x of [300,401,609]){for(let y=62;y<1022;y+=128){let n=(y-62)/128;let k=n%2?13:20;let pts=[[x,y-55],[x-28,y],[x,y+55],[x+28,y]];path(p,pts,1.4,silver,.45);if(n%2)snow(p,x,y,k,.0,.68);else crystal(p,x,y,14);for(let d of [-1,1])dot(p,x,y+d*36,1.9,teal)}}
 for(let x of [475,520,546])for(let y=80;y<1000;y+=215)glint(p,x,y,8)
 for(let x of [842,879,917,956]){line(p,x,574,x,768,1,teal,.72);crystal(p,x,667,11)}
 }else{
 let flag=(x,y,w,h,d=1,phase=0)=>banner(p,[[x,y],[x+w,y],[x+w,y+d*h],[x+w/2,y+d*(h-21)],[x,y+d*h]],x+w/2,y+d*(h*.403),w*.327,0,phase)
 flag(562,53,79,103);banner(p,[[5,1],[82,34],[5,68]],29,34,16);banner(p,[[646,61],[702,112],[647,145]],664,108,13);banner(p,[[710,51],[790,80],[710,116]],734,82,16,.1,3)
 ;[[681,199,77,105],[768,202,78,100],[853,199,80,110],[940,201,77,105],[685,310,76,98],[770,314,77,99],[856,319,77,98],[939,317,80,106],[636,498,81,-100],[723,500,75,-101],[925,433,90,101]].forEach(([x,y,w,h],i)=>flag(x,y,w,abs(h),Math.sign(h),i*2))
 for(let k of [700,779,864,944])glint(p,k,203,7)
 snow(p,79,876,24,PI/6);light(p,150,871,98,warm,.3);glint(p,212,811,10)
 for(let y of [697,777]){snow(p,550,y,20,0,.97);glint(p,551,y,6)}
 for(let x of [145,250,410,855,970]){let ys=x==145?[95,219]:x==250?[270,432,594]:x==410?[729,864]:[798,939];for(let y of ys){let w=x==410?28:37;path(p,[[x,y-55],[x-w,y],[x,y+55],[x+w,y]],1.4,teal,.6);crystal(p,x,y,16);glint(p,x,y-55,6)}}
 for(let [x,y,r] of [[775,155,10],[856,126,12],[935,117,19],[986,55,12]])glint(p,x,y,r)
 for(let [x,y] of [[477,538],[611,601],[676,652],[760,552],[395,993],[160,790],[530,93],[442,441],[729,904]])glint(p,x,y,9)
 }
 return p
}
function writeArt(i,p){save(p,names[i])}

function ring(p,x,y,r,w,c,a=1){rect(p,x-r-w,y-r-w,2*r+2*w,2*r+2*w,(i,j)=>over(p,i,j,c,sat(.5+w/2-abs(hypot(i-x,j-y)-r))*a))}
function rose(p,x,y,r){
 light(p,x,y,r*1.55,blue,.35)
 for(let [t,w,c] of [[.76,7,night],[.76,3,silver],[.7,1.6,teal],[.52,2,silver],[.35,5,night],[.35,2,silver]])ring(p,x,y,r*t,w,c,.91)
 for(let i=0;i<64;i++){let a=tau*i/64
 let P=(v,l=0)=>[x+r*(sin(a)*v+cos(a)*l),y+r*(-cos(a)*v+sin(a)*l)]
 if(i%4)line(p,...P(.7),...P(i%2?.727:.753),2,silver,.89)
 else if(i%8){let shape=[P(.64),P(.43,.04),P(.23),P(.43,-.04)];poly(p,shape,teal,.72);path(p,shape,1.6,white,.9)}
 else{let t=i%16?.81:1,shape=[P(t),P(.26,.092),P(.12),P(.26,-.092)]
 path(p,shape,9,night);poly(p,shape,metal[160]);poly(p,[P(t),P(.26,-.092),P(.12)],silver);poly(p,[P(.25,.05),P(t*.88),P(.21)],ice[92]);path(p,shape,2.5,white);glint(p,...P(t),12);dot(p,...P(.88),3,white)}
 }
 enamel(p,x,y,r*.295)
}
function tile(wall){let p=rd(wall?4:3),source=rd(wall?4:3)
 all(p,(x,y)=>{
 let X=min(x,1023-x),Y=min(y,1023-y),t=min(X,Y),a=x/1023*tau,b=y/1023*tau
 let u=X<55&&x>511?X:x,v=Y<55&&y>511?Y:y
 let ox=sat((55-X)/44)*(x>511?1:0),oy=sat((55-Y)/44)*(y>511?1:0)
 let raw=mix(mix(get(source,x,y),get(source,u,y),ox),mix(get(source,x,v),get(source,u,v),ox),oy)
 let col=tint(raw,220+101*cos(a),120+91*cos(b)),pat=.5+.5*sin(a*2+cos(b)*1.7+sin(3*a-2*b))
 if(wall){
 let gold=sat((raw[0]-raw[2]-6)/58),v=raw[0]
 let silk=mix(C('191448'),C('064377'),.55-.37*cos(a*2)+.06*cos(a*4)+.1*sin(b*3))
 silk=plus(silk,[16,34,32],.28*pat+abs(cos(a*23))*.12+v/375)
 col=mix(silk,mix(C('126e9f'),silver,sat(v/292)),gold*.7)
 if(min(X,abs(x-511.5))<10||Y<9)col=mul(metal[cl(raw[0]*.89)],.94)
 }else{
 col=plus(mul(col,.88),[0,30,35],pat)
 if(t<14)col=mul(ice[cl(35+t*9+20*cos(3*(a+b)))],.95)
 if(t>60&&t<75)col=mix(col,silver,.13)
 }
 put(p,x,y,col)})
 if(wall){for(let x of [255,768])for(let y of [255,768]){
 let pts=[[x,y-188],[x+96,y],[x,y+188],[x-96,y]]
 path(p,pts,8,night,.65);path(p,pts,2.3,teal,.95);path(p,pts.map(([u,v])=>[x+(u-x)*.92,y+(v-y)*.92]),1.4,silver,.77)
 snow(p,x,y,68,0,.93);crystal(p,x,y-122,14);crystal(p,x,y+122,14);glint(p,x,y-190,11);glint(p,x,y+190,11)
 for(let i of [-1,1]){dot(p,x+i*96,y,4,white);line(p,x+i*151,y-62,x+i*151,y+62,1.4,blue,.58);crystal(p,x+i*151,y,13)}
 }
 for(let x of [83,429,595,941])for(let y of [85,511,938])snow(p,x,y,27,PI/6,.75)
 }else{
 rose(p,512,512,328)
 for(let i of [1,-1])for(let j of [1,-1]){let A=(a,b)=>[511.5+i*(511.5-a),511.5+j*(511.5-b)]
 path(p,[[80,310],[80,80],[310,80]].map(q=>A(...q)),3,silver,.7,false)
 path(p,[[80,231],[231,80],[80,80]].map(q=>A(...q)),2,teal,.85)
 snow(p,...A(130,130),40,PI/6,.81);glint(p,...A(80,230),9);glint(p,...A(230,80),9)
 for(let k=1;k<=3;k++){let n=k*20;dot(p,...A(236+n,80),4-k,silver);dot(p,...A(80,236+n),4-k,silver)}
 }}
 return p}
function project(p,tex,pts){
 let [a,b,c,d]=pts,ux=b[0]-a[0],uy=b[1]-a[1],vx=d[0]-a[0],vy=d[1]-a[1],dx=c[0]-d[0]-ux,dy=c[1]-d[1]-uy
 all(p,(x,y)=>{let u=.5,v=.5;for(let z=0;z<4;z++){let X=x-a[0]-u*ux-v*vx-u*v*dx,Y=y-a[1]-u*uy-v*vy-u*v*dy,A=ux+v*dx,B=vx+u*dx,D=uy+v*dy,E=vy+u*dy;u+=(X*E-Y*B)/(A*E-B*D);v+=(Y*A-X*D)/(A*E-B*D)}
 if(min(u,v,1-u,1-v)<0)return
 let out=[0,0,0];for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)out=plus(out,get(tex,min(1023,max(0,round(u*1023+i))),min(1023,max(0,round(v*1023+j)))),.04)
 put(p,x,y,out)})}
function small(i,tex){let p=recolor(rd(9+i),()=>0);let pts=i?[[28,26],[218,38],[217,227],[28,237]]:[[128,63],[239,119],[128,177],[16,119]];project(p,tex,pts);path(p,pts,1.6,silver);if(!i){glint(p,129,76,7);glint(p,182,121,5);glint(p,42,106,4)}else{frost(p,28,24,218,36,2.4);glint(p,123,30,8)}
 return p}

function garland(p,x,y,u,v,h,n){let s=(u-x)/n
 let xy=t=>[x+(u-x)*t,y+(v-y)*t+h*sin(PI*t)]
 for(let i=0;i<60;i++){let [a,b]=xy(i/60),[c,d]=xy((i+1)/60);line(p,a,b,c,d,s*.4,night);line(p,a,b,c,d,s*.18,teal)}
 for(let i=0;i<n;i++){let [a,b]=xy((i+.5)/n),[c,d]=xy((i+.09)/n),[e,f]=xy((i+.91)/n)
 let pts=[[c,d],[e,f],[a,b+s*.95]];poly(p,pts,i%2?C('2a4198'):C('047aa5'));path(p,pts,.74,silver);dot(p,a,b+s*.3,s*.106,white);dot(p,c,d,s*.15,i%2?warm:white);light(p,c,d,s*.88,i%2?warm:teal,.69)}
}
function packageBox(p,x,y,w,h){
 let a=w*.21,k=w*.51
 let front=[[x-k,y-h],[x+k*.34,y-h+a*.3],[x+k*.34,y],[x-k,y-a*.14]],side=[[x+k*.34,y-h+a*.3],[x+k,y-h-a*.24],[x+k,y-a*.23],[x+k*.34,y]]
 let top=[front[0],[x-w*.08,y-h-a*.49],side[1],front[1]]
 for(let [pts,col] of [[front,C('0b3076')],[side,C('092057')],[top,C('3198bf')]]){poly(p,pts,(i,j)=>plus(col,teal,.23*(y-j)/h));path(p,pts,.9,blue)}
 for(let f of [.25,.7]){
 let X=x+w*(f-.56),Y=y-a*.11
 line(p,X,Y,X,Y-h*.93,w*.102,metal[185]);line(p,X-w*.032,Y,X-w*.032,Y-h*.93,.86,white)}
 path(p,[front[0],front[1],side[1]],w*.074,silver,1,false)
 let c=x-w*.06,b=y-h;for(let t of [-1,1]){let pts=[[c,b],[c+t*w*.18,b-w*.19],[c+t*w*.29,b-w*.12],[c+t*w*.16,b-w*.04]];poly(p,pts,blue);path(p,pts,1.7,silver)}
 crystal(p,c,b,w*.105);glint(p,c,b,w*.13);for(let j=0;j<4;j++)for(let i=0;i<3;i++){dot(p,x-w*.43+i*w*.19,y-h*.15-j*h*.195,.64,teal,.75);dot(p,x+w*.24+i*w*.10,y-h*.21-j*h*.197,.51,blue,.86)};light(p,x-w*.24,y-h*.64,w*.68,blue,.37)
}
function facade(i){
 let bg=i===8,pack=i===7,p=rd(bg?15:pack?16:11)
 let win=bg?[[109,238,34,44],[212,235,30,43],[267,236,20,44],[324,234,32,44],[431,230,33,43]]:pack?[[104,117,16,21],[157,115,16,21],[186,114,10,19],[212,113,16,20],[266,112,16,20]]:[[48,163,17,24],[104,147,15,23],[160,132,15,22],[218,119,14,21]]
 let top=bg?[[52,157],[133,154],[128,119],[270,39],[410,116],[402,145],[480,149]]:pack?[[74,78],[118,75],[110,60],[180,22],[256,56],[252,69],[295,69]]:[[12,126],[62,118],[46,91],[121,37],[207,69],[193,82],[235,72]]
 let roof=(x)=>{for(let j=1;j<top.length;j++){let [a,b]=top[j-1],[u,v]=top[j];if(x>=a&&x<=u)return b+(v-b)*(x-a)/(u-a)}return 0}
 all(p,(x,y)=>{let a=p.data[ix(p,x,y)+3]/255;if(!a)return
 let raw=get(p,x,y),col=tint(raw,x*2,y*2),wx=win.find(([u,v,w,h])=>abs(x-u)<w&&y<v+h&&y>v-h+abs(x-u)**2*h*.65/(w*w))
 if(wx)col=mix(col,raw,.97)
 if(pack&&y>=183&&x>40&&x<328&&y<227)col=mix(C('0c1640'),C('144677'),(228-y)/49)
 if(bg){
 let z=roof(x),sky=y<z||(!z&&y<308)
 if(sky){let t=sin(x*.022+.65*sin(x*.051)),j=y-33-28*t-24*sin(x*.008),beam=exp(-abs(j)/(j<0?48:11))*(.61+.28*cos(x*.091)+.07*cos(x*.85))
 col=mix([5,10,41],[19,54,101],sat(y/172));let town=sat((y-94)/49)*sat((abs(x-270)-90)/61);let fade=sat((y-135)/40);let city=mix(mul(raw,.64),[8,20,57],.27);col=mix(col,city,town*(fade+(1-fade)*sat((82-raw[0])/48)))
 if((x<52||x>480)&&y>170)col=mix(col,raw,.92)
 col=plus(col,mix([32,252,184],[117,48,246],.5+.5*cos(x*.044)),max(0,beam)*sat((151-y)/60)*sat((y+27)/28))
 }else if(y>305){
 let f=sat((y-326)/160);col=mix(col,mix([11,36,82],[5,10,34],sat((y-455)/410)),.76*f)
 if(y>370)col=mix(col,[3,8,30],.38*f)
 }
 }
 put(p,x,y,col,a)})
 let s=bg?1:pack?.51:.5
 for(let j of [0,2,3,5])frost(p,...top[j],...top[j+1],s*(j==0||j==5?5:5.6),false)
 for(let [a,b,c,d] of bg?[[57,177,143,175],[188,174,351,169],[396,168,477,165],[137,134,401,122]]:pack?[[77,90,293,83],[119,67,251,63]]:[[17,136,238,83],[62,114,199,79]])frost(p,a,b,c,d,3.2*s)
 let emblem=bg?[271,98,28]:pack?[186,49,14]:[136,77,13]
 enamel(p,...emblem)
 for(let [x,y,w,h] of win){if(w<=s*21)continue;light(p,x,y+h*.18,h*1.37,warm,.32);snow(p,x,y+h*.65,10*s,0,.92);let k=i===6?-.24:-.024;garland(p,x-w*1.15,y-h-11*s-k*w,x+w*1.15,y-h-11*s+k*w,9*s,7);frost(p,x-w,y+h-k*w,x+w,y+h+k*w,s*2,false)}
 if(bg){
 garland(p,232,173,303,171,11,7)
 for(let x of [166,373]){snow(p,x,195,11);crystal(p,x,247,10)}
 for(let x of [87,135,198,335,406,454]){let y=roof(x)+20;line(p,x,y,x,y+21,1,silver);crystal(p,x,y+22,5)}
 for(let x of [223,175,312,357,395])glint(p,x,288,6)
 packageBox(p,438,343,57,48);packageBox(p,121,347,56,40);snow(p,275,340,17,0,.93)
 for(let j=0;j<520;j++){let x=rand()*540,y=rand()*432,r=.2+rand()**4*1.65;dot(p,x,y,r,white,(.41+rand()*.55)*sat((437-y)/108));if(r>1.62)light(p,x,y,7,silver,.37)}
 for(let j=0;j<28;j++){let x=rand()*540,y=rand()*390;glint(p,x,y,rand()*4+1,.84)}
 for(let n=0;n<175;n++){let y=352+rand()*103,x=rand()*540;dot(p,x,y,rand()*.95,silver,.62*sat((450-y)/84),true)}
 for(let i=0;i<70;i++){let x=rand()*540,y=450+rand()*490;if(abs(x-270)>195)light(p,x,y,6+32*rand(),i%3?blue:lilac,.11*rand())}
 for(let x of [8,21,36,503,519,527])for(let y of [183,216,245])dot(p,x+rand()*8,y+rand()*10,1.1,silver,.8)
 }else if(pack){packageBox(p,274,158,28,21);packageBox(p,117,164,28,20);crystal(p,189,176,7);glint(p,267,71,7);glint(p,108,85,6);glint(p,70,183,5)
 }else{packageBox(p,60,217,25,22);glint(p,162,59,7);glint(p,100,107,6)}
 return p
}
function invitation(){
 let p=recolor(rd(8),()=>0)
 let box=[[84,74],[111,66],[184,88],[166,136],[124,144],[92,125]]
 poly(p,box,(x,y)=>mix(C('081744'),C('102258'),sat((y-x+55)/90)));for(let i of [-1,1]){line(p,124,124,124+i*63,98+i*21,2.4,blue);line(p,124,124,124+i*63,97+i*21,1,silver)}
 for(let i=0;i<90;i++){let a=rand()*tau,r=rand()*52;dot(p,124+r*cos(a),120+.71*r*sin(a),rand()*.91,silver,.75,true)}
 for(let s of [-1,1]){let x=124+s*8,y=121;for(let i=0;i<26;i++){let u=x+s*i*1.61,v=y-i*1.42+s*i*.52;let k=rand()*8+3;line(p,u,v,u+s*k,v-k*.13,1.7,teal,.79);line(p,u,v,u-s*2,v-k,1.5,silver,.91)}
 for(let i=0;i<3;i++){let u=124+s*(33+6*i),v=101+s*9+3*(i%2);dot(p,u,v,4,night);dot(p,u,v,3.5,C('d51a50'));dot(p,u-1,v-1,1.3,white)}}
 enamel(p,124,122,32);crystal(p,124,122,7)
 for(let [x,y,r] of [[59,29,6],[34,152,9],[176,198,6],[222,119,5],[140,63,5]])glint(p,x,y,r)
 return p
}

for(let i of [0,1]){writeArt(i,atlas(i));let t=tile(i);writeArt(2+i,t);writeArt(4+i,small(i,t))}
for(let i of [6,7,8]) writeArt(i,facade(i))
writeArt(9,invitation())
console.log("10 PNG files rendered")
