#!/usr/bin/env python3
"""prefab 视觉交付自审：把「改完 prefab 直接交付、由人来挑错」变成机检 + 人判双轨。

**它不判好看不好看，只回答「有没有一眼能看出的低级问题」。**

为什么需要它 —— skill §1 步骤 5 那份「交付前自查清单」查的全是**结构正确性**
（状态节点 / 锚定 / 按钮组件 / 素材导入 / codegen 生效）。2026-09-22 猜酒杯窖藏窗一轮
迭代里用户逐条挑出的 8 个问题，那份清单**一条都捕获不到**：

    进度条用了绿色素材靠染色压不住 · 数字与单位名重叠 · 图标用了别的项目残留的手套
    · 两个图标长宽比差太多 · 顶部装饰图冗余 · 字号 22 在手机上读不出 · 零值态按钮照常高亮
    · 五行文字权重一样、没有唯一重点

前四条与最后一条能从 prefab 序列化值静态算出来，本脚本负责；其余靠渲染后人判（见 SKILL.md
§「视觉交付自审」的人判清单）。

用法:
    python check_prefab_visual.py <prefab路径或界面名> [--canvas 1080x1920] [--min-font 24]
    python check_prefab_visual.py UIWineCupIdle
    python check_prefab_visual.py client/Assets/Res/UI/Prefab/ActvWineCup/UIWineCupIdle.prefab

退出码: 0 = 无发现; 1 = 有发现; 2 = 执行出错

rect 怎么算出来的（**与 skill §3.0「asset 上的 rect 不可信」不矛盾**）：
  §3.0 说的是用 Unity API 读 `rt.rect` —— 那是**布局输出**，asset 状态下父级尺寸为 0 所以失真。
  本脚本不读 rect，而是从 `m_AnchorMin/Max` + `m_AnchoredPosition` + `m_SizeDelta` + `m_Pivot`
  这些**序列化输入**自己算，只要根容器尺寸已知就准确：

      size   = parentSize * (anchorMax - anchorMin) + sizeDelta
      center = parentSize * ((anchorMin + anchorMax) / 2 - 0.5) + anchoredPosition
               + (0.5 - pivot) * size

能力边界（**必读，否则会误信阴性结论**）：
  ① 被 LayoutGroup / ContentSizeFitter 接管的子树**整棵跳过** —— 那里的位置与尺寸由布局在
     运行时算，序列化值不代表实际效果；
  ② 嵌套 prefab 实例内部节点取不到名字与组件（在外层 m_Modifications 里），跳过；
  ③ 只看 m_IsActive=1 的节点 —— 默认隐藏的状态节点重叠是正常设计；
  ④ 根容器尺寸靠 --canvas 假设（默认 1080x1920，与 UIPrefabShot 一致）。
  所以「0 发现」只代表"可判定的部分没问题"，**不能替代渲染后人判**。
"""

import argparse
import io
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

RE_BLOCK = re.compile(r"^--- !u!(\d+) &(-?\d+)")
RE_NAME = re.compile(r"^\s*m_Name: (.*)$", re.M)
RE_GO = re.compile(r"^\s*m_GameObject: \{fileID: (-?\d+)\}", re.M)
RE_FATHER = re.compile(r"^\s*m_Father: \{fileID: (-?\d+)\}", re.M)
RE_ACTIVE = re.compile(r"^\s*m_IsActive: (\d+)", re.M)
RE_SPRITE = re.compile(r"^\s*m_Sprite: \{fileID: (-?\d+), guid: ([0-9a-f]+)", re.M)
RE_FONTSIZE = re.compile(r"^\s*m_FontSize: (\d+)", re.M)
RE_BESTFIT = re.compile(r"^\s*m_BestFit: (\d+)", re.M)
RE_MAXSIZE = re.compile(r"^\s*m_MaxSize: (\d+)", re.M)

# RectTransform 的四个向量字段
VEC_FIELDS = ("m_AnchorMin", "m_AnchorMax", "m_AnchoredPosition", "m_SizeDelta", "m_Pivot")

# 这些组件一旦挂在父节点上，其子节点的序列化 rect 就不代表实际效果
LAYOUT_CLASSES = ("HorizontalLayoutGroup", "VerticalLayoutGroup", "GridLayoutGroup",
                  "ContentSizeFitter", "LoopVerticalScrollRect", "LoopHorizontalScrollRect")

RT_CLASS = "224"          # RectTransform
GO_CLASS = "1"            # GameObject
MONO_CLASS = "114"        # MonoBehaviour（TFWText / TFWImage / LayoutGroup 都是它）


