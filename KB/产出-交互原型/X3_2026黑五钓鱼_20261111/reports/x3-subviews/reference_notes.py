from pathlib import Path
import json,subprocess,sys
R=Path(__file__).parent;P=R.parents[1]
notes='''# 选美原型做法与本轮钓鱼采用范围

用户明确“到这个还原度可以了、能偷就偷”。参考为本地12,000,070字节单文件reports/reference-pageant-proto/index.html，标题选美交互原型；已实开普通规则弹窗和礼包弹窗。

1. 1080×1920参考画布统一等比缩放，原型工具在画布外；子界面是原生切图组件＋实际热区/DOM状态，不要求逐像素复刻整个Unity prefab运行树。
2. 标准弹窗使用A.tanchu九宫格（slice120/240）、A.biaoti标题条、A.close关闭图；礼包用gp_bg/gp_title/gp_name等完整原生模块。关闭/标题/按钮有一致的对齐与安全区。
3. 绿色/橙色原生按钮btn_g/btn_o；品质图、头像、奖牌、锁与勾为内嵌切图，状态通过class和数据切换；未解锁/售罄/已领取有独立分支。可复用25项内嵌组件，已导出pageant-reusable-assets.json，来源键保留可查。
4. 排行列表有头像/奖牌/自己行、排行/奖励页切换；礼包价格/限次/购买后刷新真实改本地状态；规则、奖励预览等从当前页打开并返回原页。
5. 原页是本地数据模拟，没有真实服务器请求或支付；本轮采用相同交互深度。钓鱼业务数值/门槛/目标立即刷新仍按指定配置与代码，不搬选美的概率或数值。
6. 参考页字体为Microsoft YaHei/PingFang而非P2Burbank。本轮保留钓鱼已内嵌的P2Burbank，用X3切图，不能写成参考页已用了P2Burbank。

本轮不搬选美题材、主背景或主活动，亦不恢复已隐藏兑换/战令/每日补给/拼图。保留用户批准的after结算、V7d、A猪、天气修复与世界层鱼篓；大师范围含目标当批刷新、原生组合礼包、扩展结算分支和图鉴入口ICON。

优先顺序：选美参考→已定三档存钱罐→目标刷新→其余大师子界面及ICON→完整干净录屏。单档4903076是客户端遗留，三档业务由leader18:00核11-10决定，旧“待确认基准”撤销。未对接Unity；没有实际包画面的地方仍区分prefab还原和实机截图，但不能把已定三档再标成待拍板。
'''
(R/'参考页做法要点.md').write_text(notes,encoding='utf-8')
rows=[('存钱罐','通用木框三行，无价签/切档/进度','Activity/UIMonopolyPigBanck；X3 CommonNew弹窗＋选美gp组件；正式A猪/底座','已定三档60/120/180，价格/奖励/日切读配置；单罐切档＋道具格','源码准备'),('世界排行','固定五人通用文本，无自己行和门槛','Public/UIRankTemplate；X3 rank组件／选美头像奖牌','本地样例榜＋自己行/未上榜/奖励页，10000门槛','排查中'),('每日排行／奖励','总日榜共分，无排行奖励页','FishingGame/FishingWeightRank.prefab／cs','分排行/奖励、本日积分1200门槛、空态/自己行','待改'),('鱼竿礼包','旧UiFishingRodPkg退役模板','Recharge/UICombinationPack，ChainPack960，选美原生礼包组件','三列实际礼包、价签、前置锁、全购隐藏、单买确认','待改'),('成就礼包','7行简化列表，漏原生卡与奖励格','Activity/UIMonopolyAchievementPkg及FishingGame扩展','按10包/实际等级，奖励道具格、价签、解锁/已购','待改'),('补饵礼包','简化50/100，普通木卡','Package/UIPackCommonPop／选美short原生多档礼包','实际礼包/价格/限次本地模拟与切档','待改'),('额外目标','三勾不刷新，固定顺序，固定3饵','UIActivityFishGame订单槽＋Catch/FishingGameRules＋OrderRule','加权抽组、当批立即刷新、余鱼命中新组、配置鱼币奖不重发','待改'),('图鉴入口ICON','独立蓝书可能尺寸/底框/标签偏离','f6 UIActivityFishGame/BtnBook Sprite、rect与代码运行布局','同图同标签/红点/位置，前后图，图鉴还原度按参考页','待查具体绑定'),('图鉴','已用原生书页，但选择/分页/详情需核','FishingGame/UiFishingAtlas及原生书页素材','保留原子书页，核状态与入口/首次奖/里程碑','待核'),('鱼篓','通用四列格，无选中详情','FishingGame/UIFishBasket＋FishingGameFishGrid三列','三列鱼卡、右侧详情、数量、空态、选中','待改'),('选鱼','32鱼全可选，无发现/解锁条件','FishingGame/UiFishSelect＋native鱼卡/按钮','三列、已发现/解锁可选、海螺消耗和替换态','待改'),('鱼类纪录','固定两行3.425kg','FishingGame/UiFishWeightRank','鱼种纪录样例/空态，头像联盟重量时间；锚定详情','待改'),('规则说明','普通木框两段文字','Public/UIRuleDesc／UiActivityCommonRules；选美rule弹窗','X3标准框/标题/关闭、配置说明与返回','待改'),('奖励预览','网页没有独立道具预览入口','Common/UIBubbleTip，ItemUnitView.cs:ShowTips；选美预览组件','原生道具格可点开并返回原窗口，不增原品没有的奖励','待补'),('购买确认','网页直接购买，无原生确认','UICombinationPack.cs:187–196→UIHelper.MsgBox→Map/UIConfirmPopup','单买会失去全购时才确认，取消无扣/无发奖','待补'),('普通／传奇／首获NEW结算','用户已批，保持','approved after.png＋当前reward.js原生模块','仅回归，另补升级解锁/世界纪录的现役分支','批准样式保留'),('GM待机视频预览','原型工具，不是游戏子界面','现有视频预览工具','保留工具；最终录像隐藏GM，不冒称原生游戏页','范围说明')]
table='| 子界面 | 现在不像X3的点 | 对应现役参照 | 改法 | 状态 |\n|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |'for row in rows)
(R/'子界面对齐总表.md').write_text('# 钓鱼大师子界面对齐总表\n\n当前仅大师范围；以选美原型的还原度和交互深度为目标，保留X3原生组件/切图/字体，以下为逐项进度。原始引用路径见source-index.json，绑定/rect见layouts.json。\n\n'+table+'\n\n存钱罐已由leader18:00确认三档，旧单档入口不当业务基准。没有当前实机截图时对照明确标prefab还原；并排图与最终运行证据在完成各项时补入，不把改前截图当改后。\n',encoding='utf-8');print('Reference notes and17-row view inventory written')
p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','已提交','--msg','选美参考已实开并提取25个可复用原生组件。做法要点 '+str(R/'参考页做法要点.md')+'；17项大师子界面/组件/新增原生分支清单 '+str(R/'子界面对齐总表.md')+'。不再追整套prefab逐像素运行树，以指定选美级别实际改；三档猪已定，目标立即刷新/十连余鱼、组合礼包确认、结算分支和图鉴ICON均纳入，范围外四活动不改。当前处源码准备/待改，未报这些UI已完成。'],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr);assert p.returncode==0
