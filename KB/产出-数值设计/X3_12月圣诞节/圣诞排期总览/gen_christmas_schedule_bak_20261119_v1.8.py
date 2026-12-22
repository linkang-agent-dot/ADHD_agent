# -*- coding: utf-8 -*-
"""X3 圣诞排期总览（计划版甘特）：版式照 万圣排期总览_20261014.html，排法照 黑五三周排期_v0.2 + 11-03 用户「大富翁模型堆料」。
改排期＝改下面 ROWS（名称, 副标题, 状态, 说明, 起D, 止D, 是否深度坑）；状态：已定/建议/待定/要开发。
改版＝改 VER + OUT_DATE（旧版 HTML 留档）；改分工/封包＝改 OWNERS（谁, 类型, 项, 封包, 上线, 现状）；新单＝TICKETS；待定＝ASK。底部自动算「每天同时开的深度坑数」，检查每天 ≥2。运行：python -X utf8 gen_christmas_schedule.py（出 HTML 并打开）"""
import datetime, html, os, webbrowser

D0 = datetime.date(2026, 12, 8); DAYS = 31
SEG = [(0, 7, "s1"), (8, 14, "s2"), (15, 23, "s4"), (24, 30, "s5")]
HL = {datetime.date(2026, 12, 25): "圣诞", datetime.date(2027, 1, 1): "元旦"}
ST = {"已定": "ok", "建议": "warn", "待定": "pend", "要开发": "miss"}
VER = "v1.8 · 2026-11-19（加 OAP 网页累充 · 圣诞 + 跨年）"
OUT_DATE = "20261119_v1.8"  # 改版时改这里，旧版 HTML 留档
CHANGES = [
    "🆕v1.8：加 OAP 网页累充返利（圣诞 + 跨年），默认 12-08~01-07，照黑五 12 档；起止和档位返利比例待确认。",
    "🆕v1.7：新语音互动不再待定——黑五至尊互动（语音 + QTE 视频）系统已做完，圣诞至尊 A/B 只需各出一套内容。",
    "🆕v1.6：页顶加「各包 DDL」（按封包分组，红字＝力总），投放线上方加黑五实查规律。",
    "🆕v1.5：外显投放线照黑五做法出提案——英雄A线挂福箱（传说保底 + 至尊组件进榜 + 私密走全程累充），英雄B线挂打飞艇（传说 / 至尊 / 私密 #2 全在打飞艇，与换装同包）；灰色「提案」行待用户拍。",
    "🆕v1.4 用户11-19：英雄皮改为 传说 ×2 + 至尊 ×2，两套至尊都带换装系统；传说 B、至尊 A/B 挂位待定，换装系统上线时间要跟至尊挂位对齐。",
    "🆕v1.2 用户11-19：战车抽奖和圣诞寻宝对调——战车抽奖（+行军皮）挪阶段2 12-16~22、跟第2包12-09；圣诞寻宝（+主城特效 + 高级主城皮）挪阶段3 12-23~31、跟第3包12-16。",
    "🆕v1.1 用户11-19：阶段2 改为 7 天（12-16~22）；阶段3 随之提前到 12-23 开、仍 12-31 收口（9 天）；阶段3 内容跟第3包，封包从 12-23 提前到 12-16。",
    "异族大富翁替换普通大富翁P2、P4，P3保留：普通P1 12-10~14 / 异族一期12-15~19 / 普通P3 12-20~24 / 异族二期12-25~31。一期跟第2包12-09；异族·二期（换配置 + 换包装）跟第3包12-23，开发 / 美术清单新增“异族二期配置 + 包装”，负责人林康。",
    "新增W4贬值转盘，放在阶段3（v1.1 起 12-23~31）之后，负责人张力；从阶段3移出，随第4包12-23封包。",
    "默认假设①：W4先按2027-01-01开始画排期，开始日待定。",
    "默认假设②：W4先按7天、至2027-01-07结束画排期，结束日待定；配套累充 / 通行证待定，不自动延长12-31结束的全程项。",
]

