# -*- coding: utf-8 -*-
"""查 X3 本地服上一组活动 cfgId 的开启状态（服务端内存，非配置文件）。

背景: 服务端**没有**「列出当前所有活动」的 GM。但 Roslyn 脚本控制台能直接读内存:
    !dump ModuleHelper.GetModule<ActivityMgr>().GetServerActivityByCfgId(<cfgId>)
本脚本把它批量化, 输出 开始/结束(UTC) + 实例ID + 状态, 供「开活动前先查」「开完复核」两步用。

用法:
    python x3_local_actv_status.py --sid 2610 102809 101035 102998
    X3_SID=2610 python x3_local_actv_status.py --file cfgs.txt   # 一行一个 cfgId, # 开头为注释
    python x3_local_actv_status.py --port 26610 102809 --wait 10

    2026-09-23 改：默认 GM 客户端 = 同目录 KB 通用版 x3_gm.py（按 --sid/--port/X3_SID 定端口）。
    旧版默认调 ~/x3_gm.py —— 那是作者自机私有副本，端口写死作者的服，别人跑会连到不存在/别人的服。
    ⇒ 目标服必须显式给：--sid / --port / 环境变量 X3_SID 三选一；或显式 --gm 指定自己的客户端（自负端口）。

判读:
    ✅ 在跑          实例存在且未结束
    ❌ 未开          GetServerActivityByCfgId 返回 null (可以开)
    ⚠️ 已结束/deleted 实例还在但已失效, 要换窗口得先 GMRemoveServerActivityByCfgId

配套: memory/reference_x3_local_server_truth.md
    - 开活动用 `!gm @<被测uid> GMAddServerActivityByCfgId <cfg> <分钟>`(用被测号当执行者, 避开海域坑)
    - ☠ errCode=10 "CreateNewServerActivity returned null (check OpenServerList/CloseServerList)"
      这条报错**会撒谎**: 服列表为空时, 真因多半是 ActvOnline 互斥列(col52/col53)被同组别的 cfg 占着
"""
import argparse
import io
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

# KB 通用版 GM 客户端（不再默认用 ~/x3_gm.py 私有副本）
DEFAULT_GM = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'x3_gm.py')
FIELDS = ('id', 'cfgId', 'startTime', 'endTime', 'deleted', 'activityTimeEnd')


def ts(ms):
    if not ms:
        return '-'
    return datetime.fromtimestamp(int(ms) / 1000, timezone.utc).strftime('%m-%d %H:%M')


def query(cfg, gm, wait, target=()):
    cmd = ('!dump ModuleHelper.GetModule<ActivityMgr>()'
           '.GetServerActivityByCfgId(%d)' % cfg)
    try:
        out = subprocess.run([sys.executable, gm] + list(target) + ['--wait', str(wait), cmd],
                             capture_output=True, timeout=wait * 8 + 30
                             ).stdout.decode('utf-8', 'replace')
    except subprocess.TimeoutExpired:
        return None
    if 'Play.ServerActivity' not in out:
        return None
    d = {}
    for k in FIELDS:
        m = re.search(r'"%s":\s*([^,\n]+)' % k, out)
        if m:
            d[k] = m.group(1).strip().rstrip(',')
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cfgs', nargs='*', type=int)
    ap.add_argument('--file', help='一行一个 cfgId 的文件(# 注释)')
    ap.add_argument('--gm', default=None,
                    help='GM 客户端路径（默认同目录 KB 通用版 x3_gm.py；显式给私有副本时由它自己定端口）')
    ap.add_argument('--sid', help='本地服号（Game 端口=23000+sid）；不给则读环境变量 X3_SID')
    ap.add_argument('--port', help='直接给脚本控制台端口')
    ap.add_argument('--wait', type=int, default=10)
    a = ap.parse_args()

    target = []
    if a.port:
        target = ['--port', str(a.port)]
    elif a.sid:
        target = ['--sid', str(a.sid)]
    elif os.environ.get('X3_SID'):
        target = []            # KB 版 x3_gm.py 自己读 X3_SID
    elif a.gm is None:
        ap.error('没指定目标服：给 --sid / --port 或设环境变量 X3_SID（不再默认连作者自机的服）')
    gm = a.gm or DEFAULT_GM

    cfgs = list(a.cfgs)
    if a.file:
        for ln in io.open(a.file, encoding='utf-8'):
            ln = ln.split('#')[0].strip()
            if ln.isdigit():
                cfgs.append(int(ln))
    if not cfgs:
        ap.error('至少给一个 cfgId')

    print('%-9s %-13s %-13s %-10s %s' % ('cfgId', '开始(UTC)', '结束(UTC)', '状态', '实例ID'))
    missing = []
    for c in cfgs:
        d = query(c, gm, a.wait, target)
        if d is None:
            print('%-9d %-13s %-13s %-10s %s' % (c, '-', '-', '未开', '(可以开)'))
            missing.append(c)
            continue
        flag = '在跑'
        if d.get('deleted') == 'true':
            flag = 'deleted'
        elif d.get('activityTimeEnd') == 'true':
            flag = '已结束'
        print('%-9d %-13s %-13s %-10s %s' % (
            c, ts(d.get('startTime')), ts(d.get('endTime')), flag, d.get('id', '?')))
    print('\n未开的 cfg: %s' % (missing if missing else '(无)'))


if __name__ == '__main__':
    main()
