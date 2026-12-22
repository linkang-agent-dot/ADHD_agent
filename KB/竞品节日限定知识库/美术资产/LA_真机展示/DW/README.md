# Dark War 原资源真机验证

目标：验证猎天战鹰40001、警车40002原模型、walk和原粒子，明确固定源TRS/LOD、自定义脚本和观察镜头的边界。观察区间不等同游戏最终展示周期。

当前：v6战鹰probe已在Android实测失败，0/18原包加载、0帧。原生日志明确 `Expected version: 2022.3.61f1c1. Actual version: 2021.3.58f1.`，18份序列化文件均报同错。GLES3/Adreno740/Linear正常；失败发生在root、walk、粒子或材质检查前，不能说这些内容已经验证。

警车完整18包输入已准备，尚未提交；同一个包集和加载器的版本问题未修复，不重复跑必失败条件。不扩下载267依赖、不替换Shader、不生成伪动效。下一步由主对话解决播放器与原包序列化版本兼容后重新派真机。

机器证据见 [viewer_v6_result.json](viewer_v6_result.json)。原始输出在D盘 `la_device_presentation_20261117/viewer_results/20261117-153354-f422f5/out/20261117-153354-f422f5/`，关键原生log为 `viewer-logcat-12719.txt:299`；完整probe/completion保留全部错误。

复用工具：`scripts/dw_device_stage.py` 核已完成APK0.6.0/code6与主对话SHA、完整18包和Linear配置，调用既有stage的dw profile；`scripts/dw_device_submit.py` 只在OnePlus fresh ready/无job时提交。runner同款probe→capture，以新run_id识别，支持 `original_walk_fx_interval`、JSONL `time_seconds`、2.4秒/30fps/2048=72帧；不需要LA的Timeline或frame_metadata.json。

产物和APK均在D盘。没有运行Editor，没有覆盖原LA/DW/X2/X3账号或数据。失败viewer取齐后只清理本次精确SHA/run_id对应的独立包，清理与最终设备释放见机器报告。

备用原客户端路径已只读核查：原XAPK manifest身份为 `com.readygo.dark.gp` / `1.250.670` / code1631；OnePlus最近已回收的任务20261117-153354-f422f5前后第三方包清单均无此精确包。没有已核访客进度或皮肤预览入口；本次未发新设备job、未安装、未启动。仅依据已有清单，不冒称新鲜实时设备枚举，见 [原客户端已装只读排查.json](原客户端已装只读排查.json)。
