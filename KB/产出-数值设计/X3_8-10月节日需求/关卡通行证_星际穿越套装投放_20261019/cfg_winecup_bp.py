# -*- coding: utf-8 -*-
"""猜酒杯通行证 BP（10-20 用户：「可以看挖孔的BP」；默认 1 张券=100 分、保留挖孔 8 个通用任务）：克隆挖孔「海底探秘通行证」102270 / BP 2263 / 档位组 9203（20 级×1500 分，三轨）。
usage: python cfg_winecup_bp_draft.py <worktree 根> [GroupId]
待拍板常量见下方 ★。ID 已在 dev / dev_festival / qa 三支核过空闲（10-20）。
⚠ i18n（AO 名/描述、Pack 名、任务描述）没写，跑完要补；DK 图标暂沿用挖孔，换猜酒杯图另做。
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
GROUP_ID = sys.argv[2] if len(sys.argv) > 2 else '174'   # 猜酒杯独立 HUD 组（cfg_winecup_group.py）

PTS_PER_TICKET = 100          # ★ 方案 B：1 张券 = 100 分，满级 30000 分 = 300 张（挖孔同比例是 175，见报告）
SRC_AO, NEW_AO = '102270', '109302'
SRC_BP, NEW_BP = '2263', '2274'
SRC_GRP, NEW_GRP = '9203', '9302'          # 档位行 id = 组×100+等级（BP-01 机检）
SRC_TASK, NEW_TASK = '2217', '2353'
SRC_PACK = ['208561', '208562']; NEW_PACK = ['920116', '920117']
SRC_RW = 63500                              # 免费 63500-519 / 高级 63520-539 / 至尊 63540-559
NEW_RW = 93020                              # 免费 93020-039 / 高级 93040-059 / 至尊 93060-079
ROW_ID = 16166060                           # Reward 行起号（16166037-051 预留给锚点礼包）
TICKET, MAGNIFIER, SHOVEL = '9201001', '9201002', '8501001'


def load(name):
    raw = io.open(ROOT + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(ROOT + name, 'wb').write(nl.join(lines).encode('utf-8'))


def clone_rows(name, pick, mutate):
    lines, nl = load(name)
    idx = [i for i, l in enumerate(lines) if pick(l.split('\t'))]
    assert idx, name
    new = [mutate(lines[i].split('\t')) for i in idx]
    new = ['\t'.join(c) for c in new if c]
    lines[idx[-1] + 1:idx[-1] + 1] = new
    save(name, lines, nl)
    return len(new)


def ao(c):
    c[0], c[1], c[2] = NEW_AO, '26万圣-猜酒杯通行证(绑定109301;克隆挖孔102270)', '酒窖通行证'
    c[3] = '在船长的酒窖倒酒积攒积分，解锁通行证豪华奖励！'
    c[4] = NEW_BP
    c[33] = TICKET                      # TopResource：挖孔铲 → 朗姆酒券
    c[38] = GROUP_ID
    return c


def bp(c):
    c[0], c[1] = NEW_BP, '26万圣-猜酒杯通行证(绑定109301)'
    c[3] = c[3].replace(SRC_TASK, NEW_TASK)   # 只把挖孔耗铲任务换成耗券任务，海兽/采集/情报 8 个通用任务保留
    c[4], c[5] = '|'.join(NEW_PACK), NEW_GRP
    return c


def task(c):
    c[0], c[1], c[2], c[4], c[5] = NEW_TASK, '每消耗1张朗姆酒券', str(PTS_PER_TICKET), '440', TICKET
    return c


def tier(c):
    lv = int(c[2])
    c[0], c[1] = '%s%02d' % (NEW_GRP, lv), NEW_GRP
    c[4], c[5], c[6] = str(NEW_RW + lv - 1), str(NEW_RW + 20 + lv - 1), str(NEW_RW + 40 + lv - 1)
    c[8] = '猜酒杯通行证 Lv%d（克隆挖孔组9203）' % lv
    return c


# 铲 → 券/放大镜（1 张券 ≈ 11.7 铲）：免费 21 铲→2 券；高级 42 铲→4 券+3 放大镜；至尊 440 铲→40 券
def swap_item(track, lv, c):
    if c[3] != SHOVEL:
        return c
    if track == 0:
        c[3], c[4], c[5] = (TICKET, '朗姆酒券', '1') if lv in (10, 19) else ('11002', '5分钟通用加速', '3')
    elif track == 1:
        c[3], c[4], c[5] = (TICKET, '朗姆酒券', '1') if lv in (1, 7, 13, 19) else (MAGNIFIER, '放大镜', '1')
    else:
        c[3], c[4], c[5] = TICKET, '朗姆酒券', '2'
    return c


row = [ROW_ID]


def reward(c):
    g = int(c[1]); off = g - SRC_RW; track, lv = off // 20, off % 20 + 1
    c[0], c[1] = str(row[0]), str(NEW_RW + off)
    row[0] += 1
    return swap_item(track, lv, c)


def pack(i):
    def f(c):
        c[0] = NEW_PACK[i]
        c[2] = '26万圣-猜酒杯通行证%s轨解锁' % ('高级' if i == 0 else '至尊')
        c[35] = '酒窖%s通行证' % ('高级' if i == 0 else '至尊')
        return c
    return f


clone_rows('ActvOnline__ActvOnline.tsv', lambda c: c[0] == SRC_AO, ao)
clone_rows('ActvBattlePassScore__BattlePassScore.tsv', lambda c: c[0] == SRC_BP, bp)
clone_rows('ActvScore__ActvScoreTask.tsv', lambda c: c[0] == SRC_TASK, task)
clone_rows('ActvBattlePassScore__BattlePassScoreReward.tsv', lambda c: len(c) > 2 and c[1] == SRC_GRP, tier)
# Reward：新行整体插在 16166036（星际穿越套装最后一行）之后，保证行号升序、组内连续
lines, nl = load('Reward__Reward.tsv')
src = [l.split('	') for l in lines if len(l.split('	')) > 2 and l.split('	')[1].isdigit() and SRC_RW <= int(l.split('	')[1]) < SRC_RW + 60]
assert len(src) == 66, len(src)
new = ['	'.join(reward(c)) for c in src]
at = [i for i, l in enumerate(lines) if l.split('	')[0] == '16166036'][0]
ids = set(l.split('	')[0] for l in lines)
assert not ids & set(str(ROW_ID + k) for k in range(len(new))), 'Reward 行号已被占'
lines[at + 1:at + 1] = new
save('Reward__Reward.tsv', lines, nl)
n = len(new)
for i, p in enumerate(SRC_PACK):
    clone_rows('Pack__Pack.tsv', lambda c, p=p: c[0] == p, pack(i))

# 文案 16 语（cn en sp fr id de kr zh ru ua jp it pl po tr th），格式照挖孔对应行
TR = {
    'TXT_ActvOnline_ActvName_' + NEW_AO: ['酒窖通行证', 'Cellar Pass', 'Pase de la Bodega', 'Pass de la Cave', 'Tiket Gudang Anggur', 'Weinkeller-Pass', '술 창고 패스', '酒窖通行證', 'Пропуск погреба', 'Перепустка льоху', '酒蔵パス', 'Pass della Cantina', 'Przepustka Piwnicy', 'Passe da Adega', 'Mahzen Kartı', 'บัตรผ่านห้องเก็บเหล้า'],
    'TXT_ActvOnline_ActvDesc_' + NEW_AO: ['在船长的酒窖倒酒积攒积分，解锁通行证豪华奖励！', "Pour drinks in The Captain's Cellar to earn points and unlock luxurious Pass rewards!", '¡Sirve en La bodega de la capitana para ganar puntos y desbloquear lujosas recompensas del Pase!', 'Servez dans La cave de la capitaine pour gagner des points et débloquer de luxueuses récompenses du Pass !', 'Tuang minuman di Gudang Anggur Kapten untuk mengumpulkan poin dan membuka hadiah Tiket mewah!', 'Schenke im Weinkeller der Kapitänin ein, sammle Punkte und schalte luxuriöse Pass-Belohnungen frei!', '선장의 술 창고에서 술을 따라 포인트를 모으고 화려한 패스 보상을 해제하세요!', '在船長的酒窖倒酒積攢積分，解鎖通行證豪華獎勵！', 'Разливайте напитки в Погребе капитана, копите очки и открывайте роскошные награды пропуска!', 'Розливайте напої в Льоху капітана, накопичуйте очки й відкривайте розкішні нагороди перепустки!', '船長の酒蔵でお酒を注いでポイントを貯め、豪華なパス報酬を解放しよう！', 'Versa da bere nella Cantina della capitana per ottenere punti e sbloccare lussuose ricompense del Pass!', 'Nalewaj w Piwnicy pani kapitan, zbieraj punkty i odblokuj luksusowe nagrody przepustki!', 'Serve bebidas na Adega da capitã para ganhar pontos e desbloquear recompensas luxuosas do Passe!', 'Kaptanın Mahzeni’nde içki doldurarak puan topla ve lüks kart ödüllerinin kilidini aç!', 'รินเหล้าในห้องเก็บเหล้าของกัปตันเพื่อสะสมแต้มและปลดล็อกรางวัลบัตรผ่านสุดหรู!'],
    'TXT_Pack_Name_' + NEW_PACK[0]: ['酒窖高级通行证', 'Cellar Advanced Pass', 'Pase Avanzado de la Bodega', 'Pass Avancé de la Cave', 'Tiket Lanjutan Gudang Anggur', 'Weinkeller-Premium-Pass', '술 창고 고급 패스', '酒窖高級通行證', 'Продвинутый пропуск погреба', 'Розширена перепустка льоху', '酒蔵上級パス', 'Pass Avanzato della Cantina', 'Zaawansowana Przepustka Piwnicy', 'Passe Avançado da Adega', 'Gelişmiş Mahzen Kartı', 'บัตรผ่านห้องเก็บเหล้าขั้นสูง'],
    'TXT_Pack_Name_' + NEW_PACK[1]: ['酒窖至尊通行证', 'Cellar Supreme Pass', 'Pase Supremo de la Bodega', 'Pass Suprême de la Cave', 'Tiket Tertinggi Gudang Anggur', 'Weinkeller-Supreme-Pass', '술 창고 최상급 패스', '酒窖至尊通行證', 'Верховный пропуск погреба', 'Верховна перепустка льоху', '酒蔵至尊パス', 'Pass Supremo della Cantina', 'Najwyższa Przepustka Piwnicy', 'Passe Supremo da Adega', 'Yüce Mahzen Kartı', 'บัตรผ่านห้องเก็บเหล้าสูงสุด'],
    'TXT_ActvScoreTask_TaskDesc_' + NEW_TASK: ['每消耗1张朗姆酒券', 'Per 1 Rum Voucher spent', 'Por cada Vale de Ron gastado', 'Par Bon de Rhum dépensé', 'Setiap 1 Kupon Rum dipakai', 'Pro eingesetztem Rum-Gutschein', '럼 교환권 1장 소모당', '每消耗1張朗姆酒券', 'За каждый потраченный Ромовый ваучер', 'За кожен витрачений Ромовий ваучер', 'ラム酒券1枚使用ごと', 'Per ogni Buono Rum speso', 'Za każdy wydany Kupon Rumowy', 'Por cada Vale de Rum gasto', 'Harcanan her 1 Rom Kuponu için', 'ทุก 1 คูปองเหล้ารัมที่ใช้'],
}
SRC_KEY = {'TXT_ActvOnline_ActvName_' + NEW_AO: 'TXT_ActvOnline_ActvDesc_102270', 'TXT_ActvOnline_ActvDesc_' + NEW_AO: 'TXT_ActvOnline_ActvDesc_102270',
           'TXT_Pack_Name_' + NEW_PACK[0]: 'TXT_Pack_Name_208561', 'TXT_Pack_Name_' + NEW_PACK[1]: 'TXT_Pack_Name_208562',
           'TXT_ActvScoreTask_TaskDesc_' + NEW_TASK: 'TXT_ActvScoreTask_TaskDesc_2217'}
lines, nl = load('i18n/Text__Text.tsv')
have = set(l.split('	')[0] for l in lines)
for key, tr in TR.items():
    assert key not in have, key
    assert len(tr) == 16, key
    at = [i for i, l in enumerate(lines) if l.split('	')[0] == SRC_KEY[key]][0]
    c = lines[at].split('	')
    c[0], c[2] = key, ''
    c[3:19] = tr
    lines.insert(at + 1, '	'.join(c))
save('i18n/Text__Text.tsv', lines, nl)
print('ok reward rows', n, 'last id', row[0] - 1)
