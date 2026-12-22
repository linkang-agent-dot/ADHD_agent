按用户11-19新口径：今天改动改投master，dev不再合。阿迪娜至尊底板v2-2已由leader14:36验收，df已推e72133eba54；本MR从origin/master最新基线fe21f355d02bda6dd9b9fb9535389c33c5f582bc独立建立，仅搬入同一已验PNG原名替换，未cherry-pick或混入df其他改动。

198×72 RGBA，字底对比5.27、最暗字色保守下限3.48，均≥3。保持外框/alpha/尺寸/位置，PNG SHA256=da9934577c2bf6ea20cd20c49f22602128002d4532bcf70ab4d4c6e78be30950。meta不变，GUID af0828c8acea41ccad32e3cbee2c76a0不变；仅1个PNG，不含TSV/代码/导表产物。

按本次要求在本人master基线WT完整本地ExportTable exit0，protoc/localization/MD5三签名齐，0错误，358条警告。命令python -X utf8 -u <KB本任务目录>/run_official_export.py；cwd=D:/X3Worktrees/adina-plate-master-20261119/gdconfig/Tools/table_exporter；输入本WT/gdconfig/tsv，X3_CLIENT_ROOT本WT/client；日志D:/X3Export/adina-plate-master-20261119/export.log。commit=fd248fe23c8d8babb8c9f1aba8ff4bac0e066e89。

本MR交用户或zhangli合。旧dev MR!5891将在本MR建立并核实后留言改投去向并关闭（若已合则如实报告，不回滚）；不删除其分支。不直推master，不合并、不热更、不触碰共享Unity。源图发布需客户端资源更新，提交/本地导表不代替DLC或实机发布验证。
