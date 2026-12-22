# -*- coding: utf-8 -*-
r"""X3 打包失败监控（12-21 本人：「打包失败了，这个加到监控里面自动化」）。

每 10 分钟查 GitLab CI（项目 2859）的打包类 job（publish_*/release_*/build_*/verify_dlc*/check_*cdn/export_gdconfig*）：
- 共享分支（dev/dev_festival/master/qa/beta*）或 CI 网关机器人触发的失败 → 抓日志里的报错行，
  1) 钉钉「AI通知」群推一条（同一分支+job+报错只推一次）；
  2) 在项目工作台 SOP 管线建「打包失败修复」案子（track buildfix，Codex 修 → 提 MR），自动派发；
- 同分支同 job 之后成功了 → 推一条「已恢复」，案子里记一笔。
只读 GitLab；凭据只在本机环境变量 GITLAB_TAP4FUN_TOKEN，不落日志。
用法：python x3_build_fail_watch.py [--dry] [--since 2026-12-21T00:00]
"""
import argparse, io, json, os, re, subprocess, sys, time, datetime as dt, urllib.request, hashlib
from pathlib import Path

API = 'https://git.tap4fun.com/api/v4/projects/2859'
WEB = 'https://git.tap4fun.com/x3/x3-project/-/jobs/'
OUT = Path(r'C:\ADHD_agent\KB\_自动流水\打包失败监控'); OUT.mkdir(parents=True, exist_ok=True)
STATE = OUT / '_state.json'
BOARD = Path(r'C:\ADHD_agent\KB\产出-工具与可视化\项目工作台')
SENDER = r'C:\ADHD_agent\KB\方法论\tools\webhook_channel.py'
JOB_RE = re.compile(r'^(publish_|release_|build_|verify_dlc|check_.*cdn|export_gdconfig)')
SHARED_RE = re.compile(r'^(dev|dev_festival|master|qa|beta.*|release.*)$')
ERR_RE = re.compile(r'(FAIL\b|Exception|error[: ]|Error:|fatal:|失败|未由|不在|缺少|missing)', re.I)
NOISE_RE = re.compile(r'(section_|Uploading artifacts|ERROR: Job failed|collapsed multi-line|\|\| exit 1)')


def token():
    t = os.environ.get('GITLAB_TAP4FUN_TOKEN', '')
    if not t and os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, 'Environment') as k:
                t = winreg.QueryValueEx(k, 'GITLAB_TAP4FUN_TOKEN')[0]
        except OSError:
            pass
    return t


def get(path, raw=False):
    req = urllib.request.Request(API + path, headers={'PRIVATE-TOKEN': token()})
    data = urllib.request.urlopen(req, timeout=60).read()
    return data.decode('utf-8', 'replace') if raw else json.loads(data)


