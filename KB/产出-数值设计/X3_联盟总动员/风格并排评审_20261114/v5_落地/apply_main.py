# -*- coding: utf-8 -*-
"""主页 UIActvGuildRegatta 原生化：底栏 B2（IPO 斜角牌 + 图标 + 文字，横滑）+ 顶部 5 入口去胶囊 + 倒计时换黑胶囊。
横滑结构照搬现役 Common/PanelNew/BottomPublicTabList 的 Scroll View/Viewport/Content
（ScrollRect + RectMask2D + ScrollRectFilter / Image(透明) / HorizontalLayoutGroup + ContentSizeFitter），
新路径 Root/TabBar/TabScroll/Viewport/Content/Tab_*；代码同步改路径（见 MR）。
ScrollRectFilter 必须挂：页签上的 EventTriggerListener 实现了 IDragHandler，没有 filter 会吞掉拖动。
"""
import sys, re, json
sys.stdout.reconfigure(encoding="utf-8")
from native_lib import *

SRC = r"C:\x3-project\client\Assets\Res\UI\Prefab\Common\PanelNew\BottomPublicTabList.prefab"
SRC_GOS = ["6032938800778005671", "1040937757205523458", "8615992908769692881"]   # Scroll View / Viewport / Content
TABS = ["Tab_Race", "Tab_Task", "Tab_Reward", "Tab_Rank", "Tab_Fleet", "Tab_Merit"]
G.update({"fenye_on": "86bf64a79a900f9439edf0d75e36e21f", "fenye_off": "55fd0da9518cb4340a9c5980b3c64ae4", "bg2": "42c095129c6c8454a9d5d432936cd897"})

e = Ed("UIActvGuildRegatta"); P = e.P
src = Prefab(SRC, backup=False)

# ---- 1. 克隆 Scroll View / Viewport / Content 三个节点的全部块，换新 fileID ----
blocks = []
for go in SRC_GOS:
    blocks.append(go); blocks += src.comps(go)
idmap = {old: P.nid() for old in blocks}
text = ""
for old in blocks:
    b = src.block(old)
    b = re.sub(r"\d{6,}", lambda m: idmap.get(m.group(0), m.group(0)), b)
    text += b if b.endswith("\n") else b + "\n"
sv_go, vp_go, ct_go = (idmap[g] for g in SRC_GOS)
P.s = P.s.rstrip("\n") + "\n" + text
P._index()
sv_rt, vp_rt, ct_rt = P.rt_of(sv_go), P.rt_of(vp_go), P.rt_of(ct_go)
P.setf(sv_go, "m_Name", "TabScroll")
P._write_children(ct_rt, [])   # 源 Content 下的模板子节点不带过来

tabbar = e.rt("Root/TabBar")
# Scroll View：铺满底栏，左让出返回钮 178，上沿让 37（牌落在 140 高的底托里）
P.setf(sv_rt, "m_AnchorMin", Prefab.V(0, 0)); P.setf(sv_rt, "m_AnchorMax", Prefab.V(1, 1)); P.setf(sv_rt, "m_Pivot", Prefab.V(0, 0.5))
P.setf(sv_rt, "m_AnchoredPosition", Prefab.V(178, -18.5)); P.setf(sv_rt, "m_SizeDelta", Prefab.V(-178, -37))
P.setf(vp_rt, "m_AnchoredPosition", Prefab.V(0, 0)); P.setf(vp_rt, "m_SizeDelta", Prefab.V(0, 0))
P.setf(ct_rt, "m_AnchoredPosition", Prefab.V(0, 0))
vp_img = [c for c in P.comps(vp_go) if P.kind(c) == "114"][0]
P.setf(vp_img, "m_Sprite", "{fileID: 0}")
hlg = P.comp_by_guid(ct_go, GUIDS["HorizontalLayoutGroup"])[0]
P.setf(hlg, "m_Spacing", "12"); P.setf(hlg, "m_Left", "4"); P.setf(hlg, "m_Right", "16")

# ---- 2. 挂父子：TabScroll 进 TabBar（放在原第一个页签的位置），6 个页签搬进 Content ----
tab_rts = [e.rt("Root/TabBar/" + t) for t in TABS]
kids = P.children(tabbar)
first = min(kids.index(t) for t in tab_rts)
for t in tab_rts:
    P.remove_child(tabbar, t)
P.setf(sv_rt, "m_Father", "{fileID: %s}" % tabbar)
P.add_child(tabbar, sv_rt, index=first)
for t in tab_rts:
    P.add_child(ct_rt, t)
    P.setf(t, "m_Father", "{fileID: %s}" % ct_rt)
e.root = "UIActvGuildRegatta/"
LOG.append((e.name, "Root/TabBar/TabScroll", "新增节点", "克隆 BottomPublicTabList Scroll View/Viewport/Content；6 页签移入 Content"))

# ---- 3. 底托 + 页签牌 ----
e.sprite("Root/TabBar", "bg2")
TAB_PATH = "Root/TabBar/TabScroll/Viewport/Content/"
for t in TABS:
    p = TAB_PATH + t
    r = e.rt(p)
    P.setf(r, "m_AnchorMin", Prefab.V(0, 1)); P.setf(r, "m_AnchorMax", Prefab.V(0, 1)); P.setf(r, "m_SizeDelta", Prefab.V(250, 96))
    e.sprite(p + "/Img_On", "fenye_on"); e.sprite(p + "/Img_Off", "fenye_off")
    e.rect(p + "/Img", (74, 74), (-62, 4))
    e.rect(p + "/Txt", (150, 64), (30, 0))
    e.tcolor(p + "/Txt", CREAM, 32)
LOG.append((e.name, TAB_PATH + "Tab_*", "Rect", "144×159 → 250×96（IPO 牌显示尺寸）"))

# ---- 4. 顶部 5 入口：去 pill 胶囊，白字深描边 ----
for k in ("Task", "Reward", "Rank", "Fleet", "Merit"):
    e.active(f"Root/TopNav_{k}/Img_LabelBg", False)
    e.tcolor(f"Root/TopNav_{k}/Txt", WHITE, 30, outline=True)
# ---- 5. 倒计时胶囊 ----
e.sprite("Root/Img_TimerBg", "blackBg", color=WHITE); e.tcolor("Root/Img_TimerBg/Txt_Timer", CREAM)
e.save()
json.dump(LOG, open("log_main.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(LOG), "ops")
