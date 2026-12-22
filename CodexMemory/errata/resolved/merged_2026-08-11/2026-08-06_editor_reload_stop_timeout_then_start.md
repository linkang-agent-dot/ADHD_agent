# editor_reload stop 超时但后续 start 成功

- 时间：2026-08-06
- 场景：恢复主仓 GameServer 后重进 Unity Play Mode，以恢复测试前登录状态。
- 现象：`editor_reload.py stop` 返回 `Timed out waiting for Play Mode to exit`，紧接着 `start` 返回成功且 feval ready。
- 判断：stop 的等待窗口内未观察到稳定退出态，但 Editor 随后接受了 start 并重新进入 Play Mode；不能只按第一条返回断言最终状态。
- 修正：以后 stop/start 串行时，在两步之间单独跑 `status`，确认 `isPlaying=false` 后再 start；最终再以 player/server 运行时状态验收。
- 教训：Editor Play Mode 状态切换是异步的，单条 timeout 只说明等待超时，不等于动作完全未生效。

- 再犯 2026-08-12：editor_reload.py start 在编译成功后等待Play超过180秒仍未返回

- 再犯 2026-11-22：已授权验收恢复时ExitPlaymode被EditorApplication.Exit子串安全检查拒绝
