# v2采样子任务接管

结论：备选v2源码+统一diff已交，供v1原资源首帧通过后审阅替换。未改v1、未写D工程、未起Unity、未占设备；v2未编译/未运行。

实际改动：仅 `scripts/android_original_preview/v2/` 与本KB v2目录。single/cycle默认single，cycle按原Director.duration完整采；128帧覆盖黑鸦10.666666666666秒，末帧真实hold单独记录。缓存一组RT/Texture复用，元数据每帧落JSONL，终态只在全部帧成功后标capture_complete。

验证：从实际v2源码抽取纯C#计数方法，7个边界夹具PASS，包括浮点误差不多帧、真实分数末hold和不足一帧周期。它不代表Unity编译、Shader或真机采帧已过。源SHA/diff状态见源码与补丁状态.json。

机制：原Control管理PS不双推；环境PS仅首帧reset、整段固定当前seed，后续增量Simulate(false,false,false)。原Shader/globals/Gamma和相机TRS不变，不改动画、不做伪循环，game_presentation_accepted恒false。

未决：v1原镜头首帧目视、v2构建和全周期设备运行、素材全周期union裁框/最终网页验收；四款通用化不在本次实现内。

主对话下一步：待v1首帧通过后审diff；保留D运行文件已有修复，再由主对话控制单batch构建。设备组已同步新completion与frames.jsonl协议，完整request中显式captureMode=cycle，不把probe/single当完整动态。
