# X3 节日皮肤投放盘点 · 页面生成（v2，12-10）
# 用法：先跑 collect.py 产出 data.json（+ demo/img），再跑本脚本 → demo/index.html（模板 template.html）
# 每个节日只需要改下面这几张手写表（HERO_ROWS / OTHER_ROWS / PLAN_ROWS / OUTLETS / TODO / CHANGES / HERO_NAME）
import json, os, re, subprocess, datetime, io
HERE = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(HERE, 'data.json'), encoding='utf-8'))
H = {h['id']: h for h in D['heroes']}
O = {o['id']: o for o in D['others']}
PREV = os.path.join(HERE, 'data_1209.json')   # 上一份快照，用来自动比对

def regatta_img():
    out = os.path.join(HERE, 'demo', 'img', 'regatta_xmas3.webp')
    if os.path.exists(out): return 'img/regatta_xmas3.webp'
    try:
        txt = subprocess.run(['git', '-C', 'C:/x3-project', 'grep', '-h', '-A1', 'key: DK_img_Activity_regatta_ship_xmas_3',
                              'origin/dev_festival', '--', 'client/Assets/Res/Config/DisplayKey/'], capture_output=True).stdout.decode()
        p = re.search(r'objPath: (.+)', txt).group(1).strip()
        data = subprocess.run(['git', '-C', 'C:/x3-project', 'show', f'origin/dev_festival:client/{p}'], capture_output=True).stdout
        if data.startswith(b'version https://git-lfs'):
            data = subprocess.run(['git', '-C', 'C:/x3-project', 'lfs', 'smudge'], input=data, capture_output=True).stdout
        from PIL import Image
        im = Image.open(io.BytesIO(data)); im.thumbnail((300, 300)); im.save(out, 'WEBP', quality=82)
        return 'img/regatta_xmas3.webp'
    except Exception as e:
        print('regatta img fail', e); return None

LIVE, PEND, PLAN, CANCEL = 'live', 'pending', 'planned', 'cancel'
PLAY = 'play'  # 只上时间轴的玩法档期（本身不投皮肤）

