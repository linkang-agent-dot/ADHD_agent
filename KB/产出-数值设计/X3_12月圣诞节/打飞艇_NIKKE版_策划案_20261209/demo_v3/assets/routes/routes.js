// 转身路线（demo v3 可切换对比）。kind=seq：视频帧序列 r00..=起身转身、d00..=蹲回（没有就倒放 r）、l00..=瞄准开火循环（按住时乒乓播放）
// kind=pop：两张静态姿势，缩到船舷后再弹出；kind=fade：两张静态姿势交叉溶解
// dy=整体下移像素；muz=瞄准姿势炮口（540x960 坐标，原图坐标，绘制时再套 s 缩放（以左下角为锚）和 dx/dy）；rise/duckT=起身/蹲回秒数
window.ROUTES={
 sd_one:{name:'Seedance 一镜到底（蹲→转身→开火→蹲回，切三段）',short:'SD一镜',kind:'seq',n:16,nd:14,nl:12,lfps:9,rise:.42,duckT:.34,s:.8,dy:30,muz:{x:258,y:352}},
 sd_fl:{name:'Seedance 首尾帧（蹲姿→背身瞄准，蹲回=倒放）',short:'SD首尾',kind:'seq',n:18,dy:20,rise:.42,duckT:.34,muz:{x:462,y:478}},
 kl_fl:{name:'Kling 首尾帧（对照）',short:'Kling',kind:'seq',n:16,dy:20,rise:.42,duckT:.34,muz:{x:462,y:478}},
 pop:{name:'静态两姿势 · 缩回船舷再弹出（NIKKE 掩体式）',short:'弹出',kind:'pop',dir:'pop',dy:20,depth:320,rise:.26,duckT:.22,muz:{x:462,y:478}},
 fade:{name:'静态两姿势 · 交叉溶解',short:'溶解',kind:'fade',dir:'pop',dy:20,rise:.3,duckT:.25,muz:{x:462,y:478}}
};
