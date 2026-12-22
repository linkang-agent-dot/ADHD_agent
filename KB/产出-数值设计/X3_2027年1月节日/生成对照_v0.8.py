from pathlib import Path
import json,threading,base64,datetime as dt
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
src=Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_12月圣诞节\皮肤投放盘点_20261209')
css=(src/'template.html').read_text(encoding='utf-8').split('<style>')[1].split('</style>')[0]
d=json.JSONDecoder().raw_decode((src/'demo/index.html').read_text(encoding='utf8').split('const D=')[1])[0]
imgs=json.loads(Path('投放图素材.json').read_text())
names={c['id']:c['name'] for c in d['cards']}
names.update({'103901':'星马赐福·卡蜜拉','103005':'圣夜猎红·弗莱彻','103407':'圣夜兔影·霍普金斯','101404':'极光灵鹿·柳柳'})
for c in d['cards']:
 for suf,key in [('5','ch'),('9','f')]:
  path=c.get(key) or c.get('f') or c.get('ch')
  if path and (src/'demo'/path).is_file() and c['id']+suf not in imgs: imgs[c['id']+suf]='data:image/webp;base64,'+base64.b64encode((src/'demo'/path).read_bytes()).decode()
page="""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>X3 一月与十二月投放对照 v0.8</title><style>"""+css+"""
header{padding:16px 3%}header h1{font-size:24px}main{padding:0 3% 28px}button{border-radius:7px;background:#24334c;padding:6px 16px;border:0;cursor:pointer}button.active{background:#edca7e;color:#162035}h2{margin:16px 0 8px}.g-row{grid-template-columns:265px 1fr;min-height:41px}.g-ov{left:265px}.g-in{min-width:990px}.gantt{padding-bottom:8px}.g-track{height:41px}.grp .g-track{height:25px}.g-name{padding-left:6px}.g-ticks i{white-space:nowrap}.g-bar{justify-content:center;top:5px;cursor:pointer}.g-bar:hover{filter:brightness(1.35)}.g-bar.st-pending{border-style:dashed}.g-bar span{font-size:12px}.compare{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.compare div{background:var(--panel);padding:12px 16px;border-radius:10px;border-top:2px solid #5978b4}.compare b{color:var(--gold)}.compare p{margin:5px 0}.compare small,footer{color:#abbad1}.compare strong{color:#ffca84}footer{margin-top:12px}dialog{background:var(--panel);color:white;border:1px solid var(--line);border-radius:14px;text-align:center;max-width:90vw}dialog::backdrop{background:#030711bb}figure{display:inline-grid;max-width:170px;margin:6px;font-size:12px}figure img{width:100%;height:210px;object-fit:contain}article[hidden]{display:none} @media(max-width:820px){.compare{grid-template-columns:1fr}}@media print{header button{display:none}body{print-color-adjust:exact}}
</style><header><h1>X3　<em>一月新年季 × 十二月圣诞季</em>　投放对照　<span style="font-size:14px">v0.8</span></h1>
<button class="active" onclick="view(0)">三周对照</button> <button onclick="view(1)">只看一月</button> <button onclick="view(2)">只看十二月</button>　 <span style="color:#3ecf8e">● 已有投放口</span>　<span style="color:#f5a524">┄ 候选或待核</span>　<span style="color:#7aa2ff">● 玩法与配套</span>　点击横条查看详情</header><main>
<article id="summary"><h2>同周对照 <small>两期各 21 天，按周一对齐。十二月取圣诞排期，一月为讨论稿。</small></h2><div class="compare">
<div><b>W1　开场奖励</b><p>12 月　福箱积分榜投赛米拉，另有凌霜礼包。</p><p>1 月　开箱＋盖楼，卡蜜拉暂挂阶梯。</p><strong>待补　开箱本身的大奖、保底和获取方式。</strong></div>
<div><b>W2　玩法与兑换</b><p>12 月　挖孔投海妖和航迹，工坊另投主城。</p><p>1 月　挖孔＋超级全垒打，小额玩法对标圣诞转盘。</p><strong>待补　挖孔奖励、行军款式和兑换币来源。</strong></div>
<div><b>W3　收官奖励</b><p>12 月　异族排行投两款皮肤，另有柳柳礼包。</p><p>1 月　老虎机二期配猜酒杯，主推新年藏宝图累充。</p><strong>待补　老虎机 BP 大奖、藏宝图主城款式与档位。</strong></div></div>
<footer>集市随对应活动开放和结束。暂按三周主玩法分别列出，逐期核对兑换币来源、价格和回收时间。十二月另有预购、两个收藏活动及网页返利，一月未列，暂不默认复开。</footer></article>"""
used=set()
def start(title,day,labels):
 global page,base
 base=day
 page+='<article><h2>'+title+'</h2><div class="gantt"><div class="g-in"><div class="g-row head"><div class="g-name">活动 / 获取方式</div><div class="g-ticks">'
 for i in range(21):
  t=day+dt.timedelta(days=i)
  page+=f'<i style="left:{(i+.5)/21*100}%">{t.month}/{t.day}</i>'
 page+='</div></div><div class="g-ov">'+''.join(f'<div class="g-phase" style="left:{i*100/3}%"><b>W{i+1}　{n}</b></div>' for i,n in enumerate(labels))+'</div>'
