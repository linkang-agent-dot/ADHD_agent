#!/usr/bin/env python3
"""X3 按需资源（DOWNLOAD）被静态引用拉回 Main 的机检（模拟 AssetBundleCollect.CheckOnDemandFoldersNotPulledIntoMain）。

背景：那道出包检查只在「同步 DLC / 瘦身构建」时跑，MR 快检和普通构建都发现不了；review-harness 又不读 .prefab/.asset。
2026-12-17 大富翁 37 个视频（prefab 直挂 VideoClip + 目录标 DOWNLOAD）因此卡死 master iOS 提审包。

做法（纯 git 对象，不需要 Unity / 检出）：BundleMarkConfig 按最近祖先目录算 DOWNLOAD/INSTALL →
扫 INSTALL 侧 YAML（prefab/asset/unity/mat/controller/anim/spriteatlas…）里引用 DOWNLOAD 资源 guid 的地方 →
去 LegacyAllowedMainPromotions.txt 基线 → diff 模式只报 head 相对 merge-base 新增的（引用方, 资源）对。
全量模式（--full）有误报：Unit/Animation 船只 asset、AtlasPagingConfig 等实测不拦。

用法：
  python check_ondemand_static_refs.py origin/<目标分支> [HEAD] --repo C:/x3-project
  python check_ondemand_static_refs.py --full origin/dev_festival --repo C:/x3-project
退出码：有新增违规 1，否则 0。
"""
import argparse
import collections
import re
import subprocess
import sys

PREFIX = 'client/'
MARK_CONFIG = 'client/Assets/TFWConfig/BuildConfig/BundleMarkConfig.asset'
BASELINE = 'client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/LegacyAllowedMainPromotions.txt'
YAML_EXTS = ['prefab', 'asset', 'unity', 'mat', 'controller', 'overrideController', 'anim', 'spriteatlas',
             'playable', 'mask', 'guiskin', 'fontsettings', 'renderTexture', 'lighting', 'signal', 'preset']
DOWNLOAD = 1


def git(repo, *args):
    res = subprocess.run(['git', '-C', repo, *args], capture_output=True)
    if res.returncode not in (0, 1):
        sys.exit(f'git {" ".join(args[:3])} failed: {res.stderr.decode("utf-8", "replace")}')
    return res.stdout.decode('utf-8', 'replace')


def is_editor_only(path):
    return '/Editor/' in path or path.startswith(('Assets/Editor', 'Assets/GameMainLogicEditor'))


def promotions(repo, ref):
    guid2path = {}
    for line in git(repo, 'grep', '--no-color', '-e', '^guid: ', ref, '--', 'client/Assets').splitlines():
        m = re.match(r'^[^:]+:(.+\.meta):guid: ([0-9a-f]{32})', line)
        if m:
            guid2path[m.group(2)] = m.group(1)[len(PREFIX):-len('.meta')]

    marks = {}
    for guid, mark in re.findall(r'- guid: ([0-9a-f]{32})\s*\n\s*markType: (\d+)', git(repo, 'show', f'{ref}:{MARK_CONFIG}')):
        if guid in guid2path:
            marks[guid2path[guid]] = int(mark)

    def mark_of(path):
        while True:
            if path in marks:
                return marks[path]
            if '/' not in path:
                return 0
            path = path.rsplit('/', 1)[0]

    files = {p[len(PREFIX):] for p in git(repo, 'ls-tree', '-r', '--name-only', ref, 'client/Assets').splitlines()}
    on_demand = {g: p for g, p in guid2path.items() if p in files and mark_of(p) == DOWNLOAD}
    baseline = {l.strip() for l in git(repo, 'show', f'{ref}:{BASELINE}').splitlines()
                if l.strip() and not l.lstrip().startswith('#')}

    specs = [f'client/Assets/**/*.{e}' for e in YAML_EXTS]
    pairs = set()
    for line in git(repo, 'grep', '--no-color', '-o', '-E', 'guid: [0-9a-f]{32}', ref, '--', *specs).splitlines():
        i = line.rfind(':guid: ')
        if i < 0:
            continue
        target = on_demand.get(line[i + 7:])
        if target is None or target in baseline:
            continue
        src = line[len(ref) + 1:i][len(PREFIX):]
        if src == target or mark_of(src) == DOWNLOAD or is_editor_only(src):
            continue
        pairs.add((src, target))
    return pairs


def report(pairs, title):
    by_src = collections.defaultdict(list)
    for src, target in pairs:
        by_src[src].append(target)
    print(f'{title}：{len(pairs)} 条（{len(by_src)} 个引用方）')
    for src in sorted(by_src, key=lambda k: (-len(by_src[k]), k)):
        targets = sorted(by_src[src])
        print(f'  {src}  →  {len(targets)} 个按需资源')
        for t in targets[:8]:
            print(f'      {t}')
        if len(targets) > 8:
            print(f'      …另 {len(targets) - 8} 个')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('base')
    ap.add_argument('head', nargs='?', default='HEAD')
    ap.add_argument('--repo', default='.')
    ap.add_argument('--full', action='store_true')
    args = ap.parse_args()
    if args.full:
        report(promotions(args.repo, args.base), f'{args.base} 全量疑似静态提升')
        return 0
    base_ref = git(args.repo, 'merge-base', args.base, args.head).strip() or args.base
    added = promotions(args.repo, args.head) - promotions(args.repo, base_ref)
    if not added:
        print(f'OK：{args.head} 相对 {args.base} 没有新增按需资源静态引用')
        return 0
    report(added, '新增按需资源静态引用（同步 DLC / 瘦身构建会被拒绝出包）')
    print('修法：去掉 prefab/asset 直接引用，改按路径或 DisplayKey 异步加载（视频：ResolvePlaybackUrl）；不要往基线里加。')
    return 1


if __name__ == '__main__':
    sys.exit(main())
