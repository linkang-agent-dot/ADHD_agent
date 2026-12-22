"""11-12 版：每个模块的材料状态、缺口、11-11 晚实机导览截图映射。
改状态 / 补材料 = 改这里，再跑 build_whatsnew.py。catalog.py 仍是功能范围真源。

state 取值（页面徽标）：
  live   有实机录屏，覆盖主流程（交易/结算链路另看 gap）
  page   有实机页面截图 / 导览片段，但操作链路没录
  old    只有历史片或包装预览，不是当前版本
  none   没有材料
  nomain 本期新内容不在当前共享主仓（主仓升级后才能补）
"""
TOUR_DATE = '11-11'
# 导览片里各页出现的秒数（media/tour_1111/pages.json 的 t，合成片同轴）
TOUR_T = {'box': 13.29, 'boxbp': 27.17, 'boxsupport': 40.88, 'boxdaily': 55.0, 'market': 68.86, 'wish': 82.88,
          'tavern': 97.1, 'voyage': 112.94, 'voyagebp': 127.59, 'siren': 141.46, 'sirenrecharge': 155.25,
          'sirendaily': 168.63, 'sirenbp': 182.51, 'coronation': 196.7, 'puzzle': 210.57, 'preorder': 224.56,
          'flashsale': 248.84, 'door': 286.55, 'album': 300.33}

# 章节：照马戏节范本的「全新玩法 / 核心 / 外显 / 模组换皮」顺序，加协作与缺口两章
SECTIONS = [
    ('I', '全新玩法', '首次落地 X3 的模块与交互，本期从零开发或整套搬运。', 'NEW',
     ['slot', 'coupon', 'special', 'album', 'oap']),
    ('II', '核心主玩法', '黑五三条付费主线：福箱开箱、深渊挖孔、航海大富翁，以及挖孔配套的阶段奖与拼图。', '核心',
     ['box', 'siren', 'coronation', 'puzzle', 'voyage']),
    ('III', '收藏与外显', '皮肤、门头、主城外显的投放活动。', '外显',
     ['door', 'private', 'preorder', 'returnskin']),
    ('IV', '节日模组换皮', '结构沿用往期节日，本期换黑五主题与数值。', '换皮',
     ['boxbp', 'boxsupport', 'market', 'wish', 'tavern', 'voyagebp', 'voyagesupport', 'sirensupport', 'daily', 'dailyrecharge', 'flashsale']),
    ('V', '协作配套', '由其他负责人交付的配套内容，实现与材料待对应负责人补核。', '协作',
     ['regatta', 'saving', 'guild', 'serverpack', 'cityfx']),
]

