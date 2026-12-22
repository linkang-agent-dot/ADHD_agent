# -*- coding: utf-8 -*-
r"""X3 client 仓 DK 注册通用工具：图落仓 + 造 .meta + Display/Path 两处写入 + 校验。

2026-08-25 周年纪念卡图标（90新增/85补注册/87改指）时第 N 次手写这套逻辑 → 固化。
配方来源 = memory `reference_x3_client_resources`，本工具把里面的铁律全部编码进断言。

用法：
  # 新增
  python x3_dk_register.py --ns Item --add DK_icon_card_image_90=<本地png> \
      --anchor DK_icon_card_image_90=DK_icon_card_image_89
  # 改指已有 DK 的 objPath（同时换 Display 的 guid）
  python x3_dk_register.py --ns Item --repoint DK_icon_card_image_87=<本地png>
  # 只校验不写
  python x3_dk_register.py --ns Item --verify-only

## 三个踩过的坑（2026-08-26 周年福箱图标）
1. 工具早期**没有 `--repo`**，而 argparse 允许前缀缩写 => 传 `--repo` 会被匹配成 `--repoint`，
   报 `ValueError: not enough values to unpack`（把仓路径当 `DK=png` 去 split）。**现已正式加上 `--repo`**。
2. `CLIENT` 默认取 `X3_CLIENT` 环境变量，否则硬编码主工作区 —— **主工作区常年落后几百提交、
   且常有别人未提交的改动**，图落进去等于污染别人工作区（我这次就落错了一次，得手动删干净）。
   => 一律显式 `--repo <你的 worktree>`；跑完看它打印的 `CLIENT =` 那行确认落对了。
3. **活动图标要 `--objdir Assets/Res/UI/Spirits/ActivityImg_Download`**，默认值是 ItemIcons（道具图标）。
   放错目录不会报错，但和同族资源分家、后续维护找不到。

`--ns` = DK 命名空间（Item / Activity / Memory / Model / …），决定写哪对 asset 文件。
⚠️ 道具图标走 Item、活动图标走 Activity，两套独立 namespace，填错**不显示**。

## 本工具编码进去的四条铁律
1. **Display 是真源**（`Assets/Editor/Config/DisplayKey/Display_*.asset`，key **不带** `DK_` 前缀 + guid 指资源 .meta）。
   只写 Path 的 DK 会在下次 Unity「生成dk」全量重导出时被**静默清掉**（e255ed352f9 一次干掉 278 个）。
   ⇒ 两处都写。Display 是无序 list，末尾追加即可。
2. **Path 必须按排序位插入，不能末尾追加**：`paths` 是 `SerializableSortedDictionary`，
   Unity 编辑器侧反序列化要求 key 单调递增，**遇到第一个比前一个小的就从那里起把后面全丢掉**（不报错）。
   ⇒ 必须给每个新 DK 指定 `--anchor`（插在哪个既有 key 之后）。
3. **索引平行铁律**：`keys` 段与 `values` 段**按下标配对**，不是靠 values 里的 `key:` 字段。
   新 DK 在两段里必须插在**同一个锚之后**，否则会按下标指到隔壁条目的图
   （症状：objPath 字面明明对，游戏里显示成别的图）。写完逐下标校验。
4. ★★**判"乱序"必须忽略大小写**（2026-08-25 血泪）：直接用 Python `<` 比较会把
   `DK_anniversary_wine` > `DK_AstrologyGacha_icon_Star` 这类**大小写差异报成乱序**——
   Path_Item 里这样的假阳性有 **51 处**，我第一次就当成事故报给了用户。
   忽略大小写后真乱序只有 3 处。⇒ 本工具只用 `.lower()` 比较。

5. ★★**不要把「第一处乱序之后必被丢弃」当结论**（2026-08-25 实测打脸，比 铁律2 更重要）：
   `Path_Activity.asset` 忽略大小写后有 **6 处乱序**（下标 195/437/842/1351/1395/1586），
   而其后 **1400 个 DK 都在正常用**（含现役的世界杯那批，下标 1477+）。
   ⇒ 「有序字典截断」是**记录在案的真事故**，但**不是「一道乱序就杀死后面全部」这么简单的机制**。
   本工具只**报事实**（新 key 下标 / 是否紧邻乱序处 / 既存乱序是历史状态），**不下判决**。
   红色误报会让人对红色脱敏——这比漏报更危险。
   实际插入位置的判据改成：**跟最近那批新增 DK 放在同一区段**（那批是能用的）。
"""
import argparse
import io
import os
import re
import shutil
import sys
import uuid

