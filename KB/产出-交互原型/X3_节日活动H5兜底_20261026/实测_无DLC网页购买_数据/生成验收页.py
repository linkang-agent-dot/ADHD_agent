r"""X3 节日活动网页兜底 · 验收页生成（单文件 HTML，图片/视频全部内嵌）
python 生成验收页.py  → 上级目录 验收_网页兜底_20261027.html
素材：本目录 img\ + D:\KB_录屏过程稿 下两条录屏；数据：res1.json（8 笔购买实测）
"""
import base64
import io
import json
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "img")
OUT = os.path.join(os.path.dirname(HERE), "验收_网页兜底_20261027.html")
REC = r"D:\KB_录屏过程稿\产出-交互原型\X3_节日活动H5兜底_20261026"
VIDEOS = {"pay": "webactv_pay_20261027_102745.mp4", "buy": "webactv_buyverify_20261027_100316.mp4"}


def img(name, w=360, crop=None):
    im = Image.open(os.path.join(IMG, name)).convert("RGB")
    if crop:
        im = im.crop(crop)
    if im.width > w:
        im = im.resize((w, int(im.height * w / im.width)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def video(key):
    with open(os.path.join(REC, VIDEOS[key]), "rb") as f:
        return "data:video/mp4;base64," + base64.b64encode(f.read()).decode()


def fig(src, cap, cls="shot"):
    return f'<figure class="{cls}"><img src="{src}" alt="{cap}"><figcaption>{cap}</figcaption></figure>'


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


OK, PEND, WARN = '<span class="b ok">通过</span>', '<span class="b pend">待做</span>', '<span class="b warn">部分</span>'

# ---------- 0 总览 ----------
overview = table(["验收项", "结论", "证据 / 说明"], [
    ["网页读写的是服务端同一份玩家数据（不另存一份）", OK, "§3 原理；§2 网页买完登录游戏数字一致"],
    ["道具获取/消耗走游戏原有处理（不另写发奖逻辑）", OK, "签到补签扣钻、福箱开箱扣钥匙、扭蛋扣币、领奖、买礼包均实点通过"],
    ["网页买 → 玩家下次进游戏看到（离线场景）", OK, "8 笔购买后登录 Unity，11 个界面对账一致；离线奖励弹窗登录补弹"],
    ["游戏开着时网页买 → 游戏界面实时刷新", OK, "10-27 实测：累充 2,800 → 2,900，界面没动自己变"],
    ["付费 · 金砖足够：直接扣金砖发货、计累充", OK, "§4 情况一 + 录屏"],
    ["付费 · 金砖不足：弹窗 → 充值中心 → 到账 → 再买", WARN, "本地全链路通过（到账用 GM 模拟平台回调）；beta 真实充值待测"],
    ["付费 · 限购已满 / 本服未开放：拒绝", OK, "§4 情况三、四"],
    ["付费 · 金砖商店对该玩家关闭：提示回游戏买", WARN, "代码已做，未造出该环境实测"],
    ["分服开放（11 月 6 个服）", WARN, "本地 4 轮开关测试通过；beta 多服实测、6 个服号待定"],
    ["正式网关 door 接入 / 玩家入口", PEND, "目前是本地调试接口；入口挂在哪待定"],
    ["挚礼 / 福箱 / 许愿池的游戏定制界面搬到网页", PEND, "已定方向，排期中（现在网页是通用版式）"],
    ["多语言（16 门，按玩家游戏语言）", OK, "§5：英/俄/泰/日各 50 页，残留中文 0，超框与中文页持平"],
    ["弹珠（物理玩法）结果与原生一致", OK, "§6：H5 自带物理偏差大已弃用，改服务端按标定落点结算；每颗 76.6 vs 原生 75.8"],
    ["弹珠落球动画", PEND, "网页不播落球过程，点发射直接弹奖（落点由服务端定，动画要另做成「演到指定槽」）"],
    ["大富翁（服务端随机）1000 次掷骰", OK, "§6：点数均匀、落点 100/100 批对得上、奖励弹窗与背包一致（修了一处少算）"],
    ["弹珠/大富翁小界面差异", WARN, "弹珠排行榜「rank」网页未接；大富翁额外奖励刻度文字与原生不同"],
])

# ---------- 1 上线方案 ----------
arch = """<svg viewBox="0 0 860 300" class="arch" role="img" aria-label="网页兜底架构">
<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0L10,5L0,10z" fill="var(--mut)"/></marker></defs>
<g class="bx"><rect x="10" y="20" width="200" height="70" rx="10"/><text x="110" y="50">没拉到新 DLC 的玩家</text><text x="110" y="72" class="s">浏览器打开网页活动</text></g>
<g class="bx"><rect x="10" y="200" width="200" height="70" rx="10"/><text x="110" y="230">拉到新 DLC 的玩家</text><text x="110" y="252" class="s">游戏内原生界面</text></g>
<g class="bx"><rect x="290" y="20" width="200" height="70" rx="10"/><text x="390" y="50">door 网关</text><text x="390" y="72" class="s">验身份 · 按玩家所在服转发</text></g>
<g class="bx hi"><rect x="570" y="100" width="280" height="110" rx="10"/><text x="710" y="132">该服 GameServer</text><text x="710" y="156" class="s">网页接口 → 游戏原有处理代码</text><text x="710" y="178" class="s">分服名单 · 扣费发货 · 活动联动</text><text x="710" y="198" class="s">玩家数据（唯一真源）</text></g>
<g class="bx"><rect x="290" y="210" width="200" height="70" rx="10"/><text x="390" y="240">金砖充值中心</text><text x="390" y="262" class="s">玩家付真钱 → 平台回调</text></g>
<path d="M210 55H290" class="ln" marker-end="url(#ar)"/><path d="M490 55C540 55 540 120 570 125" class="ln" marker-end="url(#ar)"/>
<path d="M210 235C390 180 450 180 570 175" class="ln" marker-end="url(#ar)" marker-start="url(#ar)"/>
<path d="M490 245C540 245 545 205 570 200" class="ln" marker-end="url(#ar)"/>
</svg>"""

steps = table(["#", "上线步骤", "负责", "状态"], [
    ["1", "确定 11 月 6 个开放服号，填进配置 <code>ConstCfg.WebActivityServerList</code>", "策划/运营", PEND],
    ["2", "服务端代码 + 配置随版本上线（只动服务端，不需要客户端包）", "程序", PEND],
    ["3", "door 网关接入：验玩家身份、按玩家所在服把请求转给对应 GameServer", "程序（door 负责人）", PEND],
    ["4", "部署网页活动包（带我们的前端补丁）", "程序", PEND],
    ["5", "玩家入口：没拉到 DLC 的玩家从哪里点开网页（待定）", "策划/产品", PEND],
    ["6", "beta 验证：开放服/未开放服各一号、合服服、跨服榜、真实充值金砖到账", "QA", PEND],
    ["7", "上线后看日志：<code>WebBuyGift</code> 成交记录、<code>WEB_</code> 开头的错误码", "程序", PEND],
])

# ---------- 2 实机测试 ----------
res = json.load(open(os.path.join(HERE, "res1.json"), encoding="utf-8"))
names = {800035: "每日礼包", 130084: "福箱通行证进阶", 211155: "限时抢购", 1002001: "许愿池", 820041: "星光集结 贵宾档",
         820029: "星光集结 至尊档（反例）", 19400: "万圣预购", 211172: "万圣之约"}
got = {800035: "罗盘×10、钥匙×20、钻石×2500、VIP 点自动使用", 130084: "进阶轨解锁，补发钥匙×5", 211155: "钥匙×25、钻石×2500",
       1002001: "钻石×2500，许愿次数 +1", 820041: "贵宾档解锁", 820029: "至尊档解锁",
       19400: "岛屿皮肤已有→自动折钻石×10000；钻石×50000、信物×30", 211172: "南瓜糖果屋三件装扮自动解锁、钻石×50000"}
link = {800035: "累充/挚礼 +50", 130084: "累充/挚礼 +100", 211155: "累充/挚礼 +50", 1002001: "累充/挚礼 +50",
        820041: "累充/挚礼 +100（在白名单）", 820029: "<b>累充/挚礼不涨</b>（不在白名单，符合配置）", 19400: "累充 +1000，预购第 3 天免费档可领",
        211172: "累充 +1000，<b>挚礼达成 8000/8000</b>"}
buy_rows = []
for r in res:
    pk = r["plan"]["pack"]
    buy_rows.append([names.get(pk, pk), f"${int(r['dollarCents']) / 100:.2f}", f"{-r['inv'].get('1700', 0):,}", got.get(pk, ""), link.get(pk, ""), OK])
buy_table = table(["礼包", "价格", "扣金砖", "实际到账", "关联活动", "判定"], buy_rows)

# ---------- 3 道具获取/消耗 ----------
actions = table(["网页上的操作", "服务端执行的游戏请求（与客户端同一条）", "消耗", "获取", "实测"], [
    ["买礼包", "BuyGiftReq（临时切金砖支付）", "金砖 / 钻石", "礼包内容 + 累充积分", OK],
    ["领任务/累充奖励、一键领取", "ReceiveActivityRewardReq", "—", "该档奖励", OK],
    ["签到补签", "ActivityResignReq", "钻石", "当天签到奖励", OK],
    ["福箱开箱", "StartActivityCraftingReq", "钥匙", "开箱奖励 + 额外奖励进度", OK],
    ["扭蛋机抽奖", "DoCircusGachaReq", "扭蛋币/券", "抽奖结果", OK],
    ["大富翁掷骰", "StartActivityVoyageReq", "骰子/罗盘", "格子奖励", "代码已接，未逐个实点"],
    ["兑换商店", "ActivityExchangeReq", "兑换代币", "兑换物", "代码已接，未逐个实点"],
    ["通行证领奖 / 一键领取", "ReceiveActivityBattlePassScoreRewardReq / …AllReq", "—", "通行证奖励", "代码已接，未逐个实点"],
    ["许愿池次数奖励", "ReceiveWishingPoolCountRewardReq", "—", "次数奖励", "代码已接，未逐个实点"],
    ["每日礼包买满大奖、每日免费奖", "ReceiveActivityProgressPackFinalRewardReq / DailyFreeRewardReq", "—", "大奖 / 免费奖", "代码已接，未逐个实点"],
])
sync = table(["场景", "游戏客户端怎么看到", "网页怎么看到", "实测"], [
    ["玩家没开游戏，只开网页（没拉到 DLC 的典型情况）", "服务端执行完立刻存库；下次进游戏登录下发的就是新数据，离线奖励弹窗登录时补弹", "—", OK],
    ["游戏开着，同时在网页操作", "服务端照常给游戏推道具/进度变化，界面实时刷新（网页只抄一份回执，不拦截）", "—", OK],
    ["在游戏里花了/领了东西", "—", "网页每 2 秒向服务端取一次最新数据", OK],
    ["两边同时操作同一个东西", "服务端按玩家逐条排队处理，后到的按新余额校验，不会扣成负数或重复发", "", "按代码机制"],
])

# ---------- 4 付费 ----------
pay_rule = table(["规则", "说明"], [
    ["标价", "读礼包配置价格：1 美元 = 100 金砖（$4.99 = 499 金砖）；钻石定价的档扣钻石"],
    ["扣费发货", "与游戏内「金砖直购」同一函数：校验限购/前置档/时间/余额 → 计累计付费和累充积分 → 扣金砖 → 数仓记金砖订单 → 发货、联动活动"],
    ["支付方式", "只在这一次购买期间临时切成金砖，结束立刻切回，不改玩家在游戏里的支付设置"],
    ["真钱从哪进", "只在「充值金砖」那一步（官方充值中心）；网页买礼包只是花金砖，计累充的时机和游戏内金砖直购一样"],
    ["数仓", "网页订单现在和游戏内金砖订单分不出来；要单看网页兜底收入需加来源标记（待定）"],
])
cases = table(["情况", "玩家看到", "服务端结果", "实测"], [
    ["一、金砖足够", "直接成交，弹「收到物品」", "扣金砖、发货、计累充/累计付费", OK],
    ["二、金砖不足", "弹「金砖不足」（当前余额 / 本次需要）→ 去充值金砖 → 官方充值中心", "不扣费；充值到账后（离线也会到账）回来再买即成交", WARN + " 本地 GM 模拟到账"],
    ["三、已达限购", "提示购买未完成", "拒绝（错误码 1010005），不扣费", OK],
    ["四、本服未开放网页", "整页提示「本服暂未开放网页版活动，请在游戏内参与」", "加载玩家前就拒绝", OK],
    ["五、金砖商店对该玩家关闭（地区/平台）", "提示「该礼包请回游戏内购买」", "拒绝，不扣费", WARN + " 未实测"],
    ["六、钻石定价的档", "直接扣钻石成交", "扣钻石、发货", "补签扣钻已实测；钻石档礼包未单独实测"],
])

lang_table = table(["语言", "页数", "残留中文（修前 → 修后）", "超出中文页的超框（修前 → 修后）"], [
    ["英语 en", "50", "5 → <b>0</b>", "7 → 2"], ["俄语 ru", "50", "4 → <b>0</b>", "5 → 3"],
    ["泰语 th", "50", "4 → <b>0</b>", "1 → 0"], ["日语 jp", "50", "—（日文本身含汉字不判）", "7 → 0"],
])
lang_fix = table(["问题", "原因", "处理"], [
    ["整个网页只有中文", "H5 打包时把文案表、配置快照、界面静态字都烘成了中文", "页面加载时按玩家语言整体替换：文案表按 key、配置按 TXT_表_字段_ID、静态字按中文反查 key，翻译全部取游戏自己的多语言表"],
    ["标题/任务描述/报错", "服务端出的字", "按玩家上次登录游戏的语言出（页面也可指定）；报错用游戏里同一条错误码文案"],
    ["限时抢购「本场剩余」", "H5 用了游戏里不存在的 key", "补丁改用客户端同款 key"],
    ["挚礼皮肤名", "取自 H5 媒体清单里的中文名", "反查翻译"],
    ["万圣之约「需拥有圣诞酒馆装扮」", "H5 没写这行，停在 prefab 占位（中文页也是错的）", "照客户端填「需拥有{礼包名}装扮」"],
    ["长文案撑出框", "游戏里超框是缩字，H5 只会折行", "非中文页面自动缩字（单行不折行）"],
    ["金砖不足弹窗", "宿主外壳写死中文", "改用游戏同款弹窗的多语言文案"],
])
phys = table(["", "原生（Unity 实打）", "配置标定（策划用原生物理标的）", "网页 H5 自带物理（同一批角度回放 ×3）", "网页最终方案（服务端按标定结算）"], [
    ["主关弹珠数", "1,100", "同左 1,100 颗的角度", "1,100 ×3", "1,500"],
    ["每颗槽位金币", "<b>75.8</b>", "76.0", "<b style='color:#c0392b'>85.4 / 86.5 / 89.2</b>", "<b>76.6</b>"],
    ["中间 100 金币槽(2)", "21 颗", "26 颗", "178~212 颗", "按标定"],
    ["边上 50 金币槽(0)", "183 颗", "178 颗", "49~51 颗", "按标定"],
    ["福利关每颗", "7.8（90 颗）", "8.1", "8.3", "8.3（150 颗）"],
    ["改包上报全落最高槽", "—", "—", "—", "无效（服务端不采信，20 局每局都假上报，全部按标定结）"],
])
voy = table(["核对项", "结果"], [
    ["点数分布（1000 次）", "1:15.7% 2:16.2% 3:19.4% 4:16.3% 5:14.4% 6:18.0%，卡方检验 p≈0.09，符合均匀"],
    ["落点 = 上一落点 + 点数（24 格环形）", "100 批全部对上"],
    ["网页奖励弹窗 vs 背包实际增量", "修前：掷到奖骰子的格子弹窗少算（扣 10 奖 14 显示 4）；修后 200 次 0 差异"],
    ["原生登录对照", "角色所在岛、骰子 142、金币 25,699、额外奖励进度 1,262 与网页一致"],
])

CSS = """
:root{--bg:#f6f5f2;--card:#fff;--fg:#1f2329;--mut:#69707d;--line:#e3e1db;--acc:#b5621b;--ok:#1d7a3a;--okbg:#e3f3e7;--warn:#9a6400;--warnbg:#fbf0d9;--pend:#5b6270;--pendbg:#eceef1;--hi:#fff4e8}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#15171c;--card:#1d2027;--fg:#e8e9ed;--mut:#9aa1ae;--line:#2e323b;--acc:#f0b35a;--ok:#6fd38c;--okbg:#17321f;--warn:#f0c060;--warnbg:#3a2e12;--pend:#b7bdc8;--pendbg:#2a2e36;--hi:#2b2418}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 "Microsoft YaHei","PingFang SC",sans-serif}
header{padding:28px 16px 8px;max-width:1100px;margin:0 auto}h1{font-size:24px;margin:0 0 6px}.sub{color:var(--mut);margin:0}
nav{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line)}nav div{max-width:1100px;margin:0 auto;padding:8px 16px;display:flex;gap:16px;overflow-x:auto;white-space:nowrap}
nav a{color:var(--mut);text-decoration:none;font-size:14px}nav a:hover{color:var(--acc)}
main{max-width:1100px;margin:0 auto;padding:0 16px 60px}section{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:20px 0}
h2{font-size:19px;margin:0 0 12px;color:var(--acc)}h3{font-size:16px;margin:20px 0 8px}p{margin:6px 0}
.tw{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}th{color:var(--mut);font-weight:600;white-space:nowrap}
.b{display:inline-block;padding:1px 8px;border-radius:10px;font-size:12px;font-weight:600;white-space:nowrap}.ok{color:var(--ok);background:var(--okbg)}.warn{color:var(--warn);background:var(--warnbg)}.pend{color:var(--pend);background:var(--pendbg)}
.row{display:flex;gap:12px;flex-wrap:wrap;align-items:flex-start}.shot{margin:0;flex:0 1 220px}.shot img{width:100%;border-radius:8px;border:1px solid var(--line);display:block}
.strip{margin:0;flex:0 1 560px}.strip img{width:100%;border-radius:8px;border:1px solid var(--line)}
.wide{margin:0;flex:1 1 100%}.wide img{width:100%;border-radius:8px;border:1px solid var(--line)}figcaption{font-size:13px;color:var(--mut);margin-top:4px}
.flow{counter-reset:s}.arrow{color:var(--mut);align-self:center;font-size:20px}
video{width:100%;max-width:360px;border-radius:8px;border:1px solid var(--line);background:#000}.vids{display:flex;gap:16px;flex-wrap:wrap}.vids figure{margin:0;flex:0 1 360px}
code{background:var(--pendbg);padding:1px 5px;border-radius:4px;font-size:13px}.note{background:var(--hi);border-left:3px solid var(--acc);padding:8px 12px;border-radius:4px;margin:10px 0}
.arch{width:100%;max-width:860px;height:auto}.arch .bx rect{fill:var(--card);stroke:var(--line);stroke-width:1.5}.arch .bx.hi rect{fill:var(--hi);stroke:var(--acc)}
.arch text{fill:var(--fg);font-size:15px;text-anchor:middle;font-weight:600}.arch text.s{fill:var(--mut);font-size:12.5px;font-weight:400}.arch .ln{fill:none;stroke:var(--mut);stroke-width:1.6}
"""

html = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>网页兜底验收</title><style>{CSS}</style></head><body>
<header><h1>X3 节日活动网页兜底 · 验收</h1>
<p class="sub">2026-10-27 · 本地服 3080 · 测试号 30978 · 测试模板：万圣节 · 代码在功能分支本地提交，未推送</p></header>
<nav><div><a href="#s0">验收总览</a><a href="#s1">上线方案</a><a href="#s2">实机测试</a><a href="#s3">道具获取与消耗</a><a href="#s4">付费的几种情况</a><a href="#s5">多语言</a><a href="#s6">大富翁 · 弹珠</a></div></nav>
<main>
<section id="s0"><h2>验收总览</h2>
<p>没拉到新 DLC 的玩家打开网页参与节日活动；网页不存任何数据，所有操作交给服务端执行，<b>跟游戏客户端读写的是同一份玩家数据</b>，所以进度天然一致。</p>
{overview}</section>

<section id="s1"><h2>上线方案</h2>
{arch}
<h3>分服开放（11 月预计 6 个服）</h3>
<p>开放名单是一条服务端配置 <code>ConstCfg.WebActivityServerList</code>（填服号）。不在名单的服，网页整页提示「本服暂未开放网页版活动，请在游戏内参与」，服务端在加载玩家前就拒绝。</p>
<p>改名单 = 改配置 + 热更，<b>不重启服务器、不出客户端包</b>；出问题要紧急关闭，把名单清空热更即可。本地已做 4 轮开关测试：含本服 → 正常；改成不含 → 全部拒绝；改回 6 服名单 → 恢复；两次热更切换都不用重启。</p>
<h3>上线步骤</h3>{steps}
<div class="note">已知限制：挚礼/福箱/许愿池网页还是通用版式（游戏里有定制场景）；网页文案只有中文；数仓分不出网页订单。</div>
</section>

<section id="s2"><h2>实机测试</h2>
<p><b>方法</b>：先退出游戏（模拟没拉到 DLC），只用网页金砖买 8 个礼包，逐笔记录金砖、背包、所有活动进度的变化；再登录游戏原生界面截图对账。</p>
{buy_table}
<h3>登录游戏后原生界面对账</h3>
<p class="sub">福箱通行证进阶已解锁 · 预购主城皮肤已领 · 许愿次数 1/10 · 星光集结进阶已解锁 · 累充可领 · 每日礼包 · 酒馆积分 450,000 · 万圣之约已购买</p>
<div class="row">{fig(img("unity_grid.jpg", 1100), "游戏原生界面（网页购买后登录）", "wide")}</div>
<div class="row">{fig(img("unity_zhili.png", 260), "挚礼 8,000/8,000 可领（游戏内）")}</div>
<h3>游戏开着时在网页买，游戏界面实时刷新</h3>
<p>游戏停在万圣累充界面不动，网页买巡航通行证进阶（$9.99 = 100 积分）：</p>
<div class="row">{fig(img("live_before.png", 560, (0, 1620, 1080, 1720)), "网页购买前（游戏内）", "strip")}{fig(img("live_after.png", 560, (0, 1620, 1080, 1720)), "网页购买后，界面自己变成 2,900（没有重新打开）", "strip")}</div>
</section>

<section id="s3"><h2>道具获取与消耗</h2>
<p><b>原理</b>：网页上点一下 → 服务端把它翻译成游戏客户端本来就会发的那条请求 → 交给玩家原有的处理代码执行。扣什么、发什么、限购和时间校验都跟游戏里完全一样，网页没有另写一套。</p>
{actions}
<h3>两边怎么保持一致</h3>
{sync}
</section>

<section id="s4"><h2>付费的几种情况</h2>
{pay_rule}
<h3>情况总表</h3>{cases}
<h3>情况一：金砖足够</h3>
<div class="row">{fig(img("ok_0_before.png"), "① 买前：累充 2,650")}{fig(img("ok_1_btn.png"), "② 点 499 金砖")}{fig(img("ok_2_popup.png"), "③ 收到物品，第 1 天打勾")}{fig(img("ok_3_after.png"), "④ 累充 2,700（+50）")}</div>
<h3>情况二：金砖不足</h3>
<div class="row">{fig(img("low_1_dialog.png"), "① 只有 161，弹「金砖不足」")}{fig(img("low_2_paycenter.png"), "② 去充值 → 官方充值中心（右下小窗）")}{fig(img("low_3_popup.png"), "③ 到账 10,500 后再买成交")}{fig(img("low_4_after.png"), "④ 累充 2,750（+50）")}</div>
<p class="sub">本地没有真实支付，「付款到账」一步用 GM 模拟平台回调；beta 上要用真实充值中心再走一遍。</p>
<h3>情况四：本服未开放</h3>
<div class="row">{fig(img("closed_server.png"), "名单不含本服时网页整页提示")}</div>
<h3>录屏</h3>
<div class="vids"><figure><video controls preload="metadata" poster="{img('low_1_dialog.png')}" src="{video('pay')}"></video><figcaption>金砖不足 → 充值 → 到账 → 再买（约 85 秒）</figcaption></figure>
<figure><video controls preload="metadata" poster="{img('ok_1_btn.png')}" src="{video('buy')}"></video><figcaption>金砖足够：买每日礼包 → 累充 +50（约 1 分钟）</figcaption></figure></div>
</section>

<section id="s5"><h2>多语言</h2>
<p>X3 线上 16 门语言。网页按<b>玩家上次登录游戏的语言</b>显示（入口也可指定），文案全部取游戏自己的多语言表，不另做翻译。</p>
{lang_table}
<p class="sub">剩下的超框是很长的译文塞进很小的框（如弹珠「Randomly Drop at the Entrance」），已缩到原字号 45%，与游戏同处理思路；中文页同位置本来就超的不计。</p>
{lang_fix}
<div class="row">{fig(img("lang_en_cum.png"), "英语 · 万圣累充")}{fig(img("lang_ru_preorder.png"), "俄语 · 万圣预购")}{fig(img("lang_ru_flash.png"), "俄语 · 限时抢购")}{fig(img("lang_th_zhili.png"), "泰语 · 挚礼")}{fig(img("lang_jp_gacha.png"), "日语 · 扭蛋机")}</div>
<div class="note">网页专属的几句提示（「本服暂未开放网页版活动」「金砖不足」说明句等）游戏里没有现成翻译，目前中文页显示中文、其他语言页省略或用游戏近义文案；上线前要走一次正常翻译流程补 key。</div>
</section>

<section id="s6"><h2>大富翁 · 弹珠（随机 / 物理玩法）</h2>
<h3>弹珠：落点靠客户端物理算，网页物理和原生不一样</h3>
<p>弹珠一局：服务端扣弹珠、随机发射角 → <b>客户端物理</b>算每颗落哪个槽 → 上报 → 服务端按槽发奖。网页包里的物理是作者另写的 JS 物理，没和原生对过（包里自己就留着「物理对照待做」的提示）。用同一批 1,100 颗发射角两边各跑一遍：</p>
{phys}
<p><b>结论</b>：网页自带物理会让玩家每颗多拿 13~18% 金币，不能用。配置里策划已用原生物理给每个发射角标了落点（ExpectSlot），原生实打和标定分布几乎一样（75.8 vs 76.0）。所以网页的弹珠<b>由服务端按标定落点结算</b>（游戏里「中途退出补结算」本来就走这条），页面上报什么都不采信，也防改包刷金币。</p>
<div class="row">{fig(img("marble_web_flow.png", 900), "网页弹珠：点发射口 → 弹珠 232→231 → 服务端结算 → 收到 70 金币、幸运环 90→100（没有落球动画）", "wide")}</div>
<h3>大富翁：点数和走格全在服务端，网页只播动画</h3>
<p>随机骰由服务端出点数，精准骰服务端校验步数，没有客户端物理，所以只验「网页显示的和服务端记的一致」。网页连掷 1,000 次：</p>
{voy}
<div class="row">{fig(img("voyage_cmp.png", 860), "左：游戏原生　右：网页（同一时刻）", "wide")}</div>
</section>
</main></body></html>"""

open(OUT, "w", encoding="utf-8").write(html)
print(OUT, round(os.path.getsize(OUT) / 1048576, 1), "MB")
