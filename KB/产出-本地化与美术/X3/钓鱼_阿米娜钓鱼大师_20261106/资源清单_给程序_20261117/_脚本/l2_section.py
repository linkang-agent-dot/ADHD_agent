# -*- coding: utf-8 -*-
"""第 2 层耳语（浪漫版，待合入）区块：内嵌低码率预览 / 关键帧 / 音频 + 源位置 + 规格 + 合入目标。"""
import base64, html, json

I = json.load(open('D:/AminaRes/l2.json', encoding='utf-8'))
QD = 'client/Assets/Res/Audio/HeroClubQte/102004/'
VD = 'client/Assets/Res/Video/HeroClubVideo/'
STEM = 'RoleF1020_102004_interact_whisper_qte'


def d64(path, mime):
    return 'data:%s;base64,%s' % (mime, base64.b64encode(open(path, 'rb').read()).decode())


def vspec(s):
    a = ('有音轨（%dkbps）' % s['akbps']) if s['audio'] else '无音轨'
    gate = ' <b class="warn">超 6Mbps 门禁</b>' if s['vkbps'] > 6300 else ''
    return '%d×%d · %gfps · %.3fs · 视频 %d kbps%s · %s · %.1f MB' % (s['w'], s['h'], s['fps'], s['dur'], s['vkbps'], gate, a, s['bytes'] / 1e6)


def aspec(s):
    return '%.2fs · %s Hz · %s kbps · %.0f KB' % (s['dur'], s.get('ar'), s.get('akbps'), s['bytes'] / 1024)


def vcell(k, play=True):
    s = I['video'][k]
    out = ''
    if play and s.get('preview'):
        out += '<video controls preload="metadata" playsinline src="%s"></video><div class="note">内嵌预览 360p · %.1f MB</div>' % (d64(s['preview'], 'video/mp4'), s['preview_bytes'] / 1e6)
    out += '<div class="kfs">' + ''.join('<figure><img src="%s"><figcaption>%.1fs</figcaption></figure>' % (d64(p, 'image/jpeg'), t) for t, p in s['frames']) + '</div>'
    return out


def acell(k):
    s = I['audio'][k]
    return '<audio controls preload="metadata" src="%s"></audio>' % d64(s['preview'], 'audio/mpeg')


LINES = {'line_01': '偷看多久啦？嗯？', 'line_02': '手这么烫……是在想我吧？', 'line_03': '鱼不钓了。现在，只想钓你。',
         'line_04': '胆子变大了嘛……那，再靠近一点。', 'line_05': '嗯……再待一会儿，好不好？'}
CUT = {'line_01': '0–1.60s + 2.12–2.916s', 'line_02': '0–1.48s + 2.02–3.297s', 'line_03': '0–0.83s + 1.17–1.85s + 2.25–3.553s',
       'line_04': '0–1.35s + 1.65–2.55s + 2.96–4.95s', 'line_05': '0–0.95s + 1.38–3.693s'}
rows = []


def row(kind, title, prev, src, spec, target, todo):
    rows.append('<tr><td class="media">%s</td><td><b>%s</b></td><td class="path">%s</td><td>%s</td><td class="path">%s</td><td class="todo">%s</td></tr>' % (
        prev, title, src, spec, target, todo))


esc = html.escape
v = I['video']
row('v', '① 中文完整审片「浪漫版 v1.1」（带字幕 / QTE 提示叠层 / 混音，<u>只用于审看，不进游戏</u>）', vcell('review_v11'),
    esc(v['review_v11']['src']), vspec(v['review_v11']),
    '不入库（游戏里字幕、QTE 提示、等待循环由播放器运行时叠加）', '用户定稿依据；leader 待判 3 处（L2r 起手、L3 额头相抵、L4r 亲吻呈现）')
