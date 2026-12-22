# 黑五df内容同步与8501补回：最终交接

> **11-12 21:30 起的现行状态看这里 → [d1_三分支唯一合集_20261112/README.md](d1_三分支唯一合集_20261112/README.md)**：用户令「每个分支只留一条」，现役唯一 MR = master !5501 / dev !5490 / df !5509（d1 接手，6d 停手）。!5483 已于 20:04 合进 master，并已回流 dev；下文是 21:30 之前的历史。

> **11-13 master 补 11 月 df 内容（艾琳娜配音等）→ [d1_master补11月df内容_20261113/README.md](d1_master补11月df内容_20261113/README.md)**

已按用户/leader19:40定稿补回8501的3条挖孔货架。三处均已推送并close→reopen，本窗口未自行合并、未部署。最终读回df小MR已于19:53由负责人合入dev_festival（merge bcd7c9cb1d9）；dev/master仍交用户或zhangli审合。

dev新SHA的配置审查[892671](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5490#note_892671)仍列8502换号和旧竿两项条件性风险，恰属用户/leader已采纳ad复核的可接受取舍范围；当前MR描述已写明理由，无需再为此改代码。该新审查没有再报8501货架丢失。master新SHA的AI结果在最终抓取时尚未返回；不宣称全部AI无问题。df合后又fetch并反查远端3行，均与master源行SHA一致，证据restore8501/df_merged_branch_verification.json。

| 目标 | MR | 已核实远端tip | 当前状态 |
|---|---|---|---|
| dev_festival小修 | [!5492](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5492) | `0e2f9f6c071a39f3d815b8addbdcc3797e241a8e` | merged / 非Draft / 冲突=False |
| dev合集 | [!5490](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5490) | `beec48f58fb3dbcabc9629fa1271c9d9d77e1eec` | opened / 非Draft / 冲突=False |
| master合集 | [!5483](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5483) | `34b69be31db052030bebee55c2082d4ac8124179` | opened / 非Draft / 冲突=False |

## 本轮修复与决定

- 恢复850101/850102/850103，源为origin/master固定12f1c9e8d25的完整字节行；原ID/字段/限购200、20、0全保留。df从最新f5fbe3c开fix分支，只1表3增；两合集追加同一修复，不开重复合集。
- 原因：108501/108502仍IsOn1、ContentID8501；UIDigKeysShop按ContentID读货架。df3388bff854c钓鱼商店重建误把此3行当钓鱼旧行删掉，造成挖孔补给站空表。
- 用户/leader采纳ad note892465结论：8502换号、删旧竿和Catch改判定为可接受取舍，Reward删组与ResourceMgr缺符号为误报。本案先前“其余风险待定”状态已被本次决定取代；不再要求重复线上查询。本轮只修8501。
- MESSAGE2671已在两合集，补回3行时保持原字节，不重复升号。df源亦已2671；TABLE/MIN均不变。无需额外版本提交或重复推送。

## 验证

| 项 | 证据 |
|---|---|
| 官方行同步 | restore8501/source_view.json：本地仅3增source-view，原master3行逐字节加入df基线，再用x3_row_sync_branch同步三处，dry/apply全部0；无cherry-pick。 |
| 单表双向字节审计 | 三份table_audit.json：3增0删0改原行，剔除恢复3行后整表与改前字节完全相同；3行SHA同master原行，8502仍16行；AO→Content8501→Item引用有效。 |
| 三处完整本地Export | 三份export_receipt.json均exit0；protoc/localization/MD5三成功签名齐，独立验收读取日志0 ERROR/0 Traceback；表SHA稳定。 |
| 增量范围 | 各commit_receipt.json：相对父提交仅ActvExchange一表，CS/资源/导表器/VersionControl均未变；两个合集其余29表SHA与原独立审计一致。 |
| 编译/协议 | dev/master沿用final_compile.json（0错）与protocol_regeneration_r2.json（官方compare0/幂等）；本轮同字节CS/协议不重编、不重跑30表审计。df小MR纯TSV，无新客户端编译项。 |
| 独立验收 | restore8501/task_checker.json：5/5通过，涵盖3WT分支、逐字节原值、非目标字节、引用及新导表。 |
| 推送/MR | 三份publish_receipt.json及final_verification.json：ls-remote=当前tip，MR源SHA读回一致、opened非Draft；每单close→reopen已核实，新AI若未返回匹配当前SHA的评论则仍记pending。 |

Export命令（每份回执含实际命令/cwd/exit/日志）：
`python C:/ADHD_agent/KB/产出-数据分析/X3_万圣_分R投放偏好_20261111/run_daily_recharge_dev_export.py D:/X3Export/restore8501-<df|dev|master>-20261112-r1 <相应WT>`
有效cwd：该WT/gdconfig/Tools/table_exporter；日志为各out/ExportTable.log。没有Jenkins/jolt，没有占共享Unity。

## 原合集范围与发布待办

两合集保留11个源MR、10个唯一merge：!5441、!5451、!5465、!5471、!5450、!5350、!5327（含!5194）、!5466、!5478、!5479，依赖5441→5478→5479已满足；每侧净287文件，包含30表。8501本轮修复叠加在其上，原完整路径清单在最新MR描述。

dev !5490替代!5443/!5456/!5467/!5472，旧4单由leader关闭。本窗口不处理、不合MR。

- !5478：打包负责人补核Res/Audio/HeroClubQte进包登记并真打包。
- 艾琳娜边框留白不透明仍待df资源复核。
- 实机播放、领取、每日刷新、QTE音频释放/帧注销未验；GUI ledger仍runtime pending，不报告GUI完成。
- !5327涉及非Hotfix DataModel和网络协议，需完整服务端构建及相应进程部署重启；2671客户端与服务端配套交付。CS/资源DLC或整包由发布owner判定，Text单独热更不足以带每日任务名前缀。
- 公开版本且ENABLE_CHECK_MSG_VERSION开启时不等消息版本回1001013；源码默认false，实际线上开关未核。该静态发布事实不随本次兼容取舍改变。

## 接管入口与历史

当前FINAL：本README；restore8501/下source_view、三处table_audit/export_receipt/commit_receipt/publish_receipt、final_verification与task_checker；最新MR描述和远端快照也在该目录。
原迁移三门禁、完整源清单、逐cell独立审计保留在根目录；本轮只为ActvExchange追加授权3行，其他输入通过SHA/净diff桥接继承。旧README完整留为README_before_restore8501.md。compat_review/兼容自查结论.md是修前历史，已由本轮修复及用户定稿取代，不能再用它阻止已接受的其余取舍。

字节恢复范式：官方row_sync不支持ID过滤时，先用独立临时index构造“基线＋精确源行”的本地Git源视图，断言3增0删，再用官方工具应用；绝不倒放整张表/逆cherry-pick误带其它旧行。脚本prepare_restore8501.py、restore8501_rows.py可复用，证据包含源固定SHA与每行SHA。

## 合集之外：集卡每日礼包单文件

**作废（leader 20:30更正）**：[归档说明](CardBookDailyPack_单文件同步/README.md)。!5496/!5497已由leader关闭，两fix分支不再推送或另开MR。df整文件同步会删除zoe 11-11在dev加入的e630dc9b7ce礼包曝光埋点，不能按blob不同判定df较新；原编译/独审只证明静态性质，未发现历史来源错误，不代表业务同步正确。今后单文件迁移先git log -S追差异来源。!5505集卡册跳转修复不受此撤销影响。

## 集卡册跳转与鉴赏证预览：重做5416

新df [!5505](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5505) tip5055c3435b9已提交并重开审查，非Draft无冲突，未合。最新df上仅2CS重做自动直达guard与按配置汇总54卡黑金奖励预览，并适配现役禁用HLG/缩放模板；离线编译0错、静态独立6/6。实机未验、旧5416留leader关闭。当前[接管文档](CardBookJump_CertPreview_重做5416/README.md)。

20:40新指令下，dev [!5507](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5507) tip425a76cd04b、master [!5508](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5508) tipe34dfdf58e7，各基于本目标仅插入6行guard，未整文件同步，编译0错、已重开审查未合/实机未验。两边鉴赏证仍写死四项，只读回报未改，详见[最小防护接管文档](CardBookJump_dev_master_最小防护/README.md)。
