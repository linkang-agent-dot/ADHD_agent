# -*- coding: utf-8 -*-
"""dev 本地服 3080：到期后续开 8 个 1 天实例（同 cfg，各 1440 分钟），幂等可重跑。

背景（e9 11-12 实查）：本地服时间 = 真实时间 + 约 13h13m（GMSetServerTimeOffset 持久化）。
这 8 个实例服务器时间 11-13 14:35:32 UTC 到期 ⇒ 真实北京时间 11-13 约 09:22（不是交接里写的 22:35）。

每个 cfg 的处理：
  - Print 查不到实例            → GMAddServerActivityByCfgId <cfg> 1440
  - 有实例且全部已过期（end<=服务器现在）→ GMRemoveServerActivityByCfgId <cfg> 再 Add
  - 有实例还在跑                 → 跳过（不叠实例）
顺序：100653 在 103911 前面（103911 是 100653 的内嵌子活动）。
用法：python renew_1day_actv.py [--dry-run]
日志：同目录 renew_log_<日期>.txt（计划任务的唯一输出）
"""
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

GM = r'C:\ADHD_agent\KB\方法论\tools\x3_gm.py'
STATUS = r'C:\ADHD_agent\KB\方法论\tools\x3_local_actv_status.py'
SID = '3080'
UID = '32448'
CFGS = [103015, 102815, 101358, 101841, 100653, 103911, 106150, 106151]
MINUTES = 1440
HERE = Path(__file__).resolve().parent
LOG = HERE / ('renew_log_%s.txt' % datetime.now().strftime('%Y%m%d'))
DRY = '--dry-run' in sys.argv


def log(s):
    line = '%s %s' % (datetime.now().strftime('%m-%d %H:%M:%S'), s)
    print(line)
    with open(LOG, 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def gm(cmd, wait=8):
    r = subprocess.run([sys.executable, GM, '--sid', SID, '--wait', str(wait), '!gm @%s %s' % (UID, cmd)],
                       capture_output=True, timeout=120)
    return r.stdout.decode('utf-8', 'replace')


def server_now():
    out = gm('GMGetServerTime')
    m = re.search(r'CurServerTime:\s*(\d{4})-(\d\d)-(\d\d)/(\d\d):(\d\d):(\d\d)', out)
    if not m:
        return None, out
    return datetime(*map(int, m.groups()), tzinfo=timezone.utc), out


def instances(cfg):
    out = gm('GMPrintServerActivityByCfgId %d' % cfg)
    res = []
    for m in re.finditer(r'id:(\d+) cfg:\d+ start:(\S+ \S+) end:(\d{4})/(\d\d)/(\d\d) (\d\d):(\d\d):(\d\d)', out):
        end = datetime(*map(int, m.groups()[2:]), tzinfo=timezone.utc)
        res.append((m.group(1), end))
    # 1017012 = no server activity found：过期实例会被服务器自动清掉，等同「没有实例」→ 直接 Add
    # （11-13 09:35 首跑把它当 Print 失败，8 个全没续开）
    ok = 'errCode=0' in out or 'errCode=1017012' in out
    return ok, res, out


def main():
    log('==== 续开开始 dry=%s' % DRY)
    now, raw = server_now()
    if now is None:
        log('!! 取不到服务器时间，服可能没起，中止。原文: %s' % raw.strip()[-300:])
        return 2
    log('服务器时间 %s UTC' % now.strftime('%m-%d %H:%M:%S'))
    bad = 0
    for cfg in CFGS:
        ok, ins, out = instances(cfg)
        if not ok:
            log('!! %d Print 失败: %s' % (cfg, out.strip()[-200:]))
            bad += 1
            continue
        live = [i for i in ins if i[1] > now]
        if live:
            log('%d 还在跑(到 %s UTC)，跳过' % (cfg, live[0][1].strftime('%m-%d %H:%M')))
            continue
        if ins:
            log('%d 有 %d 个已过期实例，先移除' % (cfg, len(ins)))
            if not DRY:
                r = gm('GMRemoveServerActivityByCfgId %d' % cfg)
                log('   remove => %s' % ' '.join(r.split())[-160:])
        if DRY:
            log('%d [dry] 将 Add %d 分钟' % (cfg, MINUTES))
            continue
        r = gm('GMAddServerActivityByCfgId %d %d' % (cfg, MINUTES))
        flat = ' '.join(r.split())
        good = 'errCode=0' in r
        bad += 0 if good else 1
        log('%d add => %s' % (cfg, flat[flat.find('errCode'):][:200] if 'errCode' in flat else flat[-200:]))
    st = subprocess.run([sys.executable, STATUS, '--sid', SID] + [str(c) for c in CFGS],
                        capture_output=True, timeout=600).stdout.decode('utf-8', 'replace')
    log('复核:\n' + st)
    log('==== 结束 失败数=%d' % bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
