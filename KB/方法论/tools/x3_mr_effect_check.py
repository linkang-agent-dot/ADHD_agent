"""X3 MR「怎么生效」检查：一个 MR（或一段提交区间）合进去以后，服务器要热更还是部署、客户端要不要发 DLC / 出整包，
以及能机检的生效环节（合入 / 导表构建 / 活动开关 / 协议版本号）现在到哪一步了。

用法：
  python x3_mr_effect_check.py --mr 4350
  python x3_mr_effect_check.py --base <sha> --head <sha> --target master   # 不走 MR，直接给区间
  加 --no-jenkins 跳过导表构建查询

判定规则（来源见 skill x3-mr-effect-check 的「规则出处」）：
  服务器 部署 = 编进主程序：server/ 下非 *.Hotfix 工程；MakeLink.py 链进主程序的客户端目录
                Scripts/Protos、Scripts/CSShared、TFWCore/Script/Common、TFWConfig/FrameworkProtos、Packages/com.tfw.protobuf；
                网络协议源 TFWConfig/Protobuf/*.proto；配置表加删列（CfgProtos 类在 CSShared）
  服务器 热更 = server/*.Hotfix/**、Scripts/CSSharedHotfix/**；配置表改到标 s 的列（同步配置）
  客户端     = x3_dlc_eligibility_check.classify()：❌ = 整包，✅ = DLC；配置表改到标 c 的列 / i18n = DLC（线上客户端配置在 DLC 的 x3.config.ab）
首用：2026-10-26 远航赛 !4350。
"""
import argparse
import csv
import datetime
import io
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from x3_dlc_eligibility_check import classify as classify_client  # noqa: E402

REPO = 'C:/x3-project'
GITLAB = 'https://git.tap4fun.com/api/v4/projects/2859'
JENKINS_API = 'C:/Users/linkang/.claude/skills/test-env-prepare-x3/scripts'

MAIN_LINKED = ('client/Assets/Scripts/Protos/', 'client/Assets/Scripts/CSShared/', 'client/Assets/TFWCore/Script/Common/',
               'client/Assets/TFWConfig/FrameworkProtos/', 'client/Packages/com.tfw.protobuf')
HOTFIX_LINKED = ('client/Assets/Scripts/CSSharedHotfix/',)
NET_PROTO = 'client/Assets/TFWConfig/Protobuf/'

# 分支 → 环境（2026-10-23 deploy_beta.py --query 快照，会变；以现查为准）
BRANCH_ENV = {
    'master': '线上（线上修复走 master）；beta 500 服',
    'qa': 'QA 环境；beta 320 服',
    'dev': 'beta 210/220/230/310 服',
}


def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True).stdout.decode('utf-8', 'replace')


def gitlab(path):
    req = urllib.request.Request(f'{GITLAB}/{path}', headers={'PRIVATE-TOKEN': os.environ['GITLAB_TAP4FUN_TOKEN']})
    return json.load(urllib.request.urlopen(req, timeout=30))


# ---------- 配置表：按列标记判服务端 / 客户端 ----------

def parse_tsv(text):
    """返回 (标记行, 英文字段名行, {col0: [cells]})。表头 6 行用 csv（有引号多行单元格），数据行逐字节 split。"""
    reader = csv.reader(io.StringIO(text), delimiter='\t')
    head = []
    for row in reader:
        head.append(row)
        if len(head) == 6:
            break
    rest = text.split('\n')[reader.line_num:]
    rows = {}
    for line in rest:
        cells = line.rstrip('\r').split('\t')
        if cells and cells[0]:
            rows[cells[0]] = cells
    flags = head[0] if head else []
    names = next((r for r in head if 'ID' in [c.strip() for c in r]), head[-1] if head else [])
    return flags, names, rows


