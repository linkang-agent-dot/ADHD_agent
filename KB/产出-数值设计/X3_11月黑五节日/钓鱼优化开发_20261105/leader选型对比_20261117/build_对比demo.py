# -*- coding: utf-8 -*-
"""钓鱼 leader 选型对比 demo：我们的版（用户录屏）vs 力总方案，单文件内嵌。"""
import base64, os
B = 'D:/X3_fish_cmp/'
OUT_DIR = r'C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\钓鱼优化开发_20261105\leader选型对比_20261117'
OUT = os.path.join(OUT_DIR, '钓鱼方案对比_我们的版_vs_力总方案.html')


def d64(p, mime):
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(B + p, 'rb').read()).decode())


def vid(p, vid_id=None, loop=True):
    a = ' id="%s"' % (vid_id or p)
    return '<video%s src="%s" controls muted playsinline preload="auto"%s></video>' % (a, d64('clips/' + p + '.mp4', 'video/mp4'), ' loop' if loop else '')


def img(p, cap=''):
    return '<figure><img src="%s" alt="%s">%s</figure>' % (d64('stills/' + p + '.jpg', 'image/jpeg'), cap, '<figcaption>%s</figcaption>' % cap if cap else '')


# 流程节点（秒）：我们的版=用户录屏 14.5s；力总=Unity_mOkFj00oVB.mp4 16.1s（去掉 Unity 工具栏）
NODES = [('待机界面', 0.0, 0.0), ('抛竿 / 入水', 2.0, 3.2), ('收线小游戏', 3.5, 5.3), ('起杆出水', 7.0, 10.4), ('收获弹窗', 9.0, 12.8), ('返回待机', 10.5, None)]


def section(no, title, left, right, diff, sync=None):
    btn = ''
    if sync:
        btn = '<div class="sync"><button onclick="playPair(\'%s\',\'%s\')">▶ 两边同时从头播</button></div>' % sync
    return ('<section><h2><span class="no">%s</span>%s</h2>%s<div class="pair"><div class="col ours">%s</div><div class="col lz">%s</div></div>'
            '<p class="diff"><b>差异：</b>%s</p></section>') % (no, title, btn, left, right, diff)


node_btns = ''.join('<button onclick="seekPair(%s,%s)">%s</button>' % (o, 'null' if l is None else l, n) for n, o, l in NODES)

S = []
S.append('<section><h2><span class="no">1</span>玩法流程（完整一轮）</h2>'
         '<div class="sync"><button onclick="playPair(\'fullL\',\'fullR\')">▶ 两边同时从头播</button>'
         '<span class="lbl">跳到节点：</span>' + node_btns + '</div>'
         '<div class="pair"><div class="col ours">' + vid('our_full', 'fullL', False) + '<div class="meta">用户录屏 14.5 秒：开始钓鱼 → 入水 → 小游戏 → 起杆出水 → 蓝纹神仙鱼 → 返回待机</div></div>'
         '<div class="col lz">' + vid('lz_full', 'fullR', False) + '<div class="meta">力总录屏 16.1 秒：开始钓鱼 → 入水 → 小游戏 → 起杆出水 → 蓝纹神仙鱼（录屏停在收获弹窗）</div></div></div>'
         '<table class="nodes"><tr><th>节点</th><th>我们的版</th><th>力总方案</th></tr>' +
         ''.join('<tr><td>%s</td><td>%.1fs</td><td>%s</td></tr>' % (n, o, '—（录屏未录到）' if l is None else '%.1fs' % l) for n, o, l in NODES) +
         '</table><p class="diff"><b>差异：</b>流程节点一致，两边都是开始钓鱼 → 入水 → 轮盘收线小游戏（脱钩 / 捕获）→ 起杆 → 普通收获「蓝纹神仙鱼」。'
         '两段录屏的节点时刻不同，主要受操作快慢影响（小游戏时长取决于玩家收线），不代表方案本身的节奏差异。力总录屏只录到收获弹窗，没有「返回待机」这一段。</p></section>')

S.append(section('2', '命中反馈（收线小游戏）',
                 vid('our_mini') + '<div class="meta">小游戏整段（3.3–6.9s）</div>'
                 + '<div class="sub">命中特写（Codex 实机，0.5 倍速）</div>' + vid('our_hit_slow')
                 + '<div class="two">' + img('hit-baseline', '命中前：绿区基色') + img('hit-1-peak', '命中瞬间：绿区提亮') + '</div>',
                 vid('lz_mini') + '<div class="meta">小游戏整段（5.1–9.8s）</div>'
                 + '<div class="sub">同位置特写（0.5 倍速）</div>' + vid('lz_hit_slow'),
                 '轮盘 UI 两边一样（同一套绿区、黄色进度、脱钩 / 捕获）。我们的版在每次命中时绿区提亮约 0.28 秒再回到基色（MR !5756，'
                 'Codex 实机连续命中 3 次均验证）；力总录屏里看不出提亮，但这段录屏帧率和清晰度不足以证明有或没有，需要力总确认。', sync=('our_mini', 'lz_mini')))

