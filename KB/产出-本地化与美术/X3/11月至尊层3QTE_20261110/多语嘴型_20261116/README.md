# 星璃 104404 / 艾琳娜 104703 四语嘴型成片（2026-11-16）· 状态：用户定 A（外语嘴型+人声都用 Seedance 原生）→ 40 条批量生成/体检中；未进 df

用户：「艾琳娜的也要出多语言的嘴型成片」「都要出」；星璃「俄语第一段的语速太快」「明显太长的可以缩一下」。

## 产物
- 游戏成片（无音轨，同原片 24fps/帧数）：`D:\KB_录屏过程稿\…\多语嘴型_20261116\RoleF1044_104404_interact_intimate_qte_{en,ru,de,fr}.mp4`、`RoleF1047_104703_…_{lang}.mp4`。进包放 `Res/Video/HeroClubVideo/` 根，播放器按语种自动选（df 分支 feat/heroclub-qte-lang-video-df-20261116 的 HeroClubQteLoader.VideoPath：当前语种→en→原片）。
- 审听整片：桌面 `多语嘴型审听_20261116\{星璃,艾琳娜}_{lang}_嘴型.mp4`。
- 星璃新台词 5 句（俄1/俄2/德2/德3/法1）已改 Text 表（同分支），配音 `星璃_104404\声音\台词_豆包克隆\多语言\game_voice\`，旧版留在 `game_voice\_v1_旧台词\`。

## 做法（为什么）
- 对嘴型：GRFal `video_avatar` 吃「原片说话段 + 新语种配音」，身体动作保住、只改嘴。整段替换不行：它按时间重采样到 25fps、帧数向下取整到 16 倍数、整帧轻微发软 ⇒ `KB\方法论\tools\x3_lipsync_patch.py` 按时间取帧、只把嘴部差异区软遮罩贴回原片，帧数/停点不变。
- 段规划：每段 1.92s（25fps 48 帧不被截），起点对齐原片帧，不越过下一 QTE 停点。脚本 `lipsync_batch.py submit|fetch|build`；嘴部 0.1s 拼图 `mouth_sheet.py`。
- ☠贴回只在台词窗口（开始前 0.04s~结束后 0.1s）：第一版段首无声处模型也改了嘴，星璃 QTE① 定格帧 1.4s 闭嘴微笑被改成张嘴露齿；修后 7 个 QTE 定格帧与原片差异 3~4（编码噪点）。
- 台词缩短：豆包外语天然偏慢，v2 缩一档仍 1.25~1.6×，v3 再缩到原速；德3 v2a 语速对但 ASR 成「Es sei」作废，v4 重抽。全部 12 句 ASR 一致，变速 ≤1.06×。
- 已知：外语嘴型张合比中文原片小（模型风格）；艾琳娜第 2 句说话时嘴贴着男主脸，改动几乎看不见，正常。

## 11-16 video_avatar 版被否 → 改 Seedance
- 用户看 8 条审听片：「很明显有穿帮」「嘴型你能不能走seedance重出」。
- 穿帮根因（全分辨率并排 `glitch_check.jpg`）：对嘴型模型出的嘴区比原片厚涂皮肤明显糊、唇线发虚，说话时常是半闭抿动；遮罩再怎么调也是把糊的嘴贴到清晰的脸上。⇒ video_avatar/latentsync 这类局部对嘴型不适合厚涂高清成片（与 memory「latentsync 只重做嘴部更差」同一结论）。
- 新路线：Seedance 2.5 视频编辑（ref_types=参考视频,参考音频）：原片说话段 ≥4s 作参考视频 + 豆包配音作参考音频，prompt 要求画面动作不变只改嘴。试验：星璃俄语第 1 句（`seedance\`）。

## 11-16 Seedance 试验结果（星璃俄语第 1 句，`D:\KB_录屏过程稿\…\多语嘴型_20261116\seedance\`）
- 调用：seadance25，ref_types=参考视频,参考音频，参考视频=原片 1.4167s 起 4s，参考音频=豆包配音（前导 0.063s），duration 4，720p 9:16，skip_prompt_enhance；prompt=`p_ru01.txt`。
- ✅画质：嘴/脸清晰度=原片，画风不变。✅动作：输出 89 帧（4s 播成 3.71s），`setpts=PTS*96/89` 拉回 96 帧后非脸区与原片逐帧差 ~3 ⇒ 可无缝接回原片。
- ❌嘴型时间跟 Seedance 自己念的那遍走，不跟参考音频：它在 0.42–1.9s 说（ASR「Звезды ждали тебя」逐词对），豆包在 0.06–1.13s；句尾压到 3.0s 的「嗯」音效；尾部自加配乐。参考音频只当音色/台词参考。
- 待用户定：A=外语配音改用 Seedance 自念人声（每语种 ogg 垫前导静音对齐，json 不改；需用户认音色）/ B=保豆包配音、多抽挑节奏碰巧对上的。审听：桌面 `多语嘴型审听_20261116\试验_星璃俄语第1句_左原片_右Seedance.mp4`。

## 11-16 用户定 A → 批量（当前）
- 用户：「可以走A，没问题」。依据：中文版本来也是 Seedance 原生嘴型（提示词让她说中文），只是人声后换成豆包、挪进张嘴区间（plan_v1.1/v1.2 说明；当时对不齐过）。外语改用 Seedance 自念人声⇒嘴声严格同步，音色可能与中文豆包有差（用户已接受）。
- 脚本：`seedance_batch.py submit a,b|fetch`（每语种每句 2 抽，共 40；参考视频=台词前 0.3s 起 4s，参考音频=豆包外语配音前导 0.3s，prompt 限「X 秒内说完」）；`seedance_select.py`（拉回 96 帧+音频同比 atempo、非脸区对齐差、词级 ASR 换算游戏时间、判词对+停点前说完+不早于台词 t）→ `seedance\select.json`。
- 下一步：每句选一条 → 截 Seedance 人声做 game_voice ogg（前导静音对齐到 json t，-16 LUFS）→ x3_lipsync_patch 整帧框+on/off 窗接回原片 → 8 条审听片 → 用户过 → df 合并 → 同步 master/dev（用户已同意）。

## 11-16 第一轮 40 抽结果 → v2 调整（当前）
- 第一轮合格只有：艾琳娜 L1 四语全过（窗口到 9.553）、艾琳娜 ru L2、星璃 ru L2。4 条服务端报「无法读取参考视频时长」（偶发，重提）。
- ☠Seedance 不听「第 X 秒开口」：实测总在 4s 段内 1.5–2.9s 才开口，且照自己语速（比豆包还慢）；参考音频前导位置也不管用。星璃 L2 原段 9.6s 后脸出画，它在 10.3s 后才说=画外音；L3 说进了 15.7s 起的吻戏。
- v2：段改成「必须说完时刻前 4s」（星璃 L1 0–4s、L2 5.08–9.08、L3 10.79–14.79、艾琳娜 L2 14.33–18.33），prompt 改「脸正对镜头时说、最晚 X 秒前说完、其余闭嘴」，c/d 两抽。
- 各语种开口时刻不同 ⇒ 播放器加 `lines[].langT[{lang,t,dur}]`（HeroClubQteTimeline.ApplyMediaLanguage，Loader.MediaLanguage 与选片同回退：当前语种→en→cn）；离线编译 0 错（分支 feat/heroclub-qte-lang-video-df-20261116，未提交）。
- 星璃 L1 en/de 再缩成「星星在等你」（The stars were waiting for you. / Die Sterne warteten auf dich.），与 ru/fr 同义；Text 表同步。外语人声改用 Seedance 自念，豆包外语配音只作参考音频。

## ⏸ 断点（11-16）
- v2 的 36 抽已全部下载到 `D:\KB_录屏过程稿\…\多语嘴型_20261116\seedance\`。体检 `seedance_select.py` 跑到一半，因本机内存不足被系统停了（不是脚本错）。等用户说「继续」再重跑；`asr_cache.json` 有缓存，已识别的会跳过。
- 接手顺序：重跑 `python seedance_select.py`（结果在 select.json / select_log.txt）→ 每句挑一条 OK 的（星璃 L1/L2/L3、艾琳娜 L2 看 _c/_d；艾琳娜 L1 和两条俄语 L2 第一轮已有 OK）→ 截 Seedance 人声做 game_voice ogg（-16 LUFS）→ json 写 langT → x3_lipsync_patch 整段接回原片 → 8 条审听片 → 用户过 → df → master/dev。

## 验收口径补充（11-16 用户经 leader a6）
「或者走回豆包也行，只要是嘴型OK即可」⇒ 唯一标准 = 嘴型与声音对得上、看不出穿帮。每句可选：
- A：Seedance 画面 + Seedance 自念人声；
- B：Seedance 画面 + 豆包配音挪进其张嘴区间（中文版做法）。
挑条按哪个更好对齐选，不为统一路线多抽。

## 定稿流水线（11-16 晚，Seedance 路线 A；接手从这里看）
| 步 | 脚本 | 产物 |
|---|---|---|
| 体检 | `seedance_select.py`（v2 take 必须跟 job 自己的 `seg` 比，否则非脸区差虚高 30~50） | `seedance\select.json` |
| 挑条 | `seedance_build.py` 里 `PICKS`（通过+非脸区差最小）；星璃 L1 `MUST` 放宽到 3.40（「嗯」sfx 前 0.36s 静音，3.36 才出声） | — |
| 人声 | `seedance_build.py voice`：能量真起点（峰-28dB）截取，-16 LUFS | `seedance\build\voice\<skin>\<lang>\line_0n.ogg` |
| 时间 | `seedance_build.py json`：写 worktree 游戏 json `lines[].langT` | worktree json |
| 画面 | `seedance_build.py video` = `seedance_retime.py --ref --sharpen 0.5`（89→96 只在真丢帧处插中点）→ `x3_lipsync_patch.py --full`（窗口关在下个停点帧之前） | `seedance\build\video\RoleF..._{lang}.mp4` |
| 审听 | `mkplans_seedance审听.py` → `x3_onepiece_build.py` | `seedance\review\` + 桌面 |

决策（为什么）：
- 整帧替换不用差异遮罩：Seedance 非脸区差≈3~4，遮罩会在嘴边留重影。
- 补帧不复制：复制帧每 0.55s 一顿；均匀插中点会错位 1 帧再追上；DP 对齐插中点最稳。
- 锐化 0.5：Seedance 脸部 Laplacian≈150 vs 原片 270，接缝处会看出一软一硬。
- 废弃：`lipsync_batch.py`（video_avatar，糊/穿帮）；`*_96.mp4`（复制帧拉伸，只给体检用）。

## ⏸ 断点（11-16 21:15）等用户审听
- 8 条审听片：桌面 `多语嘴型审听_1116\`（+审听说明.txt）；plan/日志在 `seedance\review\`。
- 游戏资源已出未入库：`seedance\build\video\*.mp4`（8 条）、`seedance\build\voice\<skin>\<lang>\`（20 条 ogg）；worktree json 已写 langT（未提交）。
- 用户过了 → 拷进 worktree（星璃 voice/{en,ru,de,fr} 要新建目录+meta；新 mp4 要新 meta/guid）→ 提交 → MR 进 df → 同步 master/dev（先读 W:x3_selective_port_to_dev）。
- 返工单句：改 `seedance_build.py` 的 PICKS（或补抽 seedance_batch.py）→ 重跑 voice/json/video → mkplans → onepiece_build。

## ✅ 结案（11-16 22:00）
- 用户审听验收；df !5687 已合（0e004d9ac70）；同步 master !5689 / dev !5690 待用户/zhangli 合（搬运脚本 `同步master_dev\port.sh`，dev 另开 WT `D:\x3wt\qte-port-dev-20261116`）。
- 已固化为通用流程：SOP=`KB\方法论\X3互动视频_多语嘴型SOP.md`，工具=`KB\方法论\tools\x3_qte_lipsync.py`（本案配置 `lipsync_cfg.json`，`plan` 复算段与手调一致到 1~2 帧）+ `x3_seedance_retime.py`。本目录 `seedance_*.py` 是本案原始脚本，以后用通用工具。


- 11-17 重做：旧 !5689/!5690 在 GitLab 上 Text__Text.tsv 冲突（本地 tsv 合并驱动能自动合，GitLab 用不上它）⇒ 在最新 master/dev 按内容重放（非 tsv 文件逐 blob 一致，Text 7 key 用 x3_row_sync_branch 搬），导表 exit0、离线编译 0 错 → **master !5723 / dev !5724**，旧两单已关并留言。待用户/zhangli 合。B1 未带（实机核实中）。

## 实机验收（11-17）
共享 Unity 叠加录星璃/艾琳娜四语连续片（带声音），leader a6 验收通过。入口：`实机录屏_20261117\录屏步骤时间点.md`（步骤时间点 + 逐句声画偏差 +0.03~0.16s + 更正说明）。

## Backlog（发现了，这次不修）
| # | 现象 | 判断 | 来源 / 下一步 |
|---|---|---|---|
| B1 | （11-17 实机定案，**不是 BUG**）切到外语后俱乐部页标题、页签、右侧按钮仍显示中文 | 录屏驱动造成的：TFWText 只在 Awake 时翻译一次；设置页切语言（UISettingLanguage.ChangeLanguageAsync）会调 CheckCurSelectLanguage 把 UIRoot 下所有文字（含隐藏、缓存的窗口）重刷，驱动没走这一步，俱乐部页又是在中文时打开的。实机两条路径都通过：①设置页同款切语言（反射调私有 ChangeLanguageAsync）后重开俱乐部，en/de/fr/ru 每种语言 17 处可见文字 0 处中文，原尺寸长文字不出框；②语言为 en 时冷启动进俱乐部，0 处中文 | 证据：`D:\KB_录屏过程稿\…\多语嘴型_20261116\B1核实_20261117\`（club_path1_{cn,en,de,fr,ru}.png、club_path2_en_coldstart.png，均 1080×1920 原尺寸；*_scan.json；b1_check.py）。☠以后驱动切语言一律调 UISettingLanguage 私有 ChangeLanguageAsync，别只调 UIHelper 底层 |
| B2 | （已判明，**不是 BUG**）星璃实机片 222.5s 切回 cn 后，俱乐部页还停在法语文本 | 驱动问题：`WndMgr.Close<T>` 不存在，编译失败被静默吞掉，俱乐部页整场没关；切语言也没走设置页的 BackToShowUIMain。玩家只能从设置页切语言，设置页关闭时会关掉俱乐部页并回到主界面，所以游戏内碰不到这个情况 | 驱动已修（qte_drv.py），还没实跑过 |
