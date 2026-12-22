# -*- coding: utf-8 -*-
"""把 实机录屏_全流程_20261024.py 录的分段 mp4 拼成单文件 HTML（视频 base64 内嵌，可直接转发）。
用法：python 全流程展示_html.py   产物：KB 本目录 公会远航赛_全流程展示_20261024.html
"""
import base64
import html
import os
import subprocess

SRC = r'D:\KB_录屏过程稿\产出-数值设计\X3_联盟总动员\全流程_20261024'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '公会远航赛_全流程展示_20261024.html')

# (源片号, 截到第几秒(None=整段), 标题, 要点)
SECTIONS = [
    (1, None, '主界面 · 航道', [
        '打开活动直接进航道：同组每个公会一条航道，左侧名次 + 公会积分，积分下面是段位状态（段位不变 / 即将升段 / 即将降段）',
        '顶部：本会段位徽章（图中「史诗联赛」）+ 本期剩余时间；右上「?」规则说明',
        '航道上的宝箱 = 公会积分奖励档位（6,000 / 19,000…），船的造型跟船队等级走',
        '底部页签：远航赛 / 任务 / 奖励 / 排名 / 船队 / 功勋；「去做任务」直达任务板（未报名时先弹报名确认）']),
    (2, None, '加分 · 船前进', [
        '公会积分有变化，回到航道时：船先停一下，再自己往前开并停在前面；航道、宝箱、别家船都不动',
        '船头上扬、船身起伏，船上方飘「+N」，船尾沿途留浪花，起步 / 到位各溅一圈',
        '积分胶囊跟船同步滚动：放大、数字变绿，到位回弹',
        '名次变化时名次翻牌并飘 ↑N / ↓N；段位状态变化时提示砸入；宝箱新变成可领时船到位后弹一下']),
    (3, None, '联赛段位', [
        '五档段位：青铜 → 白银 → 黄金 → 史诗 → 传说，下一期按新段位分组',
        '点段位徽章打开「段位介绍」：每档的升段 / 降段条件（组内名次 + 公会积分），本会当前段位高亮',
        '点某一档打开该段位的「名次奖励」，公会排名 / 个人排名两个页签，段位越高奖励越好']),
    (5, None, '任务板', [
        '顶部「参赛次数」本期上限（图中 6/20，可点 + 购买次数）',
        '个人任务 + 公会任务两区，各有刷新次数；卡片按品质分底框，卡底是完成可得积分（含加成，如 +108 (+35%)）',
        '公会任务格子显示接取人头像 + 军衔角标，已被接 / 次数用完显示「不可再接」',
        '选中任务看要求与时限，可「刷新」或「接取任务」；交任务后积分飘向「远航赛」页签']),
    (6, None, '奖励', [
        '公会奖励：公会积分到档即可领，与航道宝箱对应',
        '公会档同时要求「个人功勋达到该档下限」才能领（防搭便车）',
        '个人奖励页签：按个人功勋到档领取；支持一键领取']),
    (7, None, '排名', [
        '公会排名（组内各公会，前三名领奖台）+ 个人排名（公会内成员）',
        '底部「名次奖励」查看本段位的排名奖励；活动结束按名次发邮件奖励',
        '注：本地测试服组内只有本会、个人榜无数据，所以画面偏空']),
    (8, None, '船队 · 通行证', [
        '船只 4 级：配色升级 → 船体升级 → 船体进阶 → 特效升级，按公会内「船长」人数升级（图中 11 位船长，再 1 位升 Lv.4）',
        '公会增益随船只等级提升（图中 Lv.3：全会任务积分 +15%、每人刷新 +3）',
        '船长通行证专属：船只升级计数 / 船长头像框 / 船长标识 / 船长铭牌',
        '奖励轨按个人功勋解锁：免费 / 远航通行证 / 船长通行证三列；购买页两档通行证']),
    (9, None, '功勋 · 军衔', [
        '个人功勋累计升军衔：见习水手 → 熟练水手 → 大副 → 航海长 → 传奇船长',
        '顶部当前军衔 + 本期个人功勋 + 距下一档差距；军衔显示在任务板接取人头像旁',
        '升军衔时弹「军衔晋升」']),
    (10, None, '规则说明', [
        '主城 10 级以上、成员不少于 15 人的公会在预告期自动报名；按段位跨服分组，每组最多 12 个公会',
        '个人 / 公会任务给公会积分与个人功勋；公会积分决定组内排名，个人功勋用于通行证和称号',
        '结束时按组内排名升降段，积分为 0 必降；白银及以上组内不足 6 个公会本期不升降',
        '结束后按个人榜、公会榜名次发邮件奖励']),
    (11, 5.9, '展示期 · 本期功勋', [
        '比赛结束后 24 小时展示期：活动界面只保留「本期功勋」，玩法入口全部收起',
        '参赛公会（段位 / 组内名次 / 公会积分 / 会长）+ 特别鸣谢（本会功勋最高的成员）',
        '左下返回直接退出活动']),
]

