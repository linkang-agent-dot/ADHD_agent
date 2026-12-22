# -*- coding: utf-8 -*-
"""公会远航赛：5 个个人称号 + 「远航船长」头像框的本体配置（2026-10-15）。
用法：python gen_title_frame_config.py <x3仓 gdconfig/tsv 目录>   （幂等：先删本脚本的 ID / key 再重写）
写什么：
- PlayerTitle 120~124（铭牌 Category=2，无 BUFF，品质 蓝/紫/紫/橙/橙）+ 125「远航船长」铭牌（船长通行证 Lv20，10-15 用户定）
- Item 82031~82036 称号道具（UseEffect 18，`<title>|1209600` = 14 天）+ 80132 头像框道具（UseEffect 4，`10098|1209600`）
- PersonalizeAvatarFrameCfg 10098（Unlock=1，无属性无虚战力）
- i18n Text：称号名并进已有 TXT_GuildRegatta_MeritTitle_1..5 行；14d 标签并进 TXT_Item_Subtitle_80131 行；其余新行 16 语
奖励接线（Reward 937101~937105 / 938203 追加 80132 / Node Owner=1）在 gen_rewards_config_v02.py。
时效先例：头衔道具 82001~82003（`101|2592000` 30 天）、头像框道具 80131 至尊盟契（`10025|1209600` 14 天，标签 14d）。
"""
import io
import os
import sys

TIERS = [  # key, 称号ID, 道具ID, 中文名, 品质(1蓝2紫3橙), 道具底框
    ('apprentice', 120, 82031, '见习水手', 1, 'DK_Bg_CM_Item2'),
    ('able', 121, 82032, '熟练水手', 2, 'DK_Bg_CM_Item3'),
    ('mate', 122, 82033, '大副', 2, 'DK_Bg_CM_Item3'),
    ('navigator', 123, 82034, '航海长', 3, 'DK_Bg_CM_Item4'),
    ('legend', 124, 82035, '传奇船长', 3, 'DK_Bg_CM_Item4'),
]
# 铭牌；来源=船长通行证（文案用 F_OBTAIN）。10-15 用户定和 124 区分：品质 4=炫彩（客户端 UIHelper.Skin 已有 4→rainbow 底/字色，
# 与至尊皮同一口径；现役头衔全是 3，125 是唯一炫彩），道具底框 DK_Bg_CM_Item5（炫彩，先例 81152 / 回忆卡）；远航赛看板 SetQuality 夹到 1~3 不受影响
CAPTAIN = ('captain', 125, 82036, '远航船长', 4, 'DK_Bg_CM_Item5')
FRAME_ITEM_BG = 'DK_Bg_CM_Item5'  # 头像框道具与 125 同一身份同一套视觉
ALL = TIERS + [CAPTAIN]
FRAME_ID, FRAME_ITEM, FRAME_ORDER = 10098, 80132, 98
DUR = 1209600  # 14 天
TITLE_ORDER0 = 12  # 现役铭牌 Order 用到 11

T_OBTAIN = '公会远航赛个人功勋达标获取'
T_DESC = '使用后可获得公会远航赛头衔，有效期14天。可在装扮界面佩戴！'
F_NAME = '远航船长'
F_OBTAIN = '公会远航赛船长通行证获取'
F_DESC = '使用后可获得头像框「远航船长」，有效期14天。'
# 头像框道具 80132 与铭牌道具 82036 同叫「远航船长」，道具名加「头像框」区分（背包里两件并排）
F_ITEM_NAMES = ['远航船长头像框（14天）', 'Voyage Captain Frame (14d)', 'Marco de Capitán de Travesía (14d)', 'Cadre Capitaine de Voyage (14j)',
                'Bingkai Kapten Pelayaran (14 hari)', 'Reisekapitän-Rahmen (14Tg)', '원항 선장 프레임(14일)', '遠航船長頭像框（14天）',
                'Рамка «Капитан плавания» (14д)', 'Рамка «Капітан плавання» (14д)', '遠航船長フレーム（14日）', 'Cornice Capitano di Traversata (14g)',
                'Ramka Kapitana Rejsu (14d)', 'Moldura Capitão de Viagem (14d)', 'Sefer Kaptanı Çerçevesi (14g)', 'กรอบกัปตันเดินเรือ (14 วัน)']