# (名称, 副标题, 状态, 说明, 起D, 止D, 深度坑?)；起D=None 表示没定时间
SECTIONS = [
    ("阶段1 · 开箱 + 猜酒杯 + 小额随机转盘（8 天，12-08 ~ 12-15）", [
        ("圣诞开箱 · 福箱", "阶段1 付费主力", "已定", "4000 次必得传说皮", 0, 7, True),
        ("猜酒杯 · 圣诞包装", "阶段1 · 与开箱一起上", "已定", "👤力总；用户11-19挪到阶段1，第1包12-02封包、12-08上；优化如果赶不上，先上包装版", 0, 7, True),
        ("福箱通行证", "跟福箱", "已定", "照万圣", 0, 7, False),
        ("最佳酒馆（跨服积分赛）", "", "已定", "照万圣段1", 0, 7, False),
        ("许愿池", "", "已定", "全节只开一次", 0, 7, False),
        ("🆕小额随机转盘（P2 21127377 小额随机·转盘形式）", "阶段1 · 补大R $100 以下入口", "要开发", "👤我（linkang）；用户 11-19：投养成（照 P2，不投外显）；新开 $24.99 价位（iOS 要提审，到 12-02 没审过就先隐藏这一档）；摸底 6–9 人天", 0, 7, False),
    ]),
    ("阶段2 · 战车抽奖 + 挖孔海妖 + 掉落合成（7 天，12-16 ~ 12-22）；异族按独立轮换窗口见下", [
        ("战车抽奖（从 P2 搬）＝不放回抽奖", "🆕阶段2（v1.2 与圣诞寻宝对调）· 投行军皮肤", "要开发", "👤力总；用户 11-03「加一个战车抽奖，那就冲」；11-02 的不放回抽奖本来就参考 P2 战车抽奖（公开奖池、抽完必得、每抽涨价），合成一项；P2 搬运 11-02 暂停过，现恢复，需摸底；界面形式用户 11-03 定：照「雪鸮夜曲」开门格子（一排排门，点探索开一扇、开过标已获得，右侧大奖展示 + 奖励预览），简单直接，参考图在 参考图/", 8, 14, True),
        ("外显 · 行军皮肤", "挂战车抽奖 · 随战车挪阶段2", "已定", "基于 X3 现有船出圣诞款；11-03 从圣诞寻宝挪到战车抽奖", 8, 14, False),
        ("🆕掉落合成（P2 搬）", "阶段2", "要开发", "👤力总；用户 11-18 加搬、先做；11-19 定放阶段2；P2 音乐节收入第一（$12.6 万，超R 人均 $410）；未摸底", 8, 14, True),
        ("挖孔 · 海妖圣诞皮肤 + 海妖纪念卡（换包装）", "2a · 12-16 ~ 12-20", "已定", "用户 11-03 定内容；放 2a", 8, 12, True),
        ("省省卡（黑五先上，圣诞复用）", "从阶段2 开", "已定", "👤力总；用户 11-03：黑五就能上，圣诞直接复用；用户 11-03：等第二轮开；黑五 X3NEW-3736 仍待分配；窗口到哪天待定", 8, 14, False),
        ("外显 · 主城皮肤选款（套装功能已有）", "高级版挂圣诞寻宝、普通版挂预购（用户 11-03）；选哪款待定", "待定", "P2 候选页：X3_12月圣诞节/P2主城套装候选_20261103.html", None, None, False),
        ("外显 · 海妖圣诞皮肤", "挂挖孔", "已定", "11-02 曾定圣诞暂不做 → 11-03 用户放回，挂挖孔", 8, 12, False),
        ("船只套装（已有功能）", "只投放", "已定", "用户 11-03：功能已做完，配置 + 美术投放即可", 8, 14, False),
    ]),
    ("阶段3 · 二期换装（9 天，12-23 ~ 12-31；v1.1 提前 3 天）", [
        ("圣诞寻宝（深海探宝圣诞版，从 P2 搬）", "🆕阶段3（v1.2 与战车抽奖对调）· 投主城特效 + 高级主城皮", "已定", "👤力总；11-18 建议照 P2 万圣 W2 版（没有免费档，$1.99/$4.99/$9.99 低档可复购，P2 ARPC $30）；不投行军皮肤；需摸底估人天", 15, 23, True),
        ("外显 · 主城特效 + 高级主城皮", "挂圣诞寻宝 · 随寻宝挪阶段3", "已定", "用户 11-03 改：原 $49.99 原阶梯皮肤礼包换成高级主城皮", 15, 23, False),
        ("主城特效系统（已有功能）", "只投放 · 随寻宝挪阶段3", "已定", "用户 11-03：功能已做完（Jira 3751 状态没更新）；圣诞投主城特效二期", 15, 23, False),
        ("外显 · 私密皮肤第二个", "挂打飞艇 · 投法待定", "已定", "用户11-19再次确认：第二个仍放打飞艇，具体投法待定", 15, 23, False),
        ("英雄皮肤换装版本", "二期换装 · 阶段3 主做项", "要开发", "👤我（linkang）；用户 11-17：按黑五至尊黑金（哈妮 103603）的表现来；需求草案 11-17 已出，待拍", 15, 23, True),
        ("新抽奖形式 ＝ 打飞艇（原样搬 P2 飞艇击落战）+ 挂一套新纪念卡", "阶段3 · 异族另按轮换窗口开", "要开发", "👤我（linkang）；服务端 12–17 + 客户端 18–27 人天；11-17 出大改方案（NIKKE 背身视角，雪橇/飞艇/礼物怪 3 版效果图），待拍", 15, 23, True),
    ]),
    ("W4 · 贬值转盘（起止待定；默认2027-01-01 ~ 01-07，7天）", [
        ("🆕贬值转盘（P2 搬）", "W4 · 阶段3之后；起止待定", "要开发", "👤张力；用户11-19改到W4；默认2027-01-01起7天至01-07，两端待定；第4包12-23封包；配套累充 / 通行证待定；未摸底", 24, 30, True),
    ]),
    ("大富翁轮换 · 普通P1 / 异族一期 / 普通P3 / 异族二期（用户11-19确认）", [
        ("大富翁 · P1 + 通行证 + 集卡册", "普通P1 · 12-10~14", "已定", "👤林康；第1包12-02封包；保留普通P1", 2, 6, True),
        ("异族·一期（B 原版完整玩法）", "替普通P2 · 12-15~19", "要开发", "👤林康；P2 21127704旧版B，28格跑圈 + 战斗循环，17–25人天；不带农场版；第2包12-09封包、12-15上；包装待定", 7, 11, True),
        ("大富翁 · P3 + 通行证 + 集卡册", "普通P3 · 12-20~24", "已定", "👤林康；第2包12-09封包；用户确认P3不顶", 12, 16, True),
        ("异族·二期（换配置 + 换包装）", "替普通P4 · 12-25~31", "要开发", "👤林康；不是纯复用；开发 / 美术项：异族二期配置 + 包装；第3包12-16封包、12-25上；具体配置与包装待设计", 17, 23, True),
    ]),
    ("贯穿 / 短窗", [
        ("纪念卡表现优化：加更高一级 + 卡里飞出的视频表现", "新纪念卡改版 · 贯穿全程", "要开发", "👤我（linkang）；用户11-19定第1包12-02封包、12-08上，贯穿12-08~12-31；海妖纪念卡和打飞艇新卡共用；具体方案与球星卡化待拍项保留", 0, 23, False),
        ("外显 · 私密皮肤第一个", "挂全程累充 · 12-08~12-31", "已定", "👤我（linkang）· 配置投放；用户11-19确认第一个为全程，第1包12-02封包、12-08上", 0, 23, False),
        ("限时抢购 · 第1次（周末）", "12-12 ~ 12-13", "已定", "", 4, 5, False),
        ("限时抢购 · 第2次（圣诞）", "12-24 ~ 12-25", "已定", "", 16, 17, False),
        ("限时抢购 · 第3次（跨年）", "12-30 ~ 12-31", "已定", "节日收在 12-31，挪前一天", 22, 23, False),
        ("节日全程累充 · 送私密皮肤", "全程 · 第一个私密皮肤投放位", "已定", "用户11-19确认第一个私密皮肤全程投放，12-08~12-31；第1包12-02封包，负责人linkang", 0, 23, False),
        ("🆕OAP 网页累充返利 · 圣诞 + 跨年", "网页买金砖累充返利，照黑五 12 档", "已定", "👤林康（配置）+ 用户（goldus3 后台启用）；用户 11-19 定加；默认窗口 12-08~2027-01-07（盖住阶段1~W4），起止待确认；照黑五：新开一套 Key 行（不改黑五 oap_topup_31~42 旧行）、Guard=2 退款追回、tgs-console 建新活动；黑五期到 12-07 08:00 结束，接得上", 0, 30, False),
        ("团购礼包（已做完）", "复用", "待定", "用户 11-03：团购礼包已做完，可进圣诞；放哪段待定", None, None, False),
        ("预购连锁礼包", "全程 · 投普通主城皮", "已定", "用户 11-03：普通主城皮走预购礼包", 0, 23, False),
        ("每日礼包", "每周一期", "已定", "", 0, 23, False),
        ("签到 2 期", "", "已定", "", 0, 23, False),
    ]),
    ("待定 / 搁置", [
        ("倒数日历 / 联盟圣诞树", "—", "待定", "", None, None, False),
        ("至尊互动（语音 + QTE 视频）· 圣诞至尊 A/B 出内容", "系统黑五已做完，圣诞只出内容", "已定", "黑五至尊层3互动 QTE 播放器（艾琳娜 104703 / 星璃 104404）：代码已在 df 并随 !5808 进 dev，四语配音 + 嘴型 11-17 实机录过；剩打包验证（json/ogg 进 x3.heroclubqte* 包）在他人手上。圣诞＝给至尊 A/B 各出脚本 + 视频 + 四语配音，随至尊挂位上线", None, None, False),
    ]),
]

