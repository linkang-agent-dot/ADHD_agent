# 收获停留画面补实体钩：单段候选03

用户最新纠正“少钩子”，对应收获画面悬空鱼线末端。原CatchHold f30及返回首帧视频本身没有实体钩，并非鱼饵余额或节点加载问题。

- [原片／候选03同步逐帧对比](CatchHold_原片vs候选03_同步逐帧.mp4)：左右原尺寸720×1280；31帧、24fps、1.291667秒。
- [单独候选03](CatchHold_Hook_Candidate03.mp4)。
- [收获停留末帧原尺寸](CatchHold_f30_带钩_原尺寸.png)、[原片与候选末帧原尺寸并排](encoded-keyframe-f30-native.png)。另附f0/18/20/24。
- [出水过程局部原像素联系图](decoded-hook-native-contact.png)：不作为原尺寸全画面或连续录像替代。

只叠加现役FishingBait.png下方RGBA弯钩，裁取25,183,86,236，按现役prefab映射尺寸11×10像素。钩沿原视频线尾出水；所有人物、腿形、短竿、镜头、水花、帧数保留，未生成人物/背景、未回贴海面矩形。

合成母版逐帧断言新增像素只在钩件与3px接头盒内；f0完全保留，f30仅增加实体钩像素。H264重新编码有正常全帧压缩差异，不能把MP4像素说成原片逐字节一致。候选5.304210Mbps、对比5.519448Mbps，均低于6Mbps；全片解码exit0。

这份是单段候选，**尚未装入Unity、尚未整合四段、未开媒体MR**。为修复用户点出的收获停留帧，末帧允许只增加钩件像素，人物/腿形/竿与姿态不变。请leader先审看钩件样式、大小和线尾位置；通过后同一钩件贯通ReturnIdle f0，再整合EnterReel/ReturnIdle中段浮漂，核全链路衔接。旧ReturnIdle候选02严格保留无钩f0，是阶段参考，不能当成最终连续版本。

源码/逐帧母版：D:/X3Media/FishingHookFloat_20261117/make_harvest_candidate03.py、harvest-candidate03。资源及源片SHA、逐帧bbox、媒体参数见verification.json。生成/编码为本地复用附件合成，没有新AI生成任务。本轮未改主仓任何媒体、meta、DK。
