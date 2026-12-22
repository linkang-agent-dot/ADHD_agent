# LA 原客户端公开展示来源

目的：为1002黑鸦堡垒、1005诡奇小屋、1013幻想之城、1017惊魂号补原客户端公开动态参考，与本机实拍、离线原包播放器分开。

**2026-11-18 本轮限时结果：0条已核动态命中，1条较相关原上传者候选。** 未找到不等于全网没有；候选没有计入“UI＋模型＋特效已对齐”。未下载视频或原帧。

## 最值得继续核的一条

[New Event, Exclusive Rewards & Treasure Hunt Last Asylum Plague](https://www.youtube.com/watch?v=-3LTr2sIDF0)，上传者 **Chuppergaming RTS**，搜索元数据发布日期 **2026-08-10**。

- 标题及描述指向Last Asylum: Plague的Pirate's Mythic Treasure活动，原作者章节标注 **4:32 Pirate Market**。这是待核入口，不是已核皮肤展示的起止时间。
- 1017原配置的解锁物品是`item_pirate_permanent`，公开[同ID物品页](https://lastasylum.gg/en/items/item_pirate_permanent)称其为 **Phantom (Permanent)**；该链接可支持英文检索名。物品页属于粉丝站，不证明视频里有它。
- **未核**：章节中是否点开Phantom、是否有真实客户端动态模型和原粒子、原UI名与黑帆幽灵船模型是否同屏；没有精确可验的展示时间段。视频包名com.phs.global、客户端和资源版本都未从画面核实。
- YouTube网页直接抓取被限流；`youtube-analyzer`使用原技能默认模型请求返回429/free-tier limit0，未取得视觉分析。失败记录在`D:\gamelab_cache\la_public_sources_20261118\pirate_candidate_video_analysis.json`。没有把评论、视频标题或AI猜测写成已看清画面。

## 四款检索名与边界

| 原id / 中文名 | 公开英文线索 | 身份交叉依据 | 本轮动态结果 |
|---|---|---|---|
| 1002 黑鸦堡垒 | Black Raven Fortress | 原物品stem `item_cityskin_milkyway`与[30日同stem页](https://lastasylum.gg/en/items/item_cityskin_milkyway_30d)名称/怪物伤害加成相符；未核永久版原UI截图 | 未核命中 |
| 1005 诡奇小屋 | Mystic Cabin（候选别名，不能唯一绑定） | 公开站有多个同名Mystic Cabin；已打开[条目](https://lastasylum.gg/en/items/rns_item_cityskin_shuishanghuati_permanent)的ID与本目标`RNS_item_cityskin_tianqiongyoujing_permanent`不同，不能仅因小屋外形/属性相近强绑 | 未核命中 |
| 1013 幻想之城 | Fantasy City | 原物品stem `item_cityskin_huanxiangzhicheng`与[30日同stem页](https://lastasylum.gg/en/items/item_cityskin_huanxiangzhicheng_30d)名称/加成相符；未核永久版原UI截图 | 未核命中 |
| 1017 惊魂号 | Phantom (Permanent) | 原解锁物品与公开物品页`item_pirate_permanent`精确同ID；不是把“海盗”活动名直接当皮肤名 | 仅上述视频候选，未看清 |

## 已排除的相邻内容

- 万圣节视频`buBh6Zjg8P0`作者章节6:06写Demon Knight，属于另一款皮肤；不当作诡奇小屋或惊魂号证据。
- 月亮活动视频`eknNACTGFaA`讲Lunar Palace/Lunar Shadow等，不是本四款。
- 搜索出现的粉丝Wiki/商店文字、Reddit购买讨论，只能补名字/获取线索，不构成动态展示；广告聚合页面、静态图标和其他同名游戏均未采纳。
- 现有LastAsylum本案KB有原代码/配置、离线原包资源和待补实机说明；共享公开外显参考JSON中本轮筛到LA条目0条。此结论只覆盖所查文件，不代表整个KB或全网绝无原片。

下一步若继续核，只看上述原作者视频4:32附近及其实际预览操作，需看到原UI名、模型、粒子并记录准确时间段后才能升级为命中。当前本机实拍仍是独立主线，本记录不替代它。

## 追加：单次本地小段抽帧尝试

按主对话要求复用P&S原片的现成yt-dlp/ffmpeg路线，**仅同一个原上传者URL**，不使用登录/cookies、不买额度、不重试分析API。请求原片 **04:20–05:10（260–310秒）**，只选声明完整流filesize<40MB的无音轨源，输出限制50MB、各类重试0。yt-dlp实际选到format398并进入该时间段下载。

FFmpeg源连接超过70秒未生成媒体文件，已核其命令行输出路径属于本任务后结束这一进程；返回码4294967295是进程结束结果，**不是HTTP429**。未重试、未换源、未下载整片。没有原片段或可用原帧，因此没有调用view_image，也不能给目标模型/蓝色FX的已核时间段，候选状态保持不变。

本地结果与日志：`D:\gamelab_cache\la_public_sources_20261118\pirate_0420_0510\result.json`、`yt_dlp.log`；本次新增媒体文件0字节（仅小日志与JSON）。这只能证明本次未取得可见画面，不推出该视频不含目标皮肤。完整记录见[本地单次抽帧尝试.json](本地单次抽帧尝试.json)。

范围与证据索引见[来源盘点.json](来源盘点.json)。仅小记录，无Editor/手机调用，无大媒体下载，未修改图库。