sys.stdout.reconfigure(encoding="utf-8")

CLIENT = os.environ.get("X3_CLIENT", r"C:\x3-project\client")


def paths_for(ns):
    return (os.path.join(CLIENT, "Assets", "Editor", "Config", "DisplayKey", "Display_%s.asset" % ns),
            os.path.join(CLIENT, "Assets", "Res", "Config", "DisplayKey", "Path_%s.asset" % ns))


def rd(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def wr(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


def ensure_meta(png_abs, template_dir):
    """给落仓的资源造 .meta：抄同目录**同扩展名**的现成 meta，换 guid（+ spriteID，如果有）。

    ⚠️ 模板必须同扩展名：png 是 TextureImporter（带 spriteID/压缩覆盖），
    `.bytes` 是 TextAsset（TextScriptImporter），`.gif` 是 DefaultImporter —— 抄错类型资源导不进来。
    （2026-09-07 周年表情：Emoticons 一个 DK 家族同时要 Gif/.bytes 和 Icon/.png 两种，
    原实现硬编码 `.png.meta` 模板，做不了 .bytes。）
    """
    mp = png_abs + ".meta"
    if os.path.exists(mp):
        return re.search(r"^guid: ([0-9a-f]{32})", io.open(mp, encoding="utf-8").read(), re.M).group(1)
    ext = os.path.splitext(png_abs)[1].lower()          # 如 .png / .bytes / .gif
    tpl = None
    for f in sorted(os.listdir(template_dir)):
        if f.lower().endswith(ext + ".meta") and os.path.join(template_dir, f) != mp:
            tpl = io.open(os.path.join(template_dir, f), encoding="utf-8").read()
            break
    assert tpl, "同目录找不到可抄的 %s.meta 模板: %s" % (ext, template_dir)
    g = uuid.uuid4().hex
    m = re.sub(r"^guid: [0-9a-f]{32}", "guid: " + g, tpl, count=1, flags=re.M)
    m = re.sub(r"spriteID: [0-9a-f]{32}", "spriteID: " + uuid.uuid4().hex, m, count=1)
    with io.open(mp, "w", encoding="utf-8", newline="") as f:
        f.write(m)
    return g


def verify(path_asset, new_keys=()):
    pl = rd(path_asset)
    vi = next(i for i, l in enumerate(pl) if l.strip() == "values:")
    keys = [l.strip()[2:] for l in pl[:vi] if l.strip().startswith("- DK_")]
    vals = [l.strip()[len("- key: "):] for l in pl[vi:] if l.strip().startswith("- key: DK_")]
    assert len(keys) == len(vals), "keys=%d values=%d 条目数不等" % (len(keys), len(vals))
    bad = [(i, keys[i], vals[i]) for i in range(len(keys)) if keys[i] != vals[i]]
    assert not bad, "索引不平行，前 3 处: %s" % bad[:3]
    # 铁律4：忽略大小写判乱序
    non = [i for i in range(1, len(keys)) if keys[i].lower() < keys[i - 1].lower()]
    print("  校验：%d 条目逐下标平行 ✅" % len(keys))
    if non:
        print("  ⚠️ 既存真乱序 %d 处，第一处在下标 %d（%s > %s）"
              % (len(non), non[0], keys[non[0] - 1], keys[non[0]]))
    for k in new_keys:
        idx = keys.index(k)
        # ⚠️ 别断言「第一处乱序之后必被丢弃」——2026-08-25 实测 Path_Activity 有 6 处乱序、
        #    第一处在下标 195，而其后 1400 个 DK（含现役的世界杯那批 1477+）都在正常用。
        #    「有序字典截断」是记录在案的真实事故，但不是这么简单的机制。这里只报事实，不下判决。
        near = [j for j in non if abs(j - idx) <= 2]
        print("  %-46s 下标 %d/%d%s" % (k, idx, len(keys),
              ("  ⚠️ 紧邻乱序处 %s，人工确认它和左右邻居的排序" % near) if near
              else "  ✅ 未引入新乱序"))
    if non:
        print("  （文件既存乱序 %d 处，下标 %s —— 这是历史状态，不是本次引入）" % (len(non), non))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ns", required=True)
    ap.add_argument("--add", action="append", default=[], metavar="DK=png")
    ap.add_argument("--anchor", action="append", default=[], metavar="DK=锚DK")
    ap.add_argument("--repoint", action="append", default=[], metavar="DK=png")
    ap.add_argument("--objdir", default="Assets/Res/UI/Spirits/ItemIcons")
    ap.add_argument("--repo", default=None,
                    help="client 仓根（或直接给 .../client）。不传则用 X3_CLIENT 环境变量，再不传就落主工作区——那里常年落后且有别人在途改动，别默认用它")
    ap.add_argument("--verify-only", action="store_true")
    a = ap.parse_args()
    global CLIENT
    if a.repo:
        _r = a.repo.rstrip("\\/")
        CLIENT = _r if os.path.basename(_r) == "client" else os.path.join(_r, "client")
    print("CLIENT =", CLIENT)

    disp, path = paths_for(a.ns)
    for p in (disp, path):
        assert os.path.exists(p), "找不到 " + p
    if a.verify_only:
        verify(path)
        return 0

    anchors = dict(x.split("=", 1) for x in a.anchor)
    dstdir = os.path.join(CLIENT, a.objdir.replace("/", os.sep))
    os.makedirs(dstdir, exist_ok=True)

    jobs = []
    for spec, kind in [(x, "add") for x in a.add] + [(x, "repoint") for x in a.repoint]:
        dk, src = spec.split("=", 1)
        assert dk.startswith("DK_"), "DK 名必须带 DK_ 前缀: " + dk
        if kind == "add":
            assert dk in anchors, "新增 %s 必须给 --anchor（Path 是有序字典，不能末尾追加）" % dk
        # 落仓文件名 = DK 去前缀 + **源文件的扩展名**（不再硬编码 .png）：
        # Emoticons 一个 DK 家族同时要 Gif/<名>.bytes 和 Icon/icon_global_<名>.png（2026-09-07）
        fname = dk[len("DK_"):] + os.path.splitext(src)[1].lower()
        dst = os.path.join(dstdir, fname)
        # 同步到另一分支时，图和 meta 是先原样放进去的（保留同一个 guid），这时源和目标是同一个文件，跳过复制
        if not (os.path.exists(dst) and os.path.samefile(src, dst)):
            shutil.copyfile(src, dst)
        guid = ensure_meta(os.path.join(dstdir, fname), dstdir)
        jobs.append((kind, dk, fname, guid))
        print("  落仓 %s → %s/%s (guid %s)" % (os.path.basename(src), a.objdir, fname, guid[:8]))

    # Display
    dl = rd(disp)
    for kind, dk, fname, guid in jobs:
        key = dk[len("DK_"):]
        exist = [i for i, l in enumerate(dl) if l.strip() == "- key: " + key]
        if exist:
            i = exist[0]
            for j in range(i, min(i + 6, len(dl))):
                if dl[j].strip().startswith("guid:"):
                    dl[j] = re.sub(r"guid: [0-9a-f]{32}", "guid: " + guid, dl[j])
                    print("  Display %s guid → %s" % (key, guid[:8]))
                    break
        else:
            assert kind == "add", "--repoint 的 %s 在 Display 里不存在" % dk
            while dl and dl[-1] == "":
                dl.pop()
            dl += ["  - key: " + key, "    type: " + a.ns, "    desc: ",
                   "    guid: " + guid, "    exportCode: 0", ""]
            print("  Display 追加 %s" % key)
    wr(disp, dl)

    # Path
    pl = rd(path)
    vi = next(i for i, l in enumerate(pl) if l.strip() == "values:")
    for kind, dk, fname, guid in jobs:
        objpath = "%s/%s" % (a.objdir, fname)
        if kind == "repoint":
            i = next(i for i, l in enumerate(pl) if i > vi and l.strip() == "- key: " + dk)
            assert pl[i + 1].strip().startswith("objPath:"), "objPath 行没紧跟 key"
            pl[i + 1] = "      objPath: " + objpath
            print("  Path %s objPath → %s" % (dk, fname))
            continue
        anc = anchors[dk]
        assert not any(l.strip() == "- " + dk for l in pl[:vi]), "keys 段已有 " + dk
        ki = next(i for i, l in enumerate(pl[:vi]) if l.strip() == "- " + anc)
        pl.insert(ki + 1, "    - " + dk)
        vi += 1
        ai = next(i for i, l in enumerate(pl) if i > vi and l.strip() == "- key: " + anc)
        pl.insert(ai + 2, "      objPath: " + objpath)
        pl.insert(ai + 2, "    - key: " + dk)
        print("  Path 插入 %s（锚=%s，keys/values 同锚）" % (dk, anc))
    wr(path, pl)

    verify(path, [dk for k, dk, _, _ in jobs if k == "add"])

    miss = [l.split("objPath:")[1].strip() for l in rd(path)
            if l.strip().startswith("objPath:")
            and not os.path.exists(os.path.join(CLIENT, l.split("objPath:")[1].strip().replace("/", os.sep)))]
    print("  objPath 指向缺失的文件：%d 个%s" % (len(miss), ("（前3：%s）" % miss[:3]) if miss else " ✅"))
    print("""
🔴🔴🔴 第一优先：改完引用新 DK 的配置后，**本地链路必须跑**
   CLIENT_PATH=C:/x3-project/client python <gdconfig>/Tools/table_exporter/copy_numeric_files.py
   它把导表生成的 tableResInfo.txt 搬进客户端——那份是 DK 白名单，
   名单里没你的 DK 就**一定显示不出来**（jolt 导表自动做，本地 --only_gen 不做）。
   ⚠️ Edit 模式下闸门不激活，在 Edit 里测「能解析」是**假绿灯**，必须 Play 模式验。
   查法：grep 你的DK名 client/Assets/Editor/Config/tableResInfo.txt

🔴🔴 **默认不要点 DK 面板的 `Save And Generate Code`（也别点 `Save`）**
   （2026-09-23 按仓内 AIDocs/common-rules/displaykey.md 改正：旧版这里写「必须去点 Save」是错的）
   本工具已把 Display_*.asset + Path_*.asset 两处写齐，不需要 Save。
   Save 会以 Display 为唯一数据源**全量重建 Path**，把只在 Path 里的条目（含别人刚加的新 DK）静默批量删掉；
   Unity 开着时 pull 过更不许 Save。
   ✅ 收口改跑（cwd=C:/x3-project）：
      py .claude/skills/displaykey/scripts/displaykey_gate.py --feature-done
   万一确需点 Save：先跑同脚本 `--pre-save`（孤儿扫描 + guid 校验）全绿再点。
   ⚠️ 显示不出时，**症状不是白图，是显示成别的活动的图**（查不到→组件沿用上一次的 sprite），
      极容易误判成「DK 映射错位」而往排序/下标平行性上死磕。
   定性手法（别猜，问运行中的客户端）：
      client.py invoke --type "TFW.DisplayKeyExtension" --member "ToDisplayKeyAssetPath" \
        --kind call --args "DK_xxx" --arg-types "System.String"
      新 DK 返 "" 而老 DK 正常 = 闸门问题；再测别人同批新增的 DK，
      它插入位置不同却一起返 "" ⇒ 排除排序/下标一切嫌疑。
   跑真实 AB 模式的话，过了闸门还需重打 AssetBundle。""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
