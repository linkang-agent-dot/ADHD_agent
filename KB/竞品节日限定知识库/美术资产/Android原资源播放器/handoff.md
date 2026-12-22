# Android 最小播放器源码接管

结论：两份最小源码已交父agent审阅，可进入单batch编译测试；**源码未编译，未生成APK，未装手机**。第一闭环仅22原包/黑鸦普通_world根/GLES3原材质与标准Timeline/粒子probe及可选t0单帧，完整周期留下一步。

实际改动：新增 `scripts/android_original_preview/AndroidOriginalBuild.cs` 与 `OriginalBundlePlayer.cs`；只在本分配目录及本KB目录写文件。没有写 `D:\CompetitorRender`、没有启动Unity、没有占设备。

来源核实：读了LA装配清单、Runtime Timeline1.7.7源码与原WorldScene YAML；资源组核准Gamma/WorldScene globals、FOV10/default dist100 angle44.375及Control轨粒子所有权。普通_world无需额外GPU驱动。原根TRS不改，不加未经证明的lookAtFor3D物体角。

验证：静态可读源码和构建/回收协议已具备，编译、原Android Shader支持、Timeline实际播放、原图质量均**未验**，由主对话的单batch/真机闭环验证。Editor不拿DX11 Shader.isSupported拦Android出包。

未决：Mono ARMv7缺NDK是否能在当前模块组合出包需真实BuildReport；完整10.6667秒采帧尚未实现；原世界地形/UI/相机后处理和与真机资源789的逐件同版绑定未完成。即使单帧通过仍不计游戏完整展示验收。

主对话下一步：按README复制Runtime Timeline源码到Assets、复制两份C#，配置D盘缓存和4GiB磁盘门槛，以 `-buildTarget Android -noUpm -executeMethod AndroidOriginalBuild.Build` 运行一次受控batch。真机组协议已对齐：persistentDataPath根probe/completion、run_id匹配、完整request配置、probe-only不当0帧capture成功。