S.append(section('3', '起杆表现',
                 vid('our_lift') + img('our_out', '鱼出水瞬间（7.9s）'),
                 vid('lz_lift') + img('lz_out', '鱼出水瞬间（11.6s）'),
                 '两边起杆时都是线出水带浮漂和实体钩，水面有水花。构图不同：我们的版鱼被提到画面上方，浮漂贴在鱼附近（MR !5774 补齐浮漂实体钩）；'
                 '力总方案鱼在画面中段，浮漂挂在鱼下方，靠近水面。', sync=('our_lift', 'lz_lift')))

S.append(section('4', '礼包',
                 '<div class="two">' + img('package-top', '鱼饵获取途径（上）') + img('package-bottom', '鱼饵获取途径（下）') + '</div>'
                 '<div class="meta">MR !5756：鱼饵礼包保留 5 档（4903077～4903081），去掉 3 档额外鱼饵礼包（4903082 / 83 / 84，礼包定义仍在）。</div>',
                 '<div class="na">力总录屏没有打开礼包或获取途径页面，无法对比。</div>',
                 '我们的版去掉了 3 档额外鱼饵礼包；力总方案的礼包是否有改动，录屏里看不出来，需要力总确认。'))

S.append(section('5', '其他差异',
                 '<div class="two">' + img('our_idle', '待机界面') + img('our_pop', '收获弹窗') + '</div>',
                 '<div class="two">' + img('lz_idle', '待机界面') + img('lz_pop', '收获弹窗') + '</div>',
                 '<b>人物和场景不同，不算方案差异：</b>左边是阿米娜（皮肤），站姿，夜晚海面；右边是力总的人物，跪姿碎花裙，白天海面。请不要把人物差异当成方案差异。<br>'
                 '收获弹窗两边一样（普通收获、蓝纹神仙鱼卡、鱼币、「轻触继续钓鱼」）。<br>'
                 '底部页签不同：我们的版是「钓鱼大师 / 鱼币兑换 / 钓鱼战令 / 每日补给 / 钓鱼拼图」；力总录屏是「钓鱼大师 / 鱼币兑换 / 鱼币兑换 / 钓鱼战令 / 每日补给」（「鱼币兑换」出现两次，没有「钓鱼拼图」）。'
                 '这一处可能只是录屏所用的工程版本不同，未核。'))

TABLE = '''<section><h2><span class="no">Σ</span>差异汇总</h2>
<table class="sum"><tr><th>项</th><th class="ours-h">我们的版</th><th class="lz-h">力总方案</th></tr>
<tr><td>玩法流程</td><td>开始 → 入水 → 小游戏 → 起杆 → 收获 → 返回待机</td><td>同样的流程节点（录屏停在收获弹窗）</td></tr>
<tr><td>命中反馈</td><td>命中时绿区提亮约 0.28 秒（!5756）</td><td>录屏里看不出提亮，待力总确认</td></tr>
<tr><td>起杆表现</td><td>线出水带浮漂和实体钩，鱼提到画面上方（!5774）</td><td>线出水带浮漂和钩，鱼在中段，浮漂在鱼下方</td></tr>
<tr><td>礼包</td><td>去掉 3 档额外鱼饵礼包（!5756）</td><td>录屏未涉及，待力总确认</td></tr>
<tr><td>人物 / 场景</td><td>阿米娜（皮肤），站姿，夜晚</td><td>力总的人物，跪姿碎花裙，白天（素材不同，不算方案差异）</td></tr>
<tr><td>分支 / MR</td><td>
!5751 <code>feature/fishing-amina-leg-fix-df-20261117</code> 腿形修正：<b>已合入</b> dev_festival<br>
!5774 <code>feature/fishing-hook-float-df-20261117</code> 起杆 / 返回补齐浮漂实体钩：<b>未合</b>（可合并）<br>
!5756 <code>feature/fishing-hit-feedback-packs-df-20261117</code> 命中提亮 + 去掉 3 档鱼饵礼包：<b>未合</b>（Draft）</td>
<td>未找到对应分支或 MR（远端近 3 天的钓鱼相关分支只有左列这 4 条）；目前只有这段录屏</td></tr>
<tr><td>发布方式</td><td>!5751、!5774：服务器不用动，客户端发 DLC<br>!5756：服务器热更 + 客户端发 DLC（改了 ActvOnline、ItemObtain 的客户端列，两边要同一次上线）</td><td>未知（没有 MR，无法核）</td></tr>
<tr><td>素材来源</td><td>主视频：用户录屏 20261117_2012（14.5 秒）；命中特写和礼包截图：Codex 共享 Unity 实机</td><td>Unity_mOkFj00oVB.mp4（16.1 秒，510×938，已裁掉 Unity 工具栏）</td></tr>
</table></section>'''

