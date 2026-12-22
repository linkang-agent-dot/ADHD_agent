# -*- coding: utf-8 -*-
r"""把本地导表产物（temp_dev/ProtoGen）同步到本地服要读的【三份】ProtoGen，并只改 AllTableDataMd5.txt 对应的那几行。

为什么要这个工具（memory reference_x3_local_server_truth）：
  ExportTable.py 只写 <gdconfig>/temp_dev/ProtoGen/，平时靠 robot/CI 回写到客户端仓；
  本地改动不会自动过去。而且服务端那两份【是实体目录不是软链】，只拷 client 那份服务端永远吃不到。

  | 路径 | 谁读 |
  |---|---|
  | client/Assets/Res/Config/ProtoGen/ | Unity Editor（界面上看到的） |
  | server/GameServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen/ | GameServer（活动实例/绑定/旁挂） |
  | server/MapServer/bin/Debug/net8.0/Assets/Res/Config/ProtoGen/  | MapServer |

只同步「和目的地真的不一样」的表（按 md5 比），含 i18n/*.bytes。
AllTableDataMd5.txt **只改本次动过的那几行**——客户端仓常有别人在改这个文件，整份替换会冲掉别人的。

用法：
  python x3_sync_bytes_to_local.py [--src C:\x3-project\gdconfig\temp_dev\ProtoGen] [--dry-run]   # --src 默认即此
  （2026-09-23 默认仓已切 C:/x3-project；禁用老仓 C:/x3/gdconfig 及 gdcfg-* 传进来会被拒 exit2）
  python x3_sync_bytes_to_local.py --src ... --client C:\x3-project\client --server C:\x3-project\server

同步完热更或重启：
  python ~/x3_gm.py "!gm ReloadGameServer"     # 日志应出 ReloadAllLoadedCfgByFilenames: <表>.bytes -> N tables reloaded
  # 或 pwsh ~/x3_redeploy.ps1 -Sid 3080 -CenterId 65   （fresh 启动会 preload 全表，schema 变了必须重编）

2026-09-17 挖孔排行榜/头衔本地验证时固化。
"""
import argparse
import hashlib
import io
import os
import shutil
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import x3_repo_root as RR  # noqa: E402  共用仓根判定（拒老仓、gdconfig 自动回退仓根）

REL = 'Assets/Res/Config/ProtoGen'
DEFAULT_SRC = os.path.join(RR.DEFAULT_REPO, 'gdconfig', 'temp_dev', 'ProtoGen')


def md5(p):
    return hashlib.md5(io.open(p, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', default=DEFAULT_SRC, help='<x3-project 或其 worktree>/gdconfig/temp_dev/ProtoGen（默认 %(default)s）')
    ap.add_argument('--client', default=r'C:\x3-project\client')
    ap.add_argument('--server', default=r'C:\x3-project\server')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    src = a.src
    if RR.is_banned(src) or 'gdcfg-' in src.replace('\\', '/').lower():
        sys.exit('[x3_repo_root] 拒绝：%s 在已禁用的老仓/gdcfg-* worktree 下' % src)
    dsts = [
        os.path.join(a.client, *REL.split('/')),
        os.path.join(a.server, 'GameServer', 'bin', 'Debug', 'net8.0', *REL.split('/')),
        os.path.join(a.server, 'MapServer', 'bin', 'Debug', 'net8.0', *REL.split('/')),
    ]
    for d in dsts:
        if not os.path.isdir(d):
            sys.exit('目的地不存在（本地服没编过？）: %s' % d)

    cands = [f for f in sorted(os.listdir(src)) if f.endswith('.bytes')]
    i18n = os.path.join(src, 'i18n')
    if os.path.isdir(i18n):
        cands += ['i18n/' + f for f in sorted(os.listdir(i18n)) if f.endswith('.bytes')]

    todo = []
    for rel in cands:
        s = os.path.join(src, rel.replace('/', os.sep))
        d = os.path.join(dsts[0], rel.replace('/', os.sep))
        if (not os.path.exists(d)) or md5(s) != md5(d):
            todo.append(rel)

    if not todo:
        print('三份已是最新，无需同步。')
        return

    print('需要同步 %d 个 bytes：' % len(todo))
    for r in todo:
        print('  ' + r)
    if a.dry_run:
        print('[dry-run] 未写盘')
        return

    n = 0
    for rel in todo:
        s = os.path.join(src, rel.replace('/', os.sep))
        for base in dsts:
            d = os.path.join(base, rel.replace('/', os.sep))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
            n += 1
    print('[OK] 拷贝 %d 次（%d 表 x %d 目的地）' % (n, len(todo), len(dsts)))

    md5file = os.path.join(src, 'AllTableDataMd5.txt')
    if not os.path.exists(md5file):
        print('  [warn] 源无 AllTableDataMd5.txt，跳过 md5 清单同步')
        return
    src_md5 = {}
    for ln in io.open(md5file, encoding='utf-8'):
        if ' : ' in ln:
            k, v = ln.rstrip('\n').split(' : ', 1)
            src_md5[k.strip()] = v.strip()

    keys = set(os.path.basename(r) for r in todo)
    for base in dsts:
        f = os.path.join(base, 'AllTableDataMd5.txt')
        if not os.path.exists(f):
            print('  [skip] 无 %s' % f)
            continue
        lines = io.open(f, encoding='utf-8', newline='').read().split('\n')
        hit = 0
        for i, ln in enumerate(lines):
            if ' : ' not in ln:
                continue
            k = ln.split(' : ', 1)[0].strip()
            if k in keys and k in src_md5 and src_md5[k] != ln.split(' : ', 1)[1].strip():
                lines[i] = '%s : %s' % (k, src_md5[k])
                hit += 1
        io.open(f, 'w', encoding='utf-8', newline='').write('\n'.join(lines))
        print('  %-70s 更新 %d 行' % (f, hit))


if __name__ == '__main__':
    main()
