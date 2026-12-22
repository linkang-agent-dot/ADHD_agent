# Unity 中国 registry 缺 InputSystem 触发候选编译失败

- 日期：2026-12-01
- 现象：项目改 manifest 后 Registry Resolve 能装 TGS 6.11.24，但 Unity InputSystem 1.7.0 返回 Cannot fetch authorization code，GameBoot.Install 出 CS0234
- 根因：Unity 中国私域解析依赖已过期 Unity token；初次 AssetDatabase Refresh 不会立即完成 UPM 依赖注册
- 处理：保留同一版本，用官方 Unity registry 的包归档作为 D 盘临时 file 依赖，回滚 manifest 与锁文件
- 状态：open

- 再犯 2026-12-14：离线编译零错，刷新共享 Unity 后 UICombinationPack 报缺少 CommercialPackPopupData
