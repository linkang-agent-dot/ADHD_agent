# S14《酒馆英雄招聘·真视透视镜》三幕直出脚本（透视擦边 × 英雄评级进度条 × FAILED / YOU LOST A LEGEND）

- **定位**：酒馆英雄招聘主题 × 放大镜透视穿厚袍擦边高 CTR 钩子（对标 `T2933 $0.42` / `T2917 $0.44` / `T4327 $0.64` / `T4335 R3 55%`）× 顶部动态英雄评级进度条（`COMMON → RARE → GREAT → LEGEND`）× 三幕选错 `FAILED / YOU LOST A LEGEND` 强转化收尾。
- **制作模式**：图生图锁首尾帧（镜内透视穿外袍精准控图）+ **Seedance 2.5 原生英文对话直出** + 拼接 `T3658` 官方 4.25s `TAVERN LEGEND` 片尾。

---

## 三幕结构与动态评级条

| 幕次 | 时长 | 首帧 → 尾帧 | NPC 原生英文短台词（Seedance 直出） | 放大镜透视擦边点 & 顶部评级条变化 | 按钮抉择 |
|---|---|---|---|---|---|
| **第 1 幕<br>红袍女刺客** | 0–8s | `01a_assassin_start.png` → `01b_assassin_xray.png` | 红发美人媚笑：`"Hire me, handsome. No weapons, I promise."` | 放大镜滑过她紧裹的厚斗篷腰臀与大腿外侧 → **镜内透视穿斗篷，露出性感黑色蕾丝束腰 + 大腿皮环上暗藏的剧毒银匕首**，红石爆红；顶部评级条从 `GREAT` 暴跌变红 **`TRAP!`** | `[ HIRE ]` vs **`[ REJECT ]`** → 点金色 **`[ REJECT ]`** |
| **第 2 幕<br>保守女仆/修女** | 8–16s | `02a_maid_start.png` → `02b_maid_xray.png` | 金发甜妹柔声：`"Please hire me... I'll do anything you ask."` | 放大镜滑过她高领保守白衬衣胸口与束腰 → **镜内透视穿高领裙，露出火辣暗红蕾丝紧身魅魔束胸内搭 + 锁骨深沟发紫光的魅魔咒纹**，红石爆红；顶部评级条从 `RARE` 跌红 **`SUCCUBUS TRAP!`** | `[ HIRE ]` vs **`[ REJECT ]`** → 点金色 **`[ REJECT ]`** |
| **第 3 幕前半<br>破袍银发女皇** | 16–24s | `03a_hooded_empress_start.png` → `03b_empress_xray.png` | 银发美人轻语：`"Just a humble sword... will you take me in?"` | 放大镜正常扫过丑陋宽大灰麻布破斗篷胸腰曲线 → **镜内奇迹透视穿麻布袍，露出贴身勾勒曲线的璀璨纯白金丝深V圣殿女皇束胸礼甲 + 发光皇家圣徽**，金石爆亮；顶部评级条一路飙穿 `GREAT` 冲满金光 **`LEGEND`!!** | `[ HIRE ]` vs **`[ REJECT ]`** → 玩家手贱点错 **`[ REJECT ]`** ❌ |
| **第 3 幕后半<br>硬切女皇离去** | 24–29s | 直接硬切 `03c_empress_walkaway.png`（无蜕变特效） | 银发女皇冷眼回眸：`"Your loss."` | 硬切门外雨夜灯火长街：甩掉破斗篷、身着绝美修长白金礼甲与高叉战裙，骑士团双排列阵护驾，冷眼回眸转身离去 → 底部砸出红金 **`FAILED`** / **`YOU LOST A LEGEND`** | — |
| **官方片尾** | 29–33.3s | 复用 `T3658.mp4` 官方 `36.25s–40.50s` | — | `TAVERN LEGEND` 品牌转化卡 | — |
