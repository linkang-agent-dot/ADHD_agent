# `check_prefab_diff.py` 的设计依据与判定陷阱

> 从 `SKILL.md` §1 步骤 4 下沉（2026-08-27）。**动手时不必读本篇** —— 主文件已给「跑什么命令 / 输出哪两部分 / 命中后怎么办」，够用了。
>
> 本篇回答的是另一类问题：**这个脚本为什么这样设计、它会不会烦到你、以及命中之后最容易犯的那个判定错误。** 只在下面三种情况下读：
>
> - 你打算跳过这一步，想先知道跳过的代价
> - 脚本报了东西，你要判断它是不是有害
> - 你要改这个脚本，或想给它加新的语义规则

## 1. 为什么全形态只能靠清单、不能靠规则

输出的第 2 部分是**节点清单**而不是一组「可疑模式」判定，这是实测后的选择：

| 属性 | 为什么当不了信号 |
|---|---|
| `m_AnchoredPosition` | 近半年有大量正常改动，改位置本就是日常操作 |
| `m_Text` | 覆写成空在本工程是**常态** —— 运行时由 `languageKey` 驱动，`UIMechaDungeonGetCard/BtnConfirm` 即如此 |
| `m_Enabled` | **语义足够明确**，所以才配得上第 1 部分的专项待遇 |

复核这三类的改动量级：

```bash
git log --no-merges --since=<半年前> -p -- 'client/Assets/Res/UI/Prefab/*.prefab' \
  | grep -c '^+.*m_AnchoredPosition'
```

所以清单的定位是：**它不判断改得对不对，只回答「这是不是你要改的节点」**。正因为放弃了语义判定，它才能覆盖全部副作用形态 —— 位置错位、`m_Material` 被换、层级变动都在内，不需要为每种形态各写一条规则。

**两条试过但无效的判据，别再走一遍**：

1. **给排版类属性加语义规则** —— 上表已说明，正常改动淹没信号。
2. **「孤立性」判据**（该 target 在本次 diff 里只有 `m_Enabled` 一条改动、没有配套排版改动）—— 两起事故确实都是孤立的（各 1 条），但抽 6 个合法的形态 A 提交对照，`propertyPath` 总数是 2/1/1/1/2/2，**合法改动里同样有孤立的禁用，区分不开**。

## 2. 为什么给的是可执行断言，而不是又一条提醒

2026-08-25 已经往步骤 6 加过「审 diff 归三堆」的**文字规则**并配了回归 eval，**08-26 照犯** —— 复发提交的父提交里就有那条规则。

**规模不是主因**：`9ebe941ff9e` 全部 diff 只有 149 行（复核：`git show 9ebe941ff9e | grep -c '^[+-]'`），人工完全审得过来，照样漏。同一 diff 里 6 处 Unity 自动补齐的无害字段（`verticalLayout` / `customVideoRootRect` / `onlyRootCanvas` 等）为那 1 行有害改动提供了掩护。

**成本也不是理由** —— 聚合把它压掉了：

```bash
# cf5d27d007c：约 4.8 万行 prefab diff，聚合后只剩 5 个条目（1 高危 + 1 折叠 + 3 清单）
python client/.claude/skills/ui-prefab-headless/scripts/check_prefab_diff.py cf5d27d007c
# 该提交的 diff 规模复核：
git show cf5d27d007c -- '*.prefab' | grep -c '^[+-]'    # 2026-08-27 基线 47978
```

近三月抽样 120 个提交，清单条目数**中位数 0、95% 不超过 5 条**。实测能完整复现 X3NEW-2739 当初靠人工排查才发现的那「3 条与需求无关的覆写」（1 条 Tips 禁用 + 2 条 `UIPirateInvasionWarning` 的 `m_Text`）。

## 3. 它已挂进 `.githooks/pre-commit` 第 5 道闸（含存量复核命令）

暂存 UI prefab 时自动跑，**不必记得发起**。

为什么必须自动：2026-08-27 实测 3 个 agent 样本改既有 prefab 的执行计划，**只有 1/3 会自发跑这个脚本**，2/3 用的是已实证会漏的人工「审 diff 分三堆」（其中 1 个还误判"我这条路不涉及 `LoadPrefabContents` 的 Awake 副作用"从而认为无需检查）。靠「记得发起」必然漏掉 2/3。

**它不判定对错，只让人知道并由人选。** 禁用组件本身完全合法 —— 存量很大，合法与否取决于意图、机器判不了：

```bash
# 全仓 UI prefab 的禁用存量（2026-08-27 基线 1195 条 / 299 个 prefab，跑完只对比"结构变没变"）
git grep -c "m_Enabled: 0" -- 'client/Assets/Res/UI/Prefab/*.prefab' \
  | awk -F: '{s+=$2;n++} END{print s" 条 / "n" 个 prefab"}'
```

三档行为：

| 场景 | 行为 |
|---|---|
| 没暂存 prefab / 没有可见组件被禁用 | **完全静默**（绝大多数提交走这条） |
| 检出 + **人在终端**（有 tty） | 打印清单 + 问一句；**只有人答 `n` 才中止** —— 中止是人选的，不是脚本判的 |
| 检出 + **无 tty**（agent / IDE / GUI） | 打印清单 + 明确要求 agent **转告用户并等确认**，不中止。实测 Bash 工具下无 `/dev/tty`，而三起事故恰好全在 agent 场景 |

