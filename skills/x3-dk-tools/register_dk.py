#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""X3 DK 注册器：拷图 + 生成 meta + 注册**三处** + 自校验，一条命令做完。

为什么要这个脚本：本目录其余都是 check/audit（只体检不落地），注册一直靠手写脚本，
每次重踩同样几个坑。2026-08-10 限时抢购实测走通后固化。

★DK 注册是**三处**，缺一不可（reference_x3_client_resources）：
  1. Assets/Editor/Config/DisplayKey/Display_<组>.asset   编辑源；缺了 Ctrl+T 全量重生成会清掉该 DK
  2. Assets/Res/Config/DisplayKey/Path_<组>.asset         运行时映射；缺了运行时找不到资源
  3. Assets/Editor/Config/tableResInfo.txt                **master**；缺了 DK 悬空、运行时不生效

★两个文件用**两种不同排序**，混了就炸（这是最容易踩的）：
  - Path_*.asset      → OrdinalIgnoreCase (`key=str.lower`)。Unity 编辑器反序列化要求 keys 单调，
                        遇到第一个乱序条目就把后面**全部静默丢弃**（不报错）。
  - tableResInfo.txt  → **纯 ordinal**（码点序，大写全排小写前）。按 lower() 重排会重写整个文件
                        （实测 3738 增/3736 删 = 动了所有人的行）；必须 bisect.insort 纯插入。

★其它硬约束：
  - Path 的 keys[] 与 values[] **按下标平行**，不是靠 values 里的 key 字段 → 动前先断言平行。
  - .meta 抄同目录现成 sprite 的（保住 Sprite(2D and UI)/压缩设置），但 `guid:`/`spriteID:` 必须换新 uuid4。
  - **不碰 PathAssetList.asset**：`displayKeyTotal` 是全局字段，工作区有别人 Path_* 在途改动时提交＝替他拍板。

用法（JSON 清单驱动）：
    python register_dk.py plan.json [--client C:\\x3-project\\client] [--group Activity] [--dry-run]

plan.json:
[
  {"src": "D:/out/img_Activity_xxx_icon.png",
   "dst": "Assets/Res/UI/Spirits/ActivityImg/img_Activity_xxx_icon.png",
   "meta_from": "Assets/Res/UI/Spirits/ActivityImg/img_Activity_circus_box_icon.png.meta",
   "desc": "马戏节限时抢购"}
]
  - DK key = dst 文件名去 .png，注册名 = "DK_" + key
  - src 省略则只注册（图已在库里）
