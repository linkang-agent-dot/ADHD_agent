# TFW LoadResourceAsync GameObject 会实例化整页，纯 Prefab 引用应 LoadAsset

- 日期：2026-12-04
- 现象：CollectCard R5 真交互与 ACK 均通，但录像从进入节日系列卡起被原生鉴藏品模板窗遮挡
- 根因：TFW ResourceMgr.LoadResourceAsync GameObject 经 WaitForAssetLoadedImpl 统一 Instantiate，整页模板带子 Canvas 排到视图上面
- 处理：用 ResourceMgr.LoadAsset 读取原资产并 BindAsset 管理生命周期，只在正确 mount 实例化榜行和头像，鉴藏品原窗不实例化。以画面验证同时检查场景没有模板根
- 状态：已修正
