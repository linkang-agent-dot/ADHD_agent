# -*- coding: utf-8 -*-
r"""周年庆 块A 批次17：把三张周年纪念卡的道具图标真正落地 + 注册 DK。

用户 2026-08-25：「遗留这个修一下」（指 batch16 留下的 Item 180090 图标 DK 问题）

## 三条同族缺陷（DK 清单里都记着是块A 的）
| 卡 | Item | 现状 | 处置 |
|---|---|---|---|
| 月下定心（凌霜） | **180090** | 图标 DK 写着 `DK_icon_card_image_84` ⇒ 与马戏鎏金魅影**共用一张图**，游戏里显示成马戏卡 | 新建 `DK_icon_card_image_90` |
| 星海私宴（赛米拉） | **180085** | `DK_icon_card_image_85` **两处都没注册** ⇒ 图标全空 | 新建注册 |
| 周年私誓（柳柳） | **180087** | 已注册，但 objPath 指着 `Assets/Resources/MemorialCardUpgrade/Liuliu/liuliu_t2_face1.png` = **1.16MB 大卡面**，不是 256 图标 | 改指新落的 256 图标 |

⚠️ 马戏的 `DK_icon_card_image_84` → `ItemIcons/icon_card_image_84.png`（实查确认那张就是鎏金魅影紫金马戏图）
   **保持不动**。batch16 已把 Item 180084 还原成鎏金魅影，两者现在是对上的。

## ★★ 为什么必须"插到排序位"而不是末尾追加
`Path_*.asset` 的 paths 是 **`SerializableSortedDictionary`**：runtime 按平行数组建 dict 无所谓顺序，
但 **Unity 编辑器侧反序列化要求 keys 单调递增，遇到第一个比前一个小的 key 就从那里起把后面全丢掉**
（不报错、Library 也正常重导 —— 世界杯那批 DK 就是这么在 Inspector 里"消失"的）。
`DK_icon_card_image_85` / `_90` 追到文件末尾必然破坏单调性 ⇒ **必须插到 84 之后 / 89 之后**。

## ★ 索引平行铁律
`Path_*.asset` 的 `keys` 段与 `values` 段**按下标配对**，不是靠 values 里的 `key:` 字段。
所以每个新 DK 在两段里都要插在**同一个锚 key 之后**，否则新 DK 会按下标指到隔壁条目的图
（症状：objPath 字面明明是对的，游戏里却显示成别的图）。本脚本插完逐下标校验 `keys[i] == values[i].key`。

## Display 是真源，不能只写 Path
`Display_*.asset`（key **不带** `DK_` 前缀 + guid 指资源 .meta）是 Unity「生成dk」的输入。
只手写 Path 的 DK 会在下次全量重导出时被**静默清掉**（e255ed352f9 一次干掉 278 个）。
⇒ 两处都写。Display 是无序 list，末尾追加即可。
"""
import io
import os
import re
import shutil
import sys
import uuid

sys.stdout.reconfigure(encoding="utf-8")

CLIENT = r"C:\x3-project\client"
KB = r"C:\ADHD_agent\KB\产出-数值设计\X3_周年庆\美术_周年纪念卡道具图标"
ICONS = os.path.join(CLIENT, r"Assets\Res\UI\Spirits\ItemIcons")
DISPLAY = os.path.join(CLIENT, r"Assets\Editor\Config\DisplayKey\Display_Item.asset")
PATH = os.path.join(CLIENT, r"Assets\Res\Config\DisplayKey\Path_Item.asset")
META_SRC = os.path.join(ICONS, "icon_card_image_84.png.meta")
OBJDIR = "Assets/Res/UI/Spirits/ItemIcons"

# (KB 源文件, 落地文件名, DK 后缀, 排序锚 key, Display 里是否已存在)
JOBS = [
    ("icon_card_image_84.png", "icon_card_image_90.png", "90", "DK_icon_card_image_89", False),
    ("icon_card_image_85.png", "icon_card_image_85.png", "85", "DK_icon_card_image_84", False),
    ("icon_card_image_87.png", "icon_card_image_87.png", "87", None, True),   # 只改指，不新增
]


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read()


def lines_of(p):
    return read(p).split("\n")


