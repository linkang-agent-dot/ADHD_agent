from pathlib import Path
from base64 import b64encode
p=Path('.')
extra=Path('rank-result.txt').read_text(encoding='utf-8-sig') if Path('rank-result.txt').exists() else '日榜门槛为 100 万。780 分按预期未上榜。'
s='''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>圣诞版本 · Unity 复验</title>
<style>body{margin:auto;max-width:1120px;background:#101921;color:#f0f3fa;font:16px/1.7 system-ui;padding:30px}h1,h2{line-height:1.25}h2{margin-top:46px}a,small,h3{color:#f5c57a}p{max-width:900px}section{display:grid;grid-template-columns:repeat(3,1fr);gap:15px}figure{margin:0}img{width:100%;border-radius:9px;display:block;cursor:zoom-in}figcaption{font-size:14px;padding:6px}dialog{background:#101921;border:none;padding:0}dialog img{width:auto;max-width:92vw;max-height:92vh;cursor:zoom-out}dialog::backdrop{background:#000d}@media(max-width:620px){body{padding:16px}section{gap:6px}figcaption{font-size:12px}}</style>
<small>X3　/　2026.12.21　/　Unity Editor · 本地 6870 · Center 198</small><h1>圣诞版本实机复验</h1>
<p>圣夜截击 <a href="https://git.tap4fun.com/x3/x3-project/-/merge_requests/7747">!7747</a> 和圣诞狂欢特惠 <a href="https://git.tap4fun.com/x3/x3-project/-/merge_requests/7594">!7594</a> 均已合入 dev_festival。合并提交分别为 ce7843b7d05 和 a166d3515b4。未发布正式包。</p>
<p>两轮合并本地导表均返回 0，最终双向审计分别覆盖 31 张和 71 张表，零丢行。截图来自共享 Unity 临时测试环境，未做线上支付。点击任意图片放大。</p>
<h2>圣夜截击</h2><p>QA 34195 开火前 300 万血、免费 10 发。4 发后余 2,999,220 血、免费 6 发，积分 780。初始与三阶外观可切换预览，未解锁显示 Lv.30。首轮客户端含现场旧版视频播放逻辑。</p>'''
def row(seq):
 global s
 s+='<section>'
 for fn,label in seq:
  s+='<figure><img onclick="zoom(this)" alt="'+label+'" src="data:image/png;base64,'+b64encode(Path(fn+'.png').read_bytes()).decode()+'"><figcaption>'+label+'</figcaption></figure>'
 s+='</section>'
row([('02','进场'),('03','开火后'),('09','跨服日榜 · 780 分')])
row([('06','初始外观'),('07','三阶外观'),('08','炮手特权')])
s+='<h3>跨服日榜</h3><p>'+extra+'</p><p>取 MR 中的原方法，使用榜单和邮件测试替身，跨日 9 项通过，包含 UTC 零点先发奖再清榜、重复回调不重发、过期分数拒收。未验证真实跨零点邮件到账。</p>'
if Path('rankPass.png').exists():row([('rankFire','冲榜后'),('rankPass','日榜刷新'),('rankReward','排名奖励')])
s+='<h2>圣诞狂欢特惠</h2><p>QA 34200。玫瑰、英雄、船只三期共 9 档均可切换。补齐临时现场漏载的资源登记后，玫瑰三档都能正常显示。每期抽测一档，以本地测试金砖完成支付。另 6 档仅验证切换和展示。</p>'
for i,(name,k,bought,limit,price,dia) in enumerate([('玫瑰','rosePass','after','limit','19.99','10,000'),('英雄','hero','paid1','limit1','49.99','25,000'),('船只','ship','paid2','limit2','99.99','50,000')]):
 s+='<h3>'+name+' · '+str(10072441+i)+'</h3>'
 row([(k+str(j),label) for j,label in enumerate(['低档 · $19.99','中档 · $49.99','高档 · $99.99'])])
 s+='<p>抽测 $'+price+' 档，钻石增加 '+dia+'，重新进入后该档剩余 0 次。</p>'
 row([(bought,'领取奖励'),(limit,'再次进入 · 已购买')])
s+='<dialog onclick="this.close()"><img></dialog><script>function zoom(el){const d=document.querySelector("dialog");d.querySelector("img").src=el.src;d.showModal()}</script></html>'
Path('圣诞Unity复验.html').write_text(s,encoding='utf8')
