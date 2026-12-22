# -*- coding: utf-8 -*-
"""阿米娜钓鱼大师皮肤 引用资源清单 HTML（单文件自包含，缩略图/首帧 base64）。数据见 D:\\AminaRes\\*.json。"""
import json, base64, os, html
S = json.load(open('D:/AminaRes/specs.json'))
OUT = r'C:\ADHD_agent\KB\产出-本地化与美术\X3\钓鱼_阿米娜钓鱼大师_20261106\资源清单_给程序_20261117\阿米娜皮肤_引用资源清单.html'
F = 'client/Assets/Res/'


def b64(n):
    p = 'D:/AminaRes/thumbs/' + n + '.jpg'
    return 'data:image/jpeg;base64,' + base64.b64encode(open(p, 'rb').read()).decode() if n and os.path.exists(p) else ''


def spec(n):
    s = S.get(n)
    if not s:
        return '—'
    if n.endswith('.mp4'):
        sbs = ('是（左彩右 alpha，单半 %d×%d）' % (s['w'] // 2, s['h'])) if 'sbs' in n else '否（不透明）'
        warn = ' <b class="warn">贴门禁</b>' if s['kbps'] > 5900 else ''
        return '%d×%d · %.2fs · %gfps · %d kbps%s · %s音轨 · SBS：%s' % (
            s['w'], s['h'], s['dur'], s['fps'], s['kbps'], warn, '有' if s['audio'] else '无', sbs)
    return '%d×%d · %s · %.0f KB' % (s['w'], s['h'], s['mode'], s['bytes'] / 1024)


G_A = 'A 英雄皮肤本体（HeroSkin 102004）'
G_B = 'B 女仆俱乐部（皮肤专属）'
G_C = 'C 道具'
G_D = 'D 纪念卡 101「钓鱼大师」'
G_E = 'E 钓鱼活动场景（Indigo 渔场，阿米娜穿本皮肤造型）'
MISS = '❌ df 无文件，Display_*.asset 未注册（tableResInfo 白名单里有）'
# 分组, 用途, DK, 文件, 规格key, 引用, 改皮
R = [
    (G_A, '皮肤头像：英雄列表/皮肤列表/编队；同时是皮肤道具 5302004 的图标', 'DK_Img_C_H_20_Skin04', F + 'UI/Spirits/Role/Character Portraits/Img_C_H_20_Skin04.png', 'Img_C_H_20_Skin04.png', 'Hero__HeroSkin.DK_HeadIcon（col5）；Item__Item 5302004.DK_Icon（col20）', '必出'),
    (G_A, '皮肤立绘：英雄详情/皮肤预览', 'DK_Role_F_20_Skin04', F + 'UI/Spirits/Role/FullLength/Role_F_20_Skin04.png', 'Role_F_20_Skin04.png', 'Hero__HeroSkin.DK_Fullbody（col6）', '必出'),
    (G_A, '英雄卡：图鉴/卡片', 'DK_Role_C_20_Skin04', F + 'UI/Spirits/Role/HeroCard/Role_C_20_Skin04.png', 'Role_C_20_Skin04.png', 'Hero__HeroSkin.DK_HeroCard（col9）', '必出'),
    (G_A, '皮肤展示视频（皮肤界面展示）', 'DK_video_102004', F + 'Video/VideoRes/HeroSkin/amina_skin04_sbs.mp4', 'amina_skin04_sbs.mp4', 'Hero__HeroSkin.DK_Video（col20）', '必出'),
    (G_A, '大地图/部队 3D 模型（沿用阿米娜原模型）', 'DK_Role_Pirate', F + 'Unit/Role/OutsourcingRes/Pirate/Role_Pirate.prefab', '', 'Hero__HeroSkin.DK_Model（col8）', '可复用'),
    (G_A, '传说档典藏角标（所有传说皮共用）', 'DK_img_heros_card_skin_title2', F + 'UI/Spirits/Skin/img_heros_card_skin_title2.png', 'img_heros_card_skin_title2.png', 'Hero__HeroSkin.DK_CollectIcon（col17）+ CollectTxt「传说」', '可复用（换档位才换）'),
    (G_A, '传说档皮肤卡片边框（所有传说皮共用）', 'DK_img_heros_card_skin_bg2', F + 'UI/Spirits/Skin/img_heros_card_skin_bg2.png', 'img_heros_card_skin_bg2.png', 'Hero__HeroSkin.DK_SkinListFrame（col19）', '可复用（换档位才换）'),
    (G_B, '共饮互动（第1层）未解锁首帧【做完并已合入 df / dev / master】', 'DK_img_heroclub_amina_102004_interact_drink_locked_firstframe', F + 'UI/Spirits/Skin/img_heroclub_amina_102004_interact_drink_locked_firstframe.png', 'img_heroclub_amina_102004_interact_drink_locked_firstframe.png', 'Hero__HeroSkin.DK_InteractDrinkLockedFirstFrame（col25）', '必出'),
    (G_B, '共饮互动（第1层）视频：收竿碰杯【做完并已合入 df / dev / master】', 'DK_video_heroclub_amina_102004_interact_drink', F + 'Video/HeroClubVideo/video_heroclub_amina_102004_interact_drink.mp4', 'video_heroclub_amina_102004_interact_drink.mp4', 'Hero__HeroSkin.DK_InteractDrinkVideo（col29）', '必出'),
    (G_B, '俱乐部待机循环（穿此皮肤时的俱乐部主界面）【做完并已合入 df：!5698，提交 1db031563df，11-17】', '（无 DK，按命名加载）', F + 'Video/HeroClubVideo/RoleF1020_102004_idle_sbs.mp4', 'RoleF1020_102004_idle_sbs.mp4', '代码命名：UIHeroClub.Interact.cs:706 ResolveClubVideoPath → RoleF{英雄组}_{皮肤}_idle_sbs.mp4；UIHeroClubPlayingCard.cs:153', '必出'),
    (G_B, '⚠耳语互动（第2层）未解锁首帧', 'DK_img_heroclub_amina_102004_interact_whisper_locked_firstframe', '【确实没做】全部远端分支 / KB / D 盘过程稿 / E:/X3Fishing* 都没有这张图；Display_*.asset 未注册（tableResInfo 白名单里有）', '', 'Hero__HeroSkin.DK_InteractWhisperLockedFirstFrame（col26）', '没做：第2层定稿后从成片取高光帧出'),
    (G_B, '⚠互动界面背景', 'DK_img_heroclub_amina_102004_interact_frame_bg', '【确实没做】全部远端分支 / KB / D / E 盘都没有；Display_*.asset 未注册（tableResInfo 白名单里有）', '', 'Hero__HeroSkin.DK_InteractBackground（col28）', '没做：要么出图注册，要么清空该列'),
    (G_B, '⚠耳语互动（第2层）QTE：时间轴 json ＋ 成片 mp4（多语 _{语种}.mp4）＋ 音效/语音', '（无 DK，按命名加载）', '【做完但没合，且未定稿】① 中文完整审片「浪漫版 v1.1」69.2s：C:/Users/linkang/Desktop/阿米娜声音审听_手机/一条成片_20261113/阿米娜_中文完整版_浪漫版_v1.1.mp4；② 分段源片 L1/L2 和 L1 四语（EN/RU/DE/FR，只有第一段）：KB/产出-本地化与美术/X3/钓鱼_阿米娜钓鱼大师_20261106/落地进游戏_20261110/第2层R6制作/一条成片/；③ L2r/L3/L4r 段、豆包配音、草稿时间轴 clean_4parts_qte.json：D:/KB_录屏过程稿/阿米娜第2层_20261113/romance_codex/。全部远端分支都没有；df 应落位 ' + F + 'Audio/HeroClubQte/102004/RoleF1020_102004_interact_whisper_qte.json（及同目录 mp4 / ogg），目前不存在', '', '代码命名：HeroClubQteLoader.cs:41 {QTE_ROOT}{皮肤}/RoleF{英雄组}_{皮肤}_interact_{层}_qte.json；HeroSkin.DK_InteractWhisperVideo（col30）留空 ⇒ 走命名。状态：case board「第2层浪漫版仍待用户定」；只有中文完整，四语只有第一段', '做完未合：资源见下方「第 2 层耳语（浪漫版，待合入）」'),
    (G_B, '⚠俱乐部打招呼 / 拒绝动作', '（无 DK，按命名加载）', '【确实没做】全部远端分支 / KB / D / E 盘都没有 RoleF1020_102004_greet_sbs.mp4 / _reject_sbs.mp4 ⇒ 运行时回退原皮 RoleF1020_0_*（画面是原皮造型）', '', '代码：UIHeroClub.Interact.cs:706-717 找不到专属片回退 _0_', '没做：建议出（否则穿原皮）'),
    (G_B, '⚠俱乐部触摸遮罩（手/头/身体判定区）', '（无 DK，按路径加载）', '【确实没做】全部远端分支 / KB / D / E 盘都没有 RoleF1020_102004_mask.png ⇒ 回退 ' + F + 'UI/Spirits/Club/images/mask/RoleF1020_0_mask.png（原皮轮廓，图为回退件）', 'RoleF1020_0_mask.png', '代码：UIHeroClub.Interact.cs:774/782 RoleF{英雄}_{皮肤}_mask.png，缺则 _0_', '没做：建议出（姿势不同判定区会偏）'),
    (G_B, '俱乐部互动行（对白 TID、好感数值，无美术）', '—', 'HeroClubInteract 第 66 行（1020 / 102004）；耳语解锁道具 1249 在基准行 20（DressCfgID=0）', '', 'HeroClubInteract__HeroClubInteract 66（皮肤行）/ 20（基准行 WhisperUnlockItem=1249，WhisperAffixVal=-1）', '只改配置'),
    (G_C, '皮肤道具「钓鱼大师·阿米娜」5302004：图标 = 皮肤头像（同一张）+ 金色底框', 'DK_Img_C_H_20_Skin04 + DK_Bg_CM_Item4', F + 'UI/Spirits/CommonNew/img_cm_bg_iconkuang_gold.png（底框，通用件）', 'img_cm_bg_iconkuang_gold.png', 'Item__Item 5302004.DK_Icon / DK_Background；UseParameter=102004|-1', '只改配置（图随头像）'),
    (G_C, '耳语信物 1249 图标（俱乐部耳语层解锁道具，钓鱼兑换商店）', 'DK_icon_global_amina_token_whisper', F + 'UI/Spirits/ItemIcons/New/icon_global_amina_token_whisper.png', 'icon_global_amina_token_whisper.png', 'Item__Item 1249.DK_Icon（col20）', '必出（造型相关）'),
    (G_E, '待机海报（视频加载前 / 待机第 0 帧）', 'DK_FishingGame_AminaSternPosterV7', F + 'UI/Sprite/FishingGame/AminaStern20261110/AminaSternPosterV7.jpg', 'AminaSternPosterV7.jpg', '代码常量：UIActivityFishGame.cs:540/616 ResolveFishingLook（indigo 分支）', '必出（造型在画面里）'),
    (G_E, '待机循环', 'DK_FishingGame_AminaSternIdleV7Video', F + 'Video/VideoRes/FishingGame/AminaSternIdleV7.mp4', 'AminaSternIdleV7.mp4', '代码常量：UIActivityFishGame.cs:613', '必出'),
    (G_E, '腿形四段①：咬钩→进入收线（!5751 今天修正）', 'DK_FishingGame_AminaEnterReel20261113Video', F + 'Video/VideoRes/FishingGame/FishingGame_AminaEnterReel20261113Video.mp4', 'FishingGame_AminaEnterReel20261113Video.mp4', '代码常量：UIActivityFishGame.cs:614（hooked）；提交 0cce110b951', '必出'),
    (G_E, '腿形四段②：收线循环', 'DK_FishingGame_AminaSternReelLoopV7cVideo', F + 'Video/VideoRes/FishingGame/FishingGame_AminaSternReelLoopV7cVideo.mp4', 'FishingGame_AminaSternReelLoopV7cVideo.mp4', '代码常量：UIActivityFishGame.cs:615（reel）；0cce110b951', '必出'),
    (G_E, '腿形四段③：出鱼定格（手动收线有渔获时）', 'DK_FishingGame_AminaCatchHold20261113Video', F + 'Video/VideoRes/FishingGame/FishingGame_AminaCatchHold20261113Video.mp4', 'FishingGame_AminaCatchHold20261113Video.mp4', '代码常量：UIActivityFishGame.CatchFlow.cs:31；0cce110b951', '必出'),
    (G_E, '腿形四段④：回到待机', 'DK_FishingGame_AminaReturnIdle20261113Video', F + 'Video/VideoRes/FishingGame/FishingGame_AminaReturnIdle20261113Video.mp4', 'FishingGame_AminaReturnIdle20261113Video.mp4', '代码常量：UIActivityFishGame.CatchFlow.cs:123；0cce110b951', '必出'),
    (G_E, '（已注册但业务代码未引用）咬钩过渡 V7c / 出鱼 V7d', 'DK_FishingGame_AminaSternHookBridgeV7cVideo / DK_FishingGame_AminaSternCatchV7dVideo', F + 'Video/VideoRes/FishingGame/FishingGame_AminaSternHookBridgeV7cVideo.mp4（另 …SternCatchV7dVideo.mp4）', 'FishingGame_AminaSternHookBridgeV7cVideo.mp4', '只在 DisplayKeyConfig.cs 声明，业务代码无引用（已被 20261113 两段替代）', '不用出'),
]


def cls(t, path):
    if t.startswith('做完未合'):
        return 'pend'
    if t.startswith('没做') or '❌' in path or '建议' in t or '缺' in t:
        return 'warn2'
    for k, v in (('必出', 'must'), ('可复用', 'reuse'), ('只改配置', 'cfg'), ('不用出', 'skip')):
        if t.startswith(k):
            return v
    return 'must'


rows, cur = [], None
for g, use, dk, path, key, ref, re_ in R:
    if g != cur:
        rows.append('<tr class="grp"><td colspan="6">%s</td></tr>' % html.escape(g))
        cur = g
    img = b64(key)
    th = '<img src="%s">' % img if img else '<div class="noimg">%s</div>' % ('无文件' if ('❌' in path or '确实没做' in path) else ('未落库' if '做完但没合' in path else '—'))
    rows.append('<tr><td class="th">%s</td><td><b>%s</b><div class="dk">%s</div></td><td class="path">%s</td><td>%s</td><td class="ref">%s</td><td><span class="tag %s">%s</span></td></tr>' % (
        th, html.escape(use), html.escape(dk), html.escape(path), spec(key) if key else '—', html.escape(ref), cls(re_, path), html.escape(re_)))

import sys
sys.path.insert(0, 'D:/AminaRes')
import l2_section
TODO = open('D:/AminaRes/todo.html', encoding='utf-8').read()
TODO = TODO[:TODO.rstrip().rfind('</div>')] + l2_section.TODO_COL + '</div>'
PIT = open('D:/AminaRes/pit.html', encoding='utf-8').read()
CSS = open('D:/AminaRes/style.css', encoding='utf-8').read()
doc = ('<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
       '<title>阿米娜钓鱼大师皮肤 引用资源清单</title><style>' + CSS + '</style></head><body>'
       '<h1>阿米娜「钓鱼大师」皮肤（HeroSkin 102004）· 引用资源清单</h1>'
       '<div class="sub">给程序改皮参考 · 基线 origin/dev_festival <b>0cce110b951</b>（2026-11-17 07:20 UTC，含 !5751 腿形视频）· '
       '追链：配置行 → DK → Display_*.asset guid → .meta → 文件；另 grep 代码的命名加载与常量引用 · 只读，未改仓库</div>'
       '<h2>改这款皮肤要出的清单</h2>' + TODO +
       '<h2>逐个资源（%d 行）</h2><table><tr><th>缩略图 / 视频首帧</th><th>用途 · DK</th><th>文件路径</th><th>规格</th><th>引用（表.字段 / 代码）</th><th>改皮</th></tr>' % len(R) +
       ''.join(rows) + '</table>' + l2_section.SECTION + '<h2>已知坑</h2><div class="pit">' + PIT + '</div>'
       '<p class="sub">标签：<span class="tag must">必出</span> 换造型必须重出 · <span class="tag reuse">可复用</span> 通用件不动 · '
       '<span class="tag cfg">只改配置</span> · <span class="tag warn2">缺/建议</span> 现在缺件或在回退 · <span class="tag skip">不用出</span>。'
       'SBS = 左半彩色、右半 alpha 灰度。数据脚本在 D:\\AminaRes\\（collect / resolve / fetch / specs / build_html，可复跑）。</p></body></html>')
open(OUT, 'w', encoding='utf-8').write(doc)
print(OUT, len(doc) // 1024, 'KB')
