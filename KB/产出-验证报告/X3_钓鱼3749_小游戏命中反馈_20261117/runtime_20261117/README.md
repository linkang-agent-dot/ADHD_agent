# 命中提亮与三礼包移除：共享Unity实机

代码 MR !5756，commit `66c5526c9280bc035ba049d47b86d698dabdf22c`。保持Draft，等待leader视觉验收后才去Draft；未自行合入。

- [命中与三连击连续实机](命中提亮_实机说明.mp4)：7.43秒，左实机右说明；5.33/6.22/6.95秒三次实际命中。原生摆动指针、原有冷却，计数0→1→2→3，提亮后恢复基色。没有强改角度、命中计数或判定范围。
- [礼包列表连续实机](鱼饵礼包列表_实机说明.mp4)：8.4秒，从钓鱼原生获取入口进入，完整cfg列表4903077～4903081；4903079保留并读取真实gift实例；4903082/83/84全部缺席，包定义仍存在。未购买、未领奖，鱼饵1977/鱼币100204不变、pending0。
- 原尺寸1080×1920关键帧在两个runtime-v1目录。录屏原始采样约15fps/11fps，最终30fps是封装，不把封装帧率当采样帧率。同步PNG取证会造成短暂采样停顿。
- [100ms打断重播探针](restart-probe-v2.json)：直接调用表现方法用于补充验证，旧tween确实kill、新tween从基色开始、再次提亮、最终tween=false且回到基色。它不是玩法按钮连击录屏。首轮探针同步PNG阻塞导致错误取样，v2取消定时段截图并在LastPostLateUpdate后取样，产品代码没有为探针改动。

## 验证边界

用配置品质预览回调准备真实收线界面后，通过真实按钮和真实摆针判定三次success；本轮未发服务器预览/奖励请求，不当作钓鱼消耗、掉落或奖励端到端验收。礼包由真实活动gift实例提供并使用现役ShowBaitSupply入口和列表滚动API。

共享基线比df落后；Reeling.cs精确候选字节，公共主文件只叠Hit/OnReward两个接点（不带基线缺失的稀有警报guard）。目标方法归一化校验与MR一致，配置仅变两行字段，其余行字段保持。映射见install-receipt.json；完整MR源码已离线全量编译0错、官方导表exit0。

## 共享环境交回

本轮只叠2个源码与3个配置缓存，未叠视频、未切分支、未替换DLL。5文件均逐字节还原，git status -z与基线完全相同。Editor回到停止Play、compiling=false、failed=false；原GameMainLogic MVID 2fc3616d-00d7-478f-b766-c2749c70c8be恢复。owner已交回linkang-a6，见owner-return-receipt.json。

## 接管

可复跑脚本、原始JPEG序列与失败探针历史保留D:/X3Runtime/FishingHitPacks_20261117；候选源码WT=D:/X3Worktrees/fishing-hit-feedback-packs-df-20261117。不把本实机证据当成实体钩媒体已装入的证明。
