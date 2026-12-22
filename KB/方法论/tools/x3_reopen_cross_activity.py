# -*- coding: utf-8 -*-
r"""X3 本地服「跨服榜活动重开」四步机——一条命令跑完 + 从日志复验（通用版，服号靠参数）。

## 为什么要这个（2026-09-18 挖孔 108501 实战）
挂了跨服榜的单服活动（`ActvOnline.CrossServerRank=1`，如挖孔 ActvType=85），
**实体在 GameServer、台账在 Center，两边各持一份**。手敲重开有两个高频翻车点：

  1. GameServer 侧 `GMRemoveServerActivityByCfgId` 回 `GMTakedownServerActivity ... removed 1/1`
     看着像已经删干净，但 Center 的记录还在 → 紧接着 Add 必吃
     `errCode=10 already exist active activity id=... remove it first`。
     很容易误诊成「删没成功」跑去查配置。**必须再补一刀 Center 侧 Remove。**
  2. GameServer 的 telnet 控制台**经常一个字都不回**（Center 侧回包正常）。
     别拿「控制台空回」当命令失败——真返回要去日志里 grep
     `PrintServerActivityByCfgId <cfgId> finished`。

所以固定四步：GameServer Remove -> Center Remove -> Center Add -> GMPrint 复验（读日志）。
复验口径 = **实例 id 变了**，不是 `count=1`（旧实例也是 count=1，看 count 永远绿）。

## 代价（跑之前想清楚）
重开 = 新实例 = **进度和榜全清**。只想延长窗口、不想清进度的，别用这个，去调服务器时间
（`GMSetServerTimeOffset`，见 memory reference_x3_local_server_truth）。

## 用法
    python x3_reopen_cross_activity.py --sid 3080 --csid 65 --player 30978 --actv 108501 --minutes 20160
    python x3_reopen_cross_activity.py --sid 3080 --csid 65 --player 30978 --actv 108501 --days 14
    # 只复验当前实例、不动它：
    python x3_reopen_cross_activity.py --sid 3080 --player 30978 --actv 108501 --print-only
    # 日志目录非默认时显式给（默认按 --repo 猜 <repo>/server/GameServer/bin/Debug/net8.0/logs）：
    python x3_reopen_cross_activity.py ... --log-dir "C:\path\to\logs"

依赖同目录 `x3_gm.py`（telnet 分包协议在那边，别自己重写）。
"""
import argparse
import datetime
import glob
import io
import os
import re
import sys
import time

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import x3_gm  # noqa: E402  (同目录，只用它的 send_cmds + 端口算法)

BASE = 23000


def gm(port, cmd, wait=10.0):
    """发一条 GM，返回控制台回包（可能是空串——GameServer 侧常态）。"""
    out = x3_gm.send_cmds([cmd], wait=wait, port=port)
    return out or ''


def find_log(log_dir, sid):
    """挑当天（按 mtime 最新）那份 game-<sid>.*.log，排除 bi.log。"""
    pats = [os.path.join(log_dir, 'game-%s.*.log' % sid),
            os.path.join(log_dir, 'game-%s*.log' % sid)]
    cands = []
    for p in pats:
        cands += [f for f in glob.glob(p) if not f.endswith('.bi.log')]
        if cands:
            break
    if not cands:
        return None
    return max(set(cands), key=os.path.getmtime)


def tail_text(path, nbytes=4 * 1024 * 1024):
    f = io.open(path, 'rb')
    f.seek(0, 2)
    sz = f.tell()
    f.seek(max(0, sz - nbytes))
    return f.read().decode('utf-8', 'replace')


def read_instances(log, actv):
    """从日志里取最后一次 GMPrint 的结果，返回 (raw, [instance_id, ...])。"""
    d = tail_text(log)
    ms = list(re.finditer(r'PrintServerActivityByCfgId %d finished\. info:' % actv, d))
    if not ms:
        return '', []
    raw = d[ms[-1].end():ms[-1].end() + 2000]
    # 日志是追加写的，Print 结果后面紧跟别的线程刷屏 -> 只留「count= 那行 + 紧随的 id: 行」
    keep = []
    for ln in raw.splitlines():
        t = ln.strip()
        if not t and not keep:
            continue                # info: 后面第一段常是空行
        if not keep:
            keep.append(t)          # cfgId=..., count=N 那行
            continue
        if re.match(r'id:\d+\s+cfg:', t):
            keep.append(t)
        else:
            break
    seg = '\n'.join(keep)
    ids = re.findall(r'id:(\d+)\s+cfg:%d' % actv, seg)
    return seg.strip(), ids