# 四个方向（用户 11-03）：①搬运往大富翁付费模型靠 ②堆料到有付费空间的周 ③搬 P2 最新效果好的 ④英雄皮肤加新权益
DIRS = {"①": "搬运往大富翁付费模型靠", "②": "堆料到有付费空间的周", "③": "搬 P2 最新效果好的", "④": "英雄皮肤加新权益"}
TAG = [("异族", "①③"), ("掉落合成", "②③"), ("贬值转盘", "②③"), ("小额随机", "②③"), ("大富翁", "①"), ("圣诞寻宝", "①②③"), ("挖孔", "①②"), ("猜酒杯", "①②"), ("省省卡", "②③"), ("打飞艇", "①③"),
       ("纪念卡表现", "④"), ("英雄皮肤换装", "④"), ("新语音互动", "④"), ("战车抽奖", "②③"), ("船只套装", "②"),
       ("外显", "②"), ("主城特效系统", "②"), ("圣诞开箱", "②")]
tag_of = lambda nm: next((t for k, t in TAG if k in nm), "")
# 新单子（Jira 尚无圣诞单；省省卡/主城特效可沿用黑五单）：(单名, 给谁, 类型, 方向, 现状)
TICKETS = [
    ("【12月圣诞·搬运】打飞艇（P2 飞艇击落战）+ 新纪念卡", "👤我（linkang）", "搬运", "①③", "📦第3包 12-16（v1.1 从 12-23 提前）；用户 11-03：直接先做；服 12–17 + 客 18–27 人天；付费点改成大富翁模型（P2 原卖弹药包）"),
    ("【12月圣诞·搬运】圣诞寻宝（P2 深海探宝）", "👤力总", "搬运", "①②③", "📦第3包 12-16（v1.2 挪阶段3）；未摸底；投主城特效 + 高级主城皮"),
    ("【12月圣诞·复用】省省卡（黑五 3736 先上）", "👤力总", "复用", "②③", "📦第2包 12-09；用户 11-03：黑五就能上"),
    ("【12月圣诞·搬运】战车抽奖（P2，＝不放回抽奖）投行军皮肤", "👤力总", "搬运", "②③", "📦第2包 12-09（v1.2 挪阶段2）；P2 万圣26 战车 GACHA；需摸底估人天"),
    ("【12月圣诞·新增】纪念卡表现优化：更高一级 + 卡里飞出视频", "👤我（linkang）· 客户端 + 美术（视频）", "新增", "④", "📦第1包12-02封包、12-08上；贯穿12-08~12-31；海妖纪念卡、打飞艇新卡共用"),
    ("【12月圣诞·新增】皮肤系统·英雄皮肤换装版本", "👤我（linkang）", "新增", "④", "📦第3包 12-16（v1.1 提前）；阶段3 主做项；需求未写"),
    ("【12月圣诞·投放】主城特效二期 / 船只套装 / 主城皮肤套装（功能都已做完）", "👤我（linkang）· 配置 + 美术", "投放", "②", "主城皮选款待定（P2 候选页）；高级版挂圣诞寻宝、普通版挂预购"),
    ("【12月圣诞·复用】圣诞开箱福箱换皮", "👤我（linkang）· 配置", "复用", "②", ""),
    ("【12月圣诞·复用】挖孔 · 海妖圣诞皮肤 + 海妖纪念卡换包装", "👤我（linkang）· 配置", "复用", "①②", ""),
    ("【12月圣诞·复用】猜酒杯圣诞包装", "👤力总", "复用", "①②", "📦第1包12-02封包、12-08上；阶段1 12-08~15，与开箱一起上；优化如果赶不上，先上包装版"),
    ("【12月圣诞·新增】猜酒杯优化", "👤力总", "新增", "①②", "📦第1包12-02；随阶段1 12-08上线争取完成；优化如果赶不上，先上包装版；优化内容待定"),
    ("【12月圣诞·复用】大富翁P1 / P3 + 通行证 + 集卡册", "👤林康 · 配置", "复用", "①", "P1 12-10~14（第1包12-02）；P3 12-20~24（第2包12-09）；P2/P4改异族，不再提交普通大富翁"),
    ("【12月圣诞·复用】全程累充（送私密皮肤）", "👤我（linkang）· 配置", "复用", "②", "📦第1包12-02封包、12-08上；第一个私密皮肤贯穿12-08~12-31；单档投放，照万圣$600档参考"),
    ("【12月圣诞·复用】贯穿：预购 / 每日礼包 / 签到 / 限时抢购×3 / 最佳酒馆 / 许愿池", "👤我（linkang）· 配置", "复用", "", ""),
    ("【12月圣诞·搬运】异族·一期（B 原版完整玩法）", "👤林康", "搬运", "①③", "📦第2包12-09；12-15~19替普通P2；17–25人天；包装待想；X3NEW-4053"),
    ("【12月圣诞·开发 / 美术】异族二期配置 + 包装", "👤林康", "配置 + 美术", "①③", "📦第3包12-16（v1.1 提前）；12-25~31替普通P4；异族·二期（换配置 + 换包装），不是纯复用"),
    ("【12月圣诞·搬运】🆕小额随机转盘（投养成 + 新开 $24.99）", "👤我（linkang）", "搬运", "②③", "📦第1包 12-02；6–9 人天；X3NEW-4054；$24.99 要运营建 SKU"),
    ("【12月圣诞·搬运】🆕掉落合成", "👤力总", "搬运", "②③", "📦第2包 12-09；未摸底"),
    ("【12月圣诞·复用】🆕OAP 网页累充返利（圣诞 + 跨年）", "👤林康 · 配置 / 用户 · 后台", "复用", "②", "📦第1包 12-02；窗口默认 12-08~01-07；新 Key 行 + Guard=2；tgs-console.a3games.com 建活动"),
    ("【12月圣诞·搬运】🆕贬值转盘", "👤张力", "搬运", "②③", "📦第4包12-23；W4默认2027-01-01~01-07（起止待定）；配套累充 / 通行证待定；未摸底"),
    ("【12月圣诞·美术】海妖圣诞皮肤 / 圣诞行军皮肤（X3 现有船）/ 海妖纪念卡包装 + 新卡卡面 / 纪念卡飞出视频 / 主城特效二期 / 圣诞→新年包装", "美术", "美需", "②④", "12 月批 DDL 11-30"),
]
# 外显 / 皮肤投放总表（v1.3）：(类别, 投放物, 挂在哪, 窗口, 封包, 状态, 候选 / 备注)；状态：已定/待选/缺口
COSMETICS = [
    # (投放线, 投放物, 黑五对照（df fcccf1a7872 实查）, 圣诞挂位, 窗口, 封包, 状态, 备注)
    ("英雄A线", "传说 A", "艾琳娜传说 104702：福箱累计 4000 次保底 + 福箱奖池核心大奖", "福箱 4000 次保底 + 奖池大奖", "阶段1 12-08~15", "第1包 12-02", "已定", "人选待拍"),
    ("英雄A线", "至尊 A（带换装）", "艾琳娜至尊 104703：组件 5304711 挂福箱全服 / 本服榜，头像框 5304712 进兑换", "福箱榜 + 兑换（照黑五）", "阶段1 12-08~15", "第1包 12-02", "提案", "换装 12-23 才上线：至尊先发，换装后开"),
    ("英雄A线", "私密 #1", "艾琳娜私密 104704：独立节日总累充 $800（AO100657）", "全程累充", "全程 12-08~31", "第1包 12-02", "已定", "和传说 A 同一英雄，追完传说追私密"),
    ("英雄B线", "传说 B", "星璃传说 104403：老虎机累计积分 3000 档 + 老虎机奖池", "打飞艇累计 + 奖池", "阶段3 12-23~31", "第3包 12-16", "提案", "黑五新抽奖（老虎机）挂英雄B线 ⇒ 圣诞新抽奖（打飞艇）同样挂"),
    ("英雄B线", "至尊 B（带换装）", "星璃至尊 104404：组件 5304411 挂老虎机榜，头像框 5304412 进老虎机兑换", "打飞艇榜 + 兑换", "阶段3 12-23~31", "第3包 12-16", "提案", "和换装系统同包上线，正好对齐"),
    ("英雄B线", "私密 #2", "星璃私密 104405：老虎机累计高档", "打飞艇累计高档", "阶段3 12-23~31", "第3包 12-16", "已定", "原「打飞艇私密投法待定」⇒按黑五老虎机做法"),
    ("换装 / 染色", "至尊圣诞装扮直购", "哈妮黑金 103603：独立直购礼包 $49.99（AO106153）", "换装系统上线后直购", "阶段3 12-23~31", "第3包 12-16", "提案", "对应方向④新权益；只卖给已有至尊 A/B 的人（需求草案提过）"),
    ("海妖线", "海妖圣诞皮 + 海妖纪念卡", "海妖二期皮：挖孔 + 深渊加冕阶段奖 / 排行橱窗；拼图纪念卡 111", "挖孔 + 阶段奖 + 拼图", "阶段2 12-16~20", "第2包 12-09", "已定", "人选：阿斯忒里亚 / 提亚马特二选一"),
    ("返场线", "返场皮肤阶梯礼包 ×2", "两套返场皮阶梯礼包（3767 · AO106111/106112）", "建议挂 W4 贬值转盘期 或 阶段2", "待定", "—", "缺口", "黑五有、圣诞还没排；返场哪两款待选"),
    ("纪念卡线", "大富翁 4 期各期卡", "黑五大富翁 4 期各挂一位英雄纪念卡（艾琳娜 / 克里斯塔尔 / 爱莉希雅 / 星璃）", "普通P1 / 异族一期 / 普通P3 / 异族二期", "12-10~31", "第1/2/3包", "缺口", "4 期挂哪 4 位英雄没定；建议 P1 配英雄A、异族二期配英雄B，和主线呼应"),
    ("纪念卡线", "打飞艇新卡组 + 集卡册", "黑五鉴藏册（集卡册搬运）+ 黑金皮肤礼包", "打飞艇 + 集卡册×纪念卡球星卡化", "阶段3 / 全程", "第1/3包", "待选", "球星卡化 5 件事待拍"),
    ("行军线", "圣诞行军船", "黑金至尊号船皮 + 航迹 + 表情：省省卡", "战车抽奖大奖", "阶段2 12-16~22", "第2包 12-09", "已定", "船基架待选；航迹 / 船只套装配不配待定"),
    ("主城线", "高级主城皮 + 主城特效二期", "黑五主城特效只投放（款式位置待核）", "圣诞寻宝", "阶段3 12-23~31", "第3包 12-16", "已定", "主城皮选款待定"),
    ("主城线", "普通主城皮", "预购连锁投本期主城皮（3794 · AO106911）", "预购礼包", "全程", "第1包 12-02", "已定", "照黑五"),
    ("散投线", "门头三件套", "感恩节黑金门头：拜访礼包", "拜访礼包（复用现网「圣诞庆典」门头）", "全程", "第1包 12-02", "提案", "照黑五挂拜访礼包"),
    ("散投线", "头像框 / 头衔 / 表情", "至尊头像框 + 头衔随至尊组件；表情随省省卡 / 大富翁通行证", "随至尊 A/B 组件 + 通行证", "—", "—", "提案", "额外散投数量不新增"),
    ("玩法大奖", "猜酒杯 / 掉落合成 / 贬值转盘 / 异族", "黑五同类：猜酒杯段无外显大奖", "投养成为主", "—", "—", "提案", "外显集中在福箱 / 打飞艇 / 挖孔三条主线，这几个玩法不另配外显"),
]
CS = {"已定": "ok", "待选": "warn", "提案": "pend", "缺口": "miss"}
COSHTML = "".join(f"<tr><td style='padding:6px 10px;white-space:nowrap'><b>{html.escape(a)}</b></td><td style='padding:0 8px'>{html.escape(b)}</td><td class='note' style='max-width:300px'>{html.escape(c)}</td><td style='padding:0 8px'><b>{html.escape(d)}</b></td><td style='padding:0 8px;white-space:nowrap'>{html.escape(e)}</td><td style='padding:0 8px;white-space:nowrap'>{html.escape(f)}</td><td style='padding:0 8px'><span class='tag {CS[g]}'>{g}</span></td><td class='note'>{html.escape(h)}</td></tr>" for a, b, c, d, e, f, g, h in COSMETICS)
segof = lambda d: next(c for a, b, c in SEG if a <= d <= b)
day = lambda i: D0 + datetime.timedelta(i)
head = "".join('<th class="d %s%s">D%d<br><span>%s%s</span></th>' % (
    segof(i), " today" if day(i) in HL else "", i, f"{day(i).month}-{day(i).day}", "<br>" + HL[day(i)] if day(i) in HL else "")
    for i in range(DAYS))
