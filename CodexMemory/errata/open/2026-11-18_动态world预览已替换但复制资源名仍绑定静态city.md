# 动态world预览已替换但复制资源名仍绑定静态city

- 日期：2026-11-18
- 现象：LA4款已展示完整原world模型特效GIF且下载原world包，但复制资源名仍取ModelConfigBase的Scenes/CityScene静态city.prefab。
- 根因：预览资源角色切到原world后，只更新了图片和下载链接，builder仍直接取legacy resource_keys第一项。
- 处理：增加已核native_resource_key由精确原world assetPath提取stem，builder优先该字段，原配置resource_keys保留；4款UI点击复制handler值逐一对原root验证，测试隔离clipboard不改系统剪贴板，详情/移动/登录/下载新鲜回归。
- 状态：已修正