# (id, 品类, 状态, 阶段, 投放口, 备注)
HERO_ROWS = [
 ('101706', '传说', LIVE, '第1周 12-14~20', '圣诞福箱 10072142：4000 次必得（ActvCrafting 1041）', ''),
 ('101707', '至尊', LIVE, '第1周 12-14~20', '福箱全服积分榜 103812 第 1~20 名：发皮肤组件 5301711、头像框 5301712、铭牌 82146，三件集齐解锁', '榜单备注还写着「福箱(艾琳娜)」，只是备注没改，不影响功能'),
 ('101708', '至尊换装', LIVE, '第1周 12-14~20', '福箱榜第 1~10 名附赠（红金）', 'MR !6471'),
 ('101709', '至尊换装', LIVE, '第1周 12-14~20', '福箱榜第 1~3 名附赠（黑金）', 'MR !6471'),
 ('101710', '传说换装', LIVE, '全程 12-14~01-03', '圣诞挚礼 10072147：累充 $800 大奖', '12-01 定，用来替代私密皮；不做直购'),
 ('102103', '传说（新）', LIVE, '阶段2 第2包', '圣诞礼物工坊「精灵特权」档3 $49.99（Pack 4905054）', '12-08 新做，带俱乐部共饮/耳语互动'),
 ('104305', '史诗换装', LIVE, '直购位 · 时间待定', '$49.99 换装礼包 Pack 2081008 / 直购位 AO 106154', '目前唯一带换装过场视频的配色；AO 的上线时间还没定'),
 ('104010', '传说换装', PEND, '直购位 · 时间待定', '$49.99 换装礼包 Pack 2081012 / 直购位 AO 106156', '⚠ HeroSkinChroma 缺 104006/104010 两行：玩家买了之后，在换装珠里看不到这套配色。12-08 快照记为「暂存待恢复」'),
 ('104006', '传说', PEND, '第3周 12-28~01-03（计划）', '原计划挂打飞艇；df 里没有任何产出口', 'ShowReq 是 actvstart Id=0，处于隐藏状态，要等打飞艇的 AO 号定了再改'),
 ('104007', '至尊', PEND, '第3周 12-28~01-03（计划）', '原计划挂打飞艇榜；组件 5304011/5304012/82072 都没有发放口', '打飞艇策划案 v0.1 还有 5 项待拍；若 12-14 晚仍没跑通，改投第 4 包'),
 ('104008', '至尊换装', PEND, '阶段3（计划）', '没有发放口（照福箱的做法，应挂打飞艇榜前 N 名）', ''),
 ('104009', '至尊换装', PEND, '阶段3（计划）', '没有发放口', ''),
 ('104504', '史诗换装', PEND, '未排', '只入库了 HeroSkin、Item 和资源：没有礼包，也没有 HeroSkinChroma 行', '12-01 方案「返场 5 套与阶梯礼包穿插」还在等定'),
 ('104206', '史诗换装', PEND, '未排', '同上：没有礼包，也没有 Chroma 行', ''),
 ('103003', '传说换装', PEND, '未排', '同上：没有礼包，也没有 Chroma 行', '原皮 103001 糖杖小红帽'),
 ('103004', '传说换装', PEND, '未排', '同上：没有礼包，也没有 Chroma 行', '原皮 103001 糖杖小红帽'),
 ('103001', '传说（返场原皮）', PLAN, '第2周 12-21~27（计划）', '老阶梯链 ChainPack 643（2020004~09）还在，但 26 圣诞没有新开 AO 挂返场阶梯', 'v1.13 定的是「圣诞阶梯×2」中的老款'),
]
OTHER_ROWS = [
 ('40020303', LIVE, '阶段2 挖孔', '极光星海加冕跨服榜 2108 第 1~20 名永久，第 21~50 名 7 天', ''),
 ('40020302', LIVE, '阶段2 挖孔', '极光星海阶段奖：680 分 7 天 / 1350 分永久', ''),
 ('10263', LIVE, '阶段2 挖孔', '加冕榜前 20 + 1350 分阶段奖', '阿斯忒里亚头像框'),
 ('3049', LIVE, '阶段2 挖孔', '极光星海 1350 分阶段奖（永久）', ''),
 ('48', LIVE, '阶段2 星辉礼堡', '星辉礼堡（战车抽奖）大奖：Tier5 IsGrand', ''),
 ('3048', LIVE, '阶段2 星辉礼堡', '星辉礼堡奖池 Tier4（永久版）', '3d~30d 时效版道具 15773~15776 没有挂任何产出'),
 ('13871006', LIVE, '阶段2 礼物工坊', '礼物工坊成就礼包第 8 档 $99.99（Pack 4905031）', '12-09 从白天鹅彩舟换成这个'),
 ('1046', LIVE, '阶段2 礼物工坊', '礼物工坊「工坊之星」世界榜前 20', '炫彩'),
 ('1047', LIVE, '阶段2 礼物工坊', '礼物工坊图鉴首次合成 Lv.23', '橙'),
 ('1045', LIVE, '阶段1 预购', '圣诞预购 D0 $99.99（Pack 5826537）', '新做'),
 ('10261', LIVE, '阶段1 福箱', '赛米拉至尊组件（福箱榜、集市兑换）', ''),
 ('49', PEND, '未排', '12-07 重做后入库（发条玩具舰→企鹅），没有任何产出口', ''),
 ('50', PEND, '未排', '原挂礼物工坊成就礼包第 8 档，12-09 被主城特效替下，现在没有产出口', ''),
 ('10262', PEND, '阶段3（计划）', '爱莉希雅至尊组件，跟着打飞艇走', ''),
 ('3002', LIVE, '往期复用', '礼物工坊姜饼兑换铺 22005005', '老资源'),
 ('10009', LIVE, '往期复用', '礼物工坊姜饼兑换铺 22005030', '老资源'),
 ('1005', LIVE, '往期复用', '常驻商店 1401/1402', '老资源'),
]
PLAN_ROWS = [
 ('新圣诞阶梯皮 · 琥珀', PLAN, '11-20 定「新返场圣诞皮改琥珀」，和老糖杖小红帽一起作圣诞阶梯×2（阶段2 12-16~22）', 'HeroSkin 里没有琥珀的圣诞行，也没出效果图；阶段2 已经很近，基本赶不上'),
 ('返场阶梯礼包 ×2（糖杖小红帽 + 新皮）', PLAN, 'v1.11/v1.13 定挂阶段2、随第2包 12-09 封包', 'df 里没有 26 圣诞的阶梯 AO；12-01「返场 5 套与阶梯穿插」的方案也还没定'),
 ('打飞艇（爱莉希雅整套的唯一出口）', PLAN, '阶段3 主抽奖 12-23~31，第3包 12-16 封包', '截至 12-10 11:17，df 里仍然没有任何提交；策划案 v0.1 有 5 项待拍。它不上，爱莉希雅 4 套皮肤 + 永冬霜环就全部压仓'),
 ('高级主城皮 + 主城特效（原挂圣诞寻宝）', PLAN, '11-19 挪到阶段3 圣诞寻宝', '12-08 圣诞寻宝延后，这两项的投放位还没重新挂（礼物工坊已经接走了一个主城特效「雪花圆舞曲」）'),
 ('普通染色：露娜 / 夜玫瑰 / 弗莱彻 ×2 的直购', PLAN, '11-26 规划：1~2 款 $49.99 / $19.99~29.99 分档测试', '只有凌霜上了直购位。另外 4 套资源都在，缺的是 Chroma 行、礼包和 AO'),
 ('换装过场视频（TransitionVideoDK）', PLAN, '规划：每款染色都裁一段 3~4s 的过场视频', '只有凌霜 104305 配了；其余换装行留空，切换时会直接切成 SBS'),
 ('私密皮 ×2（全程累充 + 打飞艇）', CANCEL, '11-03 规划', '12-01 定「本期把私密皮干掉」，累充改送赛米拉酒红蔷薇'),
 ('赛米拉圣诞私密皮（新做）', CANCEL, '12-01 派单', '同日晚间被上一条覆盖，派单作废'),
]
# 投放口甘特：(名称, 开始, 结束, 状态, [资源 id], 说明)；None = 时间待定
# 时间轴行名 → 外链（demo / 策划案），可选
OUTLET_LINK = {'打飞艇 · NIKKE 版': 'https://demo.tap4fun.com/x3_xmas_cannon_nikke_v8_c2f88a37/'}

