# Last Asylum：本轮未完成剧情推进

**本轮仍在资源更新，游戏内点击0次；“继续首段剧情”的目标尚未完成。** 不把布局核查或脚本passed当作推进成功。

复用1.0.108四split原输入，0 hashed/0上传，fingerprint与此前健康机长窗口一致。任务`20261117-161408-510b17`，SM-G9910，开始00:14:08、结束00:25:15，平台passed/exit0、运行665.899秒。该状态仅表示安装/观察脚本正常结束。

已目视[600秒原图](fetched/out/after_cancel_600s.png)：App1.0.108.108 / 资源1.0.789，仍在240/628、52.51/119.03MB。中途原图分别为[2.42MB](live_01.png)、[23.55MB](live_02.png)、[46.86MB](live_03.png)。没有出现预期医生对话，未执行源布局候选触点、未操作Fix Game、未输入/选择账号。与[此前600秒进入剧情的正向案例](../20261117_LastAsylum_长窗口更新/README.md)分开，不能推定每次十分钟必能进。

输入verify真，自动卸载`com.phs.global`、设备ready无job，见[任务](job.json)、[verify](verify.json)、[清理](cleanup.txt)、[释放](device-after.json)、[观察](observation.json)。D盘在准备期曾降至约1MB，因此该次少量原图/源UI提取留C知识库，不删除D原件。

## 已取得的源码与布局

[目标字段核对](dialog-binding.json)与[原件出处](prefab-origin.json)：从本次APK资源split直接取出的MD_GuideBigDialogue为19,381字节；gamelab导出同名UI为19,171字节，**不是同一字节文件**，不声称当前设备热更身份已绑定。两份目标字段逐项一致：ObjectContainer把`m_BgClick`注入指定GO，LuaWindows指向`UIs.Guide.GuideBigDialogue`，背景UISprite与BoxCollider均4000×4000。Lua注册`m_BgClick → OnClickBg → NextDialog`，有500ms保护。原包level0的UI Root、正交全视口Camera也已取得；18个自定义组件字段类型被裁剪，不把它们当空字段，也未认证运行时缩放。

这份源布局只为后续真实对话页准备；**没有用它在更新页试点**。NGUI通用缩放说明见[官方UIRoot文档](https://tasharen.com/ngui/docs/class_u_i_root.html)，不代替本项目运行值。

下一步先完成Dark War的原包启动，再为Last Asylum给一次更长的单次观察窗口，避免十分钟观察后卸载导致反复重下资源。只有实际首段医生对话吻合并重新核租约/前台后才正常继续；节日仍受静态基地6级门槛限制。