body = []; cnt = {k: 0 for k in ST}; strong = [0] * DAYS
for title, rows in SECTIONS:
    body.append('<tr class="sec"><td colspan="%d">%s</td></tr>' % (DAYS + 3, html.escape(title)))
    for nm, sub, st, note, a, b, deep in rows:
        cnt[st] += 1
        win = f"{day(a).month}-{day(a).day} ~ {day(b).month}-{day(b).day}" if a is not None else "时间未定"
        cells = []
        for i in range(DAYS):
            on = a is not None and a <= i <= b
            if on and deep: strong[i] += 1
            cells.append('<td class="c %s">%s</td>' % (segof(i), '<i class="bar %s"></i>' % ST[st] if on else ""))
        body.append('<tr><td class="n"><b>%s</b>%s<small>%s · %s</small></td><td class="st"><span class="tag %s">%s</span></td><td class="note">%s</td>%s</tr>' % (
            html.escape(nm), (' <span class="dir">%s</span>' % tag_of(nm)) if tag_of(nm) else '', html.escape(sub), win, ST[st], st, html.escape(note), "".join(cells)))
body.append('<tr class="sec"><td colspan="3">每天同时开的深度坑数（主节目标 ≥2；W4配套待定）</td>%s</tr>' % "".join(
    '<td class="c %s" style="text-align:center;font-weight:700;color:%s">%d</td>' % (segof(i), "var(--mut)" if i>=24 else ("var(--miss)" if strong[i] < 2 else "var(--ok)"), strong[i]) for i in range(DAYS)))