# 进包：第N包 → 封包日（上线 = 下一阶段开局）。来源：_目录说明 11-19 v1.1 / 12-08 进包快照
PACK_SEAL = {1: '12-02', 2: '12-09', 3: '12-16', 4: '12-23'}
# 时间轴行名前缀 → 第几包（没列的 = 不涉及进包）
OUTLET_PACK = [('福箱通行证', 1), ('圣诞珍宝集市', 1), ('圣诞酒馆', 1), ('许愿池', 1), ('圣诞倒数日历', 1), ('圣诞累充', 1), ('圣诞每日礼包', 1), ('限时抢购', 1),
               ('圣诞福箱', 1), ('圣诞预购', 1), ('圣诞挚礼', 1), ('远航赛', 2), ('挖孔', 2), ('星辉礼堡', 2),
               ('圣诞礼物工坊', 2), ('返场阶梯', 2), ('打飞艇', 3), ('圣诞猜酒杯', 3),
               ('普通大富翁 P2', 2), ('普通大富翁 P3', 3), ('普通大富翁', 1), ('异族大富翁', 3), ('换装直购位', 3), ('贬值转盘', 4), ('钓鱼大师', 4)]


def pack_of(name):
    for pre, k in OUTLET_PACK:
        if name.startswith(pre):
            return k
    return 0


