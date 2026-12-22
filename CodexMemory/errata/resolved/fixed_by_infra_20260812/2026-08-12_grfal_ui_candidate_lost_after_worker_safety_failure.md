# GRFal 页面已有候选但 worker 按安全失败写成无返图

- 日期：2026-08-12
- 任务：赛米拉 T2 第二卡面三方向生成及后续动态卡面。
- 现象：worker 将任务 `20260812-010304-s84o` 写为 `failed`、`candidates=[]`，但用户在 GRFal 页面看到了可下载成品 `1786468438.43814-0`，并确认是本批任务产物。
- 根因：验收只读取异步 Agent 任务终态，没有对 GRFal UI 展示记录做二次对账；内容安全终态覆盖了已经在 UI 留存的视觉结果。
- 处理：把 UI display result ID 交回原 worker，禁止重生成；已映射真实输出 `17864684369327_0_0.png`，下载原生 `1360×2048` 高清图，补写台账/candidate/history，并把原任务纠正为 success。后续 worker 的 `failed/no candidates` 不能作为“GRFal 没图”的最终证据，必须与 UI 结果列表对账。
- 状态：已修正

- 归档 2026-08-12：已由基建修复（grfal_rescue+§9.4），详见 CodexMemory\FIXLOG.md
