import base64,io
from PIL import Image
def b64(p,w=None,q=82):
    im=Image.open(p).convert('RGB')
    if w: im=im.resize((w,int(im.height*w/im.width)))
    b=io.BytesIO(); im.save(b,'JPEG',quality=q); return 'data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
rows=[
("每日礼包 800035","$4.99","50","航海罗盘×10、万圣夜钥匙×20、钻石×2500、VIP点×25","全部到账（VIP点自动使用）","累充/挚礼 +50；酒馆/庆功宴/远航战备积分 +7500","✅"),
("福箱通行证进阶 130084","$9.99","100","解锁进阶轨（立即补发已达等级奖励：钥匙×5）","钥匙×5；通行证 purchased 1→3","累充/挚礼 +100；酒馆 72512 达成","✅"),
("限时抢购 211155","$4.99","50","钥匙×25、钻石×2500、VIP点×25","全部到账；该档 0/1","累充/挚礼 +50","✅"),
("许愿池 1002001","$4.99","50","钻石×2500、VIP点×5","全部到账；许愿次数 0→1、进入开奖队列","累充/挚礼 +50；酒馆 72513 达成","✅"),
("星光集结 820041","$9.99","100","解锁贵宾档（奖励靠领取）","星光集结 purchased 1→3","万圣累充/挚礼 +100（在白名单内）","✅"),
("星光集结 820029（反例）","$49.99","500","解锁至尊档","星光集结该档已购","<b>万圣累充/挚礼不涨</b>（不在白名单，符合配置）；酒馆仍 +75000","✅"),
("万圣预购 19400","$99.99","1000","南瓜灯岬皮肤、钻石×50000、万能传奇信物×30、VIP点×500","皮肤已拥有→自动折算钻石×10000（所以钻石到账 60000）；信物×30","累充 62406 达成；预购链 19400 已购，第3天免费档可领","✅"),
("万圣之约 211172","$99.99","1000","南瓜糖果屋横梁/地板/墙纸、钻石×50000、VIP点×500","三件装扮自动使用解锁；钻石×50000","<b>挚礼 8000/8000 达成可领</b>；累充 64004 达成","✅"),
("每日礼包 800035（再买一次，GM开的活动）","$4.99","50","—","又买成功（本地 GM 开活动的测试假象）","—","⚠️ 测试环境假象"),
("每日礼包 800035（再买一次，按线上 iGame 方式部署）","$4.99","—","—","<b>被拒（错误码 1010005 已达限购）</b>，同步 3 轮+重连都不重建","—","✅"),
]
tr="".join(f"<tr class={'bad' if r[-1].startswith('🔴') else ''}>"+"".join(f"<td>{c}</td>" for c in r)+"</tr>" for r in rows)
html=f"""<!doctype html><html lang=zh-CN><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>无DLC网页购买实测</title><style>
:root{{--bg:#14161c;--fg:#e8e8ee;--mut:#9aa3b5;--line:#2c3140;--bad:#5a1f24;--acc:#f0b35a}}
body{{margin:0;padding:16px;background:var(--bg);color:var(--fg);font:14px/1.6 'Microsoft YaHei',sans-serif}}
h1{{font-size:20px}}h2{{font-size:16px;color:var(--acc);margin-top:28px}}table{{border-collapse:collapse;width:100%;font-size:13px}}
td,th{{border:1px solid var(--line);padding:6px 8px;vertical-align:top}}th{{background:#1d2130;text-align:left}}tr.bad td{{background:var(--bad)}}
img{{max-width:100%;border:1px solid var(--line);border-radius:6px}}.mut{{color:var(--mut)}}.wrap{{overflow-x:auto}}code{{color:#9fd3ff}}
</style></head><body>
<h1>无 DLC 玩家走网页买礼包 · 奖励与活动到账实测</h1>
<p class=mut>2026-10-26 · 本地服 3080 · 账号 30978 · 先退出游戏客户端（模拟没有新 DLC、只开网页），全程只用网页通道金砖购买；买完再登录游戏原生界面对账。</p>
<h2>结论</h2>
<ul>
<li>8 笔网页金砖购买全部成功，金砖扣除与标价完全一致（共 $285.92）。</li>
<li>礼包内容逐项到账：普通道具直接进背包；VIP 点、岛屿皮肤、酒馆装扮这类「使用型」道具服务端自动使用；已拥有的皮肤按规则折算钻石。</li>
<li>关联活动全部按配置联动：万圣累充/挚礼只认白名单礼包（反例 820029 不涨），酒馆/庆功宴/远航战备积分照涨，通行证/星光集结进阶档解锁，许愿池次数+1，预购链推进。</li>
<li>离线期间的奖励弹窗在玩家下次登录游戏时补弹（服务端日志 <code>flush 7 pending endow(s)</code>）。</li>
<li>登录原生游戏后各界面数字与网页一致（下方截图），例：钥匙 44→114、挚礼 8000/8000 可领、累充 2500/4000、酒馆 450,000。</li>
<li>每日礼包「可以重复买」只是本地用 GM 直接开活动造成的测试假象；按线上的 iGame 方式部署后复测，第二次购买被拒，同步/重连也不再重建，<b>线上不受影响</b>。</li>
</ul>
<h2>购买 → 奖励 → 关联活动对照</h2><div class=wrap><table><tr><th>礼包</th><th>价格</th><th>累充积分</th><th>配置内容</th><th>实际到账</th><th>关联活动变化</th><th>判定</th></tr>{tr}</table></div>
<p class=mut>每日豪礼（103907/103909/103908，买 ≥$4.99 礼包）今天在之前的测试里已经完成，本轮看不到新增，要跨天后再验。</p>
<h2>⚠️ 每日礼包「重复购买」= 测试环境假象（10-27 复核）</h2>
<ul>
<li>10-26 用 GM 直接开的每日礼包（TriggerType=1「从玩家当天开始算」）：玩家身上的结束时间是「今天+时长」，和服务器活动结束时间对不上，每次活动同步都删掉重建，于是已购清零、可以重复买。</li>
<li>但这段「按当天平移时间」的逻辑只对<b>非 iGame 部署</b>的活动生效（代码条件 <code>!isArk</code>）。线上 103012/103013/103014 都是 iGame 提单（15197/15299/15324 等）。</li>
<li>10-27 按线上方式（GMDeployAsArkByCfgId）重新部署后复测：买第 1 天 → 等 3 轮同步 → 再买被拒（1010005）；游戏重连时也 0 次重建。<b>线上不受影响，不需要改代码。</b></li>
<li>本地测这类活动要用 ark 方式开（Center 上 <code>GMDeployAsArkByCfgId &lt;cfg&gt; &lt;分钟&gt; &lt;服号&gt;</code>），别用 GMAddServerActivityByCfgId。</li>
</ul>
<h2>原生游戏界面对账</h2>
<p class=mut>依次：福箱通行证 / 万圣预购 / 许愿池 / 星光集结 / 万圣累充 · 第二行：万圣累充(另一份) / 每日礼包（又显示 499 可买）/ 万圣酒馆 / 万圣之约</p>
<img src="{b64('shots/grid.jpg')}">
<p>万圣挚礼（8000/8000 可领）：</p><img style="max-width:360px" src="{b64('shots/u_100660.png',540)}">
</body></html>"""
import os
out=r'C:\ADHD_agent\KB\产出-交互原型\X3_节日活动H5兜底_20261026\实测_无DLC网页购买到账_20261026.html'
open(out,'w',encoding='utf-8').write(html); print(out, os.path.getsize(out))