OUTLETS = [
 ('第 1 周 · 12-14 ~ 12-20',),
 ('圣诞福箱 · 积分榜', '12-14', '12-20', LIVE, ['101706', '101707', '101708', '101709', '10261'], 'AO 10072142 · 4000 次必得传说；榜 1~20 至尊组件 · 原 12-08~15'),
 ('福箱通行证', '12-14', '12-20', LIVE, [], 'AO 10072143 · 随福箱'),
 ('圣诞珍宝集市', '12-14', '12-20', LIVE, [], 'AO 10072144'),
 ('圣诞酒馆（7 天）', '12-14', '12-20', LIVE, [], 'AO 10072145 · 7 阶段各 1 天'),
 ('许愿池', '12-14', '12-20', LIVE, [], 'AO 10072146'),
 ('圣诞倒数日历（7 天签到）', '12-14', '12-20', LIVE, [], 'AO 10072151 · 第 7 天钥匙 ×3 + 送礼表情'),
 ('圣诞累充 + 每日豪礼', '12-14', '12-20', LIVE, [], 'AO 10072154 / 10072155 · iGame 控时，跨度按第 1 周排，待核'),
 ('转盘礼包（圣诞幸运转盘 · 小额随机）', '12-14', '12-20', LIVE, [], 'AO 150901 · 养成礼包 5 档 $0.99~$29.99 + 跑灯随机倍率 · 第 5 档 12-08 从 $24.99 改 $29.99（平台无 24.99）· dev / df / master 都已合 · iGame 按 12-14~20 部署'),
 ('普通大富翁 P1（航海之路）', '12-14', '12-20', LIVE, [], '林康线 · AO 10072152 航海之路 + 10072153 巡航通行证 / 10072156 巡航集市 / 10072157 星海拼图 / 10072158 航海累充 / 10072159 每日豪礼 · 纪念卡赛米拉 1085 · 原 12-10~16'),
 ('限时抢购 · 第 1 轮', '12-18', '12-19', LIVE, [], 'AO 10072150 · 原 12-12~13，顺延'),
 ('圣诞折扣（折扣券第 1 轮）', '12-18', '12-20', LIVE, [], 'AO 103747 · 日期没动'),
 ('换装卡包礼包 · 凌霜「圣夜松翠」', '12-14', '12-20', LIVE, ['104305'], '12-11 定第 1 周 · 直购位 106154 / 礼包 2081008 $49.99 = 换装 + 鉴藏自选宝箱 ×1 + 鉴藏宝箱·橙 ×5 + 钻石 25,000 + VIP 250 · iGame 按时间上线（不是触发）'),
 ('第 2 周 · 12-21 ~ 12-27',),
 ('挖孔 · 极光星海', '12-21', '12-27', LIVE, ['40020303', '40020302', '10263', '3049'], 'AO 10072162~167 · 主活动 + 通行证 / 累充 / 每日豪礼 / 加冕榜 / 拼图（纪念卡 1086）· 原 12-16~22'),
 ('星辉礼堡（战车抽奖）', '12-21', '12-27', LIVE, ['48', '3048'], '力总线 · Tier5 大奖 / Tier4'),
 ('圣诞礼物工坊（掉落合成）', '12-21', '12-27', LIVE, ['102103', '13871006', '1046', '1047', '3002', '10009'], '力总线 · AO 10072201~208：主活动 + 每日任务 / 特惠 / 冲刺包 / 兑换铺 / 战令 / 拼图 / 榜'),
 ('返场阶梯 · 小红帽典藏', '12-21', '12-27', LIVE, ['103001', '103003', '103004'], '已合 df（48b7bc43a9e）· AO 106157 · 本体 + 共饮 / 耳语 / 亲昵 · 亲昵层 12-11 换成 A2 亲吻版（!7139 已合）· 12-11 加：第 2 档送换装霜夜雪莓 103003，第 3 档送曜夜甜心 103004（!7158 已合，三档合计 ROI 1.0→1.67）· 剩 iGame 部署 12-21~27'),
 ('普通大富翁 P2', '12-21', '12-27', LIVE, [], '已合 df（098c63ab1e1）· AO 10072401~405 · 新卡 1088 弗莱彻，卡面故事 12-11 已改写（!7138 已合）· AO 备注还写着旧的 12-17~23 · 剩 iGame 部署 12-21~27'),
 ('限时抢购 · 第 2 轮', '12-24', '12-25', LIVE, [], 'AO 10072160 · 平安夜 / 圣诞'),
 ('双倍券（领券 + 礼包专区）', '12-24', '12-30', LIVE, [], 'AO 103740 + 103741 原位改圣诞包装（!6960）· 地牢药水族换股权币族 · iGame 单 15765 / 15766 已提 12-24~30 · 和两轮折扣券不重合'),
 ('第 3 周 · 12-28 ~ 01-03（原第 3、4 周压成一周）',),
 ('打飞艇 · NIKKE 版', '12-28', '01-03', PLAN, ['104006', '104007', '104008', '104009', '10262'], '爱莉希雅唯一出口 · df 未提交 · 原 12-23~31'),
 ('圣诞猜酒杯', '12-28', '01-03', PLAY, [], '力总线 · df 无圣诞配置 · 原 12-23~31'),
 ('异族大富翁', '12-28', '01-03', LIVE, ['103005'], '12-11 定替代普通 P3 · 已合 df（R11 实机验收；P4 正式配置 858bf528c87）· AO 10072421~427 · 12-11 说会提前上（日期待定）· iGame 原按 12-28~01-03 部署（行名还写着 12-31~01-07） · 弗莱彻染色「圣夜猎红」103005 是异族猎手同款、打算免费投放，但还在分支 xmas-fletcher-chroma-skin05-df-20261211 上，没合 df，也没挂投放口'),
 ('贬值转盘', '12-28', '01-03', PLAY, [], '力总线 · df 零配置 · 原第 4 周 01-01~07'),
 ('限时抢购 · 第 3 轮', '12-31', '01-01', LIVE, [], 'AO 10072161 · 跨年'),
 ('跨年折扣（折扣券第 2 轮）', '12-31', '01-02', LIVE, [], 'AO 103748 · 日期没动'),
 ('第 4 周 · 01-04 ~ 01-10（节后单独上）',),
 ('钓鱼大师 · 二期', '01-04', '01-10', PLAY, [], '12-11 定：改到第 4 周单独上 · 力总线 · 黑五钓鱼大师返场，df 无二期配置 · 自带皮肤礼包'),
 ('贯穿全程 · 12-14 ~ 01-03',),
 ('圣诞挚礼（累充）', '12-14', '01-03', LIVE, ['101710'], 'AO 10072147 · $800 大奖赛米拉酒红蔷薇 · 原 12-08~01-07'),
 ('圣诞每日礼包', '12-14', '01-03', LIVE, [], 'AO 10072149'),
 ('圣诞预购（D0 付费 + D3 / D7 / D17 免费）', '12-14', '01-03', LIVE, ['1045'], 'AO 10072148 · ChainPack 5112 · 开启后按小时解锁，活动必须开满 ≥18 天；D17 发圣诞币 ×150，但 df 里还没有活动消耗它'),
 ('远航赛 · 圣诞船', '12-14', '01-03', LIVE, ['938101'], '按开期自动换船'),
 ('圣夜纪念册 S1 + 柳柳「极光灵鹿」皮肤礼包', '12-24', '01-03', PLAN, [], '正式配置已合 df（AO 10072431、BP 9230）· 跟下周客户端整包一起上 · 柳柳皮肤改成极光灵鹿（05 带鹿 + v1 入场视频 + 改名 16 语 + 俱乐部共饮 / 耳语两层 + 9 支部位视频）· 皮肤礼包改成 $99.99：至尊盒 ×7 + 柳柳专属耳语信物 1298 + 钻石 / VIP 各 5 万 · 限定卡 2003 必得线 1,150 → 1,500 · !7126 已合 df（bdf12512af8）：服务器要停服部署、客户端随整包 · 真付费 !7137 还没合，合时和 !7126 有 3 个文件冲突'),
 ('圣夜永冬鉴藏册（收藏册）', '12-14', '01-03', LIVE, [], 'AO 10072301 · 黑五册换皮'),
 ('OAP 网页累充返利', '12-14', '01-03', PLAY, [], '12-11：用户在推进'),
 ('时间待定',),
 ('圣诞寻宝（本期不做）', None, None, CANCEL, [], '12-11 定：本期不做，等后续排期 · 原挂的高级主城皮 + 主城特效留到下个节日（12-11 定）'),
 ('普通大富翁 P3（暂不做）', None, None, CANCEL, [], '12-11 定：暂时不做，第 3 周改上异族 · 配置已随 P2 一起进 df（AO 10072406~410、新卡 1089 克利欧佩特拉），iGame 不要部署'),
 ('爱莉希雅「冰蓝银霜」104010（暂不上 · 屏蔽中）', None, None, CANCEL, ['104010'], '12-11 定：和打飞艇爱莉希雅撞了，暂时不上，先把皮肤屏蔽 · 直购位 106156 / 礼包 2081012 保留，iGame 勿部署 · 屏蔽已合 df（!7118，发 DLC 生效）'),
 ('露娜 / 夜玫瑰换装（本期不上 · 屏蔽中）', None, None, CANCEL, ['104504', '104206'], '12-11 定：打飞艇、异族、钓鱼二期（自带皮肤礼包）都够了，先屏蔽 · 屏蔽已合 df（!7156）'),
 ('（无投放口）', None, None, PEND, ['49', '50'], '两条船皮，留到下个节日'),
]
# 待拍板 / 待办：(截止, 级别 hi/mid/lo, 事项, 影响, 建议)
TODO = [
 ('12-11 今天', 'hi', 'iGame：圣诞主批一张单都还没提', '除了鉴藏册入口 15773（待审）和 12-09 的券、抢购单，福箱、集市、航海之路等第 1 周活动在 iGame 上都没有单；12-09 的 15763~15767 已撤回。12-14 上线前要全部按新排期提单并放行', '我先导出一份「AO → 新起止」清单给你过目，确认后批量提单'),
 ('12-14 周一', 'hi', '打飞艇 NIKKE 版上不上（降级线）', '不上的话：爱莉希雅 104006~09 + 永冬霜环全部压仓，第 3 周没有主抽奖；预购 D17 送的 150 圣诞币没地方用', '12-14 晚还没跑通就降级，同时定 D17 改送什么'),
 ('12-14 前', 'hi', '第 2、3 包的封包日要不要跟着改', '时间轴上的封包线还是 12-16 / 12-23；纪念册 S1 已定跟下周整包走', '确认实际封包日后更新时间轴'),
 ('12-14 前', 'hi', '鉴藏册入口 iGame 单 15773 待放行', '12-11 已提 12-14~01-03（UTC）、92 个服', '在 iGame 后台审核放行'),
 ('12-24 前', 'hi', '纪念册 S1：真付费 !7137 合 df + 第 3 周活动挂卡盒', '!7126 已合；!7137（真付费发货）合入时会和它在 Festival.cs / Obtain.cs / CollectCardMeta.cs 冲突，两边都要保留；第 3 周（打飞艇 / 猜酒杯 / 异族 / 转盘）的奖励还没挂卡盒；S1 要停服部署 + 出整包', '合 !7137（可以派我来解冲突）；卡盒挂哪些活动、挂多少要你定'),
 ('12-24 前', 'mid', '柳柳极光灵鹿两处实机确认', '礼包页加赠区从 4 格变成 6 格、两行排；专属信物 1298 的图集登记是手动加的，这两处都没在 Unity 里看过', '合完后在 Editor 里看一眼礼包页和道具图标'),
 ('12-21 前', 'mid', 'iGame 部署：小红帽阶梯 106157 + 大富翁 P2 10072401~405', '配置都已在 df；P2 的 AO 备注日期还是旧的；P2 拼图大图要再核一下是不是还用的 P1 赛米拉；1088 卡面故事 14 种外语是 AI 翻的', '一起放进 iGame 主批；外语让本地化同学过一眼'),
 ('12-28 前', 'lo', '第 3 周 4 个玩法同周上', '打飞艇、猜酒杯、异族、贬值转盘；力总负责的猜酒杯和贬值转盘，df 里都还没有圣诞配置', '找力总确认能不能交付'),
 ('12-28 前', 'lo', '弗莱彻「圣夜猎红」103005 → 异族排行累计积分 1350 分档（独立普通皮）', '已合 df（!7158）；替换了占位的紫晶魔弹射手；1350 分约 135 个骰子，免费拿不到，花 $5~10 能拿到；俱乐部 9 支部位视频在补；名字读起来像换装', '定名字 + 紫晶要不要一起送 → 合 MR'),
 ('12-28 前', 'lo', '异族大富翁按新日期部署', '已合 df；活动名还写着 12-31~01-07', 'iGame 部署 10072421~427，时间 12-28~01-03'),
 ('01-04 前', 'lo', '钓鱼大师二期（第 4 周单独上）', 'df 里没有二期配置', '找力总确认交付，iGame 部署 01-04~10'),
]