def group(n):
 global page
 page+=f'<div class="g-row grp"><div class="g-name"><b>{n}</b></div><div class="g-track"></div></div>'
def row(n,a,b,sub,label,st='play',ids='',note=''):
 global page
 ids=ids.split() if isinstance(ids,str) else ids
 used.update(ids)
 icons=''.join(f'<img src="{imgs[k+"5"]}" alt="{names[k]}" title="{names[k]}">' for k in ids)
 date=lambda i:(base+dt.timedelta(days=i-1)).strftime('%m.%d')
 page+=f'<div class="g-row"><div class="g-name">{n}<small>{date(a)} – {date(b)} · {sub}</small></div><div class="g-track"><button class="g-bar st-{st}" style="left:{(a-1)*100/21}%;width:{(b-a+1)*100/21}%" data-ids="{" ".join(ids)}" data-note="{note}" title="{n}　{date(a)} – {date(b)}　{sub}">{icons}<span>{label}</span></button></div></div>'
def end(note):
 global page
 page+='</div></div><footer>'+note+'</footer></article>'
start('一月　01.11 – 01.31 <small>新年烟花季 · 草案</small>',dt.date(2027,1,11),['开箱＋盖楼','挖孔＋超级全垒打','老虎机二期'])
group('01　皮肤与返场')
row('元旦阶梯礼包 · 卡蜜拉',1,7,'103901 · 挂法暂定','星马赐福 · 卡蜜拉','pending','103901','皮肤归属一月已定，阶梯和日期为建议。')
row('新年藏宝图累充 · 主城返场',1,21,'贯穿大奖','主城待选　/　1 月 25 日起主推','pending')
row('挖孔集市 · 行军返场',8,14,'仅随挖孔开放','行军款式待选','pending')
group('02　每周玩法与配套')
row('开箱',1,7,'复开','开箱 ＋ 每日礼包',note='开箱补给和每日礼包暂排首周。')
row('节日集市 · 开箱',1,7,'随开箱开放','开箱集市 · 暂排','pending',note='随开箱结束关闭。具体兑换内容待定。')
row('盖楼 · 摩天计划',1,7,'P2 搬运 · 首周暂排','盖楼 · 与开箱同期',note='已确定搬运 P2 摩天计划（21129621）。暂排 1 月 11–17 日，末日停止开新栋和结算时点待核。')
row('挖孔',8,14,'复开','挖孔 ＋ 铲子补给')
row('节日集市 · 挖孔',8,14,'随挖孔开放','挖孔集市 · 暂排','pending',note='随挖孔结束关闭。具体兑换内容待定。')
row('超级全垒打',8,14,'小额副玩法 · 与挖孔同期','超级全垒打 · 小额玩法',note='定位参考十二月首周的圣诞幸运转盘。价格、奖励及新年包装待定。')
row('老虎机二期',15,21,'复开','老虎机二期 ＋ BP ＋ 转币礼包')
row('节日集市 · 老虎机二期',15,21,'随老虎机二期开放','老虎机二期集市 · 暂排','pending',note='随老虎机二期结束关闭。具体兑换内容待定。')
row('猜酒杯',15,19,'副玩法','猜酒杯 · 5 天')
group('03　贯穿活动')
for n,x in [('新年签到','签到奖励待定'),('新年藏宝图累充','与上方主城返场为同一活动')]:row(n,1,21,'21 天',n+'　/　'+x)
end('首周开箱搭配盖楼（暂排 7 天），第二周挖孔搭配小额玩法超级全垒打，第三周老虎机二期。弹珠二期留待下期评估。除已确认方向外，其余为排期建议。')
start('十二月　12.14 – 01.03 <small>圣诞季 · 依据 12 月 11 日记录修订，非线上实况</small>',dt.date(2026,12,14),['福箱','挖孔','异族大富翁'])
group('01　皮肤与外显投放')
row('圣诞福箱 · 积分榜',1,7,'赛米拉系列','赛米拉＋冠环','live','101706 101707 101708 101709 10261')
row('换装卡包 · 凌霜',1,7,'直购','圣夜松翠','live','104305')
row('圣诞挚礼 · 赛米拉',1,21,'贯穿累充 $800 档','酒红蔷薇','live','101710')
row('圣诞预购',1,21,'分日领取','雪景水晶球','live','1045')
row('远航赛 · 圣诞船',1,21,'随开期换船','圣诞船 1–3 阶','live','938101')
row('挖孔 · 极光星海',8,12,'缩短至 5 天','海妖等','live','40020303 40020302 10263 3049')
row('星辉礼堡 · 战车抽奖',8,14,'按原计划','金树星辉号＋航迹','live','48 3048')
row('圣诞礼物工坊 · 掉落合成',8,14,'按原计划','工坊奖励','live','102103 13871006 1046 1047 3002 10009')
row('返场阶梯 · 小红帽典藏',8,14,'换装档位待核','本体＋两档换装待核','pending','103001 103003 103004','原阶梯表包含两款换装，后续记录要求屏蔽 103003、103004。需核对屏蔽范围及实际奖励。')
row('圣夜纪念册 S1 · 柳柳',11,21,'配套皮肤礼包','极光灵鹿','live','101404')
row('异族大富翁 · 排行',15,21,'1350 分 / TOP 50','圣夜猎红＋圣夜兔影','live','103005 103407','沿用原第三周日期，是否提前待核。680 分档已撤。')
row('打飞艇 · NIKKE 版',15,21,'原案 · 落地待核','爱莉希雅系列','pending','104006 104007 104008 104009 10262')
group('02　每周玩法与配套')
for n,a,b,x in [('福箱通行证',1,7,'福箱 BP'),('圣诞珍宝集市',1,7,'集市'),('圣诞酒馆',1,7,'七日分阶段'),('许愿池',1,7,'许愿池'),('圣诞倒数日历',1,7,'七日签到'),('圣诞累充 ＋ 每日豪礼',1,7,'首周累充与豪礼'),('圣诞每日礼包',1,7,'仅首周'),('圣诞幸运转盘',1,7,'小额随机礼包'),('航海之路 · 普通大富翁 P1',1,7,'含巡航通行证'),('折扣券 · 首轮',5,7,'折扣券'),('普通大富翁 P2',8,12,'缩短至 5 天'),('双倍券',11,17,'领券 ＋ 礼包专区'),('圣诞猜酒杯',15,21,'猜酒杯'),('跨年折扣券',18,20,'折扣券')]:row(n,a,b,str(b-a+1)+' 天',x)
group('03　其他贯穿活动')
row('圣夜永冬鉴藏册',1,21,'收藏册','圣夜永冬鉴藏册')
row('OAP 网页累充返利',1,21,'独立推进','网页活动 · 窗口待核','pending')
end('日期待核　挖孔与普通大富翁 P2 于 12 月 25 日结束。第三周暂按 12 月 28 日开始，26–27 日主玩法如何衔接待确认，其他活动仍在。限时抢购未列入。<br>依据　十二月《皮肤投放盘点》、iGame 主批草稿及目录后续定稿。相同活动仅在一组展示，点击头像横条查看具体款式。')
page+='''</main><dialog><h3></h3><div></div><p></p><form method="dialog"><button>关闭</button></form></dialog><script>
const art='''+json.dumps({k:[names[k],imgs[k+'9']] for k in used},ensure_ascii=False)+''',d=document.querySelector('dialog');
function view(n){document.querySelectorAll('article').forEach((e,i)=>e.hidden=n!==0&&n!==i);document.querySelectorAll('header button').forEach((e,i)=>e.classList.toggle('active',n===i))}
document.querySelectorAll('.g-bar').forEach(b=>b.onclick=()=>{d.querySelector('h3').textContent=b.title;d.querySelector('div').innerHTML=b.dataset.ids.split(' ').filter(Boolean).map(k=>'<figure><img src="'+art[k][1]+'">'+art[k][0]+' · '+k+'</figure>').join('');d.querySelector('p').textContent=b.dataset.note||b.textContent;d.showModal()});d.onclick=e=>{if(e.target===d)d.close()}
</script></html>'''
out=Path('一月与十二月投放对照_v0.8.html')
out.write_text(page,encoding='utf8')
s=ThreadingHTTPServer(('127.0.0.1',0),SimpleHTTPRequestHandler)
threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge')
 t=b.new_page(viewport={'width':1540,'height':700},device_scale_factor=.72)
 t.goto(f'http://127.0.0.1:{s.server_port}/'+out.name)
 print(t.eval_on_selector_all('.g-bar','bs=>bs.filter(b=>b.scrollWidth>b.clientWidth).map(b=>b.innerText)'))
 assert t.locator('.g-ticks i').count()==42 and '钓鱼' not in t.locator('body').inner_text()
 jan=t.locator('article').nth(1)
 assert '节日累充' not in jan.inner_text() and '新年藏宝图累充' in jan.inner_text()
 assert all(abs(float(x[:-1])-100/3)<0.01 for x in jan.locator('.g-row').filter(has_text='集市').locator('button').evaluate_all('bs=>bs.map(b=>b.style.width)'))
 assert '01.11 – 01.17' in jan.locator('.g-row').filter(has_text='盖楼 · 摩天计划').inner_text()
 for i,name in [(1,'一月'),(2,'十二月'),(0,'两期对照')]:
  t.locator('header button').nth(i).click()
  t.screenshot(path=name+'投放_v0.8.png',full_page=True)
 t.locator('.g-bar').first.click()
 t.wait_for_function('document.querySelector("figure img").naturalWidth>0',timeout=2500)
 b.close()
s.shutdown()
