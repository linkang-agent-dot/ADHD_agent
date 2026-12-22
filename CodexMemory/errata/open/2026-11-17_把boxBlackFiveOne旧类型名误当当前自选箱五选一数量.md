# 把boxBlackFiveOne旧类型名误当当前自选箱五选一数量

- 日期：2026-11-17
- 现象：中间commentary说五项，实际CanChooseBoxItem同itemId有16行，尚未发布新案例文件
- 根因：读取preview只截前300字符，叠加旧typeSub字面FiveOne推了选项数量
- 处理：立即更正为16项；以CanChooseBoxItem实际itemId分组与完整preview数量核，不据类型名命名推数量
- 状态：已修正
