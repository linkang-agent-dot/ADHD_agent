# Last Z 15款常规战车：离线原行进 GIF 交接

> 最新22:09追加：50003/50004/50006/50007/50008/50010/50011/50012/50014/50015/50016共11款改用[封面轻量_2210](封面轻量_2210/README.md)，原长GIF转详情；其余4封面保持。11款均384²/20fps/128色、完整一个原主体周期2.4～4秒、最大2.559MiB、总18.576MiB，自验通过待leader。接库以[本次manifest](封面轻量_2210/manifest.json)与[最新封面/原详情映射](封面轻量_2210/网页接库映射_2210.json)为准，覆盖下文18:43“原15封面不换”对这11款的旧口径。原15长版冻结SHA均保留不变，网页仍只夜班01a1ef08写。只重编码，不恢复原Trail/PS/LastZ真机；50016仍“原粒子41待补，非原资源缺”。本窗口19:56已另获DW/P&S夜班授权，旧文“DW转新窗口”仅作历史。

> 历史18:43：leader已验11款地痕近似源，统一标“地痕版·基准直线近似（speed0.9，非真机路径）”，轻量版仍只用于详情；本次没有替换这些地痕详情。

接手人最需要知道：哪些 GIF 可用于展示原本体行进、哪些仍缺效果，以及如何按原表 ID 接库。

当前交付：15款/1,248帧，512×512，源30fps，周期1.2～4秒；每款都有GIF、JSON、首帧、中帧及全周期接触表。leader linkang-25于11月19日17:57已验主体完整、原run可辨、背景干净，通过接库；缺口标签照下文保留，全部记默认获取。授权与逐款SHA见[验收回执](leader验收_1757.json)。

收口状态：[S4三款](S4恐龙3款/README.md)已验非默认B、在售未证；[11款详情轻量版](地痕详情_轻量_1843/README.md)已完成18:43压缩要求，总12.157MiB，最长6秒、最大1.710MiB，384×384/20fps。原15款GIF作封面，详情映射见网页接库映射_1843.json。原118MiB地痕长版仅归档，不进网页；50016原粒子41待补，非原资源缺。压缩是本次唯一追加动作，不恢复原宿主补渲、真机或DW接管。

3款征服者（50001/50005/50009）：已知初始可见组件齐全。11款：本体原run通过，另有已验基准直线近似用于详情；原Trail宿主表现未等价。50016毁灭者-ex Up2：另缺41个原初始激活、Emission及Renderer开启的粒子节点，仅作本体候选。全部原type_gain=1，应列默认获取；不是15款节日/付费皮肤。同名升级款依model与ID分别绑定，不能因名称相同共用GIF。

入口：[总清单](交付清单.json) · [首批10款](首批10款_交接.json) · [验收结果](验收结果.json) · [冻结SHA](交付冻结.json)。首中帧表在美术资产/审查接触表/20261119/LastZ_15款_首中帧_20261119.png。

| ID | 原名 / 精确world根 | 周期 | 帧数 | 资格与缺口 |
|---|---|---:|---:|---|
| 50001 | 征服者 / `WorldTroop_001` | 1.2秒 | 36 | 原本体动作与已知初始可见组件通过；原客户端Shader/镜头等价未证 |
| 50002 | 猎豹装甲车 / `WorldTroop_002` | 1.2秒 | 36 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50003 | 大力神 / `WorldTroop_003` | 3.6秒 | 108 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50004 | 毁灭者 / `WorldTroop_004` | 3.2秒 | 96 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50005 | 征服者 / `WorldTroop_001Up1` | 1.2秒 | 36 | 原本体动作与已知初始可见组件通过；原客户端Shader/镜头等价未证 |
| 50006 | 猎豹装甲车 / `WorldTroop_002Up1` | 2.4秒 | 72 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50007 | 大力神 / `WorldTroop_003Up1` | 3.6秒 | 108 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50008 | 毁灭者 / `WorldTroop_004Up1` | 3.0秒 | 90 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50009 | 征服者 / `WorldTroop_001Up2` | 1.2秒 | 36 | 原本体动作与已知初始可见组件通过；原客户端Shader/镜头等价未证 |
| 50010 | 猎豹装甲车 / `WorldTroop_002Up2` | 2.4秒 | 72 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50011 | 大力神 / `WorldTroop_003Up2` | 3.6秒 | 108 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50012 | 毁灭者 / `WorldTroop_004Up2` | 3.0秒 | 90 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50014 | 毁灭者-ex / `WorldTroop_005_new` | 4.0秒 | 120 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50015 | 毁灭者-ex / `WorldTroop_005_newUp1` | 4.0秒 | 120 | 主体原run通过；轮胎地面尾迹待补，完整表现未过 |
| 50016 | 毁灭者-ex / `WorldTroop_005_newUp2` | 4.0秒 | 120 | 主体原run可审；原粒子与地面尾迹待补，完整表现未过 |