ASK = ["🆕v1.1 代价：阶段3 提前 3 天，打飞艇（30–44 人天）、英雄换装、圣诞寻宝（v1.2 挪来）的封包从 12-23 提前到 12-16，少一周开发",
       "🆕挖孔仍是 12-16~20（5 天），阶段2 现在 7 天，要不要拉满到 12-22",
       "异族一期包装待定；异族二期必须换配置 + 换包装（负责人林康，第3包12-16），具体内容待设计；P2/P4替换已定，不再待拍",
       "W4贬值转盘起止待定，默认2027-01-01~01-07；是否配套累充 / 通行证待定；负责人张力",
       "阶段3有圣诞寻宝、打飞艇和英雄换装（v1.2），并与异族二期重叠；贬值转盘已移W4",
       "🆕林康这条线：打飞艇 30–44 + 异族 17–25 + 小额转盘 6–9 人天，再加上换装、纪念卡和全部复用配置，程序谁写、并行几条线",
       "🆕$24.99 新价位今天就要找运营提（iOS 提审），赶不上就先隐藏这一档；异族包装最好下周前定（赶 11-30 美术开单）",
       "待拍方案：打飞艇大改（NIKKE 视角）、英雄换装草案、纪念卡 v5、集卡册×纪念卡球星卡化、圣诞皮肤与纪念卡人设",
       "主城皮选哪款（高级版挂圣诞寻宝、普通版挂预购）；打飞艇里那个私密皮肤怎么投",
       "省省卡开到哪天：只开阶段2，还是一直开到 12-31",
       "圣诞寻宝、战车抽奖还没摸底，人天未估",
       "大R 有 36% 节日花不到 $100（P2 17%），目前没有专门拉这批人的入口"]