def tsv_effect(path, base, head):
    """一张表的改动影响：{'server': bool, 'client': bool, 'schema': bool, 'cols': set, 'keys': list}"""
    old = git('show', f'{base}:{path}')
    new = git('show', f'{head}:{path}')
    of, _, orows = parse_tsv(old) if old else ([], [], {})
    nf, names, nrows = parse_tsv(new) if new else ([], [], {})
    flags = nf or of
    known = flags and all(f.strip() in ('', 'c', 's', 'cs', 'sc') for f in flags)
    schema = bool(old and new) and (of != nf or len(names) != len(parse_tsv(old)[1]))
    changed_cols, keys = set(), []
    for k in set(orows) | set(nrows):
        a, b = orows.get(k), nrows.get(k)
        if a == b:
            continue
        keys.append(k)
        if a is None or b is None:
            changed_cols |= {i for i, v in enumerate(a or b) if v.strip()}
        else:
            changed_cols |= {i for i in range(max(len(a), len(b))) if (a[i] if i < len(a) else '') != (b[i] if i < len(b) else '')}
    if path.startswith('gdconfig/tsv/i18n/'):
        return {'server': False, 'client': True, 'schema': False, 'cols': {'多语言'}, 'keys': keys}
    if not known:
        return {'server': True, 'client': True, 'schema': schema, 'cols': {'(无列标记，按两端算)'}, 'keys': keys}
    srv = any('s' in (flags[i] if i < len(flags) else '') for i in changed_cols)
    cli = any('c' in (flags[i] if i < len(flags) else '') for i in changed_cols)
    cols = {(names[i].strip() if i < len(names) else f'#{i}') for i in changed_cols}
    return {'server': srv, 'client': cli, 'schema': schema, 'cols': cols, 'keys': keys}


def actvonline_rows(base, head):
    """ActvOnline 改到的行：ID / IsOn / TimeCycle（判活动会不会出现、要不要后台部署）"""
    path = 'gdconfig/tsv/ActvOnline__ActvOnline.tsv'
    _, names, orows = parse_tsv(git('show', f'{base}:{path}'))
    _, _, nrows = parse_tsv(git('show', f'{head}:{path}'))
    names = [n.strip() for n in names]
    out = []
    for k, r in nrows.items():
        if orows.get(k) != r:
            get = lambda n: r[names.index(n)] if n in names and names.index(n) < len(r) else '?'
            out.append((k, get('IsOn'), get('TimeCycle')))
    return out


# ---------- 导表构建 ----------

def export_builds(branch, merged_at, merge_sha):
    sys.path.insert(0, JENKINS_API)
    import requests
    import jenkins_api as J
    job = urllib.parse.quote('X3导配置')
    t0 = datetime.datetime.fromisoformat(merged_at.replace('Z', '+00:00')).timestamp() * 1000
    r = requests.get(f'{J.JENKINS_URL}/job/{job}/api/json?tree=builds[number,building,result,timestamp,'
                     f'actions[parameters[name,value]]]{{0,30}}', auth=J.AUTH, timeout=30).json()
    hits = []
    for b in sorted(r['builds'], key=lambda x: x['number']):
        p = {x['name']: x['value'] for a in b['actions'] if a and 'parameters' in a for x in a['parameters']}
        if p.get('branch') != branch or b['timestamp'] < t0 - 60000:
            continue
        con = requests.get(f"{J.JENKINS_URL}/job/{job}/{b['number']}/consoleText", auth=J.AUTH, timeout=60).text
        m = re.search(r'HEAD is now at (\w+)', con)
        sha = m.group(1) if m else ''
        has = bool(sha) and subprocess.run(['git', '-C', REPO, 'merge-base', '--is-ancestor', merge_sha, sha]).returncode == 0
        hits.append({'n': b['number'], 'building': b['building'], 'result': b['result'], 'flow_new': 'FLOW=new' in con,
                     'head': sha, 'has_merge': has,
                     'time': datetime.datetime.fromtimestamp(b['timestamp'] / 1000).strftime('%m-%d %H:%M')})
        if has and b['result'] == 'SUCCESS' and 'FLOW=new' in con:
            break
    return hits


# ---------- 主流程 ----------

