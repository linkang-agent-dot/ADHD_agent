钓鱼收线命中时，中间判定带缺少即时反馈；鱼饵列表还重复展示三档额外礼包。本 MR 按 11-17 15:33 裁定合并两项，缺钩／浮漂媒体另案，不包含腿形视频。

命中沿用现有 success 判定，实例化当前判定带材质，0.06秒提亮+0.22秒回落；连续命中先 kill/reset 再重播，结算、隐藏、重新开始时清理，窗口销毁释放材质。不改变判定范围、摆针位置、冷却或奖励，不新增失败反馈。

仅从 ActvOnline[10072106].ActivityBoundPacks 与 ItemObtain[282215].Value 摘掉 4903082/83/84；Pack、Reward、Text 和 ActvUnionRechargeBargainScore[25/26/27] 全保留。常规鱼饵包4903077..81仍在，4903079与被移除的4903082外观相同，实机必须按row cfgID区分。净差为两个C#文件、两张TSV各一格。

验证：最新df基线 0cce110b951ca37a7e5dc1ac9d2f6294a41fa234；客户端完整7635源、项目CodeAnalyzer及Unity生成器编译exit0/0错，故意的方法体错误反证能报CS0103；官方全量ExportTable exit0。导出bytes回读确认活动绑定23→20、获取途径8→5，三包定义和累充积分映射仍在；Pack/Reward/Text/计分TSV与基线逐字节相同。配置增量pre_push_check --dry-run exit0，无冲突；正常commit/push未跳hook，远端SHA核实为66c5526c9280bc035ba049d47b86d698dabdf22c。

**Draft：共享Unity实机待leader排期。** 尚未验证实际命中亮度、连续命中、关闭重开和礼包row列表，离线示意不作实机证据。GUI记录保持pending；不自行合并。主仓和共享Unity未写入，缺钩媒体未动。

交付入口：C:/ADHD_agent/KB/产出-验证报告/X3_钓鱼3749_小游戏命中反馈_20261117/IMPLEMENTATION.md
工作证据：E:/X3FishingHitFeedback_20261117（implementation-build-full/result.json、implementation-export-v2/result.json、implementation-verification.json、implementation-gui-evidence.json）。
发布方式：**客户端DLC+配置**。