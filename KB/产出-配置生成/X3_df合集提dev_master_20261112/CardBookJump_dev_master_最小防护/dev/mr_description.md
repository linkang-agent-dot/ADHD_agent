活动中心恢复上次页签时，RefreshChildCount/SwitchTempTab会同步回调OnClickActivityTab。直达分支原来不检查mAutoSwitchingTab，会误打开集卡册并关闭活动中心。

本MR从最新origin/dev基线`cec53277f92973962430ec8e1f0db285420dbfdc`独立修改，只在`client/Assets/Scripts/UI/Actv/UIActvMainPanel.cs`的IsDirectWindowTab分支开头增加mAutoSwitchingTab时return的防护和原因注释：**1文件、6行新增、0删除**。玩家手动点击仍执行原路径；目标分支当前已有的ActvDirectWindowTab钓鱼图鉴/排行直达、BI及其它改动全部原字节保留，没有把df整文件覆盖过来，没有cherry-pick。

范围：不改UICardBookHandbook、任何礼包曝光/购买逻辑、prefab、配置、资源、协议。df对应修复见!5505；本MR无需等df合入。

验证：新离线客户端编译exit0/0错误，7601源/343引用；命令`C:\Python314\python.exe C:\ADHD_agent\KB\方法论\tools\x3_client_offline_compile.py --root D:\x3p-wt-cardbook-guard-dev-20261112 --out D:\X3Export\cardbook-guard-dev-20261112\client_build`，cwd`D:\x3p-wt-cardbook-guard-dev-20261112`，日志`D:\X3Export\cardbook-guard-dev-20261112\client_build\client_compile.log`。去掉本次插入块与本目标基线逐字节相等；仅1文件6增0删。源SHA256`ee10da830870f43940469996d2bfcd6d7ec0066f8007ec9ff583842373cf57d7`与编译一致；推送前最新目标`e3ebec10c4d5c311b0d259f0b62825835a1ded02`没有改本文件，只读merge-tree无冲突。

实机未验（未取得共享Unity交接，未改主仓）：待验证“点集卡册→退出→再开活动中心”、普通页签落点、玩家手动集卡册/钓鱼直达及仅直达页签场景。编译与静态检查不表示GUI运行验收通过；C#须随客户端DLC交付，不自行合并/部署。

只读核查：本基线UICardBookHandbook.CertPreview仍写死11004×32、19003×13、7001×11、4302×4，OpenCert直接使用；按leader指令只回报，本MR不改。

tip`425a76cd04b23bd90530cad7454bbfd1c2ceade8`；证据`C:/ADHD_agent/KB/产出-配置生成/X3_df合集提dev_master_20261112/CardBookJump_dev_master_最小防护/dev/`。
