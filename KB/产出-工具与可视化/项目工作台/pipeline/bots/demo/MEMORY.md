# Demo bot · 记忆

只记会改变下次做法的事实，一条一行，带日期、案子编号、是哪种任务时学到的。这个 bot 接的所有任务共用这一份，复盘 bot 也会往这里写。

2026-12-21 C008 换皮/搬运网页Demo 独立盲测前必查：蓄力/开奖动画结束结算前严禁提前改动顶栏余额与累计计数（否则蓄力瞬间剧透倍率）；X3弹窗蓝/绿按钮须用九宫 border-image 而非 background-size:100% 拉扁；暖金渐变标题用本体深棕描边 + ::after 置顶渐变覆盖，避免伪元素错层发黑或折行。

2026-12-21 C008 调Demo返工 对齐R18小额随机玩法时，严禁在金色价格钮后加自创确认窗（B1），结果记录与倍率概率须用UIActvSmallRandomHistory整高面板+img_cm_bg_tanchukuang浅色标题牌+行内道具格且无底部按钮（B2），页内对照表绝不自填「无/无阻塞差异」（B3），rangesrv.py需设request_queue_size=256并校验端口存活避免并发拒连或串连他案demo。

2026-12-21 C008 调Demo皮肤强化与多交互 底部控件叠超过30%屏高会把C位皮肤压成远景小人，应将累计轨改侧边竖排+R18双托盘单行整合把主角释放回≥42%屏高；半透明Common_Bg_Rewardtitle镜像拼接严禁calc(+1.5px)重叠（会双倍Alpha出暗带）应严格50%/50%；2.5x屏羊皮纸九宫细线用同色中心底色衬底根治；斜切特写Cut-In触发须同步隐去左右HUD与背后重复人物防双人拼贴；9:16玩家视口内禁英文生造词与「占位」，占位标注放外框与策划面板。

2026-12-21 C008 调Demo返工 2.5x屏半透明对称横幅即使50%/50%仍会因亚像素取整裂开1px白缝，须在整数像素离屏Canvas拼合成整图；近景半身底边渐隐严禁盖深色渐变矩形（会硬切黑边），须用离屏Canvas destination-in真Alpha羽化；×N仅用于倍率与道具数量，应援/烟花次数须写「N次/N枚」防与倍率混淆；非红区击掌/甜点文案严禁写「全垒打」。

2026-12-22 C059 皮肤系统网页Demo 复刻HeroSkinChroma色珠时img_cm_bg_icon_touxiangkuang1是不透明圆框须放双色珠下层；UIHeroSupremeSetPop底板sup_panel矮弹窗须用border-image九宫且进度轨left/width须按50/N动态算圆心适配3/4款；多期多英雄复用须各自绑定本英雄立绘严禁跨角色借图。
- 2026-12-22 C059 调 Demo：2026-12-22 C059 皮肤系统网页Demo 复刻HeroSkinChroma色珠时img_cm_bg_icon_touxiangkuang1是不透明圆框须放双色珠下层；UIHeroSupremeSetPop底板sup_panel矮弹窗须用border-image九宫且进度轨left/width须按50/N动态算圆心适配3/4款；多期多英雄复用须各自绑定本英雄立绘严禁跨角色借图。

2026-12-22 C059 调Demo返工 9:16视口须用顶栏/独立安全区/底区三段Flex物理隔离防412/375窄屏控件压底区；原件PNG无损直拷保MD5且border-image严格按.meta spriteBorder（sup_panel为0整图铺底不伪造九宫，btn_green/blue/gray上下为0）；UIHeroInfo对照至尊须单卡挂AdvanceTab双胶囊、卡底置原生铭牌且底栏未选图标用img_heros_icon_lv2防暗木栏隐形。
- 2026-12-22 C059 调 Demo：2026-12-22 C059 调Demo返工 9:16视口须用顶栏/独立安全区/底区三段Flex物理隔离防412/375窄屏控件压底区；原件PNG无损直拷保MD5且border-image严格按.meta spriteBorder（sup_panel为0整图铺底不伪造九宫，btn_green/blue/gray上下为0）；UIHeroInfo对照至尊须单卡挂AdvanceTab双胶囊、卡底置原生铭牌且底栏未选图标用img_heros_icon_lv2防暗木栏隐形。
