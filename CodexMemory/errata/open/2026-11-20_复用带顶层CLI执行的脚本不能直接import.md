# 复用带顶层CLI执行的脚本不能直接import

- 日期：2026-11-20
- 现象：import run_actions 立即访问sys.argv[1]报IndexError
- 根因：已读脚本的CLI分派没有main guard，仍当模块使用
- 处理：只复用纯桥模块，窄封装execute，不导入CLI脚本
- 状态：已修正