# 16 语：cn en sp fr id de kr zh ru ua jp it pl po tr th（术语对齐 TXT_GuildRegatta_*）
DAYS = ['（14天）', ' (14d)', ' (14d)', ' (14j)', ' (14 hari)', ' (14Tg)', '(14일)', '（14天）', ' (14д)', ' (14д)',
        '（14日）', ' (14g)', ' (14d)', ' (14d)', ' (14g)', ' (14 วัน)']
TITLE_NAMES = {  # 与 TXT_GuildRegatta_MeritTitle_1..5 一字不差
    'apprentice': ['见习水手', 'Apprentice Sailor', 'Marinero Aprendiz', 'Matelot Apprenti', 'Pelaut Magang', 'Schiffsjunge', '견습 선원', '見習水手', 'Юнга', 'Юнга', '見習い水夫', 'Mozzo', 'Majtek', 'Marinheiro Aprendiz', 'Çırak Denizci', 'กะลาสีฝึกหัด'],
    'able': ['熟练水手', 'Able Sailor', 'Marinero Experto', 'Matelot Confirmé', 'Pelaut Mahir', 'Vollmatrose', '숙련 선원', '熟練水手', 'Опытный матрос', 'Досвідчений матрос', '熟練水夫', 'Marinaio Esperto', 'Starszy Marynarz', 'Marinheiro Hábil', 'Usta Denizci', 'กะลาสีชำนาญการ'],
    'mate': ['大副', 'First Mate', 'Primer Oficial', 'Second', 'Mualim Satu', 'Erster Offizier', '일등 항해사', '大副', 'Старпом', 'Старпом', '一等航海士', 'Primo Ufficiale', 'Pierwszy Oficer', 'Imediato', 'İkinci Kaptan', 'ต้นเรือ'],
    'navigator': ['航海长', 'Navigator', 'Navegante', 'Navigateur', 'Navigator', 'Navigator', '항해장', '航海長', 'Штурман', 'Штурман', '航海長', 'Navigatore', 'Nawigator', 'Navegador', 'Seyir Subayı', 'ต้นหน'],
    'legend': ['传奇船长', 'Legendary Captain', 'Capitán Legendario', 'Capitaine Légendaire', 'Kapten Legendaris', 'Legendärer Kapitän', '전설의 선장', '傳奇船長', 'Легендарный капитан', 'Легендарний капітан', '伝説の船長', 'Capitano Leggendario', 'Legendarny Kapitan', 'Capitão Lendário', 'Efsanevi Kaptan', 'กัปตันในตำนาน'],
}
FRAME_NAMES = ['远航船长', 'Voyage Captain', 'Capitán de Travesía', 'Capitaine de Voyage', 'Kapten Pelayaran', 'Reisekapitän',
               '원항 선장', '遠航船長', 'Капитан плавания', 'Капітан плавання', '遠航船長', 'Capitano di Traversata',
               'Kapitan Rejsu', 'Capitão de Viagem', 'Sefer Kaptanı', 'กัปตันเดินเรือ']
TXT_T_OBTAIN = [T_OBTAIN, 'Reach the Merit threshold in the Guild Regatta', 'Alcanza el mérito requerido en la Regata de Gremios',
                'Atteins le mérite requis dans la Régate de Guilde', 'Capai ambang Jasa di Regata Guild',
                'Erreiche die Verdienstschwelle in der Gildenregatta', '길드 원항 레이스에서 개인 공훈 달성 시 획득', '公會遠航賽個人功勳達標獲取',
                'Наберите нужные заслуги в Регате гильдий', 'Наберіть потрібні заслуги в Регаті гільдій', 'ギルド遠航レースで個人功績が条件に達すると獲得',
                'Raggiungi la soglia di merito nella Regata di Gilda', 'Osiągnij próg zasług w Regatach Gildii',
                'Alcance o mérito necessário na Regata de Guildas', 'Lonca Regatası\'nda Liyakat eşiğine ulaş', 'ได้รับเมื่อเกียรติคุณถึงเกณฑ์ในการแข่งเรือกิลด์']
