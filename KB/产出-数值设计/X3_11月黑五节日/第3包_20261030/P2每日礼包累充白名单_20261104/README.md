# #14 每日礼包P2付费包累充白名单｜已合入

正式skill[合后补审台账与问题](../P2P3合后补审_20261104/README.md)已补齐：verify exit0、439行完整；业务未全通过，保留629串组、额外12付款SKU差集和103912门槛文案等问题。未倒填合前已审，未顺手修配置。

2026-11-04 用户授权合入后，!5023 已去 WIP、合入 dev_festival_11，merge commit `c2148abec3c8aa130648595eedef73fb63b391b9`。随后 !4994 P3 回合最新 df11，五个白名单格按双方成员并集融合，最新 df11 `3bd27a15b84586fdd7741768965abe9399be9457` 中各为 **99 项**（原89＋P2五包＋P3五包），均含800055～800064。未补31项历史差异。

最新 df11 在独立 WT 完整执行 `python -X utf8 ExportTable.py` exit0，实际生成的 ActvOnline.bytes 反解与上述计数一致；未排 Jenkins、未实购。当前收口证据见 [合入与二进制反查](合入验收_20261104/README.md)。下文保留原 WIP 的89→94实施快照，不能用作最新合入状态。

目标：让800055～800059进入指定五条累充的Pack.ID白名单。只在本人独立WT改了一张表的五个单元格，现有顺序和其他字段逐字保留；未操作Unity/主仓工作区/iGame，未部署或合入。

- WT：`D:\X3Worktrees\bf-p2-whitelist-df11-20261104`
- 分支：`feature/bf-p2-whitelist-df11-20261104`，基于df11 f771e1a92cd1729e6c2cb6d0dd8ec225fec9ddfa。
- 提交：`615f93be8f696ac3cfb65cf29bad3045ee9237c3`，PUSH-VERIFY远端=HEAD、工作区干净；[WIP !5023](https://git.tap4fun.com/x3/x3-project/-/merge_requests/5023) → dev_festival_11，opened、can_be_merged、has_conflicts=false，未合入。

## 三分支现状与104项差异

开工fetch后冻结源：dev fdd7789d7046e619f5b48cb44fd8dce659e47762；df11 f771e1a92cd1729e6c2cb6d0dd8ec225fec9ddfa；qa 90e346886b3a4b8437319d8509f22f0f9cd51c5b。五条AO在dev/qa各104项、df11各89项；三边均缺本批五包。已向leader报告“104”属于dev/qa现状。按纯追加，只保留目标df11原89项并追加5项→94；未顺手补别的15项，不把dev/qa整列覆盖过来。

|目标ActvOnline.ID|字段|原数量|新增Pack.ID|完成数量|
|---|---|---:|---|---:|
|100652|RechargePointPackWhitelist|89|800055、800056、800057、800058、800059|94|
|100653|RechargePointPackWhitelist|89|800055、800056、800057、800058、800059|94|
|100654|RechargePointPackWhitelist|89|800055、800056、800057、800058、800059|94|
|100655|RechargePointPackWhitelist|89|800055、800056、800057、800058、800059|94|
|100656|RechargePointPackWhitelist|89|800055、800056、800057、800058、800059|94|

## 引用链及验证

- 英文表头定位RechargePointPackWhitelist，类型int[]、跨表引用Pack，字段说明明确填Pack.ID，非空启用TaskType902白名单。没有按固定列号写入。
- 五个Pack.ID均IsOn=1、PackType16、Price105（$4.99）、Reward组40529；每日P2入口AO103016→ActvPack3012→800055～59。未改礼包奖励、价格、时间或累计门槛。
- 双解析验证：csv读取表头，原字节split定位数据行；只改100652～100656这五行目标字段，旧89项顺序及所有其他字节不动，五项均唯一追加。三分支现状也用csv和原字节交叉核对。
- 官方本地命令`python -X utf8 ExportTable.py`，cwd为本WT/gdconfig/Tools/table_exporter；exit0、0错误、344警告（342 unused proto import、2条稀疏WT素材/DK检查跳过），572份配置bytes，protoc/本地化/MD5三签名齐。未触发Jenkins。
- 实际ActvOnline.bytes已用本次生成pb反解：五行各94项且包含全部新增ID；反向索引五包均指向Content629/630/631/632（100652与100653共用629，因此去重为4个Content），不是只看TSV文本。相关JSON与二进制SHA在证据目录。
- git diff --check报告5条被修改行原有的尾部空列Tab；已核这些字节前后相同，不为格式消除而删TSV空列。原始报告保留，未声称格式检查零告警。
- 增量配置dry-run显式HEAD对origin/dev_festival_11，exit0、无配置冲突；独立守门[10/11项通过](independent_config_review.json)：名单结构、引用、本地导出均通过；价值对账cannot_verify为1项阻断（新增积分触发的累充返利价值/数量及人数×人均敞口未量化），因此不能称完整配置经济验收通过。未实购，不冒称服务端运行生效；需要对应活动开放与正常支付链路，合入/部署另行授权。

## 接管

证据目录含三分支快照、逐字节变更证明、完整导表日志、实际bytes和反解。原过程目录D:/X3BFOffline_20261104，导表输出保留在本人WT gdconfig/temp_dev，未经确认不删。与!4997的3735九包白名单新增为独立改动，未改该MR；以后整合若同五行冲突，应按列表并集融合，保留双方新增，禁止整行选边。

追加只读调查：[净差15的31项明细与历史](31项差异与历史核查/README.md)。31项全部在当前df11 Pack表不存在；旧dev_festival104已定位59b/0fe，未回流到当前df11。仅报告，未补这些项。
