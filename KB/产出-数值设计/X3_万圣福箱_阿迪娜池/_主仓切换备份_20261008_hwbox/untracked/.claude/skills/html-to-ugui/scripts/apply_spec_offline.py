# -*- coding: utf-8 -*-
"""
把 nodes.resolved.json 直接写进 .prefab（离线改 YAML，不经 Unity MCP）。

什么时候用：Unity MCP 连不上（比如会话不在 C:\\x3-project 起、bridge 没跑），
但活得往下走。产出与 batch_execute 路线等价，之后照样跑 verify_prefab.py 验。
先例：AIDocs/hero/supreme-skin-demo/_make_prefab.py、挖孔提亚马特纪念卡 HUD。

用法：
  python apply_spec_offline.py --spec nodes.resolved.json --prefab <path.prefab> [--dry-run]

做三件事：
  1) existing=True 的节点 → 只改 RectTransform 的 anchor/size/pos/scale
  2) 其余节点 → 新建 GameObject + RectTransform + 组件，挂到父节点 m_Children 末尾
  3) active=False → m_IsActive: 0

组件块不手写：从「已经用了该组件的真实 prefab」里抄一整块当模板，只改 m_GameObject
与需要覆盖的字段。这样默认值、序列化版本、字体引用都跟出货件一致。
"""
import argparse, json, pathlib, random, re, sys

BLOCK = re.compile(r"--- !u!(\d+) &(-?\d+)(?P<strip>\s+stripped)?\n(.*?)(?=\n--- !u!|\Z)", re.S)

# 组件 → (guid, 去哪个 prefab 抄模板)。guid 全部从仓库 .cs.meta / 现役 prefab 实测，勿手改。
CLIENT = pathlib.Path(__file__).resolve().parents[4] / "client"   # scripts→skill→skills→.claude→仓库根
DONOR_MAIN = "Assets/Res/UI/Prefab/MemorialCard/UIMemorialCardPreview.prefab"
DONOR_GM = "Assets/Res/UI/Prefab/UIGM.prefab"
DONOR_LOOP = "Assets/Res/UI/Prefab/Activity/ActvRank.prefab"   # 有 LoopHorizontalScrollRect + ScrollRectFilter
DONOR_SCROLL = "Assets/Res/UI/Prefab/MemorialCard/UIMemorialCardPreview.prefab"  # 已含普通 ScrollRect
COMPONENTS = {
    "TFW.UI.TFWText": ("3501d990b4af08747a2fa646f81c04dd", None),
    "TFW.UI.TFWImage": ("c81b19283ff80804a88d4f1bed8bd2ef", DONOR_MAIN),
    "TFW.EventTriggerListener": ("1da2a900e79078449848779d2f553a64", DONOR_MAIN),
    "TFW.UI.ButtonScale": ("5e2aea1dd1bda784e98010997c09baef", DONOR_MAIN),
    "UnityEngine.UI.LayoutElement": ("306cc8c2b49d7114eaa3623786fc2126", DONOR_GM),
    # ☠ 59f81469… 是 VerticalLayoutGroup。VLG 与 HLG 共享 HorizontalOrVerticalLayoutGroup 的全部
    # 序列化字段（m_Spacing / m_ChildAlignment / m_ChildForceExpand*），靠「块里有哪些字段」认类型必然认错，
    # 结果是列表被竖排、整条流程带下沉。guid 只能从「确认是该类型」的节点上取（下面这个是 Unity
    # AddComponent<HorizontalLayoutGroup>() 之后从 prefab 回读的真值）。2026-09-21 实证。
    "UnityEngine.UI.HorizontalLayoutGroup": ("30649d3a9faa99c48a7b1166b86bf2a0", DONOR_LOOP),
    "UnityEngine.UI.VerticalLayoutGroup": ("59f8146938fff824cb5fd77236b75775", DONOR_GM),
    "UnityEngine.UI.ContentSizeFitter": ("3245ec927659c4140ac4f8d17403cc18", DONOR_GM),
    "UnityEngine.UI.RectMask2D": ("3312d7739989d2b4e91e6319e9a96d76", DONOR_GM),
    "UnityEngine.UI.LoopHorizontalScrollRect": ("ab7b38d60c9f6a944831d24146f39793", DONOR_LOOP),
    "UnityEngine.UI.ScrollRect": ("1aa08ab6e0800fa44ae55d278d1423e3", DONOR_SCROLL),
    "TFW.ScrollRectFilter": ("ca6dfd031647fe04989f0a3636c56bcd", DONOR_LOOP),
}


