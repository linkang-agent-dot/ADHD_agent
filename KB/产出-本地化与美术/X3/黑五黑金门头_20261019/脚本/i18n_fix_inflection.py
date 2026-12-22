"""edit_i18n_bf_door.py 的补丁：主格替换漏掉的变格形式 + 英文冠词。用法: python i18n_fix_inflection.py <worktree根>
（俄/乌/波的规则正文里邀请函是工具格；英文 an → a）"""
import io, os, sys
F = os.path.join(sys.argv[1], 'gdconfig', 'tsv', 'i18n', 'Text__Text.tsv')
FIX = [('Приглашением на Хэллоуин', 'Приглашением на Чёрную пятницу'),
       ('Запрошенням на Гелловін', 'Запрошенням на Чорну пʼятницю'),
       ('Zaproszeniem Halloweenowym', 'Zaproszeniem na Black Friday'),
       ('an <color=#5C9729>Black Friday Invitation', 'a <color=#5C9729>Black Friday Invitation'),
       ('an [Black Friday Invitation]', 'a [Black Friday Invitation]')]
KEYS = ('TXT_RuleTips_Content_16086', 'TXT_ActvVisitPack_DailyRewardDesc_5610')
raw = io.open(F, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in raw else '\n'; L = raw.split(nl); n = 0
for i, l in enumerate(L):
    if l.split('\t')[0] in KEYS:
        for a, b in FIX:
            if a in l: l = l.replace(a, b); n += 1
        L[i] = l
io.open(F, 'w', encoding='utf-8', newline='').write(nl.join(L)); print('fixed', n)
