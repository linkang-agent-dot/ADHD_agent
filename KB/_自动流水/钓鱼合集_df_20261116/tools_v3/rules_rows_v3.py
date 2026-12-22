"""v3: replace/add TXT_FishingRules_* rule-page rows in Text__Text.tsv.
usage: rules_rows_v3.py <Text__Text.tsv> [langs.json]
langs.json (optional): {key: {lang: text}} for the 16 language columns; without it cn is copied into zh.
"""
import io, sys, json
BS_N = chr(92) + 'n'
G = '<color=#18962D>'; Y = '<color=#FFF500>'; E = '</color>'
def y(t): return Y + t + E
def g(t): return G + t + E
CN = {
'TXT_FishingRules_Page1': BS_N.join([
 g('【怎么钓】'),
 '1.点击“开始钓鱼”抛竿，每钓到1条鱼消耗' + y('1个鱼饵') + '。',
 '2.指针进入' + y('绿色区域') + '时点击摇柄，收线进度增加；点偏了进度减少。',
 '3.进度填满即钓到鱼；进度降到底，鱼会脱钩。',
 '4.装备高级鱼竿后，可选择' + y('{7}') + '一次钓多条；最高级鱼竿可' + y('跳过动画') + '，奖励不变。',
 '',
 g('【鱼币与积分】'),
 '1.每钓到1条鱼获得鱼币，数量由鱼的品质决定：普通' + y('{0}鱼币') + '、稀有' + y('{1}鱼币') + '、史诗' + y('{2}鱼币') + '、传说' + y('{3}鱼币') + '。',
 '2.升级鱼竿后，钓鱼所得鱼币提升至' + y('{4}倍') + '、' + y('{5}倍') + '、' + y('{6}倍') + '。',
 '3.获得多少鱼币，就增加多少' + y('排行积分') + '。',
 '4.鱼币可以兑换道具，兑换' + y('不会扣除排行积分') + '。',
 '',
 g('【排行】'),
 '1.每日榜：当日积分达到' + y('{8}') + '即可上榜，每日' + y('0点（服务器时间）') + '重新开始。',
 '2.总榜：本期累计积分达到' + y('{9}') + '即可上榜。',
 '3.榜单结束后，按名次发放奖励。']),
'TXT_FishingRules_Page2': BS_N.join([
 g('【规则】'),
 '1.每钓到1条鱼获得' + y('1点钓鱼经验') + '，累计经验达到要求即升级。',
 '2.每升1级都会解锁' + y('新鱼种') + '，可钓的鱼越来越多。',
 '3.等级越高，额外收集目标的' + y('奖励越高') + '。']),
'TXT_FishingRules_Page3': BS_N.join([
 g('【规则】'),
 '1.每轮随机出' + y('3种目标鱼') + '。每种第一次钓到，额外获得一笔鱼币（' + y('命中奖励') + '）。3种都钓到后，再获得一笔' + y('集齐奖励') + '，并自动开始下一轮。',
 '2.这些奖励在普通鱼币之外另算，' + y('不享受鱼竿加成') + '。',
 '3.每轮随机为' + y('基础轮') + '、' + y('进阶轮') + '或' + y('高阶轮') + '：轮次越高，目标鱼越稀有，奖励也越多。',
 '4.奖励随钓鱼等级提高。']),
'TXT_FishingRules_Section': g('【{0}】'),
'TXT_FishingRules_Row': '{0}：命中 ' + y('+{1}鱼币') + '｜集齐 ' + y('+{2}鱼币'),
'TXT_FishingRules_LevelTable': '升级经验与新鱼',
'TXT_FishingRules_LevelRow': '{0}：经验' + y('{1}') + '｜{2}',
'TXT_FishingRules_FishCount': '{0}×{1}',
'TXT_FishingRules_Sep': '、',
}
LANG_COL = {'cn': 3, 'en': 4, 'sp': 5, 'fr': 6, 'id': 7, 'de': 8, 'kr': 9, 'zh': 10, 'ru': 11, 'ua': 12,
            'jp': 13, 'it': 14, 'pl': 15, 'po': 16, 'tr': 17, 'th': 18}
p = sys.argv[1]
langs = json.load(io.open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else {}
raw = io.open(p, encoding='utf-8', newline='').read(); L = raw.split('\n')
idx = {l.split('\t', 1)[0]: i for i, l in enumerate(L)}
anchor = max(i for i, l in enumerate(L) if l.startswith('TXT_FishingRules_'))
replaced = added = 0; new = []
for k, cn in CN.items():
    f = [''] * 28; f[0] = k; f[1] = 'AI'; f[3] = cn
    tr = langs.get(k, {})
    for lang, col in LANG_COL.items():
        if lang == 'cn': continue
        f[col] = tr.get(lang, cn if lang == 'zh' else '')
    for lang, v in tr.items():
        assert lang in LANG_COL, lang
        assert '\t' not in v and '\n' not in v, (k, lang)
    line = '\t'.join(f)
    if k in idx: L[idx[k]] = line; replaced += 1
    else: new.append(line); added += 1
L = L[:anchor + 1] + new + L[anchor + 1:]
io.open(p, 'w', encoding='utf-8', newline='').write('\n'.join(L))
print('replaced', replaced, 'added', added)