# 分工表（用户 11-03）：(谁, 类型, 项, 封包, 上线, 现状)
OWNERS = [
    ("我（linkang）", "开发", "纪念卡表现优化（更高一级 + 卡里飞出视频）", "第1包 12-02", "12-08~12-31（全程）", "用户11-19提前；未估，视频要美术"),
    ("我（linkang）", "开发", "打飞艇（P2 飞艇击落战）+ 新纪念卡", "第3包 12-16", "12-23", "已摸底：服 12–17 + 客 18–27 人天"),
    ("我（linkang）", "开发", "皮肤系统 · 英雄皮肤换装版本", "第3包 12-16", "12-23", "未估；需求未写"),
    ("我（linkang）", "复用", "福箱 + 通行证、最佳酒馆、许愿池", "第1包 12-02", "12-08", "配置换皮"),
    ("我（linkang）", "复用", "全程累充、预购（普通主城皮）、每日、签到、限时抢购 ×3", "第1包 12-02（后续期随包）", "12-08~12-31", "配置换皮；不自动延长到W4"),
    ("林康", "复用", "普通大富翁P1 / P3 + 通行证 + 集卡册", "P1第1包12-02 / P3第2包12-09", "P1 12-10~14 / P3 12-20~24", "P2/P4改异族；P3不顶"),
    ("我（linkang）", "复用", "私密皮肤第一个 · 挂全程累充", "第1包 12-02", "12-08~12-31（全程）", "用户11-19确认全程投放"),
    ("我（linkang）", "复用", "挖孔 · 海妖圣诞皮 + 海妖纪念卡", "第2包 12-09", "12-16", "配置换皮"),
    ("我（linkang）", "复用", "主城特效二期 / 船只套装 / 主城皮投放", "第2包 12-09", "12-16", "功能已有，只投放"),
    ("力总", "搬运", "圣诞寻宝（P2 深海探宝）", "第3包 12-16", "12-23", "未摸底；v1.2 挪阶段3"),
    ("力总", "复用", "省省卡（黑五先上）", "第2包 12-09", "12-16", "黑五就能上，圣诞复用"),
    ("力总", "复用+开发", "猜酒杯圣诞包装 + 优化", "第1包 12-02", "12-08~12-15（阶段1）", "优化如果赶不上，先上包装版；优化内容待定"),
    ("力总", "搬运", "战车抽奖（＝不放回抽奖）+ 行军皮", "第2包 12-09", "12-16", "未摸底；v1.2 挪阶段2"),
    ("我（linkang）", "🆕搬运", "小额随机转盘（投养成 + 新开 $24.99）", "第1包 12-02", "12-08", "已摸底：6–9 人天"),
    ("林康", "🆕搬运", "异族·一期（B 原版完整玩法）", "第2包 12-09", "12-15~12-19", "替普通P2；17–25人天；包装待想"),
    ("林康", "开发 / 美术", "异族二期配置 + 包装", "第3包 12-16", "12-25~12-31", "异族·二期（换配置 + 换包装）；替普通P4，不是纯复用"),
    ("力总", "🆕搬运", "掉落合成", "第2包 12-09", "12-16", "未摸底"),
    ("林康", "🆕复用", "OAP 网页累充返利（圣诞 + 跨年）", "第1包 12-02（配置热更）", "12-08~01-07（默认）", "照黑五：新 Key 行 + Guard=2；goldus3 后台用户启用"),
    ("张力", "🆕搬运", "贬值转盘", "第4包 12-23", "W4：默认01-01~01-07（起止待定）", "未摸底；配套累充 / 通行证待定"),
]
# 各包 DDL（从 OWNERS 自动按封包分组）；力总的行加粗
import collections
_PK = collections.OrderedDict()
for _o in OWNERS:
    for _seg in _o[3].split(" / "):
        _key = next((k for k in ("第1包", "第2包", "第3包", "第4包") if k in _seg), "其他")
        _PK.setdefault(_key, []).append(_o)
_PKMETA = {"第1包": ("12-02（三）", "12-08 起"), "第2包": ("12-09（三）", "12-15 / 12-16"), "第3包": ("12-16（三）", "12-23 / 12-25"), "第4包": ("12-23（三）", "W4 默认 01-01")}
def _ddl_rows():
    out = []
    for k, rows in sorted(_PK.items()):
        seal, live = _PKMETA.get(k, ("—", "—"))
        out.append(f"<tr class='sec'><td colspan='5'>📦 {k} · 封包 {seal} · 上线 {live}</td></tr>")
        seen = set()
        for who, typ, item, pk, on, st in rows:
            if item in seen: continue
            seen.add(item)
            hot = "力总" in who or "张力" in who
            w = "<b style='color:var(--miss)'>" + html.escape(who) + "</b>" if hot else html.escape(who)
            out.append(f"<tr><td style='padding:6px 10px;white-space:nowrap'>{w}</td><td style='padding:0 8px'>{html.escape(item)}</td><td style='padding:0 8px;white-space:nowrap'>{html.escape(on)}</td><td style='padding:0 8px;white-space:nowrap'>{html.escape(typ)}</td><td class='note'>{html.escape(st)}</td></tr>")
    return "".join(out)
