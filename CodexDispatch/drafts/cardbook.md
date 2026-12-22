## 任务
节日集卡册收口：五页实机联合复验 + 验收录屏 + 合入。

## 现状（leader 已核实）
- MR !4702 已合入 dev_festival_11（d0711d06）。整本册子的配置补丁导表通过，底栏代码已编译，但还没做实机联合复验。
- GUI 规范已经落地：CLAUDE.md「GUI 实现与验收」+ `KB\方法论\GUI开发与验收SOP.md` + skill `gui-implementation-sop`，另外 LESSONS 里加了 4 条。用户问的「怎么确保每次都按 SOP」已有答案：规则卡自动召回 + SOP 的 gui-evidence.json 的 inspect/finish 两道门。回答用户时一句话说清楚，不要再写一份新规范。

## 要做
1. 按 `gui-implementation-sop` 先 inspect：五页（主界面/手册/每日礼包/开卡包/回收）的节点父链、布局控制者、绑定，一次导出。
2. 剩余问题一次修完：每日礼包模板标题/描述空态、红色卡包占位图、开卡包底栏选中态、鉴藏册统一亮框/压暗。
3. 自验清单：文本超框、本地化 key 生效、问号/占位图、选中态、折扣写「X折」。
4. 用 `x3_game_rec.py` + `x3_review_rec.py` 录「左实机右说明」的连续 MP4，一个主题一条。
5. 新改动提 MR 到 dev_festival_11。

## 验收标准
- gui-evidence.json 通过 finish；录屏是连续实机画面，不是截图拼接。
- 汇报分三栏：已提交（commit/MR）/ 已改未验 / 没做。

## 禁止
- 截图试坐标的循环；每步都起一个新的 python bridge 进程。
- 做完一步就停下等用户说「继续」。

## 回报
每完成上面一步就跑 dispatch.py report。
