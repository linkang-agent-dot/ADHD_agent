我只读了文件，没有运行或写入任何东西。这轮改动没有新的 P0/P1，静态提案可以转给用户。

**核对结果：**
- **托盘**：`proposal.json` 记录 `batch_tray [98,710,654,190]`、`batch_cell 68`、grid 5×2，来源写的是"现有完整 wood 面板，旋转 90°，16px 九宫格"。在 `after-new.png` 里，原来 parchment 的"翼"已经没了。木色比之前暗，主卡和奖励单元仍是视觉第一层级。
- **数量 1**：每格都显示角标"1"，和你说的 ItemUnitView 规则（showAmount=true，hideAmount=0，只有 ≤0 才隐藏）一致。
- **内边距**：`build_static.py:39` 里金币用 `.76`，鱼饵用 `.84`，和你描述的一致。金币和紫色鱼饵框的视觉占比现在基本平衡。
- **间距**：提示在 `build_static.py:42` 的 y=923。托盘底 900，鱼篓 alpha 顶约 955（`basket_projected_alpha_top`），留 55px。提示底约 934，离篓顶约 21px，图上没有贴边或重叠。
- **场景/遮罩**：配准 192/204 内点，鱼篓锚点固定，`shade_alpha 0.6` 记为原本就有的值，不是这次新加的。10 鱼记为 `actual result.batch`，不是目标进度。NEW 记为只出现在首获变体（`main_new_flag:false`，`new_variant_only:true`），`compare.png` 的常规版里也没有 NEW。
- **保护文件**：`results.json` 显示 `protected_unchanged: true`，index、revision-v2 源码和 3 个 mp4 的 hash 都在列表里。errors 和外部请求都是空的。
- **关闭动作**：`close_proposal` 写的是"after approval: card shrinks toward fixed basket mouth"，只是方案描述，没有接入。

**剩一个视觉 P2，不阻塞**：托盘里枪鱼、鲨鱼这类细长鱼的图标在 68px 格里显得偏小、留白多，和胖体型的鱼看起来大小不一。这是图标资产本身的问题，留给用户判断。