TXT_T_DESC = [T_DESC, 'Grants a Guild Regatta title for 14 days. Equip in the Skin menu.',
              'Otorga un título de la Regata de Gremios durante 14 días. ¡Se puede equipar en la interfaz de personalización!',
              'Accorde un titre de la Régate de Guilde pendant 14 jours. Peut être équipé dans l\'interface de personnalisation !',
              'Memberikan gelar Regata Guild selama 14 hari. Dapat dipakai di antarmuka kostum!',
              'Verleiht 14 Tage lang einen Titel der Gildenregatta. Kann im Benutzerdefiniert-Interface ausgerüstet werden!',
              '사용 시 길드 원항 레이스 칭호를 14일간 획득합니다. 꾸미기 화면에서 착용할 수 있어요!',
              '使用後可獲得公會遠航賽頭銜，有效期14天。可在裝扮介面佩戴！',
              'Дает титул Регаты гильдий на 14 дней. Можно экипировать в интерфейсе настройки!',
              'Надає титул Регати гільдій на 14 днів. Може бути оснащено в інтерфейсі налаштування!',
              '使用するとギルド遠航レースの称号を14日間獲得。装備画面で装備可能！',
              'Concede un titolo della Regata di Gilda per 14 giorni. Equipaggia nel menu Skin.',
              'Przyznaje tytuł Regat Gildii na 14 dni. Wyposażaj w menu Skórek.',
              'Concede um título da Regata de Guildas por 14 dias. Equipe no menu de Skins.',
              '14 günlüğüne Lonca Regatası unvanı kazandırır. Kostüm menüsünden kuşanılabilir!',
              'ใช้เพื่อรับฉายาการแข่งเรือกิลด์ 14 วัน สวมใส่ได้ที่หน้าแต่งตัว!']
TXT_F_OBTAIN = [F_OBTAIN, 'From the Guild Regatta Captain Pass', 'Se obtiene con el Pase de Capitán de la Regata de Gremios',
                'Obtenu avec le Pass Capitaine de la Régate de Guilde', 'Didapat dari Pass Kapten Regata Guild',
                'Aus dem Kapitäns-Pass der Gildenregatta', '길드 원항 레이스 선장 패스에서 획득', '公會遠航賽船長通行證獲取',
                'Из Пропуска капитана Регаты гильдий', 'З Перепустки капітана Регати гільдій', 'ギルド遠航レースの船長パスで獲得',
                'Dal Pass Capitano della Regata di Gilda', 'Z Przepustki Kapitana Regat Gildii', 'Do Passe de Capitão da Regata de Guildas',
                'Lonca Regatası Kaptan Biletinden', 'ได้จากพาสกัปตันการแข่งเรือกิลด์']
TXT_F_DESC = [F_DESC, 'Grants the "Voyage Captain" avatar frame for 14 days.',
              'Otorga el marco de avatar «Capitán de Travesía» durante 14 días.',
              'Accorde le cadre d\'avatar «Capitaine de Voyage» pendant 14 jours.',
              'Memberikan bingkai avatar “Kapten Pelayaran” selama 14 hari.',
              'Verleiht 14 Tage lang den Avatarrahmen „Reisekapitän“.',
              '사용 시 아바타 프레임 「원항 선장」을 14일간 획득합니다.',
              '使用後可獲得頭像框「遠航船長」，有效期14天。',
              'Дает рамку аватара «Капитан плавания» на 14 дней.',
              'Надає рамку аватара «Капітан плавання» на 14 днів.',
              '使用するとアバターフレーム「遠航船長」を14日間獲得。',
              'Concede la cornice avatar «Capitano di Traversata» per 14 giorni.',
              'Przyznaje ramkę awatara „Kapitan Rejsu” na 14 dni.',
              'Concede a moldura de avatar “Capitão de Viagem” por 14 dias.',
              '14 günlüğüne “Sefer Kaptanı” avatar çerçevesi kazandırır.',
              'ใช้เพื่อรับกรอบอวาตาร์ “กัปตันเดินเรือ” 14 วัน']


