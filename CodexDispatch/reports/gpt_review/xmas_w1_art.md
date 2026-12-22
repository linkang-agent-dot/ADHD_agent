已解码核实，提交中的运行时配置仍保留三个旧图标键；不重新导表，TSV 改动就不会生效。未运行 Unity 验证。

Review comment:

- [P2] 重新导出狂猎铭牌的运行时配置 — D:/X3Worktrees/xmas-w1-art-fixes-20261202/gdconfig/tsv/PlayerTitle__PlayerTitle.tsv:124-126
  从此提交直接启动编辑器或打包、未另行导表时，客户端加载的 `PlayerTitle.bytes` 仍将 349–351 的 `DKIcon` 解析为旧的 `DK_img_Activity_xmas_title_samira_*`，而不是 TSV 中的 `DK_np_349`–`DK_np_351`。这会使读取 `DKIcon` 的路径继续使用旧横幅。请按[配置导表规范](gdconfig/CLAUDE.md#L5)重新导出并同步运行时产物。