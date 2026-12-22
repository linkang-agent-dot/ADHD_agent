# 每日累充同步dev_festival + 罗盘老虎机8包补齐

[MR !5466](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5466)：原分支 `feature/daily-recharge-slot-whitelist-df-20261112` → `dev_festival`，仍为同一非Draft MR，未自动合并。最新tip=`562d44faf8fe7492c557b483498656f1fc27d8e8`，PUSH-VERIFY已证实远端一致。包含原062bd配置/美术/8包补齐、6a611b的103912十六语种仅删奖励句，以及为消除冲突而同步最新df的双亲提交。最新证据与用户补充约束见[103912删句补充回执](103912删句_补充回执.md)；下文是原062bd提审背景，最新导表为R3。

## 为何这样同步

用户11-12授权将!5442补节日分支，且罗盘累充100653~656各补3791101~3791106、3791201、3791202，与100652的234包一致。使用目标最新tip `892730d087aa2f88c06da8e631cf0bbef1e44673` 创建独立稀疏WT `D:/x3p-wt-daily-recharge-df-20261112`；C盘空间少，因此WT和导表产物放D盘。主仓与共享Unity未写入。

源配置提交225630ebb9c，相关93行先对目标验证基线冲突0，再通过官方row_sync逐行搬运，没有整支互合或tsv cherry-pick。源美术bb296a052b0在df缺失，原图和原meta/GUID一起带入，按目标的Display/Path/图集增量登记，不覆盖整份公共资源表。

## 带入的行与资源

| 表/资源 | 变更 |
|---|---|
| ActvOnline 103911/103912 | 两每日234包白名单、说明；103911独立CID3912，103912保留3908 |
| ActvKvkTask 121~123 | 新每日500积分→1500币；200积分→1箱；保留原901低档 |
| Item180200 | 返场纪念卡自选箱，指向紫金专用DK |
| Reward 16120300/16120301 | 组67130/67131，1500币与1箱 |
| Reward 16120400~16120480 | 组67132，马戏前81张已投单卡；排除占坑22/Item180019 |
| i18n 4 key | Item180200名称/说明、AO103911/103912说明；16语种源行完整搬运 |
| ActvOnline 100653~100656 | 只改RechargePointPackWhitelist，各保留原226包并增加指定8包到234 |
| 新PNG/meta、Display/Path_Chest&Key、AtlasItmeIcons_P6 | 同!5444的256透明原图、原GUID；DK_icon_memorial_card_choice_chest，图集四处齐全 |
| tableResInfo | 本轮完整官方导表产物：新宝箱DK+4项原df配置已有引用，无key删除 |

兑换商店、价格、限购、原累充给量、代码和协议未改。共11文件，+271/-9；白名单有一处原末行换行归一，不是删key。

## 新鲜验证证据

- 源基线校验93行0冲突，row_sync删0/改4/增89、逐字节不一致0。日志=`row_sync_dry_run.log`、`row_sync_apply.log`。
- 官方导表命令：`python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/daily-recharge-df-20261112 D:/x3p-wt-daily-recharge-df-20261112`。
- 调用cwd=`D:/x3p-wt-daily-recharge-df-20261112`；脚本中有效cwd=`D:/x3p-wt-daily-recharge-df-20261112/gdconfig/Tools/table_exporter`，InputPath为本人WT的gdconfig/tsv，X3_CLIENT_ROOT为本人WT/client。
- exit0，0错误、356条protoc未使用import警告；586份bytes，localization/md5签名齐。日志=`ExportTable.log`；产物=`D:/X3Export/daily-recharge-df-20261112/official_export`。导表时为892730d基线+本MR修改，验证后提交062bd533aae，验证内容未再改。
- 导表后 `audit_df_delta.py` exit0：源93行零漏搬，目标5表原行零丢失，除源改动和4条白名单列外无变化。`双向丢行审计.json`及`双向丢行审计_导表后.log`。
- `verify_export_and_assets.py` exit0：反读奖励1500币/1箱/81卡；所有234包在629/630/631/632/633/3908/3912七个CID映射齐全；新Item引用紫金DK；源美术零缺失、目标旧DK/图集零丢失。`导表反读与美术双向审计.json`。
- DK pre-commit、pre-build --ref HEAD均exit0；pre-push硬拦截0；撞号0。Text两新增数据行宽度超过旧表头为官方宽表的软告警，新增文本源行已逐行核对。
- 远端宝箱DK：Display1/Path1/guid✓/path✓，0/1未就绪；`远端宝箱DK检查.log`。本地合并性无冲突；GitLab元数据=`MR_5466.json`，含非Draft标志。

## 已报leader的存量问题

官方重导额外补的4项为DK_icon_global_GiftCoupon_x2_sq、DK_img_Activity_bf_bg_18、DK_img_Activity_bf_bg_19、DK_img_Activity_bf_icon_3，均已存在于目标基线的配置引用。本MR保留官方生成白名单，不改这4项原配置。

其中bf_icon_3在origin/dev_festival的Display0/Path0，其他3项均已注册；已报leader并写入MR，交全量审查方单独处理，不在本案猜替代图。另4条既有Display exportCode缺const告警同样未借本案修复。这些存量项不等同于本案新宝箱的链路缺失。

## 接手下一步

由维护者合入!5466。实机由leader另排：核非节日只涨旧901、节日多笔累计到200/500可领新奖、日切重置与不可重复领、自选81卡及紫金图显示。未触发Jenkins/jolt、未部署、未操作共享Unity，不能将本地导表通过写成实机或上线通过。所有WT、旧导表与候选图保留。
