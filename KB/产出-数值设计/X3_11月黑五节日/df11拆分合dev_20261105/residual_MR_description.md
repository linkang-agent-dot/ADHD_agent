df11→dev 拆分 第 7/8 份（并行 !5124 合入后的唯一净残差）

本单替代旧配置拆分 !5120。审阅期间，其他窗口的 !5124 已把完整df11内容经dev_festival合入dev（64d055c15a5）。逐文件、逐字段、按RewardID审计确认：原第1～5/8份文件完全相同；55新增/7修改Text key全部吸收；26个RewardID的61行业务字段全部相同。当前唯一未吸收的既定意图，是 !5037 的629/633拆组又被带回四个旧任务。

## 差异：1个文件、0增/4删
仅删除 `gdconfig/tsv/ActvTask__ActvTask.tsv` 中62911～62914；它们与63311～63314除ID、ContentID、Parameter1迁移字段外逐格一致。保留633四档、Reward60350～60353和所有Count/价格/奖励数值。结果AO100652.ContentID629只加载10档，AO100653.ContentID633只加载4档。

**保留当前dev现值**：五行白名单都是226项（包含原15个208511～525及此前新增项）；不复制旧215/210文件，不改ActvOnline、Pack、Reward、Text或任何C#、资源。

## 验证
- 本人WT `D:\X3Worktrees\df11-split-export-20261105` 基于dev `64d055c15a56b73646e1ffb24bc02489c0edbc7c`。
- `python -X utf8 ExportTable.py` exit0、三签名齐、无Exception/Traceback。
- 实际bytes反查25项通过：两AO分组10/4、四旧Task不存在、四新Task的奖励/Count/Parameter1保留、五白名单226。
- Git diff精确1表4行删除；未动协议、代码，未重跑无关编译。此前7427源编译仅绑定完整6feb锚点，不冒充当前dev所有后续代码已重新编译。
- SHA `13c637d442ff93af1d16b07b8d479f8b83967ec1`，远端已用ls-remote手动核实；自动push核验未定位仓库，不以自动结果替代手动证据。

## 合入与环境
只需合本净残差；原!5114～!5121保留为审阅记录，不再重复合已由!5124吸收的内容。原!5120由本单替代。
dev_festival当前同样回归14/4；如共享环境最终选dev_festival，该分支也须吸收本四行修正后再验收。本文没有代替leader批准另一条分支的合入或主仓升级。

证据：`C:\ADHD_agent\KB\产出-数值设计\X3_11月黑五节日\df11拆分合dev_20261105\residual_bytes_verification.json`、`residual_export_receipt.json`、`concurrent_intent_residue.json`。未连接Unity、未部署、未修改共享工作区。
