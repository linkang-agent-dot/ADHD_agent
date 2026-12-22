"""把 bp_rewards.json 渲染成交付 README.md。"""
import json
d = json.load(open("bp_rewards.json", encoding="utf-8"))
t = d["totals"]; R = d["ratio"]
L = []
A = L.append
A("# 钓鱼BP三轨奖励：照抄万圣｜2026-11-10 13:00（Claude）")
A("")
A("> leader 11-10 定方向：照抄万圣组 171 的三轨奖励，航海罗盘 1057 按美元价值换成鱼饵 9201070，其余原样不动。BP 的积分途径、20 级门槛、两个付费包沿用 `BP常规积分_1038` 方案（已复核，见该目录 `复核_Claude_20261110.md`）。本文件只补奖励内容。")
A("")
A("## 换算口径")
A("")
A("|项目|值|出处|")
A("|---|---|---|")
A(r"|航海罗盘 1057|$684.90 ÷ 1201 = $0.5703/个（付费链实付）|`第3包_20261030\接手_20261105\单币价值_2041\单币价值_正文.md:202`|")
A(r"|鱼饵 9201070|$4.99 ÷ 25 = $0.1996/个（鱼饵补给实付）|鱼饵补给 4903077；`基础收益表_20261109\README.md:203`|")
A(f"|换算|1 罗盘 = {R:.3f} 鱼饵，每格四舍五入|两边都是实付口径，口径一致|")
A("")
A("每条线换算结果（整期合计）：")
A("")
A("|奖励线|万圣罗盘|→ 钓鱼鱼饵|鱼饵价值|")
A("|---|---|---|---|")
for k in ("免费", "高级", "至尊"):
    A(f"|{k}|{t[k][0]}|{t[k][1]}|${t[k][1] * 0.1996:.2f}|")
A(f"|合计|{sum(v[0] for v in t.values())}|{sum(v[1] for v in t.values())}|${sum(v[1] for v in t.values()) * 0.1996:.2f}|")
A("")
A("单格换算：罗盘 2→鱼饵 6、3→9、4→11、5→14、7→20（万圣至尊格「罗盘×5 + 罗盘×2」合并成鱼饵×20 一行）。")
A("")
A("## 表 1 `ActvBattlePassScore__BattlePassScoreReward`：新组 9230 共 20 行")
A("")
A("Count、UpgradePrice 照抄万圣 17101~17120。奖励列填奖励组号：「照抄」= 直接引用万圣原组（内容相同，不新建）；「新组」= 表 2 新建的组。")
A("")
A("|ID|Group|Level|Count|UpgradePrice|FreeReward|AdvanceReward|SuperReward|")
A("|---|---|---|---|---|---|---|---|")


def cell(r, k):
    return f"{r[k]}（照抄）" if r[k] == r[k + '源'] else f"**{r[k]}**（新组·{r[k + '说明']}）"


for r in d["bp"]:
    A(f"|{r['ID']}|9230|{r['Level']}|{r['Count']}|{r['UpgradePrice']}|{cell(r, '免费')}|{cell(r, '高级')}|{cell(r, '至尊')}|")
A("")
A(f"## 表 2 `Reward__Reward`：新建 {len({x['RewardID'] for x in d['reward_rows']})} 个奖励组、{len(d['reward_rows'])} 行")
A("")
A("除 ItemID、物品备注、MinNum 外，其他列（ItemType、MaxNum、DropType、权重等）一律照抄「照抄万圣行」那一行。")
A("")
A("|ID|RewardID|ItemID|物品|MinNum|照抄万圣行|")
A("|---|---|---|---|---|---|")
for x in d["reward_rows"]:
    A(f"|{x['ID']}|{x['RewardID']}|{x['ItemID']}|{x['备注']}|{x['MinNum']}|{x['照抄万圣行']}|")
A("")
A("## 查重（11-10 13:00 fetch 后）")
A("")
A("奖励组 82062300~82062333、奖励行 41008155~41008195：在 origin/dev `1156a932cdd`、origin/dev_festival `0911e60c17e`、origin/dev_festival_11 `f32baeb0b1d`、origin/qa `90e346886b3`、e8 HEAD `26a2ec301bb` 五处都没被占用。BP 行 923001~923020 的查重见 `BP常规积分_1038` 模型。查重不等于占号，落库前请 e8 再查一次。")
A("")
A("## 要提醒的地方")
A("")
A("1. **鱼饵回流 BP 积分**：BP 发的鱼饵用掉后每饵还能拿 20 BP 积分。双付费玩家整期多拿 462 饵 → 最多 9240 积分（约 4.6 级）；免费线 59 饵 → 1180 积分（约 0.6 级）。这是「BP 奖励帮 BP 升级」的小循环，量级可接受，正式满级率在整期账里一起算。")
A("2. 至尊 Lv1：万圣原格的表情「偷笑」15487 属于 26 万圣表情组，按 leader 11-10「黑五钓鱼不放万圣东西」换成**助力道具 9201071×1**。没有合格的表情可换：黑五表情 15490~15493 已是大富翁 BP P1~P4 的 Lv1 至尊奖励，15494「买买买」在黑五省省卡礼包里卖；阿米娜表情「上！」15406 是英雄秘密问答的全解锁成就奖，「吃月饼」19003 是中秋专属。外显在估值里一律不计，所以用一个钓鱼专属小材料代替，和现有钓鱼 BP「鱼饵 + 助力×1」的格子一致。")
A("3. 钻石 1002、冒险阅历等其余道具数量完全照抄万圣，没有重新定价。")
A("")
A(r"复现：`python -X utf8 gen_bp_rewards.py C:\x3p-wt-fishing-opt-20261105\gdconfig\tsv` → `bp_rewards.json`；`python -X utf8 render_readme.py` → 本文件。")
open("README.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print(len(L), "lines")
