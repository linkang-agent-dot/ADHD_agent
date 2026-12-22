# -*- coding: utf-8 -*-
"""生成 P2/P3 FINAL 的 剧情与文案.md + 接入清单.md（照 1085：提交 925775a950d / 6cc4532b906）"""
import os

B = r'C:/ADHD_agent/KB/产出-本地化与美术/X3/圣诞大富翁P2P3纪念卡_20261210'

CARDS = [
    dict(dir='P2_弗莱彻/FINAL', period='P2（12-17~23）', hero='弗莱彻', heroid=1030, eng='Fletcher', pre='fletcher', folder='Fletcher',
         skin='糖杖小红帽·弗莱彻 HeroSkin 103001 / Item 5303001（返场阶梯阶段2 12-16~22 同款）',
         cid=1088, grp=1134, item=180115, icon='xmas_fletcher', prop='220002', propnote='射手攻击 <color=#00B309>{0}</color>',
         name='炉边的礼物', desc='平安夜的船舱里炉火正暖，她坐在毛毯上替最后一份礼物系好红丝带，抬头冲你笑了笑：「别偷看——这份是给你的。」',
         desc_alt='平安夜的船舱里炉火正暖，红帽狙击手放下了枪，盘腿坐在毛毯上，替你系一个歪歪扭扭的蝴蝶结：「别偷看——这份是给你的。」',
         clash='1087《留给你的礼物》（贝拉，圣诞礼物工坊）描述是「把最后一条金缎带系成蝴蝶结，笑着推到你面前：『别的礼物都装车了——这一份，只给你。』」，与本卡「最后一份礼物 + 系丝带 + 这份是给你的」高度相似，且同在圣诞档。剧情已把礼物落到她的专属物件（第一发命中的弹壳）上区分；卡名和描述是否改用下面的建议版，请拍板。',
         m1t='歪掉的结', m2t='红帽的回礼',
         m1=[('', '平安夜的船泊在雪港，你推开船长舱的门，炉火正旺；她戴着红兜帽盘腿坐在毛毯上，四周堆满了没包完的礼物。'),
             ('弗莱彻', '来得正好！帮我按住这根丝带——这个结我已经打歪三回了。'),
             ('', '百步穿杨的红帽狙击手，偏偏对付不了一个蝴蝶结？'),
             ('弗莱彻', '扣扳机只要手稳，系蝴蝶结可得用心。……再笑，就不给你了。'),
             ('', '原来这一堆里，还有我的份？'),
             ('弗莱彻', '每个船员都有一份。至于你那份——等钟声敲过十二下再说。')],
         m2=[('', '夜深了，礼物袋空了大半；她把斗篷裹在腿上当毯子，挨着炉火坐下，脸颊被火光烘得微红。'),
             ('弗莱彻', '钟声快响了吧？过来坐，毛毯够我们两个人盖。'),
             ('', '船员们的礼物都分完了，那个系歪了结的盒子，你还没送出去。'),
             ('弗莱彻', '那是留到最后的。……喏，拿着，不许嫌结打得歪。'),
             ('', '是一枚……磨亮的弹壳？上面还刻着一顶小红帽。'),
             ('弗莱彻', '这是我第一次命中靶心的那发子弹。从今往后，我的准星只为你一个人校准。')],
         face1='船长舱壁炉前，戴着红兜帽坐在毛毯上系礼物丝带', face2='同一船舱，侧躺在炉前毛毯上，系好的礼物摆在你面前',
         mem1='你的手指按住丝带结，她抬头笑', mem2='炉火转暗，她捧出最后一份系歪了结的礼物递给你',
         src='v2 face1 c1 / v2 face2 c1（12-10 用户定稿：「新版这个很不错，没问题」）'),
    dict(dir='P3_克利欧佩特拉/FINAL', period='P3（12-24~30）', hero='克利欧佩特拉', heroid=1023, eng='Cleopatra', pre='cleopatra', folder='Cleopatra',
         skin='尼罗王后·克利欧佩特拉 HeroSkin 102301 / Item 5302301（珍宝集市返场）',
         cid=1089, grp=1135, item=180116, icon='xmas_cleopatra', prop='220002', propnote='射手攻击 <color=#00B309>{0}</color>',
         name='王后的初雪', desc='尼罗河畔从不落雪，今夜港口的初雪却落进了王后的掌心；她把第一片雪花递到你面前——这份圣诞礼物，只给你。',
         desc_alt='尼罗河畔从不落雪，今夜港口的初雪却落进了王后的掌心；她把第一片雪花递到你面前，要你陪她看完今冬的每一场雪。',
         clash='结尾「这份圣诞礼物，只给你」与 1087《留给你的礼物》的「这一份，只给你」句式相近；如要避开，可用下面的建议版。',
         m1t='第一场雪', m2t='掌心的雪',
         m1=[('', '平安夜，港口落下了今冬的第一场雪；她站在宫殿露台的栏杆边，仰着头，伸出掌心去接那些从未见过的白色花瓣。'),
             ('克利欧佩特拉', '你看——尼罗河畔的天空，从来不会落下这样的东西。它在我掌心里……化掉了。'),
             ('', '雪就是这样，抓不住的。露台上风大，先把这件披肩披上。'),
             ('克利欧佩特拉', '让一位王后受冻，确实是你的失职。……不过这件披肩，很暖。'),
             ('', '王后陛下要回殿里吗？舞会还在等你。'),
             ('克利欧佩特拉', '让他们等。今夜我只想看雪——而且，要你陪着看。')],
         m2=[('', '夜深了，舞会的乐声渐渐远去；她裹着那件白狐披肩坐在金火盆旁，睫毛上还停着一片没化的雪。'),
             ('克利欧佩特拉', '我命人去找过了，整座港口都没有能把雪留住的匠人。'),
             ('', '你想把雪带回尼罗河？'),
             ('克利欧佩特拉', '我想把今晚带回去。可惜，它和雪一样，一碰就化。'),
             ('', '那就每年冬天都来，我陪你看。'),
             ('克利欧佩特拉', '……这是我收过最好的圣诞礼物。记住，王后的约定，一年也不许缺席。')],
         face1='宫殿雪夜露台，第一次见雪，伸手接雪花', face2='同一露台，坐在白毛毯栏杆长凳上，指尖接雪，旁有金火盆',
         mem1='你替她披上白狐披肩，她望着掌心融化的雪花', mem2='火盆旁，她指尖托着一片雪花递给你',
         src='face1 c2 / face2 c1（12-10 用户定：「P3用圣诞克里欧佩特拉就行」）'),
]