def rd(path):
    data = io.open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in data else '\n'
    return data, nl


def wr(path, lines, nl):
    io.open(path, 'w', encoding='utf-8', newline='').write(nl.join(lines))


def upsert_rows(path, ids, new_rows):
    """删掉首列在 ids 内的行，把 new_rows 插在最后一个非空行后面。"""
    data, nl = rd(path)
    lines = [l for l in data.split(nl) if l.split('\t', 1)[0] not in ids]
    last = max(i for i, l in enumerate(lines) if l.strip())
    lines[last + 1:last + 1] = new_rows
    wr(path, lines, nl)


def pad(cells, n):
    return cells + [''] * (n - len(cells))


def main(tsv):
    # PlayerTitle
    p = os.path.join(tsv, 'PlayerTitle__PlayerTitle.tsv')
    rows = []
    for i, (k, tid, _, name, q, _) in enumerate(ALL):
        rows.append('\t'.join([str(tid), name, f'DK_img_Activity_regatta_title_{k}', '', '100|1000', F_OBTAIN if k == 'captain' else T_OBTAIN,
                               f'DK_icon_global_regattatitle_{k}', str(q), str(TITLE_ORDER0 + i), '2', '0']))
    upsert_rows(p, {str(t[1]) for t in ALL}, rows)

    # Item（列数照 82024 行）
    p = os.path.join(tsv, 'Item__Item.tsv')
    data, _ = rd(p)
    n = len(next(l for l in data.splitlines() if l.startswith('82024\t')).split('\t'))
    rows = []
    for k, tid, iid, name, _, bg in ALL:
        c = pad([], n)
        c[0], c[1], c[2], c[3], c[4], c[6], c[7], c[8] = str(iid), name + '（14天）', '玩家头衔-公会远航赛', T_DESC, '9', '1', '18', f'{tid}|{DUR}'
        c[11], c[20], c[23], c[24], c[28] = F_OBTAIN if k == 'captain' else T_OBTAIN, f'DK_icon_global_regattatitle_{k}', bg, '14d', '9999'
        rows.append('\t'.join(c))
    c = pad([], n)
    c[0], c[1], c[2], c[3], c[4], c[6], c[7], c[8] = str(FRAME_ITEM), F_ITEM_NAMES[0], '头像框-公会远航赛', F_DESC, '9', '1', '4', f'{FRAME_ID}|{DUR}'
    c[11], c[20], c[23], c[24], c[28] = F_OBTAIN, 'DK_Img_Player_AvatarFrame_regatta_captain', FRAME_ITEM_BG, '14d', '9999'
    rows.append('\t'.join(c))
    upsert_rows(p, {str(t[2]) for t in ALL} | {str(FRAME_ITEM)}, rows)

    # AvatarFrame（无属性、无虚战力；Unlock=1 道具解锁）
    p = os.path.join(tsv, 'Personalize__PersonalizeAvatarFrameCfg.tsv')
    upsert_rows(p, {str(FRAME_ID)}, ['\t'.join([str(FRAME_ID), '', str(FRAME_ORDER), '1', 'DK_Img_Player_AvatarFrame_regatta_captain',
                                                F_OBTAIN, '', '', '', F_NAME, ''])])

    # Text
    p = os.path.join(tsv, 'i18n', 'Text__Text.tsv')
    data, nl = rd(p)
    lines = data.split(nl)
    mine = {f'TXT_PlayerTitle_Name_{t[1]}' for t in ALL} | {f'TXT_PlayerTitle_ObtainDesc_{t[1]}' for t in ALL} \
        | {f'TXT_Item_{f}_{t[2]}' for t in ALL for f in ('Name', 'Desc', 'ObtainTips', 'Subtitle')} \
        | {f'TXT_Item_{f}_{FRAME_ITEM}' for f in ('Name', 'Desc', 'ObtainTips', 'Subtitle')} \
        | {f'TXT_PersonalizeAvatarFrameCfg_{f}_{FRAME_ID}' for f in ('Name', 'SourceDesc')}

    out = []
    for l in lines:  # 先把本脚本的 key 从所有行里摘掉（幂等）；只剩本脚本 key 的行整行删
        c = l.split('\t')
        ks = c[0].split('|')
        if any(k in mine for k in ks):
            ks = [k for k in ks if k not in mine]
            if not ks:
                continue
            c[0] = '|'.join(ks)
            l = '\t'.join(c)
        out.append(l)
    lines = out

    def add_keys(anchor, keys):
        for i, l in enumerate(lines):
            c = l.split('\t')
            if anchor in c[0].split('|'):
                c[0] = c[0] + '|' + '|'.join(keys)
                lines[i] = '\t'.join(c)
                return
        raise SystemExit('anchor not found: ' + anchor)

    for i, t in enumerate(TIERS, 1):
        add_keys(f'TXT_GuildRegatta_MeritTitle_{i}', [f'TXT_PlayerTitle_Name_{t[1]}'])
    add_keys('TXT_Item_Subtitle_80131', [f'TXT_Item_Subtitle_{t[2]}' for t in ALL] + [f'TXT_Item_Subtitle_{FRAME_ITEM}'])

    width = len(next(l for l in lines if l.startswith('TXT_GuildRegatta_MeritTitle_1')).split('\t'))

    def row(keys, langs):
        assert len(langs) == 16 and all(x.strip() for x in langs), keys
        return '\t'.join(pad(['|'.join(keys), 'AI', ''] + langs, width))

    new = []
    for k, tid, iid, name, _, _ in TIERS:
        new.append(row([f'TXT_Item_Name_{iid}'], [a + d for a, d in zip(TITLE_NAMES[k], DAYS)]))
    new.append(row([f'TXT_Item_Name_{CAPTAIN[2]}'], [a + d for a, d in zip(FRAME_NAMES, DAYS)]))  # 铭牌道具「远航船长（14天）」
    new.append(row([f'TXT_Item_Desc_{t[2]}' for t in ALL], TXT_T_DESC))
    new.append(row([f'TXT_Item_ObtainTips_{t[2]}' for t in TIERS] + [f'TXT_PlayerTitle_ObtainDesc_{t[1]}' for t in TIERS], TXT_T_OBTAIN))
    new.append(row([f'TXT_Item_Name_{FRAME_ITEM}'], F_ITEM_NAMES))  # 头像框道具「远航船长头像框（14天）」
    new.append(row([f'TXT_Item_Desc_{FRAME_ITEM}'], TXT_F_DESC))
    new.append(row([f'TXT_Item_ObtainTips_{FRAME_ITEM}', f'TXT_PersonalizeAvatarFrameCfg_SourceDesc_{FRAME_ID}',
                    f'TXT_Item_ObtainTips_{CAPTAIN[2]}', f'TXT_PlayerTitle_ObtainDesc_{CAPTAIN[1]}'], TXT_F_OBTAIN))
    new.append(row([f'TXT_PersonalizeAvatarFrameCfg_Name_{FRAME_ID}', f'TXT_PlayerTitle_Name_{CAPTAIN[1]}'], FRAME_NAMES))
    last = max(i for i, l in enumerate(lines) if l.strip())
    lines[last + 1:last + 1] = new
    wr(p, lines, nl)
    print('ok: PlayerTitle', len(ALL), '/ Item', len(ALL) + 1, '/ AvatarFrame 1 / Text 新行', len(new))


if __name__ == '__main__':
    main(sys.argv[1])