## 决策与复用

固定链：decoration.csv原ID/model_world → APK内main_prefabs_march原GameObject → 原SimpleAnimation.m_States.run → 原AnimationClip/Avatar → 原Mesh顶点/UV/索引/骨索引与权重/bindpose → 原Texture2D与材质参数 → 原祖先TRS逐帧离线蒙皮 → 全周期固定斜俯视镜头 → GIF。直接从原包取网格，避开成品GLB丢蒙皮/丢履带与统一猜旋转的问题。

原包未改、没有下载新APK/模型、没有AI补帧。原run按30fps取样，GIF用累计百分秒舍入成30/40ms；每个解码后的10ms时间片与源量化帧逐项一致。原材质OffsetX/OffsetY/SheetAnimation开关保留；未编造履带UV速度，原骨骼/车轮动作来自原run，宿主运行时额外UV设置仍未证。

全部初始可见网格保留；原PlaneShadowOnly投影pass、原shadow/low_shadow及地图UI标记单列场景辅助项，不当作主体。源码链每根使用真实原祖先TRS与Avatar路径hash，不用全局+90°补丁或skins[0]。原静态/蒙皮两类Mesh及多mesh原位置分别处理。

材质修复：004车系原SrcBlend=5、DstBlend=10（SrcAlpha/OneMinusSrcAlpha），初版漏Alpha产生黑底；r2接源Alpha但DITHERED有颗粒，最终r3用BLENDED。交付只引用r3；修前帧留在D盘作历史，不能接库。透明图必须先合成纯色再看，直接RGB显示会露出透明像素残色。当前为原albedo离线还原，不宣称原Unity Shader、场景光照和原客户端相机等价。

验收已重新读取15份GIF/逐款源证据SHA；检查1,248原帧Alpha边界无裁切、全部解码帧四角纯底、动态帧变化与总周期；全部15份全周期接触表均已亲眼查看。原冻结JSON保存送审时状态；17:57通过接库的授权另见leader验收_1757.json，不把效果缺口改成通过。

## 接管

本节用于查证、接库和复用已走通的方法，不授权恢复已停止的Last Z地痕/粒子/真机线。本窗口不接DW、不等待DW交接、不启动新生产。收口三项：12款逐款JSON已写指定缺口；[其他游戏非默认行军清单](../候选盘点_01a1f316_20261119/README.md)已报leader；方法与踩坑在本节。

资格先读三个回执：leader验收_1757.json（15常规主体接库、默认获取）、S4恐龙3款/leader验收_1803.json（3款非默认B、在售未证）、leader止步_1818.json（12款Trail/50016 PS/真机全部止步）。不能把“主体通过”“原资源存在”“基准参考片检查通过”合并成完整游戏表现通过。

原源与中间结果：`D:\gamelab_cache\skin_catalog_8games_20261117\lastz\march_motion\native_20261119`。原APK出处、zip member、bundle依赖及逐文件SHA见inventory.json / cab_to_member.json / source_files.json。源目录只从本地APK挑出所需bundle；无整包解压。

脚本同在KB/竞品节日限定知识库/scripts：lz_march_native_20261119.py（inventory/index/prepare）；lz_march_blender_20261119.py（Blender batch；参数为精确model）；lz_march_delivery_20261119.py（编码）；lz_march_review_20261119.py（人工逐款看过后才运行）；lz_march_archive_20261119.py（冻结）。审查脚本会写人工结论，不能用机器跑通代替目视。

换款只换原表ID、model_world、原run/Avatar/Mesh/Material/Texture引用；骨架求值、源TRS、全帧取景、原帧时间轴和审查方法复用。新原包先核版本/引用，不复用旧CAB映射。

