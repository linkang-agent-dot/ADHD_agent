// demo v4：按 NIKKE 实机逐帧（30fps，BV1p44y1N7cf 393~397s）对齐。
// kind=snap：一帧内硬切姿势（蹲↔背身），新姿势从 popUp/popDown 像素处用 popDur 秒弹动落定（略冲过头），镜头不动。
// pa/pb：蹲姿/背身图的摆放——把原图的 (ax,ay)（头顶中心）放到画面 (tx,ty)，缩放 s。目标取自 NIKKE：背身头顶 47%、居中；蹲姿头顶 55%、略偏左。
// ia00../ib00.. = 蹲姿/背身待机循环帧（乒乓播放），没有就用静态 a.webp / b.webp。muz=背身图里炮口的原图坐标。
window.ROUTES={
 snap:{name:'NIKKE 实机式：硬切 + 弹动落定',short:'NIKKE',kind:'snap',dir:'snap',dy:0,popUp:28,popDown:-12,popDur:.12,hold:.15,na:36,nb:36,ifps:9,
  pa:{ax:259,ay:432,tx:262,ty:445,s:1.45},pb:{ax:275,ay:273,tx:262,ty:346,s:.9},muz:{x:360,y:350},soft:{x:380,y:845,r:110,k:220}}
};
