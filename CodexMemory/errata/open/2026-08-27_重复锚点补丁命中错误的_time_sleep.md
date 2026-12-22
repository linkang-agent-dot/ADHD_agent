# 重复锚点补丁命中错误的 time.sleep

- 日期：2026-08-27
- 现象：想修改 capture_direct_route 的等待时间，apply_patch 却命中了更早的 capture_actv_window 同名行，且引入未定义 kind。
- 根因：补丁上下文只有单行 time.sleep(1.8)，文件内存在多个同名锚点。
- 处理：重读三个位置，使用包含函数内 route/failure 分支的稳定上下文分别恢复 actv_window 并修改 direct_route，随后跑 py_compile。
- 状态：已修正
