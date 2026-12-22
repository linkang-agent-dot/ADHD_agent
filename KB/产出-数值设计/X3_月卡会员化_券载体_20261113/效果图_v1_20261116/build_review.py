"""评审页：单文件自包含 HTML（图片全部 data:image/jpeg;base64 内嵌）。"""
import base64, io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
IMG = ROOT / 'img'
OUT = ROOT / '节日折扣券_效果图v3.1_单文件_20261116.html'


def uri(name, w=900):
    im = Image.open(IMG / f'{name}.png').convert('RGB')
    if im.width > w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=88)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


def fig(name, cap):
    return f'<figure><img src="{uri(name)}" alt="{name}"><figcaption><b>{name.split("_")[0]}</b> {cap}</figcaption></figure>'


SECTIONS = [
    ('0. 折扣券图标（A / B 选一张）', '11-16 砍掉月卡后，券图去掉月卡宝箱，只留金色剪角票券 + 大「%」。几档折扣（20% 和 25%）共用这一张图，图上不印数字，靠礼包上的「xx% OFF」角标区分。下面所有效果图里的券都已换成 A 版。', [
        ('0a_券图标候选A_v2', 'A 版：三张叠放，票面更斜。'),
        ('0b_券图标候选B_v2', 'B 版：两张叠放，更平。'),
    ]),
    ('1. 领券页（类似双倍券，按时间和任务领券）', '每轮（低谷窗口 2 天）登录领 1 张、窗口内累充 $5 再领 1 张，本轮内有效。活动外层照黑五多倍券：两个子页「领券 / 礼包专区」。领券页底图是现役任务页（UIActvTaskTemplate），按钮是现役绿「领取」/ 蓝「前往」。顶部一条显示持有几张、最近一张多久后过期（用户定：券有时限，在领券界面能看到）。', [
        ('5_领券页', '圣诞前两个窗口示例：已领取（显示本轮剩余时间）/ 可领取 / 下一轮没开（按钮置灰写开放日期）。'),
    ]),
    ('2. 礼包专区', '版式沿用黑五多倍券专区定稿。每张卡右上角「xx% OFF」（现役 ROI 角标换字），按钮里划线原价 → 新价格，按钮上方是「使用折扣券」复选框，默认勾上。每张卡写「不计入每日充值」。礼包是已定礼包池 v0.2 里的真实礼包。', [
        ('3_折扣专区', '勾选状态。存钱罐照现役一张卡左右切档。'),
    ]),
    ('3. 原礼包界面：「使用折扣券」复选框', '用户定：买东西时加一个打折复选框，原礼包界面和专区都放。照 SS：默认勾选；持券却不勾、点购买时弹二次确认。底图是 11-16 MuMu 现役实机截图（测试包是繁体）。', [
        ('4a_原礼包_罗盘连锁_勾选用券', '勾选：按钮显示 $4.99 划线 → $3.99，积分按实付（40）。'),
        ('4b_原礼包_罗盘连锁_不勾选', '不勾：按钮回到原价 $4.99，积分 50。'),
        ('4c_原礼包_不勾选点购买_二次确认', '不勾点购买：弹「确认不使用折扣券，按原价购买吗？」，两个按钮：使用折扣券 / 原价购买。'),
        ('4d_原礼包_存钱罐_勾选用券', '存钱罐：复选框在按钮上方，「25% OFF」角标在按钮右上角（用户定）。'),
    ]),
]

