# DW Android 原资源播放器交接

- **结论**：已交独立 Runtime + 精确两根源表 + Editor Builder 和完整18包 request；原 walk / 原粒子 / legacy警灯接入源码就绪，尚未编译或真机。
- **实际改动**：仅 `scripts/dw_android_original_preview/` 和本播放器子目录。Linear/GLES3/MonoARMv7、0.6.0/code6、NDK偏好finally恢复、D盘工程输出；不改LA、D工程、设备、图库、原manifest或上级README。
- **验证**：两根/7个源自定义slot/14与5粒子静态对应，3份完整JSON reload且各18包，18原件SHA与33,516,994字节核对；ClipPlayable原FBX子资产路径、逐帧有效槽在Render/PNG前、Linear与NDKfinally检查通过。报告不是Unity编译证据。
- **未决**：实际Android是否兼容2021原包、18目标图加载是否够；原缺失自定义脚本/LOD/scale/可见性切换未实现；原镜头和Shader globals/环境未核，当前为明确观察镜头+诊断光。完整表现需帧目视，不能凭probe宣布游戏展示完成。
- **父任务下一步**：审3份C#；独立D工程复制，不和LA同名Runtime混编；以DwAndroidOriginalBuild.Build单batch构建（DW_PREVIEW_CONFIG/default_probe，DW_PREVIEW_APK，原portableNDK环境）；设备先probe，再分别用40001/40002完整request采默认72帧区间。失败回收probe/Unitylog说明真实卡点，不猜补267包、不替换Shader。