S = {
 'slot': dict(state='live', tour=[], gap=['真实充值计点', '兑换交易', 'BP 购买领奖', '关榜邮件', '关期回收']),
 'coupon': dict(state='page', tour=[], shots=[('coupon_page18.png', '领券页 · 登录/充值任务达标后领双倍券（11-12新横幅）'), ('coupon_page19.png', '礼包专区 · 分类选包与档位切换（11-12新横幅）')],
                status='本项采用截图说明。完成登录/充值任务领券，在专区选择分类与档位；仅指定核心道具翻倍，钻石、VIP与充值积分保持原量。', gap=[]),
 'special': dict(state='live', tour=[], shots=[('special_hero.png', '黑五特惠 · 英雄期（106151）')],
                 gap=['海妖期 106150 开启条件 has_mecha≥1，测试号没有机甲所以不出实例；三期同一界面，用英雄期截图']),
 'album': dict(state='live', tour=['album'], shots=[('album_cert.png', '鉴赏证 · 黑金奖励预览按配置汇总（!5416，11-12 叠加实拍）'),
                                                     ('album_jump.jpg', '点过集卡册后再点黑五狂欢 → 停在活动中心（!5416）')],
               vids_after=['album_jump'], gap=['!5416 未合入 df（11-12 临时叠加实拍后已还原）']),
 'oap': dict(state='old', tour=[], gap=['退款 → 返利追回连续实录：需真实测试订单，Unity 无法补']),
 'box': dict(state='page', tour=['box'], gap=['开箱结算、4000 次保底、榜奖未录']),
 'siren': dict(state='live', tour=['siren'], gap=['成就礼包、关期回收与结算分支未录']),
 'coronation': dict(state='live', tour=['coronation'], gap=['历史片为 11-04 门槛，最新数值改动需另对照']),
 'puzzle': dict(state='live', tour=['puzzle'], gap=[]),
 'voyage': dict(state='page', tour=['voyage'], shots=[('voyage_p1_bgA.png', 'P1 背景：左=线上现状（格子压出椭圆）· 右=定稿 A 大椭圆（候选稿，待落库）')],
                status='11-12：P1 背景定 A 大椭圆，待落库；其余三期未核', gap=['掷骰前进、格子事件、四期轮换未录']),
 'door': dict(state='live', tour=['door'], gap=['拜访购买全链路未录（现有片为门头外显）']),
 'private': dict(state='page', tour=[], shots=[('private.png', '黑五挚礼 · 月下私语·艾琳娜（100657，11-12 叠加 df 配置实拍）')], gap=[]),
 'preorder': dict(state='page', tour=[], shots=[('preorder.png', '黑五预购 · 第 17 天 ×150（11-12 叠加 df 配置实拍）')], gap=[]),
 'returnskin': dict(state='page', tour=[], shots=[('returnskin.png', '黑天鹅典藏 · 三档阶梯礼包（106111）')],
                    gap=['不进活动中心页签（无 GroupId），走礼包入口 OpenChainPack 打开']),
 'boxbp': dict(state='page', tour=['boxbp'], gap=['付费档购买与领奖未录']),
 'boxsupport': dict(state='page', tour=['boxsupport', 'boxdaily'], gap=['达档领取未录']),
 'market': dict(state='page', tour=['market'], gap=['兑换确认与期末回收未录']),
 'wish': dict(state='page', tour=['wish'], gap=['许愿与开奖未录']),
 'tavern': dict(state='page', tour=['tavern'], gap=['积分与榜奖未录']),
 'voyagebp': dict(state='page', tour=['voyagebp'], gap=['购买与领奖未录']),
 'voyagesupport': dict(state='page', tour=[], shots=[('vs_market.png', '巡航珍宝集市（101358）'), ('vs_puzzle.png', '星海拼图（101841）'),
                                                      ('vs_recharge.png', '航海累充（100653）')], gap=['开大富翁 102815 自动带出子活动；每日充值 103911 在航海之路「每日宝箱」内']),
 'sirensupport': dict(state='page', tour=['sirenrecharge', 'sirendaily', 'sirenbp'], gap=['成就礼包 121 未截；达档领取未录']),
 'daily': dict(state='page', tour=[], shots=[('daily.png', '黑五每日礼包 P1（103015）')], gap=[]),
 'dailyrecharge': dict(state='page', tour=[], shots=[('dr_103912.png', '黑五累充 103912 · 500 积分档领 1500 兑换币（用户认可）'),
                                                    ('dr_103911.png', '航海累充 103911 · 200 积分档领返场纪念卡自选宝箱（用户认可）'),
                                                    ('dr_103911_tips.png', '返场纪念卡自选宝箱 tips（用户认可）')],
                       pending='实机图补拍中', status='11-12：实机截图用户已认可；文案改成每日口径，出稿中',
                       gap=['!5442 只在 dev；dev_festival 未同步']),
 'flashsale': dict(state='live', tour=[], shots=[('flashsale_stage.jpg', '阶段奖条特写 · 1/2/5/8/10 份各状态'), ('flashsale_page.jpg', '开卖中 · 已买 2 份，第 1 档可领')], vids=['flashsale'], gap=[]),
 'regatta': dict(state='none', tour=[], gap=['客户端邮件正文等待负责人按版本复核']),
 'saving': dict(state='none', tour=[], gap=['负责窗口的实机材料待归集']),
 'guild': dict(state='none', tour=[], gap=['团购 150501 暂不上线；公会累充 3753 当前版本待核']),
 'serverpack': dict(state='none', tour=[], gap=['实现与材料待负责人核对']),
 'cityfx': dict(state='none', tour=[], gap=['投放位置、款式与实机片待核']),
}
TOUR_TITLES = {'box': '福箱主界面', 'boxbp': '福箱通行证', 'boxsupport': '福箱累充', 'boxdaily': '福箱每日', 'market': '珍宝集市',
               'wish': '许愿池', 'tavern': '最佳酒馆', 'voyage': '航海之路', 'voyagebp': '巡航通行证', 'siren': '深渊探宝',
               'sirenrecharge': '挖孔累充', 'sirendaily': '挖孔每日', 'sirenbp': '海妖通行证', 'coronation': '深渊加冕',
               'puzzle': '深渊拼图', 'preorder': '黑五预购（11-11 导览，第 17 天为旧值）', 'flashsale': '限时抢购', 'door': '黑五之约',
               'album': '金秋黑金鉴藏册'}