row('v', '② 游戏用干净成片（无字幕无叠层，4 段拼接）', vcell('clean_4parts', play=False),
    esc(v['clean_4parts']['src']), vspec(v['clean_4parts']),
    esc(VD + STEM + '.mp4') + '<br>（中文嘴型原片，<b>无音轨</b>；参照现役 RoleF1044_104404_interact_intimate_qte.mp4：720×1280 / 24fps / 无音轨 / 约 3.8 Mbps）',
    '<b>不能直接用</b>：此文件 69.167s 里烤进了 3 处各 3s 的预览等待（台词时间比时间轴晚 3/6/9s），时间轴 duration=60.167 ⇒ 按 part_bounds 用 L1 / L2r / L3 / L4r 各 0–15.042s 重拼 60.167s，去掉音轨，视频码率 ≤6000 kbps')
for k, t in [('L1', '③ 分段 L1：背影 → 偷看多久啦 → QTE1 长按扶腰前停住'), ('L2r', '④ 分段 L2r：贴耳「手这么烫」→ 侧坐「鱼不钓了」→ QTE2 前'),
             ('L3', '⑤ 分段 L3：衬衫滑落「胆子变大了嘛」→ QTE3 前'), ('L4r', '⑥ 分段 L4r：亲吻 → 靠肩「再待一会儿」')]:
    row('v', t, vcell(k), esc(v[k]['src']), vspec(v[k]),
        '拼进 ' + esc(STEM + '.mp4') + '（不单独入库）', 'Seedance 自带音轨丢弃（台词走独立语音 ogg）；源片码率超门禁，靠拼接后整体重编码压到 ≤6000 kbps')
for lg in ['EN', 'RU', 'DE', 'FR']:
    k = 'L1_' + lg
    row('v', '⑦ 四语嘴型 L1_%s（<u>只有第一段</u>）' % lg, vcell(k), esc(v[k]['src']), vspec(v[k]),
        esc(VD + STEM + '_%s.mp4' % lg.lower()) + '（加载器按语种找 _{语种}.mp4，缺则非中文回退 _en，再回退中文原片）',
        '<b>只有 L1</b>，L2r/L3/L4r 四语都没出；各语种成片必须与中文原片<b>同长同停点</b>（加载器注释要求），译文是临时稿，正式走 Text 表')
for k in ['line_01', 'line_02', 'line_03', 'line_04', 'line_05']:
    s = I['audio'][k]
    row('a', '⑧ 中文配音 %s「%s」' % (k, LINES[k]), acell(k), esc(s['src']), aspec(s) + '<br>成片里实际用的截段：' + CUT[k],
        esc(QD + 'voice/cn/%s.ogg' % k) + '（ogg；时间轴 lines[].voice = voice/{lang}/%s.ogg）' % k,
        '按截段剪好再转 ogg；四语 voice/en|ru|de|fr/ 全部没出')
for k, t, tg in [('bgm', '⑨ BGM（豆包，夕阳海面）', 'heroclub_qte_bgm_amina_sunset_doubao.ogg'),
                 ('amb', '⑩ 环境声（豆包，船/衣料）', 'heroclub_qte_amb_amina_boat_cloth_doubao.ogg'),
                 ('react', '⑪ QTE 成功反应声（豆包轻笑，三处 QTE 共用）', 'heroclub_qte_react_amina_softlaugh_doubao.ogg')]:
    s = I['audio'][k]
    row('a', t, acell(k), esc(s['src']), aspec(s), esc(QD + tg), '草稿 json 里写的是 .mp3 / _src 名，入库转 ogg 并同步改 json 的 bgm.clip / amb.clip / sfx[].clip')