关掉：`SKIP_PREFAB_NOTICE=1 git commit ...` —— ⚠️ **同一个变量也守卫着第 6 道闸**（`check_savedata_paths.py`，见 SKILL.md §1 步骤 4），关一个等于两个都关。CI 自动跳过；超时 15s 自动中止（实测最坏 462ms）。

## 4. 三条降噪 —— 让它只在该出声时出声

- **新建 prefab 内的禁用一律不报** —— 新建件怎么配都是设计意图，不存在「误改既有元素」。三起事故的 prefab **全是既有文件（新建 = 0）**，所以这一刀零漏报。实测 `8910242f415` 的 78 处禁用 → **0 输出**
- **布局 / 逻辑组件折叠成一行** —— 禁 `HorizontalLayoutGroup` 改手动摆位、禁 `RectTransformScaleParent` 都是常规手法；只有 `TFWText` / `TFWImage` 这类**看得见的**组件才逐条列出，因为三起事故禁的全是 TFWText。`cf5d27d007c` 的两处命中就被自动分成了「TxtCount 的 TFWText 要看」+「RewardGroup 的 HorizontalLayoutGroup 已折叠」
- **只剩折叠项时直接按通过退出**（exit 0）

**打扰率约 4.6%** —— 近半年的 prefab 提交里只有一小部分会提示一行。复跑：

```bash
# 对近半年每个 prefab 提交跑一遍，数 exit 1 的比例
for c in $(git log --no-merges --since=<半年前> --format=%H -- '*.prefab'); do
  python client/.claude/skills/ui-prefab-headless/scripts/check_prefab_diff.py "$c" >/dev/null 2>&1 || echo "$c"
done | wc -l
```

**别因为嫌烦跳过这一步** —— 绝大多数情况它一个字不说，会说话的那一小部分正是三起线上事故所在的那一类。

剩下真正需要看一眼的，确认是有意的就在 commit message 里写明禁用了什么、为什么 —— **到此为止，不用改任何东西**。想看被折叠的明细加 `--verbose`，想连新建件一起查加 `--include-new`。

## 5. 判定陷阱：拿模板节点的 rect 推断克隆体的可见性

**这是命中之后最容易犯的错，比漏检更危险 —— 它输出的是「安全」结论，会让人放心。**

2026-08-27 的 A/B 对照实测里，10 个样本中有 1 个**正确检出了** `TxtCount` 那条禁用，却判定为「低风险、无可观测影响」，理由是「`Item` 节点的 rect 在 UIManufacture 实例上早已被覆盖成零尺寸，所以这节点本来就不可见」。

**这个理由不成立** —— `Item` 正是 `UIResource.cs` 里的 `m_GoItemTemplate`（克隆模板），而两种属性的传播方式**相反**：

| 属性 | 模板上的值 | 克隆体 |
|---|---|---|
| `rect`（尺寸 / 锚点） | 零尺寸是**正常的**，模板不参与显示 | 父节点挂 `LayoutGroup` 时由它**强制接管** anchor / position / sizeDelta，与序列化值无关（实证：`UIResource` 的 `Root` 挂 `GridLayoutGroup`，`m_CellSize {192,52}` / `m_Spacing {50,10}`） |
| `m_Enabled` | 被禁用 | `Object.Instantiate` **原样复制**；刷新代码通常只设 `.text`（`UIResourceItem.Refresh()` 即如此，连 `SetColorToWhiteOrGreen` 也只改 `.color`），**从不重置 `.enabled`** → 每个克隆体都不渲染 |

**而且那个"零尺寸"论据本身也是空的**：源 `UIResource.prefab` 里 `Item` 的 RectTransform 原本就是 `m_AnchorMin/Max {0,0}` + `m_AnchoredPosition {0,0}` + `m_SizeDelta {0,0}`，UIManufacture 实例上那 6 条覆盖**逐字等于源值，是 no-op**。

**排查时先比对覆盖值与源值** —— 一堆"看起来在改布局"的 override 可能什么都没改，据它们推断行为会直接跑偏。

这与 SKILL.md §3.0 那张表是同一条分界线：**`m_SizeDelta` 是序列化输入，`rect` 是布局输出。** 从 YAML 读到模板的零尺寸就推断"不可见"，等于把输入当成了输出。

**禁用模板节点上的组件是后果最重的一种（传播到全部克隆体），却因为模板自身不可见而最容易被误判为无害。**

## 6. 脚本看不到的两类（别把「脚本通过」当成作用域没问题）

- **代码层作用域** —— 如 `UIHUDMapWidgets.EnableWidget(false)` 空参数时关掉全部 HUD 挂件，那在 `.cs` 里、不在 prefab diff 里，本脚本永远不报
- **分支存量** —— 只看本次 diff。已躺在你分支上的坏覆盖不会报

这两条也印在脚本的检出输出里 —— 放在那里而不是只写进本文，是因为 hook 自动跑时没人会打开脚本文件或本篇文档。
