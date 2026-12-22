from pathlib import Path
import json,hashlib,subprocess
R=Path(__file__).parent;P=R.parents[1];d=json.loads((R/'results.json').read_text(encoding='utf-8'));s=json.loads((R/'delivery-summary.json').read_text(encoding='utf-8'))
assert hashlib.sha256((P/'index.html').read_bytes()).hexdigest()==d['html_sha256']
lines=['# 正式无鱼拉线 V7d · 接入与干净录屏交接','','本轮要验的是：普通两竿、传说一竿连续播放，视频不带鱼，本竿图鉴鱼在线头第26帧起飞并落入固定鱼篓。已实改网页；传奇结算仅有静态提案，未接进流程。','','## 交付','','- [当前单文件网页](../../index.html)；图片、字体、视频内嵌，32,528,165字节。','- [普通两竿＋传说一竿连续干净MP4]('+Path(d['video']).as_posix()+')：无右侧说明、无同步点；GM仅在录屏浏览器上下文隐藏，正式网页顶部GM保留。只去掉开录准备段，中间三竿未剪接。','- [最终分帧核对图](final-handoff-contact.jpg)、[第26帧量点](frame26-measured.png)、[全部断言](results.json)。','- [传奇收获静态前后对比](../reward-static-v1/compare.png)、[可切NEW变体静态预览](../reward-static-v1/preview.html)、[问题→改法](../reward-static-v1/问题清单与静态交接.md)：已完成，待用户看图，未集成。','','## 时间点','','以下是干净MP4时间。录屏采样约40ms一帧，表内毫秒是事件日志映射，不代表录屏有毫秒精度。源媒体第26帧检测误差单独限制在半个源帧内。','','| 竿 | 稀有度 | 收线→拉线（150ms溶解） | UI鱼起飞 | 回待机（仅片内溶解） | 入篓/+1 | 奖励 |','|---|---|---:|---:|---:|---:|---:|']
for x in s['rows']:lines.append(f"| {x['cast']} | {'传说' if x['quality']==4 else '普通'} | {x['lift']:.3f}s | {x['fish_start']:.3f}s | {x['lift_end']:.3f}s | {x['land']:.3f}s | {x['reward']:.3f}s |")
lines+=['','咬钩→收线保留用户已定约0.17秒短溶解。各段详细切换见results.json的switches（dissolveMs）；不再把该做法列作临时或未达标。','','## 资源与迁移参数','','正式原片（只读，未裁、未改、未生新视频）：`'+d['source']['path']+'`。1080×1920，24fps，35帧，1.458333秒，无音轨；SHA256 `'+d['source']['sha256']+'`。嵌入运行时blob与原片逐字节相同。源全35帧PTS已核对0、1/24…34/24，第26帧为1.083333秒，见[source-pts.json](source-pts.json)。','','- 源第26帧线头/末端水滴中心：(755,392)。网页720×1280世界坐标：(503.333333,261.333333)，由源坐标除1.5得到；不再沿用520,440。用实际pendingCatch.spotlight鱼ID对应的图鉴原图，只出现一条。','- 收线V7c→拉线V7d：150ms淡入。拉线不循环，每竿隐藏归零并等待就绪；rVFC检测26/24秒，只触发一次。结尾4帧已有回待机溶解，ended切待机0额外溶解。','- 飞行660ms，出现80ms；从线头走连续二次Bezier，65个等距时间transform关键帧、linear时间，避免旧三点路径的顶点折角。最高中心185px，终点保持篮口。','- 鱼篓维持背景世界层；地面锚点(474,1000)，容器182×169、1.3倍，篮口(474,924.7421875)。落点、+N、弹跳共锚，鱼在篓背后遮挡消失。三竿各+1，十连继续沿用本批实际数量。','','## 验证与边界','',f"- 最新实际网页48项断言通过，0 JS/video错误；普通两竿及传说一竿分别核对实际鱼、归零、起飞源帧、150ms入口、0额外出口、篮口、连续路径。记录鱼边界{s['frames_sampled']}帧，最小top={s['minimum_fish_top']:.2f}px，留出60px资源栏。",'- 全片ffmpeg解码exit0；720×1280干净版同步标记检测0帧，静态稿5个关键文件指纹未变。','- 真实Claude复核：[最终报告](../../claude-review/review-catch-v7d-final.md)。早一轮复核指出的开录首绘时间轴偏差已改为预热后仅切现有8px标记颜色同步；旧clean-handoff-contact.jpg为历史诊断，当前以final-handoff-contact.jpg为准。','- 已知可接受源瑕疵：0.83～1.25秒竿梢出顶，沿用leader接受口径。源24fps，不宣称角色60fps或全页性能已经达到竞品；本轮未重新录Chrome Performance全流程。','- 传奇收获新静态稿未接主流程，因此本视频仍显示旧结算。待用户看图后再接，不对素材c6做修改。','- 本轮未改Unity、配置或其他产物；无commit/push。','','## 接手入口','','活跃代码：revision-v2/native.js的playRodLift/flyToBasket、motion-slots.json、motion-approved.json；重建仅`python -X utf8 revision-v2/build_v2.py --only-delivery`。旧NoFishPrefix12不再使用，仅留历史证据。停止使用旧含鱼V7c出鱼段，不能为了补过渡重新接回。','','本轮HTML SHA256：`'+s['html_sha256']+'`。']
(R/'接入与干净录屏交接.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
p=P/'README.md';t=p.read_text(encoding='utf-8')
a='最新按用户13:50改口：';start=t.index(a);end=t.index('\n\n',start)
t=t[:start]+'当前提竿为正式 **AminaSternCatchV7d（无视频鱼）**：35帧/1.458秒，第26帧从量得线头(755,392)出本竿图鉴鱼，沿连续弧线落篓，片尾不再叠加溶解。[普通2＋传说1干净连续录屏、切换时间与接入参数](reports/catch-v7d/接入与干净录屏交接.md)。NoFishPrefix12占位和含银鱼V7c出鱼段均为历史。'+t[end:]
t=t.replace('| index.html | 当前无视频鱼占位交付；31,628,877字节 |','| index.html | 当前正式无鱼拉线V7d单文件交付；32,528,165字节 |')
t=t.replace('| revision-v2/motion-approved.json | h1_c短溶解、收线V7c、V7c无鱼截短占位绑定；后续换V7d |','| revision-v2/motion-approved.json | h1_c短溶解、收线V7c、正式无鱼拉线V7d原片绑定 |')
t=t.replace('| reports/catch-no-fish/ | 当前无视频鱼占位、实际鱼图起飞、三竿标注录像，待V7d |','| reports/catch-v7d/ | 当前正式无鱼拉线、实际量点、连续弧线、三竿干净录像及48项验证 |\n| reports/catch-no-fish/ | 历史NoFishPrefix12占位，已由正式V7d替代 |')
t=t.replace('替换：完整UI模块、三段同构图视频','替换：完整UI模块、四段同构图视频').replace('三段视频采用正式动画回调','四段视频采用正式动画回调')
t=t.replace('抛竿只有待机与落点反馈；入篓阶段仍收线；待机切咬钩仍为硬切。','抛竿只有待机与落点反馈；提竿段已补正式无鱼V7d；待机切咬钩仍为硬切。')
import re
t=re.sub(r'SHA256：`[0-9a-f]{64}`', 'SHA256：`'+s['html_sha256']+'`',t)
p.write_text(t,encoding='utf-8')
p=P/'reports'/'catch-no-fish'/'无鱼占位交接.md';t=p.read_text(encoding='utf-8');notice='> 历史占位：已被正式V7d接入替代，当前见[干净录屏与参数](../catch-v7d/接入与干净录屏交接.md)。下文保留当时测量与录像，不作为当前绑定。\n\n'
if not t.startswith('> 历史占位'):p.write_text(notice+t,encoding='utf-8')
print('Handoff and canonical README updated; static proposal preserved.')
