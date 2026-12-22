# -*- coding: utf-8 -*-
"""累充橱窗「主城套装部件」两态轮播的说明文案（UIActvCumRecharge.CitySuit.cs 用），16 语，列序 cn en sp fr id de kr zh ru ua jp it pl po tr th。
{0}：SuitPart = 部件名（能量环流）；SuitPartTip = 套装名（星际穿越）；SuitFull = 套装名；SuitFullTip = 部件数（5）。
usage: python cfg_suit_carousel_text.py <worktree 根>
"""
import io, sys

T = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/i18n/Text__Text.tsv'
TR = {
 'TXT_ActvCumRecharge_SuitPart': ['{0}·效果预览', '{0} · Effect Preview', '{0} · Vista previa del efecto', '{0} · Aperçu de l’effet', '{0} · Pratinjau Efek', '{0} · Effektvorschau', '{0}·효과 미리보기', '{0}·效果預覽', '{0} · Предпросмотр эффекта', '{0} · Попередній перегляд ефекту', '{0}・エフェクトプレビュー', '{0} · Anteprima effetto', '{0} · Podgląd efektu', '{0} · Pré-visualização do efeito', '{0} · Efekt Önizleme', '{0} · ตัวอย่างเอฟเฟกต์'],
 'TXT_ActvCumRecharge_SuitPartTip': ['「{0}」主城套装部件，装配后在主城上显示此效果', 'A part of the "{0}" city set. Equip it to show this effect on your city.', 'Pieza del conjunto de ciudad «{0}». Equípala para mostrar este efecto en tu ciudad.', 'Pièce de l’ensemble de cité « {0} ». Équipez-la pour afficher cet effet sur votre cité.', 'Bagian dari set kota "{0}". Pasang untuk menampilkan efek ini di kotamu.', 'Teil des Stadtsets „{0}“. Ausrüsten, um diesen Effekt an deiner Stadt zu zeigen.', '「{0}」 주성 세트 부품. 장착하면 주성에 이 효과가 표시됩니다.', '「{0}」主城套裝部件，裝配後在主城上顯示此效果', 'Часть комплекта города «{0}». Установите, чтобы этот эффект отображался на городе.', 'Частина комплекту міста «{0}». Встановіть, щоб цей ефект відображався на місті.', '「{0}」主城セットのパーツ。装備すると主城にこのエフェクトが表示されます', 'Parte del set città «{0}». Equipaggiala per mostrare questo effetto sulla tua città.', 'Część zestawu miasta „{0}”. Załóż, aby wyświetlić ten efekt na mieście.', 'Peça do conjunto de cidade «{0}». Equipa-a para mostrar este efeito na tua cidade.', '"{0}" şehir setinin parçası. Tak, bu efekt şehrinde görünsün.', 'ชิ้นส่วนชุดเมือง "{0}" ติดตั้งแล้วเมืองของคุณจะแสดงเอฟเฟกต์นี้'],
 'TXT_ActvCumRecharge_SuitFull': ['{0}·完整形态', '{0} · Complete Form', '{0} · Forma completa', '{0} · Forme complète', '{0} · Wujud Lengkap', '{0} · Vollständige Form', '{0}·완전체', '{0}·完整形態', '{0} · Полная форма', '{0} · Повна форма', '{0}・完全形態', '{0} · Forma completa', '{0} · Pełna forma', '{0} · Forma completa', '{0} · Tam Form', '{0} · ร่างสมบูรณ์'],
 'TXT_ActvCumRecharge_SuitFullTip': ['集齐套装全部{0}件部件，激活完整形态与套装属性', 'Collect all {0} parts of the set to unlock its complete form and set bonus.', 'Reúne las {0} piezas del conjunto para activar su forma completa y su bonificación.', 'Réunissez les {0} pièces de l’ensemble pour activer sa forme complète et son bonus.', 'Kumpulkan seluruh {0} bagian set untuk mengaktifkan wujud lengkap dan bonus set.', 'Sammle alle {0} Teile des Sets, um die vollständige Form und den Setbonus freizuschalten.', '세트 부품 {0}개를 모두 모으면 완전체와 세트 속성이 활성화됩니다', '集齊套裝全部{0}件部件，啟用完整形態與套裝屬性', 'Соберите все {0} частей комплекта, чтобы открыть полную форму и бонус комплекта.', 'Зберіть усі {0} частин комплекту, щоб відкрити повну форму й бонус комплекту.', 'セットのパーツ{0}点をすべて集めると、完全形態とセット効果が解放されます', 'Raccogli tutte le {0} parti del set per attivare la forma completa e il bonus del set.', 'Zbierz wszystkie {0} części zestawu, aby odblokować pełną formę i premię zestawu.', 'Reúne as {0} peças do conjunto para ativar a forma completa e o bónus do conjunto.', 'Setin {0} parçasının hepsini topla; tam formu ve set bonusunu aç.', 'สะสมชิ้นส่วนครบทั้ง {0} ชิ้นเพื่อปลดล็อกร่างสมบูรณ์และโบนัสชุด'],
}
raw = io.open(T, 'rb').read()
nl = '\r\n' if b'\r\n' in raw else '\n'
lines = raw.decode('utf-8').split(nl)
allkeys = set(k for l in lines for k in l.split('\t')[0].split('|'))
anchor = [i for i, l in enumerate(lines) if l.split('\t')[0] == 'TXT_ActvWineCup_RevealClaim'][0]
width = len(lines[anchor].split('\t'))
rows = []
for k, tr in TR.items():
    assert k not in allkeys, k
    assert len(tr) == 16, k
    c = [k, '', k] + tr
    rows.append('\t'.join(c + [''] * (width - len(c))))
lines[anchor + 1:anchor + 1] = rows
io.open(T, 'wb').write(nl.join(lines).encode('utf-8'))
print('ok', len(rows))