CHANGES = [
 ('12-10 11:17', '重新拉取 dev_festival b81f3d2（比 12-09 快照多了 185 个提交），逐个比对皮肤/外显道具的全部引用：没有新增或减少的投放口，Chroma 行也没变。新提交是礼物工坊文案、圣诞折扣券和缔结海誓。'),
 ('12-10 页面 v2', '新增：待拍板清单（按截止时间排）、投放时间轴、按角色看的换装视图（换装珠色值取自 HeroSkinChroma）、全站搜索；卡片详情里可以看入场视频（SBS 抠图合成）、卡面、换装礼包展示视频和发放链路；加了复制摘要和单卡链接。核对了两个换装礼包封面：封面是换装前的原色，展示视频最后定格在新配色，属于正常设计。'),
 ('12-09 12:32', '首版盘点（c4e1c4cce7f）。'),
]
# 角色换装视图：每个角色一行，内层列表 = 一组「原皮 + 它的换装」（按应有的 Chroma 归属排，缺行的也排进去，页面会标出来）
FAMILIES = [
 ('1017', '赛米拉', [['101706', '101710'], ['101707', '101708', '101709']]),
 ('1040', '爱莉希雅', [['104006', '104010'], ['104007', '104008', '104009']]),
 ('1030', '弗莱彻', [['103001', '103003', '103004']]),
 ('1043', '凌霜', [['104305']]),
 ('1045', '露娜', [['104504']]),
 ('1042', '夜玫瑰', [['104206']]),
 ('1021', '贝拉', [['102103']]),
]
HERO_NAME = {'1017': '赛米拉', '1040': '爱莉希雅', '1030': '弗莱彻', '1043': '凌霜', '1045': '露娜', '1042': '夜玫瑰', '1021': '贝拉'}

