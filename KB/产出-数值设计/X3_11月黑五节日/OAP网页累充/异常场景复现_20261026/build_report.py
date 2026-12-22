# 生成「OAP 网页累充 · 异常场景复现报告」单文件 HTML（图片 base64 内嵌，可单独转发）
import base64, io, html, os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "OAP网页累充_异常场景复现报告_20261026.html")
S = r"C:/Users/linkang/AppData/Local/Temp/claude-chrome-screenshots-FDwXry"
D = r"D:/KB_录屏过程稿/产出-数值设计/X3_11月黑五节日/OAP网页累充"


def img(path, w=900):
    im = Image.open(path).convert("RGB")
    if im.width > w:
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()


IM = {
    "web_before": img(f"{S}/screenshot-1793015359210-11.jpg"),
    "web_after": img(f"{S}/screenshot-1793020056488-12.jpg"),
    "mail_detail": img(f"{D}/u05_detail.png", 420),
    "claimed": img(f"{D}/u06_claimed.png", 420),
    "mail_outage": img(f"{D}/t_mail_after_outage.png", 420),
}
E = html.escape

# (编号, 场景, 对应历史问题, 怎么测, 预期, 实际(html), 结论, 证据html)
CASES = [
    ("A1", "正常全流程：买 → 领 → 邮件 → 到账", "—",
     "网页买 $0.99（计 100）→ 网页领第 1 档 → 游戏「系统」邮件领取",
     "累计 100；邮件 3000019 附件金砖×5；领取到账",
     "累计 100；网页打勾；邮件「累充奖励」金砖×5；弹「收到物品！金砖×5」", "PASS",
     f'<div class="imgs"><img src="{IM["web_before"]}"><img class="ph" src="{IM["mail_detail"]}"><img class="ph" src="{IM["claimed"]}"></div>'),
    ("A2", "没达标就领", "P2 储蓄事故：只校验累计、不校验余额",
     "累计 100，直接调领取接口领门槛 500 的档（绕过前端）", "平台拒绝，不发奖",
     "<code>8001 not reach threshold</code>；前端点未达标的档只弹奖励说明，不发请求", "PASS", ""),
    ("A3", "重复领已领档", "重复发放",
     "第 1 档已领，再调领取接口", "拒绝", "<code>8000 reward already claimed</code>", "PASS", ""),
    ("A4", "并发连点 ×5", "P2 猿猴币购买快速点击卡两次（P2DEV-110987）",
     "同一档 5 个请求同时发", "最多成功 1 次",
     "5 次全部 <code>8000 claim too fast</code>（每人约 5 秒 1 次）；服务端日志无额外发奖", "PASS", ""),
    ("A5", "拿别的活动的奖励编号来领", "越权",
     "topup_id=2 + 活动 1 的 reward_id", "拒绝", "<code>8003 reward not belong to topup</code>", "PASS", ""),
    ("A6", "已结束（归档）活动来领", "活动结束卡点",
     "对已归档活动 1 调领取", "拒绝", "<code>5004 claim failed</code>，无发奖", "PASS", ""),
    ("B1", "游戏服没配这个档位编号", "X3 10-26 实际踩到",
     "平台已上新档、510 仍是旧配置时领第 1 档", "游戏服拒收、平台不记已领，配置上线后可重领",
     "网页 <code>Error code(5004)</code>；510 日志 <code>reward not configured: oap_topup_39</code>；平台未记已领；重新部署后重领成功、收到邮件",
     "PASS（防线有效）", ""),
    ("B2", "★ 领奖时游戏服停机（D23 2025-12-29 场景）", "D23：维护期平台调游戏失败，网页却记「已领」→ 大面积没发",
     "kadmin 下线 PlayService_510 → 调接口领第 2 档", "不能出现「平台记已领、玩家没收到」",
     "平台回 <code>5004</code>，档位仍为<b>可领</b>（status 1）；Mongo 无残留消息；510 恢复后重领成功、玩家收到邮件",
     "PASS（不会重演 D23）", ""),
    ("B3", "★ 停机时网关「借道」到别的服", "程序交接文档遗留问题「借道兜底会不会吞单」",
     "510 下线时领临时档 oap_topup_1（各分支都有此编号，借道服能认）", "借道服不能回成功后把奖励丢掉",
     "网关 <code>use valid serverID: 110 oldServerID: 510</code>；110 受理后转给 510，10 秒超时 <code>errorCode=5</code> → 回平台失败 → 不记已领；库里无残留；恢复后重领成功",
     "PASS（借道＝安全失败，不吞单）", ""),
    ("B4", "玩家离线时领奖", "离线玩家补发延迟",
     "玩家不在线，510 恢复后领两档", "奖励不丢，登录即到",
     "510 Mongo <code>ReliableMessage</code> 落库 2 条（timeOut=-1 永不过期）；登录时 <code>OnOapTopupDeliverNtf mail sent</code> ×2，库清空；邮箱出现 2 封 21:06「累充奖励」",
     "PASS",
     f'<div class="imgs"><img src="{IM["web_after"]}"><img class="ph" src="{IM["mail_outage"]}"></div>'),
    ("C1", "★ 退款后还能领累充（买 → 领 → 退款）", "防范清单「退款后返利是否回收」；P2 储蓄事故同类（白拿）",
     "10-28 PayerMax 付 $99.99（10,000 金砖，订单 T2026102803438109014999）→ 11:11 领第 3、4 档 → 控制台退款",
     "退款后累计扣回、已领返利追回或记欠款，不能继续领",
     "订单「已退款」，但①平台累计仍 <b>10,100</b>、5000/10000 两档仍<b>可领</b>（status 1）；②网关<b>没有任何退款回调</b>到游戏服（游戏服有 <code>OnNotifyRefundReq</code> 处理，但没收到）；③10,000 金砖与两档返利仍在 <code>ReliableMessage</code> 排队，玩家登录照样到账",
     "⚠ FAIL（高危）", ""),
]
TODO = [
    ("C2", "活动结束时未领的档是否自动发", "D23 规则写「忘记领取会邮件自动发放」，X3 平台是否开启未知", "问平台；或建一个 5 分钟的测试活动观察"),
    ("C3", "跨天 / 截止时刻充值是否计入", "D23 CS-291440：UTC 23:59:56 购买未计入", "活动截止避开高峰，说明里写 UTC 截止时间"),
]
FIND = [
    "停机领奖不会重演 D23：游戏服不可达时网关会「借道」另一台服，借道服把消息转给原服，原服不在就 10 秒超时回失败，平台<b>不记已领</b>，玩家可重领。",
    "离线玩家领奖走必达消息落库（永不过期），登录时发邮件，已实测。",
    "平台侧防重：已领 8000、未达标 8001、越权 8003、限流约 5 秒/人；游戏侧按 topupStageId 去重（10-23 本地服已验）。",
    "★ 退款漏洞（C1）：平台退款不扣累计、不撤已领档，且这次没有把退款通知推给游戏服 ⇒ 买满 → 领完返利 → 退款，可白拿返利（$1,000 档累计返 17,350 金砖≈$165）；若退款回调也不到，连本金金砖都扣不回。上线前必须由平台确认退款回调 + 累充扣减方案。",
    "玩家看到的失败统一是「claim failed, please try again later」(5004)，不区分原因 → 客服口径：<b>失败可稍后重领，不会丢</b>。",
    "上线顺序是唯一防线：平台先启用、游戏服配置后上 ＝ 领奖全部 5004（B1 实测）。",
    "P2 S 级事故的根因是「没有对账」→ X3 上线后每天对「发出返利金砖 ÷ 网页买入金砖」，设计上限 17.35%。",
]
LOG = """20:51:38 door  OnTopupDeliver: {"server_id":"510","reward_code":"oap_topup_1","topup_stage_id":"tsid:x3:16431:2:oap_topup_1"}
20:51:38 door  OnTopupDeliver GetRandomServiceId err: ServiceNotFound
20:51:38 door  OnTopupDeliver use valid serverID: 110 oldServerID: 510
20:51:38 PS110 OnNotifyTopupDeliverReq: PlayerId: 16431, RewardCode: oap_topup_1, ServerId: 510
20:51:38 PS110 SendMessageImpAsync: 510 … 16431 cspb.OapTopupDeliverNtf
20:51:48 PS110 OnNotifyTopupDeliverReq SendReliableMessage error: errorCode=5 playerId=16431
20:51:48 door  OnTopupDeliver Response result: msg timeout
20:51:51 web   claim → {"error_code":5004,"error_msg":"claim failed, please try again later"}   档位状态仍 st1(可领)
—— 510 恢复 ——
20:54:14 door  OnTopupDeliver Response result: msg OK  (oap_topup_40)
20:54:18 door  OnTopupDeliver Response result: msg OK  (oap_topup_1)
Mongo gs_game_510.ReliableMessage: 2 条 playerID=16431 essential=True timeOut=-1
21:06:14 PS510 OnOapTopupDeliverNtf mail sent: rewardCode=oap_topup_40 gid=8260020 mail=3000019
21:06:14 PS510 OnOapTopupDeliverNtf mail sent: rewardCode=oap_topup_1  gid=8260001 mail=3000019"""