def gmprint(port_game, log, actv, player, wait=12.0):
    """发 GMPrint 并从日志读回结果（控制台不可靠）。"""
    gm(port_game, '!gm @%s GMPrintServerActivityByCfgId %d' % (player, actv), wait=wait)
    time.sleep(1.5)
    return read_instances(log, actv)


def main():
    ap = argparse.ArgumentParser(description='X3 本地服跨服榜活动重开四步机')
    ap.add_argument('--sid', required=True, help='GameServer 服号（端口 23000+sid）')
    ap.add_argument('--csid', help='Center 服号（端口 23000+csid）；--print-only 时可省')
    ap.add_argument('--player', required=True, help='该服任一已登录玩家 uid（GMPrint/Remove 是玩家级）')
    ap.add_argument('--actv', type=int, required=True, help='ActvOnline cfgId')
    ap.add_argument('--minutes', type=int, default=0, help='新窗口时长（分钟）')
    ap.add_argument('--days', type=int, default=0, help='新窗口时长（天，与 --minutes 叠加）')
    ap.add_argument('--print-only', action='store_true', help='只复验当前实例，不删不开')
    ap.add_argument('--repo', default=r'C:\x3-project', help='x3 代码仓根（用于猜日志目录）')
    ap.add_argument('--log-dir', help='日志目录（给了就不猜）')
    ap.add_argument('--wait', type=float, default=10.0, help='每条 GM 的等包秒数')
    a = ap.parse_args()

    port_game = BASE + int(a.sid)
    log_dir = a.log_dir or os.path.join(a.repo, 'server', 'GameServer', 'bin', 'Debug', 'net8.0', 'logs')
    log = find_log(log_dir, a.sid)
    if not log:
        print('[!] 日志目录里没找到 game-%s.*.log：%s' % (a.sid, log_dir))
        print('    日志不在 server/logs/ 而在构建产物目录；起自隔离目录时要显式 --log-dir。')
        return 2
    print('# 日志 %s' % log)

    seg, before = gmprint(port_game, log, a.actv, a.player, wait=a.wait)
    print('\n== 当前实例 ==')
    print(seg or '(GMPrint 在日志里没留痕：uid 不存在会报 errCode=1001005 LoadPlayerFail，先让该号登录一次)')
    if a.print_only:
        return 0

    minutes = a.minutes + a.days * 1440
    if minutes <= 0:
        print('[!] 要重开必须给 --minutes 或 --days（跨服活动 GMAdd 给 0 会按配置时长，常不是你要的）')
        return 2
    if not a.csid:
        print('[!] 重开要走 Center，必须给 --csid')
        return 2
    port_center = BASE + int(a.csid)

    print('\n== 步1/4 GameServer 侧删实体 ==')
    print(gm(port_game, '!gm @%s GMRemoveServerActivityByCfgId %d' % (a.player, a.actv), wait=a.wait).strip()
          or '(控制台空回；去日志看 GMTakedownServerActivity ... removed N/N)')

    print('\n== 步2/4 Center 侧删台账（最易漏的一步）==')
    r2 = gm(port_center, '!gm GMRemoveCrossServerActivityByCfgId %d' % a.actv, wait=a.wait)
    print(r2.strip())

    print('\n== 步3/4 Center 侧重开 %d 分钟 ==' % minutes)
    r3 = gm(port_center, '!gm GMAddCrossServerActivityByCfgId %d %d %s' % (a.actv, minutes, a.sid), wait=a.wait)
    print(r3.strip())
    if 'errCode=10' in r3 and 'already exist' in r3:
        print('\n[!] 仍报 already exist ⇒ 步2 没真删掉。去 Center 日志看 RemoveCrossServerActivity 的回执，')
        print('    别去查配置——这是台账残留，不是配置问题。')
        return 1
    if 'errCode=0' not in r3:
        print('\n[!] 重开没回 errCode=0，停在这里别继续。')
        return 1

    print('\n== 步4/4 复验（口径 = 实例 id 变了，不是 count=1）==')
    time.sleep(2)
    seg2, after = gmprint(port_game, log, a.actv, a.player, wait=a.wait)
    print(seg2 or '(没读到 GMPrint 结果)')
    if after and after != before:
        print('\n[OK] 实例已换：%s -> %s' % (','.join(before) or '(无)', ','.join(after)))
        print('     ⚠️ 进度和榜随旧实例全清；局内看到的数值仍是本地 ProtoGen 那份，')
        print('        配置改动要先 导表->拷 bytes->ReloadGameServer 才生效。')
        return 0
    print('\n[!] 实例 id 没变（before=%s after=%s）：可能 GMPrint 结果被日志滚掉，或新实例落在别的海域。'
          % (before, after))
    return 1


if __name__ == '__main__':
    sys.exit(main())
