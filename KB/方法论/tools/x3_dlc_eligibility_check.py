"""判断一段提交区间里的改动能不能只发 DLC（还是必须出整包）。

用法：
  python x3_dlc_eligibility_check.py --base f19cc46f8a6 [--head origin/qa]
  --base 取上一个整包的提交：Jenkins 172.20.110.29 x3-android-aab / x3-ios 构建 console 里 grep gitCommitID=

判定（细节见 memory reference_x3_dlc_eligibility）：
  - 热更程序集清单 = client/HybridCLRData/HotDllInfo.txt；.cs 往上找最近的 asmdef 读 name，不在清单里 = AOT = 必须出整包
  - 只能出整包的路径：/Resources/ StreamingAssets /Plugins/ client/Packages ProjectSettings .asmdef link.xml 原生库
    以及 EditorBuildSettings 里 enabled=1 的场景
  - client/Assets/Res/** 打 AB，可以走 DLC；gdconfig 走同步配置；server/ 走服务端热更或部署
  - shader 改动单独提醒（要真机看变体）
首用：2026-10-15 万圣（万圣DLC可发性审查_20261015.md）。
"""
import argparse
import collections
import json
import posixpath
import re
import subprocess
import sys

REPO = 'C:/x3-project'
HARD = [r'/Resources/', r'StreamingAssets', r'/Plugins/', r'^client/Packages/', r'^client/ProjectSettings/',
        r'\.asmdef$', r'link\.xml$', r'\.(so|aar|jar|a|framework|bundle|dylib)$']


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True).stdout.decode('utf-8', 'replace')


def classify(files, head):
    """\u6309\u300c\u80fd\u4e0d\u80fd\u8d70 DLC\u300d\u7ed9\u6587\u4ef6\u5206\u7c7b\uff0c\u8fd4\u56de {\u7c7b\u522b: [\u6587\u4ef6]}\uff1b\u7c7b\u522b\u540d\u4ee5 \u274c \u5f00\u5934 = \u5fc5\u987b\u6574\u5305\u3002x3_mr_effect_check.py \u590d\u7528\u3002"""
    hot = set(x.strip() for x in git('show', f'{head}:client/HybridCLRData/HotDllInfo.txt').split('\n')[1:] if x.strip())
    asm = {}
    for p in git('ls-tree', '-r', '--name-only', head, 'client/Assets').split('\n'):
        if p.endswith('.asmdef'):
            try:
                asm[posixpath.dirname(p)] = json.loads(git('show', f'{head}:{p}').lstrip('\ufeff'))['name']
            except Exception:
                pass
    scenes = re.findall(r'enabled: 1\s+path: (\S+)', git('show', f'{head}:client/ProjectSettings/EditorBuildSettings.asset'))

    out = collections.defaultdict(list)
    for f in files:
        if f.startswith('gdconfig/tsv/'):
            out['✅ 配置·同步配置'].append(f)
        elif f.startswith('server/'):
            out['⚙️ 服务端（热更/部署，不归 DLC）'].append(f)
        elif not f.startswith('client/') or re.search(r'/Editor/|Editor\.asmdef$|/Tests/|/AcTemp/|^client/Assets/_', f):
            out['— 编辑器/工具/文档（不进包）'].append(f)
        elif any(re.search(h, f) for h in HARD):
            out['❌ 必须整包（路径）'].append(f)
        elif f.endswith('.unity') and f.replace('client/', '', 1) in scenes:
            out['❌ 必须整包（BuildSettings 内置场景）'].append(f)
        elif f.endswith('.cs') and f.startswith('client/Assets/') and '/Editor/' not in f and 'Editor/' not in f.split('/')[2]:
            d = posixpath.dirname(f)
            while d and d not in asm:
                d = posixpath.dirname(d)
            name = asm.get(d, 'Assembly-CSharp')
            if 'Editor' in name:
                out['— 编辑器/工具/文档（不进包）'].append(f)
                continue
            out['✅ 代码·热更' if name in hot else f'❌ 必须整包（AOT 程序集 {name}）'].append(f)
        elif re.search(r'\.(shader|hlsl|cginc|shadergraph)$', f):
            out['🟡 shader（AB 可发，真机看变体）'].append(f)
        elif f.startswith('client/Assets/Res/'):
            out['✅ 资源·DLC'].append(f)
        else:
            out['— 编辑器/工具/文档（不进包）'].append(f)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', required=True)
    ap.add_argument('--head', default='origin/qa')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    git('fetch', '-q', 'origin')
    files = [f for f in git('diff', '--name-only', a.base, a.head).split('\n') if f]
    out = classify(files, a.head)
    print(f'{a.base}..{a.head}  {len(files)} 个文件')
    for k in sorted(out, key=lambda x: x[0]):
        print(f'\n{k}：{len(out[k])}')
        for f in out[k][:15 if k.startswith(('❌', '🟡', '⚙')) else 5]:
            print('   ', f)
    sys.exit(1 if any(k.startswith('❌') for k in out) else 0)


if __name__ == '__main__':
    main()
