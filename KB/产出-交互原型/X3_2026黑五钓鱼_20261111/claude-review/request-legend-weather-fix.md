请用真正Claude独立只读审查；不控制电脑、不改文件、不生图，不读37MB index.html。
目标：用户拒绝传奇全屏白斜线和整景发灰，要求修；同时保留已批准after.png普通/传奇/首获NEW结算，背景暂停、主卡缩向鱼篓。保留X3摆钩、V7d第26帧实际鱼飞篓。不是整体网页实机对齐验收。
根目录 C:\ADHD_agent\KB\产出-交互原型\X3_2026黑五钓鱼_20261111。
请读 reports/legend-weather-fix/before-ab-contact.jpg（修前同帧临时关weather，诊断用，不是修后）、before-after-flight.jpg、weather-flow-contact.jpg（从最终连续MP4抽的三竿起飞/落篓+1/结算/关闭，不是静态拼片录屏）、delivery-summary.json、inspection.json、boundary-results.json，按需results.json关键部分。375px可看mobile-ten.png与mobile-legend-result.png（若尚在生成则跳过最后这张，不报资源缺失）。批准布局参考reports/reward-static-v1/after.png。以前真实Claude review-reward-runtime-v1.md不能代替这次天气验收。
源码 revision-v2/native.js 的bite/catchFish/clearFishingWeather/resetScene、native.css中的weather/seaAccent/catchLayer/sceneProps，reward.js生命周期。报告目录before-native.js.txt和before-native.css.txt为修前源，用于看改动范围。
确定根因：weather原z4盖UI鱼z1、篮子/+1z2。其全屏蓝色渐变、108度白雨线、0.14s锥形白速度线从咬钩一直盖到奖励出现；视频自身active opacity1。已用同帧关闭weather证实覆层问题。
修法：weather全屏容器背景transparent且z0（同为z0的视频DOM在它前面；鱼z1篮子z2）；仅内部右海面62%/35%位置、35%宽22%高低强度径向seaAccent，2.4s慢脉动；删旧rain/speedRay样式和注入；catchFish同步清空天气再播拉线，reset也清空。保留品质预警/拉力/镜头，不把此反馈扩大成禁一切天气。原c6视频、起飞源点、曲线、篮口、已批准结算均未改。
新连续录屏38.48秒720x1280/25fps，普通首获NEW、普通复获、传奇NEW；81流程断言+41边界断言通过，源V7d blob仍等于原片，0JS/video错误。起飞/落篓/结算：9.218/9.884/10.412；22.068/22.734/23.188；33.601/34.268/34.741秒。录制只裁启动准备段，三竿中间不剪，干净版无文字说明/GM/同步点。你无法播放MP4请如实只审帧和源码，根代理已全片解码exit0并抽帧自看。
检查：是否仍存在天气盖鱼/+1或人物发灰、清除时机/层序正确；普通/传奇/个人NEW是否保留批准层级；结算暂停/关闭恢复/单十连目标奖有无是否回归。给P0/P1和剩余P2，别把已接受源竿梢出顶或整个网页其它17项实机差异混作本次天气修复失败。整体网页还未实机对齐，当前没有重测Chrome Performance，不能说整页60fps或已等同竞品。
