---
name: X3 AI 生成 Q版3D英雄（带骨骼+动作）流程
description: 用 GRFal 做家园 3D 小人：Tripo P2 + rig_model 套 Mixamo 动作库；审核/朝向/面数/绑骨坑；Unity Humanoid 兼容判断
type: reference
---
入口=`KB\产出-交互原型\X3_AI三维人物试做_20261021\_说明.md`（10-21 克里斯塔尔黑天鹅试做，结论=能用，未进 Unity 实机）。

**推荐流程**：gpt 出 A-pose 正面白底遮胸图 → `generate_3d model=tripo_p2 quad=true face_limit=8000 rig=true`（~3.5min，16.6k 三角/2k 贴图/Mixamo 23 骨无手指）→ 每个动作 `rig_model model=tripo animation=mixamo:<id>`（~1-3min，可并发）。动作 id：idle `happy_idle_c9ccf37e` / walk `female_walk_c9c68b91` / sit `sitting_idle_c9cb95c1` / 挥手 `standing_greeting_c9c7996a`（☠`waving_c9c5ed32` 只有 0.5 秒像拍手）。清单 `call_grfal.py --list-animations`（2169 个）。
**为什么**：同输入重跑一致；Mixamo 标准骨 → Unity Humanoid；现役 Role_M_* 也是 Humanoid（meta animationType:3），AnimRoleNew\Fbx1 的 idle/walk/sitdown_loop.anim 是肌肉动画 ⇒ 理论上可直接复用（待实机验）。
**否决**：generate_motion（SMPL 骨，需重定向 `ai3d_retarget_smpl.py`，躯干前倾）；Tripo 预设动画（tripo 私有骨）；混元/Rodin/Hi3D/Meshy（面数不受 face_limit 控制 40k~200万，且非 Tripo 网格绑不上骨）。

☠坑：①Tripo 会因低胸拒审（subject=prompt），混元收原图 ⇒ 性感皮肤是最大风险 ②rig_model 传本地 FBX 被当 .bin 拒；Rodin 减面 glb 被拒 rig_type=biped ③Tripo glb 含 2m 的 Icosphere，按包围盒缩放先排除 ④Tripo 模型朝 +X（渲染 face=-90），其余朝 -Y ⑤Mixamo 动作带根位移，渲染要抵消 ⑥poll_grfal.py 已补 glb/fbx 后缀 + 后端 error 判失败（10-21 改）。
工具：`KB\方法论\tools\ai3d_*.py`（run_model/blender_render/mkgif/retarget_smpl/decimate/probe），Blender `D:\Tools\Blender`。

**🔴10-21 第二轮修正（以此为准）**：rig_model 套 mixamo 动作=服务器把 T-pose 写的局部旋转原样拷到 A-pose/自然下垂骨骼上 ⇒ 手臂多拧 60~80°，用户看到「断手/不像人」。第一轮「动作都自然」的结论作废。
定稿流程：干净首帧（纯白/平光/双臂自然下垂留缝/肩羽一小圈）→ tripo_p2 rig=true → **本机 `ai3d_retarget_mixamo.py` 从标准动作库重定向**（标准库=`19_手臂专项\d_blender_修静止姿势\kr_p2_*_fixed.glb`，由 `ai3d_fix_apose.py` 修出）⇒ 每款只调 GRFal 2 次。
否决：只换自然下垂首帧（照样断手）；在自然下垂模型上直接跑 fix_apose（手臂外张+带起裙摆）；Tripo preset（手臂正常但只有走跑待机）。
暴露尺度规范：默认原皮肤尺度，被拦才逐级降（0 原尺度/1 胸口蕾丝到锁骨/2 领口上提），每款记录档位；黑天鹅=第 1 档（原尺度被拦 3 次）。

