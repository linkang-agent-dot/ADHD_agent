# X3 夜间 AWM Worker 端模板

供 `C:\ADHD_agent\KB\方法论\tools\x3_nightly_build_and_awm.py` 在执行阶段复制到独立干净的临时 staging 目录，并通过 `awm run --device-keep-apps` 同步到 `mac13` 运行。

## 约定
- 严禁在本目录直接跑 `awm run`（会连带无关文件上传）。
- 配置由编排器生成的 `job.env` 传入：`TARGET_ENV`、`TARGET_SERVER`、`APK_URL`、`APK_CACHE_KEY`、`SKIP_INSTALL`、`SIM_4X3`、`LANGS`、`RUN_ROUND`。
- APK 缓存在 `${AWM_CACHE:-$HOME/.cache/awm}/x3_apks/<APK_CACHE_KEY>.apk`，同晚多机共享不重复下载 1.5GB。
- 所有 `game.log` 在进入 `out/` 前必须经多规则 `sed` 脱敏 JWT / refresh_token / access_token，并经过反向正则复检（发现残留 JWT 直接销毁日志并返回退出码 `99`）。
- 4:3 分辨率模拟带 `trap` 兜底，任何退出路径均执行 `wm size reset && wm density reset`。
- 严禁调用 `adb kill-server` 或 `adb reconnect`。