CSS = '''
:root{--bg:#15110d;--panel:#211a14;--line:#3b2f24;--text:#efe6d8;--muted:#a8998a;--ours:#e0a24a;--lz:#5aa9d6}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 "Microsoft YaHei","PingFang SC",sans-serif}
header{padding:28px 24px 18px;border-bottom:1px solid var(--line);background:linear-gradient(#2a2017,#15110d)}
h1{margin:0 0 6px;font-size:26px}.lead{font-size:18px;color:#ffd58a;margin:4px 0 10px}.note{color:var(--muted);font-size:13px;margin:2px 0}
main{max-width:1180px;margin:0 auto;padding:8px 16px 40px}
section{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:18px 0}
h2{margin:0 0 12px;font-size:20px;display:flex;align-items:center;gap:10px}.no{display:inline-flex;width:30px;height:30px;border-radius:50%;background:#4a3826;align-items:center;justify-content:center;font-size:15px}
.heads{position:sticky;top:0;z-index:5;display:grid;grid-template-columns:1fr 1fr;gap:16px;max-width:1180px;margin:0 auto;padding:8px 16px;background:rgba(21,17,13,.95);border-bottom:1px solid var(--line)}
.heads div{padding:6px 10px;border-radius:6px;font-weight:bold;text-align:center}.h-ours{background:rgba(224,162,74,.18);color:var(--ours)}.h-lz{background:rgba(90,169,214,.18);color:var(--lz)}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:16px}.col{display:flex;flex-direction:column;align-items:center;gap:8px;padding:10px;border-radius:8px}
.ours{border-top:3px solid var(--ours);background:rgba(224,162,74,.05)}.lz{border-top:3px solid var(--lz);background:rgba(90,169,214,.05)}
video{max-width:100%;max-height:640px;border-radius:6px;background:#000}figure{margin:0;text-align:center}img{max-width:100%;border-radius:6px;display:block}
figcaption,.meta{color:var(--muted);font-size:12.5px;text-align:center}.sub{font-weight:bold;color:#ffd58a;margin-top:6px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:100%}.na{padding:40px 12px;color:var(--muted);text-align:center;border:1px dashed var(--line);border-radius:8px;width:100%}
.diff{margin:12px 0 0;padding:10px 12px;background:#2b2219;border-left:4px solid #c9973e;border-radius:4px}
.sync{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:0 0 10px}.lbl{color:var(--muted);margin-left:8px}
button{background:#3d2f22;color:var(--text);border:1px solid #5a4632;border-radius:5px;padding:5px 10px;font:inherit;font-size:13px;cursor:pointer}button:hover{background:#56412c}
table{border-collapse:collapse;width:100%;font-size:14px}th,td{border:1px solid var(--line);padding:7px 9px;vertical-align:top;text-align:left}th{background:#2e241b}
.nodes{margin-top:12px;max-width:520px}.sum td:first-child{white-space:nowrap;font-weight:bold}.ours-h{color:var(--ours)}.lz-h{color:var(--lz)}
code{background:#2e241b;padding:1px 4px;border-radius:3px;font-size:12px;word-break:break-all}
@media (max-width:760px){.pair,.heads{grid-template-columns:1fr 1fr;gap:8px}main{padding:8px 10px}section{padding:12px 10px}.two{grid-template-columns:1fr}.sum td:first-child{white-space:normal}}
'''

JS = '''
function playPair(a,b){[a,b].forEach(function(id){var v=document.getElementById(id)||document.querySelector('video[data-k="'+id+'"]');if(v){v.currentTime=0;v.play();}});}
function seekPair(l,r){var L=document.getElementById('fullL'),R=document.getElementById('fullR');L.currentTime=l;L.pause();if(r===null){R.pause();}else{R.currentTime=r;R.pause();}}
'''

body = ''.join(S) + TABLE
# 给小片段加 id 方便同播
for k in ['our_mini', 'lz_mini', 'our_lift', 'lz_lift']:
    pass
html = ('<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>钓鱼方案对比</title><style>' + CSS + '</style></head><body>'
        '<header><h1>X3 钓鱼：我们的版 vs 力总方案</h1>'
        '<div class="lead">请 leader 在两个方案中选择一个。</div>'
        '<div class="note">左列＝我们的版（人物是阿米娜皮肤）；右列＝力总方案（人物是力总那边的角色）。人物、服装、场景昼夜不同属于素材差异，不是方案差异。</div>'
        '<div class="note">两段都是完整一轮、收获同一条「蓝纹神仙鱼」，按流程节点对齐；本页不做推荐。</div></header>'
        '<div class="heads"><div class="h-ours">我们的版</div><div class="h-lz">力总方案</div></div>'
        '<main>' + body + '</main><script>' + JS + '</script></body></html>')
os.makedirs(OUT_DIR, exist_ok=True)
open(OUT, 'w', encoding='utf-8').write(html)
print(OUT, round(len(html) / 1e6, 2), 'MB')