row('j', '⑫ 时间轴草稿 clean_4parts_qte.json（5 句台词 / 3 句玩家回应 / 3 个 QTE：长按扶腰、下滑拉近、长按迎上去）', '<div class="noimg">json</div>',
    esc(r'D:\KB_录屏过程稿\阿米娜第2层_20261113\romance_codex\clean_4parts_qte.json'), 'duration 60.167s；QTE 停点 15.0 / 30.042 / 44.25s',
    esc(QD + STEM + '.json'),
    '<b>必须改</b>：video「5302004_interact_intimate_qte.mp4」→「%s.mp4」（5302004 是道具号、intimate 是亲昵层）；文本键 TXT_HeroClubQte_5302004_* → TXT_HeroClubQte_102004_L1~L5 / R1~R3（+ QTE 提示 H1~H3，照星璃补 hint 字段）并加进 Text 表；四语 langT 时间要补' % STEM)
row('i', '⑬ 耳语未解锁首帧', '<div class="noimg">没做</div>', '无（定稿后从干净成片取高光帧）', '1000×1600（照共饮首帧）',
    esc('client/Assets/Res/UI/Spirits/Skin/img_heroclub_amina_102004_interact_whisper_locked_firstframe.png') +
    '<br>注册 DK_img_heroclub_amina_102004_interact_whisper_locked_firstframe：Display_UI.asset + Path_UI.asset(objPath) + tableResInfo.txt；HeroSkin 102004 col26 已填该 DK',
    '定稿后出图；照 celeste 104404 的四件注册方式')

SECTION = ('<h2>第 2 层耳语（浪漫版，待合入）</h2><div class="sub">用户：「要合的，先不合分支就放网页」。以下资源<b>都不在任何分支</b>，'
           '这里只放预览给程序看；视频是 360p 低码率内嵌预览、可直接点播放，音频可直接播放。游戏侧加载：<code>UIHeroClub.Qte.cs TryStartLayerQte</code> —— '
           '该层有时间轴 json 就走 QTE 播放器（HeroSkin col30 DK_InteractWhisperVideo 可继续留空），解锁道具仍是基准行 20 的 1249。</div>'
           '<table class="l2"><tr><th>预览</th><th>件</th><th>源文件现在在哪</th><th>规格</th><th>合入目标路径 / 文件名</th><th>合入前要处理</th></tr>' + ''.join(rows) + '</table>')

TODO_COL = ('<div class="col l2col"><h3>第 2 层待合入（浪漫版）</h3><ol>'
            '<li><b>用户还没定稿</b>：中文审片 v1.1 待 leader 判 3 处（L2r 起手手位、L3 额头相抵、L4r 亲吻呈现），定稿后才往下做</li>'
            '<li>成片：L1 / L2r / L3 / L4r 按 0–15.042s 重拼成 60.167s，<b>去音轨</b>、视频码率压到 ≤6000 kbps → <code>Res/Video/HeroClubVideo/RoleF1020_102004_interact_whisper_qte.mp4</code>（现成的 clean_4parts.mp4 烤进了 9s 预览等待，不能直接用）</li>'
            '<li>时间轴 json 改名改字段：video 名、文本键 5302004→102004、bgm/amb/sfx 改 .ogg → <code>Res/Audio/HeroClubQte/102004/RoleF1020_102004_interact_whisper_qte.json</code></li>'
            '<li>语音 5 句剪好转 ogg → <code>…/102004/voice/cn/line_01~05.ogg</code>；BGM / 环境声 / 反应声转 ogg 放同目录</li>'
            '<li><b>四语只有 L1</b>：L2r / L3 / L4r 的 en/ru/de/fr 嘴型片和 voice/{lang}/ 语音都要补，且与中文片同长同停点</li>'
            '<li>Text 表加 TXT_HeroClubQte_102004_L1~L5、R1~R3、H1~H3（五语）</li>'
            '<li>耳语未解锁首帧出图并注册 DK（Display_UI / Path_UI / tableResInfo），HeroSkin col26 已指向它</li>'
            '<li>这批不走 DK：QTE 时间轴、成片、语音都按路径加载；入库后实机核 ResourceMgr.Exists 能找到 json</li>'
            '</ol></div>')