DDLHTML = _ddl_rows()
OWNHTML = "".join(f"<tr><td style='padding:6px 10px;white-space:nowrap'><b>{html.escape(a)}</b></td><td style='padding:0 8px;white-space:nowrap'>{b}</td><td style='padding:0 8px'>{html.escape(c)}</td><td style='padding:0 8px;white-space:nowrap'>{html.escape(d)}</td><td style='padding:0 8px;white-space:nowrap'>{html.escape(e)}</td><td class='note'>{html.escape(f)}</td></tr>" for a, b, c, d, e, f in OWNERS)
def _cov(d):
    rows = [nm for _, rs in SECTIONS for nm, *_ in rs if d in tag_of(nm)]
    return f"<li><b>{d} {DIRS[d]}</b>：{'、'.join(html.escape(x) for x in rows) if rows else '<span style=\'color:var(--miss)\'>没有</span>'}</li>"
DIRHTML = "".join(_cov(d) for d in DIRS)
TKHTML = "".join(f"<tr><td style='padding:6px 10px'>{html.escape(a)}</td><td style='padding:0 8px'>{html.escape(b)}</td><td style='padding:0 8px;white-space:nowrap'>{c}</td><td style='padding:0 8px'><span class='dir'>{d}</span></td><td class='note'>{html.escape(e)}</td></tr>" for a, b, c, d, e in TICKETS)
CHANGEHTML = "".join(f"<li>{html.escape(change)}</li>" for change in CHANGES)
page = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>圣诞排期总览</title><style>:root{{--bg:#fbfaf7;--fg:#1d1b18;--mut:#6b665e;--line:#e6e1d8;--s1:#eef6ee;--s2:#fff3e3;--s3:#fdeceb;--s4:#e9f1ff;--ok:#2f8f5b;--warn:#d08a17;--miss:#c9382f;--pend:#7a7f8a;--card:#fff}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#18261b;--s2:#2b2216;--s3:#2d1a1a;--s4:#16222f;--card:#1e1d23}}}}
:root[data-theme="dark"]{{--bg:#16151a;--fg:#ece8e1;--mut:#9a948a;--line:#2c2a31;--s1:#18261b;--s2:#2b2216;--s3:#2d1a1a;--s4:#16222f;--card:#1e1d23}}
body{{margin:0;padding:24px 16px;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,"Microsoft YaHei",sans-serif}}
h1{{font-size:22px;margin:0 0 4px}}.sub{{color:var(--mut);margin-bottom:16px}}
.cards{{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:16px}}.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px;min-width:90px}}.card b{{font-size:22px;display:block}}
.gaps{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--warn);border-radius:10px;padding:10px 16px;margin-bottom:18px}}.gaps ul{{margin:6px 0 0;padding-left:18px}}
.wrap{{overflow-x:auto;border:1px solid var(--line);border-radius:10px;background:var(--card)}}
.gantt{{min-width:1900px}}th.s5,td.s5{{background:#eee8fa}}@media(prefers-color-scheme:dark){{th.s5,td.s5{{background:#251d35}}}}
table{{border-collapse:collapse;min-width:1500px;width:100%}}th,td{{border-bottom:1px solid var(--line)}}
th{{font-weight:600;font-size:12px;padding:6px 2px;position:sticky;top:0;background:var(--card)}}th.d span{{color:var(--mut);font-weight:400}}
th.s1,td.s1{{background:var(--s1)}}th.s2,td.s2{{background:var(--s2)}}th.s3,td.s3{{background:var(--s3)}}th.s4,td.s4{{background:var(--s4)}}th.s0,td.s0{{background:#eeeeee}}th.today{{outline:2px solid var(--miss)}}
td.n{{padding:6px 10px;min-width:240px;position:sticky;left:0;background:var(--card);z-index:1}}td.n small{{display:block;color:var(--mut)}}
td.st{{padding:0 6px;white-space:nowrap}}td.note{{padding:0 8px;color:var(--mut);font-size:12px;min-width:220px;max-width:320px}}
td.c{{width:34px;padding:0;position:relative;height:34px}}.bar{{position:absolute;left:0;right:0;top:11px;height:12px}}
.bar.ok{{background:var(--ok)}}.bar.warn{{background:var(--warn)}}.bar.miss{{background:repeating-linear-gradient(45deg,var(--miss) 0 6px,transparent 6px 10px)}}.bar.pend{{background:var(--pend);opacity:.6}}
tr.sec td{{background:var(--bg);font-weight:700;padding:8px 10px}}
.tag{{font-size:12px;padding:1px 7px;border-radius:9px;color:#fff}}.tag.ok{{background:var(--ok)}}.tag.warn{{background:var(--warn)}}.tag.miss{{background:var(--miss)}}.tag.pend{{background:var(--pend)}}.dir{{font-size:11px;color:#1c5cab;background:#e9f1ff;border-radius:6px;padding:0 5px;margin-left:4px;white-space:nowrap}}</style></head><body>
<h1>X3 圣诞节排期总览（计划版 {VER}）</h1>
<div class="gaps" style="border-left-color:var(--ok)"><b>本次改动 · v1.2（11-19最新用户决定）</b><ul>{CHANGEHTML}</ul></div>
<div class="sub">轮换已定：普通P1 12-10~14 → 异族一期12-15~19 → 普通P3 12-20~24 → 异族·二期（换配置 + 换包装）12-25~31。<br>阶段1 开箱 + 猜酒杯 + 小额随机转盘（12-08~15）· 阶段2 战车抽奖 + 挖孔海妖 + 掉落合成（12-16~22，7 天）· 阶段3 圣诞寻宝 + 打飞艇 + 英雄换装（12-23~31，9 天）· W4 贬值转盘（默认2027-01-01~01-07，起止待定）<br>保留v0.9：猜酒杯第1包、优化如果赶不上先上包装版；私密皮肤第一个与纪念卡改版贯穿12-08~12-31，不自动延长到W4。<br>📦 第1包 <b>12-02</b>：开箱/猜酒杯/小额转盘 + 普通大富翁P1及全程项（纪念卡改版/私密累充等），12-08起上。<br>📦 第2包 <b>12-09</b>：异族一期（12-15上）、普通大富翁P3（12-20上）、战车抽奖/挖孔海妖/掉落合成/省省卡（12-16起上）。<br>📦 第3包 <b>12-16</b>（v1.1 从 12-23 提前）：阶段3 圣诞寻宝/打飞艇/英雄换装（12-23上）+ 异族二期配置 + 包装（负责人林康，12-25上）。<br>📦 第4包 <b>12-23</b>：W4 贬值转盘（上线日期待定）。美术DDL 11-30。<br>
排法：用户 11-03 四个方向——①搬运往大富翁付费模型靠 ②堆料到有付费空间的周 ③搬 P2 最新效果好的 ④英雄皮肤加新权益；每行名字后的蓝色小标＝对应方向 ｜ 唯一入口：KB\\产出-数值设计\\X3_12月圣诞节\\_目录说明.md</div>
<h2 style="font-size:18px;margin:18px 0 8px">各包 DDL（按封包日；红字＝力总）</h2>
<div class="gaps" style="border-left-color:var(--miss)"><b>共用节点</b><ul><li><b>11-30</b> 美术开单截止：所有新出图（含力总各项包装）在这之前定画什么</li><li><b>$24.99</b> 新价位尽早找运营（iOS 要提审）</li><li>力总 6 项里 <b>4 项未摸底</b>（战车抽奖、掉落合成、圣诞寻宝、贬值转盘）；战车抽奖 + 掉落合成要赶第 2 包 12-09，建议 <b>11-21（五）</b>前出摸底和人天</li><li>猜酒杯从 12-21 提前到 12-08 上：优化赶不上就先上包装版</li></ul></div>
<div class="wrap" style="margin-bottom:18px"><table style="min-width:900px"><thead><tr><th style="text-align:left;padding:6px 10px">谁</th><th style="text-align:left">项</th><th>上线</th><th>类型</th><th style="text-align:left">现状</th></tr></thead><tbody>{DDLHTML}</tbody></table></div>
<div class="cards">{"".join(f'<div class="card"><b>{cnt[k]}</b>{k}</div>' for k in ST)}</div>
<div class="gaps" style="border-left-color:var(--ok)"><b>四个方向（用户 11-03）· 目标：大R 从 $100–400 推到 $300–800，超R 不停在 $300 以下</b><ul>{DIRHTML}</ul></div><div class="gaps"><b>要先定的</b><ul>{"".join(f"<li>{html.escape(x)}</li>" for x in ASK)}</ul></div>
<div class="wrap"><table class="gantt"><thead><tr><th style="text-align:left;padding-left:10px">活动</th><th>状态</th><th>说明</th>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>
<div class="gaps" style="border-left-color:var(--ok);margin-top:22px"><b>黑五实际怎么投（df fcccf1a7872 逐行查）：一个英雄一条「传说 → 至尊 → 私密」，挂在一个深度玩法上</b><ul>
<li><b>艾琳娜 → 福箱</b>：传说＝4000 次保底 + 奖池大奖；至尊组件＝福箱全服 / 本服榜，头像框进兑换；私密＝独立总累充 $800</li>
<li><b>星璃 → 老虎机（当期新抽奖）</b>：传说＝老虎机累计 3000 积分档 + 奖池；至尊组件＝老虎机榜，头像框进老虎机兑换；私密＝老虎机累计档</li>
<li><b>另外</b>：哈妮黑金染色独立直购 $49.99</li></ul>
<b>圣诞照套</b>：英雄A线挂福箱 + 全程累充（阶段1 起）；英雄B线挂打飞艇（阶段3，和换装系统同包，至尊 B 带换装正好对上；至尊 A 阶段1 先发、换装 12-23 才能用）；至尊圣诞装扮直购对标哈妮黑金。<br>
<b>还缺</b>：①返场皮阶梯礼包（黑五两套，圣诞未排，建议 W4 或阶段2）②大富翁 4 期各挂哪位英雄的卡（建议 P1 配英雄A、异族二期配英雄B）。<br><span style="color:var(--mut)">返场礼包、大富翁纪念卡两行的黑五对照取自 KB 总览文档，未在配置里核；其余黑五对照均在 df 配置逐行查过。</span></div>
<h2 style="font-size:18px;margin:12px 0 8px">外显 / 皮肤投放线（v1.5 · 照黑五：一个英雄一条「传说→至尊→私密」挂一个深度玩法）</h2><div class="wrap"><table style="min-width:1300px"><thead><tr><th style="text-align:left;padding:6px 10px">投放线</th><th style="text-align:left">投放物</th><th style="text-align:left">黑五对照（df 实查）</th><th style="text-align:left">圣诞挂位</th><th>窗口</th><th>封包</th><th>状态</th><th style="text-align:left">备注</th></tr></thead><tbody>{COSHTML}</tbody></table></div>
<h2 style="font-size:18px;margin:22px 0 8px">开发 / 美术分工表（同步至11-19最新用户决定）</h2><div class="wrap"><table style="min-width:900px"><thead><tr><th style="text-align:left;padding:6px 10px">谁</th><th>类型</th><th style="text-align:left">项</th><th>封包</th><th>上线</th><th style="text-align:left">现状</th></tr></thead><tbody>{OWNHTML}</tbody></table></div>
<h2 style="font-size:18px;margin:22px 0 8px">新单子清单（草稿，Jira 尚无圣诞单；未建单）</h2><div class="wrap"><table style="min-width:900px"><thead><tr><th style="text-align:left;padding:6px 10px">单名</th><th>给谁</th><th>类型</th><th>方向</th><th style="text-align:left">现状</th></tr></thead><tbody>{TKHTML}</tbody></table></div>
<p class="sub">计划版：条形按排期计划画，实际开关时间以 iGame 提单为准。绿＝已定 · 黄＝建议（待拍）· 红斜纹＝要开发 · 灰＝待定。</p></body></html>"""
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), f"圣诞排期总览_{OUT_DATE}.html")
open(out, "w", encoding="utf-8").write(page)
print(out, cnt, "每天深度坑:", strong)
if "--no-open" not in os.sys.argv:
    webbrowser.open(out)