| 环节 | 已验证做法 | 踩坑与接管注意 |
|---|---|---|
| 原件与索引 | 原decoration ID→model_world→main_prefabs_march原根；cab_to_member按UnityFS原CAB定位，只取所需依赖 | 成品GLB会丢蒙皮/履带；同名升级款不能共用GIF；禁止猜CAB、全包反复解压 |
| 原动作 | 精确SimpleAnimation.m_States.run→原AnimationClip/Avatar；用m_TOS路径hash、rest、bindpose和原权重逐帧求值 | 不拿idle顶run，不以统一+90°或skins[0]修方向，不编造轮速；静态Mesh与蒙皮Mesh均保留原祖先TRS |
| 坐标与取景 | Unity到Blender统一(x,z,y)，反射对应反转面序；全部原帧投影并集固定镜头留边，512方图 | 不逐帧追框或靠裁切掩盖缺件；原游戏相机与光照未等价，明确离线原主体范围 |
| 透明材质 | 004车系按原SrcAlpha/OneMinusSrcAlpha接纹理Alpha×原颜色Alpha，BLENDED为当前r3 | 初版漏Alpha出现黑底；r2 DITHERED有颗粒。透明PNG直接看RGB会露残色，必须先合纯底审 |
| 时间与编码 | 源30fps，GIF按累计百分秒舍入为30/40ms；全周期共同调色板，解码10ms切片与量化源帧一致 | 不能统一四舍五入每帧33ms造成周期漂移；不补帧或加循环过渡 |
| S4分批 | prepare --s4使用独立s4_models、prepared_manifest_s4、source_files_s4；输出S4恐龙3款子目录 | 原type_gain10记非默认B3款；常规type_gain1是默认，不计非默认皮肤；当前是否在售未证 |
| 缺口止步 | 原Trail源码time=3.2/(MarchInfo.speed/0.9)，切Trail1/2；50016有41PS、4模式、13材质、18贴图绑定 | 原组件/贴图齐不代表已执行宿主。0.9直线按18:43仅以明确近似口径通过，不能冒充实际路径/Unity逐帧插点；原宿主研究与真机仍止步 |
| 接库 | 逐款ID/key、GIF、JSON、首中帧、全周期表一起交；原15GIF按冻结SHA保留 | 旧delivery/archive与lz_s4_delivery会写回旧状态，禁止直接重跑覆盖最新验收/止步字段；复用代码先隔离输出目录 |

产物分层：本目录15款原run GIF为已接库主体；S4子目录3款为已验非默认B；地痕补渲_基准直线为已验近似源的长版归档，非原宿主等价；地痕详情_轻量_1843为当前网页详情交付，封面不换；D盘004的frames_alpha_r3是当前帧，alpha_r2与旧frames仅修前证据，保留、不删除。50016_bindings.json仅源绑定准备，不是粒子成品。旧冻结JSON保存送审时快照，后到决定另看回执和逐款JSON，不篡改历史冻结记录。

历史复用工具：lz_effects_source_20261119.py / lz_particles_source_20261119.py / lz_effects_shader_20261119.py / lz_host_code_20261119.py / lz_particles_bindings_20261119.py分别保存Trail、PS、原GLES、Lua与网格/父链。lz_effects_stop_20261119.py将止步决定同步12原逐款JSON及11历史参考JSON；其他游戏清单由nondefault_march_scope_20261119.py只读生成，分开包内配置、默认样例和未绑ID公开参考。执行粒子取源、Trail候选、真机重试均已停止，以上脚本留作证据，不构成续跑清单。

资源约束：历史本地渲染一次最多1个自有Blender，启动前RAM空闲≥3GiB、D盘≥5GiB；不另开共享Unity，不操作桌面。唯一Last Z真机重试job20261119-100740-393aa6停Loading，已自动卸包，后续只读pm path为空且设备登记已归还。不要把任务exit0/awm verify匹配当成游戏加载成功。

## 未决与主窗口下一步

夜班是网页唯一写入方；本窗口未改网页、overlay、索引、Dark War或共享Unity。经授权做过唯一一次AWM原客户端重试，仍停Loading；新增安装已卸载、设备已归还。由leader通知夜班按逐款key接库，保留默认获取与效果范围标签。12款原宿主缺口仍逐款记“离线无法等价”“真机加载失败”；其中11款近似版按18:43限定通过且已压缩供详情，50016原粒子41待补、非原资源缺；不把15款本体GIF计为15款完整表现完成。DW已转新窗口，本窗口无待接生产任务。

S4恐龙40005/40006/40007另交3款/84帧，leader 18:03已通过，见S4恐龙3款/leader验收_1803.json；type_gain10，非默认 B，在售未证，不计入此15款默认车批。

目录状态：本目录15份GIF为本体原run的当前交付；D盘frames_alpha_r3为004车系最终原帧，frames_alpha_r2与004的旧frames为废弃修前证据（保留，不删除）；其余frames仍为当前源帧。Blender已退出，未建立后台自动续跑。

## 18:43详情轻量接库

[当前交付](地痕详情_轻量_1843/README.md) · [本轮验收](leader验收_1843.json) · [封面/详情逐款映射](网页接库映射_1843.json)。11款共12.157MiB，单款0.561～1.710MiB，3.2～6秒；每款384方图/20fps/128色。原15封面与原长版字节保留，当前窗口不改网页。

复用脚本lz_trail_compact_20261119.py只读已验body/trail passes：完整画布缩至384，30fps最近帧采样到20fps，GIF128色/优化差分/50ms，取整段主体周期≥3.2秒且≤6秒。完整双痕空间渐隐保留；不凑LCM，重播处UV允许相位跳变，非新模拟出生消亡。每个解码帧与量化后截段逐项相符；尺寸/时长与11款首中帧已复核。lz_trail_accept_1843_20261119.py同步本轮限定验收与详情路径，不改原封面gif字段。勿重跑旧stop/archive脚本覆盖18:43新决定。
