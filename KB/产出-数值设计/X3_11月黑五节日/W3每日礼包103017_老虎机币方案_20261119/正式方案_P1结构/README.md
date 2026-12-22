# W3每日礼包P3：df已合，master合集!5905待合

**15:43最新口径已落实**：正式25/125已逐字节纳入唯一master合集[!5905](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5905)@58e11d7d871，本合集master完整导表exit0。W3 df!5900已由外部15:45:53合入fcccf1a7872，保留不动；dev!5901已留言合集去向并close，分支保留，dev不再合。最新唯一发布入口=`../../11-19合集_master_20261119/README.md`；下方初始双MR记录只留作历史。

- df：[!5900](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5900)，功能分支→dev_festival，commit `242bbea2508f783f372ed4ea2e9945547ce3d522`。
- dev：[!5901](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5901)，功能分支→dev，commit `e2fa08c757476d6a903893e2599ea688b3d285f9`。

两MR最新API回读均opened/mergeable、无冲突，diff均仅5表，描述已互链，交用户合并。两次PUSH-VERIFY确认源分支远端SHA=本地；另ls-remote一致。推的是功能分支，未直推df/dev/master，不把MR已提称主线已合。官方merge-tree两支实算也无冲突；并发目标侧变更没有被夹带进MR。

以leader11-19 15:05转达的用户正式改法为唯一需求，替代15:02旧A/B和15:04暂停。旧A/B撤回，本目录独立执行，不复用旧的150/250币或英雄养成料配方。

目标：日包罗盘10+星璃老虎机币25+钻2500+VIP道具25，五包买齐仅大奖币125。新Reward组10301701/10301702，原P1及P3奖励行不动。名字、备注及AO英雄背景改为老虎机/通用黑五主题；礼包名16语只更新五个逻辑键。Tag按指令2300%，采购锚重算单包约6.006x、含大奖约7.006x，不能当23x真实ROI，须回报这个差异。

源和边界=`需求与实现.md`；基线与原行/字段=`precheck.json`；实际变更=`change_manifest.json`；写入脚本=`apply_config.py`。本人稀疏WT分别`D:/X3Worktrees/w3-daily-slot-df-20261119`与`D:/X3Worktrees/w3-daily-slot-dev-20261119`，五表14+/8-；dev用官方row_sync搬行、零字节差异。

完整官方导表命令`python -X utf8 -u <本目录>/run_official_export.py df|dev`，cwd为各WT/gdconfig/Tools/table_exporter，输入本WT/gdconfig/tsv，X3_CLIENT_ROOT为本WT/client；输出全在`D:/X3Export/w3-daily-slot-df|dev-20261119`。两支最终exit0、protoc/localization/MD5三签名齐、0错误、各358条unused-import警告，日志各输出目录`export.log`。机器回执=`config_verification.json`，API回执=`df_mr_receipt.json`/`dev_mr_receipt.json`及各自diff。正式内容、旧组不变、五名称键和全部其他别名每次出现值不变均核通过；旧重复Text键非本案引入，不改他人数据。pre-push两支各报2类i18n软告警、硬阻塞0，未绕过hook。

独立验收=`task-checker-report.json`：6/9、blockers4（3条未通过规则＋cannot_verify汇总标签），实际技术与正式需求一致；不宣称清单全绿。两条是既知旧规则冲突（P2 QA工具不适用X3、seq从1与官方组内连续冲突），另为全服N未知。按本案标定口径满购87400N钻，N≥115达千万钻、N≥58达万美元，不能声称已核全服实际敞口；2300%标签差异已向leader及MR明示。源配置已提交，不代表运行时视觉验收或已上线。

授权终点是双MR交用户合；W3提单前合入，11-30活动开启前配置热更。没有授权执行热更、主线直推或共享Unity操作。目录与WT保留，不清理未经批准的内容。