TABLE_CN = {
 'Reward__Reward': '奖励组', 'Rank__RankRewardSlotCfg': '排行榜奖励', 'Pack__Pack': '礼包', 'ActvExchange__ActvExchange': '兑换铺',
 'Shop__ShopItemCfg': '商店', 'ActvOnline__ActvOnline': '活动实例', 'ActvPayGacha__ActvPayGachaReward': '付费抽奖奖池',
 'ActvCrafting__ActvCraftingReward': '福箱奖池', 'ActvCrafting__ActvCraftingOtherReward': '福箱额外奖', 'ActvEvoLab__ActvEvoLabCfg': '礼物工坊',
 'ActvEvoLab__ActvEvoLabLevel': '礼物工坊图鉴', 'ActvScore__ActvScoreGroup': '积分阶段奖', 'Route__RouteLevels': '航线关卡（往期）',
 'ActvBattlePassScore__BattlePassScoreReward': '战令奖励', 'ActvLuckyWheel__ActvLuckyWheelOtherReward': '转盘额外奖', 'ActvTask__ActvTask': '活动任务',
 'ActvLogin__ActvLogin': '登录活动', 'ActvVoyage__ActvVoyageIsland': '远航岛', 'Mecha__MechaSkin': '海妖皮肤', 'Mecha__DungeonCGStar': '副本星级奖',
 'RallyRefresh__RallyRefresh': '集结刷新', 'Abyss__AbyssTurretLevel': '深渊炮台', 'Abyss__AbyssWorkshop': '深渊工坊', 'ActvBattlePassScore__BattlePassScore': '战令',
}
KEEP = ('Reward__Reward', 'ActvExchange', 'Shop__', 'ActvOnline', 'ActvPayGacha', 'ActvCrafting', 'ActvEvoLab', 'Rank__')

