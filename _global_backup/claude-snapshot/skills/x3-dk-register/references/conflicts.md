# 口径裁决：我们 memory / 家目录工具 vs 仓内 displaykey 权威

仓内权威 = `C:\x3-project\AIDocs\common-rules\displaykey.md` + `C:\x3-project\.claude\skills\displaykey\SKILL.md`（2026-09-15~09-20 更新，带源码行号实证）。
原则：**机制问题以仓内为准；「策划侧落图/分支/白名单搬运」这类仓内没写的，以我们 memory 最新段为准**。
下表 2026-09-23 整理；memory 原文未改（本 skill 只写自己的目录），接手人看到老段落时按此表理解。

| # | 话题 | 我们这边的说法（出处） | 仓内说法 | 以谁为准 |
|---|---|---|---|---|
| 1 | 注册后要不要点 DK 面板 `Save And Generate Code` | 「硬闸门，必做」（`x3_dk_register.py` 收尾告警——**2026-09-23 工具已改为「默认别点 Save，收口跑 displaykey_gate --feature-done」**；R:x3_client_resources「第一嫌疑不是 AB 包」；「DK 入库后需 Ctrl+T Save」段） | 默认手工编辑，不轻易点；Save 以 Display 重建 Path、会清孤儿，点前必跑 `--pre-save` | **仓内** + W:x3_dk_registration 09-07/09-18 段（两处写齐就不用 Save；Editor 开着 pull 过不许 Save） |
| 2 | Path 新条目插在哪 | 「必须按排序位 `--anchor` 插，末尾追加会让编辑器丢后续条目」（工具铁律 2；R「末尾追加安全有前提」06-16） | 反序列化只按下标 zip，末尾对齐追加即可，下次 Save 自动重排 | **仓内**判「会不会坏」；落手仍用工具的 `--anchor`（插同族区段，diff 好审，工具强制要求）。真不变式 = `keys[i]==values[i].key`，由 `check_dk_integrity.py` 维度 B 验 |
| 3 | 纯代码引用的 DK | 「永远进不了白名单，从一开始就用不了，治本=挪进配置表」（W 第五个坑；x3-repo-displaykey 摘要） | 有效集第②源 = `DisplayKeyConfig.cs` const；代码硬引用走四处（Display `exportCode:1` + const） | **仓内**（const 路线合法）；策划侧改不了 C#，所以「补一个配置表引用」仍是策划能自己做的首选 |
| 4 | `sValidDisplayKeys` 闸门平时开不开 | 「默认 null=no-op，不是运行时门」（R「DK 注册即用」06-22；W 09-07 纠正段） | Editor 进 Play 时 `DisplayKeyChecker` 构建有效集，闸门开；Edit 模式不开；真机无此校验但打包按有效集收资源 | **仓内**（W 09-07「上一段被实机推翻」已同向纠正） |
| 5 | `tableResInfo.txt` 的地位 | 「是 master，Ctrl+T 拿它全量重生成 Path」（R「DK 注册是三处不是两处」07-28） | Save 以 **Display** 为唯一真源重建 Path；tableResInfo 只是有效集来源① | **仓内**；07-28 那句作废，tableResInfo 是导表产物白名单 |
| 6 | `tableResInfo.txt` 能不能手改/怎么排 | 「ordinal 序，按 bisect 纯插入」（R 08-10）vs「无序集合，追加即可」（W 09-07） | 导表产物（`Utils.py outputDependRes()` 整文件重写，R 09-18 已同向） | **导表产物，别手改**；手插仅本地验证。2026-09-23 实测主工作区 9702 行 ordinal 有序、0 逆序 ⇒ 真要本地临时插就按 ordinal 插 |
| 7 | exportCode 设几 | 工具固定写 0；仓内详档 06-23~09-15 曾写「统一设 1（铁律）」 | 已撤销：纯配置驱动跟文件惯例（通常 0）；代码硬引用必须 1 | **仓内** |
| 8 | DK 不存在时的症状 | 「只空白不报错」（W 开头）vs「沿用上一张贴图」（W 08-27 未裁决段） | 返空串，资源加载不出 | 后续多次实证统一为：**控件沿用上一张 sprite**；代码若先判 `IsNullOrEmpty` 再赋图，则停在 prefab 占位色块。按控件实测，别按任一说法直接下结论 |
| 9 | `x3_dk_register.py` 会不会生成 .meta / 甩 ItemIcons 副本 | W「坑四：不生成 .meta」「坑五：往 ItemIcons 甩一份同 guid 副本」（09-09） | —— | **以现版代码为准**（2026-09-23 读源码）：`ensure_meta` 会抄同目录同扩展名模板造 meta、已存在不覆盖；只往 `--objdir` 落一份，默认 ItemIcons。旧坑来自没传 `--objdir`/旧版本，仍要跑完 `git status` 看目录 |
| 10 | `--pre-save` 档查什么 | x3-repo-displaykey 摘要写「孤儿扫描」 | 仓内 SKILL 表：孤儿 + `check_display_guid.py`（guid 悬空/分叉）；`--help` 文案只写「孤儿扫描」 | **仓内 SKILL 表**（脚本 help 文案滞后） |
| 11 | client 仓 df 要不要走 MR | F:x3_branch_strategy 06-30「df 直推」 | —— | client 仓 df 直推成立；**配置仓 df 走 MR**（同文件 09-10 段）；dev 受保护一律 MR |
