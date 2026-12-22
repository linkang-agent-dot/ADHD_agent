# -*- coding: utf-8 -*-
"""远航赛原生化落地：离线改 prefab YAML 的小库（基于 KB 工具 x3_prefab_yaml_edit.Prefab）。
只换 sprite GUID / Image.Type / Image.color / 文字色字号 / 描边开关 / 尺寸位置；不增删节点、不动路径。
"""
import sys, re
sys.path.insert(0, r"C:\ADHD_agent\KB\方法论\tools")
from x3_prefab_yaml_edit import Prefab, GUIDS

W = "D:/X3Worktrees/regatta-native-ui-df-20261116/client/Assets/Res/UI/Prefab/ActvGuildRegatta/"
G = {  # 原生切图 GUID（读自 .png.meta，2026-11-16）
    "blackBg": "6c4ceb1442b29a04aa275422b8c9eeec",       # HighQualitySprite/Common_frame_blackBg 16/15/16/16
    "row": "70769543310c0f247a118cbce5edbd54",           # Common/Shared/img_ledger_bg_taizhangliebiao
    "card2": "5f0ec1d691907ec46b0c2496d6164612",         # CommonNew/img_ledger_bg_taizhangliebiao2
    "tanchu": "f62b915e99d479344b703f9c4a308709",        # CommonNew/img_cm_bg_tanchu 240/120
    "biaoti": "d454f4d98b53e8949a8cd8c9bd23f17e",        # CommonNew/img_cm_biaoti
    "ditu5": "098fcece4d9e72243a33a61abc08cbf2",         # Common/Shared/img_cm_bg_ditu5 44
    "biaoti3": "2ef320e4c282afe418628239acf7b17c",       # Common/Shared/img_cm_bg_biaoti3
    "close": "f5096ed33bc75ae469788cc1716d6689",         # Common/Shared/img_cm_zhizuo_guanbianniu
    "rank1": "b508d1ca5c250674cae05afcb7ba1cc5", "rank2": "a1d3915a49782764b9519bf5b898f92d", "rank3": "b6499cc966a6f9e459d17834ff82556f",
    "vipline": "c1ff5a32735633f439e3b6f65c0339cd",       # Vip/img_VIP_bg_4
    "fenye1": "d25ac3a87efe90f4e901d9886ef2d16d", "fenye2": "25bf9fdab50ed094a91f7b4220e75da8",
    "pd5": "bb35aa9109ba1784797883427841be5d", "pd1": "226145b6269c00c40a0e7aab430b8fcc",   # WorldTend/img_TXDS_pd_5 / pd_1
}
BR = (0.361, 0.235, 0.125, 1); BR2 = (0.549, 0.384, 0.227, 1); GREEN = (0.235, 0.51, 0.157, 1)
CREAM = (1, 0.945, 0.725, 1); WHITE = (1, 1, 1, 1)
LOG = []


class Ed:
    def __init__(self, name):
        self.name = name; self.P = Prefab(W + name + ".prefab"); self.P._index()
        self.root = name + "/"

    def rt(self, path):
        r = self.P.find_rt(self.root + path) or self.P.find_rt(path)   # 先全路径，再按后缀（列表模板在 Scroll/Viewport/Content 下）
        assert r, ("no node", self.name, path)
        return r

    def go(self, path): return self.P.go_of(self.rt(path))

    def img(self, path):
        go = self.go(path)
        for c in self.P.comps(go):
            if self.P.kind(c) == "114" and "m_Sprite:" in self.P.block(c):
                return c
        raise AssertionError(("no image", path))

    def text(self, path):
        t = self.P.comp_by_guid(self.go(path), GUIDS["TFWText"]); assert t, ("no text", path); return t[0]

    def sprite(self, path, key, sliced=True, color=None):
        c = self.img(path); old = self.P.sprite_of(c)
        self.P.setf(c, "m_Sprite", "{fileID: 21300000, guid: %s, type: 3}" % G[key])
        self.P.setf(c, "m_Type", "1" if sliced else "0")
        if color is not None: self.P.setf(c, "m_Color", Prefab.C(*color))
        LOG.append((self.name, path, "sprite", f"{old} → {key}" + (" Sliced" if sliced else "") + (f" color={color}" if color else "")))

    def icolor(self, path, color):
        self.P.setf(self.img(path), "m_Color", Prefab.C(*color)); LOG.append((self.name, path, "Image.color", str(color)))

    def tcolor(self, path, color, size=None, outline=None):
        t = self.text(path); self.P.setf(t, "m_Color", Prefab.C(*color))
        if size: self.P.setf(t, "m_FontSize", str(size)); self.P.setf(t, "m_MaxSize", str(size), must=False)
        if outline is not None:
            for o in self.P.comp_by_guid(self.go(path), GUIDS["BetterOutline"]):
                self.P.setf(o, "m_Enabled", "1" if outline else "0")
        LOG.append((self.name, path, "Text", f"color={color}" + (f" size={size}" if size else "") + ("" if outline is None else f" outline={'on' if outline else 'off'}")))

    def rect(self, path, size=None, pos=None):
        r = self.rt(path)
        if size: self.P.setf(r, "m_SizeDelta", Prefab.V(*size))
        if pos: self.P.setf(r, "m_AnchoredPosition", Prefab.V(*pos))
        LOG.append((self.name, path, "Rect", f"size={size} pos={pos}"))

    def active(self, path, v):
        self.P.set_active(self.go(path), 1 if v else 0); LOG.append((self.name, path, "active", str(v)))

    def save(self):
        assert self.P.check(), ("check failed", self.name); self.P.save()