CSS = '''
:root{--bg:#f6f1e7;--fg:#2b2117;--mute:#6f6253;--card:#fffaf0;--line:#e3d6bf;--acc:#b5651d;--pend:#d6246e}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#1b1712;--fg:#efe6d6;--mute:#b3a58f;--card:#262019;--line:#3b3127;--acc:#e0a050;--pend:#ff5c9e}}
:root[data-theme="dark"]{--bg:#1b1712;--fg:#efe6d6;--mute:#b3a58f;--card:#262019;--line:#3b3127;--acc:#e0a050;--pend:#ff5c9e}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 "PingFang SC","Microsoft YaHei",sans-serif}
main{max-width:1180px;margin:0 auto;padding:24px 16px 80px}
h1{font-size:26px;margin:0 0 6px}h2{font-size:20px;margin:40px 0 6px;color:var(--acc)}
.lead{color:var(--mute);margin:0 0 16px}.box{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 18px;margin:14px 0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr));gap:16px;margin-top:12px}
figure{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
figure img{display:block;width:100%;height:auto;cursor:zoom-in}figcaption{padding:10px 12px;font-size:14px;color:var(--mute)}figcaption b{color:var(--fg)}
table{border-collapse:collapse;width:100%;font-size:15px}.box{overflow-x:auto}td,th{border:1px solid var(--line);padding:6px 10px;text-align:left}th{background:var(--card)}
.pend{color:var(--pend);font-weight:700}tr.hl td{background:rgba(214,170,40,.22);font-weight:700}.hl{background:rgba(214,170,40,.3);padding:0 6px;border-radius:4px}.flow{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.flow span{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:4px 12px}
ul{margin:6px 0;padding-left:20px}
#zoom{position:fixed;inset:0;background:rgba(0,0,0,.85);display:none;align-items:center;justify-content:center;z-index:9;cursor:zoom-out}#zoom img{max-width:96vw;max-height:96vh}
'''