OPT = [
    '加分后船自己往前开：船头上扬、船身起伏，飘「+N」，船尾留浪花，航道不动',
    '积分跟船同步滚动，滚动时积分胶囊放大、数字变绿',
    '「段位不变 / 即将升段」挪到积分下面',
    '任务板军衔角标、功勋页军衔徽章放大',
    '比赛结束后 24 小时展示期只保留「本期功勋」，嵌在活动界面里，返回直接退出',
]

FLOW = ['预告期自动报名', '按段位跨服分组', '做个人 / 公会任务', '公会积分推船前进 · 个人功勋升军衔',
        '领档位奖励 / 通行证', '结束按名次升降段 + 发奖', '24h 展示本期功勋']


def encode(idx, cut):
    src = os.path.join(SRC, 'clip%02d.mp4' % idx)
    dst = os.path.join(SRC, 'web%02d.mp4' % idx)
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', src]
    if cut:
        cmd += ['-t', str(cut)]
    cmd += ['-vf', 'scale=480:-2', '-an', '-c:v', 'libx264', '-crf', '30', '-preset', 'slow',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', dst]
    subprocess.run(cmd, check=True)
    return base64.b64encode(open(dst, 'rb').read()).decode()


def main():
    cards = []
    for n, (idx, cut, title, pts) in enumerate(SECTIONS, 1):
        b64 = encode(idx, cut)
        li = ''.join('<li>%s</li>' % html.escape(p) for p in pts)
        cards.append('''<section class="card" id="s%d"><div class="vid"><video src="data:video/mp4;base64,%s" muted loop playsinline controls preload="metadata"></video></div>
<div class="txt"><div class="no">%02d</div><h2>%s</h2><ul>%s</ul></div></section>''' % (n, b64, n, html.escape(title), li))
    nav = ''.join('<a href="#s%d">%s</a>' % (n, html.escape(t)) for n, (_, _, t, _) in enumerate(SECTIONS, 1))
    flow = '<span class="arr">→</span>'.join('<span class="step">%s</span>' % html.escape(f) for f in FLOW)
    opt = ''.join('<li>%s</li>' % html.escape(o) for o in OPT)
    page = '''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>公会远航赛 全流程</title><style>
:root{--bg:#0f1720;--card:#17222e;--line:#263545;--fg:#e8eef4;--mut:#8fa3b5;--acc:#f2c14e;--grn:#7dff6b}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.65 -apple-system,"Microsoft YaHei",sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:24px 16px 60px}
h1{font-size:26px;margin:0 0 4px}.sub{color:var(--mut);margin-bottom:18px}
.box{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px;margin-bottom:16px}
.box h3{margin:0 0 8px;font-size:16px;color:var(--acc)}
.flow{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.step{background:#22313f;border-radius:6px;padding:3px 9px}.arr{color:var(--mut)}
.box ul{margin:0;padding-left:20px}
nav{position:sticky;top:0;z-index:5;background:rgba(15,23,32,.95);padding:8px 0;margin-bottom:12px;display:flex;flex-wrap:wrap;gap:6px;border-bottom:1px solid var(--line)}
nav a{color:var(--fg);text-decoration:none;font-size:13px;background:#1d2a37;border-radius:14px;padding:3px 10px}nav a:hover{background:#2b3d4f}
.card{display:flex;gap:20px;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px;margin-bottom:16px;scroll-margin-top:60px}
.vid{flex:0 0 300px}.vid video{width:100%%;border-radius:8px;background:#000;display:block}
.txt{flex:1;min-width:0}.no{color:var(--acc);font-weight:700;font-size:13px}.txt h2{margin:2px 0 10px;font-size:20px}
.txt ul{margin:0;padding-left:20px}.txt li{margin-bottom:6px}
.note{color:var(--mut);font-size:13px}
@media(max-width:720px){.card{flex-direction:column}.vid{flex:none;max-width:320px;margin:0 auto;width:100%%}}
</style></head><body><div class="wrap">
<h1>公会远航赛 · 全流程与功能</h1><div class="sub">X3 实机录屏（本地服 · 2026-10-24）· 每段视频自动循环，点视频可暂停 / 全屏</div>
<div class="box"><h3>一句话</h3>公会成员做任务攒「公会积分」推自家船在航道上前进，与同段位其他服公会比组内名次；个人攒「功勋」升军衔、解锁通行证奖励；每期结束按名次升降段。</div>
<div class="box"><h3>流程</h3><div class="flow">%s</div></div>
<div class="box"><h3>本轮优化点（10-23 ~ 10-24）</h3><ul>%s</ul></div>
<nav>%s</nav>
%s
<div class="box note">录屏说明：「加分 · 船前进」与「展示期」是只改客户端内存模拟的（等同涨 50 分 / 比赛已结束），录完已还原；任务板只选中未接取、通行证只打开购买页未购买、军衔晋升弹窗为直接弹出演示。本地测试服组内只有本会，排名页偏空。</div>
</div><script>
const io=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;if(e.isIntersecting){v.play().catch(()=>{})}else{v.pause()}}),{threshold:.4});
document.querySelectorAll('video').forEach(v=>io.observe(v));
</script></body></html>''' % (flow, opt, nav, '\n'.join(cards))
    open(OUT, 'w', encoding='utf-8').write(page)
    print(OUT, '%.1f MB' % (os.path.getsize(OUT) / 1e6))


if __name__ == '__main__':
    main()