def server_class(f):
    if f.startswith(NET_PROTO):
        return '部署', '网络协议源（协议代码在主程序 cspb）'
    if f.startswith(MAIN_LINKED):
        return '部署', '链进服务端主程序的共享代码'
    if f.startswith(HOTFIX_LINKED):
        return '热更', '链进服务端 Hotfix 的共享代码'
    if f.startswith('server/'):
        top = f.split('/')[1]
        if top.startswith('Tests') or top == 'Tools' or not f.endswith(('.cs', '.csproj', '.props', '.targets', '.json', '.xml', '.yaml')):
            return None, None
        return ('热更', 'Hotfix 工程') if top.endswith('.Hotfix') else ('部署', f'主程序工程 {top}')
    return None, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mr', type=int)
    ap.add_argument('--base')
    ap.add_argument('--head')
    ap.add_argument('--target')
    ap.add_argument('--no-jenkins', action='store_true')
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')

    mr = None
    if a.mr:
        mr = gitlab(f'merge_requests/{a.mr}')
        target = mr['target_branch']
        git('fetch', '-q', 'origin', target)
        if mr['state'] == 'merged' and mr.get('merge_commit_sha'):
            git('fetch', '-q', 'origin', mr['merge_commit_sha'])
            head, base = mr['merge_commit_sha'], mr['merge_commit_sha'] + '^1'
        else:
            git('fetch', '-q', 'origin', mr['source_branch'])
            head = f"origin/{mr['source_branch']}"
            base = git('merge-base', f'origin/{target}', head).strip()
    else:
        if not (a.base and a.head and a.target):
            ap.error('不给 --mr 时要 --base --head --target')
        base, head, target = a.base, a.head, a.target
    base, head = git('rev-parse', base).strip(), git('rev-parse', head).strip()
    files =[f for f in git('diff', '--name-only', base, head).split('\n') if f]

    print(f"# MR 生效检查  {'!' + str(a.mr) if a.mr else ''}  {base[:11]}..{head[:11]} → {target}（{len(files)} 个文件）\n")
    if mr:
        print(f"- MR 状态：{mr['state']}" + (f"（{mr['merged_at'][:16].replace('T', ' ')} 由 {(mr.get('merged_by') or {}).get('username')} 合入，merge {mr['merge_commit_sha'][:11]}）" if mr['state'] == 'merged' else '（还没合，下面是「合进去以后」要做的）'))
        if mr['state'] == 'merged':
            inn = subprocess.run(['git', '-C', REPO, 'merge-base', '--is-ancestor', mr['merge_commit_sha'], f'origin/{target}']).returncode == 0
            print(f"- 目标分支 origin/{target} 含该合并：{'✅' if inn else '❌ 没有（被回退或没 fetch 到）'}")
    env = BRANCH_ENV.get(target, '节日/功能分支：beta 没有现成镜像，测试走本地服；要上 beta 用内网 kadmin workflow 1295 建镜像（分支名不能带 /）'
                         if target.startswith('dev_') else '未知，问服务端/运维')
    print(f'- 目标分支对应环境：{env}\n')

    # 服务器
    srv = {'部署': [], '热更': []}
    for f in files:
        k, why = server_class(f)
        if k:
            srv[k].append((f, why))
    tsvs = [f for f in files if f.startswith('gdconfig/tsv/') and f.endswith('.tsv')]
    teff = {f: tsv_effect(f, base, head) for f in tsvs}
    for f, e in teff.items():
        if e['schema']:
            srv['部署'].append((f, '配置表加/删列（CfgProtos 类在 CSShared，编进主程序）'))
        if e['server']:
            srv['热更'].append((f, '改到服务端列 → 同步配置'))
    # 客户端
    cli = classify_client([f for f in files if not f.startswith('gdconfig/')], head)
    pkg = {k: v for k, v in cli.items() if k.startswith('❌')}
    dlc = {k: v for k, v in cli.items() if k.startswith(('✅', '🟡'))}
    cfg_dlc = [f for f, e in teff.items() if e['client']]

    print('## 服务器')
    if srv['部署']:
        print('**要部署（停服更新新版本），只推 Hotfix 不够**：')
        for f, why in srv['部署'][:12]:
            print(f'- {why}：`{f}`')
    if srv['热更']:
        print(('另外 ' if srv['部署'] else '') + '**热更就够**（Hotfix DLL + 同步配置）：' if not srv['部署'] else '（部署时一并带上的热更内容）：')
        for f, why in srv['热更'][:12]:
            print(f'- {why}：`{f}`')
    if not srv['部署'] and not srv['热更']:
        print('- 不用动服务器')
    print('\n## 客户端')
    if pkg:
        print('**要出整包**：')
        for k, v in pkg.items():
            print(f'- {k}：' + '、'.join(f'`{x}`' for x in v[:8]))
    if dlc or cfg_dlc:
        print(('另外 ' if pkg else '') + '**发 DLC**：')
        for k, v in dlc.items():
            print(f'- {k}（{len(v)} 个）：' + '、'.join(f'`{x}`' for x in v[:4]) + (' …' if len(v) > 4 else ''))
        if cfg_dlc:
            print(f'- 配置改到客户端列（线上客户端配置在 DLC 的 x3.config.ab）：' + '、'.join(f'`{os.path.basename(x)}`' for x in cfg_dlc))
    if not pkg and not dlc and not cfg_dlc:
        print('- 不用发 DLC，服务器生效即可')
    if tsvs:
        print('\n配置表逐张（列标记 c=客户端 / s=服务端）：')
        for f, e in teff.items():
            side = '+'.join(x for x, y in (('服务端', e['server']), ('客户端', e['client'])) if y) or '只改了注释列'
            print(f"- `{os.path.basename(f)}`：{side}；改 {len(e['keys'])} 行；列 {', '.join(sorted(e['cols']))[:120]}" + ('；⚠️加删列' if e['schema'] else ''))

    # 一句话
    s_word = '部署' if srv['部署'] else ('热更' if srv['热更'] else '不动')
    c_word = '整包' if pkg else ('DLC' if (dlc or cfg_dlc) else '不用')
    print(f"\n**结论：服务器 {s_word} × 客户端 {c_word}**" + ('（两边要同一次上线）' if s_word != '不动' and c_word != '不用' else ''))

    # 其他生效环节
    print('\n## 其他生效环节')
    if 'gdconfig/tsv/ActvOnline__ActvOnline.tsv' in files:
        for k, ison, tc in actvonline_rows(base, head):
            tip = '❌ IsOn=0：导表会剔除这行，后台部署报找不到配置' if ison.strip() == '0' else \
                ('⚠️ TimeCycle=0：不会自动开，要 iGame/后台部署才出现' if tc.strip() in ('', '0') else f'TimeCycle={tc}：按周期自动开')
            print(f'- 活动 {k}：{tip}')
    vc = git('diff', base, head, '--', 'client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs')
    if 'MESSAGE_VERSION' in vc:
        sw = git('grep', '-n', 'ENABLE_CHECK_MSG_VERSION', head, '--', 'server')
        sets = [l for l in sw.split('\n') if 'ENABLE_CHECK_MSG_VERSION' in l and '=' in l.split('ENABLE_CHECK_MSG_VERSION', 1)[1][:6]
                and 'ServerSwitch.cs' not in l]
        default_on = re.search(r'ENABLE_CHECK_MSG_VERSION \{ get; set; \} = true', sw) is not None
        print('- 协议版本号 MESSAGE_VERSION 变了：' + ('🔴 登录校验开着，老客户端会被拒' if default_on or sets else
                                                  '✅ 登录校验开关 ENABLE_CHECK_MSG_VERSION 默认关、仓内无处打开，老客户端照常登录'))
    if tsvs and mr and mr['state'] == 'merged' and not a.no_jenkins:
        try:
            hits = export_builds(target, mr['merged_at'], mr['merge_commit_sha'])
        except Exception as e:
            hits = None
            print(f'- 导表构建：❓查询失败（{e}），手查 Jenkins X3导配置')
        if hits is not None:
            ok = [h for h in hits if h['has_merge'] and h['result'] == 'SUCCESS' and h['flow_new']]
            if ok:
                h = ok[0]
                print(f"- 导表构建：✅ #{h['n']} SUCCESS（{h['time']}，FLOW=new，HEAD {h['head']} 含本次合并）")
            elif hits:
                h = hits[-1]
                print(f"- 导表构建：⏳ 最近 #{h['n']} {'进行中' if h['building'] else h['result']}（含本次合并={h['has_merge']}，FLOW=new={h['flow_new']}）")
            else:
                print(f'- 导表构建：⏳ 合并后还没有 {target} 的构建（dev_festival 没 webhook 要手动触发）')
    elif tsvs:
        print('- 导表构建：合并后再查')

    print('\n## 工具查不了、要人跟的')
    if srv['部署'] or srv['热更']:
        print(f"- 服务器{s_word}什么时候做、谁做（{env}）")
    if c_word == 'DLC':
        print('- DLC 什么时候出；出完用 x3_dlc_has_fix.py 确认 DLC 号含本次提交')
    if c_word == '整包':
        print('- 整包排期（提审周期）')
    print('- 真机/本地服验一遍改动本身')


if __name__ == '__main__':
    main()