def build():
    parts = [f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
             f'<title>节日折扣券效果图</title><style>{CSS}</style></head><body><main>',
             '<h1>节日折扣券 · 效果图 v3.1</h1>',
             '<p class="lead">2026-11-16 · X3 · 独立领券活动（不绑月卡）· 只是效果图，没改代码、prefab、配置</p>',
             '<div class="box"><b>玩家看到的顺序</b><div class="flow"><span>活动开放（独立活动，有 HUD 入口）</span>→<span>领券页：到日期登录 / 做任务领券</span>→'
             '<span>领到的券开始倒计时，领券页能看到剩余时间</span>→<span>礼包专区或原礼包界面：勾选「使用折扣券」按折后价买</span>→<span>券用掉或到期消失</span></div>'
             '<p style="margin:8px 0 0">11-16 用户与 leader 对过：<b>砍掉月卡</b>，不做月卡领券、不和月卡绑定；所有人都能领券。</p></div>']
    for title, lead, figs in SECTIONS:
        parts.append(f'<h2>{title}</h2><p class="lead">{lead}</p><div class="grid">')
        parts += [fig(n, c) for n, c in figs]
        parts.append('</div>')
    parts.append('''<h2>4. 投放张数与有效期（11-16 用户定）</h2><div class="box">
<table><tr><th>节日</th><th>低谷窗口</th><th>每轮发券</th><th>每人最多</th></tr>
<tr><td>黑五第三周</td><td>11-30～12-01、12-03～04（2 轮）</td><td rowspan="2">登录 1 张 + 本轮累充 $5 再 1 张</td><td>4 张</td></tr>
<tr><td>圣诞</td><td>12-08～09、12-13～14、12-18～19、12-23～24、12-29～30（5 轮）</td><td>10 张</td></tr></table>
<p style="margin:8px 0 0"><b>有效期 = 当前这一轮</b>：每轮 2 天，本轮领到的券到本轮结束统一过期回收，不能留到下一轮。<br>
文案建议：道具说明「购买指定礼包时勾选使用，可享受折扣。限本轮折扣开放期间使用，过期自动回收。」；领券页顶部「持有折扣券 ×N · 本轮 1D 12:30:00 后结束」；任务行「本轮有效：12 月 9 日 23:59 前使用」，已领后显示「剩余 1D 12:30:00」。<br>
<b>让利估算</b>（万圣口径、不计新增购买）：v0.2 礼包池全打折上限约 $1.5 万（池流水 $6.3 万）；$49.99 / $99.99 档单子少（共约 350 单），每人 3～5 张就盖住，所以发到 10 张让利基本封顶，多出的券主要用来拉原本不会买的单。</p>
<p class="pend" style="margin:8px 0 0">待定：累充门槛（图里按 $5，即买一个 $4.99 就够）；窗口日期以最终排期为准。</p></div>''')
    parts.append('''<h2>5. 还没定 / 看图时注意</h2><div class="box"><ul>
<li>已定：能用券的礼包池=折扣专区_SKU梳理_v0.2（9 块 22 包：福箱连锁、钥匙直购、存钱罐、抽奖券、罗盘连锁、朗姆酒券、许愿池、弹弹乐连锁、弹弹乐锚点）；折后价按上面的阶梯逐个对价位。</li><li class="pend">待定：每一批对应池里哪一两块。图里按方案 v0.7 ⑥ 的建议画「大富翁期这批 = 罗盘连锁 + 存钱罐」（开箱期建议福箱连锁 + 钥匙直购）。</li><li>已定：存钱罐界面角标放购买按钮右上角（用户 11-16）。专区里的存钱罐卡仍和其他卡一样放卡片右上角：按钮右侧有切档箭头、上方有用券提示，放按钮角上会压住。</li>
<li class="pend">待定：累充门槛（按 $5 画）、窗口日期以最终排期为准。</li>
<li class="pend">待定：实现路线（只做折扣入口，还是真建两个礼包）。不影响画面。</li>
<li>图上粉色小签是评审标注，不是游戏里的元素。</li>
<li>原品没有、这次新加的：领券页内容（套现役任务页）、礼包专区（从多倍券专区改）、「使用折扣券」复选框（现役 Toggle 切图）和不勾时的确认弹窗（现役羊皮纸弹窗）。「xx% OFF」用现役 ROI 角标换字，划线价是现役购买按钮自带的折扣显示。</li>
<li>领券页、专区是简体截图；原礼包界面是 MuMu 测试包截图（繁体）。</li>
<li>v1→v2 改了什么：①去掉 v1 额外叠加的红色签，OFF 改写在现役 ROI 角标上 ②原礼包和专区按钮都改成划线原价 → 新价格 ③礼包换成已定礼包池里的真实礼包和真实价位 ④专区卡片去掉标题后的小字 ⑤专区卡片加 OFF 角标。v1 页面保留在同目录。</li><li>v2→v2.1：按用户反馈把「xx% OFF」角标缩小一号并收到右上角，原「700%」章已抹掉；用券提示让开角标。逐张核过：角标不压按钮、用券提示、礼包名、道具格。</li><li>v2.1→v2.2：角标不分有卡没卡，统一只写「xx% OFF」；有卡没卡的区别只在按钮上方提示（持卡「拥有圣诞惊喜券,可X折购买」/ 没卡「开通月卡领券后可用」）和券图标。</li><li>v2.2→v2.3：存钱罐角标放到购买按钮右上角，去掉「位置待定」。</li><li>v2.3→v2.4：页末并入「折扣专区 SKU（模块级）」，原第 5 节折扣阶梯移到那里。</li><li>v2.4→v2.5：原礼包界面按钮上方的用券提示改成在按钮正上方居中（用户指出没居中），角标略上移让位。</li><li>v2.5→v2.6：新做折扣券图标（A/B 两版放在第 0 节），所有效果图里的券图换成 A 版。</li><li>v2.6→v2.7：页末加「SS 礼包折扣参考」（只看规则逻辑，出自 SS 拆包的配置表和脚本）。</li><li>v3.0→v3.1：投放定为每轮登录 1 + 累充 1、有效期=本轮（圣诞最多 10 张、黑五 W3 4 张）；领券页按圣诞窗口重画。</li><li>v2.9→v3.0：<b>砍掉月卡</b>（11-16 用户与 leader 定）：删月卡卡面节日条、惊喜弹窗、没卡引导；改成独立活动的领券页 + 礼包专区 + 原礼包「使用折扣券」复选框（默认勾、不勾二次确认）；券图换成不带月卡元素的版本。v2.9 页面保留。</li><li>v2.8→v2.9：$49.99 档确认按 25% 标；SS 券来源补全（福利任务 12 张、剧场准备 8 张，合计约 52 张）。</li><li>v2.7→v2.8：高价位照 SS 统一 25%（$99.99→$74.99、$49.99→$34.99 标 25%）；补 SS 多张券的来源（通行证免费线 32 张）。</li>
</ul></div>''')
    parts.append('''<h2>6. 折扣专区 SKU（模块级）</h2>
<p class="lead">来源：折扣专区_SKU梳理_v0.2（以万圣为基线选块，用户 11-13 定 FINAL）＋ 11-13 定稿的折扣阶梯。v0.2 表里「统一 8 折」的折后价已作废，以下面阶梯为准。</p>
<div class="box"><b>折扣阶梯（已定）</b><table><tr><th>原价</th><th>折后价</th><th>OFF</th></tr>
<tr><td>$4.99</td><td>$3.99</td><td>20%</td></tr><tr><td>$9.99</td><td>$7.99</td><td>20%</td></tr><tr><td>$19.99</td><td>$14.99</td><td>25%</td></tr>
<tr><td>$49.99</td><td>$34.99</td><td>25%（用户确认按 25% 标；实际让利 30%）</td></tr><tr><td>$99.99</td><td>$74.99</td><td>25%</td></tr></table>
<p style="margin:8px 0 0">$4.99 以下不折；要折就整块礼包一起折；<b>高价位（$19.99 起）照 SS 统一 25%（用户 11-16 定）</b>；$34.99 / $74.99 新价位已就绪（PackPrice 117/118，iOS 世界版审核中）。折后单笔不计入每日充值。</p></div>
<div class="box"><b>进专区（9 块）</b>　<span class="hl">高亮</span>=黑五第三周实际能用的块<table><tr><th>#</th><th>模块</th><th>类型</th><th>价位档</th><th>和原礼包互斥</th></tr>
<tr><td>1</td><td>福箱 · 连锁礼包</td><td>连锁</td><td>4.99 / 9.99 / 19.99 / 49.99 / 99.99</td><td>是</td></tr>
<tr><td>2</td><td>福箱 · 钥匙直购</td><td>代币直购</td><td>4.99 / 9.99 / 19.99</td><td>否</td></tr>
<tr class="hl"><td>3</td><td>大富翁（航海之路）· 罗盘连锁</td><td>连锁</td><td>4.99 / 9.99 / 19.99</td><td>是</td></tr>
<tr class="hl"><td>4</td><td>大富翁 · 存钱罐</td><td>存钱罐</td><td>19.99 / 49.99</td><td>是</td></tr>
<tr><td>5</td><td>大富翁 · 抽奖券直购</td><td>代币直购</td><td>4.99 / 9.99</td><td>否</td></tr>
<tr><td>6</td><td>弹珠（弹弹乐）· 连锁礼包</td><td>连锁</td><td>4.99 / 9.99 / 19.99</td><td>是</td></tr>
<tr><td>7</td><td>弹珠 · 代币直购</td><td>代币直购</td><td>4.99</td><td>否</td></tr>
<tr><td>8</td><td>猜酒杯 · 朗姆酒券直购</td><td>代币直购</td><td>4.99 / 9.99</td><td>否</td></tr>
<tr><td>9</td><td>许愿池</td><td>许愿池</td><td>4.99</td><td>是</td></tr>
<tr class="hl"><td>—</td><td>星璃老虎机 · 币连锁（黑五新玩法）</td><td>连锁</td><td>—</td><td>是</td></tr></table>
<p style="margin:8px 0 0">换节日时按「同玩法」对位。黑五第三周实际能用的 = 大富翁罗盘连锁、大富翁存钱罐、星璃老虎机币连锁（老虎机是黑五新玩法，按连锁对位进专区）。</p></div>
<div class="box"><b>不进</b><table><tr><th>礼包</th><th>为什么不进</th></tr>
<tr><td>通行证（巡航 / 福箱 / 猜酒杯 / 星光巡演 BP）</td><td>一次性必买，打折等于纯让利</td></tr>
<tr><td>预购、典藏皮肤</td><td>外显一次性</td></tr>
<tr><td>成就礼包</td><td>带机制，单次购买</td></tr>
<tr><td>每日礼包</td><td>单次限购</td></tr>
<tr><td>猜酒杯酒窖本体</td><td>每人只买一次</td></tr>
<tr><td>扭蛋、星光集结</td><td>未定，先不进</td></tr>
<tr><td>限时抢购</td><td>本身已是特价</td></tr></table></div>
<div class="box"><b class="pend">仍待定</b>：每一批券对应上面哪一两块。建议跟当期低谷玩法走：开箱期 → 1 福箱连锁 + 2 钥匙直购；大富翁期 → 3 罗盘连锁 + 4 存钱罐（本页效果图按大富翁期画）。</div>''')
    parts.append('''<h2>7. SS 礼包折扣参考（规则逻辑）</h2>
<p class="lead">出处：gamelab 上 SS 1.27.200 拆包（配置表 activity_coupon_package_configs / itemlist / item_expired_* / activity_discount_iap*，脚本 rewardcouponpackagecomponent.lua / iapanniversarydiscountmodule.lua，本地化文本）。只看礼包折扣的规则逻辑，不看界面。逐条出处见 SS折扣券调研_20261116/README.md。</p>
<div class="box"><table><tr><th>项</th><th>SS 怎么做</th><th>我们（已定 / 现状）</th><th>借不借</th></tr><tr><td>券和礼包怎么挂</td><td>原礼包、券礼包是<b>两个独立 SKU</b>，内容逐档相同，券礼包挂更低的现有价位；一行配置把两者和券道具绑在一起</td><td>路线 A（下单原礼包 + 带券按折后价）/ B（真建两个礼包）还没定</td><td>参考：B 路线 SS 已成熟跑通（打折券、翻倍券共用一套）。不替用户选路线，作为 A/B 的证据</td></tr><tr><td>折扣力度怎么定</td><td>按块绑一种券：低价块 50%、高价块 25%、超值块 30%；显示的 % 是取整后的展示值</td><td>按价位阶梯：低价 20%，高价统一 25%（11-16 照 SS 改）</td><td><b>已借</b>：高价位统一 25%（$49.99 档实际 30% 也标 25%）；低价 $4.99 / $9.99 仍 20%</td></tr><tr><td>折后价落在哪</td><td>全部落现有价位；SS 价位表本来就有 $14.99 / $29.99 / $34.99 / $74.99</td><td>$34.99、$74.99 新价位已就绪（117/118）</td><td><b>已借</b>：$99.99 档改成 $74.99（原定 $64.99）；$34.99 / $74.99 SS 都有现成先例</td></tr><tr><td>券道具</td><td>每种力度一个道具（20/25/30/40/50%），图标只分大 / 中 / 小三档</td><td>一张通用券图，力度写在角标上（v2.6）</td><td>可选借鉴：大额券用更醒目的图标。不强制</td></tr><tr><td>有效期</td><td>统一截止日期回收（节日窗口 10-13～10-25），到期每张换一个补偿道具并发邮件</td><td>每批窗口约 2 天，用掉或过期即消失</td><td>可借：到期发邮件提醒。补偿按我们自己的回收规则另定</td></tr><tr><td>一次用几张</td><td>一次购买扣 1 张；一个礼包只认一种券</td><td>一单一张、每窗口每人 1 张</td><td>一致</td></tr><tr><td>能用哪些礼包</td><td>配置白名单，逐礼包组映射</td><td>v0.2 礼包池 9 块（已定）</td><td>一致</td></tr><tr><td>下单时怎么选券</td><td>购买页有「使用券」<b>勾选框，默认勾上</b>；勾着买券礼包，没勾买原礼包；<b>持券不勾会弹确认</b>「使用折扣道具可使价格降低，确认不使用道具继续购买吗？」；券不够点勾选跳获取途径</td><td>11-16 已定：加「使用折扣券」复选框，默认勾、不勾二次确认（见第 3 节）</td><td><b>已借</b>：解决现役「持券自动吃第一笔」的问题</td></tr><tr><td>限购 / 互斥</td><td>原礼包和券礼包各有自己的限购次数；服务端是否互斥没看到代码（未核）</td><td>连锁、许愿池、存钱罐互斥，共用一份计数（已定）</td><td>不借，保持已定</td></tr><tr><td>券从哪来</td><td>全部免费，节日开头就给，量很大：①<b>周年通行证免费线</b> 4 阶段，每阶段 3 张 25% + 3 张 30% + 2 张 50%，共 32 张；②<b>福利任务</b> 4 期，每期积分宝箱第 1 档 1 张 30%、第 2 档 2 张 50%（做一两个任务就到），共 12 张；③<b>剧场准备</b>（周年目标活动，4 阶段）个人进度第 1 档、全服进度第 1 档各 1 张 50%（登录第 2 天即到），共 8 张。<b>一个不付费玩家合计约 52 张</b>，其中 50% 券 24 张；<b>不是会员发</b></td><td>11-16 改：所有人都能领，按时间（如 11-30 登录）和任务领券，不和月卡绑定</td><td><b>已借方向</b>：免费领、任务给券；张数和任务待定。SS 给得很多（约 52 张），靠每个礼包限购 1~2 次控让利</td></tr><tr><td>和月卡的关系</td><td>反方向：有「超级月卡优惠券」，用券<b>半价买月卡</b>；没找到月卡发礼包折扣券</td><td>11-16 砍掉月卡，不再绑定</td><td>与 SS 一致：折扣券和月卡无关</td></tr><tr><td>付费解锁折扣（另一种形式）</td><td>「折扣快乐购」：先买同价位「激活礼包」（限购 1），同档自选礼包降一档价位；窗口 3 天；不买激活直接买原价会弹确认</td><td>不做付费解锁（月卡已砍）</td><td>仅作参考：SS 另有「买激活礼包解锁折扣」这种玩法</td></tr><tr><td>累充 / 充值点</td><td>每个价位有自己的充值点数，券礼包走低价价位，按实付计（推断）</td><td>按实付；$3.99 不计每日充值（已定）</td><td>一致</td></tr></table>
<p style="margin:8px 0 0"><b>最值得借的一条</b>：SS 下单时「使用券」默认勾选、持券不用要二次确认。我们现役「持券自动吃第一笔」的问题，用这个办法就能解。<br>
<b>拿不到的</b>：服务端扣券、互斥、退款逻辑（客户端包里没有）；券的实际投放数量没逐一追。</p></div>''')
    parts.append('<div id="zoom"><img alt=""></div><script>const z=document.getElementById("zoom"),zi=z.querySelector("img");'
                 'document.querySelectorAll("figure img").forEach(i=>i.onclick=()=>{zi.src=i.src;z.style.display="flex"});z.onclick=()=>z.style.display="none";</script>')
    parts.append('</main></body></html>')
    OUT.write_text(''.join(parts), encoding='utf-8')
    print(OUT, OUT.stat().st_size)


if __name__ == '__main__':
    build()
