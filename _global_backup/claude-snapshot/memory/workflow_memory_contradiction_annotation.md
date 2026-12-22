---
name: workflow-memory-contradiction-annotation
description: memory 之间 / memory 与官方文档说法矛盾时的回写法——只加标注不删原文、判不出的标🔴未统一、裁定表放 skill references；以及 skill 化时顺带产出裁定表的做法（2026-09-23 定型）
metadata:
  node_type: memory
  type: workflow
  originSessionId: 4b567d8c-e6f8-4f82-a8a3-5cf2d4bbe986
  modified: 2026-09-23T09:06:46.661Z
---

# memory 矛盾裁定回写法（2026-09-23 六个流程 skill 化时定型）

**触发**：把一段流程 skill 化、或读多份 memory 发现同一件事说法不一。

**做法**
1. **裁定表先落在 skill 的 `references/<conflicts>.md`**：每条 = 两边说法 / 依据 / 以谁为准。真源优先级：官方文档（配置仓 `x3_skill_merge.md`、`AIDocs/common-rules/*`、源代码）> 更晚日期的 memory > 更早的 memory。
2. **回写 memory 只做加法**：在被推翻的段落紧后加一行 `> ⚠️ <日期> 已作废/已修正：<一句话新结论>；裁定依据=<路径>；详见 skill <名> references/<文件>`。原文保留，让人知道以前为什么那么想。
3. **判不出对错的不拍板**：每一处都加 `> 🔴 <日期> 口径未统一：另见 <另一处> 写 X；用前现查 <怎么查>`。
4. **frontmatter description 里的过期结论要重写**（加不了 `>` 标注，直接改并标「<日期> 修正：原写 …」）。
5. **不碰 MEMORY.md**（索引另走精简流程 [[reference_memory_index_archive]] 头部规则）；多 agent 并行时**给每个 agent 划死可写文件集**，二级索引 / 工具目录 / topic 文件三类分给不同 agent，避免撞写。
6. 整节都错的段落（如「Ctrl+T 重建 Path」「tableResInfo 是 master」）标注后要**排进下一次 topic 文件合并重写**，别长期靠标注读。

**为什么**：删原文会让后来人重犯同一个推理错误；但只加标注读起来会绕，所以必须配合定期合并重写。

2026-09-23 实例：81 条标注进 23 份 memory + 2 份 KB，11 处🔴未统一（52003 单价 / ExportTable 写不写 client / gdconfig 工作区读新仓还是老仓 / iceberg 前缀）。关联 [[workflow_repo_skill_thin_wrapper]]
