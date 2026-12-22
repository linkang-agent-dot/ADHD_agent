# -*- coding: utf-8 -*-
"""校验 segments/P*.json：能解析、字段齐、beats 首尾相接覆盖整段、split 合计 100、用词在允许范围内、缩略图帧在不在。
用法: python validate.py        退出码 1 = 有问题
"""
import json, glob, os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
FRAMES = r"D:\KB_录屏过程稿\X3\深空脚本拆解库_20261112"
SPLIT = {"互动", "拉扯衣服", "亲密接触", "过场黑场", "空镜和黑场", "音声和卡面"}
WHO = {"他", "她", "玩家", "两人", "镜头"}
ROLE = ("建立关系", "升温", "推进到身体", "推进", "落点", "过场")
TAGS = {"互动", "脱衣", "亲密", "档位", "落点", "首互动", "互动点"}
bad = 0
for f in sorted(glob.glob(os.path.join(HERE, "segments", "P*.json")), key=lambda x: int(re.findall(r"P(\d+)", x)[-1])):
    n = os.path.basename(f); errs = []
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as ex:
        print(f"✗ {n}: 解析失败 {ex}"); bad += 1; continue
    for k in ("p", "title", "dur", "scene", "tags", "split", "note", "beats"):
        if k not in d: errs.append(f"缺字段 {k}")
    if not errs:
        miss = TAGS - set(d["tags"]); errs += [f"tags 缺 {m}" for m in miss]
        if sum(v for _, v in d["split"]) != 100: errs.append(f"split 合计 {sum(v for _, v in d['split'])}")
        errs += [f"split 名称不在允许范围：{k}" for k, _ in d["split"] if k not in SPLIT]
        if d["tags"].get("档位") not in ("中低", "中", "高"): errs.append(f"档位={d['tags'].get('档位')}")
        prev = 0
        for i, b in enumerate(d["beats"], 1):
            if len(b) != 9: errs.append(f"第{i}拍字段数 {len(b)}"); continue
            if b[0] != prev: errs.append(f"第{i}拍起点 {b[0]} 不接上一拍 {prev}")
            if b[1] <= b[0]: errs.append(f"第{i}拍止点不大于起点")
            if b[2] not in WHO: errs.append(f"第{i}拍谁主动={b[2]}")
            if not b[7].startswith(ROLE): errs.append(f"第{i}拍作用={b[7]}")
            prev = b[1]
        if abs(prev - d["dur"]) > 2: errs.append(f"最后一拍止于 {prev}，整段 {d['dur']}")
        fd = os.path.join(FRAMES, f"P{d['p']}", "f")
        if not os.path.isdir(fd) or not os.listdir(fd): errs.append("缺两秒一帧的缩略图目录 f")
    print(("✗ " if errs else "✓ ") + n + (f"：{'；'.join(errs)}" if errs else f"  {len(d['beats'])} 拍"))
    bad += bool(errs)
sys.exit(1 if bad else 0)
