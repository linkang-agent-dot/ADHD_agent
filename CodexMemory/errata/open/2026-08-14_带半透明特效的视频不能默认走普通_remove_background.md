# 带半透明特效的视频不能默认走普通 remove-background

- 日期：2026-08-14
- 现象：凌霜入口视频含衣摆星光与半透明光效，普通 video_remove_background 会吃掉特效；源片还带烤入 RGB 的白色泛光层，抠背景无法修复。
- 根因：只根据白底/透明需求套用了通用 SBS 配方，未先逐帧区分主体 Alpha、半透明特效与烤入光晕。
- 处理：先停掉两条任务且不覆盖客户端；改查知识库已定稿 SBS/Alpha 素材，带特效视频优先复用原生 Alpha/SBS，禁止用普通抠背景补救烤入光效。
- 状态：已修正

- 再犯 2026-08-20：512透明贴图verify_transparency通过，但黑底目视仍见岛体、旗帜和树叶荧光绿spill

## 2026-08-26 补：找到真根因，本条的处理办法要改

当时的处理是「带特效视频优先复用原生 Alpha/SBS，禁止用普通抠背景补救」——方向对，但没到根因。

**真根因 = 源片幕布不合格。** 那支凌霜源片的"绿幕"实测是 `#7CB986`、**饱和度只有 33%**
（标准 chroma green 是 100%）。色键吃不了这种淡薄荷绿 → 被迫回退 AI 抠像 → 而 AI 抠像
（veed/birefnet）是二值分割主体、不解 alpha 方程，薄纱和光效必然被压成实心。

**A/B 实证**（同角色同光环，量第 72 帧 alpha）：
- 33% 饱和 + veed：全帧半透明像素 3.81%，光环保留 47.8%
- 33% 饱和 + birefnet：半透明 2.03%，光环只剩 21.8%（**UI 标它「半透明」，实测最差，别用**）
- 33% 饱和 + chroma：背景 alpha 仍 241，等于没抠，alpha 退化成亮度图
- **94% 饱和真绿幕 + chroma：半透明 14.83%，纯绿区 alpha 均值 4.5，残绿 0.19%，光环镂空完整、薄纱真透**

**新处理办法**：不用退回"只能复用原生 Alpha/SBS"。
1. 生成阶段把绿幕钉死：prompt 写 `isolated on solid chroma green #00B140`
2. 抠之前必验：`python "C:\ADHD_agent\KB\方法论\tools\greenscreen_check.py" <源片>`
3. 合格 → `video_remove_background {"model":"chroma","export_platform":"sbs","export_quality":12}`
4. 不合格 → 重出源片；硬抠等于白花钱

详见 memory `reference_x3_hero_skin_video_production` §四、skill `video-model-routing` §3.95。

- 再犯 2026-08-28：用户打开SBS后发现首帧左右半均可见大厅背景；此前QA只关注水效与若干时间点，漏掉精确frame0。
