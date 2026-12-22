from pathlib import Path
import json,threading
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
src=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\皮肤投放盘点_20261209')/'template.html'
css=src.read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
imgs=json.loads(Path('投放图素材.json').read_text())
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 一月皮肤投放时间轴 v0.3</title><style>"""+css+"""
header{padding:20px 32px 16px}header h1{margin:0}main{padding:0 28px 24px}.g-in{min-width:1220px}.g-row{grid-template-columns:245px 1fr}.g-ov{left:245px}.grp .g-track{height:27px}.g-row.grp{min-height:28px}.g-name{padding-left:6px}.g-bar{cursor:pointer;justify-content:center}.g-bar:hover{filter:brightness(1.4)}.g-bar.st-pending{border-style:dashed}.g-ticks i{white-space:nowrap}.gantt{padding-bottom:10px}.g-name small{font-size:12px}h2{margin:12px 0 8px}dialog{background:var(--panel);color:white;border:1px solid var(--line);border-radius:14px;width:min(400px,90vw);text-align:center}dialog::backdrop{background:#030711bb}dialog img{max-height:50vh;max-width:90%}button{background:#293a53;border:0;padding:6px 14px;border-radius:6px;cursor:pointer}footer{color:var(--mut);margin-top:10px;font-size:12px}.g-bar:focus{outline:2px solid white}.g-bar span{font-size:12px}.g-bar img{margin:0}.g-phase b{top:1px}
</style><header><h1>X3 <em>27 年 1 月</em> · 皮肤投放盘点</h1>新年烟花季　/　排期草案 v0.3　 ·　 2026.12.14　　开箱首发　→　挖孔　→　老虎机二期</header><main>
<h2>投放时间轴 <small><span style="color:#3ecf8e">● 已有投放口</span>　　 <span style="color:#f5a524">┄ 拟投放 / 款式待定</span>　　 <span style="color:#7aa2ff">● 玩法档期</span>　　点击横条查看卡面或安排</small></h2>
<div class="gantt"><div class="g-in">"""
def pos(i):return str(100*i/31)+'%'
page+='<div class="g-row head"><div class="g-name">活动 / 获取方式</div><div class="g-ticks">'+''.join(f'<i style="left:{pos(i+.5)}">1/{i+1}</i>' for i in range(31))+'</div></div>'
def group(n):
 global page
 page+=f'<div class="g-row grp"><div class="g-name"><b>{n}</b></div><div class="g-track"></div></div>'
def row(n,a,b,sub,label,st='play',id='',note=''):
 global page
 icon=f'<img src="{imgs[id+"5"]}" alt="">' if id else ''
 page+=f'<div class="g-row"><div class="g-name">{n}<small>01.{a:02} – 01.{b:02} · {sub}</small></div><div class="g-track"><button class="g-bar st-{st}" style="left:{pos(a-1)};width:{pos(b-a+1)}" data-id="{id}" data-info="{note}" title="{n} · {sub}">{icon}<span>{label}</span></button></div></div>'
group('01　圣诞延续 · 仅列一月在投日期')
row('圣诞挚礼 · 赛米拉',1,3,'累充 $800 档','酒红蔷薇','live','101710')
row('圣夜纪念册 S1 · 柳柳',1,3,'皮肤礼包','极光灵鹿','live','101404')
row('异族排行 · 弗莱彻',1,3,'累计 1350 分','圣夜猎红','live','103005')
row('异族排行 · 霍普金斯',1,3,'跨服榜 TOP 50','圣夜兔影','live','103407')
group('02　一月皮肤与返场')
row('钓鱼大师二期 · 皮肤礼包',4,10,'跟随钓鱼活动','钓鱼礼包 · 款式待核','pending')
row('元旦阶梯礼包 · 卡蜜拉',11,17,'103901 · 获取方式暂定','星马赐福 · 卡蜜拉','pending','103901','元旦皮肤归属一月已定。建议 1 月 1–3 日预告，11 日开启阶梯礼包，档位待定。')
row('节日累充 · 主城返场',11,31,'贯穿大奖 · 末周重点展示','主城款式待选　 /　1 月 25 日起主推','pending')
row('节日集市 · 行军返场',18,31,'第二周加入兑换','行军款式待选','pending')
group('03　每周玩法与配套')
row('钓鱼大师二期 ＋ 贬值转盘',4,10,'圣诞第 4 周 · 已定档','钓鱼二期 ＋ 贬值转盘',note='钓鱼补给和转盘沿用原档。')
row('开箱',11,17,'新年第 1 周 · 复开','开箱 ＋ 每日礼包',note='开箱首发，保留开箱补给，每日礼包仅开七天。')
row('挖孔',18,24,'新年第 2 周 · 复开','挖孔 ＋ 铲子补给')
row('烟花赛 · 超级全垒打',18,24,'新增候选 · 待评估','烟花赛（候选）','pending',note='先确认最高成绩榜和幸运数字榜能否复用。若来不及，第二周只开挖孔。')
row('老虎机二期',25,31,'新年第 3 周 · 复开','老虎机二期 ＋ BP',note='搭配转币礼包，拟在入口展示当前倍率可转次数。')
row('猜酒杯',25,29,'副玩法 · 5 天','猜酒杯')
row('新年签到 ＋ 集市 ＋ 累充',11,31,'贯穿三周 · 21 天','签到 / 集市 / 累充　 ·　最后两天提醒兑换')
page+='<div class="g-ov">'+''.join(f'<div class="g-phase" style="left:{pos(i)}"><b>{n}</b></div>' for i,n in [(0,'跨年'),(3,'圣诞 W4'),(10,'新年 W1'),(17,'新年 W2'),(24,'新年 W3')])+'</div></div></div>'
page+="""<footer>沿用 12 月皮肤盘点模板 · 绿色表示已有配置投放口，实际开放以运营排期为准。元旦卡蜜拉归属一月已定，具体挂法待定。弹珠二期留待下期评估。</footer></main>
<dialog><h2></h2><img><p></p><div></div><form method="dialog"><br><button>关闭</button></form></dialog><script>
const art="""+json.dumps({k[:-1]:v for k,v in imgs.items() if k.endswith('9')})+""",d=document.querySelector('dialog');
document.querySelectorAll('.g-bar').forEach(b=>b.onclick=()=>{let i=b.dataset.id,m=d.querySelector('img');m.hidden=!i;if(i)m.src=art[i];d.querySelector('h2').textContent=b.title;d.querySelector('p').textContent=b.textContent+(i?' · '+i:'');d.querySelector('div').textContent=b.dataset.info;d.showModal()});d.onclick=e=>{if(e.target===d)d.close()}
</script></html>"""
out=Path('一月皮肤投放时间轴_v0.3.html')
out.write_text(page,encoding='utf8')
s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 t=b.new_page(viewport={'width':1550,'height':900})
 t.goto(f'http://127.0.0.1:{s.server_port}/'+out.name)
 print(t.eval_on_selector_all('.g-bar','bs=>bs.filter(b=>b.scrollWidth>b.clientWidth).map(b=>b.innerText)'))
 t.screenshot(path='一月皮肤投放时间轴_v0.3.png',full_page=True)
 for el in t.locator('.g-bar img').all():
  el.click(timeout=1800)
  t.wait_for_function('document.querySelector("dialog img").naturalWidth>0',timeout=2000)
  t.keyboard.press('Escape')
 b.close()
s.shutdown()