def load():
    try:
        return json.loads(STATE.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def log(msg):
    with io.open(OUT / '_run.log', 'a', encoding='utf-8') as f:
        f.write(dt.datetime.now().strftime('%m-%d %H:%M:%S ') + msg + '\n')


def errors(trace):
    trace = trace.split('upload_artifacts_on_failure')[0]  # 之后只是上传产物/清理
    lines = [re.sub(r'\x1b\[[0-9;]*[A-Za-z]', '', l) for l in trace.splitlines()]
    lines = [re.sub(r'^\S+Z \d\d[OE]\+?\s?', '', l).strip() for l in lines]
    hit = [l for l in lines if l and ERR_RE.search(l) and not NOISE_RE.search(l)]
    # 测试类失败只留 FAIL: 开头的行
    rest = [l for l in lines if l and not NOISE_RE.search(l) and not l.startswith(('$ ', 'Running with', 'Preparing', 'Getting source', 'Checking out', 'Skipping', 'Executing'))]
    return list(dict.fromkeys(hit))[-8:] or rest[-5:]


def signature(job, errs):
    core = errs[-1] if errs else ''
    core = re.sub(r'\d{6,}|0x[0-9a-f]+|/tmp/\S+', '#', core)
    return hashlib.md5((job['ref'] + '|' + job['name'] + '|' + core).encode('utf-8')).hexdigest()[:12]


def notify(text, dry):
    p = OUT / '钉钉待发.md'
    p.write_text(text, encoding='utf-8')
    if dry:
        print(text); return True
    r = subprocess.run([sys.executable, SENDER, str(p), '--title', '窗口：X3 打包失败监控'], capture_output=True, timeout=60)
    return r.returncode == 0


def open_case(job, errs, dry):
    if dry:
        return 'DRY'
    sys.path.insert(0, str(BOARD))
    import flow  # noqa
    commit = job.get('commit') or {}
    brief = '\n'.join([
        '由「打包失败监控」自动建（本人 12-21：打包失败要自动化处理）。',
        f"失败 job：{job['name']} #{job['id']}  {WEB}{job['id']}",
        f"分支 {job['ref']} · 提交 {commit.get('short_id', '')} {commit.get('title', '')[:80]} · 触发人 {job['user']['username']} · {job['created_at'][:16]}",
        '日志里的报错行：', *['- ' + e[:300] for e in errs],
        '要做：定位根因（谁的哪个提交、合并有没有丢行），在失败分支上修，提 MR，自证（能本地复现的复现），写清修完后要不要重跑这个 job。',
        '常见根因：合 master/dev 时 tableResInfo.txt 白名单或 DisplayKey 被覆盖丢行（12-21 dev 04299aa9f7f 丢 23 行 → !7933）；新资源没进按需收集器；CI 测试与脚本不同步。',
        '别人分支/别人改动导致的：照样修，MR 描述里点名原提交作者。需要本人决定的才 ask，summary 首行写「阻塞：」。',
    ])
    c = flow.new(f"打包失败 {job['ref']}·{job['name']} #{job['id']}", 'buildfix', brief, due=dt.date.today().isoformat())
    flow.case_auto(c['id'], True)
    with flow.state() as s:  # 修完走 审查 → 合入；审查打回回到本岗
        for x in s['tasks']:
            if x['case'] == c['id'] and x['stage'] == 'cifix':
                x.update(path=['review', 'merge'], fixer='cifix')
    return c['id']


def case_report(cid):
    """读修复案子：cifix 的结论（原因+改法）、合入结果。返回 (是否已结案, 文本)。"""
    try:
        s = json.loads((BOARD / 'pipeline' / 'state.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return False, ''
    case = next((c for c in s['cases'] if c['id'] == cid), None)
    if not case:
        return False, ''
    ts = [x for x in s['tasks'] if x['case'] == cid]
    fix = [x for x in ts if x['stage'] == 'cifix' and x['status'] == 'done']
    mer = [x for x in ts if x['stage'] == 'merge' and x['status'] == 'done']
    links = [l['url'] for x in ts for l in x.get('links') or []]
    txt = '\n'.join(['- **原因与解决方案**：' + (fix[-1].get('summary') or '（修复岗未写）') if fix else '',
                     '- **合入**：' + (mer[-1].get('summary') or '') if mer else '',
                     '- 链接：' + ' '.join(dict.fromkeys(links)) if links else ''])
    return bool(case.get('closed')), txt.strip()


TRI = 'client/Assets/Editor/Config/tableResInfo.txt'


def tri_guard(st, dry):
    """白名单守卫（12-22：dev 的 tableResInfo 两天被合并/旧文件覆盖删了两次同样 23 行）：
    master 有、dev/dev_festival 没有的行，比上次多出来就报警并建修复案子，不等打包失败。"""
    import urllib.parse
    q = urllib.parse.quote(TRI, safe='')
    try:
        master = set(get(f'/repository/files/{q}/raw?ref=master', raw=True).split())
    except Exception as e:
        log(f'白名单守卫读 master 失败 {type(e).__name__}'); return
    g = st.setdefault('tri', {})
    for ref in ('dev', 'dev_festival'):
        try:
            have = set(get(f'/repository/files/{q}/raw?ref={ref}', raw=True).split())
        except Exception:
            continue
        miss = sorted(l for l in master - have if l.startswith('DK_'))
        first = ref not in g
        prev = set(g.get(ref, []))
        g[ref] = miss
        new = [l for l in miss if l not in prev]
        if first or not new:  # 首次只记基线
            continue
        try:
            c = get(f'/repository/commits?ref_name={ref}&path={q}&per_page=1')[0]
            who = f"{c['short_id']} {c['author_name']} {c['created_at'][5:16]} {c['title'][:60]}"
        except Exception:
            who = '（未查到）'
        brief_job = dict(id=0, name='tableResInfo 白名单守卫', ref=ref, created_at=dt.datetime.now().isoformat(),
                         user={'username': 'tri_guard'}, commit={'short_id': who.split(' ')[0], 'title': who})
        errs = [f'{ref} 比 master 少了 {len(new)} 行白名单（打包会报「减包按需资源未由收集器分到 OnDemand」或资源不显示）：'] + new[:40]
        case = open_case(brief_job, errs + ['最近改这个文件的提交：' + who, '修法：按 master 的位置把这些行插回，保留该分支自己新增的行；提 MR 到 ' + ref + '。'], dry)
        notify(f"# X3 白名单被删：{ref} · tableResInfo.txt\n\n- {ref} 比 master 少了 {len(new)} 行：{'、'.join(new[:6])}{' 等' if len(new) > 6 else ''}\n- 最近改这个文件的提交：{who}\n- 不补回去，下次打 DLC 会失败（12-21、12-22 已两次）\n- 已自动建修复案子 {case}（Codex 补回 → 审查 → 合入）", dry)
        log(f'白名单守卫 {ref} 少 {len(new)} 行 case={case}')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dry', action='store_true'); ap.add_argument('--since')
    a = ap.parse_args()
    st = load()
    since = a.since or st.get('since') or (dt.datetime.now() - dt.timedelta(hours=3)).strftime('%Y-%m-%dT%H:%M')
    seen = st.setdefault('seen', {})          # job id -> 1
    open_ = st.setdefault('open', {})         # ref|job -> {sig, case, job}
    jobs = []
    for page in (1, 2, 3):
        batch = get(f'/jobs?scope[]=failed&scope[]=success&per_page=100&page={page}')
        jobs += batch
        if not batch or batch[-1]['created_at'] < since:
            break
    jobs = [j for j in jobs if j['created_at'] >= since and JOB_RE.search(j['name']) and not j['ref'].startswith('refs/merge-requests')]
    jobs.sort(key=lambda j: j['created_at'])
    for j in jobs:
        key = j['ref'] + '|' + j['name']
        mine = SHARED_RE.match(j['ref']) or j['user']['username'].startswith('project_2859_bot')
        if not mine or str(j['id']) in seen:
            continue
        seen[str(j['id'])] = 1
        if j['status'] == 'success':
            if key in open_:
                o = open_.pop(key)
                _, rep = case_report(o.get('case', ''))
                notify(f"# X3 打包已恢复：{j['ref']} · {j['name']}\n\n- #{j['id']} 成功（之前失败 #{o['job']}，修复案子 {o.get('case', '')}）：{WEB}{j['id']}\n{rep}", a.dry)
                log(f"恢复 {key} #{j['id']}")
            continue
        try:
            errs = errors(get(f"/jobs/{j['id']}/trace", raw=True))
        except Exception as e:
            errs = [f'日志读取失败 {type(e).__name__}']
        sig = signature(j, errs)
        if key in open_ and open_[key]['sig'] == sig:
            log(f"同一报错再次失败 {key} #{j['id']}（案子 {open_[key].get('case')}）")
            continue
        case = open_case(j, errs, a.dry)
        open_[key] = dict(sig=sig, case=case, job=j['id'])
        commit = j.get('commit') or {}
        msg = '\n'.join([f"# X3 打包失败：{j['ref']} · {j['name']}", '',
                         f"- job #{j['id']}（{j['created_at'][5:16].replace('T', ' ')} 北京时间，触发 {j['user']['username']}）：{WEB}{j['id']}",
                         f"- 提交 {commit.get('short_id', '')} {commit.get('title', '')[:60]}",
                         '- 报错：' + (errs[-1][:240] if errs else '（无）'),
                         f"- 已自动建修复案子 {case}（Codex 修 → 提 MR），看板「SOP 管线」可看进度"])
        ok = notify(msg, a.dry)
        log(f"失败 {key} #{j['id']} sig={sig} case={case} 通知={'ok' if ok else 'FAIL'}")
    for key, o in open_.items():
        cid = o.get('case', '')
        if not re.match(r'^C\d+$', cid) or o.get('fixed_sent'):
            continue
        closed, rep = case_report(cid)
        if closed:
            notify(f"# X3 打包失败已修复：{key.replace('|', ' · ')}\n\n- 失败 job #{o['job']}：{WEB}{o['job']}\n{rep}\n- 下一步：重跑该 job；监控看到成功会再推「已恢复」", a.dry)
            o['fixed_sent'] = 1
            log(f"修复完成通知 {key} {cid}")
    tri_guard(st, a.dry)
    st['since'] = (dt.datetime.now() - dt.timedelta(hours=2)).strftime('%Y-%m-%dT%H:%M')
    st['seen'] = dict(list(seen.items())[-2000:])
    if not a.dry:
        STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding='utf-8')


if __name__ == '__main__':
    main()