"""
import argparse
import bisect
import io
import json
import os
import re
import shutil
import sys
import uuid

NL = chr(10)
BS = chr(92)


def rd(p):
    return io.open(p, encoding='utf-8', newline='').read()


def wr(p, s):
    tmp = p + '.tmp'
    io.open(tmp, 'w', encoding='utf-8', newline='').write(s)
    os.replace(tmp, p)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('plan')
    ap.add_argument('--client', default=r'C:\x3-project\client')
    ap.add_argument('--group', default='Activity', help='DK 组名（Activity/Item/Video/...）')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    C = a.client
    DISPLAY = os.path.join(C, r'Assets\Editor\Config\DisplayKey\Display_%s.asset' % a.group)
    PATH = os.path.join(C, r'Assets\Res\Config\DisplayKey\Path_%s.asset' % a.group)
    RESINFO = os.path.join(C, r'Assets\Editor\Config\tableResInfo.txt')
    for f in (DISPLAY, PATH, RESINFO):
        if not os.path.exists(f):
            sys.exit('BLOCK: 缺注册文件 %s' % f)

    plan = json.loads(rd(a.plan))
    log = []
    guids = {}

    # ---------- 1) 拷图 + meta ----------
    for it in plan:
        dst_rel = it['dst'].replace('/', BS)
        dst = os.path.join(C, dst_rel)
        key = os.path.basename(dst_rel)
        key = key[:-4] if key.lower().endswith('.png') else key
        if it.get('src'):
            if not os.path.exists(it['src']):
                sys.exit('BLOCK: 源图不存在 %s' % it['src'])
            if not a.dry_run:
                shutil.copy2(it['src'], dst)
            log.append('  拷图 -> %s' % it['dst'])
        if not os.path.exists(dst) and not a.dry_run:
            sys.exit('BLOCK: 目标图不存在且未给 src: %s' % dst)
        mp = dst + '.meta'
        if os.path.exists(mp):
            guids[key] = re.search(r'^guid: ([0-9a-f]{32})', rd(mp), re.M).group(1)
            log.append('  meta 已存在，复用 guid=%s' % guids[key])
        else:
            t = rd(os.path.join(C, it['meta_from'].replace('/', BS)))
            g = uuid.uuid4().hex
            t2 = re.sub(r'^guid: [0-9a-f]{32}', 'guid: ' + g, t, count=1, flags=re.M)
            t2 = re.sub(r'spriteID: [0-9a-f]{32}', 'spriteID: ' + uuid.uuid4().hex, t2)
            if t2 == t:
                sys.exit('BLOCK: meta 模板里没找到可替换的 guid: %s' % it['meta_from'])
            if not a.dry_run:
                wr(mp, t2)
            guids[key] = g
            log.append('  新建 meta guid=%s' % g)
        it['_key'] = key

    # ---------- 2) Path_*.asset：同锚平行 + lower() 排序 ----------
    txt = rd(PATH)
    lines = txt.split(NL)
    vi = next(i for i, l in enumerate(lines) if l.strip() == 'values:')
    keys = [l.strip()[2:] for l in lines[:vi] if l.strip().startswith('- DK_')]
    vkeys = re.findall(r'^\s+- key: (DK_\S+)\s*$', txt, re.M)
    if keys != vkeys:
        sys.exit('BLOCK: Path 现有 keys/values 不平行(%d vs %d)，先修再动' % (len(keys), len(vkeys)))
    log.append(NL + 'Path 现有 %d 条，平行 ✅' % len(keys))
    kv = dict(re.findall(r'^\s+- key: (DK_\S+)\s*\n\s+objPath: (.+?)\s*$', txt, re.M))
    new = []
    for it in plan:
        dk = 'DK_' + it['_key']
        if dk in keys:
            log.append('  ⚠️ Path 已有 %s，跳过' % dk)
            continue
        kv[dk] = it['dst'].replace(BS, '/')
        new.append(dk)
    if new:
        allk = sorted(keys + new, key=str.lower)          # ★Path 用 lower()
        head = [l for l in lines[:vi] if not l.strip().startswith('- DK_')]
        out = head + ['    - ' + k for k in allk] + ['    values:'] + \
            sum([['    - key: ' + k, '      objPath: ' + kv[k]] for k in allk], [])
        if not a.dry_run:
            wr(PATH, NL.join(out) + (NL if txt.endswith(NL) else ''))
            t2 = rd(PATH)
            l2 = t2.split(NL)
            v2i = next(i for i, l in enumerate(l2) if l.strip() == 'values:')
            k2 = [l.strip()[2:] for l in l2[:v2i] if l.strip().startswith('- DK_')]
            vv2 = re.findall(r'^\s+- key: (DK_\S+)\s*$', t2, re.M)
            if not (k2 == vv2 and k2 == sorted(k2, key=str.lower) and len(k2) == len(keys) + len(new)):
                sys.exit('BLOCK: Path 写入后校验失败（平行/单调/条目数）')
        log.append('  Path 追加 %d 条 → %d ✅（平行+OrdinalIgnoreCase单调已复验）' % (len(new), len(keys) + len(new)))

    # ---------- 3) Display_*.asset：末尾追加 ----------
    dtxt = rd(DISPLAY)
    m = re.search(r'^(\s+)- key: ', dtxt, re.M)
    ind = m.group(1) if m else '  '
    blk = ''
    for it in plan:
        k = it['_key']
        if re.search(r'^\s+- key: %s\s*$' % re.escape(k), dtxt, re.M):
            log.append('  ⚠️ Display 已有 %s，跳过' % k)
            continue
        blk += '%s- key: %s%s%s  type: %s%s%s  desc: %s%s%s  guid: %s%s%s  exportCode: 0%s' % (
            ind, k, NL, ind, a.group, NL, ind, it.get('desc', ''), NL, ind, guids[k], NL, ind, NL)
    if blk and not a.dry_run:
        wr(DISPLAY, (dtxt if dtxt.endswith(NL) else dtxt + NL) + blk)
    if blk:
        log.append('Display 追加 ✅')

    # ---------- 4) tableResInfo.txt：★ordinal 纯插入 ----------
    rtxt = rd(RESINFO)
    sep = '\r\n' if '\r\n' in rtxt else NL
    body = [x for x in rtxt.replace('\r\n', NL).split(NL) if x.strip()]
    if body != sorted(body):
        sys.exit('BLOCK: tableResInfo 不是 ordinal 序，别自动插（人工确认）')
    before = set(body)
    addn = 0
    for it in plan:
        dk = 'DK_' + it['_key']
        if dk not in before:
            bisect.insort(body, dk)                        # ★ordinal，不是 lower()
            addn += 1
    if addn and not a.dry_run:
        wr(RESINFO, sep.join(body) + sep)
        after = set(x.strip() for x in rd(RESINFO).replace('\r\n', NL).split(NL))
        lost = before - after
        if lost:
            sys.exit('BLOCK: tableResInfo 丢了原有条目 %s' % list(lost)[:5])
    log.append('tableResInfo 追加 %d 条（ordinal 纯插入，零删除）✅' % addn)

    # ---------- 5) 三处终检 ----------
    log.append(NL + '=== 三处注册终检 ===')
    d2, p2, r2 = rd(DISPLAY), rd(PATH), rd(RESINFO).replace('\r\n', NL)
    ok = True
    for it in plan:
        k = it['_key']
        A = len(re.findall(r'^\s+- key: %s\s*$' % re.escape(k), d2, re.M))
        B = len(re.findall(r'^\s+- key: DK_%s\s*$' % re.escape(k), p2, re.M))
        Cc = len(re.findall(r'^DK_%s\s*$' % re.escape(k), r2, re.M))
        good = A == 1 and B == 1 and Cc == 1
        ok = ok and good
        log.append('  %-46s Display=%d Path=%d tableResInfo=%d %s' % (k, A, B, Cc, '✅' if good else '🔴'))
    log.append(NL + '提醒：别提交 PathAssetList.asset；运行时验证走 DebugUtils'
                    ' `invoke --type TFW.DisplayKeyExtension --member ToDisplayKeyAssetPath --args DK_xxx`'
                    '（桥报 WinError 10061 只是 Editor 没开，不阻塞提交）')
    log.append('总判定: ' + ('PASS' if ok else 'FAIL'))
    sys.stdout.buffer.write((NL.join(log) + NL).encode('utf-8'))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
