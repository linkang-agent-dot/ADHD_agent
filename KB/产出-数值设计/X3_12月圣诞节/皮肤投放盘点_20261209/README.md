# X3 26圣诞 · 皮肤投放盘点（v2，2026-12-10）

FINAL 产物：demo/index.html（已部署 https://demo.tap4fun.com/x3_xmas_skin_inventory_ecf253dc/ ，需登录，链接从 v1 起没变）
数据快照：origin/dev_festival @ b81f3d24268（12-10 11:17）；上一版 c4e1c4cce7f（12-09 12:32），快照存为 data_1209.json

## 页面有什么
- 结论三句 + KPI（点 KPI 直接筛选卡片）
- 待拍板清单：按截止时间排，红色 = 本周必须定
- 投放时间轴：12-08 → 01-07，按投放口画条，条上是对应皮肤的头像，标出今天
- 角色换装视图：一个角色一块，原皮 → 换装按组排；右上角圆珠是 HeroSkinChroma 的色值，「缺」= 没挂 Chroma 行
- 全部资源卡片：可搜索（按 / 聚焦）、可筛选；点开是详情抽屉，有入场视频、立绘、头像、卡面、换装过场视频、礼包展示视频、礼包封面，以及从道具一路追到奖励组、活动、礼包、榜的发放链路
- 复制摘要（可直接贴钉钉）；单卡链接 #id=SkinID

## 重跑（按顺序）
1. 先把这次的 data.json 另存成 data_<日期>.json，并把 build.py 里的 PREV 指向它，用来自动比对
2. `python collect.py`：从 origin/dev_festival 读 tsv、DK、LFS 图片（立绘、头像、卡面、礼包封面），生成 data.json 和 demo/img/
3. `python vids.py`：入场视频是 SBS 格式（左半彩色、右半 alpha），这一步用 ffmpeg 抠成深色底的 540p mp4 和封面，输出到 demo/vid/；礼包展示视频只做压缩。全部 19 个视频共约 4MB
4. `python build.py`：读 template.html 生成 demo/index.html。状态、阶段、投放说明、待拍板、时间轴、角色分组都是**手写在 build.py 的表里**（HERO_ROWS / OTHER_ROWS / PLAN_ROWS / OUTLETS / TODO / FAMILIES / CHANGES）。时间轴某行要挂外链（玩法 demo 等），在 OUTLET_LINK 里按行名加；行名要写全玩法名（例「打飞艇 · NIKKE 版」），只写「打飞艇」用户会以为没挂上（12-10 反馈）；不投皮肤的玩法档期（猜酒杯 / 异族 / 贬值转盘 / 钓鱼）用状态 PLAY 加进 OUTLETS，蓝色条；进包信息在 PACK_SEAL（第几包→封包日）和 OUTLET_PACK（行名前缀→第几包）两张表，页面自动画封包线、标「已过封包未进」
5. 部署：复制一份 demo 出来，往 head 里注入登录闸门，再用 tar 管道传到 /upload-folder/Demo-tap4fun/x3_xmas_skin_inventory_ecf253dc?clean=true。不带登录访问返回 401 就算验证通过

## 踩坑（脚本里已处理）
- HeroSkin 列号（从 0 开始）：道具=11、品质=18、入场视频=20、ShowReq=21、进阶前置=22、碎片=23；卡面 DK=9
- HeroSkinChroma：SkinID、BaseSkinID、Sort、名字键、主色 Hex、副色 Hex、换装过场视频 DK
- Item 表第 8 列是「目标ID|数量|时长」竖线拼接，要先 split('|')
- Reward 表的行 ID 会和道具 ID 撞号，git grep -w 会误中；必须校验第 3 列（ItemID）等于目标道具。发放链路还要过滤掉 HeroSkill、HeroEquip 这类同号不同表的误命中
- ffmpeg 合成 SBS 时，color 背景源没有时长，overlay 必须加 shortest=1，否则会一直写下去（第一次跑写出了 60MB 还没停）
- 换装礼包封面（BlackGoldSkinPack/*_Cover）画的是**换装前的原色**，展示视频最后定格在新配色：这是正常设计，不是贴错图
- 不要用 `git lfs smudge … | head` 截断输出，管道会把 Python 进程弄崩
- Windows 上 ~/.demo-tap4fun-history.json 要用 utf-8 读

## 结论（12-10，和 12-09 比没有变化）
- 爱莉希雅 104006~104009 + 永冬霜环 10262：只能靠打飞艇发；打飞艇在 df 里仍然没有任何提交，12-14 晚是降级线
- 104010 冰蓝银霜已经挂了 $49.99 礼包（2081012 / AO 106156），但 HeroSkinChroma 缺 104006、104010 两行
- 返场换装 104504/104206/103003/103004：没有 Chroma 行，没有礼包，也没有 AO
- 企鹅玩具舰 49、白天鹅彩舟 50：没有任何产出口
- 规划了没做：琥珀圣诞阶梯皮、返场阶梯 ×2、高级主城皮 + 主城特效重挂、普通染色直购、换装过场视频（只有凌霜有）