def evidence(refs):
    ev, seen = [], set()
    for r in refs:
        if not r['id'].isdigit() or not r['table'].startswith(KEEP): continue
        k = (r['table'], r['id'])
        if k in seen: continue
        seen.add(k)
        ev.append(dict(t=TABLE_CN.get(r['table'], r['table']), id=r['id'], item=r.get('item', ''), g=r.get('group', ''),
                       own=[dict(t=TABLE_CN.get(o['table'], o['table']), id=o['id'], x=o['text']) for o in r.get('owners', [])]))
    return ev

PACKS = {'104305': D.get('packs', {}).get('2081008', [None])[0], '104010': D.get('packs', {}).get('2081012', [None])[0]}
cards = []
for sid, kind, st, stage, where, note in HERO_ROWS:
    h = H[sid]
    cards.append(dict(id=sid, grp='hero', kind=kind, st=st, stage=stage, where=where, note=note, name=h['name'],
                      hero=h['hero'], heroName=HERO_NAME.get(h['hero'], h['hero']), quality=h['quality'],
                      f=h['img_f'], ch=h['img_ch'], card=h.get('img_card'), pack=PACKS.get(sid), c1=h.get('c1'), c2=h.get('c2'),
                      chroma=h['chroma'], base=h['base'], item=h['item'] or h['frag'], video=h['video'], videoReg=h['video_reg'],
                      tvideo=h.get('tvideo') or '', dk=dict(立绘=h['dk_f'], 头像=h['dk_ch'], 卡面=h['dk_card']),
                      ev=evidence(h['refs'])))
