---
name: x3-config-export
description: >
  X3 配置修改 + 导表一条龙（2026-05-29 起导表读 tsv 缓存，直接改 tsv 不改 xlsx）。
  覆盖：定位字段 → 安全改 tsv → 提交 → 触发 Jenkins 导表 → 自动验证构建结果。
  触发词：改X3配置、屏蔽礼包/下架礼包、改timecycle、改X3数值、改tsv、导X3配置、导表(X3)、
  X3配置生效、夏日/尼罗礼包屏蔽、ActvOnline改、Pack改、
  查X3活动配置、查一下XX活动、actvonline是啥、活动配置速查（用 scripts/actv_lookup.py）。
  不含 i18n 翻译扫描（那走 x3-translation-automatic）。
---

# X3 配置修改 + 导表一条龙

> ☠ **2026-12-15 用户纠正：导表早就不走 Jenkins / jolt 了。** 下文「步骤 5 jolt_verify.py」、Jenkins「X3导配置」、jolt 相关坑全部作废，不要触发、也不要当阻塞项上报。
> 现行做法：**dev / qa / master** 推送后由 GitLab CI `export_gdconfig_cradle` 自动导（见仓库 `.gitlab-ci.yml`）；**dev_festival** 不自动，需本地 `gdconfig/Tools/table_exporter/ExportTable.py` 跑通，再把 `gdconfig/temp_dev/ProtoGen/*` 拷进 `client/Assets/Res/Config/ProtoGen/`，并把变动的 `.bytes` 和 `AllTableDataMd5.txt` 提交进同一个 MR。sparse worktree 需要检出 `/gdconfig/`、`/client/Assets/Editor/Config/DisplayKey/` 和 `/scripts/`（pre-commit 钩子要用）。详见 memory `x3-config-export-no-jenkins`。

> 🔴 **2026-10-29 标注（未统一，正文未改）**：本文多处路径仍写老仓 `C:\x3\gdconfig`，按 CLAUDE.md 老仓已禁用、连查询都别去。现行真源 = `C:\x3-project\gdconfig\tsv\`（读用 `git -C C:\x3-project show origin/<分支>:gdconfig/tsv/<表>`）。
> 小改动（几个格子、多分支同一 blob）最快路径 = 取文件到 scratch 的 `tsv/` 子目录 → `tsv_edit.py --repo <scratch> set ...`（断言照常生效）→ `git hash-object -w` + 临时 index `read-tree origin/<分支>` + `update-index` + `commit-tree` 嫁接 → 推 feature 分支 → `gitlab_mr.py create`（配置一律走 MR）。范例：10-29 远航赛活跃度加成清 0 = master !4612 / dev !4613 / df !4614。详见 memory `workflow_x3_multiagent_worktree`「第三条路」。

## 背景（必读）

2026-05-29 X3 导表迁移：**Jenkins「X3导配置」读仓库里提交的 tsv 缓存，不再从 xlsx 现导**。
- **所有非翻译配置改动 → 直接改 `C:\x3\gdconfig\tsv\` 下的 tsv**，不碰 xlsx。
- ⚠️ **绝不对已 tsv-直接改过的表跑 `xlsx_to_tsv.py` 重生成**——xlsx 还是旧的，重生成会把 tsv 改动覆盖回去（尼罗/夏日屏蔽就只在 tsv）。
- xlsx 下周删除，目前仅作备份。
- 详见 memory `reference_x3_tsv_export_migration.md`。

tsv 命名：`tsv/{data下相对目录}/{xlsx文件名}__{Sheet名}.tsv`（顶层 data/ 无子目录前缀）。

## 步骤0：主目录 or worktree（开工第一件事，必跑）

多窗口/多 agent 同机改 X3 配置会踩同一工作区。开工先判**当前分支是否被别人占着没收尾**：
> 注：全局 `PreToolUse` hook（`scripts/x3_config_isolation_gate.py`）会**强制兜底**这步——主仓脏时改主仓配置会被 exit 2 拦下。机制/绕过见 memory `workflow_x3_multiagent_worktree`。

```powershell
cd C:\x3\gdconfig ; git status -sb
```
读首行 + 文件行，按下表决策：

| 工作区状态 | 含义 | 怎么干 |
|---|---|---|
| 干净（无文件行）**且** 无 `[ahead N]` | 没人在改、本地没攒未推送提交 | **直接在主目录 `C:\x3\gdconfig` 干**，走下面 5 步 |
| 有未提交改动 **或** 显示 `[ahead N]` | 已有人/别的窗口在改且没收尾 | **开 worktree 隔离**，本功能改完不碰主目录 |

开 worktree 时（机制/坑/prompt 模板见 memory `workflow_x3_multiagent_worktree.md`）：
```powershell
git worktree add ../gdconfig-<短名> -b feature/<短名> dev_festival
```
**铁律**：之后 `tsv_edit.py` 每条带 `--repo C:\x3\gdconfig-<短名>`；commit/push 都 `cd` 进该 worktree；不碰主目录。漏了 `--repo` 会按默认值静默写回主目录，worktree 白开。
⚠️ `--repo` 是**全局参数，必须放在子命令之前**：`tsv_edit.py --repo C:\x3\gdconfig-<短名> show --file ...`；放在 show/set 之后会报 unrecognized arguments（2026-07-02 实测）。

## 工作流（5 步）

```powershell
# 0. 确认分支（X3 仓库分支敏感）
cd C:\x3\gdconfig ; git branch --show-current

