# Errata README 路径误判

- 日期：2026-08-10
- 任务：UI-02 出图前的纠错记录维护
- 现象：读取模板时误把 `README.md` 写成 `errata/open/README.md`，PowerShell 报路径不存在；实际文件位于 `errata/README.md`。
- 根因：未先枚举 `errata` 目录就假定模板和待处理记录同目录。
- 处理：使用 `rg --files C:\ADHD_agent\CodexMemory\errata` 定位真实模板并完成读取；以后先枚举再读，不猜层级。
- 状态：open，待定期复核。