**🔴🔴10-21 第三轮 v3 定稿（以此为准，覆盖上面两轮）**：首帧改 **T 字**（双臂平举、掌心朝下、手腕与前臂一直线、手离身体）→ tripo_p2 rig → `ai3d_clean_skirt_weights.py`（按离前臂-手骨段距离分手/裙）→ `ai3d_retarget_mixamo.py --hand_follow=0.3`（挥手 0.4）从 `21_v3\动作库v3\lib_*.glb` 套。动作库=T 字源模型上套 mixamo 片 + `ai3d_damp_motion.py` 减晃。
为什么：①自然下垂首帧建的模型手腕静止就外撇~15°+右手贴裙被绑髋/腿权重 ⇒ 用户看到「手歪/拎裙子」，清权重也救不回 ⇒ 弃用；②GRFal 烘焙 mixamo 到 A 字骨的原片本身左右不对称~13°，fix_apose 按侧算也压不掉 ⇒ 换 T 字源；③手骨用旋转差(delta)重定向会把静止撇角叠成 70~105° ⇒ 改方向对齐+向前臂拉直。
v3 选片（验收线 发髻扫≤5%身高）：待机 standing_idle_c9c831cf / 走 walking_c9c61439(+稳头+0.8x) / 坐 sitting_idle_c9ccab1b(一手搭扶手) / 挥手 waving_c9c6cc85。否决：Happy Idle(摇头娃娃)、Female Walk(走秀)、Breathing Idle(扫13.7%)、Standing Greeting(托下巴)、waving_c9c8ee63(双手乱甩)、waving_c9c5ed32(0.5s)。
评审 GIF 必 `--step 1` + 24fps；走路 `--advance auto --floor 1`（步速~0.96 m/s@1.54m）。数值复测=验收 `_验收_20261021\scripts\analyze_motion.py`+`metrics.py`+`ai3d_motion_check.py`。
☠ poll_grfal.py「后端报错即失败」要排除 `Poll failed: The read operation timed out` 这类瞬时错（10-21 误杀 11 个任务，已修）。

- 10-21 调参台(边播边调,所见即所得)=`KB\方法论\tools\ai3d_pose_lab.py --root <glb目录>` → http://localhost:8765/ ；滑块=各部位摆幅%(以动作平均姿势为中心缩放)+左右上臂外展/前伸/内外旋/肘/腕(角色坐标系)；「导出GLB」直接烘进动作存 `<root>\调参台导出\`(带参数json)，再走Blender转FBX。☠调参要先在这里定，不要出完再验收。

**10-21 v3b 走路贴裙=手臂外展偏移（不是残留权重）**：用户报「走路黏住裙子」→ `ai3d_skirt_clearance.py <动作.glb>` 量：裙摆上手臂权重=0（清权重已干净），走路手离蓬裙外沿只 3.8 cm（没插入，黑手套贴黑羽毛裙看着就是粘）；待机/挥手的空手反而真插进裙 2.7/3.9 cm。修法=`ai3d_damp_motion.py --abduct Left=13,Right=16`（+=往外，走路；待机 8/6，挥手只放下那只 9）再重定向 ⇒ 走路间隙 9.2 cm、待机/挥手插入→0，晃动/手腕数值不变。外展版动作库=`21_v3\走路贴裙\lib_*_v3b.glb`。☠每款皮肤套完动作都跑一次 clearance：<5 cm 或有插入才外展，裙越蓬角度越大；窄裙/长裤别外展（螃蟹手）。☠Blender 渲染 `--out` 给相对中文路径会落到 `C:\<名>`，一律传绝对 Windows 路径。

- 10-22 调参台加「默认姿态」预设（走路/待机/坐下/挥手，存 `<root>\调参台导出\_presets.json`，页面上可存新预设）+「参考动作」分屏对照。参考走路取自 X3 现役资源：`client\Assets\Res\Unit\Role\Animations\AnimRoleMan\walk.FBX` 套 `OutsourcingRes\Role_M_40`（女NPC）；女法师资源包 `Char@Walk Forward In Place.FBX`。绑定=Blender 导入 skin.fbx + 动作 fbx → action 挂到 Bip001 → 导 glb。☠`Animation\Npc_Anim\walk.fbx` 套女NPC会蹲跪变形，别用。☠three.js AnimationMixer 暂停时不回写骨骼→叠加偏移会累积，调参台已改成自己按时间采样。

