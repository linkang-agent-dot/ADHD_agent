---
name: feedback-prototype-is-the-asset-mapping-source
description: 原型里已有机器可读的素材映射（X3_SKIN_SRC 这类）就是真源——别用 phash 反查猜；抓声明时 Object.assign 追加块也算声明
metadata: 
  node_type: memory
  type: feedback
  originSessionId: 0213ed64-c73a-4cb3-b21e-bc2c661dfd3d
  modified: 2026-08-05T10:21:29.680Z
---

**交互原型（单文件 HTML）里通常已经写着「CSS 键 → 工程真身路径」的机器可读字典（本案 `X3_SKIN_SRC`，注释就是我自己写的"供断言反查，禁手改"）。要回答"这张图是仓里哪一张"，第一动作是读那个字典，不是跑感知哈希反查。**

**Why:** 2026-08-05 挖孔案实证。我要给程序出「原型素材键 → X3 `Spirits/` 路径」映射表，正则只抓了第一个 `const X3_SKIN_SRC = {…}` 字面量（35 条老通用皮），**漏了后面两个 `Object.assign(X3_SKIN_SRC, {…})` 追加块**（`x3_*` 补 17 条 + `x3t_*` 科技皮 26 条，共 78 条），于是误判"demo 没声明 `x3t_*`"→ 改用 10×10 均值 phash 对 7227 张 sprite 反查 → 出了 **11 组错值**（`x3t_slot` 写成 `Intelligence/…` 实为 `MechaMain/img_mecha_window_content2`；`x3t_glow_*` 写成 `CommonNew/MechaBtnBG` 实为 `ActvMecha/Common_Decorate_QualityLight_*`；另有 7 个键报"反查不到"其实全有声明）。力总拼 prefab 时以 demo 声明为准、绕开了我那张表，并在报告里点名"该文档待订正"——错值没造成实伤纯属他自查到位。

**How to apply:**
- 找映射先 `grep 'SKIN_SRC\|Object.assign\|ASSET_SRC'`，**把所有追加块 union 起来**再判"有没有声明"。判"字典里没有"之前先数一下声明块个数。
- phash 反查只当**没有声明时的兜底**，且判据要严：**汉明距离 ≤3 且尺寸完全一致**才算命中；只有距离小、尺寸差很多的一律当误配（本案 `x3t_close`→船只合金图标、`x3_vline_track`→`Role/FullLength` 人像，都是这么来的）。
- 交付这类表时标清**生成方式**（脚本从哪读的、校验过什么），别让下游分不出"声明"和"猜的"。

## 🔴 三条通用的（复盘"为什么会走到反查"得出，比上面的具体坑更值钱）
1. **「真源优先」不只管改东西，也管出文档。** 已有的 [[feedback_confirm_source_of_truth_before_edit]] 我只当成改配置的规矩用了。**任何会被下游当事实用的交付物（映射表/清单/口径表）都等同于写配置**，出之前先问"这事谁声明过"，而不是"我怎么测出来"。
2. **否定结论必须换一种方法复核。** 本案是"一次正则没抓到"→直接断定"demo 没声明"→基于这个否定另起一套方案。用产生结论的那个方法去信那个结论等于没验；只要补一句 `grep 'x3t_.*Spirits'` 就穿了。**"查不到 / 没有 / 不存在"这类判断，换工具再验一次才准发布。**
3. **「部分成功」的老脚本比报错的危险。** 本案 `export_assets.py` 的单字面量正则跑完打印 `src_mapped=35`，数字看着正常（正好等于 `x3_*` 条数），静默漏了 43 条，而且它之前用过几次都"对"。**复用自己的脚本时要有一条量级校验**（如"解析到的字典条数 vs 文中实际出现的键数"），否则它只会安静地少给你一半数据。

## 🔴 稀疏 worktree 下 `os.path.exists` 会把全部资源判成缺失
X3 这种巨型仓常用 sparse worktree（本案 `Spirits/` 只 checkout 了 `ActvDigKeys/`，其余目录只剩 `.meta`）。**校验"这张图在不在仓里"必须查 git 索引**：`git ls-tree -r --name-only <ref> -- <dir>` 拉清单再比对，用 `os.path.exists` 会 78/78 全报缺失。相关 [[workflow_x3_multiagent_worktree]] · [[reference_x3_worktree_cleanup]]

关联 [[feedback_prototype_ui_vs_scaffold]] · [[reference_x3_aidocs_index]] · [[project_x3_digkeys_porting]]
