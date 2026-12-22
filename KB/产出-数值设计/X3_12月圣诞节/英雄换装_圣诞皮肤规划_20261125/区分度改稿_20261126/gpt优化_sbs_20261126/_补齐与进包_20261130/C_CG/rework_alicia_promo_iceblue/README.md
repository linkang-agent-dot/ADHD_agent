# 爱莉希雅 104007 宣传 CG 冰蓝晶球修正版（FINAL）

- **问题原因**：初版 `alicia_skin07_promo.mp4` 首帧本身是纯冰蓝晶球，但视频 prompt 误写了 `golden snowflake crystal orb`，导致镜 2/3 将水晶球染成橙金色。
- **修复定稿**：复用原首帧 `keyframes/A_promo_start/A_promo_start_2.png`，重写冷色调冰蓝晶球锁定 prompt，2 选 1 选定 `c2`。
- **交付成片**：`alicia_skin07_promo.mp4`
  - 规格：`1080×1920` · `24fps` · `h264 High yuv420p` · `AAC 48kHz 双声道` · `10.048s` · `4152 KB`
  - 响度：`原 -24.2 LUFS / -10.7 dBTP` → **`新 -20.0 LUFS / -6.7 dBTP`**（增益 `+4.2 dB`）
  - ASR 核验：全程 `0.1~9.98s` 纯配乐（`[outro jingle]`），无人声/无台词/无静音段。
- **同名替换仓内路径**：`client/Assets/Res/Video/DownloadVideo/HeroSkinCG/alicia_skin07_promo.mp4`（不动 `.meta` 与代码）。
- **逐秒抽帧总览**：`cand_c2_grid.jpg`
