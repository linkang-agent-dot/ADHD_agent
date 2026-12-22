# -*- coding: utf-8 -*-
r"""周年庆 块A 批次16：解掉「纪念卡 84 在两个分支上是两张不同的卡」这颗雷。

用户 2026-08-25：「这个你有空的时候可以直接改配置」

## 雷是什么
| | 180084 / MemorialCard 84 | 180090 / MemorialCard 90 |
|---|---|---|
| `origin/dev` | **鎏金魅影（马戏）** | 月下定心（周年凌霜） |
| `origin/dev_festival` | 被改成**月下定心** | 月下定心（**和 84 完全重复**） |

⇒ dev_festival 合回 dev 时，`180084` 这一行会把 dev 上的马戏卡覆盖成周年卡。
   受害者 = 马戏珍宝集市 `ActvExchange 134315`（300 勋章档）和 `134413`（3000×1202 档），
   还有马戏成就礼包 `Reward 组 1028035/1028036` —— 这四处本来发「鎏金魅影」，合并后会发出周年卡。

⚠️ 台账里记的旧状态是「dev_festival 没有 90」，**现已过时**：90 后来被补上了，
   所以现在是「84 和 90 两张一模一样的月下定心」，不是「只有 84」。修之前一定重查。

## 修法 = 让 dev_festival 的 84 回到 dev 那版，周年侧的引用全部改指 90
两行的唯一实质差别是 `c8 UseParameter`（=MemorialCard 主键）：84→84、90→90，其余字段一致。
1. `Item 180084` + `MemorialCard 84` **逐字还原成 origin/dev 的版本**（鎏金魅影/马戏节获取/道具-马戏节）
2. 周年侧所有指向 180084 的引用 → **180090**
3. 马戏侧指向 180084 的引用 **原样不动**（它们要的就是鎏金魅影）

## 逐条判定（脚本按白名单/黑名单硬编码，不做模糊匹配）
| 引用处 | 归属 | 处置 |
|---|---|---|
| `ActvExchange 134315`（1343 马戏珍宝集市 300勋章） | 马戏 | **不动** |
| `ActvExchange 134413`（1344 马戏，3000×1202） | 马戏 | **不动** |
| `Reward 组 1028035 / 1028036`（行 15920734/15920738 马戏成就礼包） | 马戏 | **不动** |
| `ActvExchange 134801`（1348 巡游集市 W1「【W1 凌霜】纪念卡」） | 周年 | → 180090 |
| `ActvExchange 134603`（1346 珍宝集市「月下定心」） | 周年 | → 180090 |
| `Reward 组 62011-62014`（大富翁 W1 奖池） | 周年 | → 180090 |
| `Reward 组 62201-62205`（福箱池1 跨服榜档位奖） | 周年 | → 180090 |
| `Reward 组 62401-62405`（大富翁 W1 拆分后奖池） | 周年 | → 180090 |
| `Reward 组 1028039-1028044`（W1 凌霜成就礼包 6 档） | 周年 | → 180090 |
| `Reward 组 62902`（W1 凌霜） | 周年 | → 180090 |

`Hero__HeroSkill.tsv` 里的 `10180084` 是技能主键的数字巧合，**不是道具引用**，不碰。

## 🟡 顺带暴露、但本批不修的一条
`Item 180090` 的图标 DK 写的是 **`DK_icon_card_image_84`** ——修完之后 180084(鎏金魅影) 与
180090(月下定心) 会共用同一个图标 DK，客户端里周年凌霜卡会显示成马戏卡的图。
正解 = 给 180090 单独一个 `DK_icon_card_image_90` 并注册。
**但 DK 注册要写 `C:\x3-project`，那边还在别人的合并冲突里** ⇒ 留在 DK 清单当待办，别在这批里写一个没注册的名字（写了图更是空的）。
"""
import io
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
REPO = os.environ.get("ANNIV_REPO", r"C:\x3\gdconfig-anniversary-20260824")
T = lambda n: os.path.join(REPO, "tsv", n)

CIRCUS_KEEP_EXCHANGE = {"134315", "134413"}          # 马戏：原样不动
CIRCUS_KEEP_REWARD_ROWS = {"15920734", "15920738"}   # 马戏成就礼包
ANNIV_EXCHANGE = {"134801", "134603"}                # 周年：改指 90
ANNIV_REWARD_GROUPS = (
    [str(g) for g in range(62011, 62015)]
    + [str(g) for g in range(62201, 62206)]
    + [str(g) for g in range(62401, 62406)]
    + [str(g) for g in range(1028039, 1028045)]
    + ["62902"]
)


