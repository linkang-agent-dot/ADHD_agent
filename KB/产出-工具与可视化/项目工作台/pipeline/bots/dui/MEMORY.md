# Demo UI 验收 bot 记忆
- 2026-12-21 新岗：本人要求在调 Demo 后加一道独立 UI 验收，对照往期所有 demo 和原生 UI 经验；做 demo 的是 Agy，本岗用 Claude 保持独立。
- 2026-12-21 C008 Demo UI 验收：Agy 页内自填「独立盲测三栏表」全写「无」（错题13原样再犯），验收别信页内表，自己拿 R18 等同功能原件并排截；R18 买钮查 UIActvSmallRandomPack.cs ConfirmAction=无确认窗，可据此判自创确认窗。
- 2026-12-21 C008：demo 自带 rangesrv.py 监听队列默认 5，Playwright 并发会报 ERR_CONNECTION_REFUSED 假报错；验收时复制一份加 request_queue_size=256 再跑。
- 2026-12-21 C008：原件对照表里的九宫数要拿仓库 .meta spriteBorder 核（img_cm_anniu1_blue/geen 实为 0，Agy 写了 L42/R42）。

- 2026-12-21 C008 第2轮 Demo UI 验收：Agy 按打回清单逐条改对了 5 条阻塞（附三联图），复查用 T0018/_tools/shoot.py 改两处选择器即可重跑；第2轮新发现的是 CSS border-image 九宫在手机 2.5x DPR 下露切线细线（桌面 1x 看不出），以后必须放大看手机截图。
- 2026-12-21 C008 第3轮 Demo UI 验收：Agy 加新交互时会把已收口的叫法再弄乱（S3 刚统一「全垒打=红区」，击掌条又对所有区写全垒打；应援「×3」撞倍率），新交互文案要逐条对照倍率/区名；新增控件（选姿钮）常是 CSS 自绘且不进对照表，要逐个查 class 背景是否 x3ui 原图。报告里「彻底消除」类说法要放大 2.5x 截图核（结算横幅中缝本轮仍在）。
- 2026-12-21 C008 第4轮 Demo UI 验收：Agy 这轮按打回逐条改对且自述属实（2 阻塞+5 建议全核过），pass。复查分档文案用 window.__homerun.enterHighFiveDemo(tier,{pity:false}) 逐档读 #phone innerText 最快；有可领累计奖励时结算后会自动弹领取页，脚本里点购买前先 __homerun.closeModal()。
- 2026-12-22 C059 Demo UI 验收（皮肤系统类）：素材核对先跑 T0059/_tools/hashmatch.py（按文件大小筛选再算 MD5，几分钟内扫完整个 Res），对不上的再用缩放像素差找原件；皮肤立绘和卡框的「含义」要查 gdconfig/tsv/Hero__HeroSkin.tsv（品级列、bg 列、IsHide、进阶前置）。这轮 Agy 把至尊拆成独立卡（原生是 IsHide 加传说/至尊胶囊）、私密卡套了史诗框、Skin90 海誓当私密。原生皮肤页实机图在 KB 圣诞双至尊 R3 r3_01 和配色 R2 runtime_six；手机竖屏要用 elementFromPoint 查遮挡（这轮串联条盖住了切姿势钮）。
- 2026-12-22 C059 第2轮 Demo UI 验收（皮肤系统类）：Agy 按 7 条打回逐条改对（63/63 MD5、九宫按 .meta、单卡双胶囊、真私密皮），pass。复查要点：Unity spriteBorder 是 L,B,R,T，CSS border-image 是 T,R,B,L，换算后逐个对；_tools/tap.py 量可点区域折合 1080 宽；原生皮肤页有属性区（声望/攻击/互动属性），demo 常漏，要对 r3_01 实机图看；总览头像常借至尊头像（Img_C_H_xx 号≠私密号）。
