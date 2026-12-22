# -*- coding: utf-8 -*-
"""累充进度行「立刻获得」改写文案（套装部件档；用户 10-20：中间轮播整套，玩家容易以为能拿整套 ⇒ 写明获得的是哪个部件/特效）。
{0} = 部件名（能量环流 / 启航之翼 / 巡航炮）。语气对齐 Text_Actv_CumRecharge_GetNow（立刻获得 / Get Now）。
usage: python cfg_suit_get_text.py <worktree 根>
"""
import io, sys

T = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/i18n/Text__Text.tsv'
TR = {  # cn en sp fr id de kr zh ru ua jp it pl po tr th
 'TXT_ActvCumRecharge_SuitGetEffect': ['立刻获得「{0}」特效', 'Get {0} Effect Now', 'Obtén ya el efecto {0}', "Obtenir l'effet {0}", 'Dapatkan efek {0}', '{0}-Effekt erhalten', '{0} 효과 즉시 획득', '立即獲得「{0}」特效', 'Получить эффект «{0}»', 'Отримати ефект «{0}»', '「{0}」エフェクトを今すぐ獲得', "Ottieni l'effetto {0}", 'Zdobądź efekt {0}', 'Obter efeito {0}', '{0} efektini şimdi al', 'รับเอฟเฟกต์ {0} เลย'],
 'TXT_ActvCumRecharge_SuitGetPart': ['立刻获得「{0}」', 'Get {0} Now', 'Obtén ya {0}', 'Obtenir {0}', 'Dapatkan {0}', '{0} erhalten', '{0} 즉시 획득', '立即獲得「{0}」', 'Получить «{0}»', 'Отримати «{0}»', '「{0}」を今すぐ獲得', 'Ottieni {0}', 'Zdobądź {0}', 'Obter {0}', '{0} şimdi al', 'รับ {0} เลย'],
}
raw = io.open(T, 'rb').read()
nl = '\r\n' if b'\r\n' in raw else '\n'
lines = raw.decode('utf-8').split(nl)
allkeys = set(k for l in lines for k in l.split('\t')[0].split('|'))
anchor = [i for i, l in enumerate(lines) if l.split('\t')[0] == 'TXT_ActvWineCup_RevealClaim']
anchor = anchor[0] if anchor else len(lines) - 2
width = len(lines[anchor].split('\t'))
rows = []
for k, tr in TR.items():
    if k in allkeys:
        continue
    assert len(tr) == 16, k
    c = [k, '', k] + tr
    rows.append('\t'.join(c + [''] * (width - len(c))))
lines[anchor + 1:anchor + 1] = rows
io.open(T, 'wb').write(nl.join(lines).encode('utf-8'))
print('ok', len(rows))
