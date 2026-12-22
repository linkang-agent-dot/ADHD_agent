# Unity新脚本meta GUID长度错误导致离线编译假覆盖

- 日期：2026-11-27
- 现象：HeroSkinChromaControl.cs离线CSC过而UnityCS0246，实际rsp没该文件且AssetDatabase无GUID无importer
- 根因：Phase1提供的meta GUID只有31位，Unity忽略该CS；离线CSC按磁盘收集未验GUID
- 处理：修成32位GUID并原生ImportAsset重编，新增meta长度与导入器证据，不用DLL替换
- 状态：已修正
