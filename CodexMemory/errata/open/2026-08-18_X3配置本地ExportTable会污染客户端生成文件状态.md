# X3配置本地ExportTable会污染客户端生成文件状态

- 日期：2026-08-18
- 现象：在gdconfig执行ExportTable.py验证ActvCrafting TSV后，C:\x3-project客户端约455个CfgProtos生成文件因CRLF重写被git status标记为修改。
- 根因：导表器默认把生成C#回写到共享客户端仓，且使用CRLF；多数文件归一化blob与HEAD相同，但工作树状态被放大。
- 处理：导表前后记录客户端目标目录状态；按git diff --name-only识别真实差异，仅对hash归一化后与HEAD相同的路径执行git add刷新stat并确认无暂存，保留真实ActvCrafting/HeroSkin差异。
- 状态：已修正

- 再犯 2026-08-18：检查导入结果时误读 tsv\\ActvDigKeysLevel.tsv，实际文件为 ActvDigKeys__ActvDigKeysLevel.tsv

- 再犯 2026-11-04：L4用since=2026-11-04扫描0个合并，但HEAD确为同日11:01双父提交