def die(msg):
    sys.exit("apply_spec_offline: " + msg)


class Prefab:
    def __init__(self, path):
        self.path = pathlib.Path(path)
        raw = self.path.read_text(encoding="utf-8")
        cut = raw.index("--- !u!")
        self.header = raw[:cut]
        self.blocks = []                       # [cls, fid, stripped, body]
        for m in BLOCK.finditer(raw):
            self.blocks.append([m.group(1), m.group(2), bool(m.group("strip")), m.group(4)])
        self.index = {b[1]: b for b in self.blocks}
        self.used_fids = {int(b[1]) for b in self.blocks}

    # ---------- 查 ----------
    def name_of(self, go_fid):
        m = re.search(r"^  m_Name: (.*)$", self.index[go_fid][3], re.M)
        return m.group(1).strip() if m else ""

    def rects(self):
        out = {}
        for cls, fid, _, body in self.blocks:
            if cls == "224":
                go = re.search(r"m_GameObject: \{fileID: (-?\d+)\}", body)
                fa = re.search(r"m_Father: \{fileID: (-?\d+)\}", body)
                out[fid] = (go.group(1) if go else None, fa.group(1) if fa else None)
                # stripped 块（嵌套实例的 RT）两个字段都可能缺，父子关系在 PrefabInstance 里
        return out

    def instance_names(self):
        """PrefabInstance(!u!1001) 的 m_Name override -> 它的父 RT，用来给 stripped 实例补名字。"""
        out = {}
        for cls, fid, _st, body in self.blocks:
            if cls != "1001":
                continue
            nm = re.search(r"propertyPath: m_Name\s*\n\s+value: (.*)", body)
            tr = re.search(r'm_TransformParent: \{fileID: (-?\d+)\}', body)
            if nm and tr:
                out[fid] = (nm.group(1).strip(), tr.group(1))
        return out

    def path_map(self):
        rects = self.rects()

        insts = self.instance_names()
        stripped_name = {}
        for fid, (nm, parent_rt) in insts.items():
            for rfid, (go, fa) in rects.items():
                if go is None and fa == parent_rt:
                    stripped_name[rfid] = nm

        def walk(fid, guard=0):
            go, fa = rects[fid]
            nm = self.name_of(go) if go in self.index else stripped_name.get(fid, "?")
            if fa in ("0", None) or fa not in rects or guard > 64:
                return nm
            return walk(fa, guard + 1) + "/" + nm

        return {walk(fid): fid for fid in rects}

    # ---------- 改 ----------
    def new_fid(self):
        while True:
            fid = random.randint(10 ** 17, 9 * 10 ** 18)
            if fid not in self.used_fids:
                self.used_fids.add(fid)
                return str(fid)

    def add_block(self, cls, fid, body):
        blk = [cls, fid, False, body]
        self.blocks.append(blk)
        self.index[fid] = blk

    def set_rect(self, rt_fid, anchor, size, pos, pivot=(0.5, 0.5)):
        body = self.index[rt_fid][3]
        if anchor is not None and anchor != "stretch":
            ax, ay = anchor
            body = set_vec(body, "m_AnchorMin", ax, ay)
            body = set_vec(body, "m_AnchorMax", ax, ay)
            body = set_vec(body, "m_Pivot", pivot[0], pivot[1])
        elif anchor == "stretch":
            body = set_vec(body, "m_AnchorMin", 0, 0)
            body = set_vec(body, "m_AnchorMax", 1, 1)
            body = set_vec(body, "m_Pivot", 0.5, 0.5)
            body = set_vec(body, "m_SizeDelta", 0, 0)
            body = set_vec(body, "m_AnchoredPosition", 0, 0)
        if size:
            body = set_vec(body, "m_SizeDelta", size[0], size[1])
        if pos:
            body = set_vec(body, "m_AnchoredPosition", pos[0], pos[1])
        body = set_vec3(body, "m_LocalScale", 1, 1, 1)
        self.index[rt_fid][3] = body

    def append_child(self, parent_rt, child_rt):
        body = self.index[parent_rt][3]
        entry = "  - {fileID: %s}\n" % child_rt
        if re.search(r"^  m_Children: \[\]$", body, re.M):
            body = re.sub(r"^  m_Children: \[\]$", "  m_Children:\n" + entry.rstrip("\n"), body, count=1, flags=re.M)
        else:
            m = re.search(r"^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)", body, re.M)
            if not m:
                die("父节点 %s 的 m_Children 段解析失败" % parent_rt)
            body = body[:m.end(1)] + entry + body[m.end(1):]
        self.index[parent_rt][3] = body

    def set_active(self, go_fid, active):
        self.index[go_fid][3] = re.sub(r"^  m_IsActive: \d$", "  m_IsActive: %d" % (1 if active else 0),
                                       self.index[go_fid][3], count=1, flags=re.M)

    def save(self, dst=None):
        out = [self.header]
        for cls, fid, stripped, body in self.blocks:
            out.append("--- !u!%s &%s%s\n%s\n" % (cls, fid, " stripped" if stripped else "", body.rstrip("\n")))
        (pathlib.Path(dst) if dst else self.path).write_text("".join(out), encoding="utf-8", newline="\n")