def dlg_rows(c):
    rows = []
    for mi, (lines, title) in enumerate(((c['m1'], c['m1t']), (c['m2'], c['m2t'])), 1):
        for li, (who, txt) in enumerate(lines, 1):
            i = c['cid'] * 10000 + mi * 100 + li
            nxt = 0 if li == 6 else i + 1
            rows.append((i, nxt, f"纪念卡{c['cid']}-{title}-{li}", txt, who, f"DK_img_memorial_card_{c['cid']}_memory{mi}"))
    return rows


for c in CARDS:
    d = os.path.join(B, c['dir'])
    cid, pre = c['cid'], c['pre']
    # ---- 剧情与文案.md
    t = [f"# {c['period']} 纪念卡《{c['name']}》· 剧情与文案（中文原文）\n",
         f"- 英雄：{c['hero']}（Hero {c['heroid']}）· 皮肤：{c['skin']}",
         f"- 定稿卡面：{c['src']}",
         f"- 卡号 / 组号 / 道具号为**建议值**（{cid} / {c['grp']} / {c['item']}），接入前在 origin/dev_festival 复核占用。\n",
         "## 卡名与描述\n", f"- **卡名**：{c['name']}", f"- **描述**：{c['desc']}",
         f"- **获取说明**（GetTips / GetMoreTips，照 1085）：圣诞节活动获取\n",
         f"> ⚠️ 撞题提示：{c['clash']}", f"> - 建议版描述：{c['desc_alt']}\n",
         "## 回忆剧情（照 1085：2 段 × 6 行；旁白 → 她 → 你 → 她 → 你 → 她）\n",
         "等级解锁（照 1085 的 MemorialCardLevel.UnlockContents）：Lv2 回忆一 → Lv3 第二卡面 → Lv4 回忆二 → Lv5 第一动态 → Lv6 第二动态。\n"]
    for mi, key in ((1, 'm1'), (2, 'm2')):
        t.append(f"### 回忆{'一二'[mi-1]}《{c[key + 't']}》（插图 {pre}_t4_memory_{mi}.png：{c['mem%d' % mi]}）\n")
        t.append("| 行 | 说话人 | 台词 |\n|---|---|---|")
        for li, (who, txt) in enumerate(c[key], 1):
            t.append(f"| {li} | {who or ('旁白' if li == 1 else '你')} | {txt} |")
        t.append("")
    t += ["## 画面说明\n", f"- face1：{c['face1']}", f"- face2：{c['face2']}",
          "- 动态：只有呼吸、眨眼 / 垂眼、发梢、斗篷边、炉火 / 火盆闪动、窗外或空中飘雪；无镜头推拉，无新增光效；金框由静态图覆盖，逐帧不动。"]
    open(os.path.join(d, '剧情与文案.md'), 'w', encoding='utf-8').write('\n'.join(t) + '\n')

    # ---- 接入清单.md
    rows = dlg_rows(c)
    L = [f"# {c['period']} 纪念卡《{c['name']}》· 接入清单（照 1085）\n",
         "> 范本：x3-project 提交 925775a950d（1085 回忆 + 双动态）、6cc4532b906（1085 face2 / memory2 / 动态替换）。本目录只落 KB，**仓库未动**。",
         f"> 卡号 {cid}、Group {c['grp']}、道具 {c['item']}、Dialogue {cid}0101~ 均为**建议值**：12-10 在 origin/dev_festival 查过未占用（MemorialCard 最大 1087、Level Group 最大 1133、道具 180114 之后空），接入前再复核一次。\n",
         "## 一、新增文件（本目录 → 仓库路径）\n",
         "| 本目录文件 | 仓库路径 | 规格 |\n|---|---|---|",
         f"| `{pre}_t4_face1.png` | `client/Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_face1.png` | 680×1024 RGB |",
         f"| `{pre}_t4_face2.png` | `client/Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_face2.png` | 680×1024 RGB |",
         f"| `{pre}_t4_memory_1.png` | `client/Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_memory_1.png` | 576×1024 RGB |",
         f"| `{pre}_t4_memory_2.png` | `client/Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_memory_2.png` | 576×1024 RGB |",
         f"| `{pre}_t4_face1_dynamic.mp4` | `client/Assets/Res/Video/Memory/{pre}_t4_face1_dynamic.mp4` | 680×1024 / 24fps / 97 帧 / 4.04s / H.264 yuv420p / 无音轨 |",
         f"| `{pre}_t4_face2_dynamic.mp4` | `client/Assets/Res/Video/Memory/{pre}_t4_face2_dynamic.mp4` | 同上 |",
         f"| `icon_card_image_{'P2' if cid == 1088 else 'P3'}.png` → 改名 `icon_card_image_{c['icon']}.png` | `client/Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_{c['icon']}.png` | 256×256 RGBA |",
         "", f"- `{c['folder']}/` 目录" + ("在仓库里**不存在，需新建**（连同文件夹 .meta）。" if c['folder'] == 'Fletcher' else "已存在（卡 88 的 t2 资源在里面），本卡用 t4 命名，不覆盖 88。"),
         "- 每个文件都要带 `.meta`（新 guid）；png 走 Sprite 导入设置，与 samira_t4_* 同；mp4 的 VideoClipImporter 与 samira_t4_face*_dynamic.mp4.meta 同（importAudio 0）。",
         "- 1360×2048 母版 `*_1360x2048.png` 只留 KB，不进仓库。\n",
         "## 二、DisplayKey（照 1085 的 4 处 + tableResInfo）\n",
         "| DK | Display_*.asset（Editor） | Path_*.asset objPath |\n|---|---|---|"]
    for k, disp, path in [
        (f"img_memorial_card_{cid}_face1", 'Display_Memory', f"Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_face1.png"),
        (f"img_memorial_card_{cid}_face2", 'Display_Memory', f"Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_face2.png"),
        (f"img_memorial_card_{cid}_memory1", 'Display_Memory', f"Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_memory_1.png"),
        (f"img_memorial_card_{cid}_memory2", 'Display_Memory', f"Assets/Res/UI/Spirits/MemorialCardUpgrade/{c['folder']}/{pre}_t4_memory_2.png"),
        (f"video_memorial_card_{cid}_face1", 'Display_Video', f"Assets/Res/Video/Memory/{pre}_t4_face1_dynamic.mp4"),
        (f"video_memorial_card_{cid}_face2", 'Display_Video', f"Assets/Res/Video/Memory/{pre}_t4_face2_dynamic.mp4"),
        (f"icon_card_image_{c['icon']}", 'Display_Item', f"Assets/Res/UI/Spirits/ItemIcons/New/icon_card_image_{c['icon']}.png")]:
        L.append(f"| `DK_{k}` | `{disp}.asset` 加 key `{k}`（type 同文件内邻行，exportCode 0） | `{disp.replace('Display', 'Path')}.asset` keys + values 各加一行：`{path}` |")
    L += ["", "- 以上 7 个 `DK_*` 都要加进 `client/Assets/Editor/Config/tableResInfo.txt`（按字母序插入，参照 1085 的位置）。",
          "- 落库流程走 x3-dk-register skill，收口跑 x3-repo-displaykey 门禁。\n",
          "## 三、配置行（gdconfig/tsv）\n",
          "### MemorialCard__MemorialCard.tsv（1 行，列序照 1085）\n", "```",
          '\t'.join([str(cid), c['propnote'], c['name'], c['desc'], f"DK_img_memorial_card_{cid}_face1", f"DK_img_memorial_card_{cid}_face1", '', '圣诞节活动获取', '圣诞节活动获取', str(c['grp']), '',
                     f"MemorialCardUpgrade/{c['folder']}/{pre}_t4_face2", f"Assets/Res/Video/Memory/{pre}_t4_face2_dynamic.mp4", f"DK_img_memorial_card_{cid}_face2",
                     f"DK_video_memorial_card_{cid}_face1", f"DK_video_memorial_card_{cid}_face2", f"{cid}0101", f"{cid}0201", c['m1t'], c['m2t'], '', '']), "```",
          "- 第 11 列（纪念簿排序）照 1085 留空。属性列照 1085 填 `射手攻击`，数值请数值负责人确认。\n",
          f"### MemorialCard__MemorialCardLevel.tsv（6 行，Group {c['grp']}，数值照 1085 的 1131 组，末列 UnlockContents）\n", "```"]
    for lv, (num, pv, pw, un) in enumerate([(1, 500, 2000, ''), (1, 1200, 4800, '1'), (2, 2200, 8800, '2'), (4, 3400, 13600, '3'), (6, 4700, 18800, '4'), (6, 6000, 24000, '5')], 1):
        L.append('\t'.join([f"{c['grp']}00{lv}", c['name'], str(c['grp']), str(lv), str(num), c['prop'], c['propnote'], str(pv), str(pw), '0', '0', un]))
    L += ["```", "- UnlockContents：1 回忆一 / 2 第二卡面 / 3 回忆二 / 4 第一动态 / 5 第二动态。\n",
          "### Dialogue__Dialogue.tsv（12 行，列序照 10850101~10850206：ID / NextID / Type=1 / 备注 / DialogueTxt / TxtType=1 / RoleName / RoleBust 空 / DK_Spine 空 / RoleSide=1 / DK_Bg）\n", "```"]
    for i, nxt, note, txt, who, bg in rows:
        L.append('\t'.join([str(i), str(nxt), '1', note, txt, '1', who, '', '', '1', bg]))
    L += ["```", "- 1085 的旁白行和「你」的行 RoleName 都留空，只有她的行填名字。\n",
          f"### Item__Item.tsv（1 行，照 180113 / 180114 的写法：Type 9、子类 15、参数 = 卡号 {cid}、图标 DK_icon_card_image_{c['icon']}、DK_Bg_CM_Item4、排序 9998）\n",
          f"- 名称：`{c['name']}（纪念卡）`；描述：`圣诞节活动奖励。使用后获得{c['hero']}纪念卡「{c['name']}」。`；获取说明：`圣诞节活动获取`。",
          "- 直接复制 180114 整行再改 ID / 名称 / 描述 / 参数 / 图标 DK，别手拼列。\n",
          "### i18n Text__Text.tsv（照 1085，中文原文如上；10 语翻译走 x3-translation-automatic）\n",
          f"- `TXT_MemorialCard_Name_{cid}` / `TXT_MemorialCard_Desc_{cid}` / `TXT_MemorialCard_GetTips_{cid}` / `TXT_MemorialCard_GetMoreTips_{cid}`（GetTips 可复用 1085 那条已校对的合并键）",
          f"- `TXT_MemorialCard_Memory1Title_{cid}`（{c['m1t']}）/ `TXT_MemorialCard_Memory2Title_{cid}`（{c['m2t']}）",
          f"- `TXT_Dialogue_DialogueTxt_{cid}0101`~`{cid}0106`、`{cid}0201`~`{cid}0206`（12 条）",
          f"- `TXT_Dialogue_RoleName_{cid}0102|…0104|…0106|…0202|…0204|…0206` 合并键 = {c['hero']}",
          f"- `TXT_Item_Name_{c['item']}` / `TXT_Item_Desc_{c['item']}` / `TXT_Item_ObtainTips_{c['item']}`\n",
          "## 四、接入后要挂的地方（不在 1085 那两个提交里，提醒）\n",
          f"- ActvVoyage「纪念卡预览」列改成 {cid}；阶段奖励 350 / 700 / 1000 / 1500 分的本期卡包 Reward 指向道具 {c['item']}（见 `产出-数值设计\\X3_12月圣诞节\\大富翁四期_换数值_纪念卡_返场_20261210.md`）。",
          "- 成就礼包第 4~6 档带本期纪念卡。",
          "- 导表 + 本地验证：x3-config-export；分支 / MR：x3-config-mr；审查：x3-config-review。"]
    open(os.path.join(d, '接入清单.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print('ok', d)
