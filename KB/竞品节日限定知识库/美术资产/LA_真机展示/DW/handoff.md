# DW v6 真机接管

结论：当前独立播放器与原序列化文件版本不兼容，目标动画尚未获得。原生18条报错均为播放器2022.3.61f1c1期望与原文件2021.3.58f1不符；0/18包、0帧。GLES3/Linear成功，不把图形设备成功当原资源成功。

实际改动：既有la_device_stage_viewer/runner增加dw profile（独立StreamingAssets路径、完整18包字段、Linear、观察区间mode和JSONL time_seconds）；新增dw_device_stage/submit/finalize_failure_v6。没有改DW播放器源码/Unity工程或共享图库；只在本owned DW目录写报告。

验证：实际APK0.6.0/code6 SHA `621a731e9699e17cc6d0909d8a3004fd1b718c5871cf821a918bf84ab61b67f9`；战鹰任务20261117-153354-f422f5 failed/exit1，fetch+verify=true。关键log `viewer-logcat-12719.txt:299`，完整原probe含18包错误。失败run为20261118-033548-003。

清理：任务20261117-153540-8c3b88 passed/exit0、fetch/verify=true；核已安装APK精确SHA及failed runid，二次取齐整个files后只卸本次viewer，其他包清单一致。最新OnePlus ready/无job，释放证据D盘dw_v6_release_device.json。没有操作原游戏账号，没有Editor，没有设备录像。

未决：警车输入已stage但未提交，因共用18包和原加载器在相同版本条件下必失败；未下载267依赖，未动Shader、原包头或资源版本字符串。目标walk/粒子/自定义脚本门禁尚未执行，不能说14/5粒子或骨骼运动通过。

主对话下一步：先解决2021.3.58f1原包与播放器的版本兼容，再给新的实际Succeeded APK和SHA，按同款probe→2.4秒72帧观察区间重验战鹰与警车；镜头仍是资源观察角度、固定源TRS与LOD，最终游戏展示不作为本轮完成声明。机器入口 [viewer_v6_result.json](viewer_v6_result.json)。

备用路径只读排查已完成：原XAPK manifest缓存 `D:\gamelab_cache\dw_native_20261117\apk_settings\range_2177036083_2177038941.bin` 明确包名com.readygo.dark.gp、版本1.250.670/code1631；OnePlus任务20261117-153354-f422f5前后两份pm list packages -3 -f清单精确匹配均0，后续仅清理我方viewer且他包不变。没有既装该原包的证据，也没有原客户端访客或未拥有皮肤预览入口的已有事实；不借类似包名冒认。未新占机、未安装/启动/动账号数据。机器证据 [原客户端已装只读排查.json](原客户端已装只读排查.json)，包含源manifest与两个清单SHA。此结论限已有快照，不称实时fresh枚举。
