# -*- coding: utf-8 -*-
"""圣诞传说皮新配色两套 Text 行（16 语种，状态 AI）。列序 cn en sp fr id de kr zh ru ua jp it pl po tr th；行宽 28。
皮肤名 = 原皮现役译名 + （换装名），照 103603「拉拉队长·哈妮（黑金）」。"""
CH = {
    '101710': ['酒红蔷薇', 'Burgundy Rose', 'Rosa Borgoña', 'Rose Bordeaux', 'Mawar Burgundy', 'Burgunderrose', '버건디 로즈', '酒紅薔薇', 'Бордовая роза', 'Бордова троянда', 'ワインレッドの薔薇', 'Rosa Borgogna', 'Burgundowa Róża', 'Rosa Borgonha', 'Bordo Gül', 'กุหลาบเบอร์กันดี'],
    '104010': ['冰蓝银霜', 'Ice-Blue Silverfrost', 'Escarcha Azul Plateada', 'Givre Bleu Argenté', 'Embun Beku Biru Perak', 'Eisblauer Silberfrost', '아이스블루 실버 프로스트', '冰藍銀霜', 'Льдисто-голубой серебряный иней', 'Крижано-блакитна срібна паморозь', 'アイスブルーの銀霜', 'Brina Azzurro Argento', 'Lodowobłękitny Srebrny Szron', 'Geada Azul-Prateada', 'Buz Mavisi Gümüş Kırağı', 'น้ำค้างแข็งเงินฟ้าน้ำแข็ง'],
}
# 礼包名 / 获取提示模板：{} = 换装名
PACK_T = ['{}换装礼包', '{} Outfit Pack', 'Paquete de atuendo {}', 'Pack de tenue {}', 'Paket Busana {}', 'Outfit-Paket „{}“', '{} 의상 패키지', '{}換裝禮包', 'Набор нарядов «{}»', 'Набір вбрання «{}»', '{}着せ替えパック', 'Pacchetto abito {}', 'Pakiet stroju {}', 'Pacote de traje {}', '{} Kıyafet Paketi', 'แพ็กชุด{}']
HINT_T = ['可通过{}换装礼包获取', 'Available in the {} Outfit Pack.', 'Disponible en el paquete de atuendo {}.', 'Disponible dans le pack de tenue {}.', 'Tersedia di Paket Busana {}.', 'Im Outfit-Paket „{}“ erhältlich.', '{} 의상 패키지에서 획득할 수 있습니다.', '可透過{}換裝禮包取得', 'Доступно в наборе нарядов «{}».', 'Доступно в наборі вбрання «{}».', '{}着せ替えパックで入手できます。', 'Disponibile nel pacchetto abito {}.', 'Dostępne w pakiecie stroju {}.', 'Disponível no pacote de traje {}.', '{} Kıyafet Paketi’nde bulunur.', 'รับได้จากแพ็กชุด{}']
PAREN = [('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), ('（', '）'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')'), (' (', ')')]


def item_desc(n):
    return [f'使用后可永久解锁皮肤：{n[0]}。', f'Permanently unlocks the skin: {n[1]}.', f'Desbloquea permanentemente la apariencia: {n[2]}.',
            f'Débloque définitivement l’apparence : {n[3]}.', f'Membuka skin secara permanen: {n[4]}.', f'Schaltet den Skin dauerhaft frei: {n[5]}.',
            f'스킨을 영구적으로 해제합니다: {n[6]}.', f'使用後可永久解鎖皮膚：{n[7]}。', f'Навсегда открывает облик: {n[8]}.',
            f'Назавжди відкриває образ: {n[9]}.', f'スキン「{n[10]}」を永久に解放します。', f'Sblocca permanentemente la skin: {n[11]}.',
            f'Odblokowuje na stałe skórkę: {n[12]}.', f'Desbloqueia permanentemente a aparência: {n[13]}.', f'Şu kostümü kalıcı olarak açar: {n[14]}.',
            f'ปลดล็อกสกินถาวร: {n[15]}']


def row(key, vals, width=28):
    assert len(vals) == 16 and all(v and '\t' not in v and '\n' not in v for v in vals), key
    vals = ['"' + v.replace('"', '""') + '"' if '"' in v else v for v in vals]
    f = [key, 'AI', ''] + vals
    return '\t'.join(f + [''] * (width - len(f)))


def existing(text, key):
    """取现役 key 的 16 语种原文（key 可能在打包行里）。"""
    for l in text.split('\n'):
        f = l.split('\t')
        if key in f[0].split('|'):
            v = f[3:19]
            assert len(v) == 16 and all(v), key
            return v
    raise KeyError(key)


def build(text, sets):
    rows = []
    tips = existing(text, 'TXT_Item_ObtainTips_5303603')
    for S in sets:
        sid, base, item = S['SID'], S['BASE'], S['ITEM']
        ch = CH[sid]
        assert ch[0] == S['CN']
        bn = existing(text, f'TXT_HeroSkin_Name_{base}')
        assert bn[0] == S['BASE_CN'], bn[0]
        name = [bn[i] + PAREN[i][0] + ch[i] + PAREN[i][1] for i in range(16)]
        rows += [
            row(f'TXT_HeroSkin_Name_{sid}|TXT_Item_Name_{item}', name),
            row(f'TXT_HeroSkin_CollectTxt_{sid}', existing(text, f'TXT_HeroSkin_CollectTxt_{base}')),
            row(f'TXT_Item_Desc_{item}', item_desc(name)),
            row(f'TXT_Item_ObtainTips_{item}', tips),
            row(f'TXT_HeroSkinChroma_{sid}', ch),
            row(f'TXT_HeroSkinChroma_{sid}_UnlockHint', [HINT_T[i].format(ch[i]) for i in range(16)]),
            row(f"TXT_Pack_Name_{S['PACK']}|TXT_ActvOnline_ActvName_{S['AO']}", [PACK_T[i].format(ch[i]) for i in range(16)]),
        ]
    return rows
