# -*- coding: utf-8 -*-
"""猜酒杯独立 HUD：新活动组 174「船长的酒窖」（用户 10-20：「猜酒杯单独一个HUD哈，要加一下」）。
成员：猜酒杯 109301（原先无组，在「酒馆活动」里）+ 星际争霸积分榜 106030 + 星际挚礼累充 100662（后两个从「万圣狂欢」149 挪过来）。
BP 另由 cfg_winecup_bp 加进本组。
- 组号 174：dev / df / qa / master 最大到 172；黑五分支 feature/blackfriday-202611 已占 168、173，故跳过。
- 组行克隆 172「万圣巡航」（万圣边框/页签），HUD 图标用猜酒杯自己的活动图标 DK_img_Activity_winecup_icon（同 172 复用大富翁活动图标的做法）。
- 三个活动没有 ActvGroupSchedule 绑定行，直接改 ActvOnline.GroupId（第 39 列）。
- ☠ 已开出的活动实例会把组号存在实例上，改组后要撤回重开才进新组。
usage: python cfg_winecup_group.py <worktree 根>
"""
import io, sys

ROOT = sys.argv[1].rstrip('/\\') + '/gdconfig/tsv/'
GID = '174'
MEMBERS = ['109301', '106030', '100662']


def load(name):
    raw = io.open(ROOT + name, 'rb').read()
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return raw.decode('utf-8').split(nl), nl


def save(name, lines, nl):
    io.open(ROOT + name, 'wb').write(nl.join(lines).encode('utf-8'))


# ActvGroup 174：克隆 172，插在 172 后面
lines, nl = load('ActvOnline__ActvGroup.tsv')
assert not any(l.split('\t')[0] == GID for l in lines), 'group 174 already exists'
i = [k for k, l in enumerate(lines) if l.split('\t')[0] == '172'][0]
c = lines[i].split('\t')
c[0], c[2], c[3] = GID, '船长的酒窖', 'DK_img_Activity_winecup_icon'
lines.insert(i + 1, '\t'.join(c))
save('ActvOnline__ActvGroup.tsv', lines, nl)

# ActvOnline.GroupId（第 39 列，下标 38）
lines, nl = load('ActvOnline__ActvOnline.tsv')
hit = 0
for k, l in enumerate(lines):
    c = l.split('\t')
    if c[0] in MEMBERS:
        c[38] = GID
        lines[k] = '\t'.join(c)
        hit += 1
assert hit == len(MEMBERS), hit
save('ActvOnline__ActvOnline.tsv', lines, nl)

# 入口名 16 语：取猜酒杯活动名现成译文
lines, nl = load('i18n/Text__Text.tsv')
key = 'TXT_ActvGroup_MainEntranceName_' + GID
assert not any(l.split('\t')[0] == key for l in lines), key
src = [l for l in lines if l.split('\t')[0] == 'TXT_ActvOnline_ActvName_109301'][0].split('\t')
ref = [k for k, l in enumerate(lines) if l.split('\t')[0] == 'TXT_ActvGroup_MainEntranceName_172'][0]
c = lines[ref].split('\t')
c[0] = key  # 第 2、3 列照 172 原样
c[3:19] = src[3:19]
lines.insert(ref + 1, '\t'.join(c))
save('i18n/Text__Text.tsv', lines, nl)
print('ok')