def write_lines(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


report = []

# ---------- 1. 图落仓 + 造 .meta ----------
guids = {}
meta_tpl = read(META_SRC)
for src, dst, suf, _anchor, _exists in JOBS:
    s = os.path.join(KB, src)
    d = os.path.join(ICONS, dst)
    assert os.path.exists(s), "KB 缺图 " + s
    from PIL import Image
    im = Image.open(s)
    assert im.size == (256, 256) and im.mode == "RGBA", "%s 规格不对 %s %s" % (src, im.size, im.mode)
    shutil.copyfile(s, d)
    mp = d + ".meta"
    if os.path.exists(mp):
        g = re.search(r"^guid: ([0-9a-f]{32})", read(mp), re.M).group(1)
        report.append("%s 已有 .meta，复用 guid %s" % (dst, g[:8]))
    else:
        g = uuid.uuid4().hex
        m = meta_tpl
        m = re.sub(r"^guid: [0-9a-f]{32}", "guid: " + g, m, count=1, flags=re.M)
        m = re.sub(r"spriteID: [0-9a-f]{32}", "spriteID: " + uuid.uuid4().hex, m, count=1)
        with io.open(mp, "w", encoding="utf-8", newline="") as f:
            f.write(m)
        report.append("%s + .meta 新建（guid %s）" % (dst, g[:8]))
    guids[suf] = g

# ---------- 2. Display_Item：新增两条，改 87 的 guid ----------
dl = lines_of(DISPLAY)
added = []
for src, dst, suf, anchor, exists in JOBS:
    key = os.path.splitext(dst)[0]
    if exists:
        # 改 guid：定位该 key 的 entry，改它下面第一处 guid
        i = next(i for i, l in enumerate(dl) if l.strip() == "- key: " + key)
        for j in range(i, min(i + 6, len(dl))):
            if dl[j].strip().startswith("guid:"):
                old = dl[j].strip().split()[1]
                dl[j] = re.sub(r"guid: [0-9a-f]{32}", "guid: " + guids[suf], dl[j])
                report.append("Display %s guid %s → %s（原先指大卡面）" % (key, old[:8], guids[suf][:8]))
                break
    else:
        assert not any(l.strip() == "- key: " + key for l in dl), "Display 已存在 " + key
        added.append(key)
        while dl and dl[-1] == "":
            dl.pop()
        dl += ["  - key: " + key,
               "    type: Item",
               "    desc: Memorial card %s item icon" % suf,
               "    guid: " + guids[suf],
               "    exportCode: 0", ""]
if added:
    report.append("Display_Item 末尾追加 %s（Display 是无序 list，追加安全）" % added)
write_lines(DISPLAY, dl)

# ---------- 3. Path_Item：按排序位插入 + 改 87 objPath ----------
pl = lines_of(PATH)
vi = next(i for i, l in enumerate(pl) if l.strip() == "values:")

for src, dst, suf, anchor, exists in JOBS:
    dk = "DK_icon_card_image_" + suf
    objpath = "%s/%s" % (OBJDIR, dst)
    if exists:
        i = next(i for i, l in enumerate(pl) if l.strip() == "- key: " + dk and i > vi)
        assert pl[i + 1].strip().startswith("objPath:"), "87 的 objPath 行没紧跟 key"
        old = pl[i + 1].split("objPath:")[1].strip()
        pl[i + 1] = "      objPath: " + objpath
        report.append("Path %s objPath: %s → %s" % (dk, old.split('/')[-1], dst))
        continue

    assert not any(l.strip() == "- " + dk for l in pl[:vi]), "keys 段已有 " + dk
    # keys 段：插在锚之后
    ki = next(i for i, l in enumerate(pl[:vi]) if l.strip() == "- " + anchor)
    pl.insert(ki + 1, "    - " + dk)
    vi += 1
    # values 段：插在同一个锚的条目之后（锚的 key 行 + objPath 行 共 2 行）
    ai = next(i for i, l in enumerate(pl) if i > vi and l.strip() == "- key: " + anchor)
    pl.insert(ai + 2, "      objPath: " + objpath)
    pl.insert(ai + 2, "    - key: " + dk)
    report.append("Path 插入 %s（锚=%s，keys/values 同锚）" % (dk, anchor))

write_lines(PATH, pl)

# ---------- 4. 索引平行 + 单调性校验 ----------
pl = lines_of(PATH)
vi = next(i for i, l in enumerate(pl) if l.strip() == "values:")
keys = [l.strip()[2:] for l in pl[:vi] if l.strip().startswith("- DK_")]
vals = [l.strip()[len("- key: "):] for l in pl[vi:] if l.strip().startswith("- key: DK_")]
assert len(keys) == len(vals), "keys=%d values=%d 条目数不等" % (len(keys), len(vals))
bad = [(i, keys[i], vals[i]) for i in range(len(keys)) if keys[i] != vals[i]]
assert not bad, "索引不平行，前 3 处: %s" % bad[:3]
nonmono = [(i, keys[i - 1], keys[i]) for i in range(1, len(keys)) if keys[i] < keys[i - 1]]
report.append("校验：%d 条目逐下标平行 ✅；单调性乱序处 %d 个%s"
              % (len(keys), len(nonmono), ("（本次新增的 3 个 key 均未引入乱序）" if not any(
                  k in ("DK_icon_card_image_85", "DK_icon_card_image_90")
                  for _, _, k in nonmono) else "⚠️含本次新增")))

# ---------- 5. objPath 指向的文件真实存在 ----------
miss = []
for i, l in enumerate(pl):
    if l.strip().startswith("objPath:"):
        rel = l.split("objPath:")[1].strip()
        if "icon_card_image_" in rel:
            fp = os.path.join(CLIENT, rel.replace("/", os.sep))
            if not os.path.exists(fp):
                miss.append(rel)
assert not miss, "objPath 指向的文件不存在: %s" % miss
report.append("纪念卡图标类 objPath 指向的文件全部真实存在 ✅")

print("== 周年庆 批次17（纪念卡道具图标落地 + DK 注册）完成 ==")
for x in report:
    print("  +", x)
print("""
⚠️ 还要做的（本脚本不碰）：
  1. gdconfig 侧把 Item 180090 的 DK_Icon 从 DK_icon_card_image_84 改成 DK_icon_card_image_90
     —— 不改的话 180090 还是指着马戏那张图。
  2. Unity 里让新 DK 生效：Assets>Refresh → 目标目录 Reimport → **重启 Unity** →
     DisplayKey 面板 **先 LoadFromDisk 再 Save And Generate Code**（顺序反了会用旧内存覆盖磁盘、清掉新 DK）。
  3. 若客户端跑真实 AB 模式，新 DK 还需重打 AssetBundle 才显示（文件层没问题就别再翻配置）。
""")
