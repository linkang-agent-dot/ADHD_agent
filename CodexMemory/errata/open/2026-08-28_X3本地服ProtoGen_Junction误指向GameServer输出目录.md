# X3本地服ProtoGen Junction误指向GameServer输出目录

- 日期：2026-08-28
- 现象：GameServer Hotfix重编译时ABTestSplit.bytes源文件消失并MSB3027失败，服务端端口仅回显无status
- 根因：server Resource ProtoGen Junction错误指向GameServer bin输出ProtoGen，构建清输出目录时把配置源一并清空
- 处理：把该精确Junction重建为指向当前Unity客户端client Assets Res Config ProtoGen，再重新编译Game/Map Hotfix
- 状态：已修正

- 再犯 2026-09-02：客户端显示新阶段档位，但服务端400次制作只下发旧的300档，领奖状态持续错误

- 再犯 2026-11-09：恢复原bin后Center启动TypeLoadException，仍从Resource/Hotfix加载新热更

- 再犯 2026-11-16：按bin中客户端缺失的表逐一比较export时ActvGiftCoupon.bytes不存在，计划在任何新写入前停止

- 再犯 2026-11-25：ActivityData.cs和server/bin猜路径不存在，rg报错