rows = ""
for c in CASES:
    cls = "ok" if c[6].startswith("PASS") else "bad"
    rows += (f'<tr><td class="id">{c[0]}</td><td><b>{E(c[1])}</b><div class="sub">{E(c[2])}</div></td>'
             f'<td>{E(c[3])}</td><td>{E(c[4])}</td><td>{c[5]}</td><td class="{cls}">{E(c[6])}</td></tr>')
    if c[7]:
        rows += f'<tr class="ev"><td></td><td colspan="5">{c[7]}</td></tr>'
todo = "".join(f'<tr><td class="id">{t[0]}</td><td><b>{E(t[1])}</b></td><td>{E(t[2])}</td><td>{E(t[3])}</td></tr>' for t in TODO)
find = "".join(f"<li>{f}</li>" for f in FIND)
npass = sum(1 for c in CASES if c[6].startswith("PASS"))

CSS = """
:root{--bg:#f6f4ef;--card:#fff;--ink:#1f1d1a;--sub:#6b665e;--line:#e6e1d6;--gold:#b98a2c;--ok:#1f7a4d;--okbg:#e6f4ec;--bad:#a33a2a;--badbg:#f8e6e2;--th:#f3ead6;--ev:#faf8f3}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#16140f;--card:#201d17;--ink:#ece6da;--sub:#a59d8f;--line:#38322a;--gold:#d8ad55;--ok:#5cc28e;--okbg:#1b3327;--bad:#e2806f;--badbg:#3a211c;--th:#2b261d;--ev:#1b1914}}
:root[data-theme="dark"]{--bg:#16140f;--card:#201d17;--ink:#ece6da;--sub:#a59d8f;--line:#38322a;--gold:#d8ad55;--ok:#5cc28e;--okbg:#1b3327;--bad:#e2806f;--badbg:#3a211c;--th:#2b261d;--ev:#1b1914}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
.wrap{max-width:1180px;margin:0 auto;padding:28px 16px 60px}h1{font-size:26px;margin:0 0 4px}
h2{font-size:19px;margin:34px 0 10px;border-left:4px solid var(--gold);padding-left:10px}
.meta{color:var(--sub);font-size:13px}.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:14px}
.kpis{display:flex;gap:12px;flex-wrap:wrap;margin-top:16px}.kpi{flex:1 1 160px;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.kpi b{font-size:26px;display:block}
.scroll{overflow-x:auto}table{width:100%;border-collapse:collapse;background:var(--card);border:1px solid var(--line);font-size:13.5px}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top;text-align:left}th{background:var(--th);font-weight:600}
td.id{font-weight:700;color:var(--gold);white-space:nowrap}.sub{color:var(--sub);font-size:12px;margin-top:2px}
td.ok{color:var(--ok);background:var(--okbg);font-weight:600}td.bad{color:var(--bad);background:var(--badbg);font-weight:600}
tr.ev td{background:var(--ev)}.imgs{display:flex;gap:10px;flex-wrap:wrap;align-items:flex-start}
.imgs img{max-width:100%;border:1px solid var(--line);border-radius:6px}.imgs img:first-child{flex:1 1 480px;min-width:0}.imgs img.ph{width:200px;flex:0 0 auto}
code{background:rgba(185,138,44,.15);padding:1px 5px;border-radius:4px;font-size:12.5px}
pre{background:#14120e;color:#e9e2d2;padding:14px;border-radius:8px;overflow:auto;font-size:12px;line-height:1.5;white-space:pre}
ul{margin:6px 0 0;padding-left:20px}li{margin:4px 0}
"""

