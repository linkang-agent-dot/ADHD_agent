# -*- coding: utf-8 -*-
"""校验 detail/P*.json（第二轮细时间轴）。用法: python validate_detail.py [P1 P2 ...]   退出码 1 = 有问题"""
import json, glob, os, sys, re

HERE = os.path.dirname(os.path.abspath(__file__))
CAT = {"开场", "接触", "升温", "脱衣拉扯", "落点", "过场"}
SHOT = {"特写", "近景", "中景", "全景", "远景"}
WHO = {"他", "她", "玩家", "两人", "镜头"}
BY = {"他", "她", "两人", "无"}
QT = {"点", "滑", "长按", "气泡", "选项", "连打"}
TOP = ("p", "ticks", "first_contact", "first_qte", "camera", "borrow", "swap", "doubt")
TK = ("t0", "t1", "cat", "shot", "cam", "who", "act", "contact", "line", "line_by", "qte", "pause", "heat")
want = set(a.upper() for a in sys.argv[1:])
bad = 0
files = sorted(glob.glob(os.path.join(HERE, "detail", "P*.json")), key=lambda x: int(re.findall(r"P(\d+)", x)[-1]))
for f in files:
    n = os.path.basename(f)[:-5]
    if want and n.upper() not in want:
        continue
    errs = []
    try:
        d = json.load(open(f, encoding="utf-8"))
    except Exception as ex:
        print(f"✗ {n}: 解析失败 {ex}"); bad += 1; continue
    errs += [f"缺 {k}" for k in TOP if k not in d]
    seg = json.load(open(os.path.join(HERE, "segments", f"P{d.get('p')}.json"), encoding="utf-8"))
    prev, nq = 0, 0
    for i, t in enumerate(d.get("ticks", []), 1):
        miss = [k for k in TK if k not in t]
        if miss: errs.append(f"第{i}拍缺 {miss}"); continue
        if t["t0"] != prev: errs.append(f"第{i}拍起点 {t['t0']} 不接 {prev}")
        if t["t1"] <= t["t0"]: errs.append(f"第{i}拍止点≤起点")
        if t["cat"] not in CAT: errs.append(f"第{i}拍 cat={t['cat']}")
        if t["shot"] not in SHOT: errs.append(f"第{i}拍 shot={t['shot']}")
        if t["who"] not in WHO: errs.append(f"第{i}拍 who={t['who']}")
        if t["line_by"] not in BY: errs.append(f"第{i}拍 line_by={t['line_by']}")
        c = t["contact"]
        if not isinstance(c, dict) or c.get("lv") not in (0, 1, 2, 3) or "part" not in c: errs.append(f"第{i}拍 contact={c}")
        elif c["lv"] > 0 and not c["part"]: errs.append(f"第{i}拍 lv>0 但 part 空")
        if not isinstance(t["line"], (int, float)) or t["line"] < 0 or t["line"] > t["t1"] - t["t0"] + 1: errs.append(f"第{i}拍 line={t['line']}")
        for q in t["qte"]:
            nq += 1
            if q.get("type") not in QT: errs.append(f"第{i}拍 qte type={q.get('type')}")
            if not (t["t0"] <= q.get("t", -1) <= t["t1"]): errs.append(f"第{i}拍 qte t={q.get('t')} 不在 {t['t0']}–{t['t1']}")
        prev = t["t1"]
    if abs(prev - seg["dur"]) > 2: errs.append(f"止于 {prev}，整段 {seg['dur']}")
    if not d.get("camera") or not d.get("borrow"): errs.append("camera/borrow 空")
    fc = d.get("first_contact")
    if fc is not None and not any(t["contact"]["lv"] > 0 and t["t0"] <= fc <= t["t1"] for t in d.get("ticks", []) if isinstance(t.get("contact"), dict)):
        errs.append(f"first_contact={fc} 不落在 lv≥1 的拍里")
    print(("✗ " if errs else "✓ ") + n + (f"：{'；'.join(errs[:8])}" if errs else f"  {len(d['ticks'])} 拍 · 互动 {nq} 个"))
    bad += bool(errs)
sys.exit(1 if bad else 0)