for sid, st, stage, where, note in OTHER_ROWS:
    o = O[sid]
    cards.append(dict(id=sid, grp='other', kind=o['kind'], st=st, stage=stage, where=where, note=note, name=o['name'],
                      f=o['img'], item=','.join(o['items']), dk=dict(图标=o['icon']), ev=evidence(o['refs'])))
cards.append(dict(id='938101', grp='other', kind='远航赛船', st=LIVE, stage='12-14~01-04', where='远航赛按开期时间自动换船（TC 9301，df !6879 已合）',
                  note='', name='远航赛 · 圣诞船（1~3 阶）', f=regatta_img(), item='ActvGuildRegattaShipSkin 938101',
                  dk=dict(图标='DK_img_Activity_regatta_ship_xmas_3'), ev=[]))

# 与上一份快照自动比对
diff, prev_head = [], ''
if os.path.exists(PREV):
    P = json.load(open(PREV, encoding='utf-8')); prev_head = P.get('head', '')
    for k in ('heroes', 'others'):
        A = {x['id']: x for x in P[k]}; B = {x['id']: x for x in D[k]}
        for i, b in B.items():
            if i not in A: diff.append(f'新增 {b["name"]}（{i}）'); continue
            ka = {(r['table'], r['id']) for r in A[i]['refs']}; kb = {(r['table'], r['id']) for r in b['refs']}
            if ka != kb: diff.append(f'{b["name"]}（{i}）引用变化：+{len(kb - ka)} / -{len(ka - kb)}')
            if k == 'heroes' and A[i].get('chroma') != b.get('chroma'): diff.append(f'{b["name"]}（{i}）Chroma {A[i].get("chroma")} → {b.get("chroma")}')
        for i in A:
            if i not in B: diff.append(f'移除 {A[i]["name"]}（{i}）')

VP = os.path.join(HERE, 'vids.json')
VIDS = {k: v for k, v in (json.load(open(VP, encoding='utf-8')) if os.path.exists(VP) else {}).items() if v}
for c in cards:
    if c['id'] == '104305': c['packVid'] = 'p2081008'
    if c['id'] == '104010': c['packVid'] = 'p2081012'
DATA = dict(vids=VIDS, cards=cards, plan=[dict(n=a, st=b, plan=c, now=d) for a, b, c, d in PLAN_ROWS],
            outlets=[dict(g=r[0]) if len(r) == 1 else dict(n=r[0], s=r[1], e=r[2], st=r[3], ids=r[4], x=r[5], u=OUTLET_LINK.get(r[0], ''), pk=pack_of(r[0])) for r in OUTLETS],
            seals=PACK_SEAL,
            todo=[dict(d=a, lv=b, t=c, imp=d, sug=e) for a, b, c, d, e in TODO],
            fam=[dict(hero=a, n=b, groups=c) for a, b, c in FAMILIES],
            changes=CHANGES, diff=diff, prevHead=prev_head, head=D['head'],
            gen=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), today=datetime.date.today().strftime('%m-%d'))
tpl = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
page = tpl.replace('/*__DATA__*/null', json.dumps(DATA, ensure_ascii=False).replace('</', '<\\/'))
open(os.path.join(HERE, 'demo', 'index.html'), 'w', encoding='utf-8').write(page)
print('ok', len(cards), 'cards;', 'diff:', diff or '无变化')