def read(path):
    return io.open(path, encoding="utf-8", errors="replace", newline=None).read()


def unquote(s):
    s = s.strip()
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "'\"":
        s = s[1:-1]
    return s


def parse_vec(blk, field):
    """取 {x: 1, y: 2} 形式的两维向量；取不到返回 None。"""
    m = re.search(r"^\s*%s: \{x: (-?[\d.eE+]+), y: (-?[\d.eE+]+)" % field, blk, re.M)
    return (float(m.group(1)), float(m.group(2))) if m else None


def parse_blocks(text):
    """切成 fileID -> (classId, 块文本)。"""
    blocks, cur, cls, buf = {}, None, None, []
    for line in text.splitlines():
        m = RE_BLOCK.match(line)
        if m:
            if cur:
                blocks[cur] = (cls, "\n".join(buf))
            cur, cls, buf = m.group(2), m.group(1), []
        else:
            buf.append(line)
    if cur:
        blocks[cur] = (cls, "\n".join(buf))
    return blocks


def build_tree(blocks, script_names):
    """返回 {rt_id: node}，node 含 name/parent/children/rect 原始值/组件列表。"""
    nodes = {}
    for fid, (cls, blk) in blocks.items():
        if cls != RT_CLASS:
            continue
        go = RE_GO.search(blk)
        if not go:
            continue
        go_blk = blocks.get(go.group(1))
        if not go_blk:
            continue
        n = RE_NAME.search(go_blk[1])
        if not n or not n.group(1).strip():
            continue                       # 嵌套实例内部节点：名字在 m_Modifications 里
        act = RE_ACTIVE.search(go_blk[1])
        vecs = {f: parse_vec(blk, f) for f in VEC_FIELDS}
        if any(v is None for v in vecs.values()):
            continue
        f = RE_FATHER.search(blk)
        nodes[fid] = {
            "id": fid,
            "go": go.group(1),
            "name": unquote(n.group(1)),
            "parent": f.group(1) if f and f.group(1) != "0" else None,
            "active": act.group(1) == "1" if act else True,
            "vec": vecs,
            "comps": [],
        }

    # 把 MonoBehaviour / Image 等组件挂到所属 GameObject 的节点上
    go2rt = {nd["go"]: rid for rid, nd in nodes.items()}
    for fid, (cls, blk) in blocks.items():
        go = RE_GO.search(blk)
        if not go or go.group(1) not in go2rt:
            continue
        rid = go2rt[go.group(1)]
        if rid == fid:
            continue
        nodes[rid]["comps"].append((fid, cls, blk))

    for rid, nd in nodes.items():
        p = nd["parent"]
        if p in nodes:
            nodes[p].setdefault("children", []).append(rid)
    for nd in nodes.values():
        nd.setdefault("children", [])
    return nodes


def guess_script_name(blk, guid2name):
    m = re.search(r"m_Script: \{fileID: -?\d+, guid: ([0-9a-f]+)", blk)
    return guid2name.get(m.group(1), "") if m else ""


def load_script_names():
    """.cs.meta 的 guid -> 类名，用来认出 LayoutGroup / TFWText 这些 MonoBehaviour。"""
    out = {}
    try:
        r = subprocess.run(["git", "ls-files", "*.cs.meta"], capture_output=True, text=True)
        paths = r.stdout.splitlines()
    except Exception:
        return out
    want = set(LAYOUT_CLASSES) | {"TFWText", "TFWImage", "Text", "Image"}
    for p in paths:
        base = os.path.basename(p)[:-8]
        if base not in want:
            continue
        try:
            m = re.search(r"guid: ([0-9a-f]+)", read(p))
        except Exception:
            continue
        if m:
            out[m.group(1)] = base
    return out