def read(p):
    with io.open(p, "r", encoding="utf-8", newline="") as f:
        return f.read().split("\n")


def write(p, lines):
    tmp = p + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as f:
        f.write("\n".join(lines))
    os.replace(tmp, p)


def dev_row(path, rid):
    """从 origin/dev 取一整行（逐字还原用）。"""
    import subprocess
    out = subprocess.run(["git", "show", "origin/dev:" + path],
                         capture_output=True, cwd=REPO).stdout.decode("utf-8", "replace")
    for l in out.split("\n"):
        f = l.split("\t")
        if f and f[0] == rid:
            return l
    return None


report = []

# ---------- 1. Item 180084 还原成 dev 版 ----------
p = T("Item__Item.tsv")
lines = read(p)
src = dev_row("tsv/Item__Item.tsv", "180084")
assert src, "origin/dev 上取不到 Item 180084"
assert "鎏金魅影" in src, "origin/dev 的 180084 不是鎏金魅影，情况有变，停手人工确认"
hit = 0
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] == "180084":
        assert "月下定心" in l, "工作区 180084 已不是月下定心，可能已被别人修过，停手"
        lines[i] = src
        hit += 1
assert hit == 1, "Item 180084 匹配到 %d 行" % hit
write(p, lines)
report.append("Item 180084 已逐字还原成 origin/dev 版（鎏金魅影·道具-马戏节·马戏节活动获取）")

# ---------- 2. MemorialCard 84 还原成 dev 版 ----------
p = T("MemorialCard__MemorialCard.tsv")
lines = read(p)
src = dev_row("tsv/MemorialCard__MemorialCard.tsv", "84")
assert src, "origin/dev 上取不到 MemorialCard 84"
assert "鎏金魅影" in src, "origin/dev 的卡 84 不是鎏金魅影，停手"
hit = 0
for i, l in enumerate(lines):
    f = l.split("\t")
    if f and f[0] == "84":
        lines[i] = src
        hit += 1
assert hit == 1, "MemorialCard 84 匹配到 %d 行" % hit
write(p, lines)
report.append("MemorialCard 84 已逐字还原成 origin/dev 版")

# ---------- 3. ActvExchange：周年两档改指 180090 ----------
p = T("ActvExchange__ActvExchange.tsv")
lines = read(p)
moved, kept = [], []
for i, l in enumerate(lines):
    f = l.split("\t")
    if len(f) > 3 and f[3] == "180084":
        if f[0] in ANNIV_EXCHANGE:
            f[3] = "180090"
            if len(f) > 4 and f[4].strip():
                f[4] = "月下定心（纪念卡）"       # 备注列同步，别留旧名
            lines[i] = "\t".join(f)
            moved.append(f[0])
        else:
            assert f[0] in CIRCUS_KEEP_EXCHANGE, "出现未登记的 180084 兑换行 %s，停手人工判定" % f[0]
            kept.append(f[0])
write(p, lines)
report.append("ActvExchange 改指 90: %s ｜ 马戏原样保留: %s" % (moved, kept))

# ---------- 4. Reward：按组白名单改指 180090 ----------
p = T("Reward__Reward.tsv")
lines = read(p)
moved, kept = 0, []
for i, l in enumerate(lines):
    f = l.split("\t")
    if len(f) > 3 and f[3] == "180084":
        if f[1] in ANNIV_REWARD_GROUPS:
            f[3] = "180090"
            f[4] = "月下定心（纪念卡）"
            lines[i] = "\t".join(f)
            moved += 1
        else:
            assert f[0] in CIRCUS_KEEP_REWARD_ROWS, \
                "出现未登记的 180084 奖励行 id=%s 组=%s，停手人工判定" % (f[0], f[1])
            kept.append(f[1])
write(p, lines)
report.append("Reward 改指 90: %d 行 ｜ 马戏原样保留组: %s" % (moved, sorted(set(kept))))

print("== 周年庆 批次16（纪念卡 84 分支冲突修复）完成 ==")
for x in report:
    print("  +", x)
print("""
修完后 dev_festival 与 dev 在 180084 / MemorialCard 84 上**逐字一致** ⇒ 合并不再改写马戏卡。
周年凌霜卡统一走 **180090 / MemorialCard 90**。

🟡 遗留（本批不修，已进 DK 清单待办）：
   Item 180090 的图标 DK 仍写着 DK_icon_card_image_84，与马戏卡共用一张图。
   要给它单独的 DK_icon_card_image_90 并在 client 仓注册——client 仓当前不可写。
""")
