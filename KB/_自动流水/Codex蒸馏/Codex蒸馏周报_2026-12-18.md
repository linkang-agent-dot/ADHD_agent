# Codex蒸馏周报 2026-12-18

- 窗口：REPEAT_LOG 第 4238-4414 行，新增 177 条（lesson 23 / lint 110 / errata 44），上周 206 条；165 条集中在 12-14~16（圣夜截击开发与验收）
- 真实再犯约 48 次；最高 rg 路径通配符 12（全被闸门拦到），其次新坑「共享 Unity 叠加验收」7、离线编译依赖 3
- 闸门误拦：97/110 次 lint（88%），rg-glob-after-path 87（超过上周 84）、ps-foreach-pipe 10；十五周累计 739 次
- 🚨 09-04 待批闸门补丁**第 105 天未落地**（md5 仍 90c1f1d0）；最小止血 = 注释掉 rg-glob-after-path，见 scripts\PENDING_GATE_PATCH_20261218.md
- 新增卡行「把分支改动同步（叠加）到共享 Unity 验收」：叠加清单按本轮改动重新生成、离线排除的文件叠加时同样排除、别整文件覆盖宿主的另一版实现、收工逐字节还原
- Unity 域重载窗口期 13 → 1，上周补的规则正文见效
- rg-wildcard-path 本周没看到漏拦（前两周约 4、9 次）；12 次真违规是同一手势连犯，建议补丁落地后改拦截提示文案
- 卡：本周无人手改；合并两条 push 行腾位，仍 100 行；更新 27 行计数；call_grfal 行补「参考图参数是复数 reference_images」
- C:\Users\linkang\AGENTS.md 的 8 处 .Codex 死路径还在（第六次报）；该卡行连续三周为 0
- AWM 连续四周零再犯；awm SKILL.md 12-14 有改动但约束仍未补
- 观察：E 盘分页文件增长触发磁盘红线 2 次；GUI 实施门禁相关 5 次（上周 15），不计入卡
- 新闸门：0 条（缺陷规则未修期间不新增）；调度 prompt 仍是 08-10 旧版（第 13 周）
- 完整报告：C:\ADHD_agent\CodexMemory\reports\lessons-distill-20261218.md