def num(v):
    return int(v) if float(v) == int(float(v)) else round(float(v), 4)


def set_vec(body, key, x, y):
    return re.sub(r"^  %s: \{x: [^}]*\}$" % key, "  %s: {x: %s, y: %s}" % (key, num(x), num(y)),
                  body, count=1, flags=re.M)


def set_vec3(body, key, x, y, z):
    return re.sub(r"^  %s: \{x: [^}]*\}$" % key, "  %s: {x: %s, y: %s, z: %s}" % (key, num(x), num(y), num(z)),
                  body, count=1, flags=re.M)


def set_line(body, key, value):
    pat = r"^(  %s: ).*$" % re.escape(key)
    if not re.search(pat, body, re.M):
        return body + "\n  %s: %s" % (key, value)
    return re.sub(pat, lambda m: m.group(1) + str(value), body, count=1, flags=re.M)


def set_color(body, key, rgba):
    r, g, b, a = (list(rgba) + [1])[:4]
    return re.sub(r"^  %s: \{r: [^}]*\}$" % key,
                  "  %s: {r: %s, g: %s, b: %s, a: %s}" % (key, num(r), num(g), num(b), num(a)),
                  body, count=1, flags=re.M)


def load_donor(comp, guid, donor_rel, target: Prefab):
    """从 donor prefab 抄一块该组件的完整 body。"""
    sources = [target] if donor_rel is None else [Prefab(CLIENT / donor_rel)]
    if donor_rel is None:
        sources = [target] + [Prefab(p) for p in sorted((CLIENT / "Assets/Res/UI/Prefab").rglob("*.prefab"))[:400]]
    for src in sources:
        for cls, _fid, _st, body in src.blocks:
            if cls == "114" and ("guid: %s" % guid) in body:
                return body
    die("找不到组件 %s(guid %s) 的模板块，换一个 donor prefab" % (comp, guid))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--prefab", required=True)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    spec = json.loads(pathlib.Path(a.spec).read_text(encoding="utf-8"))
    pf = Prefab(a.prefab)
    root = spec["root"].rstrip("/")
    paths = pf.path_map()
    if root not in paths:
        die("prefab 里找不到 spec 的 root=%s" % root)

    donors, created, moved = {}, [], []
    for n in spec["nodes"]:
        full = root + "/" + n["path"]
        if n.get("existing"):
            if full not in paths:
                die("existing 节点不存在：%s" % full)
            if not a.dry_run:
                pf.set_rect(paths[full], n.get("anchor"), n.get("size"), n.get("pos"))
            moved.append(full)
            continue

        parent_full = root + ("/" + n["parent"] if n.get("parent") else "")
        if parent_full not in paths:
            die("父节点还没建：%s（spec 顺序要父在子前）" % parent_full)
        if full in paths:
            moved.append(full + "  (已存在，只改 rect)")
            if not a.dry_run:
                pf.set_rect(paths[full], n.get("anchor"), n.get("size") or n.get("cellSize"), n.get("pos"))
            continue

        comps = list(n.get("components", []))
        if "text" in n or "languageKey" in n or "fontSize" in n:
            comps.append("TFW.UI.TFWText")
        elif "image" in n or n.get("placeholder") or "color" in n:
            comps.append("TFW.UI.TFWImage")
        if n.get("button"):
            comps.append("TFW.UI.ButtonScale")
        elif n.get("clickable"):
            comps.append("TFW.EventTriggerListener")
        if "layoutElement" in n:
            comps.append("UnityEngine.UI.LayoutElement")
        if "hlg" in n:
            comps.append("UnityEngine.UI.HorizontalLayoutGroup")
        if "loopList" in n:
            # 循环列表三件套（照出货件 UIMechaMain/Root/Bottom/MechaList）；Content 在下面自动补
            # ☠ 只在「item 很多、长得一样、要复用」时用。它靠 prefabSource + totalCount 自己生成 item，
            #   手工 Instantiate 进 Content 它不认 ⇒ 列表在、但完全滑不动。少量异构 item 用 "scroll"。
            comps += ["UnityEngine.UI.LoopHorizontalScrollRect", "UnityEngine.UI.RectMask2D", "TFW.ScrollRectFilter"]
        if "scroll" in n:
            comps += ["UnityEngine.UI.ScrollRect", "UnityEngine.UI.RectMask2D", "TFW.ScrollRectFilter"]

        if a.dry_run:
            created.append((full, comps))
            paths[full] = "dry"                      # 占位，好让后面的子节点能找到父
            if "loopList" in n:
                paths[full + "/Content"] = "dry"
                created.append((full + "/Content", ["HorizontalLayoutGroup", "ContentSizeFitter"]))
            continue

        go_fid, rt_fid = pf.new_fid(), pf.new_fid()
        comp_fids = []
        comp_bodies = []
        for comp in comps:
            if comp not in COMPONENTS:
                die("未登记的组件类型：%s（在 COMPONENTS 里补 guid + donor）" % comp)
            guid, donor_rel = COMPONENTS[comp]
            if comp not in donors:
                donors[comp] = load_donor(comp, guid, donor_rel, pf)
            body = re.sub(r"m_GameObject: \{fileID: -?\d+\}", "m_GameObject: {fileID: %s}" % go_fid, donors[comp])
            body = apply_props(comp, body, n)
            fid = pf.new_fid()
            comp_fids.append(fid)
            comp_bodies.append((fid, body))

        comp_lines = "".join("  - component: {fileID: %s}\n" % f for f in [rt_fid] + comp_fids)
        pf.add_block("1", go_fid, GO_TEMPLATE.format(components=comp_lines.rstrip("\n"), name=n["name"]))
        pf.add_block("224", rt_fid, RT_TEMPLATE.format(go=go_fid, father=paths[parent_full]))
        for fid, body in comp_bodies:
            pf.add_block("114", fid, body)
        pf.append_child(paths[parent_full], rt_fid)
        pf.set_rect(rt_fid, n.get("anchor"), n.get("size") or n.get("cellSize"), n.get("pos"))
        if n.get("active") is False:
            pf.set_active(go_fid, False)
        paths[full] = rt_fid
        created.append((full, comps))

        if "loopList" in n or "scroll" in n:
            # Content：HorizontalLayoutGroup + ContentSizeFitter，锚点/轴心靠起始边（gen_batch 的 LOOP_DIRS 同款）
            c_go, c_rt = pf.new_fid(), pf.new_fid()
            c_comps = []
            for comp in ("UnityEngine.UI.HorizontalLayoutGroup", "UnityEngine.UI.ContentSizeFitter"):
                guid, donor_rel = COMPONENTS[comp]
                if comp not in donors:
                    donors[comp] = load_donor(comp, guid, donor_rel, pf)
                cb = re.sub(r"m_GameObject: \{fileID: -?\d+\}", "m_GameObject: {fileID: %s}" % c_go, donors[comp])
                cb = apply_props(comp, cb, {"hlg": {"spacing": 0}})
                cfid = pf.new_fid()
                c_comps.append((cfid, cb))
            lines = "".join("  - component: {fileID: %s}\n" % f for f in [c_rt] + [x[0] for x in c_comps])
            pf.add_block("1", c_go, GO_TEMPLATE.format(components=lines.rstrip("\n"), name="Content"))
            pf.add_block("224", c_rt, RT_TEMPLATE.format(go=c_go, father=rt_fid))
            for cfid, cb in c_comps:
                pf.add_block("114", cfid, cb)
            pf.append_child(rt_fid, c_rt)
            pf.set_rect(c_rt, [0, 0.5], [0, 0], [0, 0], pivot=(0, 0.5))
            paths[full + "/Content"] = c_rt
            created.append((full + "/Content", ["HorizontalLayoutGroup", "ContentSizeFitter"]))
            # 列表本体：指向 Content，只开横向
            scroll_guid = COMPONENTS["UnityEngine.UI.ScrollRect" if "scroll" in n
                                     else "UnityEngine.UI.LoopHorizontalScrollRect"][0]
            for cls, fid, _st, body in pf.blocks:
                if (cls == "114" and ("guid: %s" % scroll_guid) in body
                        and ("m_GameObject: {fileID: %s}" % go_fid) in body):
                    body = set_line(body, "m_Content", "{fileID: %s}" % c_rt)
                    body = set_line(body, "m_Viewport", "{fileID: %s}" % rt_fid)
                    body = set_line(body, "m_Horizontal", 1)
                    body = set_line(body, "m_Vertical", 0)
                    body = set_line(body, "m_MovementType", 1)
                    body = set_line(body, "m_Inertia", 1)
                    pf.index[fid][3] = body

    print("既有节点改 rect：%d" % len(moved))
    print("新建节点：%d" % len(created))
    for full, comps in created:
        print("  + %-72s %s" % (full, ",".join(c.split(".")[-1] for c in comps) or "—"))
    if a.dry_run:
        print("\n[dry-run] 没有写文件")
        return
    pf.save()
    print("\n已写入", a.prefab)


