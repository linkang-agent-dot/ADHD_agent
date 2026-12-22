"""主仓 C:\\x3-project 的 .git 夜间整理（计划任务 ClaudeRepoMaint 每天 03:30）。

为什么要有：主仓配了 gc.auto=0，多窗口频繁 fetch，.git 一天能新写 30G（2026-12-21：815 个 pack + 18.9G 零散对象，C 盘剩 5G）。
做什么（每步都不碰分支、工作区、索引）：
  1. 先拿 main_repo 独占锁（x3_agent_queue，不带 --paths）；有人占着就今晚跳过，绝不等、不抢。
  2. 有 index.lock / 10 分钟内有 fetch / 有 git 中间态 → 跳过。
  3. prune-packed：删掉已在包里的重复零散对象（不需要额外空间）。
  4. loose-objects：把零散对象打成包（每晚最多 5 万个），C 盘余量 ≥ 零散体积+3G 才做。
  5. prune --expire=14.days.ago：删两周前就没人引用的对象（git gc 的默认口径；会看所有分支、reflog、stash、各 worktree 的 HEAD 和索引）。
  6. incremental-repack：小包合并，C 盘余量 ≥ 12G 才做。
  7. 周日且 C 盘余量 ≥ 包总量+零散+5G：完整 git gc --prune=14.days.ago。
结果追加到 KB\\_自动流水\\磁盘清理\\主仓整理\\log.jsonl；失败或连续 3 晚被跳过时发钉钉（AI通知群）。
用法：python x3_repo_maint.py [--dry]
"""
import datetime as dt, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

REPO = r'C:\x3-project'
TOOLS = Path(__file__).resolve().parent
LOGD = Path(r'C:\ADHD_agent\KB\_自动流水\磁盘清理\主仓整理'); LOGD.mkdir(parents=True, exist_ok=True)
LOG = LOGD / 'log.jsonl'
WHO = 'repo_maint'
DRY = '--dry' in sys.argv
NOW = dt.datetime.now()
NOWIN = 0x08000000
GB = 2 ** 30


def git(*a, t=7200):
    r = subprocess.run(['git', '-C', REPO] + list(a), capture_output=True, timeout=t, creationflags=NOWIN)
    return r.returncode, r.stdout.decode('utf8', 'replace'), r.stderr.decode('utf8', 'replace')


def objs():
    _, o, _ = git('count-objects', '-v', t=600)
    d = dict(l.split(': ', 1) for l in o.splitlines() if ': ' in l)
    return dict(loose_gib=round(int(d.get('size', 0)) / 2 ** 20, 2), loose_n=int(d.get('count', 0)),
                packs=int(d.get('packs', 0)), pack_gib=round(int(d.get('size-pack', 0)) / 2 ** 20, 2),
                packable=int(d.get('prune-packable', 0)))


def free(d='C:'):
    return round(shutil.disk_usage(d + '/').free / GB, 1)


def queue(*a):
    r = subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'x3_agent_queue.py'), '--no-demo-sync'] + list(a),
                       capture_output=True, timeout=120, creationflags=NOWIN)
    return r.returncode, r.stdout.decode('utf8', 'replace')


def notify(text):
    try:
        md = LOGD / 'notify.md'
        md.write_text('# 主仓夜间整理\n\n' + text + '\n\n日志：' + str(LOG), encoding='utf8')
        subprocess.run([sys.executable, '-X', 'utf8', str(TOOLS / 'webhook_channel.py'), str(md),
                        '--title', '主仓夜间整理'], timeout=60, creationflags=NOWIN)
    except Exception:
        pass


def write(rec):
    with open(LOG, 'a', encoding='utf8') as f:
        f.write(json.dumps(rec, ensure_ascii=False) + '\n')


def recent_skips():
    try:
        rows = [json.loads(l) for l in LOG.read_text(encoding='utf8').splitlines()[-5:]]
    except Exception:
        return 0
    n = 0
    for r in reversed(rows):
        if r.get('result') != 'skip':
            break
        n += 1
    return n


def main():
    rec = dict(at=NOW.isoformat(sep=' ', timespec='seconds'), dry=DRY, before=objs(), free_before=free(), steps=[])
    gd = Path(REPO) / '.git'
    why = None
    if (gd / 'index.lock').exists():
        why = '主仓有 index.lock（有人正在操作）'
    elif any((gd / x).exists() for x in ('MERGE_HEAD', 'REBASE_HEAD', 'rebase-merge', 'rebase-apply', 'CHERRY_PICK_HEAD')):
        why = '主仓处于合并/变基中间态'
    elif (gd / 'FETCH_HEAD').exists() and time.time() - (gd / 'FETCH_HEAD').stat().st_mtime < 600:
        why = '10 分钟内有 fetch'
    got = False
    if not why:
        rc, o = queue('acquire', '--who', WHO, '--runtime', 'other', '--resource', 'main_repo', '--why', '夜间 .git 整理（不动分支和工作区）')
        got = rc == 0 and '"ok": true' in o
        if not got:
            m = re.search(r'"owner": "([^"]*)"', o)
            why = '主仓锁被占：' + (m.group(1) if m else o.strip()[-200:])
    if why:
        rec.update(result='skip', why=why)
        write(rec)
        if recent_skips() >= 3:
            notify('主仓夜间整理已连续 3 晚跳过，最近原因：%s。.git 零散 %.1fG / %d 个包，C 盘剩 %.1fG。' % (
                why, rec['before']['loose_gib'], rec['before']['packs'], rec['free_before']))
        print('SKIP', why)
        return
    try:
        def step(name, *a, need=None):
            if need is not None and free() < need:
                rec['steps'].append(dict(step=name, skipped='C 盘 %.1fG < 需要 %.1fG' % (free(), need)))
                return
            if DRY:
                rec['steps'].append(dict(step=name, dry=True))
                return
            t0 = time.time()
            rc, o, e = git(*a)
            rec['steps'].append(dict(step=name, rc=rc, sec=round(time.time() - t0), err=e.strip()[-300:] if rc else '', free_after=free()))
            if rc:
                raise RuntimeError('%s 失败：%s' % (name, e.strip()[-300:]))
        b = rec['before']
        step('prune-packed', 'prune-packed')
        step('loose-objects', '-c', 'maintenance.loose-objects.batchSize=50000', 'maintenance', 'run', '--task=loose-objects',
             need=b['loose_gib'] + 3)
        step('prune', 'prune', '--expire=14.days.ago')
        step('incremental-repack', 'maintenance', 'run', '--task=incremental-repack', need=12)
        if NOW.weekday() == 6:
            after = objs()
            step('gc', 'gc', '--prune=14.days.ago', need=after['pack_gib'] + after['loose_gib'] + 5)
        rec.update(result='ok')
    except Exception as ex:
        rec.update(result='fail', why=str(ex)[:400])
    finally:
        if got:
            queue('release', '--who', WHO, '--resource', 'main_repo', '--note', '夜间整理结束')
    rec.update(after=objs(), free_after=free())
    rec['saved_gib'] = round(rec['free_after'] - rec['free_before'], 1)
    write(rec)
    if rec['result'] == 'fail':
        notify('主仓夜间整理失败：%s。已释放主仓锁。' % rec['why'])
    print(json.dumps(rec, ensure_ascii=False))


if __name__ == '__main__':
    main()
