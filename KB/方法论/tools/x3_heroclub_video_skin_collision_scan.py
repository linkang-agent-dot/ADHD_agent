"""X3 俱乐部视频/遮罩 皮肤ID撞号扫描（只读）。

背景：俱乐部按 RoleF{英雄}_{皮肤ID}_{动作}_sbs.mp4 / _mask.png 拼路径，找不到才回退 _0_。
有人提前用某 ID 入库资源、后来该 ID 配给别的皮 → 播错皮且不报错（11-27 赛米拉 101703 播白婚纱，MR !6299）。
做法：HeroSkin 全历史（df 的 gdconfig/ + 并入前 4528e1fc48e 的 tsv/）逐 ID 记名字变化，
对比每个「英雄_皮肤」资源首次入库时该 ID 的名字 vs 现在的名字。
用法：python x3_heroclub_video_skin_collision_scan.py [ref=origin/dev_festival]
输出：可疑清单（改名 / 视频早于配置行 / 不在 HeroSkin / 英雄不符），需人工判读（觉醒皮前缀改名=同款）。
"""
import collections, re, subprocess, sys

REPO = r'C:\x3-project'
REF = sys.argv[1] if len(sys.argv) > 1 else 'origin/dev_festival'
DIRS = ['client/Assets/Res/Video/HeroClubVideo', 'client/Assets/Res/UI/Spirits/Club/images/mask']


def sh(*a):
    return subprocess.run(a, capture_output=True, cwd=REPO).stdout.decode('utf-8', 'replace')


# 1) 每个 RoleF{英雄}_{皮肤} 的「最近一次」入库（git log 新→旧，取第一次出现）。
#    11-30 改：原先取最早入库，改名让位后重新入库的（如 101703）会被误报；删了重加以最新那次为准。
first, cur = {}, None
for line in sh('git', 'log', '--diff-filter=A', '--format=@%ad %h %s', '--date=short', '--name-only', REF, '--', *DIRS).split('\n'):
    if line.startswith('@'):
        cur = line[1:]
    elif line.strip():
        m = re.search(r'RoleF\d+_\d+', line)
        if m and m.group(0) not in first:
            first[m.group(0)] = cur
alive = set(re.findall(r'RoleF\d+_\d+', sh('git', 'ls-tree', '-r', '--name-only', REF, '--', *DIRS)))

# 2) HeroSkin 全历史
P = 'gdconfig/tsv/Hero__HeroSkin.tsv'
commits = [l.split('|') + [P] for l in sh('git', 'log', '--format=%h|%ad', '--date=iso-strict', REF, '--', P).split('\n') if l]
commits += [l.split('|') + ['tsv/Hero__HeroSkin.tsv'] for l in sh('git', 'log', '--format=%h|%ad', '--date=iso-strict', '4528e1fc48e', '--', 'tsv/Hero__HeroSkin.tsv').split('\n') if l]
commits.sort(key=lambda x: x[1])
hist = collections.defaultdict(list)
for h, d, pp in commits:
    for row in sh('git', 'show', f'{h}:{pp}').split('\n')[3:]:
        c = row.split('\t')
        if len(c) > 4 and c[0].isdigit():
            L = hist[c[0]]
            if not L or L[-1][1] != c[2] or L[-1][2] != c[3]:
                L.append((d[:10], c[2], c[3], h))

# 3) 对比
for k in sorted(alive):
    hero, skin = k[5:].split('_')
    if skin == '0' or k not in first:
        continue
    vd = first[k][:10]
    H = hist.get(skin, [])
    at = [x for x in H if x[0] <= vd]
    now = H[-1] if H else None
    flag = []
    if not H:
        flag.append('不在HeroSkin(孤儿,不会命中)')
    elif not at:
        flag.append(f'资源早于配置行(行建于{H[0][0]} {H[0][3]}「{H[0][1]}」)')
    elif at[-1][1] != now[1]:
        flag.append(f'入库时叫「{at[-1][1]}」现在叫「{now[1]}」')
    if now and now[2] != hero:
        flag.append(f'英雄不符 表={now[2]}')
    if flag:
        print(f'{k}\t首入 {first[k][:80]}\t' + ';'.join(flag))
