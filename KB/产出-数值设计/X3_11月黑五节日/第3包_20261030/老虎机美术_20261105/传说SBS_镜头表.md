# 星璃传说 104403「星夜女巫」展示 SBS：镜头表（video-keyframe-router）

规格对齐现役私密 skin05（xingli_skin05_entrance_sbs：1216×1080、30fps、左彩右 alpha、8s、首尾同帧循环）；至尊 skin04 是 13s 变身片，不是循环，规格只取尺寸/帧率。
落库名拟 `Res/Video/VideoRes/HeroSkin/celeste_skin03_entrance_sbs.mp4`，DK `DK_video_celeste_skin03_entrance_sbs` → HeroSkin 104403 视频列 + ActvSlotMachine.DKLegendVideo。

| 镜头 | 时间 | 目的 | 固定项 | 起始 | 结束 | 主体动作 | 运镜 | 最大风险 | 路线 | 参考 | 原尺寸验收帧 |
|---|---:|---|---|---|---|---|---|---|---|---|---|
| S01 | 0–8s | 老虎机页/皮肤页传说档展示循环 | 定稿外观：尖帽+月牙饰、金发、深蓝星图裙+高开衩、半透明星点披风、双环冰蓝水晶杖、星盘魔典、长靴；站姿与构图 | `传说SBS_首尾帧_待确认_1080x1920.png` | 同首帧（无缝回到起始姿势） | 小幅：重心轻移、披风和金发随风轻摆、水晶杖顶冰蓝光脉动、帽檐轻颤、目光看镜头 | 锁定机位（不推不摇） | 持杖手指变形；披风透明度/星点漂移；**凭空加道具**；服装覆盖度被改；转身露背 | **SS** | 首帧=尾帧同一张 | 0s / 2s / 4s / 6s / 8s + 持杖手局部 + 披风下摆局部 |

关键帧做法：游戏现役立绘 `Role_F_44_Skin03.png`（定稿原图，非 AI 重画）去掉头发间的白描边残留（1812 px，只在头发区域，法杖水晶/披风镶边保留）后，按私密档首帧的人物框（高 1414px、顶 y293、水平居中）合到 #00B140 绿幕 1080×1920。服装无绿色，绿幕安全（不需品红幕）。

生成：seedance，首帧=尾帧，8s，9:16。Prompt 要点：只写动作、零衣着形容词；加「Do NOT add ANY new object…」「never turns around」「LOCKED static camera」「ends exactly in the starting pose」。
后处理：`KB\方法论\tools\x3_sbs_keyer_v2.py`（参数沿用星璃至尊 `--fit shift --dehaze 1 --edge-fade 30 --hold-end 3 --fill-holes 6`）→ 1216×1080 SBS；查白洞 `x3_sbs_kill_white_holes.py`。
状态：关键帧待用户确认 → 确认后才生成视频。
