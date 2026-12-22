# -*- coding: utf-8 -*-
"""X3 新表 / 改表后，把导表产物「只挑指定表」同步进 worktree 的 client（不碰其他表）。

前提：已在 <repo>/gdconfig/Tools/table_exporter 跑过 `python ExportTable.py`（产物在 <repo>/gdconfig/temp_dev）。
做的事：
  1. TableProtoGen --only_gen 生成到临时假 client（不碰主仓、不读 local.json/env.json）
  2. 自检：抽几张现有表的 CfgProtos C# 与仓内逐字比对（不一致 = 工具版本不对，直接退出）
  3. 只拷指定表的 CfgProtos/*.cs、Res/Config/Proto/*.proto、Res/Config/ProtoGen/*.bytes；新文件按同目录现有 .meta 生成新 guid
  4. AllTableDataMd5.txt 只更新/追加这些表的行（分支上别的表 bytes 可能本来就和 tsv 不同步，别顺手带进去）

用法：
  python x3_cfgproto_sync_tables.py <repo根> <表名前缀或表名>...  [--bytes-only 表名...]
  例：python x3_cfgproto_sync_tables.py C:\\x3p-wt-regatta ActvGuildRegatta --bytes-only ActvOnline RankCfg
  - 位置参数按「前缀」匹配（ActvGuildRegatta 会匹配 ActvGuildRegatta*）
  - --bytes-only：只同步 bytes + md5（表结构没变、只改了数据行的表）

来源：2026-10-08 公会远航赛（ActvType=93）开发时沉淀。
"""
import argparse
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import uuid

CHECK_TABLES = ['ActvBountyTask', 'ActvOnline', 'CustomMessage']


def new_meta(template_meta, dst):
    if os.path.exists(dst + '.meta'):
        return
    tpl = io.open(template_meta, encoding='utf-8', newline='').read()
    io.open(dst + '.meta', 'w', encoding='utf-8', newline='').write(
        re.sub(r'^guid: \w+', 'guid: ' + uuid.uuid4().hex, tpl, count=1, flags=re.M))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('repo')
    ap.add_argument('prefixes', nargs='*')
    ap.add_argument('--bytes-only', nargs='*', default=[])
    a = ap.parse_args()

    repo = os.path.abspath(a.repo)
    temp_dev = os.path.join(repo, 'gdconfig', 'temp_dev')
    exe = os.path.join(repo, 'gdconfig', 'Tools', 'table_exporter', 'protogen-csharp', 'win', 'TableProtoGen.exe')
    client = os.path.join(repo, 'client')
    cfg_dir = 'Assets/Scripts/CSShared/Common/Cfg/CfgProtos'

    if not os.path.isdir(os.path.join(temp_dev, 'ProtoGen')):
        sys.exit('[FAIL] 先跑 ExportTable.py：找不到 %s' % temp_dev)

    fake = tempfile.mkdtemp(prefix='x3fakeclient_')
    os.makedirs(os.path.join(fake, 'Assets/Res/Config'))
    os.makedirs(os.path.join(fake, cfg_dir))
    for d in ('Proto', 'ProtoGen'):
        shutil.copytree(os.path.join(temp_dev, d), os.path.join(fake, 'Assets/Res/Config', d))
    r = subprocess.run([exe, '--only_gen', 'True', '--client_path', fake], capture_output=True)
    if r.returncode != 0:
        sys.exit('[FAIL] TableProtoGen exit %d' % r.returncode)

    for t in CHECK_TABLES:
        a_ = os.path.join(fake, cfg_dir, t + '.cs')
        b_ = os.path.join(client, cfg_dir, t + '.cs')
        if os.path.exists(b_) and io.open(a_, encoding='utf-8').read().replace('\r\n', '\n') != io.open(b_, encoding='utf-8').read().replace('\r\n', '\n'):
            sys.exit('[FAIL] %s.cs 与仓内不一致：TableProtoGen 版本不对或仓内生成物过期，停止' % t)
    print('[OK] 工具版本自检通过')

    names = set()
    for p in a.prefixes:
        for f in glob.glob(os.path.join(fake, 'Assets/Res/Config/ProtoGen', p + '*.bytes')):
            names.add(os.path.basename(f)[:-6])
    full = sorted(names)
    bytes_only = sorted(set(a.bytes_only) - names)

    for n in full:
        for d, ext, tpl in ((cfg_dir, '.cs', 'ActvBountyTask.cs.meta'),
                            ('Assets/Res/Config/Proto', '.proto', 'ActvOnline.proto.meta'),
                            ('Assets/Res/Config/ProtoGen', '.bytes', 'ActvOnline.bytes.meta')):
            dst = os.path.join(client, d, n + ext)
            shutil.copyfile(os.path.join(fake, d, n + ext), dst)
            new_meta(os.path.join(client, d, tpl), dst)
        print('[OK] full  %s' % n)
    for n in bytes_only:
        shutil.copyfile(os.path.join(fake, 'Assets/Res/Config/ProtoGen', n + '.bytes'),
                        os.path.join(client, 'Assets/Res/Config/ProtoGen', n + '.bytes'))
        print('[OK] bytes %s' % n)

    md5_path = os.path.join(client, 'Assets/Res/Config/ProtoGen/AllTableDataMd5.txt')
    raw = io.open(md5_path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in raw else '\n'
    old = raw.splitlines()
    new = {l.split()[0]: l for l in io.open(os.path.join(fake, 'Assets/Res/Config/ProtoGen/AllTableDataMd5.txt'), encoding='utf-8').read().splitlines() if l.split()}
    want = {n + '.bytes' for n in full + bytes_only}
    have = set()
    out = []
    for l in old:
        k = l.split()[0] if l.split() else ''
        have.add(k)
        out.append(new[k] if k in want and k in new else l)
    out += [new[k] for k in sorted(want - have) if k in new]
    io.open(md5_path, 'w', encoding='utf-8', newline='').write(nl.join(out) + (nl if raw.endswith(nl) else ''))
    print('[OK] AllTableDataMd5.txt 只更新 %d 张表' % len(want))
    shutil.rmtree(fake, ignore_errors=True)


if __name__ == '__main__':
    main()
