# Top Force：安装成功，连接超时1001

三split原包已装启动；[实际原图](live_before.png)为Notice：“Connection to server timed out. Please try again later.(1001)”。未点Confirm，未填写/选择账号，未到主城或节日；不据此推定所有服务器故障。

来源为gamelab `Top-Force/apk/Top+Force_3.5.1_APKPure.xapk`。本轮从已观察URL用串行HTTP206读取其manifest与完整APK成员，固定ETag、逐段核Content-Range/长度，ZIP CRC与落盘SHA均通过。**没有存外层XAPK**，保留三份未改签APK合计912,296,399字节；125.518秒、231次Range。AXML均`com.project.idle.cd / versionCode100002`，base版名3.5.1，资源/arm64分包齐全。源文件注明APKPure，不称独立签名来源认证。

缓存与机器证据：[D盘](D:/gamelab_cache/_awm/20261117/topforce_smoke/)，`apk-set-evidence.json`、`manifest_0.json`至`manifest_2.json`、LF校验清单。按源分包读取减少约913MB重复占用，不涉及删除已有文件。Key仅进程内存。

空闲健康SM-G9910，任务`20261117-171943-0876cd`，上传10.7秒。实际passed/exit0、运行263.981秒（观察计划180秒）；仅表示脚本安装/观察正常结束。fingerprint`055e0b5b90b8036eb407676364080c02d8de8bf95b15a6243180107ecc085604`，verify真，自动卸载`com.project.idle.cd`、设备ready无job。见[状态](job.json)、[verify](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)、[观察](observation.json)。只取经前台/租约/敏感字段检查的实时PNG，未取整个输出包。

[历史节日拆解](../../TopForce/节日限定拆解.md)继续保留3.5.1/ria_release静态来源边界；本轮未验证实际服务器渠道与活动在线。需要可用连接后再核节日入口，不能用网络提示代替“没有游客”或“无活动”。
