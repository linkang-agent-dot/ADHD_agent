# git diff --check 将 TSV 固定空列误判为尾随空白

- 时间：2026-08-06
- 场景：X3 马戏节文案推送前，组合运行 `git fetch/status/diff/check`。
- 现象：远端与本地基线一致、定向 TSV 校验通过，但 `git diff --check` 因改动行末固定空列（tab）返回 exit 1，导致整条只读组合命令显示失败。
- 原因：X3 TSV 行尾保留固定数量的空字段，`git diff --check` 的通用尾随空白规则不适合作为该格式的硬阻断。
- 绕道：TSV 改用列数、主键唯一、引用/内容定向校验和 `ExportTable.py` exit 0 作硬证据；组合命令中不要把 `git diff --check` 放在最终退出码位置，或明确过滤仅 TSV 的固定尾空列告警。

- 再犯 2026-08-13：在刚读过表头后仍用包含超长首数据行的补丁上下文，因繁中标点/尾部tab不一致导致 apply_patch verification failed

- 再犯 2026-08-13：修改MemorialCard TSV中文注释行时，apply_patch因人工重建的tab数量与当前文件不完全一致而校验失败

- 再犯 2026-08-13：配置验收把git diff --check用于Text__Text.tsv，合法的尾部空语言列被报trailing whitespace并让并行检查失败

- 再犯 2026-08-17：git check-ignore 对未忽略文件返回exit 1，顺序诊断批次被标记为失败。

- 再犯 2026-08-17：修改两条既有专属标签i18n首列后，git diff --check把该行原有尾随tab当作新增空白并失败。

- 再犯 2026-08-18：为 ActvCrafting 所有行补齐到 14 列后，git diff --check 报 18 行 trailing whitespace。

- 再犯 2026-08-18：推送后刷新旧 mrTab 返回 Tab not found，现有 tabs 为空。

- 再犯 2026-08-19：Windows 下比较同一个文件路径时进程异常退出。

- 再犯 2026-11-04：主复核按RankCfg猜RankCfg__RankCfg.tsv，git show报路径不存在

- 再犯 2026-12-16：字节脚本初次预演在 UIXmasCannon.Audio.cs 锚点断言失败，随后 AudioList git diff --check 提示 14 个尾空白
