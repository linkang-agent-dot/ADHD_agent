# C040 · T0044 独立 MR 审查

**退回 dev，暂不合入 !7930。** 服务端入库错误可能被吞，仍扣券、占格并显示奖励。config 同时处理 P2–P4。!7929 的 Editor 白名单静态核对通过，未核 Editor 实际显示。未执行编译、导表、部署、真机验证或线上库存查询。仅做 MR 审查，未切分支、写项目文件、提交、推送或合并。

审查时间 2026-12-22 10:18（北京时间，已回读源分支与 MR head）。上游未给完整 SHA 或源分支，以下以 GitLab MR、实时源分支及本地 Git 对象三方一致值为准，无法另证与上游未报的 SHA 相同。

|对象|源 → 目标|完整 head SHA|末次提交时间 +08|结果|
|---|---|---|---|---|
|[!7930](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7930) 混合 MR|fix/C040-T0028-master → master|3a84b8cf90784ded8786217c269a059fdd3b8fc9|12-21 21:02:14|代码退回、配置及文案退回、资源静态通过|
|[!7929](https://git.tap4fun.com/x3/x3-project/-/merge_requests/7929) Editor|fix/C040-T0028-editor → master|6751fd6111ae088faec52b0d32066b0b14e0ca85|12-21 20:51:09|设置静态通过，真机 DLC 不含此项|

无另提的配置或资源 MR。!7633 圣夜截击另线，未审、未安排版本。共同 merge-base 为 15aa421b680882f43efdab2753bddc057e3b75b4。两次 gitlab_mr.py show 均 opened、Draft。独立跑 git -C C:/x3-project diff 及 diff --numstat 基线..各 head；git log --oneline 各head..origin/master -- 各自路径均空。队列 acquire 返回 PermissionError 13，无法写主仓执行 fetch，build_review 内置 fetch 也未据此认定成功。本地 origin/master=750bf141fbca5fa3d6237270b14e8644442a6194。另以 GitLab compare 直比基线到实时 master eca0d8c561910896e96abe5288aecdc9f375a95b，4 提交 f0ae64c6、750bf141、e525f3eb、eca0d8c5，4 路径、无超时，与本案 27 路径交集为空。两 MR 互不改同一文件。当前无同格追加丢失或并行新键冲突证据，合前需再读最新目标。

## 一、真问题（8 条配置记录归并为 4 项）

### P1 · 发奖失败后仍然记成功，退 dev

关联 C05、R10、R11、K19、N09、bug-lib-016。复核提交 ddd454e5d78 与 3a84b8cf907。以下均在 server/GameServer.Hotfix/PlayerMeta 下。

- Activity/ActivityMeta.PayGacha.cs:378–408 查活动开放、类型、配置和玩家数据。Activity/ActivityMeta.PayGachaTier.cs:115–124 先扣券，139 补发也走同一发奖方法。
- 342–348 新加了错误日志，调用 HandleEndowItemDatas 只传 needShowTip:false。Storage/StorageMeta.Endow.cs:92–94 的 requireItemGrantSuccess 默认 false，228–231 在该参数为 true 时才透传 AddItemList 失败，296 返回成功。Storage/StorageMeta.cs:640–656 确有非成功出口，661–663 正常溢出另走邮件，不能笼统声称背包满必丢奖。
- 即使收到非成功，ActivityMeta.PayGachaTier.cs:351–352、371–388 仍更新次数、格位、ack.rewards，139–141 补发还会记入 BI。新增日志不能保障玩家权益。这是静态错误路径，未认定已有玩家损失。
- 期望显式承接入库失败，可参考 ActivityMeta.SmallRandomWheel.cs:296；同时保证失败时不虚报已得、扣发一致，部分成功的主奖/补发可幂等恢复，重试不重复发放。验证主奖失败、补发中途失败、重复请求和溢出邮件，不可只改一个参数。

### P2 · 活动兜底邮件空，退 config

K05、PC-001、must-check-024、precheck-list-004、gate-config-005。git show 3a84b8cf907:gdconfig/tsv/ActvOnline__ActvOnline.tsv 第 1069 行，106903 的 GroupId 从空到 10024、Priority 从空到 999，MailID 仍空。类型 69 不属类型 8 例外，按清单补 101109。ActivityMeta.cs:4122 回收另走 ActvItemRecycleMail，不能用缺省 MailID 推断实际回收失败。

### P3 · 合服屏蔽漏填，退 config

PC-024、precheck-list-013。同表同一行 ServerMergeShield 空。按英文表头复算 10024 共 23 行，另外 22 行均为 1 且 MailID=101109。按节日规则补 ServerMergeShield=1，避免合服范围与同组口径不一致。

### P4 · 返场外显仍称限定，退 config

precheck-list-023、K17。存量措辞，本次归组沿用。ActvOnline:1069 ActvDesc、i18n/Text__Text.tsv 的 TXT_ActvOnline_ActvDesc_106903 含“限定外显再度返场”及 “Limited cosmetics”。复核 3a84b8cf907 的 ActvPayGachaReward 69030019 → Item 15155、ObtainID 100299，Reward 30461 行 4508 也投放 15155；69030021 → 15025 另见 Reward 50807 行 6060。依清单去掉限定措辞，保留返场含义并同步 16 语。未断言其他来源本周同时开放。

## 二、未核与复验

**配置 31 条未核，代码 C03、C08 两条未核。** 以下按归属汇总，补审编号为交叉引用，不重复计数。实际证据见 formal/ledger_part1–4.csv。所有未核按不通过登记。

- numeric 及本人依据，4 条。PC-004、must-check-127/163、precheck-list-066。方案 01-Numeric.md:81 明写 10 钻，与通用抽奖回收 R2100 的 1 钻有差异。本人保留 master 奖池的决定未明确覆盖回收单价。须核 106903、30003、2026510、每枚 10 钻的准确批准及实存。满购未花每人每周期最多 11.4 万钻，较通用高 10.26 万钻。不要自行改价。另 must-check-149 一条需核 166005 当期最高可选价。
- 部署及窗口，16 条。PC-030/033/038/040、must-check-079/084/145/169、precheck-list-011/012/024/057/058/068、bug-lib-012/015，另 gate-festival-012 一条核多期是否真重叠。TimeCycle 6903 为开服 9999 天占位，无宿主排期，须核 beta 330 实单、服列表、礼包及外显同窗。核对生产范围仅作上线前置，禁止本案改正式环境或共享服时间。
- 构建与运行，9 条。must-check-083、precheck-list-050/054/055/056/060/061、bug-lib-011、gate-festival-001。合后复查导表时间、镜像、R1、DLC 内容和运行日志。老包 5133 + 含修复的 beta DLC 同会话发 6/5、消耗及重登，核红点、榜单模板、跨年日期、五图白框和德语。典藏返场测概率、自选被拒、结束时间变化后的已购次数/币/轮次及在线礼包时间；GiftMeta.Activity.cs:108–120 未推新礼包通知。大富翁测弱网首进、跳过与关闭。Editor 独立复查白块。
- 本岗未触碰 Unity 或 3080；无修后截图。不得用这份静态报告替代 W3 全部真机验收。

### 机检、资源与生效证据

[95165](https://git.tap4fun.com/x3/x3-project/-/pipelines/95165)、[95162](https://git.tap4fun.com/x3/x3-project/-/pipelines/95162) 均 success，quick-check、compat-review 各为 success。pf-robot 两条报告均无问题，但仅 diff。独立 --no-jenkins 结果见代码台账 R15。7930 须导表、同步配置、GameServer.Hotfix 和客户端 DLC；7929 仅 Editor。服务端及 DLC 未实际发布。

displaykey_gate.py --pre-build --ref origin/fix/C040-T0028-master 的 objPath、四文件均 PASS，exit 0。x3_dk_registry_check.py 复跑 7 个键，0/7 未就绪。DK_img_Activity_PayGachaRerun_icon、DK_img_PayGachaRerun_bg、DK_img_calendar_arrow_paygacha、DK_img_PayGachaRerun_wheel、DK_icon_global_rerun_coin、DK_img_gift_bg_28、DK_img_gift_bg_8 均 Display=1、Path=1、guid/path OK。Display_*、Path_* 未改。五个 p1_*_rare.png 的 LFS SHA256 与指定主仓只读文件一致，meta 逐字节相同，较基线只改 alphaIsTransparency 0→1，手机格式 50 保留，缩略目检五张无明显框外画面。概率按钮只新增一个图标 GUID。Editor 白名单按斜杠深度匹配 UI、Shader、Video 三处实际路径，99 个资源漏匹配 0。无新增视频、无改 BundleMarkConfig，按需反查见 C01–03。

## 三、历史单及台账验收

历史单索引 Jira 拉取于 2026-12-21。187 行共 180 个不同单号。对本地 git log --all --no-merges 的提交标题按完整 X3NEW 单号匹配，**109 个单号（114 行）未检出同号非合并提交**，其余 71 个有候选。未检出不能证明从未修复，同号也不证明修法已继承。见 [历史单提交索引](历史单提交索引.csv)。bug_library.py 的 FAMILIES 中转盘覆盖 10/60/509，未列 69，不能以通用历史单代替本玩法专属覆盖。建议清单维护方补类型映射。P1 属 C05 和 G-16 已有检查，P2–P4 均已有清单项，本轮未新增清单。

build_review.py --ao 106903 --ref origin/fix/C040-T0028-master --out T0044/formal 输出如下。

```
范围 1 个活动（ActvType 69）
条目 548（机检预填 80）：must-check 169，precheck-list 72，bug-lib 18，gate-config 9，gate-festival 13，bug-index 187
```

初验 135/38/375。复核后修正 PC-024 同组数量，PC-004 因缺准确例外及实存改未核。verify_ledger.py 再验 exit 0。

```
通过 134 / 不通过 39 / 不适用 375
✅ 台账完整
```

[代码台账](代码台账.md) · [配置数值补审](配置数值补审.md) · [机检报告](formal/precheck.md) · [第一片](formal/ledger_part1.csv) · [第二片](formal/ledger_part2.csv) · [第三片](formal/ledger_part3.csv) · [第四片](formal/ledger_part4.csv)

复审按本报告两条完整 SHA 至新 head 的增量，加以上未通过项。保留 master 原奖池，不带 936b9d8f8df。