- 10-22 补「被摸反应 / 睡觉」=`21_v3\动作_被摸与睡觉\`（联系表 `候选联系表.jpg`，已进调参台预设）。mixamo id：被摸 happy_hand_gesture_c9c91ba2(2.4s，推荐) / thankful_c9c9959c(2.4s) / bashful_c9c97d21(8.8s，背手插裙25cm)；睡 laying_sleeping_c9ce6e3b(侧躺1.4s循环) / sleeping_idle_c9ccd46a(仰躺5.5s)；☠sleeping_idle_c9ccd3a9 是14s含翻身起身，弃。库里没有坐着打盹 ⇒ 用 `scripts\坐姿叠加打盹_doze.py` 在坐姿上叠胸颈头前倾+慢点头。☠`call_grfal --check-task` 完成时返回 `{"result":[url...],"success":true}` 没有 status 字段，轮询按 status 判会永远等。☠躺姿用调参台/`ai3d_blender_render` 取景都按站姿，躺着看不全，用 `scripts\按包围盒取景渲染_躺姿用.py`；`ai3d_skirt_clearance` 按站立假设算，躺姿的数不可信。

- 10-22 被摸反应第二批（用户嫌 A-开心「很怪」）：Mixamo 库里贴身小反应很少——happy_c9c98a38 / laughing_c9c6ec22 都是 8~10 s 带转身大动作，弃；clapping_c9c60ef2 双手一直在胸前、不回待机；head_nod_yes_c9c90d7b 可用但右手插裙 6.8 cm，要外展 11°。更好用的是程序法 `21_v3\动作_被摸与睡觉\scripts\待机叠加_被摸合手开心.py`（在 v3b 待机上按世界方向 aim 手臂：clasp 双手合胸前 / mouth 右手捂嘴；淡入 0.45 s、淡出 0.55 s；过渡中途上臂外绕 1.4·w(1-w) 防手穿裙）。☠底子要用已外展的 `最终_v3\kr_v3_idle.glb`，用 v3a 会在过渡帧插裙。☠Blender `Vector.normalize()` 返回 None，链式要用 `normalized()`。

- 10-23 第二款格蕾丝(1001)=`KB\产出-交互原型\X3_AI三维人物试做_20261021\22_第二款_格蕾丝\_说明.md`（第0档一次过审，GRFal 2次）。**复制到新角色的捷径**：源动作直接用 kr 的 Unity 定稿 9 段（`22_.../02_源动作库_kr定稿\src_*.glb`）+ `--hand_follow=1.0`。☠调参台导出的 glb 骨名没冒号(mixamorigHips)，retarget 认不出→先 `norm_bone_names.py`；☠retarget 把首帧当站姿，坐/睡循环整段悬空→`scripts\hips_height_fix.py`；☠长腿角色按腿长比放大后躺得比 kr 高→`bed_height_fix.py` 对齐床面0.45；☠模型统一缩放到1.70(`scale_to_height.py`)才能共用 Unity 缩放0.906；☠长裙坐/睡会跟大腿抬起来露腿(短裙 kr 没暴露)，未修；贴图命名 gl_Color/gl_Normal 防覆盖 kr。

- **10-23 进 Unity 家园实机的四条（以此为准）**：①人物材质照现役 Role_Gem（`X3/Tavern/Role`，`_BaseMap`），别用 Unlit/URP Lit——平涂没光影跟场景不搭；②Tripo 1.6 万面在 100~200 px 高时三角面小于像素 ⇒ 动起来闪噪点，现役 Role_Gem 才 2198 面 ⇒ 减到 ~3000 面；☠直接 Decimate 会把碎 UV 挤花脸，必须走 `22_第二款_格蕾丝\scripts\decimate_bake.py`（焊点→减面→Smart UV→Cycles 从高模烘底色），游戏只用 idle FBX 的网格，其余 8 个动作 FBX 只取动画、不用重烘；③真机不开 MSAA（PipelineAsset_High/Medium/Low 全是 msaa=1），别在 demo 里开抗锯齿/超采样「瞎搞」，用户要求按真机；④真机家园镜头=`Res/Camera/HomeCameraCtroller.prefab`：FOV 60、俯角约 40°、高度 5~28 可缩放（默认约 10）；旧 demo 固定 31 m 高/FOV 30 是人物显小的主因。

- 10-23 克里斯塔尔简化版 kr2=`KB\产出-交互原型\X3_AI三维人物试做_20261021\23_克里斯塔尔简化版\_说明.md`（🔴新标准：画风对齐现役 Role_Gem=克里斯塔尔现役家园模型 2198面/512平涂，约3.3头身）。☠首帧风格参考=Blender渲现役 Gem/Dancer 正面(`scripts\render_ref_role.py`)，Milkmaid是写实6.4头身别用；☠低面直接 `tripo_p2 quad=true face_limit=1500 rig=true`⇒3208三角面带骨，不用事后减面；☠Tripo UV几百碎块⇒`rebake_uv.py`(先合并glTF拆开的顶点+脸正面投影成一整块+先pad原贴图否则脸上烘出黑斜线)→`flatten_texture.py`(k-means 10色,脸单独12色)→512；☠坐下裙子内侧白色像走光⇒`paint_uv_region.py`涂深色；☠src_walk.glb尺度不同,hips_height_fix会算错(腿长比1.735),walk跳过；☠kr源动作sleep与lie_down末帧朝向差~90°(继承问题)；检查图用`render_fixed.py`固定机位,小尺寸对比`--aa 0 --norm_h 1.54 --pitch 45`。

- **10-23 家具交互动作（自带位移，程序不平移根）**=`KB\产出-交互原型\X3_AI三维人物试做_20261021\24_家具交互动作\_说明.md`（kr/gl 各 6 个 FBX：stand_to_sit / sit_loop / sit_to_stand / get_into_bed / sleep_loop / get_out_of_bed + 数据 json + 联系表）。🔴根因：GRFal rig_model 套 Mixamo 时 Hips **位移没转进模型朝向**（Tripo 朝 +X，位移按 Mixamo -Y 写）⇒ 后退变左移 0.33 m（旧 kr_sit_down/lie_down 的「飞过去」）；修法 `scripts/hips_edit.py --rot 90`（脚滑网格搜索最优正好 90°）。☠凡带根位移的 Mixamo 片都要先修。上下床=Mixamo 坐床沿 + 程序插值坐↔躺（库里只有躺地上的片，搬到 0.45 床会悬空/方向不对）；座面/床面 0.45 用「按下降比例抬骨盆」；compose 要把 Root 骨钉死（kr sit/sleep 源 Root 有 2.7cm 偏移，插值会出 Root 位移曲线）；长裙 gl 站位要离床更远(edge_gap 0.03)。

- **10-23 对照隔壁组 X2「3D 英雄皮肤」技能包**（审阅=`KB\产出-交互原型\X3_Q版家园调研_20261020\参考_X2英雄皮肤3D流程_审阅_20261023.md`）：他们不让 AI 生成整个人，而是在**现役模型上换皮**（4 视角设计图投影烘进原 UV + Tripo 单件配件绑单骨），模型/骨架/UV/动作全沿用 ⇒ 我们今天的面数、碎 UV、骨架缩放、内嵌贴图覆盖、骨盆位移转向等坑都能绕开；代价是外形锁死在底模。他们已否决「Tripo 整件外壳」（接缝撕、裙摆碎、光影烘进贴图）。可抄：导出参数写死成一个库（缩放 1/不嵌贴图/恢复初始姿势/去多余父节点）、贴图导入设置照抄现役 .meta、200 px 剪影比对、全动作逐段扫穿模。包里提到的 `x3-3d-role` skill 本机没有，可向隔壁组要。
- 10-23 v2：Unity 验收后睡姿改**直腿平躺**（旧 sleep 是屈膝仰躺，用户嫌膝盖翘）=`24_家具交互动作\scripts\flat_sleep.py`（腿/肩回静止+手臂贴身瞄准+脊柱拉直叠呼吸+躯干轴调水平；kr 加 `--head_rest 1 --leg_drop 8`）；床面按 Unity 实测 0.53÷0.906=0.585。☠躺姿贴床基准用**上背**，不能用全身最低点（发髻/帽檐/长裙喇叭裙摆更低）也不能用臀（Q版蓬裙臀低→背悬空10~15cm）；代价=臀/裙陷床 11~12cm、gl 裙摆 27cm、发髻/帽檐 17~19cm（枕头区）。
