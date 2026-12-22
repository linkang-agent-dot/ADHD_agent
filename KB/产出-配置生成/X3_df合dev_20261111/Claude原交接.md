# df→dev 合并交接（11-11 17:50 停，明早续）
- WT：D:\X3Merge_df2dev_20261111\wt（稀疏，分支 merge/dev_festival-into-dev-1111，**未推送**）
- 本地合并提交 d50fcf29eeb，父=c250e72696f(dev) + 3c85f25acd8(df)，基点 96fec1e38d8
- 预演：dev 领先 115（非合并 77），df 领先 150（非合并 103）；0 冲突；tsv 无双改；L1 零丢行（39 张表）
- 9 个双改文件全为正交改动：dev 下线捐献活动、清死代码；df 新增老虎机和服务器累充团购
  - 文件：AllTableDataMd5、VersionControl（MESSAGE_VERSION 2667→2670 仅 df 改）、TypeAutoRegisterGen、UITypeAutoRegisterGen、ActivityConst、SysOpReason、client/server ActivityMeta、GiftMeta
- ⚠ commit 时某个 hook 打印「生成失败。请修复生成错误并重新运行。」，但提交照样落了，明早先查是哪个 hook
- 明早待办：
  1. fetch，看 dev/df 有没有前进，有就再合一次
  2. 本地 ExportTable，跑完把生成物还原
  3. ProtoGen 四份 md5 对账
  4. 客户端离线编译（重点查 df 代码有没有引用 dev 删掉的类/贴图 GUID）和服务端编译（输出放 D 盘）
  5. L2~L4 审计 + x3_merge_asset_loss_check
  6. 推送 → 开 MR 到 dev

## 续记（11-11 19:50，linkang-1a 窗口，因用量上限停）
- 19:30 重新 fetch：dev=c250e72696f、df=3c85f25acd8 均未前进；合并提交 d50fcf29eeb 仍有效，未推送。
- 已绿（日志在 audit\）：L1 零丢行39表 / L2 零覆盖 / L3 Reward 零串列 / L4 无撞号 / i18n key 两父零丢 / 未改行真变0 / pre_push_check dry-run 无冲突。
- 资源吞没检查报「致命1」= 误报：相对 df 消失 135 个是 dev 有意删（73eb4b23b55 捐献活动下线、4ecc954cb31 合并重复贴图），相对 dev 消失 35 个是 df 有意删（769a0ab4c5b 服务端技能改用上游），对侧都没碰。已删 GUID 在 df 改动的资源里 0 引用；全树仅 3 个编辑器索引 json 提到，且与 dev 逐字节相同。
- ⚠ 本地 ExportTable 19:37 起在后台跑（日志 audit\export.log），停手时没看到结果：先看 exit 和三行签名，再对比 audit\pre_export_1111b.txt 把生成物全部还原（git status 应回到干净）。
- 「生成失败」钩子仍未查清：是 dotnet 编译失败的提示，嫌疑 = 第9道闸 check_proto_gen.py（dotnet run ProtogenCli）或第12道闸 check_client_rules.py（稀疏里没有 qa/ClientRules.Tests）。待跑 `python .githooks/check_proto_gen.py --ref HEAD --all` 核实；leader 要求查不清不推。
- 仍未做：ProtoGen md5 对账、9 个双改代码文件逐个复核、客户端离线编译（x3_client_offline_compile.py --root <wt> --out D盘）、服务端编译（--artifacts-path D盘）、推送开 MR→dev（不 squash，链接发 leader linkang-44）、KB README（KB\产出-配置生成\X3_df合dev_20261111\）。
- leader 已定：不做反向 dev→df；!5416 不归本线。
- 【19:55 补】本地 ExportTable 已跑完：exit=0，三行签名齐（protoc 编译成功 / generate localization bytes success / MD5 values generated），Exception/Traceback 0（audit\export.log）。导表后 git status 为空（0 个变化），无需还原。⚠ 「0 变化」是否等于「提交里的生成物与真生成结果一致」未单独证明（可能是输出文件在稀疏范围外），ProtoGen md5 对账仍要做。
