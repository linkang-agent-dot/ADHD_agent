# 俱乐部 QTE 时间轴文本 key 约定（2026-11-12）

- **命名**：时间轴 json（`RoleF<角色>_<皮肤ID>_interact_intimate_qte.json`）的 `lines[].text` / `replies[].text` 引用 `TXT_HeroClubQte_<皮肤ID>_L<n>`（角色台词）和 `TXT_HeroClubQte_<皮肤ID>_R<n>`（玩家回应）。中文写在 json 的 `_zh` 字段里。
- **为什么手写进 Text 表**：这些 key 不来自任何配置表字段，CompositeI18n 扫描扫不到。所以直接在 `gdconfig/tsv/i18n/Text__Text.tsv` 末尾追加行，状态填 `AI`，16 个语言列全部填满。之后也别为它们跑扫描（见 x3-translation-automatic 陷阱 6）。
- **翻译注意**：俄语、乌克兰语、波兰语里，角色台词按女性说话人变位。玩家回应用不带性别的说法（「我在这儿」），避开主角性别。
- **流程**：在自己的 worktree 改，本地 ExportTable 退出码为 0，`i18n_leak_audit.py --tsv <wt>... --prefix TXT_HeroClubQte_<皮肤ID>_` 显示 0 block 后，开 MR 进 dev_festival。

| 皮肤 | key | MR | 状态 |
|---|---|---|---|
| 艾琳娜 104703 | L1「……等你好久。」/ L2「……别走了。」/ R1「我来了。」 | !5450（commit cfb57f559fd） | 2026-11-12 已合 dev_festival = cac993fa794 |
| 星璃 104404 | — | — | 未做 |
