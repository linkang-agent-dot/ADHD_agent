# LA 真机展示取证

目的：确认游戏内皮肤怎么摆、怎么动、挂哪些效果；模型缩略图不作为展示完成证据。

**当前：1.0.108 原分包已验证、安装并启动；四款主城的实际预览仍为 0 / 4。** 新装应用尚处强制序章，本轮只作有限且逐屏确认的引导推进，未长期盲打。没有生成四款皮肤 GIF，也没有把剧情截图塞进外显图库。

**独立播放器当前结果：四款原 Timeline 全周期已齐。** 黑鸦128帧、诡奇小屋160帧、幻想之城120帧、惊魂号208帧，均2048、12fps，逐帧时刻/hold与全量PNG核验通过。小屋/幻想在v5有效绘制槽校验下重验成功，v3误拦证据另存历史。全部任务已回收并verify；本次新viewer均已卸、设备已释放。原地形／UI／后处理未加载，最终游戏展示与动态目视仍待主对话验收。见 [v5小屋/幻想结果](viewer_v5_result.json)、[v3惊魂号及历史门禁](viewer_v3_result.json)、[v2黑鸦结果](viewer_v2_result.json)。

## 已验证与复用入口

- 原包身份：`com.phs.global`，`versionName=1.0.108`，`versionCode=108`。四个分包共 **542,309,063 字节**，逐件大小及 MD5 与 gamelab 原 manifest 一致，并另存 SHA256。
- 注意：gamelab 根 `apk/base.apk` 实际为 **1.0.104/104** 且要求 ABI split；本次使用的是 `package/v1.0.108/apk/` 四个原分包。104 文件保留作证，不用于本次同版安装。
- 真机：OnePlus CPH2551 / Android 13，`serial:5a6cd7d3`。安装任务 `20261117-130354-23565b` 已 `passed / exit 0`，`awm verify matches=true`；19 个回收输出中有旧盘点任务残留，不能全称本轮新证据。
- 当前设备已释放、`ready`、无任务占用。新装 LA 及其热更、序章进度按 `--device-keep-apps` 保留，后续可接着取证。没有覆盖任何既有 LA 安装，也没有清除其它应用或账号数据。
- 启动页原文显示 `Version: 1.0.789`、`App Version: 1.0.108.108`，并完成约 120 MB 首启热更。启动页版本字段与 APK 版本分开保留，不能仅凭 APK 同版就声称热更资源逐字节相同。
- Google Play 现有账号登录已点取消；没有选择手机原有 Google 账号，没有购买。未开录屏，所以不存在未停止的录制。

大文件和真实画面：`D:\gamelab_cache\la_device_presentation_20261117\`。完整机器结论见 [result.json](result.json)，过程与接管边界见 [handoff.md](handoff.md)。

## 外观入口的源码条件

同版源码的 `FunctionUnlockDefines.IdType` 中 `Appearance` 先写 130、后写 210；Lua 同名键最后一次赋值生效，实际值是 **210**。

|入口|函数 ID|配置条件|
|---|---|---|
|CastleSkin|183|1001 号建筑等级至少 3|
|AuraSkin|184|1001 号建筑等级至少 3|
|总 Appearance|210|1001 号建筑等级至少 4|

条件 `20103` 的实现是 `Data.BuildingData:GetBuildingLevelByBuildingId(param1) >= param2`，不是猜出来的等级含义。`FunctionUnlock.IsFunctionUnlock` 还先检查 `UnlockSystemManager.HasPlayedUnlockSystem(idType)`，所以仅改/达到等级不等于客户端解锁过程已经满足。

源码保存在 D 盘 `source_gate/lua/luascript/logic/function/`，原表为 `source_gate/functionunlock.csv`。当前真机只验证到初始剧情，没有实际点击到外观入口；不据此判断四款是否在当前服务器开放、是否可预览或是否已下架。

## 下一步与展示边界

目标仍是 1005 诡奇小屋、1002 黑鸦堡垒、1013 幻想之城、1017 惊魂号。下一次真机任务先复核同一设备租约，再继续本次新装状态到外观入口；也可在获得明确授权后使用专门的已解锁取证账号。不接管他人控制中的手机，不恢复他人游戏存档。

到达入口后，各款分别取外观界面与实际世界摆放，保留连续原画面，检查模型、动作、内置粒子及镜头，再生成 GIF。普通剧情/火把画面只说明游戏启动与基本场景正常，不能当目标城装展示。

AWM workspace：`gamelab-la-device-20261117-oneplus`。脚本为知识库 `scripts/la_device_inventory.sh`、`la_device_install_session.sh`、`la_device_stage_install.py` 等；**安装脚本发现已有 LA 包会退出，不可把它当继续进度脚本反复覆盖安装**。后续应提交独立的继续取证任务，所有新输出按任务 ID 分目录，避免旧 `out/` 混入新证据。

## 独立原资源播放器的设备前置条件

主对话准备独立包 `com.tap4fun.competitorpreview`，在 Android GLES3 播放原 Shader/Timeline；这与原 LA 和 X3 账号隔离。v1 首帧与 v2 完整 Timeline 周期均已回收；具体证据见上方机器结果，下一步由主对话目视及生成动效。

OnePlus 的只读 ABI 任务 `20261117-132205-a056ff` 已 passed / exit 0、`awm verify matches=true`，原文：

```text
ro.product.cpu.abilist = arm64-v8a,armeabi-v7a,armeabi
ro.product.cpu.abilist32 = armeabi-v7a,armeabi
ro.zygote = zygote64_32
```

因此设备支持尝试 Mono ARMv7 包；这不代表出包、原 Shader、Timeline 或最终展示已经通过。该任务只读、无应用启动/修改，结束回收显示 `nothing to undo`，设备已释放。原文在 D 盘 `abi_result/out/20261117-132205-a056ff/`，脚本为 `scripts/la_device_abi.sh`。
