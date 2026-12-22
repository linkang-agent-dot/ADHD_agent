# v2 完整原 Timeline 采样候选

用途：v1 原包/材质/Timeline/粒子真机probe与首帧通过后，在同一小播放器上采黑鸦堡垒完整原Timeline。**当前仅备选源码和diff，v2未编译、未安装、未运行。v1源码、出包输入和 D 工程均未由本子任务改写。**

主对话已回报v1 probe `20261117-141927-459fdb` passed、verify matches：GLES3 / Adreno740 / Gamma、22原包、10.666666666666秒Loop、5粒子/1Animator/1Director、errors为空；该结果不代替v2验证。首帧与后续目视由主对话继续。

## 文件与接入

- [备选完整运行文件](../../../scripts/android_original_preview/v2/OriginalBundlePlayer.cs)
- [仅采样改动的统一diff](../../../scripts/android_original_preview/v2/OriginalBundlePlayer.patch)
- [源SHA与交付状态](源码与补丁状态.json)

v2与v1同类同命名空间，**不能同时复制进Assets编译**。主对话可在v1首轮结束后，用备选文件替换隔离工程运行文件，或审diff后只合入采样改动。若D工程运行文件有额外修复，先合并其差异，不用备选文件覆盖掉他人修复。构建入口不在本次改动范围。

## 配置

仍使用APK中完整配置衍生的 `request.json`。新增 `captureMode`，允许 `single` / `cycle`，未给则single；`captureRequested`仍是总开关。建议cycle用 `fps=12, resolution=2048`，cameraDistance继续原允许范围与公式，默认100不变。

```json
{
  "captureRequested": true,
  "captureMode": "cycle",
  "fps": 12,
  "resolution": 2048,
  "cameraDistance": 100
}
```

以上仅展示需要修改的字段，**不是可单独推入设备的partial request**；22包、rootBundle/rootAssetPath/rootPathId、expectedDuration等原字段都要保留。后续四款普通_world需要另外核root与组件计数；当前仍限黑鸦，不通过改个名字冒认已支持四款。

## 原时序与粒子

- cycle时以真实 `PlayableDirector.duration` 为周期，时间采样0、1/fps、2/fps…严格小于周期；不额外采循环端点，不追加一帧首图。
- 距整数帧边界1微秒以内仅视作浮点噪声，防止多出一整帧；真实周期原值保留，最后一帧hold用 `duration - last_sample_time`，不强行统一成1/fps。
- 黑鸦10.666666666666秒、12fps为128帧，末样本10.583333333333秒，末hold约0.083333333333秒。
- 原Control轨独占其4个烟雾系统，Viewer不手工重复Simulate。环境粒子仅在序列起点reset一次，冻结本次已取到的randomSeed，后续按相邻采样差值增量Simulate；`withChildren=false / restart=false`，整段不重抽seed。
- 原材质/Shader/Gamma/globals/相机及根TRS沿用v1；Unity原生 `_Time` 继续推进，不冻结timeScale，不新造Shader或动画，不用淡化/倒放伪造无缝。完整Timeline不自动意味着Shader时间也无缝，须目视。

## 输出协议

目录仍为persistentDataPath根的probe/completion和 `runs/<run_id>`；仍只认本次匹配run_id。

|字段/文件|v2含义|
|---|---|
|probe.requested_capture_mode|配置single/cycle；capture_requested仍区分probe-only|
|probe.expected_frames / frames_written|本次采样进度|
|probe.ambient_seeds|每个环境粒子的原auto标记与本轮固定seed|
|runs/.../frames.jsonl|每个成功PNG一行，含index/file/timeline_time/duration_seconds/final_frame、Unity时钟和原renderer world/viewport bounds|
|runs/.../frame_metadata.json|序列汇总；若中断，已写的PNG和JSONL仍可回收|
|completion.mode|probe_only / single_original_camera_frame / full_original_timeline|
|completion.expected_frames / frames_written / fps|单帧或原周期的明确数量|
|completion.timeline_duration_seconds|原Director完整周期|
|completion.captured_duration_seconds|成功帧hold之和；cycle通过时覆盖原周期|
|completion.last_frame_time_seconds / last_frame_duration_seconds|末样本和实际末hold|
|completion.capture_complete|请求帧数全部成功才true；partial/错误为false|
|completion.game_presentation_accepted|始终false，留给主对话目视验收|

中途失败不把零帧或半周期说完成。相机固定，源距离/俯角与方形viewport元数据保留；后处理若裁图必须用全周期完整表现的union，不能挑单帧拟角或逐帧变框。

## 验证边界

[采样算术核验](采样算术核验.json)实际抽取v2 C#纯函数并在PowerShell内编译执行，7项时长/float/double边界通过；128帧数和末hold检查属于该函数，不是整份Unity脚本的编译通过。v1原资源probe gate沿用，v2完整周期尚需主对话单batch构建和真机实际运行。没有启动任何Unity、没有占手机。