# 1. 定位：打印目标行全字段+索引，确认要改的列号
python <skill>\scripts\tsv_edit.py show --file tsv/Pack__ChainPack.tsv --id 647

# 2. 安全改 tsv（断言旧值，命中数校验，保 LF，dry-run 先看）
python <skill>\scripts\tsv_edit.py set --file tsv/Pack__ChainPack.tsv --id 647 --col 2 --old 1 --new 0 --dry-run
python <skill>\scripts\tsv_edit.py set --file tsv/Pack__ChainPack.tsv --id 647 --col 2 --old 1 --new 0

# 3. 看 diff 确认只动了该动的（行级 diff = LF 没坏）
git diff

# 4. 提交（commit msg 用 X3NEW-/X3- 前缀）+ push
git add tsv/<改过的文件...> ; git commit -m "X3NEW-xxx ..." ; git push origin <branch>

# 5. 触发导表 + 自动验证（替代裸 jolt_export.py）
#    ☠ 配置仓单独开的 feature 分支必带 --code-branch <客户端仓存在的分支>（如 dev_festival/qa），否则 job 后半段
#      `client remote branch does not exist` FAILURE（09-04/09-07 两次实撞）；120 秒内重触发要在末尾加 `force=true`（裸 `force` 会被 jolt 当无效参数忽略）
python <skill>\scripts\jolt_verify.py <branch> [--code-branch dev_festival] [force=true]
```

`<skill>` = `C:\Users\linkang\.claude\skills\x3-config-export`

## 换皮档案（批量 / 多活动换皮时必建，换人不丢信息）

> ★ **换皮/克隆活动开工前，先过一遍 `C:\ADHD_agent\.cursor\x3-config-library\must-check.md`（X3 克隆换皮正序自查清单）**——2026 世界杯/夏日/深海三节日 30+ 实战坑按环节收编（配置克隆/i18n/美术DK/数值/部署/结算/分支）。本 SKILL 下文的坑条目是"报错倒查"视角；must-check 是"开工正查"视角，两边互补。头号复发坑=c33/c44 展示道具残留（深海撞 4 次）。

多活动 / 整轮换皮开工前，复制模板 `C:\ADHD_agent\KB\换皮档案\_模板_换皮档案.md` 到
`C:\ADHD_agent\KB\换皮档案\X3\{日期}.md`，按活动模块分节。三步铁律：

1. **开工先读** — 接手 / 新会话第一件事读本轮档案：进度到哪、已知坑、改了哪些 tsv、列号定位。
2. **随手回写** — 定位的列号、改动、状态、踩到 BUG（如 depend_checks 失败），立刻写回档案。
3. **收工更新** — 更新各模块进度 + BUG 解决情况。

**索引 + 改BUG 背景**：开工时在 `C:\ADHD_agent\KB\换皮档案\索引.md` 登记本轮（状态 🔄进行中），收工改 ✅已完结。中途单独派改 BUG 的 agent，**必须把本轮档案路径给它当背景**；BUG 修完回写本档案。

> 单条改动（如屏蔽单个礼包）不必建；多活动 / 整轮换皮才建。
> 发现通用规律 → 同时回写对应 memory（本档案只留本轮特有信息）。

## 工具

### tsv_edit.py — 安全改 tsv
- `show  --file <tsv> --id <行ID> [--max 32]` 打印字段+索引，定位列号
- `set   --file <tsv> --id <ID或逗号列表> --col <N> --old <旧> --new <新> [--dry-run]`
  ☠ **`--col` / `clonerow --set` 的列号一律是 0-indexed**（`--col 0`=第1列）。show 命令打印的 `[0][1][2]...`
  就是可直接用的下标，**照它传，别按表头 1-indexed 的列号传**——传错不会报错，只会静默写进相邻列
  （2026-09-09 弹珠锚点包实证：按 1-indexed 传 `--set 2=组号`，结果把 ItemType 的 `1` 冲成了组号）。
  ⇒ **每次 clonerow/set 都先 `--dry-run` 看一眼落位再真跑。**
  改前断言每行该列==旧值，命中ID数必须等于传入数，否则不写盘
- `remove --file <tsv> --id <行ID> --cols 49,50 --ids 210917,210918,210919 [--dry-run]`
  从管道列表 `a|b|c` 里移除若干ID，每列实删数必须等于ID数
- `add    --file <tsv> --id <行ID> --cols 49,50 --ids 210917,210918,210919 --after 210921 [--dry-run]`
  往管道列表锚点ID后插入（`remove` 逆操作，解屏蔽/恢复用）；断言锚点存在、ID未重复
- `clonerow --file <tsv> --from <模板行首列值> --new-id <新首列值> [--after <锚点行>] --set <列号>=<值> [--set ...] [--dry-run]`
  **克隆一整行 → 改指定列 → 插在锚点行之后**（新增活动/礼包/奖励组；2026-09-01 周年每日礼包 W2/W4 固化）。
  替代「新增整行就现写一次性脚本」，替你挡三件事：①新行列数与模板行严格一致（pad 多/少都会导表报错或 gate mismatch）
  ②纯物理行插入、**不经 csv.writer 回写**（writer 会把 tsv 里的裸引号重新转义污染无关行，Text 表实测踩过）
  ③写前断言模板行/锚点行各恰好命中 1 行、新 ID 未被占用、`--set` 列号不越界。
  例：`clonerow --file tsv/Pack__Pack.tsv --from 800015 --new-id 800025 --after 800024 --set 2=周年每日礼包W2-第1日 --set 13=40523`
  首列不是 ID 的表（如 Reward 的 col1=RewardID）照样能用，把组号/道具/数量都用 `--set` 覆盖即可。
- `delrow --file <tsv> --id 133403,133413 [--dry-run]`
  整行删除（下架兑换条目等，2026-07-21 尼罗删圣甲虫实操固化）；断言每个ID恰好命中1行
- 默认 repo `C:\x3\gdconfig`；--file 相对该目录；写盘保 LF（不被 Windows 翻 CRLF）

### tsv_delrows.py — 批量删行（下线功能/清活动配置用，2026-07-30 限时抢购清配置固化）
- `--ids 211101-211108 --expect 8`（按 col0，支持数字范围）/ `--col 1 --ids ...`（按任意列，如 Reward 的 RewardID 组）/ `--prefix TXT_Xxx_,Text_ErrCodeXxx --expect 15`（按 i18n key 前缀）/ `--all-data --header 6`
- 比 `tsv_edit.py delrow` 强的两点：①**多行 cell 安全**（csv line_num 算逻辑行的物理行区间整段删；delrow 按物理行首字段匹配，跨行 cell 只删掉第一行）②**其余字节零改动**（绝不用 csv.writer 回写——writer 会把 tsv 里的裸引号重新转义污染无关行，Text__Text.tsv 土耳其语 cell 实测踩过）
- 断言优先：命中数 != `--expect` 直接退出不写盘；配 `--dry-run` 先看。删完必查 `git diff --numstat` 应为纯 `0 <N>`（有 insertion = 污染了别的行）
- ⚠️**整表下线别留空 tsv**：导表硬禁只有表头没数据行的表（`PythonWriter.py` X3NEW-20）→ 该表直接 `git rm`，`def/*_def.py` 留着当 schema 存档；恢复=`git checkout <建表commit> -- tsv/<表>__*.tsv`

### actv_lookup.py — 活动配置速查（「查一下XX活动配置/actvonline是啥」先用它，别现场 grep）
- `python <skill>\scripts\actv_lookup.py 102993`：按 ID 查 ActvOnline 行，全部非空字段带列号+字段名+中文名打印，并**自动跟一层外键**（TimeCycle 触发方式/时长、ActvGroup 入口、Reward 组内容、悬空引用直接标出）
- `python <skill>\scripts\actv_lookup.py 酒馆`：按关键词搜（备注/活动名/任意单元格）
- `--table Pack` 查其他表；`--repo <worktree路径>` worktree 下查；`--no-follow` 只看本行
- Reward 自动按 col1(RewardID) 匹配（col0 是 seq，防拿错行）

### jolt_verify.py — 触发导表 + 验证
- ☠**2026-11-02：jolt.exe 的 `excel` 绑定已被删**（报「触发失败: 任务不存在: excel」，`list` 只剩打包绑定，`run X3导配置` 返回 HTTP 400）⇒ 修好前：本地 `ExportTable.py`（sparse worktree 只检出 gdconfig）验证 + 让用户在 Jenkins 手动触发 X3导配置；df 合并不会自动入队。
- `python jolt_verify.py <branch>`：jolt 触发 → 轮询队列拿 build 号 → 轮询构建 → 报 SUCCESS/FAILURE + 分支 + 结尾行
- 退出码 0=SUCCESS / 2=FAILURE / 3=超时或已有构建在跑 / 1=异常
- 🆕**同时校验「bytes 有没有真推到 client 仓」**（2026-09-10 加）：SUCCESS 时抓 console 里的 `<sha>..<sha> HEAD -> <分支>` + LFS 上传行当收据。☠**构建 SUCCESS ≠ bytes 到位**——导完 bytes 后还有 `git commit → git lfs push → git push` 一段，那段挂了照样可能 SUCCESS（2026-09-09 月影华裳就 SUCCESS 但 dev_festival 缺产物、只能手动补提交）。报 `🔴 没找到推送行` 就去 `git log origin/<code_branch> -3 -- client/Assets/Res/Config/ProtoGen` 核。
- 推论：**只改 gdconfig tsv 不需要提客户端 MR**，这段 push 是 robot(`c6robot`) 直推同名分支的；只有手改 client 仓文件(PNG/DK/prefab/代码)或 client 仓分支间同步才要人提 MR。详见 memory `reference_x3_tsv_export_migration`。
- 输出 `触发失败: 任务已在/正在执行` 时退回查 lastBuild（不算错误，已有构建会带上你的提交）
- 「已加入队列排队+`等待 build 号超时`」退 exit 3 ≠ 失败也≠必然会跑：**队列项不保证成活**（2026-07-02 实测：77286 排上队后始终没变成 build，疑被 dedup/取消）。确认法=直查 Jenkins API `job/X3%E5%AF%BC%E9%85%8D%E7%BD%AE/api/json?tree=builds[number,result,building,actions[parameters[name,value]]]` 看该分支有没有**晚于你 push 时间**的 build；没有就再触发一次。构建取的是**build 启动时刻**的分支 tip（多笔连推只需最后一轮覆盖验证）

## 列位置速查表（本会话已验证）

### 屏蔽 / 下架礼包（启用标志 1→0 + 从累充活动移除）
| 表 | 行 | 列 | 改动 |
|----|----|----|----|
| `Pack__ChainPack.tsv` | 阶梯礼包链ID（如647夏日/648尼罗） | field[2] | `1`→`0` |
| `Pack__Pack.tsv` | 各档礼包ID（如210917/918/919） | field[12] | `1`→`0` |
| `Pack__PackTypeInfo.tsv` | 代表礼包ID（首档，如210917） | field[1] | `1`→`0` |
| `ActvOnline__ActvOnline.tsv` | 累充活动ID（如100595夏日/100594尼罗） | field[49]=Pack列；若 field[50] 也含则一并 | 移除礼包ID |

- field[49] 是表头定义的 `Pack`(int[]) 列；field[50] 无表头名但同为礼包ID列表，**有的活动两列都含礼包、有的只 field[49]**——先 `show` 看哪几列含目标ID再 remove。
- ActvOnline 行名可能是历史复用名（如夏日累充行名叫"26情人节-累充"），**按 TimeCycle 值/含的礼包ID判断，不认名字**（见 memory `feedback_x3_timecycle_name_legacy`）。

### 解屏蔽 / 上架礼包（屏蔽的逆操作，对称反转）
1. ChainPack/Pack/PackTypeInfo 启用标志 `0→1`（`set` 同上，old/new 反过来）
2. ActvOnline 累充把礼包ID **加回原位**：`tsv_edit.py add ... --after <原前一个ID>`（先 `show` 看屏蔽前的邻居ID确定锚点）

### ⚠️ depend_checks 依赖规则（导表会强校验）
**ActvOnline 活动引用的 ChainPack 必须是启用状态**，否则导表报：
`Exception: data_name: ChainPack, depend_keys: {647} not existed`。
- 推论：屏蔽某 ChainPack 时，**任何引用它的 ActvOnline 活动行也必须一并删/停**，否则导表失败。
- 反之解屏蔽时只要把 ChainPack 启用回来，依赖即成立。
- 2026-05-29 踩坑：port 了引用 ChainPack 647 的 ActvOnline 106101，但 647 仍屏蔽 → 导表 FAILURE(#352)；解开 647 后 #353 SUCCESS。

### 其他表
列位置因表而异，**一律先 `tsv_edit.py show` 确认列号再 set**，别凭记忆。常用表参见 memory `reference_x3_score_activity` / `reference_config_library`。

### 新增整行（2026-06-12 世界杯竞猜实操沉淀）
- **用 `tsv_edit.py clonerow`**（2026-09-01 起，见上「工具」段），别再现写追加脚本——它保证新行列数=模板行、LF 写盘、写前断言 ID 未占用。仍要**先全表 + 跨分支预查新 ID 占用**（`x3_id_crossbranch_check.py`，dev 与 dev_festival 两个分支都空才算空）。
- **Pack.Price 列(field[7])填 PackPrice 档位 id**（105=$4.99/107=$9.99/111=$19.99/116=$49.99），不是美元数；field[6]=美元备注列；Content(field[13])=Reward 组 id。
- **免费包无先例**：全表无 GemPrice=0 行；UseGem 不在任何 tsv（导表推导字段）——免费领取型先配 GemPrice=1 钻占位，零价支持找程序确认。
- **pre-commit gate 实操**：只改 tsv 直接 commit 会被本地 gate 拦。流程=①工作区无关 unstaged 改动先 `git stash push -- <文件>`（否则拒 auto-sync）②`python scripts/sync_xlsx_tsv.py --from-tsv --files tsv/<改过的>.tsv` 补 xlsx ③tsv+xlsx 一起 commit，gate 逐格 identical 即过（一次过，不会 rc=24 二次触发）。
- TimeCycle 活动行模板：TriggerType=5(部署起算)+StartTime=00:00:00+DurationType=1+Duration=29d23h59m59s。
  - ★**TriggerType=5 仅限「触发式玩家活动」**(2026-06-16 世界杯累充/BP/签到踩坑)：导表 PostProcessData.py:1737-1751=若 TC.TriggerType==5,则活动**必须**是触发式玩家活动(item.TriggerType≠0 且在 PlayerActivityIds),否则报 `ActvOnline配置错误...TriggerType不能是0`。竞猜(进度礼包ActvType,GIFT_TRIGGER_ACTIVITY_TYPES={29})本是触发式所以能用 5;**普通节日活动(累充5/BP22/签到14/开箱15 等)克隆配 TC 要套复用源同类 TriggerType(1绝对/2开服相对/3注册相对),别套竞猜的5**。TimeCycle 列:idx4=TriggerType / idx5=StartTime(绝对要完整 `YYYY-MM-DD HH:MM:SS`) / idx7=Duration(`Nd23h59m59s`,签到 ActvType14 还要求 Duration≥签到天数)。
- ActvPack.FinalReward 别填 0/空（依赖校验风险），指向低价值真实 Reward 组兜底。

### 整套活动换皮 + 节日入口 ActvGroup + sync坑（2026-06-16 世界杯累充/BP/签到）
- **节日「单独入口」= `ActvOnline__ActvGroup` 表新建一行**（非普通活动列表/非酒馆）：col1=ID col3=TXT入口名(自动key `TXT_ActvGroup_MainEntranceName_{id}`) col4=DK入口图标(HUD主按钮) col5=排序(节日97/想靠前用98) col6-11=顶/底边框·退出钮·亮/暗页签·mask。**无专属chrome就克隆组101(通用cm套:DK_img_cm_bg_1/2 + cm_anniu_return + gift_btn_1/2 + Activity_bg)**。节日组ID排到138,新世界杯=139。
- **活动归入口=纯靠 ActvOnline.col38(=ActvGroup ID)**；ActvGroupSchedule=通用主子活动绑定表(主活动开→子活动自动同窗开,不挑ActvType,航海/入侵/KVK/30留/马戏拼图/寻宝门票阶梯都在用,三机制对比见 memory reference_x3_timecycle);普通节日累充/BP/签到归组入口仍只靠col38不用它。改 col38 即把活动从普通列表移进该入口。
- **复用源精确列**：[4]短ID [5]ActvType [7]**TimeCycle** [17]MailID [21]ActvIcon(HUD) [22]ActvImg(背景) [33]展示道具 [38]ActvGroup [49]RechargePointPackWhitelist(累充白名单)。
- **三模块联动表**：累充(type5)=ActvTask(TT=902,CID/P1=短ID,阈值)+Reward(同号RewardID,换item即换道具)+[49]白名单；签到(type14)=ActvLogin(col1=CID,col2=day,col7=实际奖励RewardID,col8=补签钻石);BP(type22)=ActvBattlePassScore.BattlePassScore([5]→等级组)+BattlePassScoreReward(组内每级「积分需求」列=改积分处,免/高/至尊三轨各指一个RewardID)。**BP走BattlePassScore不是ActvScore→天然不进酒馆**。
- ★**BP/积分活动「奖励组跨节日共享RewardID」坑**(2026-06-16世界杯BP实操):克隆某节日BP的等级组后,新组的免/高/至尊轨仍指向**原节日的同一批RewardID**(如世界杯组140克隆元旦组132,两组都指4028xxx)→**直接改这些Reward行=连原节日BP一起改!** 改奖励必须先**克隆出专属Reward块**(新RewardID,如+71000到空闲段4099xxx),按需换道具/其余照抄,再把新等级组的轨道指针(BattlePassScoreReward idx4/5/6)指到新块,原节日组不动。同理任何"克隆复用源后要改其引用的子表"都先确认该子表ID是否被复用源共享。
- ★**ActvBattlePassScore.xlsx 同步坑（openpyxl写崩）**：BattlePassScore sheet 是 16384列(XFD)病态宽表，且 Excel Table `table1` 的 ref 被写坏成 `6:42`(缺列字母)→ `sync_xlsx_tsv.py --from-tsv`(openpyxl full-load写路径) 报 `Value does not match pattern`(read_only能读、写不行)。**修=zip里改 table1 ref `6:42`→`A6:G42`**(table只是样式元数据不影响导表)，之后 openpyxl 正常 sync。脚本见换皮档案 `KB\换皮档案\X3\20260616_世界杯累充BP签到.md`。
- ★克隆超宽行(16384列)按**源行精确字段数**写,别 pad 到猜测宽;gate 比对会 trim 尾部空列(16384 vs 实际7列能匹配)。

### ★新增「列」（2026-06-15 ActvOnline 加 DKVideo 视频列血泪沉淀，比加行难得多）
> 🆕**tsv-schema-gate 机检层（2026-07-16 实证）**：导配置 job 内置独立门禁，**新列插在已有导出列前面=直接 FAILURE**，报错格式 `[tsv-schema-gate] blocker: tsv/<表>.tsv (added columns inserted before existing exported columns)`+钉钉机器人 t2h99bl 报警（张力 ActvBpFund 加列实证）。修法=新列加表尾或占冗余尾列（下述第2条）。看到导配置 FAILURE 先 grep consoleText 里 `schema-gate`。
给定长表加列三重坑，**每条都卡过导表**，按序解：
1. **DK 资源列靠「注释行(row5)含 DK_」判定 isRes（2026-06-16 实证纠正，比"列名DK_"更准）**：导表 `FieldDef.py:60` = `self.isRes = comment.find("DK_")>=0`——某列是否当 DisplayKey 资源字段，**看它的注释行(xlsx row5/字段名行的上一行)有没有 "DK_" 文本**(如 col48 MainEffect 注释="DK_界面特效")。若某列单元格值以 `DK_` 开头但该列注释漏写 DK_(isRes=False)→`RowObjTransform.py:66-68` 报 `key: <字段名去下划线> not startswith DK_` FAILURE(**报错文案误导**:真意=值是DK_资源但列没被声明为资源字段,不是"值不以DK_开头")。**修=给该列注释行补含 DK_ 的中文注释**(如"DK_视频")。⚠️注意区分:**注释行(row5)** 决定 isRes ≠ 字段名行(field name 仍建议 DK_ 前缀,codegen 去下划线→C#属性如 DKVideo 对上 cfg.DKVideo)。两者都要对。
2. **xlsx 模板列宽 ≠ tsv 列数 → gate 死结**：很多老表的 .xlsx **物理列宽远超 tsv 有效列**（如 ActvOnline.xlsx 有 101 列、tsv 仅 51）。append 新列(第52)→`sync --from-tsv` 反复把 xlsx 撑回 101 列→gate 在首个空列(col53)`tsv "" vs xlsx null` 永远 mismatch=1，删了又弹回，死循环；本地/Jenkins gate(rc=21) 都拒。**解法=别 append，占用「字段名行无名、row1(cs)/row2(类型)标记也空 的冗余尾列」**(proto 不读它)→全表列数不变→gate mismatch=0 直接过。先 `awk 'NR==1/2/99{print 末列}'` 确认该尾列在 cs/类型行确实无标记=proto 不生效，再覆盖。
3a. 🆕**CS1061 报 CActv*Cfg 缺字段的判读顺序（2026-07-17 张力集结基金实证）**：先查**配置表头有没有该列**——有=proto 生成类滞后，跑 GenCSharp.py 重生成即修；**没有=代码引用「幽灵列」**（典型成因：queue友被 schema-gate 打回后撤了配置列、但服务端+客户端代码没同步撤，靠旧生成类蒙混编译——任何人重生成 proto 即全组编译炸，双端一起）→找提交人修代码/补列，自己只打**本地不提交**占位补丁绕过。GenCSharp 需 `local.json`（copy local.json.temp 改 client_path=本机 client 路径）。
3. **proto 字段要客户端补**：tsv 加了列、客户端代码引用 `cfg.NewField` ≠ proto 已生成该字段。proto 类(如 ActvOnline.cs)字段是**按列位置生成**的——加列后客户端须在 proto/schema 定义里把**对应位置**的字段补上并重跑生成器，否则 `cfg.NewField` 编译/运行读不到。这步配置侧做不了，必须客户端同步。
- ⚠️**判某尾列是不是"冗余可覆盖"**：看 row1(cs标记行)/row2(类型行)在该列**是否有标记**——空=proto 不读=可覆盖；有标记(如位50 RechargePointPackWhitelist 的 cs/int[])=有效字段**绝不能动**（位50 是累充白名单，覆盖=线上事故）。数据行某列有值≠该列有效（可能是历史脏数据/数组溢出残留）。
- **★配置表文本列机制（2026-06-13 实证）**：文本列（Pack.Name/Desc、ActvOnline.ActvName/ActvDesc 等"TXT_"注释列）**单元格内容不进客户端**——proto 运行时写死拼 `TXT_{表}_{字段}_{行ID}`（如 TXT_Pack_Name_891101，见 CfgProtoTextEx.cs）去 i18n bytes 查。所以：①单元格填中文原文（仅供翻译扫描器用）②**新行文本要显示=把自动 key 直接写进 Text 表**（tsv/i18n/Text__Text.tsv，27列，key|AI|key|cn|en|...10语种，行尾 pad 空到27列）③别把自定义 key 填进单元格（白填，运行时根本不读）。代码里 LocalizationMgr.Get 直引的自定义 key 才需要自定义命名。EN 客户端文本空白=该自动 key 的 en 列没值。

## ★openpyxl 重存 xlsx 污染公式/列结构 → mismatch 阻塞导表（2026-06-16 世界杯兑换+纪念卡踩坑）
- **现象**：`ExportTable.py` 启动即 `RuntimeError: XLSX/TSV are not synchronized; abort export`（它有 `verify_xlsx_tsv_before_export` 预检，mismatch≠0 直接 abort）；`sync_xlsx_tsv.py --check` 报 mismatch=N。**数据没错(tsv 都对)，是 xlsx 二进制被 openpyxl 重写后跟 tsv 对不齐**。
- **根因**：gate/`--check` 读的是 xlsx 单元格的**公式串**(非 data_only)。① **含公式的表**(如 MemorialCard.xlsx 有 1232 公式,Id列=`Group*1000+Level`)：正常 xlsx 存的是**静态值**(=tsv 值),被 openpyxl(sync_xlsx_tsv / 别的脚本)重存后**公式缓存丢失/变回公式串** → 公式串 ≠ tsv 值 → mismatch。② **无公式表**：openpyxl 重存改尾列空 cell 表示(`''` vs `None`/列宽)→结构 mismatch。
- **修**(不能再用 openpyxl sync 硬怼,越修越乱)：
  - 含公式表：让公式列变回**静态值**=tsv 值 → ⓐ Excel 打开→选公式列→复制→选择性粘贴「仅值」→存；或 ⓑ `scripts/tsv_to_xlsx.py`(XML 手术,不经 openpyxl,不碰其他公式)从 tsv 写值；或 ⓒ `sync_xlsx_tsv.py --from-tsv --files <该xlsx全部子页签tsv>`(写值,**子页签必须带齐**否则漏的页被清空)。
  - 列结构乱：从 HEAD `git checkout -- data/X.xlsx` 还原干净 xlsx,再用 tsv_to_xlsx 只塞改动行(别用 openpyxl 全表重存)。
- **预防**：改含公式的表(MemorialCard/带计算列的)优先 `tsv_to_xlsx.py`(XML手术) 或直接 Excel,**避免 openpyxl 全表重存**。多 agent 同一工作区时,别人重存过的 xlsx 也可能带进这种污染。

## ActvOnline 导表按 ActvType 的硬校验（2026-06-16 大富翁踩坑，校验代码在 `Tools/table_exporter/PostProcessData.py:deal_actv_online_data` + `def/actvonline_def.py`）
新建/换皮活动导表报 `ActvOnline配置错误：活动ID:X ...` 多半是这几条按 ActvType 的硬规则没满足：
- **MailID 必须=101109**（部分 ActvType，如 28 航海/大富翁）：`actvonline_def.py:248` GENERAL_MAIL_ID=101109，到期补领邮件硬绑。报 `邮件ID必须为101109`→ 改 col17(idx17 MailID)=101109。
- **TimeController(idx7) 不能为 0**（PostProcessData.py:~1765）：除非 ActvType 在 `SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE`(集合在 ~1643) 或 id 在 kvkSeason/ScheduleActvIDS。报 `时间控制器ID:0 不能是0`→ 要么绑个 TC，要么把该 ActvType 加进 SKIP 集（如大富翁 ActvType_VOYAGE=28 成就礼包版靠成就触发无需 TC，2026-06-16 加入）。
  - ★**同一条检查还有一份按 ID 的白名单：`SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS`（PostProcessData.py:1692）**＝`{101831, 101833-101836, 102995, 102996, 103902}`，注释「节日活动由 iGame 部署，TC=0」。**克隆一个 TC=0 的节日活动时，只复制配置行必炸**（2026-09-01 周年每日礼包 W2/W4 实证：克隆 102995 → `活动ID:102997 时间控制器ID:0 不能是0`）。⇒ 克隆前先 grep 复用源 ID 在不在这两个集合里；在按 ID 那个集合里的，新 ID 必须一起加进去（这行改的是 gdconfig 仓自己的 `Tools/`，随配置一起提交、一起进 MR）。
  - ⚠️**ActvType=64 世界杯竞猜（76个）**：故意 `TimeCycle=0`（走 iGame/外部控时），但 dev_festival 的 SKIP 集**没含 64** → 本地导表和 Jenkins 都报 `活动ID:102911 时间控制器ID:0 不能是0`（commit 4291166 作者只验了 FK/depend，漏了这条 PostProcess 校验）。修法=给 SKIP 集加 `ACTV_TYPE_WORLD_CUP_GUESS = 64`（2026-06-18 实测，应正式补进导表工具）。
- **TC.TriggerType=5 → 活动必须是触发式玩家活动**(item.TriggerType≠0)；非触发式节日活动(累充/BP/签到/开箱)别套竞猜的 TriggerType=5（见上「TriggerType=5 仅限触发式玩家活动」）。
- 校验是**纯本地可复现**：`cd Tools/table_exporter && python ExportTable.py`（bat 有 pause 卡非交互，直接跑 py），全跑通=尾部 `protoc 成功 + generate localization bytes success + MD5`，零 Exception。改配置/排导表错先本地跑这个，比等 Jenkins 快。

## ★本地导表 → 导入本地服（不走 jolt/Jenkins，2026-06-18 实测）
- **纯校验/转换**：`python ExportTable.py`（上条）→ 产出 `gdconfig/temp_dev/ProtoGen/*.bytes`。**仅 Python，不要 .NET**。
- **连带生成客户端 C# proto**：`python GenCSharp.py`（=`export_table_and_cp_to_client.bat`）调 `protogen-csharp/win/TableProtoGen.exe`，其 `runtimeconfig.json` 写死 **net6.0**。机器只有 .NET 8 会报「找不到 6.0 运行时」→ `winget install Microsoft.DotNet.SDK.6`（含 6.0.x 运行时）。另需 `table_exporter/local.json`（从 `local.json.temp` 复制改 `client_path`）。
- **导入运行中的本地服**（temp_dev 本地服不读它，本地服读 `client/Assets/Res/Config/ProtoGen`，由 `server/Resource/.../ProtoGen` 软链）：① `cp -r temp_dev/ProtoGen/* C:/x3-project/client/Assets/Res/Config/ProtoGen/` ② `python ~/x3_gm.py "!gm ReloadGameServer"`（热更，不掉玩家）。验证日志 `ReloadTable finished, N tables reloaded` + `[Notify]reload[N] success` 且无 `InvalidProtocolBufferException`（有=schema 变了须停服重编 Hotfix）。详见 `reference_x3_tsv_export_migration` + `reference_x3_local_server_truth`。

## i18n 翻译例外

翻译文本（`tsv/i18n/Text__Text.tsv`）涉及扫描/翻译工具链，仍可走 xlsx：改 `data/i18n/Text.xlsx` → `python C:\x3\gdconfig\scripts\xlsx_to_tsv.py --files data/i18n/Text.xlsx` 重生成 → 提交 tsv。或直接改 tsv 的语言列（状态列改 `AI`）。详见 `reference_x3_i18n_workflow`。

## 安全红线
1. **不碰 xlsx**（非翻译场景）；**不对已 tsv-改过的表重生成 tsv**。
2. 改前 `git branch --show-current` 确认分支。
3. `set` 用断言、`remove` 用计数校验；先 `--dry-run`。
4. push 可能被拒（多人并行）→ `git fetch` 比对，若与远端 blob 逐字节相同直接 `git reset --hard origin/<branch>` 丢重复提交。
5. 改完必须 `jolt_verify.py` 确认 SUCCESS，别只触发不看结果。