def compute_rects(nodes, roots, canvas):
    """自顶向下算每个节点的 (cx, cy, w, h)（相对自己父节点的中心坐标系）。"""
    rects = {}

    def walk(rid, parent_size, layout_locked, is_root=False):
        nd = nodes[rid]
        v = nd["vec"]
        if is_root:
            # 顶层：Builder 建出来的 RectTransform 常是默认值（anchor 0.5/0.5 + sizeDelta 0），
            # 按公式算得 0×0，会让下面每一层的越界判定全部失真。直接按画布给。
            rects[rid] = {"c": (0.0, 0.0), "s": canvas, "locked": False}
            for c in nd["children"]:
                walk(c, canvas, has_layout(nd))
            return
        amin, amax = v["m_AnchorMin"], v["m_AnchorMax"]
        pos, sd, piv = v["m_AnchoredPosition"], v["m_SizeDelta"], v["m_Pivot"]
        size = (parent_size[0] * (amax[0] - amin[0]) + sd[0],
                parent_size[1] * (amax[1] - amin[1]) + sd[1])
        center = (parent_size[0] * ((amin[0] + amax[0]) / 2 - 0.5) + pos[0] + (0.5 - piv[0]) * size[0],
                  parent_size[1] * ((amin[1] + amax[1]) / 2 - 0.5) + pos[1] + (0.5 - piv[1]) * size[1])
        rects[rid] = {"c": center, "s": size, "locked": layout_locked}
        child_locked = layout_locked or has_layout(nd)
        for c in nd["children"]:
            walk(c, size, child_locked)

    for r in roots:
        walk(r, canvas, False, is_root=True)
    return rects


def is_full_stretch(nd):
    """两个方向都拉满父容器（anchorMin 0,0 / anchorMax 1,1）—— 这类节点天然贴边且互相覆盖。"""
    v = nd["vec"]
    return v["m_AnchorMin"] == (0.0, 0.0) and v["m_AnchorMax"] == (1.0, 1.0)


def has_layout(nd):
    return any(nd.get("_cls_" + c) for c in LAYOUT_CLASSES)


def tag_components(nodes, guid2name):
    """给节点打上 _cls_<类名> 标记，并记下文本/图片组件。"""
    for nd in nodes.values():
        nd["texts"], nd["images"] = [], []
        for fid, cls, blk in nd["comps"]:
            name = guess_script_name(blk, guid2name)
            if name:
                nd["_cls_" + name] = True
            if name in ("TFWText", "Text"):
                nd["texts"].append(blk)
            elif name in ("TFWImage", "Image"):
                nd["images"].append(blk)
            # 内建 Image(114 之外也可能) 与 Slider 走 m_Sprite 兜底
            elif RE_SPRITE.search(blk):
                nd["images"].append(blk)


def overlap_ratio(a, b):
    ax0, ax1 = a["c"][0] - a["s"][0] / 2, a["c"][0] + a["s"][0] / 2
    ay0, ay1 = a["c"][1] - a["s"][1] / 2, a["c"][1] + a["s"][1] / 2
    bx0, bx1 = b["c"][0] - b["s"][0] / 2, b["c"][0] + b["s"][0] / 2
    by0, by1 = b["c"][1] - b["s"][1] / 2, b["c"][1] + b["s"][1] / 2
    w = min(ax1, bx1) - max(ax0, bx0)
    h = min(ay1, by1) - max(ay0, by0)
    if w <= 0 or h <= 0:
        return 0.0
    inter = w * h
    smaller = min(abs(a["s"][0] * a["s"][1]), abs(b["s"][0] * b["s"][1]))
    return inter / smaller if smaller > 0 else 0.0