HTML = f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>OAP 累充异常复现</title><style>{CSS}</style></head><body><div class="wrap">
<h1>X3 黑五 · OAP 网页累充 异常场景复现报告</h1>
<div class="meta">beta 510 服 · 测试号 16431 · 平台活动 ID 2（12 档）· 2026-10-26 · 方法：网页 + 直调平台领奖接口 + kadmin 停/起服 + Loki 日志 + Mongo + Unity 游戏内邮箱</div>
<div class="card"><b>为什么做：</b>P2 出过 S 级事故《猿猴币储蓄计划存入未扣币多发返还》（多发 878 万猿猴币，连续 3 期未发现）；同平台的 D23 在 2025-12-29 维护期出现「网页显示已领、游戏没发」的大面积补偿。本报告逐个复现这些场景在 X3 上会不会发生。</div>
<div class="kpis"><div class="kpi"><b>{len(CASES)}</b>已复现场景</div><div class="kpi"><b style="color:var(--ok)">{npass} / {len(CASES)}</b>符合预期</div><div class="kpi"><b style="color:var(--bad)">1</b>高危问题（退款）</div><div class="kpi"><b>{len(TODO)}</b>待补测（需退款 / 平台确认）</div></div>
<h2>结论</h2><div class="card"><ul>{find}</ul></div>
<h2>用例与结果</h2><div class="scroll"><table><tr><th>#</th><th>场景 / 对应历史问题</th><th>怎么测</th><th>预期</th><th>实际</th><th>结论</th></tr>{rows}</table></div>
<h2>关键证据：停机 + 借道 + 离线补发（B2~B4 日志）</h2><pre>{E(LOG)}</pre>
<h2>还没测的</h2><div class="scroll"><table><tr><th>#</th><th>场景</th><th>原因</th><th>下一步</th></tr>{todo}</table></div>
<h2>测试痕迹</h2><div class="card">beta 活动 2 已还原（12 档、第 2 档门槛回到 500、临时档 oap_topup_1 已删）；测试号 16431 第 1、2 档显示已领（测试数据，仅 beta）。</div>
</div></body></html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(HTML)
print(OUT, os.path.getsize(OUT) // 1024, "KB")
