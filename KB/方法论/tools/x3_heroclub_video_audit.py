"""X3 女仆俱乐部互动视频 + 遮罩缺件体检（只读，读 git show，不碰工作区）。

对照 Hero__HeroSkin.tsv 每一行皮肤，检查 client/Assets/Res/Video/HeroClubVideo/ 下
RoleF{英雄}_{皮肤id|原皮=0}_{动作}_sbs.mp4 的标准 9 支是否齐全，以及遮罩 png 是否存在。

为什么要查：客户端 ResolveClubVideoPath 缺哪支会逐支退回原皮视频（不黑屏但穿帮），
但 UIHeroClubPlayingCard 的 idle 和遮罩 BuildMaskPath 没有兜底。

用法: python x3_heroclub_video_audit.py [--ref origin/dev_festival] [--repo C:/x3-project]
"""
import argparse
import collections
import re
import subprocess

STD = ['greet', 'idle', 'reject',
       'touch_head_high', 'touch_head_low', 'touch_hand_high', 'touch_hand_low',
       'touch_body_high', 'touch_body_low']
VIDEO_DIR = 'client/Assets/Res/Video/HeroClubVideo'
MASK_DIR = 'client/Assets/Res/UI/Spirits/Club/images/mask'
SKIN_TSV = 'gdconfig/tsv/Hero__HeroSkin.tsv'


def git(repo, *args):
    return subprocess.run(['git', '-C', repo, *args], capture_output=True, check=True).stdout.decode('utf-8')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ref', default='origin/dev_festival')
    ap.add_argument('--repo', default='C:/x3-project')
    a = ap.parse_args()

    vids = collections.defaultdict(set)
    for p in git(a.repo, 'ls-tree', '-r', '--name-only', a.ref, VIDEO_DIR).split():
        m = re.match(r'.*/(RoleF\d+_\d+)_(.+)_sbs\.mp4$', p)
        if m:
            vids[m.group(1)].add(m.group(2))
    masks = set(re.findall(r'(RoleF\d+_\d+)_mask\.png\n',
                           git(a.repo, 'ls-tree', '-r', '--name-only', a.ref, MASK_DIR)))

    print(f'ref={a.ref}  {git(a.repo, "log", "-1", "--format=%h %ci", a.ref).strip()}')
    for line in git(a.repo, 'show', f'{a.ref}:{SKIN_TSV}').splitlines():
        r = line.split('\t')
        if not r[0].strip().isdigit():
            continue
        sid, hero = r[0], r[3]
        key = f'RoleF{hero}_0' if sid == hero else f'RoleF{hero}_{sid}'
        miss = [x for x in STD if x not in vids.get(key, set())]
        nomask = key not in masks
        if miss or nomask:
            tag = '全缺' if len(miss) == len(STD) else f'缺{len(miss)}支 {miss}' if miss else '视频齐'
            print(f'{sid}\t{r[2]}\t{r[1]}\t{tag}\t{"无遮罩" if nomask else ""}')


if __name__ == '__main__':
    main()
