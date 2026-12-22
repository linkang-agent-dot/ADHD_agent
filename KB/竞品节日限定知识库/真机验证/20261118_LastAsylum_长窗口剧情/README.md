# Last Asylum：30分钟仍未进入剧情

目标是等到真实首段医生对话，再按已核源背景继续一次；**本轮未进入剧情，游戏内点按0次，目标未完成**。

任务`20261117-163925-e09caf`，健康SM-G9910，最长1800秒观察，超时上限35分钟；一旦取得需要的结果即提前结束并核清理。原四split只做硬链复用，新守卫脚本上传6.6KiB，fingerprint`2da87f24f9acac9046d4ba2192092045012a7dc8f05e6065ff8295a710d53b57`。同一时刻只借这一台手机；源绑定和原APK/导出差异见[前轮准备](../20261118_LastAsylum_首段剧情推进/README.md)。

已目视[首帧](live_01.png)：App1.0.108.108、资源1.0.789，136/628、46.65/119.03MB。随后[资源下载超时](live_02.png)停215/628、50.46MB，显示具体`ui_commonprefab_common_backgroundtemplate_s_modelwinbg3_prefab_...assetbundles`请求超时。

针对画面中同一公开静态URL，从本机做只读HEAD得到HTTP200、Content-Length13305，约2.34秒，原响应见[头信息](cdn_head.txt)。这只证明本机此时可达，不证明手机路径或全局网络已修复。

前两次拟作Enter验证时，[弹窗已自行消失](before_enter.png)，下载继续287/628、52.94MB，后又到453/628、94.02MB，所以当时未发键。约01:09的[603/628、117.28MB原图](live_06.png)又有同一超时框；确认自己的运行租约后，发送正常系统Enter **1次**，CLI退出0、无takeover，见[请求留痕](enter_action.json)。后续实时截图时任务已结束，守卫拒绝操作已释放手机，未再重试；**Enter效果未证，不能称点击Confirm或重试成功**。既有弹窗自动消失现象也不归因于人工操作。

已目视[最终1800秒原图](fetched/out/after_cancel_1800s.png)：626/628、118.83/119.03MB，仍为更新页，未到医生剧情。该帧与Enter的精确先后未额外核定，不充作其效果证据。平台实际passed/exit0、运行1871.228秒（含安装/准备）；输入verify真、自动卸载`com.phs.global`、设备ready无job。见[任务](job.json)、[校验](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)、[观察](observation.json)。passed只表示观察脚本结束。

下一步先上Top Force，不重复同一短窗口。Last Asylum若继续，需要避免每次卸载后重下资源：按AWM已支持的保留应用续测方式，记录本次安装归属/版号/安装时间、每轮仍释放手机，研究结束只清理验证属于本次的应用，不碰其它包。此前[首次600秒已进剧情](../20261117_LastAsylum_长窗口更新/README.md)仍保留，不能把本轮失败反推全部不可用。