def apply_props(comp, body, n):
    if comp == "TFW.UI.TFWText":
        if "text" in n:
            body = set_line(body, "m_Text", n["text"])
        if "languageKey" in n:
            body = set_line(body, "languageKey", n["languageKey"])
            body = set_line(body, "m_Text", "")      # ☠ 与 languageKey 并存会清掉 key
        if "fontSize" in n:
            body = re.sub(r"^(    m_FontSize: ).*$", r"\g<1>%d" % int(n["fontSize"]), body, count=1, flags=re.M)
        if "align" in n:
            body = re.sub(r"^(    m_Alignment: ).*$", r"\g<1>%d" % int(n["align"]), body, count=1, flags=re.M)
        if "color" in n:
            body = set_color(body, "m_Color", n["color"])
        body = set_line(body, "m_RaycastTarget", 0)
    elif comp == "TFW.UI.TFWImage":
        body = set_line(body, "m_Sprite", "{fileID: 0}")
        if "color" in n:
            body = set_color(body, "m_Color", n["color"])
        elif n.get("placeholder"):
            body = set_color(body, "m_Color", [1, 1, 1, 1])
        body = set_line(body, "m_RaycastTarget", 1 if n.get("raycast") or n.get("clickable") or n.get("button") else 0)
        body = set_line(body, "m_PreserveAspect", 1 if n.get("preserveAspect", True) else 0)
        for key, field in (("type", "m_Type"), ("fillMethod", "m_FillMethod"),
                           ("fillOrigin", "m_FillOrigin"), ("fillAmount", "m_FillAmount")):
            if key in n:
                body = set_line(body, field, num(n[key]))
    elif comp == "UnityEngine.UI.LayoutElement":
        le = n.get("layoutElement", {})
        for key, field in (("preferredWidth", "m_PreferredWidth"), ("preferredHeight", "m_PreferredHeight"),
                           ("minWidth", "m_MinWidth"), ("minHeight", "m_MinHeight")):
            if key in le:
                body = set_line(body, field, num(le[key]))
    elif comp == "UnityEngine.UI.HorizontalLayoutGroup":
        cfg = n.get("hlg", {}) or {}
        body = set_line(body, "m_Spacing", num(cfg.get("spacing", 0)))
        # 循环列表 Content 必须 MiddleLeft（3）：默认 UpperLeft 会让 item 吊在顶边，整条带子视觉下沉
        body = set_line(body, "m_ChildAlignment", num(cfg.get("childAlignment", 3)))
        body = set_line(body, "m_ChildControlWidth", 1 if cfg.get("childControlWidth", False) else 0)
        body = set_line(body, "m_ChildControlHeight", 1 if cfg.get("childControlHeight", False) else 0)
        body = set_line(body, "m_ChildForceExpandWidth", 1 if cfg.get("childForceExpandWidth", False) else 0)
        body = set_line(body, "m_ChildForceExpandHeight", 1 if cfg.get("childForceExpandHeight", False) else 0)
    elif comp == "UnityEngine.UI.ContentSizeFitter":
        body = set_line(body, "m_HorizontalFit", 2)
        body = set_line(body, "m_VerticalFit", 0)
    return body


