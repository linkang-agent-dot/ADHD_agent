// demo v9：新增「整屏视频版」——照钓鱼玩法的做法，人物和场景是同一段不透明视频（同一套光照），不再抠人贴背景。
// demo v8：新增「视频版」——角色是 Seedance 生成的真视频循环（首尾帧=定稿图，无缝），抠成左右并排透明视频播放，不再是一张图在动。
// demo v7：角色改用「轻量骨骼」——静态高清图 + 网格变形，头发/上身/炮/臀部各挂弹簧（仿 NIKKE 的 Spine）。
// 去掉了 AI 生成的待机视频（皇冠会周期性冒一团光、来回倒放），呼吸和飘动改成程序做。
// pa/pb：蹲姿/背身图的摆放——把原图 (ax,ay)（头顶中心，540×960 坐标）放到画面 (tx,ty)，缩放 s。
// 衔接：NIKKE 实测——切换那一帧头部高度连续，0.17 秒减速升高约 100px，切换前 1 帧蹲姿微沉，两姿头一样大。
// rig 骨头字段：c 椭圆中心、r 椭圆半径（影响范围）、pv 转动/伸缩支点、k 弹簧硬度、c2 阻尼、tip 越靠末端动得越多（头发/纱）、
//   br 呼吸伸缩幅度、bob 呼吸起伏像素、brLag 比上身慢多少、sway 飘动像素、ph 相位、aimR 跟准星偏转、lag 整个人加速时的滞后、
//   kick 开火冲量 [x 速度, y 速度, 旋转速度, 伸缩速度]、lim 最大位移。
(function(){
const RIG={
 rootKick:55,
 aim:[
  {id:'a_upper',c:[320,430],r:[210,240],pv:[310,690],k:120,aimR:.035},
  {id:'a_back',c:[330,480],r:[150,160],pv:[320,660],k:220,br:.012,brT:3,kick:[0,0,0,-.35]},
  {id:'a_head',c:[278,345],r:[85,85],pv:[292,445],k:260,bob:1.6,brT:3,brLag:.5,lag:.12,kick:[0,40,.25]},
  {id:'a_gun',c:[385,320],r:[95,115],pv:[360,460],k:900,c2:30,bob:1.4,brT:3,brLag:.3,kick:[0,720,-2.2],lim:22},
  {id:'a_hair',c:[120,560],r:[175,310],pv:[270,360],tip:210,k:60,sway:4,lag:.28,kick:[70,60,0],lim:30},
  {id:'a_hip',c:[300,790],r:[210,160],pv:[300,650],k:1400,c2:9,lag:.35,kick:[0,240,0,.9],lim:24},
  {id:'a_sheer',c:[495,650],r:[85,170],pv:[450,480],tip:150,k:55,sway:3,ph:2,lag:.25,kick:[40,30,0],lim:26}
 ],
 cover:[
  {id:'c_torso',c:[280,650],r:[105,105],pv:[280,780],k:200,br:.015,brT:3.2},
  {id:'c_head',c:[290,520],r:[65,70],pv:[290,600],k:200,bob:1.5,brT:3.2,brLag:.5,lag:.15},
  {id:'c_gun',c:[345,600],r:[85,65],pv:[270,650],k:220,bob:1.2,brT:3.2,brLag:.3},
  {id:'c_hair',c:[100,600],r:[155,225],pv:[270,480],tip:180,k:55,sway:5,lag:.28,lim:30},
  {id:'c_sheer',c:[450,780],r:[105,135],pv:[380,640],tip:140,k:50,sway:4,ph:1.5,lag:.25,lim:26}
 ]};
// 视频版用的骨头：去掉呼吸/飘动（视频自己在动），只留开火冲量、升降滞后、跟准星偏转
const strip=a=>a.map(b=>{const o=Object.assign({},b);delete o.br;delete o.bob;delete o.sway;return o});
const RIGV={rootKick:RIG.rootKick,aim:strip(RIG.aim),cover:strip(RIG.cover)};
const PA={ax:259,ay:432,tx:262,ty:445,s:1.7},PB={ax:275,ay:273,tx:262,ty:346,s:.9};
const base={kind:'snap',dir:'snap',dy:0,popUp:99,popDown:-99,popDur:.17,popOver:.9,anti:.034,antiDy:18,hold:.15,na:0,nb:0,ifps:9,
  pa:PA,pb:PB,muz:{x:360,y:350},rig:RIG};
const R=(o)=>Object.assign({},base,o);
window.ROUTES={
 scene:R({name:'整屏视频版 v14（推荐，钓鱼同款）：人物+甲板+海+天在同一段视频里；飞艇在人身后（遮罩层），开火跟着视频炮口闪光走',short:'整屏视频',dir:'scene14',tr:{mode:'cut'},rig:null,kick:0,anti:0,popUp:0,popDown:0,pb:{ax:0,ay:0,tx:0,ty:0,s:1},muz:{x:359,y:355},ship:{x:365,y:214,w:370,amp:0,bob:3},barrel:{x:.66,y:-.75},scene:{cover:{src:'cover.mp4',mask:1,loop:1},fire:{src:'fire.mp4',mask:1,loop:1,shots:[.1,1.2,2.133],burst:4},rise:{src:'rise.mp4',mask:1,rate:2},duck:{src:'duck.mp4',mask:1}}}),
 vid:R({name:'v8 抠像视频版：角色是真视频循环，头发/裙子/身体由视频本身在动，衔接按 NIKKE 实测',short:'v8抠像',dir:'vid',tr:{mode:'cut'},rig:RIGV,
   vid:{cover:{src:'cover.mp4',y0:1126/2560},aim:{src:'aim.mp4',y0:692/2560}}}),
 rig:R({name:'v7 骨骼版：头发/上身/炮/臀部各自有惯性，呼吸改程序做，衔接按 NIKKE 实测',short:'v7骨骼',tr:{mode:'cut'}}),
 nk:R({name:'v6 对照：整张图一起动（衔接同骨骼版，用旧的 AI 待机视频）',short:'v6整图',tr:{mode:'cut'},rig:null,na:36,nb:36,soft:{x:380,y:845,r:110,k:220}}),
 seq:R({name:'真实过渡帧：Seedance 生成的转身动作 0.3 秒（蹲下为倒放）',short:'过渡帧',tr:{mode:'seq',dur:.3},ntu:12,ntd:12,pa:{ax:259,ay:432,tx:262,ty:445,s:1.45},popUp:0,popDown:0,anti:0})
};})();