def path_of(nodes, rid):
    parts, cur, guard = [], rid, 0
    while cur and guard < 64:
        guard += 1
        parts.append(nodes[cur]["name"])
        cur = nodes[cur]["parent"]
        if cur not in nodes:
            break
    return "/".join(reversed(parts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target")
    ap.add_argument("--canvas", default="1080x1920")
    ap.add_argument("--min-font", type=int, default=24,
                    help="字号下限；低于它在手机上通常读不出（默认 24）")
    ap.add_argument("--overlap", type=float, default=0.15,
                    help="同层节点相交面积占较小者的比例阈值（默认 0.15）")
    a = ap.parse_args()

    path = a.target
    if not path.endswith(".prefab"):
        r = subprocess.run(["git", "ls-files", "*/" + a.target + ".prefab"],
                           capture_output=True, text=True)
        cands = [x for x in r.stdout.splitlines() if x.strip()]
        if not cands:
            print("找不到 prefab: " + a.target)
            return 2
        path = cands[0]
    if not os.path.exists(path):
        print("文件不存在: " + path)
        return 2

    cw, ch = (float(x) for x in a.canvas.lower().split("x"))
    blocks = parse_blocks(read(path))
    guid2name = load_script_names()
    nodes = build_tree(blocks, guid2name)
    if not nodes:
        print("解析不到任何可判定节点（可能整棵是嵌套实例）")
        return 2
    tag_components(nodes, guid2name)
    roots = [rid for rid, nd in nodes.items() if nd["parent"] not in nodes]
    rects = compute_rects(nodes, roots, (cw, ch))

    findings = []

    # —— ① 字号过小 ——
    for rid, nd in nodes.items():
        if not nd["active"]:
            continue
        for blk in nd["texts"]:
            bf = RE_BESTFIT.search(blk)
            mx = RE_MAXSIZE.search(blk)
            fs = RE_FONTSIZE.search(blk)
            eff = int(mx.group(1)) if (bf and bf.group(1) == "1" and mx) else (int(fs.group(1)) if fs else None)
            if eff is not None and eff < a.min_font:
                findings.append(("字号偏小", "%s = %d 号（下限 %d）" % (path_of(nodes, rid), eff, a.min_font)))

    # —— ② 同层 rect 重叠 ——
    # 只报「两边都不是满铺、且至少一方是文本」的：文字叠文字/文字叠图是真问题（665 压住「酒票」），
    # 而满铺兄弟相互覆盖（进度条的 FillArea 与 Txt）是设计如此，报了就是噪音。
    for rid, nd in nodes.items():
        kids = [k for k in nd["children"]
                if nodes[k]["active"] and not rects[k]["locked"] and not is_full_stretch(nodes[k])]
        for i in range(len(kids)):
            for j in range(i + 1, len(kids)):
                ka, kb = kids[i], kids[j]
                # 必须两边都是文本才报。文本的 rect 通常远宽于实际文字（居中留白），
                # 拿它去和图标 rect 比必然误报（居中标题 ↔ 右上角关闭按钮就是典型）。
                # 而「数字压住单位名」这类真问题两边都是文本，正好落在网里。
                if not (nodes[ka]["texts"] and nodes[kb]["texts"]):
                    continue
                r = overlap_ratio(rects[ka], rects[kb])
                if r > a.overlap:
                    findings.append(("同层重叠", "%s ↔ %s 相交 %.0f%%"
                                     % (nodes[ka]["name"], nodes[kb]["name"], r * 100)))

    # —— ③ 子节点超出父容器 ——
    for rid, nd in nodes.items():
        if not nd["active"] or rects[rid]["locked"] or nd["parent"] not in nodes:
            continue
        if is_full_stretch(nd):
            continue
        pr = rects[nd["parent"]]
        r = rects[rid]
        # 父容器任一维度过小 = 它压根没打算装下子节点（Root/Palette 这类只供业务读 sprite 的
        # 隐藏数据容器，尺寸常是 0 或 1）。对它判越界是纯噪音：猜酒杯主界面 76 条发现里 75 条出自这里。
        if min(abs(pr["s"][0]), abs(pr["s"][1])) < 16:
            continue
        for axis, label in ((0, "横向"), (1, "纵向")):
            over = (abs(r["c"][axis]) + abs(r["s"][axis]) / 2) - abs(pr["s"][axis]) / 2
            # 越界要同时够绝对量与够相对量才算 —— 几 px 的溢出在实机上看不出来
            # 文本故意比宿主宽是常规手法（侧栏按钮 156 宽、下面挂 190 宽的文案条），
            # 所以文本只在越出【大容器】时才报 —— 那才是「文字捅出面板边缘」的真问题。
            if nd["texts"] and abs(pr["s"][axis]) < 240:
                continue
            if over > 8 and over > abs(pr["s"][axis]) * 0.05:
                findings.append(("超出父容器", "%s %s越界 %.0fpx" % (path_of(nodes, rid), label, over)))

    print("[视觉自审] %s" % path)
    print("  画布 %gx%g · 可判定节点 %d · 被 LayoutGroup 接管而跳过 %d"
          % (cw, ch, len(nodes), sum(1 for r in rects.values() if r["locked"])))
    if not findings:
        print("  机检无发现 —— 但这【不等于】界面没问题，必须继续走人判清单（见 SKILL.md）")
        return 0

    print("  机检发现 %d 条：" % len(findings))
    order = {"同层重叠": 0, "超出父容器": 1, "字号偏小": 2}
    for kind, msg in sorted(findings, key=lambda x: order.get(x[0], 9)):
        print("    [%s] %s" % (kind, msg))
    print()
    print("  ⚠️ 这些只是【可静态计算】的那部分。图标语义对不对、有没有冗余件、")
    print("     层级有没有唯一重点、零值/空态怎么显示 —— 机器判不了，渲染后按人判清单逐条过。")
    return 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:                      # noqa: BLE001
        print("执行出错: %s" % e)
        sys.exit(2)
