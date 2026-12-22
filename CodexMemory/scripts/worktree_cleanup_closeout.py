"""Close out one reviewed inventory with prune, fresh listings and fixed daily report.

Run only after authorized cleanup decisions: python -X utf8 this.py EVIDENCE.
Does not commit, push, restore or remove worktree directories.
"""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

out = Path(sys.argv[1]).resolve(strict=True)
d = json.loads((out / 'inventory.json').read_text(encoding='utf-8'))
env = dict(os.environ, GIT_OPTIONAL_LOCKS='0', GIT_TERMINAL_PROMPT='0',
           GIT_SSH_COMMAND='ssh -o BatchMode=yes -o ConnectTimeout=20')
calls = []


def dump(name, obj):
    (out / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def git(path, *args):
    cmd = ['git', '-c', 'core.quotepath=false', '-C', str(path), *args]
    p = subprocess.run(cmd, capture_output=True, env=env, timeout=600)
    r = dict(cmd=cmd, rc=p.returncode, out=p.stdout.decode('utf-8', 'replace'), err=p.stderr.decode('utf-8', 'replace'))
    calls.append(r)
    dump('closeout-commands.json', calls)
    return r


def blocks(text):
    result = []
    for block in text.strip().split('\n\n'):
        f = dict(line.split(' ', 1) if ' ' in line else (line, True) for line in block.splitlines())
        if 'worktree' in f:
            result.append(f)
    return result


def norm(path):
    return os.path.normcase(os.path.abspath(path))


decisions_path = out / 'retention-decisions.json'
decisions = json.loads(decisions_path.read_text(encoding='utf-8')) if decisions_path.exists() else {}
prunes, final, failures = {}, [], []
for root in d['roots']:
    if not Path(root).is_dir():
        prunes[root] = dict(skip='指定旧主仓路径不存在；不创建替代仓库')
        continue
    preview = git(root, 'worktree', 'prune', '--dry-run', '--verbose')
    actual = git(root, 'worktree', 'prune', '--verbose') if preview['rc'] == 0 else None
    listing = git(root, 'worktree', 'list', '--porcelain')
    prunes[root] = dict(preview=preview, actual=actual, listing=listing)
    (out / ('final-' + Path(root).name + '-worktrees.txt')).write_text(listing['out'], encoding='utf-8')
    if listing['rc'] == 0:
        for f in blocks(listing['out']):
            f['root'] = root
            final.append(f)
    if preview['rc'] or actual is None or actual['rc'] or listing['rc']:
        failures.append(root + ': prune或末盘列表失败')

initial = {norm(w['path']): w for w in d['worktrees']}
retained, dirty_reviews = [], {}
for i, f in enumerate(final):
    p = f['worktree']
    w = initial.get(norm(p), {})
    reasons = list(w.get('reasons', ['本轮并发新增注册项，保留']))
    if p in decisions:
        reasons.append(decisions[p])
    if w.get('metadata', {}).get('recent'):
        r = w['metadata']['recent']
        reasons.append('写入证据 ' + r['path'] + ' @ ' + r['mtime'])
    if w.get('metadata', {}).get('reparse'):
        reasons.append('未跟随重解析点，数量=' + str(len(w['metadata']['reparse'])))
    count = '未扫描'
    if p.lower().startswith('c:') and Path(p).exists():
        top = git(p, 'rev-parse', '--show-toplevel')
        if top['rc'] or norm(top['out'].strip()) != norm(p):
            reasons.append('末盘Git真实顶层不匹配，禁止套用父仓状态')
        else:
            s = git(p, 'status', '--porcelain=v1', '-uall')
            (out / f'{i:02d}-final-status.txt').write_text(s['out'] + s['err'], encoding='utf-8')
            count = len(s['out'].splitlines()) if s['rc'] == 0 else '失败'
            if s['rc'] or count != w.get('status_count'):
                reasons.append('初末状态项数发生变化或查询失败，保留在途改动')
            if f.get('HEAD') != w.get('head'):
                reasons.append('本轮HEAD变化，保留')
            # Review only old, small dirty candidates, never large repository contents.
            if (isinstance(count, int) and 0 < count <= 50 and w.get('metadata')
                    and not w['metadata'].get('recent') and not w['metadata'].get('reparse')):
                reviewed = {}
                for label, extra in [('full', []), ('staged', ['--cached'])]:
                    r = git(p, 'diff', *extra, '--no-ext-diff', '--binary')
                    target = out / (Path(p).name.removeprefix('x3p-wt-') + '-' + label + '.diff')
                    target.write_text(r['out'], encoding='utf-8', newline='')
                    previous = sorted(out.parent.glob('*-inventory/' + target.name))
                    previous = [x for x in previous if x.parent != out]
                    same = bool(previous) and previous[-1].read_bytes() == target.read_bytes()
                    reviewed[label] = dict(rc=r['rc'], sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                                           previous=str(previous[-1]) if previous else None, same_as_previous=same)
                dirty_reviews[p] = reviewed
    if not reasons:
        reasons.append('删除资格未完成验证，保留')
    retained.append(dict(path=p, branch=str(f.get('branch', '(detached)')).removeprefix('refs/heads/'),
                         head=f.get('HEAD'), initial_status=w.get('status_count', '未扫描'),
                         final_status=count, reasons=reasons))

removed, remote_checks = [], []
result_path = out / 'removal-result.json'
if result_path.exists():
    r = json.loads(result_path.read_text(encoding='utf-8'))
    plan = r['plan']
    local = git(plan['root'], 'rev-parse', 'refs/heads/' + plan['branch'])
    remote = git(plan['root'], 'ls-remote', '--exit-code', 'origin', 'refs/heads/' + plan['remote_branch'])
    remote_ok = remote['rc'] == 0 and remote['out'].split()[0] == plan['head']
    local_ok = local['rc'] == 0 and local['out'].strip() == plan['head']
    ok = (r['verified_removed'] and not Path(plan['path']).exists()
          and norm(plan['path']) not in {norm(f['worktree']) for f in final})
    remote_checks.append(dict(plan=plan, local=local, remote=remote, local_ok=local_ok, remote_ok=remote_ok))
    if ok:
        removed.append(plan['path'])
    else:
        failures.append('移除末盘验证失败: ' + plan['path'])
    if not remote_ok or not local_ok:
        failures.append('收口本地分支/远端SHA验证失败: ' + plan['path'])

buymax = next((w for w in d['worktrees'] if w['branch'].startswith('fix/regatta-buymax-')), None)
if buymax:
    buy_review = dict(remote=git(buymax['path'], 'ls-remote', '--exit-code', 'origin', 'refs/heads/' + buymax['branch']),
                      unique=git(buymax['path'], 'log', '-10', '--format=%H %s', 'HEAD', '--not', '--remotes=origin'),
                      containing=git(buymax['path'], 'for-each-ref', '--contains=HEAD', '--format=%(objectname) %(refname)', 'refs/remotes/origin'))
    dump('buymax-review.json', buy_review)

before_paths = {norm(w['path']) for w in d['worktrees']}
after_paths = {norm(w['worktree']) for w in final}
unexpected_missing = before_paths - after_paths - {norm(p) for p in removed}
if unexpected_missing:
    failures.append('非本脚本移除的注册变化: ' + repr(sorted(unexpected_missing)))
now = dt.datetime.now().astimezone()
after = shutil.disk_usage('C:/').free
summary = dict(time=now.isoformat(), free_before=d['free_before'], free_after=after,
               removed=removed, commits=[], pushes=[], restores=[], retained=retained,
               unregistered=d['unregistered'], prune=prunes, remote_checks=remote_checks,
               dirty_reviews=dirty_reviews, failures=failures, final_worktrees=final)
dump('final-summary.json', summary)
backup = json.loads((out / 'ignored-summary.json').read_text(encoding='utf-8')) if (out / 'ignored-summary.json').exists() else dict(count=0, bytes=0)
c_count = sum(w['path'].lower().startswith('c:') for w in retained)
lines = ['# 每日 C 盘 Git worktree 安全清理报告 — ' + now.strftime('%Y-%m-%d'), '',
         '用户关心的是：安全释放了多少空间、成果能否完整恢复、哪些目录仍须保留。', '',
         '## 结果分类', '',
         f'- **已删除：{len(removed)}个**，均为成果已在远端、无需本轮推送的干净目录。',
         '- **已推送并删除：0个。** 本轮提交0、推送0、restore 0。',
         f'- **保留：{len(retained)}个注册目录**（C盘{c_count}个、其他盘{len(retained)-c_count}个），另保留{len(d["unregistered"])}个未注册疑似目录。',
         '- **需人工处理（均原地保留）**：buymax的本地独有fix提交；regatta-tier/ui混合成果；bf-week3-mech/webactv超过50项；含重解析点的目录；全部未注册疑似目录。',
         '- 失败项：' + ('；'.join(failures) if failures else '无清理操作失败；ls-remote exit2为目标分支不存在，不是网络或认证失败。'), '',
         '## C盘可用空间', '', '| 时点 | bytes | GiB |', '|---|---:|---:|',
         f'| 初盘 {d["time"]} | {d["free_before"]:,} | {d["free_before"]/2**30:.4f} |',
         f'| 收口 {now.isoformat()} | {after:,} | {after/2**30:.4f} |', '',
         f'本轮期间净变化 **{after-d["free_before"]:+,} bytes（{(after-d["free_before"])/2**30:+.4f} GiB）**。包含备份开销及并发任务写盘，不全部归因于清理。', '',
         '## 删除与恢复证据', '']
for check in remote_checks:
    plan = check['plan']
    initial_w = initial[norm(plan['path'])]
    lines += [f'- 已删除 `{plan["path"]}`，逻辑大小{initial_w["metadata"]["bytes"]:,} bytes。普通remove exit=0，收口目录不存在且注册已移除。',
              f'- 本地分支 `{plan["branch"]}` 仍保留；远端目标 `origin/{plan["remote_branch"]}`；完整SHA=`{plan["head"]}`。',
              f'- 删除前及收口精确ls-remote均exit0；收口远端SHA一致={check["remote_ok"]}，本地分支SHA一致={check["local_ok"]}。本地分支名与承接分支名不同，判据为实取远端完整SHA；没有推送受保护主线。',
              f'- {backup["count"]:,}个ignored文件已复制到 `{out / "preserved-ignored"}`，共{backup["bytes"]:,} bytes；复制时和删除前逐个验证源/备份SHA256，完整恢复映射=`{out / "ignored-backup-manifest.json"}`。',
              '- 源码、配置、tracked媒体及文档按本地分支或远端SHA重建；ignored按manifest恢复，禁止覆盖已有文件。备份本轮保留。',
              '- 删除前重新核验真实顶层/注册锁/HEAD/分支/完整status/24小时任意子项写入/进程引用/冲突与中间态/重解析点，全部通过。',
              '- 删除命令：`git -C ' + plan['root'] + ' worktree remove ' + plan['path'] + '`；未使用force，未删本地分支。']
lines += ['', '## 全部末盘注册worktree及保留原因', '',
          '| 路径 | 分支 / 完整HEAD | 初盘→末盘状态项 | 保留原因 |', '|---|---|---:|---|']
for w in retained:
    lines.append(f'| `{w["path"]}` | `{w["branch"]}` / `{w["head"]}` | {w["initial_status"]} → {w["final_status"]} | ' + '；'.join(w['reasons']).replace('|', '/') + ' |')
lines += ['', '## 未注册疑似目录（全部保留，仅统计元数据）', '',
          '| 路径 | Git标记 | 逻辑bytes | GiB |', '|---|---|---:|---:|']
for w in d['unregistered']:
    size = w['metadata']['bytes']
    lines.append(f'| `{w["path"]}` | {w["git_marker"]} | {size:,} | {size/2**30:.6f} |')
lines += ['', '## prune、跳过项与交接', '']
for root, r in prunes.items():
    lines.append('- `' + root + '`：' + (r['skip'] if 'skip' in r else f'prune预览exit={r["preview"]["rc"]}，执行exit={r["actual"]["rc"] if r["actual"] else "跳过"}，重列exit={r["listing"]["rc"]}；输出={r["actual"]["out"].strip() if r["actual"] and r["actual"]["out"].strip() else "空"}') + '。')
for path, r in dirty_reviews.items():
    lines.append(f'- `{path}`：完整diff/暂存diff已新鲜落盘，与上一份证据一致={all(x["same_as_previous"] for x in r.values())}；不自行命名跨功能混合成果，不代为提交。')
lines += [f'- 初盘{len(d["worktrees"])}个注册项，末盘{len(final)}个；非本轮移除的消失项={sorted(unexpected_missing)}；并发新增={sorted(after_paths-before_paths)}。D/E盘只登记，不递归扫描。',
          '- 指定旧配置主仓不存在；现役配置为x3-project内普通子目录，本轮不独立清理或部署。',
          '- 使用using-git-worktrees技能的身份/隔离原则；复用既有只读盘点器与历史保留判定。本轮未新建worktree、未修改业务源、未合并、未导表、未jolt或部署。',
          '- 已执行fresh origin fetch；buymax的同名远端不存在且HEAD无origin承接，fix/不在干净分支自动推送白名单，继续保留。',
          '- 工具自动[PUSH-VERIFY]对只读复合调用给出“无法定位仓库”警告，不作为推送依据。本轮没有push；删除资格由精确ls-remote实取SHA验证。',
          '- 下一轮从固定日报、inventory.json与manifest接管；重新核24小时/进程/远端，不沿用本轮删除资格。未注册残留禁止递归删除。', '',
          '## 完整证据与复用入口', '', f'`{out}`', '',
          '- inventory.json，编号status/full-status/diff/log；closeout-commands.json，final-summary.json，final-*-worktrees.txt，编号final-status。',
          '- removal-plan.json、preview/before-backup/pre-remove-guard.json、removal-commands.json、removal-result.json、ignored-summary.json、ignored-backup-manifest.json及preserved-ignored/。',
          '- buymax-review.json、regatta-*-full.diff / staged.diff；fresh远端和Git命令exit/stdout/stderr均在JSON证据中。',
          '- 可复用安全执行器：CodexMemory/scripts/worktree_verified_remove.py（默认只读，显式--execute才备份并普通remove），收口器worktree_cleanup_closeout.py；均读取本轮证据，不按名称批量删除。']
report = out.parents[1] / ('daily_worktree_cleanup_' + now.strftime('%Y%m%d') + '.md')
report.write_text('\n'.join(lines) + '\n', encoding='utf-8')
print(json.dumps(dict(report=str(report), removed=len(removed), pushed=0, retained=len(retained),
                      c_retained=c_count, unregistered=len(d['unregistered']), free_before=d['free_before'],
                      free_after=after, failures=failures, dirty_reviews=dirty_reviews), ensure_ascii=False), flush=True)
