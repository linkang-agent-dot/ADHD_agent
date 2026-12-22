# 把不存在的可选 FunctionUnlock 路径混进 rg 查询

- 日期：2026-08-10
- 任务：核查 X3 海妖解锁剧情。
- 现象：已知真实文件 `FunctionUnlock__FunctionUnlock.tsv` 命中后，命令仍额外传入不存在的 `FunctionUnlock.tsv`，产生无意义的路径错误。
- 根因：未先用 `rg --files` 确认候选文件名，凭命名习惯补了第二个路径。
- 处理：后续只查询已确认存在的双下划线表文件；不在同一 `rg` 中混入猜测路径。
- 状态：open

- 再犯 2026-08-19：查询时误写 tsv/Reward__OtherReward.tsv，仓库实际为 tsv/ActvVoyage__ActvVoyageOtherReward.tsv，导致只读命令报路径不存在

- 再犯 2026-08-20：直接读取tsv/HeroSkin__HeroSkin.tsv，实际文件名不同导致rg IO error

- 再犯 2026-08-20：已知工作树根但把Hero__HeroSkin.tsv误猜为tsv\Hero\子目录，查询失败

- 再犯 2026-08-28：rg同时搜索Hero TSV和猜测的Mecha__Mecha.tsv，后者不存在导致os error 2。