GO_TEMPLATE = """GameObject:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  serializedVersion: 6
  m_Component:
{components}
  m_Layer: 5
  m_Name: {name}
  m_TagString: Untagged
  m_Icon: {{fileID: 0}}
  m_NavMeshLayer: 0
  m_StaticEditorFlags: 0
  m_IsActive: 1"""

RT_TEMPLATE = """RectTransform:
  m_ObjectHideFlags: 0
  m_CorrespondingSourceObject: {{fileID: 0}}
  m_PrefabInstance: {{fileID: 0}}
  m_PrefabAsset: {{fileID: 0}}
  m_GameObject: {{fileID: {go}}}
  serializedVersion: 2
  m_LocalRotation: {{x: 0, y: 0, z: 0, w: 1}}
  m_LocalPosition: {{x: 0, y: 0, z: 0}}
  m_LocalScale: {{x: 1, y: 1, z: 1}}
  m_ConstrainProportionsScale: 0
  m_Children: []
  m_Father: {{fileID: {father}}}
  m_LocalEulerAnglesHint: {{x: 0, y: 0, z: 0}}
  m_AnchorMin: {{x: 0.5, y: 0.5}}
  m_AnchorMax: {{x: 0.5, y: 0.5}}
  m_AnchoredPosition: {{x: 0, y: 0}}
  m_SizeDelta: {{x: 100, y: 100}}
  m_Pivot: {{x: 0.5, y: 0.5}}"""


if __name__ == "__main__":
    main()
