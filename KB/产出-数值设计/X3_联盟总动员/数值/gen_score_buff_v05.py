# -*- coding: utf-8 -*-
"""公会远航赛 积分 BUFF v05（2026-10-22 用户：「BUFF 可以做强点，船长得分可以加一个增益」→ 定 5%/10%/15%/20%、船长额外 +10%、船长加成也算公会分）
用法：python gen_score_buff_v05.py <x3仓 gdconfig/tsv 目录>   （幂等：列已存在就只改值）

- ActvGuildRegattaShip 末尾加列 ScoreBonus（全会任务积分加成，万分比）：0 / 500 / 1000 / 1500 / 2000（0~4 阶）
  原先船阶段只给「全会个人刷新 +1~+4」，用户嫌弱
- ActvGuildRegatta 在 UpgradePackID 之后（备注之前）加列 CaptainScoreBonus（船长本人任务积分加成，万分比）= 1000
  ☠ 新列只能加在导出列末尾：proto 字段号按导出列顺序排，插中间会把后面的字段号全挪一位，新旧包互读串值
生效（服务端联盟侧 FinalScore）：基础分 ×(1 + 活跃度加成[仅 A 类] + 船阶段加成 + 船长加成)，三项相加不连乘；个人分 = 公会分同一笔
被否：船长加成只记个人不记公会（用户 10-22「算的」）；1~4 阶 3/5/8/12%（用户嫌弱）
"""
import io
import os
import sys

TAB, LF = chr(9), chr(10)
SHIP = {0: 0, 1: 500, 2: 1000, 3: 1500, 4: 2000}
CAPTAIN = 0   # 10-22 晚用户：「船长权益额外 +10% 可以不要了，就是个公会的 BUFF 就行」⇒ 列保留、值 0（代码按配置走，0 = 不加）


def edit(path, col_en, header, after_col, value_of):
    """header = 6 行表头（flag/type/ref/注释/中文名/英文名）；after_col = 插在哪个英文列名之后；value_of(cells) → 数据行的值"""
    raw = io.open(path, encoding='utf-8', newline='').read()
    lines = raw.split(LF)
    en = lines[5].split(TAB)
    if col_en in en:
        idx = en.index(col_en)
        new = False
    else:
        idx = en.index(after_col) + 1
        new = True
    out = []
    for i, l in enumerate(lines):
        if l == '':
            out.append(l)
            continue
        c = l.split(TAB)
        v = header[i] if i < 6 else str(value_of(c))
        if new:
            c.insert(idx, v)
        else:
            c[idx] = v
        out.append(TAB.join(c))
    io.open(path, 'w', encoding='utf-8', newline='').write(LF.join(out))
    print(os.path.basename(path), col_en, 'col', idx, 'new' if new else 'update')


# i18n（16 语：cn en sp fr id de kr zh ru ua jp it pl po tr th）
# ShipBuffScore：新 key（老 key TXT_GuildRegatta_ShipBuff 只有 {0}，改成两个占位会让还没更新的客户端 Format 报错）
I18N = {
    'TXT_GuildRegatta_ShipBuffScore': [
        '全会任务积分 +{1}% · 每人刷新 +{0}', 'All members: task pts +{1}% · refresh +{0}', 'Todos: pts de tarea +{1}% · renovar +{0}',
        'Tous : pts de tâche +{1}% · renouv. +{0}', 'Semua: poin tugas +{1}% · segarkan +{0}', 'Alle: Aufgabenpunkte +{1}% · Erneuern +{0}',
        '전원 임무 점수 +{1}% · 새로고침 +{0}', '全會任務積分 +{1}% · 每人刷新 +{0}', 'Всем: очки заданий +{1}% · обновл. +{0}',
        'Усім: очки завдань +{1}% · оновл. +{0}', '全員の任務ポイント +{1}% · 更新 +{0}', 'Tutti: punti missione +{1}% · rinnovo +{0}',
        'Wszyscy: pkt zadań +{1}% · odśw. +{0}', 'Todos: pts de tarefa +{1}% · renovar +{0}', 'Herkes: görev puanı +%{1} · yenileme +{0}',
        'ทุกคน: แต้มภารกิจ +{1}% · รีเฟรช +{0}'],
    'TXT_GuildRegatta_ClaimBuff': [
        '加成 +{0}%', 'Bonus +{0}%', 'Bono +{0}%', 'Bonus +{0}%', 'Bonus +{0}%', 'Bonus +{0}%', '보너스 +{0}%', '加成 +{0}%',
        'Бонус +{0}%', 'Бонус +{0}%', 'ボーナス +{0}%', 'Bonus +{0}%', 'Bonus +{0}%', 'Bônus +{0}%', 'Bonus +%{0}', 'โบนัส +{0}%'],
    # Perk1 还原成原文（10-22 晚撤船长 +10% 后，「积分+10%」不再成立）
    'TXT_GuildRegatta_Perk1': [
        '船只升级', 'Ship Upgrade', 'Barco mejorado', 'Navire amélioré', 'Upgrade Kapal', 'Schiffs-Upgrade', '선박 업그레이드', '船隻升級',
        'Улучшение корабля', 'Покращення корабля', '船のアップグレード', 'Nave potenziata', 'Ulepszenie statku', 'Navio melhorado',
        'Gemi Yükseltme', 'อัปเกรดเรือ'],
}


def edit_i18n(tsv):
    p = os.path.join(tsv, 'i18n', 'Text__Text.tsv')
    raw = io.open(p, encoding='utf-8', newline='').read()
    nl = chr(13) + LF if chr(13) + LF in raw else LF
    lines = raw.split(nl)
    keys = [l.split(TAB, 1)[0] for l in lines]
    anchor = keys.index('TXT_GuildRegatta_Perk4')
    tmpl = lines[anchor].split(TAB)
    for k, vals in I18N.items():
        assert len(vals) == 16, k
        if k in keys:
            i = keys.index(k)
            c = lines[i].split(TAB)
        else:
            c = list(tmpl)
            c[0] = k
            anchor += 1
            lines.insert(anchor, '')
            keys.insert(anchor, k)
            i = anchor
        c[1] = 'AI'
        c[3:19] = vals
        lines[i] = TAB.join(c)
        print('i18n', k)
    io.open(p, 'w', encoding='utf-8', newline='').write(nl.join(lines))


def main():
    tsv = sys.argv[1]
    edit_i18n(tsv)
    edit(os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegattaShip.tsv'), 'ScoreBonus',
         ['cs', 'int', '', '万分比：全会成员领任务积分时加成（与活跃度、船长加成相加）', '全会任务积分加成', 'ScoreBonus'],
         'RefreshBonus', lambda c: SHIP[int(c[2])])
    edit(os.path.join(tsv, 'ActvGuildRegatta__ActvGuildRegatta.tsv'), 'CaptainScoreBonus',
         ['cs', 'int', '', '万分比：本期船长本人领任务积分时加成（公会分同记）', '船长积分加成', 'CaptainScoreBonus'],
         'UpgradePackID', lambda c: CAPTAIN)


if __name__ == '__main__':
    main()
