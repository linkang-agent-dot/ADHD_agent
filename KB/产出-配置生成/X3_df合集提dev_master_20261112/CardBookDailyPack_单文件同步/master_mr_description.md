将集卡每日礼包业务类与df现行版本统一：刷新一键全购栏时移除一次PackViewTracer.Seen曝光上报。最终文件逐字节等于df `c7a875ec3b13d0c7052dc0de3aaaf046038a99f4` 中的blob `579e86d81fa85f4e0a9c8421f4efe67e91027827`。

范围：仅`client/Assets/Scripts/UI/CardBook/UICardBookDailyPack.cs`，0增3删（1行注释＋2行调用）。现有黑金包装逻辑、prefab及UIBlackGoldSkinPack.cs三分支已一致；本MR只补该单文件版本差异，来源为用户指定的!5171后续遗留核对。!5490/!5483未修改。

依赖：没有新增类型/成员；保留代码与目标原版逐字节一致。已先核目标GiftUtils、PrivilegeMeta、GiftMeta、PayMeta、UIHelper、FestivalAlbumNavigation与SlotItem的所用公开成员存在。离线客户端编译覆盖最终文件：exit0/0错误，7599源/343引用，共307条警告（未逐条证明既有）。日志`D:\X3Export\cardbook-daily-df-sync-master-20261112\client_build\client_compile.log`。

编译命令：`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-cardbook-daily-master-20261112 --out D:\X3Export\cardbook-daily-df-sync-master-20261112\client_build`。基线`d14618a7230b2d19129bf443f13e8548c9c29b96`；提交`0af1cfd46c5e41689d942b929f9764353214d139`；推送前fetch后目标`5b89fb57672e652d8cf9bdd4bf8a0c3e8286f752`，只读merge-tree无冲突。新源和最新目标字节保护证据在本案目录。

此项会减少RefreshBuyAll中的这次曝光上报，未验证是否另有同入口BI上报；未把它说成“新增包装”或“修复重复曝光”。不改购买/权益/价格路径。客户端CS需随DLC交付；未实机/未真包，不操作共享Unity；不自动合并。

完整证据：C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookDailyPack_单文件同步/README.md。
