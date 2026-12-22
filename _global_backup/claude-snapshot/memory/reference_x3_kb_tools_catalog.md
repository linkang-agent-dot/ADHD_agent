---
name: reference-x3-kb-tools-catalog
description: "X3配置通用小工具全目录（KB\\方法论\tools\\）——每个工具的用途/触发时机/☠坑，从 MEMORY.md 索引拆出"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4b567d8c-e6f8-4f82-a8a3-5cf2d4bbe986
  modified: 2026-11-12T11:42:02.604Z
---

# X3 配置通用小工具目录（`KB\方法论	ools\`）

> 从 MEMORY.md 索引巨型行拆出（2026-08-31）。新工具往这加，索引只加工具名。

- `case_board.py`(**在途案子状态板**:`html`生成看板到`KB\产出-工具与可视化\案子状态板\`·`stats`打印等你拍板/超7天没动·`archive`把✅待归档块移进闭环索引(周五周报任务自动跑);真源=memory `project_case_board.md`,按`### 案子`+`- 状态:`等字段解析,别改字段名;2026-10-26建;10-29 html 改成功能台账版式(范本 demo x3-story-ledger:统计卡+待办分组+吸顶多维筛选+可展开表格+每案「复制任务」prompt;「卡在」按段首关键词归类,不再子串含「用户」就算等用户)) · `case_board_monitor.py`(**看板半天自动巡检**:实查MR+无头claude判✅完成/⏸暂时放下/卡点更新→写回看板+刷HTML;计划任务ClaudeCaseBoardMonitor 09:30/14:30;☠drop的14天阈值代码卡死,模型会数错天数;证据=MR实查+入口文档新内容+本人git提交;用opus;2026-10-29建) · `case_board.py mark --done/--drop/--doing k1,k2`(看板网页勾选生成;key=行data-k或标题子串)
- `greenscreen_check.py`(**视频/图抠背景前必跑**:验源片是不是真绿幕·判据饱和≥80%+色相绿蓝带;不合格=色键必废、AI抠像必把薄纱光效压成实心)
- `grfal_tools_dump.py`(**查GRFal有没有某工具/收哪些参数一律先跑它**;`--audit-docs`扫技能文档的--tool/--file跟线上对账,已抓出remove_background/upscale/video_compression三处坏参数;☠只有generate_image系用reference_images,其余一律image_paths:线上154个,本地tool_catalog.md只记53且参数过期,`--list-tools`是硬编码死列表;`--missing`/`--grep`/打schema;拿enum用非法值逼错误消息)
- `x3_dk_registry_check.py`(查DK两处注册**并校验资源实体**:objPath文件真在不在+guid能否反查.meta·⚠️Display key不带DK_前缀否则假阴性·☠只数key会放过「注册全绿但运行时加载不到」的死链)
- `x3_local_actv_status.py`(**本地服批量查「这批 cfg 开没开」**:走 Roslyn 控制台 `ModuleHelper.GetModule<ActivityMgr>().GetServerActivityByCfgId()` 读**服务端内存**,出开始/结束(UTC)+实例ID+在跑/未开/已结束·补上了「没有列当前活动 GM」的缺口·开活动前查一次开完再查一次·☠控制台一次一条命令⇒逐个起进程,15个cfg要跑2-3分钟属正常·配套坑见 R:x3_local_server_truth) · **2026-09-23 默认已切 x3-project**（默认 GM 客户端改为同目录 KB 版 `x3_gm.py`，目标服必须显式 `--sid`/`--port`/`X3_SID`，不再默认 `~/x3_gm.py` 私有副本）
- `x3_tsv_cols.py`(**查「某表第几列是什么字段」先跑它**，别再手写解析:csv-aware 读表头块[X3 tsv 表头里有跨行 cell，裸 split 会散架]·表头结构=L4中文名/L5英文字段名/数据从L6起，i18n/Text__Text 例外用 `--header 4`·`--ref origin/dev_festival` 直接读远端真源[⚠️在仓根 git show，`git -C gdconfig` 读到的是老仓]·`--grep Price` 只看相关列·内置 stdout UTF-8 防 GBK 崩) · **2026-09-23 默认已切 x3-project**·`x3_tsv_cols`（仓根过 `x3_repo_root.resolve`，传 x3-project\gdconfig 也安全）
- `x3_tsv_rowdiff.py`(**「本地 tsv 改了一大堆还要不要」先跑它**:工作区 tsv vs 任意 git ref,按第一列 ID 出本地独有/远端独有/同ID内容不同三态·☠**光看 `git diff` 行数会得出相反结论**:Reward 表报 8961+/8962- 看着像大块未提活,行级一比实际是远端**重编号**后的同内容+远端另有351行本地没⇒本地是旧快照可丢·判法详见 W:repo_dirty_triage)
- `x3_id_freescan.py`(任意tsv任意列的ID段位空闲扫描) · **2026-09-23 默认已切 x3-project**（新增命令行 `--table --col --range lo-hi [--need] [--repo]`；只读磁盘，判空闲仍要跨分支用 crossbranch 复核）
- `x3_id_crossbranch_check.py`(⚠️**判ID空闲必须dev+dev_festival+qa三查**(09-24 默认已加 qa:漏 qa 撞过号,见 F:id_collision_yield_to_earlier),dev会往回合并;基线过期救法=reset重放不是merge) · **2026-09-23 默认已切 x3-project**（REPO 默认 C:\x3-project，新增 `--repo`；spec 路径写 `gdconfig/tsv/X`、`tsv/X`、裸表名都行）
- `x3_repo_root.py`(**2026-09-23 新增·读 X3 tsv 的共用仓根判定**:`resolve(repo)`=git 用仓根〔传 x3-project\gdconfig 自动回退仓根,因为它是老仓嵌套 checkout〕·`gdconfig_dir(repo)`=读磁盘用·`TSV='gdconfig/tsv/'`·老仓 C:\x3\gdconfig 与 gdcfg-* 一律 exit2 拒绝;新工具读 tsv 先 import 它别再手写路径)
- `x3_mr_conflict_check.py`(本地实算 MR 有没有冲突·判据看 merge-tree 输出行数不看 exit code) · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project、`--project` 默认 x3，不用再每次显式传）
- `x3_find_referrers.py`(全表反查「谁引用了这个 ID」·读磁盘) · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project，老仓拒绝）
- `x3_img_compare.py`(**AI出图/EDIT改图验收固定跑它**:ref放第一个+N个候选,等高并排;`--box l,t,r,b`用**0~1相对坐标**切局部放大,可给多个+`--labels`;相对坐标⇒同一个box在941×1672和1888×3344上切的是同一块内容,不用手算像素·☠验收判据是「新旧并排比,除要改的那处找不出第二处差异」,**整图目检抓不到细节漂移**(獠牙画没画/鞋跟粗细/手指崩没崩/道具凭空多出),必须切局部;只读不改源文件;`--no-full`只要局部)
- `art_spec_check.py`(AI出图落客户端前:比例对≠尺寸对·比例不对不能硬塞;并出「投放尺寸↔缩半」并排图看细节留存)
- `x3_dk_audit.py`(**「界面显示成别的活动的图」先跑它**:一条命令查图/注册/白名单三层·⚠️X3的DK目录是`Assets/Editor/Config/`不是X2的`Assets/P2/`) · **2026-09-23 默认已切 x3-project**（X3_TSV 默认 C:\x3-project\gdconfig\tsv，指老仓直接拒绝）
- `x3_merge_reward_group_resolve.py`(**合并 Reward 时无条件跑它**(2026-09-08教训:driver 也会**静默**拼缝合怪、不报冲突;丢行审计里「没落进结果但整组没消失」=缝合怪签名):按业务主键RewardID**整组**裁决,不按col0行号·一侧改另一侧没改→整组取改的那侧含重编号,双方都改→列进「需人工」交§0判·☠行级删/留会拼出缝合怪组→导表报`rewardID:X ID不连续`·内建csv-aware[Reward/Text有跨行cell,裸切`
`会丢续行→引号变奇数→导表报`field larger than field limit`且**指向无辜的下一张表**]+引号奇偶断言+连号自检,断号拒绝写盘·2026-09-08 一次修好4个MR零选边)
- `x3_merge_lossaudit.py`(合完必跑的双向丢行审计·☠i18n首列是`|`打包多key已特判，别再手写·🔴**边界：只查「行/组没了」，查不出「行还在但 cell 被串成第三值」**——那类要 `x3_merge_serial_scan.py` 全列比，两个都得跑，只跑丢行会漏掉最严重的一类[26周年10行DropType被串成2/0=奖励永远发不出去,丢行审计全绿]) · **2026-09-23 默认已切 x3-project**（认 `gdconfig/tsv/`，`--repo` 默认 cwd；无配置改动 exit2/前缀不匹配 exit3/rev 错 exit4，不再假绿） · **2026-09-23 默认已切 x3-project**·`x3_merge_serial_scan`（`--repo` 默认 x3-project 不再是 cwd；`--table` 默认 gdconfig/tsv/Reward__Reward.tsv）
- `x3_merge_id_collide.py`(**第三层:ID撞号被替代**·(ours-base)∩(theirs-base)且内容不同=一侧被静默顶掉·前两层都看不出来) · **2026-09-23 默认已切 x3-project**（加 argparse：`[since] [branch] --repo --family`）
- `x3_merge_untouched_rows_check.py`(2026-10-09 新·**合并后终检**:目标分支上我方没改过的行,合并结果须逐字节一致;按col0对齐只报「真变 DF-ROW-CHANGED」和「仅补尾列 PAD-ONLY」,`--fix-pad` 还原;用来区分 `git diff target merged` 里大量 -/+ 的行序挪动假象。参数 `--repo --base --ours --target [--rev HEAD|WORKTREE] [--fix-pad]`;真变>0 exit1)
- `x3_merge_valueaudit.py`(**丢行审计的盲区补丁**:行还在但字段被合并改回旧值·四方比base/ours/theirs/merged·☠报的是「待判定」不是「确认丢失」,双方都改同一字段时选一边是正常的·☠缺列≠改动[行尾空列截断一次造300+假阳性]) · **2026-09-23 默认已切 x3-project**（加 argparse：`<merge…> --repo`；0 张表 exit2）
- `x3_merge_serial_scan.py`(**「合并把值改成两侧都没有的第三值」专扫·给收敛结论**:判据=`ours_before==theirs 且 merged!=ours_before`,只报真串列不像 valueaudit 那样混「待判定」[本案100处里92假阳性/8真];**必须传三个rev+可选`--now`判修没修**,有`--repo`不写死;☠☠**默认全列比,别只比业务列**——2026-09-08 我按(组,道具,数量)三元组审判「零串列」并提了MR,漏掉同批行 DropType/DropPara 被串成`2/0`(应`1/10000`)=权重0随机掉落⇒奖励**永远发不出去**,比数量错严重得多;逐列输出「串了哪列」;🔴串列禁用「重新合并」修,merge-base已前移会被判成单边有意改并覆盖对侧正确值⇒手工改回+单独提交·**两个模式**:①三-rev(`<qa合并前> <对侧> <合并结果> [--now 现态]`)扫串列;②`--rowid-check A B`＝**「某表几百行 diff 慌不慌」一条命令定性**(掐掉col0/尾列后比签名,纯行号漂移→✅零净变化+给行号映射样本;有真内容变化→逐条列出)，实证 MR!625 Reward 452 行=226删+226增全是行号归一、业务零变化,别再手写脚本)
- `x3_worktree_triage.py`(**清 worktree 前一条命令体检全部**:中间态/staged/内容在不在远端三查·**2026-09-08 升级=新增「提交已在远端非主线分支」一档**——原判据只比 dev_festival/qa/dev/master 四条主线,跟 feature 分支的 worktree 一律误判「必须保留」,升级后用 `git log HEAD --not --remotes=origin` 一步排除所有远端分支,**实测两仓各多回收 6 个(含一个 11GB/97931 文件)**·☠做到一半的cherry-pick「独有提交」可能正好是0会被误判可删·☠满屏`D `staged=sparse残骸,在里面git add -A会真提交9.6万个删除·☠**自己手写复核别加 `--no-merges`**:merge commit 也是仅本地成果,过滤掉会把「合好待推的 worktree」误判可删[本次实证]·☠判残骸空不空禁用 `find -maxdepth 1 -type f`[sparse 残骸顶层只有目录,实测顶层1个/全量3911个],验安全用批量 hash-object+cat-file --batch-check,详见 reference_x3_worktree_cleanup) · **2026-09-23 默认已切 x3-project**·`x3_worktree_triage`（默认主仓 C:\x3-project；老仓会被拒——清老仓 worktree 腾盘需另行人工决策）
- `adhd_cold_move.py`(ADHD_agent 冷数据搬 D 盘:git 未跟踪+7天没改+媒体类→`D:\ADHD_agent_冷存\`镜像,`--restore` 按 `_搬运清单.csv` 回搬;☠用户要「搬部分」不要整块搬 .git;2026-10-22 首跑 12.66G)
- `x3_memorialcard_troop_check.py`(**配完新纪念卡必跑**:核卡片兵种属性是否跟随卡面英雄·链=Memory1Dialogue→Dialogue首个非旁白RoleName→Hero.Soldier·☠克隆卡继承源卡PropType=兵种张冠李戴且零报错[26周年6张里至少2张实证错]·☠89张只有5张有剧情能自动核,其余「查不到」≠「通过」) · **2026-09-23 默认已切 x3-project**·`x3_memorialcard_troop_check`（`--repo` 默认 x3-project）
- `x3_clone_group_align.py`(**改玩法数值前必问「全表有几份同构副本」**:把基准组逐行对位刷到N份克隆副本·☠只改一份=其余静默留旧值且表级git log看不出来[26周年四主题大富翁比马戏高3.75倍到实机才发现]·写前按index/type/道具ID/权重四项断言防错位) · **2026-09-23 默认已切 x3-project**·`x3_clone_group_align`（`--file` 写表名/`tsv/X`/`gdconfig/tsv/X` 都行）
- `x3_merge_asset_loss_check.py`(**client 代码仓合完必跑**:①合并结果树==父树=零内容合并`-s ours`②逐父查被吞的实体资源·☠丢行审计只审文本行,对二进制整个消失是盲的;退出码可挂 pre-push)
- `x3_item_drop_map.py`(**动投放前必跑**:给道具ID出全部投放点+渠道·🔴**盲区=只扫 `ActvExchange` 集市，不扫 `Shop__ShopItemCfg`**⇒Shop型兑换店(弹弹乐1661/1662这类)卖的东西在供给汇总里查不到，2026-09-01 周年卡87超发1张即此漏，有Shop店的节日必须手工补这一路或改用 `x3_currency_channel_map.py`·☠六个渠道逐表看必漏·榜奖张数要乘名次数·同组被多Pack引用别重复计数·☠「按道具汇总」列不乘×N处引用[链式礼包6包共用一条Reward行时报24≠真62],判供给看明细逐行乘引用) · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project，读 gdconfig\tsv 磁盘）
- `x3_pack_dump.py`(**反向查:给 Pack ID / Reward 组 ID → 出内容物+折钻+≈$+ROI**,补上原工具只能「道具→找包」的缺口·`pack 2026114-2026117` / `reward 826341-826350` 支持区间·`--item` 顺带算某道具个每美元·复用 x3_pack_rate_compare 的 load/value/UNIT 不另立锚·☠Reward行 itemid在[3]、count在[5]不是[4]·无锚道具单列不静默计0) · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project；带 `--branch` 自动回退仓根+`gdconfig/tsv/` 前缀，不再静默读老仓）
- `x3_sku_item_join.py`(**「含某道具的礼包/通行证在真实流水里排第几」一条命令出表**:配置投放×货架体检SKU流水 join,不用回数仓·☠流水表`sku`名=Pack的「列1/备注」列(idx2)**不是Name列(idx35)**,用Name join命中数是0·☠通行证必须单独走 BPScoreReward→BattlePassScore[5]组→[4]Pack 这条链,只扫Pack.Content会漏掉全部通行证·☠流水两位有效数字四舍五入,能排序不能当精确值外报) · **2026-09-23 默认已切 x3-project**·`x3_sku_item_join`（缓存目录改名 `x3_sku_item_join_cache_x3p`；☠缓存不按分支区分）
- `x3_pack_value_breakdown.py`(**「玩家实际为这个道具付了多少钱」**:摊后$/个=售价×包内价值占比÷数量,名义单价会高估·口径=钻石与VIP点数单列不入占比[钻石在76%的包里把售价兑付满,算进去所有包一个样;VIP锚无纯包背书]·☠**无法定价的道具必须单开一栏别过滤掉**[漏了会低估道具侧,这条是被用户纠正出来的]·`--derive-anchors`重扫全站纯直购包立锚·与x3_pack_rate_compare共用一份UNIT) · **2026-09-23 默认已切 x3-project**·`x3_pack_value_breakdown`（缓存目录改名 `x3_pack_value_cache_x3p` 与老仓缓存隔离；☠缓存只按表名不按分支，换 `--branch` 要手删缓存）
- `trino_q.py`(**Trino 查询小包装**:查询+中文双重编码修复+表格化输出-☠`skills/ai-to-sql/scripts/query_trino.py` 吐的中文是「UTF-8被当GBK读」需 `encode('gbk').decode('utf-8')` 还原,重复手写三次以上才固化;含查 ods_user_asset 拥有人数的性能配方[精确IN不用LIKE/带窄partition_date/别加服段TRY_CAST/超120s走后台])
- `x3_art_brief_1112_gen.py` + `x3_art_brief_1112_data.py`(**美术执行单生成器**:版式沿用9/10月美需-每件=需求/交付/尺寸/避坑四行表+内嵌参考图,只收要美术组做的件;**改单只改 _data.py**,gen 只管排版-图自动从图池取)
- `x3_art_ticket_board_gen.py`(**节日美术单看板生成器**:9-12月四月tab+只看美术组/未完成筛选+每月统计条,单文件自包含可转发-改脚本里 DATA 重跑一条命令刷新,别手改HTML-编号真源=`KB\产出-本地化与美术\X3_9-12月美需缺口盘点_20260904.md`)
- `KB\产出-数值设计\X3_8-10月节日需求\_看板生成器\build_board.py`(**冲刺任务看板生成器**:按日分组任务卡+每卡「复制 prompt」开新窗口执行+勾选进度存 localStorage+按负责人筛选;改脚本 T 列表重跑,别手改 HTML;活动时间表数据在同目录 acts_1010.py(ACTS+SEGS 分段);三周评估/边角清单页签=读同级 md 渲染;复用到下个节日=改 CTX/DAYS/T + 新建 acts 文件)
- `igame_activity_list.py`(**iGame 活动单状态查询**:--ids 15042-15070 或 --kw 周年 [--exclude R2];列 id/cfg/status/窗口;只读;status 码表在文件头;☠报「审批过没过/单开没开」前必跑,别搬旧记录)
- `x3_festival_config_status.py`(**节日配置进度快照**:--group 149 --kw 万圣 [--branch dev_festival --since 日期];列组内已合活动 / 名字含关键字却没挂组的行(漏挂组) / 目标分支开着的MR / 未合进的相关远端分支;只读;用于「排期 vs 实际配置」对照,10-10 万圣首用;⑤段 --stale anniv 列组内仍挂上个节日图的位置=美术待出)
- `x3_text_rows_add.py`(**Text 表安全插文案行**:--repo <wt>/gdconfig --after <锚点key> --rows rows.tsv [--dry-run];物理插行不经 csv.writer;按锚点行实际列数补空(表里 19/27/28 列并存,10-10 实撞);支持 =COPY:<已有key> 整行抄译文;写前断言锚点唯一、新 key 不存在)
- `x3_art_board_imgpool.py`(**看板图池收集器**:把P2图库内嵌base64/美需HTML内嵌图/KB里的png统一抽成360px JPEG缩略落图池,看板自动按`M##__序号__标签.jpg`挂到对应单-加图=丢进图池重跑即可-☠P2图库里图在款名文本**之前**(向前找最近一张),且款名在文件头目录索引里会假命中一次必须按gap<2000过滤)
- `x3_dk_register.py`(DK注册:资源落仓+造.meta+Display/Path两处写+校验;**2026-09-07 改通用:meta模板按同扩展名抄(.png/.bytes/.gif 三种importer,抄错导不进来)+落仓名跟随源扩展名**,故 Emoticons 的 Gif/.bytes 也能跑·☠判乱序必须忽略大小写否则 51 处假阳性) · **2026-09-23 默认已切 x3-project**（收尾提示改正：**默认不要点 Save And Generate Code**，收口跑仓内 `displaykey_gate.py --feature-done`；.meta 早已由 ensure_meta 自动造，「坑4 不生成 .meta」已过期） · **2026-10-15** 同步到另一分支时，先把源分支的 .meta 原样放进去，再 `--add`：工具会保留这个 meta，guid 跨分支一致；源和目标是同一个文件时跳过复制
- `x3_emote_video_to_gif.py`(三个模式:**`--still a.png` 静态表情**=把绿幕静帧打成不动的GIF(Res字段只认Gif/.bytes不能塞PNG;单帧合法已查证解码器/播放器守卫;14KB);**`--preview a.png b.png` 选版**=候选抠透明后按实际落库尺寸256/160/96并排出对照图(AI出图1024²但表情落库只有160,判读性必须在落库尺寸上判);主模式=聊天表情Emoticons动图管线:绿幕视频→**滑窗找最优循环段(☠**先卡动量门槛=全片平均×0.6再挑最小接缝**;只按接缝挑会选中静止段——静止段接缝天然≈0必然夺冠,2026-09-07 蛋糕案实修)**→软色键抠绿(保半透明边,不用remove_background)→160透明GIF+256静态icon+**`_帧检查_<name>.png` 16帧平铺图(必开图看:数字全绿也可能道具脱手/主体漂移,凌霜香槟杯实证)**;☠**LSD background 必须==GCE transparency 且透明槽设白**,不满足游戏里显灰底/白框(UniGifDecoder铁律);自带验收打印=尺寸/帧数/bg==trans/体积(现役带宽100-270KB)/首尾循环差<8/帧间平均差>1.5(≤1.5=没动的废片));**☠10-19 去溢色改为跟幕布色走**(原写死压绿⇒品红幕抠绿衣角色时衣服被压黑;现绿幕60-180°压G/品红幕270-330°压R、B)⇒绿衣角色走品红幕`--hue 298`可直接出;默认滑窗挑到静止段时试`--motion-floor 1.0`(首尾能接上就用整段);`--icon-frame N`指定icon帧(自动挑可能挑到闭眼帧);`--window S E`手动指定循环段(源片整体太静、自动滑窗全判废片时用整段`--window 0 120`,10-20克里斯塔尔实证),黑五案见`KB\产出-本地化与美术\X3\黑五动态表情_20261019\`
- `x3_bg_vstretch.py`(背景图尺寸对不上克隆源→客户端硬拉伸糊掉:边框式图用三刀切补画布,装饰零形变别重出)
- `x3_protogen_feed_check.py`(**「改了没生效/显示空白」第一站**:导表产物vs客户端/服务端 ProtoGen 全量md5对账·`--trace` 反查是哪条会话的 temp_dev 盖的·`--feed` 带备份重喂并自我复验;☠客户端 ProtoGen 是全局唯一共享写入点,多会话互盖) · **2026-09-23 默认已切 x3-project**·`x3_protogen_feed_check`（`--export` 默认 C:\x3-project；`--trace` 改扫 x3-project 全部 worktree 的 gdconfig\temp_dev；老仓/gdcfg-* 拒绝）
- `html_chart_tooltip_extract.py`(**我们自己产的HTML报告里，逐条明细藏在svg的`data-tip`上**，抓它就有明细不用回数仓·☠数字是2位有效数字四舍五入只能排序不能当精确值·☠解析k/M后缀写`suffix in 'kM'`会让不带后缀的全部×1000[空串是任何串的子串]·☠名称自带分隔符的那几条要按尾部对齐否则流水错列，实测静默少10%)
- `repo_dirty_triage.py`(**多worktree脏仓库盘点/能不能安全pull**:L1提交层+L2比blob+L3未跟踪阻塞;CRLF幻影自动标注)
- `x3_festival_shelf_audit.py`(**日报上某模块「归零」先跑它**:三层分清 ①归桶漏配[报表] / ②没提单[运营] / ③没卖动[数值]——L1 白名单里没进监控脚本 `PACK_OVERRIDE` 的包+当前落的兜底桶 · L2 逐日「在售包数/模块数/节日流水」+窗口内0流水包 · L3 iGame 活动单按关键字**翻页**全量列出对着提单清单点名·口径全部从 `--monitor` 指的监控脚本读,换节日只换这一个参数,不维护第二份口径·☠**模块数比流水更早暴露断档**(流水能被大R撑住)·☠「配置里有Pack」≠「活动上了单」·实战=26周年W2:巡游BP四对名字撞脸漏两对→曲线假归零,同批20包归错桶;并揪出漏单105607拜访)
- `x3_recharge_whitelist_scan.py`(**节日累充白名单圈包**:逐表走引用链出 IAP 包串,`--diff` 跟现有白名单比查漏·**`--group <ActvGroup>` 自动从 AO.GroupId 反查本 hub 全部 ChainPackID**[2026-08-31 新增,专治「圈包之后又新建活动」——周年 D26 扫完96包后新建 714/713/855 三条链、11个真金包全漏,手工传 --chain 是漏配主因]·☠ `--group` 会把**共享链**也算进来:大富翁成就礼包 `ChainPack 463`(207104-207112) 归共享,马戏/尼罗/情人节/世界杯都**不进**白名单(只有深海进了,是孤例),看到它报「漏配」别急着补,先确认本节日口径·☠白名单空+TaskType902=充钱进度恒0的P0·☠备注筛不出来[克隆没改名]、全表撞ContentID会过匹配到241包) · **2026-09-23 默认已切 x3-project**·`x3_recharge_whitelist_scan`（`--repo` 不再必填）
- `x3_prefab_rect_dump.py`(**调UI「偏大偏小/位置不对」必备**:按节点路径查/核对 prefab 的 size/pos/锚点/字号,`--anchor-x` 找同区邻居·`--collide` 算竖向占位·`--expect` 核对真落盘[退出码可用于把关]·☠比尺寸前先比锚点,同屏≠同区·☠比数值必须转float,`rstrip('0')`会把整数末尾0削掉造一片假不一致)
- `x3_reward_group_fix.py`(**往现有 Reward 组加行前/后必跑**:体检同组行ID连号+DisplayOrder重复+DropType/Para缺失,`--fix` 自动整组挪号[优先原地保号]·☠把新行追到文件末尾100%被导表拦) · **2026-09-23 默认已切 x3-project**·`x3_reward_group_fix`（`--repo` 不再必填，默认只体检）
- `x3_merge_lossaudit.py`(**合并后双向丢行审计·别手写重推**:`<base> <ours> <theirs> --merged <合并提交>`,**已内建「对侧相对 base 主动删除的键不算丢」**(L177-188 `deliberate_del`) + i18n 按 `|` 拆 key,直接给「零丢行(N张表)」结论·☠2026-08-31 我手写脚本重推了一遍它已有的逻辑=复用失误,先跑它) · **2026-09-23 默认已切 x3-project**（同上条：不再需要 mono_copies 副本）
- `x3_merge_postcheck.py`(**合并后已提交态三查**:列非空守恒+csv-aware结构比对+i18n校对标丢失·☠远端.bytes是LFS指针`git show|grep`永远0=假信号) · **2026-09-23 默认已切 x3-project**（加 `--repo`，默认 C:\x3-project）
- `x3_i18n_txt_gap_scan.py`(**封包前全分支 i18n 缺 key 扫描**·`--ref origin/dev_festival --base origin/master`·git archive 读远端不碰工作区·按 tsv idx4 的 TXT_ 列推 key[同 gen_i18n_imp.py:122]·只报「本分支新增/改动且缺 key」[老欠账1.5万条不报]·exit1=有缺口·**2026-10-10 万圣实证：precheck I18N-01/PACK-07 只报 20 个，它扫出 222 个**(道具/皮肤/头衔/头像框/ChainPack/积分阶段/榜单)·与下条 x3_i18n_key_audit 区别=它按分支增量、那条按指定ID/覆盖率)
- `x3_i18n_key_audit.py`(**「道具名/描述空白」先跑它**:填了中文母版但没建`TXT_{Sheet}_{Field}_{ID}`=取空串零报错·判据从库里学哪些字段要本地化+覆盖率阈值·☠配置表前6行有跨行cell必须csv-aware读)
- `x3_i18n_key_diff.py`(**「改过 i18n 的 MR 合了之后」必跑**:比两 rev 的 key 集合差异,抓「key 被旧基线分支合并**静默冲掉**」的回归·`--expect k1,k2` 断言两侧都在、缺了 exit1 可挂收工自检·☠**丢行审计查不出这类**(打包串整行重写⇒后加的 key 从串里消失,行还在值还对零报错)·☠差集必须分三类判读:①对侧新功能(去配置表看主行在不在)=正常分叉 ②主干正常内容 ③曾有过又没了=真回归(用 `--first-parent` 链找 1→0 断点)·实证 26周年 `TXT_Pack_Tag_130070/071` 被 `68d51746` 冲掉,!629 修回) · **2026-09-23 默认已切 x3-project**（读 `gdconfig/tsv/i18n/…`，`--repo` 默认 C:\x3-project）
- `x3_currency_channel_map.py`(**「这个货币每$能到手多少」先跑它**:给道具ID出 渠道×性质(主链付费/累充/旁挂付费/白送需解锁/免费)×量×门槛，**补上 drop_map 不扫的 Shop 与集市**·☠三条口径写在脚本头:①累充`ActvTask.Count`单位=Points=USD×10不是美元(按美元读门槛低估10倍)②同Reward组多处引用必须按次数相乘③ChainPack「免费档」夹在付费档间逐档解锁,纯白嫖只拿第1档,单列成「白送·需解锁」别并进免费)
- `x3_currency_supply_roi.py`(**算「X/付费$」前必跑**:货币供给拆渠道+buy_gift拆付费免费+三种ROI口径+TopN付费玩家逐人·☠直接除会得出ROI18.6x的假超发[罗盘97%不是买的]·☠buy_gift含免费包不剔=付费量虚高一倍·☠同构多线共用reason只能靠标记货币按user-day拆) · **2026-09-23 默认已切 x3-project**·`x3_currency_supply_roi`（`--repo` 默认 x3-project）
- `x3_voyage_coin_sim.py`(**大富翁券/代币这类「只从玩法内产出、无直购锚」的货币要定价时跑它**:$→礼包骰子→走格子→券 蒙特卡洛·🔴**商品池禁手工凑,必须先 `x3_currency_channel_map.py` 扫全渠道**——手工凑漏了BP/累充/拼图,$200路径低估52~71%(7813→11824)·☠漏得最狠是BP:至尊通行证$19.99→128罗盘=6.4骰/$,比连锁2.0/存钱罐2.25高3倍,是玩家最优第一站·☠存钱罐要真投出N个6才解锁⇒低预算下「存钱罐优先」反而更差(钱花不出去)·☠珍珠贝进度奖超末档后按间隔无限续发,不是132上限·☠累充是白送(花哪都计入)别当额外开销;Count单位=Points=USD×10·✅自校验=券÷(圈×格÷3.5)应等于逐岛手算的每步期望[周年四期=13.88券/骰]) · **2026-09-23 默认已切 x3-project**·`x3_voyage_coin_sim`（补 argparse `[runs] --recharge --repo`）
- `x3_activity_audit.py`(**活动上线前四层体检**:递归全链路出 外键/DK三层+guid反查/i18n缺key/语言不全/残留词·☠DK有没有图看guid反查不看文件名·☠i18n缺key要按同列覆盖率剔误报·🔴**盲区=只看配置,查不出客户端代码里按 cfgID 写死的依赖**(登记名单/硬编码常量),换皮后必须另跑 `grep -rn "<上期活动ID>" --include=*.cs client/Assets/Scripts server/GameServer.Hotfix | grep -v CfgProtos`,2026-09-01 周年庆功宴两处漏登记即此类,见 must-check §三.5) · **2026-09-23 默认已切 x3-project**（audit 的 `--repo` 默认 C:\x3-project）

## x3_sbs_finalize.py（2026-09-01 建）
抠像出的 SBS → 可落库的 X3 皮肤 SBS：①反预乘 + 合成到**白底**（现役皮肤 SBS 左半一律白底 252~255，GRFal 导出是黑底预乘）②**内部实心化**（色键会在角色内部高对比线上留半透明灰线，游戏里透出底色细缝；alpha>140 且 3x3 邻域最小>100 判为内部→拉 255，外轮廓羽化保留）。
`python x3_sbs_finalize.py <in_sbs.mp4> <out.mp4> <单半宽> <单半高> <fps>`
☠坑：**跑完必须再过工程压缩** `client/Tools/VideoTools/compress_video.py -i <out> --no-backup`（缩到 1216×1080 + 强制 30fps 防 loop 闪烁 X3NEW-514 + 去音轨）。验收=右半中间灰占比 <3%。实测玛琳娜 4.77%→2.09%。

## x3_pack_rate_compare.py 新增 `--branch`（2026-09-01）
> **2026-09-23 默认已切 x3-project**：`--repo` 默认 C:\x3-project；带 `--branch` 时 git 一律在仓根跑 + `gdconfig/tsv/` 前缀（旧版 `--repo C:\x3-project\gdconfig --branch` 会静默读到嵌套老仓），读磁盘走 `<仓>\gdconfig\tsv`，老仓一律拒绝。

`item/chain/group` 三模式都支持 `--branch origin/dev_festival` —— 改用 `git show` 读指定分支，**不切分支、不开 worktree**。
☠ **为什么必须有**：主仓经常停在别人的在途分支上，不带 `--branch` 读的是当前工作区，
于是「该分支没有这个道具」会被输出成「**这个道具没有付费包锚**」—— 静默误判成 0 结果，
而不是报错。查节日货币（只在 dev_festival）一律带 `--branch`。

## x3_constcfg_add_field.py（2026-09-01 建）
gdconfig 的 `ConstCfg` 表加一行后，代码引用 `CConstCfg.Instance.<新字段>` 会 **CS1061 编不过**（属性是导表生成的），而官方 `TableProtoGen.exe --only_gen` 需要 env.json 那整套环境、直接跑抛异常。本工具照「参照字段」把生成文件 `CfgProtos/ConstCfg.cs` 的**四处**（属性声明 / ctor 里 ListPool / switch `case <tag>` 整块 / 末尾 `.ToArray()` 赋值）克隆出新字段。幂等（已存在则 SKIP）。
`python x3_constcfg_add_field.py --file <ConstCfg.cs> --ref-field <已有同型字段> --ref-tag <(N<<3)|2> --new-field <新字段> --new-tag <(M<<3)|2> --desc "注释"`
☠坑：①**tag 要自己算** `(proto field 号 << 3) | 2`（实战：field 693→5546 当参照，field 694→5554）②补完必须 `dotnet build` 三个 Hotfix 工程 0 error ③**`CConstCfg` 编在 core `GameServer.dll` 不在 Hotfix**，本地服验证要连 core dll 一起换（见 [[reference_x3_local_server_truth]]）④Unity/TableProtoGen 下次重跑会覆盖这份手写产物，形状一致所以无害。

## `x3_merge_conflict_triage.py` —— MR 报 has_conflicts 后给 tsv 冲突分锅 · **2026-09-23 默认已切 x3-project**·`x3_merge_conflict_triage`（`--repo` 默认 x3-project；`--tsv` 写表名即可，git 在仓根跑）
```bash
python KB\方法论\tools\x3_merge_conflict_triage.py --repo C:/x3/gdconfig \
       --ours origin/qa --theirs origin/dev_festival --auto      # -v 连伪冲突也打明细
```
逐**单元格**分四类：`REAL`(三者互不同,才需人判) / `PSEUDO_ONESIDE`(base==一侧,取改过那侧) /
`PSEUDO_ORDER`(管道列集合相同仅顺序不同,任取) / `SAME`。`--auto` 自动取 merge-tree 的冲突表，
非 tsv 自动 SKIP 并提示「导表产物禁手合」。退出码 1 = 有 REAL。
☠ **坑**：① 只管 tsv，`ProtoGen/*.bytes` / `AllTableDataMd5.txt` **不要手合**（先落配置仓再跑 jolt 重生成）
② 分类干净 ≠ 能提交，合完仍要跑 lossaudit / valueaudit / id_collide 三层 + 本地 ExportTable.py exit 0
③ 报 REAL 先查两侧归属提交（`git log --format='%h %an %cI %s' A..B -- 表`），**看时间戳别看标题措辞**——
   实证「最终版同步QA」比对侧旧了 4 小时。
判据/范式见 [[workflow_x3_config_merge_truth]] ⑯。

## x3_module_branch_diff.py（2026-09-02 建） · **2026-09-23 默认已切 x3-project**·`x3_module_branch_diff`（补 argparse `--repo --out`，原输出硬编码到某次会话 scratchpad，现默认 %TEMP%\scope_diff.txt）
**只在「某模块相关行」的范围内 diff 两条分支**，输出 新增/删除/逐列改动 三类清单 + 动作汇总。
解决的问题：整表 diff 会把别的模块混进来（弹弹乐同步时 `Shop__ShopItemCfg` 整表两边差 81/80 行，
真正属于弹弹乐的只有 1661/1662 两组共 19 行）。
用法：改脚本顶部 `SCOPES` 列表 —— 每项 = `(表名, 取key函数, 判定是否属于本模块的函数)`，然后跑。
☠ **Reward 这类表要按「内容键」而不是 seq 比**：两条分支同一奖励组的行 seq 常常不同，
按 seq 比会报出 111 新增 / 81 删除的**假差异**，按 `(组, ItemID, 数量)` 比才看得到真差异（实测真差异只有 11 组）。

## ☠☠ 三个合并审计工具在 worktree 里全是假绿灯（2026-09-02 实测，用前必读）

`x3_merge_valueaudit.py` / `x3_merge_id_collide.py` **都把 `REPO = r'C:\x3\gdconfig'` 写死在脚本里、没有 `--repo` 参数**。（**2026-09-23 已修：两者都有 argparse `--repo`，默认 C:\x3-project，本段作废**）
多 agent 时代改配置基本都在 worktree 里，所以**默认跑出来的结论跟你的分支毫无关系**，而且**不会报错、照样打 ✅**。

| # | 假绿灯 | 症状 / 判别 | 正确用法 |
|---|---|---|---|
| 1 | **审错仓库** | 在 worktree 里跑，它审的是主仓。实测传 `HEAD` 被解成 8-19 别人的提交还报 ✅ —— **看它回显的提交日期/作者对不对**，不对就是审错仓了 | 复制脚本到临时目录、把 `REPO` 改成你的 worktree 路径再跑（脚本无 `--repo`） |
| 2 | **`valueaudit` 参数给错也报「✅ 通过」** | 它吞 stderr（`stderr=DEVNULL`）。实测传 `--help` 输出「表数=0 ✅ 值级审计通过」 | 它的真实签名是「**传合并提交号**，自己算三方」，不是 `base ours theirs`。**看回显的「表数=」，0 就是没审到东西** |
| 3 | **`id_collide` 传合并提交本身 = 白过** | 它审的是「**该提交之后**」的合并；传自己那笔 → 之后 0 个合并 → 必然 ✅ | 传**合并前**的提交（如 `git rev-parse HEAD^1`），让本次落进范围；再 `grep <你的合并SHA>` 确认自己有没有被报（报出别的历史合并是正常的，本仓有 6 月遗留） |

⇒ **三层审计的可信姿势**：`lossaudit`（支持 `base ours theirs --merged`，可直接在 worktree cwd 跑）
+ 另两个**改 REPO 后跑** + **逐条核回显里的提交 SHA/日期是不是你自己那笔**。
⚠️ 这两个脚本目前是 **git 未跟踪**状态，改坏不可恢复 ⇒ **别原地改，复制副本改 REPO**（本次就是这么做的）。

## x3_prefab_visual_pattern_scan.py —— 扫 prefab 找「视觉范式」

**什么时候用**：要给界面加一块新内容、在挑框/挑色之前。让工程自己告诉你同类信息别人怎么做的，
别自己挑"通用框"（2026-09-03 属性区实战：连挑 5 个现成框 + 3 个 CSS 方案全被否，
扫完 1521 个 prefab 才知道 X3 属性行范式是**不套框**、属性名是暗金档）。

```bash
python x3_prefab_visual_pattern_scan.py                      # 默认找「金字+绿数值」的属性行
python x3_prefab_visual_pattern_scan.py --grep UIActv UIHero # 收窄到某些 prefab
python x3_prefab_visual_pattern_scan.py --a-hue red --b-hue any
```
输出头一行就是**「无背景框 N 处（占 X%）」** —— 占多数就别加框。
☠ 坑：只看 prefab 静态值，运行时 `txt.color=` 改的色扫不到；颜色判据是启发式的，换项目色系要调。
详见脚本头部 docstring。

## x3_tsv_convention_scan.py —— 用「工程惯例」裁决字段该怎么写 · **2026-09-23 默认已切 x3-project**·`x3_tsv_convention_scan`（`--repo` 默认 x3-project）

**什么时候用**：为「这列未填值该留空还是填 0」「这字段该怎么写」争论时 —— 别争也别凭感觉，
数一遍工程里别人怎么写的。2026-09-07 实战：机审要求 int 列补 0，扫 80 张表得
**留空 73 列 vs 填 0 三列（96%）** ⇒ 留空才是惯例，不改。

```bash
python x3_tsv_convention_scan.py                        # int 列：留空 vs 填0
python x3_tsv_convention_scan.py --type string          # 换类型
python x3_tsv_convention_scan.py --grep Actv Hero       # 只扫某些表
python x3_tsv_convention_scan.py --repo C:\x3\gdconfig-xxx --sample 60
```
输出直接给「工程惯例 = 【留空】（占 98%）」+ 双方样本。
☠ 坑：①**必须排除 col0**（序号列大量留空是正常的，第一版没排除 → 12 个样本全是 col0、结论无效）
②整列全空/全零的列不计入（没有"有值"对照说明不了默认值）③已内置 stdout UTF-8 重定向
（否则输出里的 `⇒` 撞 Windows GBK 直接崩掉统计结果）。

**同一招在视觉层的版本** = `x3_prefab_visual_pattern_scan.py`（扫 prefab 找视觉范式）。
两者共用一条方法论：**风格/默认值之争 → 让工程投票，不要凭审美或想象**。
- `x3_dup_purchase_audit.py`(**活动重复上线→重复付费补偿「名单漏没漏」四步**:圈档位(orders>users)/出同档重复全集并与已补名单求差/验 `reason_id='igame'` 到账/出混档候选·☠`query_trino.py --limit` 默认100静默截断,本案被骗过两次·☠step2 GROUP BY 带 currency_type 就漏人(同一人可能一笔usd一笔TOKEN)·☠「一高级+一至尊」不是重复购买[没出事故的期次里一半买家都这么买],真损失只发生在两笔分落两份实例时,而数仓不带活动实例ID⇒只能出候选交客服按游戏侧购买标记核)
- `x3_spriteatlas_insert.py`(**sprite 不出图先查它**:往 .spriteatlas 三个块各插一行,锚点唯一+防重复双断言;☠ sprite 出图要三处注册——图片入库/DK(tableResInfo+Display_*.asset)/**图集**,漏图集=DK绿路径对但界面空白零报错;配「零接触 plumbing 提交法」可在磁盘满建不了 worktree 时直接提任意分支;验真=比对已实机验证那份的 blob 哈希)
- `x3_nameplate_build.py` + `x3_nameplate_register.py`(**铭牌 PlayerTitle Category=2 出图+落库两件套**,10-16 由远航赛脚本泛化,万圣 114~119 首用:build 吃 spec.json{id,name,self_src=带尖角头衔气泡图标,map_src=GRFal 去尖角版}→NP_<id>_self/other/map+metrics+聊天/大地图模拟;register `--label --anchor <目标分支最后一套ID> --meta-tpl 108` 写 meta/Display(exportCode1)/Path/DisplayKeyConfig/图集,NameplateDeco 三表手抄 metrics;☠模拟图尖角下露绿边=垫底气泡是矩形,现役 108~113 同样露,非抠图问题;☠11-05 海妖 133~135:尖角离本体右沿>15px 时「尖角尖-7」量法让框体右沿落在本体外,原生气泡**本体右侧**露边⇒spec 每套加 `"tail_rule":"body"`;map 去尖角可不经 AI(条带覆盖法 `KB/产出-本地化与美术/X3/海妖皮肤/提亚马特_二期_20261016/铭牌框_NP133-135_20261105/detail_remove_tail.py`);☠displaykey_gate --feature-done 报 "DK_np_" 前缀字面量未注册=存量假阳性(稀疏 worktree 需 sparse 加 Tools/x2-to-x3-migration/scripts 才跑得起))

- `x3_ref_integrity_check.py`（**换号之后的「引用一致性」审计**：利用 tsv **row2 声明的外键目标表**做精确反查，无数字巧合误报。 · **2026-09-23 默认已切 x3-project**·`x3_ref_integrity_check`（`--repo` 不再必填）
- `x3_env_doctor.py`(**问「环境什么状态/能不能验收」先跑它**:一条命令查 8 项——分支血统+落后量/三层配置md5(temp_dev→客户端→服务端bin)/客户端manifest自洽/客户端bytes溯源到哪个worktree导的/服务端进程启动时间vs bin配置mtime/脚本控制台26080活性/磁盘/worktree数;☠ 血统判据必须比 merge-base,「落后数最小」和 commit message 里的 into 'qa' 都是错判据,我两个都踩过) · **2026-09-23 默认已切 x3-project**（`--gdconfig` 默认 C:\x3-project\gdconfig 只找 temp_dev，git 类检查一律在仓根跑）
- `x3_actv_deploy_plan.py`(**测试服要开某节日某几周活动前先跑它**:算出「手动开/随宿主自动开/起服已自动建」三类,带 `--deploy` 直接下发;★三层排除少一层就多开或漏开——②减掉有ActvGroupSchedule绑定行的子活动 ③减掉Mongo里起服已自动建的(本次29条含7条周年庆);☠宿主活动ActvOnline备注**不带周次标记**(102806写`航海之路-凌霜`实为W1),周次真源在Schedule主活动名,只按备注判会把W1宿主误算进W2-W4)；**09-08 增强**：`--groups 147,148` 关键词∪活动组（只靠 keyword 会漏备注为空的活动，实例=周年庆101030弹弹乐是带2子的主活动却漏掉）+ `--audit` 只读体检（TC≠0/IsOn≠1/失效绑定行/备注空 四红旗 + 主子连带全景含 DurationType=1 漂移警告）；☠同时修真bug=原版不看绑定行自己的IsOn，把IsOn=0的绑定误算成「随宿主自动开别单独部署」（实例103104门票阶梯礼包双关）；**★算「本周新上哪些」要跑两次做差集**（2026-09-09）：`--weeks W1` 和 `--weeks W2` 各跑一次，**W2 独有的才是本周新开**；两周都出现的是「跨期活动(备注带 W1-W2)」或「备注根本没周次标记」(如弹弹乐 101030 备注为空、寻宝累充 100602 实为 W3-W4)，这两类工具判不了，必须人工判——直接照 `--weeks W2` 的清单上会**重复部署已在跑的活动** · **2026-09-23 默认已切 x3-project**·`x3_actv_deploy_plan`（`--gd` 默认 C:\x3-project，过 `x3_repo_root.gdconfig_dir`）
- `x3_local_sync_config.py`(**把 gdconfig 某分支导表产物同步到本地服的三份 ProtoGen**(client+GameServer+MapServer，服务端那两份是**实体目录不是软链**，只拷 client 服务端永远吃不到，实测 MapServer 能落后 15 小时)；内建三条安全边界：**跳过 CfgProtos .cs 与目标分支不同的表**(结构变了配旧 .cs 会解析错，2026-09-09 是 ConstCfg)、跳过目标分支新增而本地没有的表(MechaDriver*5张)、`AllTableDataMd5.txt` 只改对应行不整份替换；覆盖前备份到 `_protogen_backup_<时间戳>/` 可回滚。☠md5 文件格式=`<表>.bytes : <md5>`(空格冒号空格+CRLF)，i18n 行 key 带反斜杠前缀，两种 key 都要处理(我第一版按空白 split 且 key 少 `.bytes`，静默改 0 行)。🔴同步完还要自己跑两步：`~/x3_gm.py "!gm ReloadGameServer"` + 客户端退出 Play 再进) · **2026-09-23 默认已切 x3-project**·`x3_local_sync_config`（补了 argparse：旧版 `--help` 会直接开跑写文件；`--from-export` 缺省源=x3-project\gdconfig\temp_dev\ProtoGen，老仓/gdcfg-* 源拒绝）
- `x3_row_sync_branch.py`(**把一支落好的 tsv 改动按「行 id key」逐字节搬到另一支**：`--src-repo <已落好的工作树> --base <落表前基点> --head <落表提交> --dst-repo <目标工作树> --files <动过的表>`；🔒**df→qa 同步的正解**——qa 与 dev_festival 双向分叉，cherry-pick 撞幻影行冲突、两边各自重跑落表脚本会产出不同行 id/内容=**下次互合串列的种子**；本工具强制逐字节校验(必须「不一致 0 处」，否则 exit1 别提交)，保证同一业务行两支内容完全相同；幂等(重跑报「已同步，跳过」不动盘)、有 `--dry-run`；☠**前置得自己确认两支在相关行同基线**(改前差异应恰好等于本次改动本身，先手动 diff 几个模板行)，基线不同它会报错拒绝；🔴**只保证行内容一致，不懂业务**——导表 exit0 + 断链/组内行id连续/限量/白名单还得自己跑；实证=26周年限时抢购货架重构 df→qa 5表，删20/改34/增36 行，两支提交行数完全一致(76+/54-)) · **2026-09-23 默认已切 x3-project**·`x3_row_sync_branch`（src/dst 都过 `x3_repo_root.resolve`，`--files` 写表名即可；源/目标只能是 x3-project 或其 worktree）
- `x3_merge_row_audit.py`(**问「历史上有没有被合并冲过」跑它**:扫近N个first-parent合并,A类=我方有对侧也留着却没了(确定被冲·优先修) / 绿类=内容指纹能对上(只是改号) / B类=指纹也找不回(人工定性);★与官方 x3_merge_lossaudit 互补——那个审单次合并且判据是「组在不在」,**组还在但组内行数少了它不报**(周年皮肤礼包6行砍到1行就是它漏的);☠三个假阳性=表头说明行/i18n表(已跳过)/**Reward道具名列9.8%本来就空**是可选注释列别当坏数据) · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project，只扫 `gdconfig/tsv/`）
- `x3_sku_homogeneity_audit.py`(**制作人说「同价档礼包内容一模一样」时跑它**:A表=同价档SKU核心道具重合度(先剥掉钻石1002/VIP2022这类底料,不剥全都『看着不同』) / B表=独占物按渠道分四类(完全没投放/只在非付费/只在BP轨/已在付费包,前两类才是『别处买不到』的弹药);☠本节日付费包全集用**累充白名单**取别用Pack名关键字(角色名会网进别节日包,而皮肤直购包名里根本没节日名);☠判价位用Price(idx7→GiftPriceCfg)不是旁边那列美元注释(idx6可能为空)) · **2026-09-23 默认已切 x3-project**·`x3_sku_homogeneity_audit`（`--repo` 不再必填）
  典型用法 `--repo <仓> --table Pack --ids <涉及换号的id> --show --orphan`：`--show` 打「引用方 → 被引用行名字」供比对，
  `--orphan` 报换号后没人引用的新 id（= 引用方没跟上，不是"预留"）。
  ☠ 三条：①**默认必须 `--table`**，`--all-tables` 是 best-effort，`KEY_COL` 只登记了 `Reward=1`，其余「col0 只是行号」的表会整片假报；
  ②`--orphan` **不配 `--ids` 噪音极大**（Pack 有 1139 行是代码/商城动态引用的，不在 tsv 外键里）；
  ③`0`/`-1` 是空引用惯例值已跳过。
  出处＝2026-09-08 船只技能战令-A组被换号残留指到周年巡游W4礼包，导表零报错，详见 memory `workflow_x3_config_merge_truth.md`「第四层」）

- `gitlab_mr.py`(**开/改 MR 一律走它，别再手搓 curl**)：`create` / `update` / `show` / `list` / `close` / `reopen` 六个子命令(09-23加关/重开:MR「合并出问题」/详情500时先close再reopen刷出真实冲突)，project 填别名 `x3`(=2859) 或 `gdconfig`(=4454)。☠**存在意义＝中文标题描述不再撞 500**——`curl --data-urlencode` 在 Windows 控制台发中文编码链路不可控，服务端 hook 解析挂返 `500 Internal Server Error`，极易被误判成「MR 端点挂了 / 权限不足 / 非ASCII不支持」（2026-07-07 已定案，2026-09-08 我又原地踩了 6 次并得出错误结论）。工具内固化正确姿势＝**JSON body 按 UTF-8 bytes 发 + `Content-Type: application/json; charset=utf-8`**。多行中文描述用 `--desc-file <utf8文件>` 最稳。☠2026-10-10：从 Git Bash 传中文 `--title` 会在 argv 层被转成乱码（!3319 实撞，desc-file 正常）⇒ 中文标题建完立即 API `PUT .../merge_requests/<iid>` 用 UTF-8 JSON 改正并回读。配套判据：建 MR 前先 `git diff --stat <target> <source>`，若混进 `ProtoGen/*.bytes`/`AllTableDataMd5.txt`/`VersionControl.cs`，说明分支误带了别人的 merge 提交 → 重建分支只 cherry-pick 真改动，别解冲突。**☠2026-09-10 又踩两条参数/环境坑**：①描述参数叫 **`--desc` / `--desc-file`，不是 `--description`**——传错名 argparse 直接报错，而报错信息被控制台 GBK 一糊就只看见一段乱码正文，**极易误判成「MR 建好了」**（我据此报了两条不存在的 MR 号，回读 open 列表才发现没建）。⇒ **建完必须回读确认**：拉 `GET /projects/<id>/merge_requests?state=opened` 看本次 source_branch 在不在，别只信 stdout。②本机控制台是 GBK，脚本 `--help` / 含 emoji 的输出会 `UnicodeEncodeError` 崩在 print 上（**注意此时文件写入往往已成功**，别重跑造成重复写）⇒ 跑它前先 `export PYTHONIOENCODING=utf-8`。
- `x3_local_cfg_sync.py`（**要在本地服验配置改动就用它，别手工 cp**；2026-09-10 加了 `--mirror` 整份镜像模式 + 补上 CenterServer 目标，见条目末）：把某条远端分支的导表产物灌进本地服**实际读的 3 份**目录。
  用法 `python x3_local_cfg_sync.py --ref origin/dev_festival --tables ActvEmbeddedTask ActvGroupSchedule --reload`（`--dry-run` 只看）。
  ☠ 2026-10-20 实测三坑：①`--ref` 模式只灌 client+Game+Map，**不含 Center**（跨服榜要手动拷 bytes + 改 Center 清单那几行再重启 Center；`--mirror` 才含 Center）②i18n 表（`i18n/cn`）原先备份时崩（文件名带斜杠）、清单行也改不上（清单写 `i18n\cn.bytes` 反斜杠）⇒ 10-20 已修 ③`--reload` 走 `~/x3_gm.py`（端口写死作者的服），别的服号别带，改用 `KB\方法论\tools\x3_gm.py --sid <sid> "!gm ReloadGameServer"`。
  ☠ 2026-10-16 修：`--tables` 模式原来 `blobs/updates` 未定义一跑就 NameError（已补初始化）。另：`--reload` 走 `~/x3_gm.py` 写死端口，别的服号自己用 KB `x3_gm.py --sid` 发 ReloadGameServer；本地是 WIP 整合快照时别用它整表替换（会冲掉 WIP 行），见 R:x3_local_server_truth 10-16 节。
  三个坑都在里面：①**服务端 ProtoGen 是实体目录不是软链**（`dotnet run --project GameServer` 这套下 islink=False），
  只拷 client 那份 GameServer 永远吃不到 ⇒ client+GameServer+MapServer 三份都灌；
  ②**这些 .bytes 在远端走 LFS**，`git show` 拿到的是 ~128 字节指针文本、拷过去不报错但全是垃圾 ⇒ 必须过 `git lfs smudge`；
  ③**md5 自证**：算下载内容 md5 对该分支 `AllTableDataMd5.txt` 同名行，不一致直接中止（防拿到指针/旧文件）。
  自动备份原文件；`AllTableDataMd5.txt` 只改涉及表那几行（客户端仓常有别人在改，禁整份替换）。
- `x3_server_list_check.py`（**iGame 提单前必跑，剔死服+卡上限**）：`python x3_server_list_check.py --gd <gdconfig worktree> --file srv.txt --max-id 2600` · **2026-09-23 默认已切 x3-project**·`x3_server_list_check`（`--gd` 默认 x3-project）
  （或 `--servers 1170,1270,...`）。拿 `tsv/Server__Server.tsv` 的 `MergeTo` 非空当死服名单，输出①死服(带合并去向+合服时间)②不在 Server 表的③超上限被剔的④**最终可直接粘进 iGame 的名单**。
  ☠ 为什么要它：**iGame 提单的 `servers` 字段没有任何校验闸**，含已合并死服照样提交成功、静默生效（`ActvOnline.OpenServerList` 那条路才有导表硬闸）。
  实证=周年庆 W1 三张跨服单的 121 服列表里 25 个是 08-03/08-10/08-20 就合掉的死服，比 09-04 提单早 15~32 天，至今 status=7 生效。
  ⇒ **历史单里的服列表不能照抄**，每次提单前用当时的 Server 表重算。详见 [[reference_x3_actvonline_serverlist_merged_gate]] 末节。
- `x3_memorialcard_art_dup_audit.py`（**「图鉴里两张卡长一样 / 某张卡图不对」先跑它**）： · **2026-09-23 默认已切 x3-project**·`x3_memorialcard_art_dup_audit`（`--cfg` 默认=--repo，读 gdconfig/tsv/）
  `python x3_memorialcard_art_dup_audit.py [--repo C:\x3-project] [--cfg C:\x3\gdconfig]`
  走完整链 **表里的 DK → 去 `DK_` 前缀 → `Display_*.asset` 的 `key:` → 取 `guid:` → 全库 `*.meta` 反查 → 资源文件 → 内容指纹**，
  一次报四类：**A 撞图**（不同卡指向内容相同的文件）/ **B DK 悬空**（guid 无归属 .meta）/ **C 文件缺失** / **D DK 未注册**。
  指纹对 LFS 指针取 `oid`、对真文件取 `md5`，所以在**没 lfs pull 的仓上也准**。
  ☠ 三个坑它替你踩过了：①`Display_*.asset` 里注册的是 **guid 不是路径**，DK 名和文件名可以毫无关系（`img_memorial_card_90_face1` 实际指向 `Frost/frost_t2_face1.png`），**按文件名找必得假「文件缺失」**；
  ②`key:` **不带 `DK_` 前缀**；③卡22「盛夏（占坑）」与卡21 共用图是**有意占坑**，A 类里看到它别当 bug。
  实战成果（2026-09-09）：扫 660 张 PNG + 90 张卡，抓出 2 处**误拷覆盖**——卡84 大图被 `frost_t2_face1` 覆盖、超级弹珠图标被星辉皮肤图覆盖，四分支全中招含 master。
  ★ 判据可迁移到任何资源目录：**两个不同逻辑资源的文件内容指纹相同 ⇒ 拷贝事故**（重出/压缩不会得到字节相同的文件）；
  再用「被覆盖文件的新 LFS oid == 同一次提交新增文件的 oid」坐实是哪次提交拷的。修法是 `git log --follow` 找覆盖前版本回滚，**零美术工时**。

- `x3_i18n_keyset_diff.py`(**问「这次合并有没有丢 i18n key」/「界面怎么显示出 key 原文了」先跑它**)： · **2026-09-23 默认已切 x3-project**（`--repo` 默认 C:\x3-project）
  `--merge <sha>`(审一笔合并，判是否 < union 两父 + 是否整表批量选边) / `--before X --after Y` /
  `--trace <探针key> --range A..B`(顺 first-parent 链定位删除点) / `--survive K1,K2`(多分支存活，找干净恢复源)。
  退出码 1=有净丢，可当 CI/hook 卡口。☠**存在意义＝口径**：Text 表首列是 `TXT_A|TXT_B|TXT_C` 打包形式、
  扫描器按 cn 值重组同值 key 到不同行，**按「首列整串」做集合差会把一次正常重组算成大批丢失**——
  2026-09-10 那份人工报告就这么报出「净丢 115 个 key」，实际**真丢 43 个、另 2042 个只是搬了行**（虚高 2.7 倍）；
  按虚高数字去"恢复"会覆盖两千多个 key 的合法重组，**比原事故更严重**。本工具把「拆 `|` + 逻辑行重组
  （认 `TXT_/Text_/LC_/lc_` 四前缀）」这个口径钉死。⚠️ 只管 key 集合，**cell 级回退（行还在、译文被换回旧值）
  不在范围内** —— 那用仓库自带 `scripts/server_merge_audit.py`，但它**默认 `--exclude i18n/`**，
  必须手加 `--include-i18n` 否则假绿灯。判 cell 损失要用真 3-way（`O==A!=B 且 M==A`），
  别用「现值==对方旧值」（分不清"错取对方值"和"正确取对方新值"，同一次合并会从 13 虚高到 797）。
  详见 [[reference_x3_i18n_workflow]] §「i18n key 被合并冲掉」四条判据。
- `x3_i18n_textcol_coverage.py`(**问「这条文案玩家看得到吗」先跑它**)：`--table Item --col ObtainTips [--branch origin/qa] [--list-missing]`，算某个配置表文本列的 i18n 覆盖率。☠**存在意义＝文本列的 tsv 单元格不进客户端**——运行时拼 `TXT_{表}_{字段}_{行ID}` 去 i18n 取值（`CfgProtoTextEx.cs`），**i18n 无 key 则玩家端空白、tsv 写什么都不显示**。实测 `Item.ObtainTips` 812 个填了单元格、**189 个(23%)缺 key**（马戏福箱/世界杯头像框等一大批）。⇒ 判「文案对不对」必须查两层，别只看 tsv（2026-09-09 我据此推翻了自己「审查报告误报」的错误结论，见 [[reference_x3_i18n_workflow]]）。内部按 `|` 拆合并 key + 正则全文兜底（首列常是 `TXT_A|TXT_B` 打包形式，只做 == 比较会大面积假报缺 key）。⚠️ 覆盖率低不等于 bug，可能本就不打算显示，要跟策划确认；**补 key 前先审 tsv 文案是否玩家向**（无 key 期间没人管质量，内部术语/错字会长期潜伏）。🆕**2026-09-10 加 `--chain` / `--ids` 限范围**（改链式礼包时的正确用法）：`--table Pack --col Name --chain 463,711,855` 会展开成这几条链 `PackList` 的全部档逐个查。☠**必须按链扫、不能按用户点名的 ID 点查**——周年 $99.99 那批，用户只点了 3 个付费档，按链逐档才发现**每条链新增的是两档**（付费档旁边各有配套免费档 `207131`/`211121`/`231613`，一样缺 key、上线显示空白）；X3 的链是「付费档+免费档」交替排布，**新增一个付费档几乎必然连带一个免费档**。全表扫又会被上百个历史缺口刷屏、看不见本次的，所以 `--chain` 才是那个既不漏也不吵的范围。附带会先报「范围内连单元格都空的档」（比缺 key 更早一层）。免费档补名零翻译风险＝新 key 并进现有 `cn=免费礼包` 行或逐字抄同链兄弟档 16 语。 · **2026-09-23 默认已切 x3-project**·`x3_i18n_textcol_coverage`（`--branch` 走仓根 `git show <ref>:gdconfig/tsv/...`）
  - **`--mirror`（2026-09-10 加）= 切完分支把本地服整体对齐**：源不是远端 ref 而是**当前 checkout 的 client/ProtoGen**
    （此时它就是权威产物，不必再走 LFS smudge），整份灌进 GameServer/MapServer/**CenterServer** 三个 bin 目录，
    含 485 张表 + 16 个 i18n .bytes + AllTableDataMd5.txt，自动备份原文件。
    用法 `python x3_local_cfg_sync.py --mirror [--dry-run] [--reload]`。
    两道自证：①client 侧不能有残留 LFS 指针（切分支时 smudge 失败会静默留指针）②client 侧 md5 清单与实际文件逐张对上。
    ☠ **老版按表模式漏了 CenterServer**（TARGETS 只有 client+GameServer+MapServer），本次实测 Center 有 37 张表是旧的。
- `x3_prefab_conflict_union.py` — Unity prefab rebase/merge 冲突「并集」解法：冲突段两侧并集 + 按 m_Father 重建 m_Children（识别 stripped 嵌套 prefab 走 PrefabInstance.m_TransformParent）+ fileID/孤儿自检；`--upstream-rev` 按上游兄弟位置插回。2026-09-14 挖孔主界面与同事特效批次合并实战。
- `x3_play_open_actv_screenshot.sh <cfgId>` — Unity Play 态按 ActvOnline 配置 id 找实例→开活动界面→截图（DebugUtils 桥，非泛型链 GetMeta("activity")）。只读+开窗+截图，禁改组件状态。2026-09-14 挖孔实机取证固化。
- `x3_ui_sprite_sheet.py scan|sheet|mock` — 「X3 现有 UI 图有没有能借用的」三步：按名/尺寸/宽高比扫 Spirits → 拼带编号对照图 → 把候选等宽叠进实机截图替换指定元素做效果对比（含 X3 口径标题字）。2026-09-15 挖孔「恭喜」横幅选型固化，比给用户裸列路径省一轮往返。

- `x3_sync_bytes_to_local.py`（2026-09-17 新增）—— **本地导表产物 → 本地服要读的【三份】ProtoGen**。 · **2026-09-23 默认已切 x3-project**·`x3_sync_bytes_to_local`（`--src` 默认 x3-project\gdconfig\temp_dev\ProtoGen）
  `--src <gdconfig>/temp_dev/ProtoGen [--dry-run]`，默认目的地 `C:\x3-project\{client, server\GameServer\bin\Debug\net8.0, server\MapServer\bin\Debug\net8.0}\Assets\Res\Config\ProtoGen`。
  只拷「md5 真不一样」的表（含 `i18n/*.bytes`），**AllTableDataMd5.txt 只改本次动过的那几行**（客户端仓常有别人在改这个文件，整份替换会冲掉别人的）。
  ☠ **服务端那两份是实体目录不是软链** —— 只拷 client 那份服务端永远吃不到（memory `reference_x3_local_server_truth`）。
  拷完热更 `python ~/x3_gm.py "!gm ReloadGameServer"`；schema 变了要 `pwsh ~/x3_redeploy.ps1 -Sid 3080 -CenterId 65`（fresh 启动 preload 全表）。
  幂等，三份已一致时打印「无需同步」直接退。

- `x3_reopen_cross_activity.py`（2026-09-18 新增）—— **本地服「挂了跨服榜的活动重开」四步机**（一条命令跑完 + 从日志复验）。
  `python x3_reopen_cross_activity.py --sid 3080 --csid 65 --player 30978 --actv 108501 --days 14`；
  `--print-only` = 只看当前实例不动它（查窗口起止就用这个，比手敲 GMPrint + 翻日志快）。
  ☆ 为何需要它：`CrossServerRank=1` 的活动**实体在 GameServer、台账在 Center**，GameServer 侧 Remove 回「removed 1/1」
  看着像删干净了，紧接着 Add 必吃 `errCode=10 already exist ... remove it first`；很容易误诊成「删没成功」去查配置。
  工具把四步固定住：GameServer Remove → **Center Remove**（最易漏）→ Center Add → GMPrint 复验。
  ☆ 复验口径 = **实例 id 变了**，不是 `count=1`（旧实例也是 count=1，看 count 永远绿）；
  并且不看 telnet 控制台（GameServer 侧 GM 经常一个字不回），而是 grep 日志 `PrintServerActivityByCfgId <cfgId> finished` 取**最后一次**。
  ☆ 日志默认找 `<repo>/server/GameServer/bin/Debug/net8.0/logs/game-<sid>.*.log`（**不在 server/logs/**，那里是空的），不对就 `--log-dir`。
  ⚠ 重开 = 新实例 = **进度和榜全清**；只想延窗不想清进度就别用它，改调服务器时间。
  复用同目录 `x3_gm.py` 的 `send_cmds`（telnet 分包协议在那边，别重写）；细节见 memory [[reference_x3_local_server_truth]] 坑5。

- `x3_server_merge_detect.py`（2026-09-18 新增）—— **「今天有没有合服 / 合了哪几个服」唯一硬判据机**。
  `python x3_server_merge_detect.py [--prev 2026-09-17 --curr 2026-09-18] [--servers <逗号列表>|--file srv.txt]`。
  ☆ 为何需要它：判服务器死活的三个看得见的源**全都判不出当天刚合的服** ——
  ①`Server__Server.tsv` 的 `MergeTo` 滞后（09-18 合掉的 1400/1570 当天仍空，第三次踩）
  ②iGame `serverMgr/serverMerge/*` 404 或只给在途 ③当日 `dl_server_login_info` **有登录**
  （合服在上午 10:28 执行，之前的流量已进当天分区 ⇒ 会把刚死的服判成活着）。
  唯一钉得死的 = **同一 user_id 昨天在 A 服今天在 B 服**，几十人量级的 `A→B` 即 A 合进 B（零星换服只 1-2 人）。
  ☆ 输出五段：①迁移人数判据 ②迁入玩家在目标服首登时刻(=合服执行时刻) ③相关服 DAU 前后对比
  ④全服「最后登录 <15:00」名单（当天被合的会现身）⑤服列表体检 + **干净名单**（并检查合服目标是否在名单里，
  漏了目标服才是真事故——玩家会进不去）。有合服/名单含死服 → exit 2。
  ☆ 和 `x3_server_list_check.py` **互补不替代**：那个查 `Server__Server.tsv`（往期死服 + 卡上限），
  这个查数仓（当天刚合的）。**提单前两个都要跑。**
  依赖同目录 `trino_q.py`（已加"行数达 limit 即告警"的截断保护）。

- `x3_digkeys_shape_art_audit.py`（2026-09-20 新增）—— **挖孔宝物美术 vs Shape 占地格子全量体检**（可 0/1 判、带 exit code）。
  `--art <美术目录>`（只收 `[序号_]8502xx_<名>.png`，`_备选`/`_raw`/`_v1废` 等中间产物自然落选）；
  `--ref origin/dev_festival` 从 git ref 读表**不动工作区**；`--png <路径>` 导对照图；`--try <ID>` 穷举候选 Shape。
  ☆ 存在意义：异形件（格数 != 行×列）的 **缺角方位** 必须跟美术轮廓的空白方位对得上，
  对不上就是游戏里「图压到不属于它的格 / 占了格却没画」。**宽高比校验和缩略图根本抱不到这类错**，已被用户实机打回两次。
  ☠ **口径：不是「拉伸填满外接框」**。客户端（`UIDigKeys.Board.cs:937`）把图渲染成
  **边长 = max(R,C)×cellSize 的正方形、居中于外接框、preserveAspect、溢出部分被 RectMask2D 裁掉**。
  写成拉伸模型会给出差不多的数但临界件判反（850240 r1c1：拉伸 29% vs 真值 23%）。
  ☆ 报不匹配后 **先试改 Shape、别直奔重出美术**：三条全满就改表（①外接框 R×C 不变 ②格数不变（=铲子需求/ROI 不变）
  ③改后 spill=hole=0），`--try` 就是穷举这类候选的。2026-09-20 实战：全 40 件扫出 2 件（850232 铁船锚、850240 登船战斧），
  正好就是用户截图那两个；改 Shape 落地（MR !827）后重扫 0 不匹配。详见 [[project_x3_digkeys_porting]] 第 11 条。

- `x3_herocard_head_align.py`（2026-09-20 新增）—— **英雄卡半身像头部基线对齐**（308x420 画布：发顶 y=44 / 下巴 y=157 / 头高 113）。
  可 import 复用：`load_rgba` / `scale_by_eye(eye, chin)` / `align(im, chin, scale)` → 只返回 canvas（不是 tuple，dy 自己算
  `dy = round(CHIN_R*H - chin*scale)`）/ `fill_gaps(im, src, opaque)` → `(新图, 补前底空, 补后底空)` / `overlay` 出标尺图。
  ☆ 核心口径：**缩放不能拿发顶反解**（发顶含发量，合规参考卡头高横跨 99~138px），
  改锚「眼→下巴」脸长，`scale = EYE_BASE / (chin - eye)`，`EYE_BASE = 44.31`（16 张合规卡中位数）。
  位移永远锚下巴，画布混 306x418 所以一律走比例 `CHIN_R = 157/420`。
  ☠ **算出 scale > 1 就是发顶读错的症状**（原图头普遍偏大，正常修正一律缩小，实测 0.60~0.92）——别落盘，回去重读。
  ☠ **人工读数会错且不报错**（三张至尊错两张、卡侧至少错三张）：每张出完必须量成品下巴确认落 157。
  ☠ **底部空档严禁纵向拉伸补**（用户 2026-09-20 否决「你别故意拉长」，17 张返工）。改用**精确解**
    `s=((H-1)-CHIN_R*H)/(b0-chin)`：下巴落 157 与底空 0 由同一个等比倍率同时满足，不编像素。
    头高只是软约束（现役 99~138），算出越界 ⇒ 回立绘/Spine 重裁，不是调参数。详见 `reference_x3_herocard_head_baseline.md`。
  详见 [[reference_x3_herocard_head_baseline]]，产物 = `KB\产出-本地化与美术\X3\英雄卡头部基线对齐_20260918\`。

- `x3_recharge_tier_reissue.py`（2026-09-21 新增）—— **节日累充「活动晚开/断档→期间充值进度未计」补发件一条命令生成**
  （任意 ActvOnline 累充 × 任意窗口 → 名单 CSV + GBK 奖励导入 CSV）。
  ```
  python x3_recharge_tier_reissue.py --actv 100601 --start "2026-09-21 08:00:00" --end "2026-09-21 15:30:00"       --outdir "C:/ADHD_agent/KB/产出-补发邮件/X3" --tag 周年累充100601开启延迟 [--below-first-tier grant] [--dry-run]
  ```
  ☆ **内建该不该补的守卫**：自动校验 `ActvTask.PreTrace`，全 =1(AFRESH) 才继续；
    =0(USE_CURRENT) 直接拒绝并提示「进度会从存档累计自动补上，补发=双发」。白名单为空(走全局累充900)也拒绝。
  ☠ **`created_at` 是北京时间**（`ods_user_order.time_zone_name=Asia/Shanghai`），`--start/--end` 按北京时间填，别当 UTC。
  ☠ **`partition_date` 是 varchar**，SQL 里不能写 `BETWEEN date '...'`（实测报 `Cannot check if varchar is BETWEEN date and date`）。
  ☠ 白名单列按**表头名** `RechargePointPackWhitelist` 定位（历史漂过 51→50→49，硬编必错）；`iap_id` 就是 Pack ID 可直接 IN。
  ☠ 积分 = `pay_price`×10，**别用 `actual_charge`**（TOKEN 单位是 USD×100）。
  `--below-first-tier` 默认 `skip`(未达首档不发)；26 周年这案用户拍板 `grant`(补首档)。
  实测（26周年 100601，08:00–15:30 窗口）：grant=129人/1226×5960/65服，skip=90人/5180/51服。
  详见 [[reference_x3_recharge_isolation]]，产物范式 = `KB/产出-补发邮件/X3/2026-09-21_周年累充100601开启延迟_README_决策记录.md`。

- `x3_i18n_batch_rewrite.py`（2026-09-22 固化，前后写过两次一次性脚本才收）：**按 key 批量重写 Text__Text.tsv 的 16 语**。
  `--tsv <worktree>\gdconfig\tsv\i18n\Text__Text.tsv --plan plan.json [--apply]`；
  plan = `{key: [16语] 或 {语言码: 值}}`（后者只改指定语言、其余列保留）。
  固化了三条共性要求：①**绝不用 csv.writer 回写**（会把裸引号重新转义污染无关行）②列位 `[3]cn…[18]th` 16 语
  ③写前断言（每 key 恰好 1 行 / 物理行≥19 列，<19=cell 内有真换行被截断则拒改），写完应为纯 `N N` 无增删行。
  配套：改完必跑 `i18n_leak_audit.py --tsv <同一文件> --prefix <本次key前缀>`（worktree 里**禁 `--changed`**）。

- **`make_halloween_skin_import_sheet.py`**（2026-09-23）：万圣两款至尊皮「落库资源清单」HTML（按皮肤 ID × HeroSkin 字段排，图 base64 内嵌单文件，视频抽帧当海报）。换别的皮肤案子＝改文件顶部路径和各 `sec()` 的卡片列表即可。与 `make_halloween_art_overview.py`（按美术件看）互补。
- **`collect_halloween_interact_videos.py`**（2026-09-23）：把 GRFal 返图台账里的定稿视频按 PICKS 统一命名、`-c copy -an` 去音轨拷进 KB，并出第 0 帧 PNG（未解锁首帧候选）+ 6 格帧检查图。换案子只改 PICKS/OUT。

- **`x3_tt6_week_calc.py`**（2026-09-23）：TimeCycle TT=6「开服第N周周M」→ 绝对 UTC 日期。`<开服UTC> "7 2 00:00:01"` / `--ms <导表毫秒>` 反解。
  口径=锚是开服周 **UTC 周日 00:00**（代码 `TimeCycleMgr.cs OnInit`），M 取 0~7；开服落在周日时会提示「周一起算口径在这错 6 天」。排期换算别再手掰。
- **`x3_tsv_content_diff.py`**（2026-09-23 从 GitLab `skills/x3/agent_skill` 收进，stdlib-only）：**tsv 内容级 diff，忽略行 ID 平移**。
  `python x3_tsv_content_diff.py tsv/Reward__Reward.tsv <old_ref> [new_ref] [--key-col N|-1] [--id-mode]`，在 `C:\x3-project` 仓根跑。
  和 `x3_tsv_rowdiff.py` 分工：rowdiff 是「工作区 vs ref 按 ID 三态」，content_diff 是「两个 ref 之间按内容多重集」，Reward 插行后 git diff 报数万行假变更时用它；`--id-mode` 适合主键稳定的表。
  - ☠ 单文件 HTML 内嵌视频别写 `<video src="data:video/mp4;base64,...">`：Chrome 播 data: 视频不能按范围读，循环/拖动会卡死（09-23 用户实测「卡死了」）。`make_halloween_skin_import_sheet.py` 的 `vcard()` 已改成 `data-b64` + IntersectionObserver 懒转 Blob URL + 海报帧，照抄即可。

## 2026-09-23 补登（此前未入目录的 X3 工具，默认已切 x3-project）
> 共用仓根判定 = `x3_repo_root.py`：默认 C:\x3-project；传 x3-project\gdconfig 自动回退仓根；老仓 C:\x3\gdconfig / gdcfg-* 一律 exit2。
- `x3_autokey_i18n_audit.py`(自动 key(`TXT_<表>_<列>_{id}`)的 i18n 完整性体检:查「表里有字、游戏显示空白」·`--rules`/`--custom`·缺 key=待判定候选不等于 bug) · **2026-09-23 默认已切 x3-project**
- `x3_digkeys_roi.py`(挖孔(ActvDigKeys)关卡奖励 ROI 复算:三铲耗口径并列+无锚道具显式化+自选箱按 max·`--seg 71-80 --per-level`) · **2026-09-23 默认已切 x3-project**
- `x3_group_key_collision_scan.py`(扫导表 def 里「组内复合键→单ID」字典的静默后写覆盖·def 读磁盘 gdconfig/Tools/table_exporter/def·`--ref` 读某分支 tsv) · **2026-09-23 默认已切 x3-project**
- `x3_i18n_missing_scan.py`(客户端代码/prefab 用到的 `Text_*` key 在 i18n 表缺哪些·`--prefix --scan <路径...>`·补了 argparse) · **2026-09-23 默认已切 x3-project**
- `x3_item_resource_audit.py`(道具资源体检:配置→DK→objPath→磁盘文件·`--ids`/`--from-diff`(现只吃 gdconfig/tsv 的 diff)) · **2026-09-23 默认已切 x3-project**
- `x3_merge_audit.py`(审一个已 commit 未 push 的 merge commit:strict/relaxed 双指纹区分「重编号」和「真丢改动/叠加」·`--merge --only <表名>`·只审 gdconfig/tsv 下的表) · **2026-09-23 默认已切 x3-project**
- `x3_merge_clash_audit.py`(合并 ID 撞车审计(补行级审计盲区):我方独有 ID / 撞号两层按去 col0 指纹找改号收录·`--merge --files <表名>`) · **2026-09-23 默认已切 x3-project**
- `x3_module_drops_dump.py`(节日按模块的原始投放表抽取(一活动一张表,原样值)·`--html/--tsv`) · **2026-09-23 默认已切 x3-project**
- `x3_raw_numbers_dump.py`(节日配置原始数值快照(零加工)·`--out fragment.html`) · **2026-09-23 默认已切 x3-project**
- `x3_reskin_audit.py`(文案换皮完整性体检:从旧主题词出发查漏改·`--old 异星,能量铲 [--keyprefix --refsrc]`) · **2026-09-23 默认已切 x3-project**
- `x3_reward_group_transplant.py`(Reward 按 RewardID 整组搬到另一工作区(目标侧重分 seq)·补了 argparse·原「老仓→x3-project」用途已随老仓禁用失效,现只做 x3-project 分支/worktree 间搬运·先 `--dry-run`) · **2026-09-23 默认已切 x3-project**
- `x3_reward_merge_audit.py`(Reward 合并后双向丢行审计(base/HEAD/origin/dev_festival/工作区结果,业务键 RewardID+ItemID)·`[--repo <worktree>]`·上游固定 origin/dev_festival) · **2026-09-23 默认已切 x3-project**
- `x3_tc_note_wipe_audit.py`(TimeCycle「备注被合并冲空」体检·☠默认 `--revs` 是 `origin/master@{日期}` reflog 快照,在 x3-project 上取不到⇒必须显式传 `--revs <sha或分支>`) · **2026-09-23 默认已切 x3-project**
- `x3_tsv_tree_diff.py`(两份 tsv 树行级三分类差异(仅A/仅B/值不同)·`--a-ref --b-ref`(repo 默认 x3-project)·`--group-key 2`/`--split-key`) · **2026-09-23 默认已切 x3-project**
- **`pick_video_teaser_frames.py`**（2026-09-23）：从定稿互动视频抽帧做「互动未解锁首帧」候选（1000×1600，full/tight 两种构图，`--grade` 暖色+暗角，自动出联系表）。用法 `python pick_video_teaser_frames.py <视频> <输出目录> <前缀> <秒,秒,...> [--grade]`。**为什么抽帧不重画**：与视频一致、内衣态静帧生图会被内容闸拦、零成本。
- **x3_debt_recycle_batch.py**（2026-09-28）：扣道具热更表 DebtRecycle 按名单 CSV 生成新批次（`--tsv --csv --uid-col --server-col --val-col --item`；VersionID 自动 max+1、ID 顺延、只在末尾追加 LF）。生效=登录/热更时入账→先扣现有库存→不足部分挂欠账、从之后到账的道具里扣。
- **x3_digkeys_board_sim.py**（2026-09-30）：挖孔棋盘摆放模拟，用服务端同一套算法逐关算「宝物放不下」的概率；`--retry N` / `--bigfirst` 可模拟两种修法；读 `git show <ref>`，不碰工作区。
- **x3_cfgproto_sync_tables.py**（2026-10-08，公会远航赛沉淀）：新表/改表后把导表产物**只挑指定表**同步进 worktree 的 client。先 `python ExportTable.py`，再 `python x3_cfgproto_sync_tables.py <repo根> <表名前缀>... --bytes-only <只改了数据的表>...`。内部：TableProtoGen 生成到临时假 client（不碰主仓）→ 抽 3 张现有表逐字比对做工具版本自检 → 只拷指定表的 CfgProtos/.proto/.bytes（新文件补 .meta）→ AllTableDataMd5.txt **只合并这些表的行**。☠为什么只挑表：分支上别的表 bytes 常和 tsv 不同步，整包覆盖会把别人的未导表改动混进你的提交（10-08 实测整包覆盖 md5 改了 43 行）。
- 协议生成不用手写了：`server/Tools/ProtogenCli`（见 R:x3_new_actvtype_playbook）。
- **x3_heroclub_sbs_check.py**（2026-10-23）：俱乐部 SBS 落库前自检，`<SBS_落库目录>`，报边缘漏底、人物覆盖率首中尾、首尾帧差（循环接缝，小于 1 合格）。
- **x3_heroclub_video_audit.py**（2026-10-09）：女仆俱乐部互动视频（9 支标准动作）+ 遮罩缺件体检，按 HeroSkin 表全行对照 `git ls-tree`；`[--ref origin/dev_festival] [--repo C:/x3-project]`，只读。为什么：缺视频代码会逐支退回原皮（穿帮不黑屏），但卡牌 idle 和遮罩没兜底。
- **x3_heroclub_firstframe_mask.py**（2026-10-09）：透明全身图 → 俱乐部 9 支视频共用首帧（透明/黑底/绿幕 1080×1440 + 810×1080）+ 点击遮罩 896×1200（P图 红头/绿身/蓝手）+ 预览。先 `--grid` 看坐标，再 `--head/--hand x0,y0,x1,y1` 出件。☠源图用游戏里实际显示的形象（HeroSkin col20 有展示视频就以视频造型为准）。配套抠白底：`KB/产出-本地化与美术/X3/马戏节/皮肤主稿/white_bg_to_alpha.py`（10-09 新增 `--hole-min N` 补封闭白洞）。
- **x3_heroclub_sbs_finalize.py**（2026-10-09）：俱乐部互动绿幕源片 → 本地 ffmpeg 色键（键色自动取四角）→ SBS 1620×1080 → 工程 compress_video（自动升 30fps，符合 policy）。`<src> <dst> [--trim A,B]`，几秒一支可并行。为什么不用 GRFal chroma：慢（~8 分钟/支）、禁并发、内部 alpha 有麻点。
- **x3_media_batch_poll.py**（2026-10-09）：x3-media 批量任务后台下载盯梢，扫 task json 的 _grfal_task_id 自动起 poll_grfal 下载；`<batch.tsv>`（task_id 列），run_in_background。☠Agent 并发上限 20（CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS），超了直接报错，要分批派。
- **x3_heroclub_preview.py**（2026-10-09）：俱乐部互动视频预览页，皮肤目录下 SBS_落库\*.mp4 + 遮罩 → 单文件自包含 HTML（白模还原透明叠棕底、可叠遮罩）；`<皮肤目录...> [--index 输出目录]` 多目录另出总入口页。

- `x3_free_id_check.py`（**建新 ID 前跨分支查空号**：参数 `'{"表__Sheet|列":[lo,hi]}'`，直接 `git show origin/<分支>` 读 dev/df/qa/master_halloween/在途 feature，列出区间已占用值·☠在途分支要手动加进 BR 列表·☠Reward 行号别用 max+1，挑整段空号如 16150001+）· 2026-10-09 万圣大富翁 4 期首用

- **x3_actv_shot.py**（2026-10-11）— Unity Play 里**逐个打开活动并截图**（录屏验收取证，配 x3_review_video 出片）：`<out_dir> 名=活动实例ID ... [--wait 4]`；经 unity_bridge 反射调 `UIHelper.OpenActivityPanel(实例ID)`，截前读 `WndMgr.GetByTypeName("UIActvMainPanel").Data.selectedActivityId` 核对选中=目标，不符重试、仍不符存 `_UNVERIFIED`；PlayerID=0（掉线重登）自动等。实例 ID 从 x3_local_actv_status.py 拿。☠ 不校验选中就截＝界面加载跟不上，截到上一个页签（万圣首轮 5 张串页）；☠ 本地 Editor 隔几分钟 isLoseClient 掉线重登，截到蓝色加载屏。☠ 反射读 UI 的 `Data`：它声明在泛型基类 `UIBase`1` 且非 public，`GetProperty("Data")` 拿不到，要沿 BaseType 逐层 `DeclaredOnly|NonPublic` 找（第 2 轮 25 张全判未校验就栽在这）。☠☠ **录屏前先 `x3_actv_shot.py --dk <新DK...>` 探有效集**：本地导表更新 tableResInfo 后正在跑的 Play 不重读，新 DK 全解析成空 ⇒ 沿用上一张图（万圣 10-11 签到=周年蛋糕/表情=珊瑚/大富翁=蓝海图，全是假 BUG），退出 Play 再进即好。
- **x3_review_rec.py**（2026-10-12）— 真录屏 + 右侧解释面板合成（用户要的验收视频最终形态）：录制脚本里 `m=rr.Marker()` 紧跟 rec.start，每步 `m.mark(状态,说明)`，录完 `rr.compose(raw_mp4, m.steps, out, title, rules)`；面板复用 x3_review_video.render。范例 `万圣录屏验收_20261011low_r21_full.py`、`flow_r22_r23.py`。用户口径：一个主题串成一条视频（别拆碎），左画面右解释。
- **x3_game_rec.py**（2026-10-12）— ★**动的流程一律用它真录屏**（~26-30fps），替代 burst 连拍（连拍走 bridge 0.5s/张=1~2fps，用户判「断帧」）：`rec.start(dir,fps=30,width=540)` → 驱动流程（click/GM，不再 burst）→ `rec.stop()` → `rec.build(dir,out.mp4)`；范例 `万圣录屏验收_20261011low_r19_rec.py`。原理=EditorApplication.update 里每帧读 GameView.m_RenderTexture → Blit 缩放 → JPG+时间戳，按真实时间拼 mp4。☠ update 回调里 ScreenCapture.CaptureScreenshotAsTexture 恒返回 null；☠ DX11 RT 上下颠倒（build 已 vflip）；☠ 录前跑 `unity_focus.ps1` 切前台，失焦时编辑器节流；☠ 别用 ffmpeg gdigrab 抓窗（多屏 DPI 坐标错位，Game 视图常半截在屏外）；☠ 别反射改 GameView 缩放/maximized——会把分辨率下拉切成「Aspect」档、缩放夹死，用户得手动重置布局（10-12 事故）。
  - ☠（2026-10-13）截帧挂在 Unity 的 EditorApplication.update 里，**调用方 python 被杀=stop() 没走到=Unity 一直写帧**（实测 1.5h 写满 3.3G 把 C 盘写到 40MB）。录制被中断后第一件事：`python -c "import x3_game_rec as r;print(r.stop())"`，再看帧目录 mtime 不再变。
- **x3_flow_shot.py**（2026-10-12）— 录「动的流程」（视频播放/获取 CG/互动）的连拍库：`gm()`/`gm_multi()` 本地 player-scope GM、`show(窗口, Data类型, {字段})` 反射 WndMgr.Show<T>（字段/属性都认）、`click`/`hide`/`top`、`burst(out,名,n,间隔)`；范例 `KB\产出-数值设计\X3_8-10月节日需求\万圣录屏验收_20261011\flow_r8.py`。☠ x3_gm 每条等回包 ~6s，获取 CG 在等待中就播完 ⇒ GM 放后台线程、立刻连拍；已拥有皮肤补拍 CG＝反射调 `HeroSkinCGPlayer.PlayObtainCGThen(skin, 空Action)`；☠ 服务端推的礼包弹窗(UIPackCommonPop)/登录弹窗(UIActvSevenLogin)会盖画面，连拍前先 hide；俱乐部 2/3 层要信物解锁，录屏用 `GMHeroClubSetInteractLayerUnlock <hero> 0 1`。x3_review_video 已支持连拍：同名步骤时间线合一行 + 开窗滚动。
- **x3_art_gallery_html.py**（2026-10-12）— 美术资源总览页（单文件自包含）：`<spec.json> <out.html>`，spec 分 sections，items 支持 path 或 glob(+exclude)，可带 tag(已落库/已上线/待定/待修)/note；图片 WebP base64（缩略 480 + 点开 1200，透明图棋盘格底），视频 ffmpeg 压短边 540/CRF32 后 base64 内嵌。范例 spec=`KB\产出-本地化与美术\X3\万圣美术资源总览_20261012\spec.json`（103 件 22MB）。验自包含：grep src/data-big 全为 data: + 拷到隔离目录用 Chrome headless（必须带独立 --user-data-dir，否则复用已开浏览器不出截图）截图。
- **x3_review_video.py**（2026-10-10）— 录屏验收视频：左实机截图 / 右标注面板（标题·当前步骤绿色大字·说明·【通过/BUG/待优化】·黄框特写放大·事件时间线·规则），出 frames + review.mp4（ffmpeg）+ review.gif。输入 JSON spec（格式见脚本头注释），截图用 Unity `ScreenCapture.CaptureScreenshot`（切页和截图分两次 execute_code）。用户定：**之后录屏验收、改 BUG 复现都用这个格式**。☠雅黑没有 ✓✗⚠ 字形，状态用【】文字。范例 spec：`x3p-wt-regatta/AIDocs/alliance/mobilization/review_20261009/spec_demo.json`。
- `x3_skin_overview_html.py` — 皮肤资源总览单文件 HTML：按 HeroSkin 行解析全部 DK 列 + 俱乐部视频(文件名约定) + CG，读仓内真实文件，缺件标红；`--extra-section 名=DK,...` 加头衔/活动包装组。☠稀疏 worktree 里没 smudge 的 LFS 指针会被报「缺」，先 `git lfs pull --include=...`。（2026-10-10）
- `x3_card_frame_patch.py`（**纪念卡金框局部饰件修补**：定稿卡的底部宝石托等饰件抠出合成到另一张卡；☠差分法不可行，各卡金框分别生成不逐像素一致）· 2026-10-10 露娜卡95首用
- `x3_new_id_collision_check.py`（2026-10-10）：**提 MR 前**按表比「我方新增 ID ∩ 目标分支自分叉后新增 ID」。早上查空号、下午别人先合同号＝不同位置插行 git 会**静默**合进去。`--src origin/<我的分支> --dst origin/dev_festival`，exit1=撞号，按「后合方让号」改自己的。☠ 已合并后再跑恒为 0（merge-base 变了），复现要拿合并前的 `<merge>^1` 当 dst。(☠10-10:在 worktree 里跑 --src HEAD 取的是主仓 HEAD,merge-base 会错;改传分支名 --src origin/<分支> 或以 git diff --stat origin/<目标> HEAD 为准)
- `x3_jenkins_queue_wait.py <queue_id>`（2026-10-10）：jolt_verify 等 build 号超时后，拿它打印的「队列项 id」接着盯到构建完成，报 RESULT/branch/config_source/FLOW=new；exit 0=SUCCESS 2=非成功 1=取消/超时。
- `x3_i18n_todo_scan.py`（**新配置行要翻哪些文案**：对比 base 找改动行里 TXT_ 列→生成 key 并判 exists/reuse(同文已有完整行可并 key)/new；☠合入 df 后 base 要用合并前基点，否则 0 结果）· 2026-10-10 万圣大富翁首用，写入法见案子目录 write_i18n.py
- `x3_merge_tsv_threeway_audit.py [合并提交]`（2026-10-10）：合并后 tsv 三方审计（丢行/单边改动没落地），Text 表按单个 key 比、忽略尾部补列；合并未提交时 `--result WORKTREE --p1 HEAD --p2 MERGE_HEAD`。tsv3way 驱动遇「一边整体迁号」会静默吞行（Reward 46xx→41006xxx 吞 37 行），合完必跑。

- `x3_jolt_queue_status.py [分支]`（2026-10-10）— X3导配置 Jenkins 一次性查：最近构建结果 + 队列里各分支排第几、带不带 config_source=new。替代后台轮询 watcher（内存紧时会被 Claude Code 回收）。☠ curl 拼 `tree=...{0,15}` 会被 glob 吞成空响应，用 python urllib。
- `p2_actv_components.py <活动ID...>`(2026-11-18):读本机P2客户端最新配置activity_config.tsv,列活动挂的组件(类型→ID);☠package组件→`activity_package.tsv`第3列是**配置iap(2011…)**,数仓dim_iap是**2013…**另一套号,别混;数仓礼包名列=`d.iap_id_name`(不是iap_name)
- `git_update_space_estimate.py <仓库> [目标] [当前]`(2026-11-18):不动工作区，估算更新到远端版本要多少磁盘空间(含LFS,缓存算两遍);☠diff --raw 必须加 --abbrev=40
- `p2_tier_html.py --data --out --asof`(2026-11-18):把 p2_festival_window_arpc.py 两份 json 出成单文件 T 级网页;定级/X3对照/看点改脚本顶部表
- `p2_festival_form_rank.py --start --end`(2026-10-13):P2节日形式T级排行取数,按iap名关键词归形式→窗口数/峰值与中位占比/去重ARPU/$99+占;新形式往FORMS表加一行;☠名字大小写敏感(「gacha」小写漏归类)
- `p2_festival_window_arpc.py --kind activity|pack --start --end`(2026-10-13):P2节日形式按活动窗口(售卖日间隔≤3天连段)算ARPC/节日渗透/全游戏渗透/占盘/档位;活动类=玩法+挂靠礼包,礼包类=独立货架;☠BP/通行证剔除(否则砍价bp、做菜bp混进玩法);☠节日挖矿377天连续=常驻不进榜;☠短窗(限时抢购2天)占盘偏高
- `p2_festival_overall.py --start --end [--windows a~b,...] [--modules N --labels 起始日=名,...]`(2026-10-28):P2各节日整节收入横比+模块×节日收入表;☠背靠背节日自动切不开→--windows;☠战车等新形式要先加进window_arpc关键词表,否则落「其余」
- `p2_form_profile_overlap.py profile|overlap [形式]`(2026-10-28):P2形式接班分析(画像对位+买家去向);☠用户级明细别拉回本地(服务端5万行截断),一律服务端聚合
- `x3_festival_arpu_decomp.py [deepsea circus anniversary halloween] [--end-date] [--fine]`(2026-10-28;11-02加`--fine`=$500内拆7档,P2侧`p2_form_profile_overlap.py arpu --fine`同档位;`--mix`=每个花费段内各模块占比/渗透/人均,P2侧`p2_form_profile_overlap.py mix`):X3节日ARPU拆解(分层+模块贡献),import各节日日报脚本复用口径;新节日=往FEST字典加一行
- `x3_monopoly_period_pay.py [--end-date]`(2026-10-28):X3大富翁逐期付费(成就礼包/通行证/常驻配套,期窗口=成就礼包首末成交日);新期往PERIODS加行
- `x3_token_supply.py --fest --item Item_xxx --start --end [--paid-free]`(2026-10-28):X3代币供给按来源拆+付费占比;大富翁骰子Item_1057付费占5.8%
- `x3_festival_module_window.py`(2026-10-29):节日模块自身窗口付费率vs深度(ARPPU/$99+占比);改JOBS
- `x3_unity_prefab_render.py --out <目录> --name <名> [--yaw 28 --pitch 28] <prefab路径...>`(2026-10-13):经 unity_bridge 在开着的 Editor 里把 prefab 离屏渲成 1024² 透明 PNG(多个 prefab 叠原点=门头三件套整套),做家具/门头/模型类图标素材;现役门头图标角度≈yaw28/pitch28;墙纸单面片要 yaw0 正面渲;实测万圣 Skin13 通过。
- `grfal_poll_download.py <目录> name=<task_id> ...`(2026-10-13):GRFal long_running 任务轮询+下载成 `<name>_cand_<i>.png`;配新版 `~/.claude/skills/grfal-api/scripts/call_grfal.py`(☠.cursor 下旧版调已退役的 /api/call);Windows 设 PYTHONIOENCODING=utf-8。
- `x3_server_bin_feed.py feed --ref <分支> --tables ... --bak <目录>` / `restore --bak <目录>`(2026-10-13):只往本地服 Game/Map/Center 三个 bin 灌某分支的几张表(LFS smudge+md5自证+manifest只改对应行+自动备份)，不碰共享 client ProtoGen；验完 restore；灌前先比 CfgProtos/<表>.cs 结构、先看有没有别的会话在用本地服。
- `x3_mr_wait_review_merge.py --iid <N> --sha <head>`(**等 pf-robot 审查过了自动合**：只认晚于最后一次推送的审查报告，结论含「无问题」且 can_be_merged 才 `PUT /merge` 带 sha 锁；报问题 exit2 不合、超时 exit3、head 变了/被别人关 exit4。背景跑。2026-10-13 !3619 首用；☠`--sha` 必须传完整 40 位，传 11 位短 sha 会立刻报「head sha changed」exit 0 空跑（11-18 !5844 踩到）)
- `x3_jenkins_export.py <branch> [--code-branch] [--interval]`(2026-10-13):jolt 报「任务不存在: excel」时直触 Jenkins X3导配置(config_source=new),无限轮询队列(不会像 jenkins_api.trigger_build 300s 误报超时),结束核 console `FLOW=new`;exit 0=SUCCESS+FLOW=new / 2=失败。
- `x3_sync_df_merges_to_dev.py`（10-14）：把 df 上几个已合 MR 的 tsv 改动按行搬到 dev worktree（两支分叉大、不能整支合时用）。先校验目标仍是改前原值、源在最后一笔后没人再改；i18n 合并键只列不搬，要手工按 key 处理。`--merges <M...> --dst-wt <wt> [--skip-keys 行1,行2] [--dry-run]`；`--skip-keys` 用来跳过只留在源分支的行（如 10-14 猜酒杯累充 100651）；开头会 fetch，找不到提交直接报错退出。首用 MR !3645。
- `x3_sbs_kill_side_blobs.py`（10-14）：展示 SBS 源片在 keyer 前去「人物两侧乳白雾块」（白底抠图残留被 seedance 画进视频）；`--y/--x-edge` 限定竖带、`--from-sec` 避开变身前的金色特效。☠全图去白会吃掉法阵白芯和金符文。
- `x3_sbs_preview.py`（10-14）：SBS → 深灰底透明效果预览 mp4 + 指定帧抽帧平铺。
- `x3_recharge_whitelist_audit.py`（10-14）：节日累充白名单核对。查累充任务是不是 902 / ContentID，以及节日在卖的付费礼包（活动链 + BpFund 票 + 名含关键字）有没有都计入。`--keyword 万圣 --groups 149,172 --extra-ao ...`。☠「缺」要人判：没入口的锚点、没开页签的商城包不用补。首用 !3672。
- `x3_sbs_hue_fix.py`（10-14）：SBS 左半按色相把半透明紫 / 品红光效挪成银蓝（`--alpha-max` 只动半透明像素）。☠只治品红幕溢色；源片里本身画成不透明紫色的光效治不了。
- `x3_sbs_kill_white_holes.py`（10-15）：成品 SBS 逐帧清「近纯白+低饱和+大连通块」（透明主稿没抠净的白缝被视频带出来），彩色/alpha 两半同时清零；`--min-area/--thr/--dry`。☠铂金发/白纱角色会误清。另：`x3_sbs_hue_fix.py --from 38,88 --to 20 --sat 0.15` 可治绿幕黑纱透绿；`x3_heroclub_sbs_finalize.py` 10-15 起支持品红幕。
- `x3_restore_alpha_fade.py`（10-14）：EDIT 式 AI 修背景后，把被烤成白色的底部透明渐隐还原成真透明（按行反解白色 + 套原图 alpha），附深色底预览。首用万圣航海累充背景去人物。
- `x3_fill_alpha_holes.py`（10-15）：透明主稿补内部洞（remove_background 把高光皮肤 / 白发抠穿），用原图回填「不连外缘」的透明区；`--max-area` 防把真空隙（弓弦与弓之间）补白。
- `x3_green_piece_finalize.py`（10-15）：绿幕 UI 件一条龙 chroma_key → despill → verify → fit 到落库规格；产 `_master.png` + `_<W>x<H>.png`。☠框线贴边的卡片边框 verify 会误报不通过，看内部透明率判。
- `hero_skin_derive.py`（x3-media scripts，10-15 加参）：`--head-box cx,cy,size` 手动定头像（头顶有弓 / 大帽 / 高冠时自动定位跑偏）；`--card-no-mask` 英雄卡不借参照皮外轮廓；参照遮罩内部空洞自动补满（否则把旧皮的手臂空隙抠到新皮身上）。
- `x3_offline_csc_check.py`（10-15）：**不碰 Unity** 判断改过的客户端 .cs 会不会编不过。读 `client/GameMainLogic.csproj` + Unity Mono 4.7.1-api + dotnet SDK 自带 csc，原样编一次、替换你的文件再编一次，只报**新增**报错（本机 Library dll 旧，基线本来就有 ~50 个报错）。用法 `python x3_offline_csc_check.py <你的.cs>...`，exit 0=通过。☠基线是当前工作区（可能在别的分支、带别人未提交改动），对方在同文件加了别人要用的方法时，要先把它并进你的测试副本，否则报假新增。用于共用 Unity 被占、又想直推客户端前的兜底。 **10-20 加 `--add <目录或.cs>`**：新建的 .cs 不在 csproj 清单里，用它追加进 patched 编译（`python x3_offline_csc_check.py --add C:\x3-wt-xxx\client\Assets\Scripts\UI\新目录`）。☠基线本来就有 ~47 个报错（不出 dll），所以「0 新增」要靠探针确认：拿一份故意写错的副本编一次，看能不能报出来。
- `x3_dlc_eligibility_check.py --base <上个整包 gitCommitID> [--head origin/qa]`：按热更清单、asmdef、只能整包的路径、BuildSettings 场景，把改动分成「必须整包 / DLC / 同步配置 / 服务端 / 编辑器」五类，有必须整包的就 exit 1。2026-10-15 首用，万圣 qa 4872 个文件 0 个必须整包。☠ 名字带 Editor 的 asmdef 归编辑器（首版误报过 GameMainLogic.Editor）。规则见 R:x3_dlc_eligibility
- **unity_bridge_exec.py** + **unity_preview_scene_shot.cs.txt**（2026-10-15）：经 Unity bridge 跑 C# 方法体（UTF-8 解码、只回 result；方法体禁 using 要全限定类型）；PreviewScene 渲染 prefab 成 1080×1920 PNG，Play 模式中可用。用法见 KB\方法论\活动程序开发\X3客户端GUI知识.md「无头新建弹窗」节。
- 2026-10-16 录屏补坑（远航赛实机录屏）：① Unity 重启后 Game 视图会掉回 Free Aspect 横屏（1092×708），录前 `Screen.width/height` 核对 1080×1920，不对请用户自己改（别反射改 GameView）；② 帧率判据＝`Time.frameCount` 隔 5 秒差值≈150；编辑器一帧十几秒时重启 Unity 恢复；③ 买成功会 CloseSelf 的弹窗（如 UIActvGuildRegattaPassShop），录状态变化要等 ~3s 关完再 Show，立刻 Show 会被忽略。范例脚本 `KB\产出-数值设计\X3_联盟总动员\实机测试_录屏_20261016.py`。
- **x3_feed_tables_partial.py**（2026-10-16）：只把指定表（+ `--i18n`）从本地导表产物喂进本地服 4 份 ProtoGen，备份 + md5 自证 + 只改清单对应行。本地是 WIP 整合快照、不能 `--feed` 整批覆盖时用。
- **x3_video_loudnorm.py**（2026-10-16）：有声视频（全屏 CG 等）音轨拉到项目基线 **-20 LUFS / 真峰值 ≤-1.5 dBTP**，视频流 copy 不重编码；`<in> <out> [--target --tp]`，`--measure a.mp4 ...` 只测。做法=固定增益+峰值限幅，☠别用 loudnorm 动态模式（会压扁动态，阿迪娜宣传 CG LRA 13.7→6.1）。基线来源=海妖地牢 CG/礼物 105 支实测中位 -20。
- **x3_dlc_adoption.py**（2026-10-17）— 玩家 DLC 拉取率：`--since "<北京时间>" --android <号> --ios <号>`，输出按设备最后一次启动的新 DLC 占比（含「只启动 1 次」拆分）和每小时启动设备的新 DLC 占比。数据来自客户端启动埋点 GameBoot_UpdateResManifestAfter 的 res_version（登录表的 app_version 是安装包号，不是 DLC 号）。☠ DLC 第二次启动才生效。细节见 R:x3_datain_asset_query「DLC 拉取率」节。
- **x3_server_guild_stats.py**（2026-10-28）— 按服列达门槛公会数/活跃公会数/30天流水/付费人数，挑公会类活动灰度服用：`--end <日期> [--min-members 15 --min-active 10]`。挑法=避开流水头部服和3000+新服，灰度池活跃盟密度≈大池（远航赛灰度6服即按此挑）。
- **x3_dlc_live_versions.py**（2026-10-28）— 线上玩家每小时实际在用的 DLC 号分布（按平台 Top4）。☠Jenkins 构建了≠推给玩家（10-28 dev 分支构建的 4682 线上没出现）⇒先用它认「哪个号真上线」，再喂 x3_dlc_adoption.py。
  - 「新功能什么时候能开」三步：`x3_dlc_has_fix.py --fix <合并sha>` 找首个含功能的 DLC → 本工具确认已上线 → `x3_dlc_adoption.py` 看拉取率。☠拉取率天花板≈当小时启动 85~88%（剩下=只启动1次的母包新设备+多次启动仍卡母包的约千台），到顶后再等也不涨；判放行看中R以上和启动≥2次设备，别看全设备口径（被一次性设备拉到~50%）。
- **x3_halloween_dlc_reach_daily.py**（2026-10-19）— 万圣按 UTC 日看「DAU / 新 DLC 覆盖 / 活动触达 / 付费人 / 节日付费人 / 总流水 / 节日流水」，102 服，从开场 10-16 15:46 起。节日礼包口径和服段直接 import `x3_halloween_daily.py`（load_festival_packs()[0] + SERVER_FILTER）。触达 = 当天万圣夜钥匙 1234 有变动的玩家，排除 reason=igame（邮件发的不算）。☠ ods_user_activity 没有万圣活动打点，查不了触达；新 DLC 按启动埋点的 user_id 判，关联不上的会落进「旧 DLC」。换节日改道具号、开场时刻、日报脚本路径即可复用。
- **x3_halloween_vs_anniv_launch_align.py / x3_halloween_nonfest_top_d0.py**（2026-10-19）— ①万圣 vs 周年按「开场后第 k 个 24h」对齐比总流水 / 节日 / 非节日 / 付费人 / 节日人均，带节前 7 天日均；②开场首日非节日礼包相对节前日均的涨幅 Top。口径都 import `x3_halloween_daily.py`。查出 10-16 塞德娜新海妖同天上线抢了万圣首日。
- **x3_halloween_vs_anniv_rlevel.py <小时数>**（2026-10-19）— 万圣 vs 周年开场后前 N 小时按 R 级拉通（活跃 / 付费 / 节日渗透 / 节日人均 / 中位 / 最高 / 节日占该层花费），R 级取各自开场前一天 dl_user_rlevel_all_info 快照。
- **x3_box_video_reach_daily.py / x3_halloween_unreached_dlc.py / x3_halloween_video_funnel.py**（2026-10-19）— 开箱视频触达三件套：每日触达×R级两节日对齐 / 未触达拆新旧DLC / 新DLC→看视频→节日付费漏斗。埋点=Video_PlaySuccess 的 urlPath，口径见 R:x3_datain_asset_query「开箱/皮肤视频触达」。
- **x3_festival_hud_reach_daily.py**（2026-10-19）— 节日 HUD 入口每日触达×R级，两节日按开场后 24h 对齐，万圣侧再拆新/旧 DLC 点入口率。埋点 ods_pb_user_click control_id=UI_ActvGroup_<组>_hud_cli。
- **x3_halloween_vs_anniv_skin_acq.py**（2026-10-19）— 两节日外显获取率按开场后 24/48/65h 累计×R级（道具 change_type=1，附获取途径 reason_id）。改 item/开场时刻/服段即可复用。
- **x3_halloween_vs_anniv_fest_arpc_daily.py <天数>**（2026-10-19）— 节日 ARPC 按开场后每 24h × R级，万圣 vs 周年。
- **x3_halloween_vs_anniv_arpc_skin.py <天数>**（2026-10-19）— 节日 ARPC 按天×R级，拆「当天拿到传说/累充皮的人」vs「其余人」，万圣 vs 周年。
- **x3_halloween_vs_anniv_top10.py**（2026-10-19）— 节日付费 Top10 对比（R级/服/节日花费/总花费/节日占比/是否拿到皮），窗口自动按万圣订单最新时刻对齐，最多 72h。
- **x3_halloween_vs_liuliu_pool.py <天数> arpc|reach|skin**（2026-10-19）— 万圣夜玫瑰池 vs 周年柳柳池（09-21 08:00、94 服，服列表在同目录 x3_liuliu_pool_servers_94.txt）按开池后 24h 对齐。☠ 客户端日志+订单拼一条查询会 600s 超时，三段分开跑；视频路径用 strpos 比 regexp 快。
- **门头 Blender+AI 管线**（2026-10-19，`KB\产出-本地化与美术\X3\黑五黑金门头_20261019\脚本\`）：`resolve_door_skin.py`(prefab→FBX+贴图，材质属性是 `_BaseMap`) / `build_bf.py <config.json>`(删岛+道具库+渲染+导 FBX) / `probe_islands.py`(找要删的岛) / `tone_match.py`+`tone_lut_unity_tavern.npy`(Blender→Unity 观感调色，☠Blender 直出偏暗 26%，调灯调不出) / `grfal_submit.py`+`grfal_poll.py`(GRFal 异步出图批量收)。☠GRFal generate_image 是异步的要轮询；☠Windows 下 print 中文要 `PYTHONIOENCODING=utf-8`。
- **门头成品化脚本**（2026-10-19，同目录 `黑五黑金门头_20261019\脚本\`）：`export_props_fbx.py`(道具合一网格导 FBX) / `make_unity_skin.py <spec>`(骨架 SkinNN 复制出新一套门头 41 个 Unity 文件含 meta，道具 FBX 嵌入 Door 预制体) / `register_furniture_dk.py`(5 个 prefab DK 双写 + 图标进 AtlasItmeIcons) / `edit_cfg_bf_door.py`+`edit_i18n_bf_door.py`+`i18n_fix_inflection.py`(照万圣拜访门头礼包终版克隆配置+16语)。☠嵌套 Blender FBX 根旋转要 Euler(270,0,0)。
- **win_screen_probe.ps1 list|hit x,y ...|clicks N**（2026-10-19，非 X3 专用的电脑排障小工具）— 用真实像素坐标查屏幕排查问题：`list`=列出各屏和所有可见窗口（叠放顺序/是否隐藏/是否卡死），`hit`=看某个点上的点击会落到哪个窗口，`consoles`=列出后台控制台窗口(白块多半对得上隐藏的那个)，`clicks`=临时监听鼠标 N 秒、记录真实点击及其落点（让用户配合点）。☠PowerShell 用脚本块当枚举窗口的回调会吞掉输出、误判「没有窗口」，本工具改在 C# 里收结果，已避开这个坑。排查链路见 [[screen-black-band-diagnosis]]。

- **x3_merge_ticket_audit.py**（2026-10-20）— 合服 × iGame 活动单体检：读 origin/master Server 表的合服映射，列出「开始时间晚于合服、源服和目标服同在一张单里」的活跃单（这些单会让迁入玩家看到两个一样的活动）。`--since "<合服UTC时刻>"`；只读。☠ 合服批次先落 master，读 df 会漏（10-19 第七批实证）。
- **x3_local_merge_sim.py**（2026-10-20）— 本地服造「合服迁入玩家」：`apply --sid 3080 --src 3090 --uid 30978 --cfgs a,b,c` / `restore --sid 3080 --uid 30978`；照 db_merger_server.py 真实做法（源服副本原样带 groupID/ark、双方标 isMergerServerActivity、玩家 lastBeMerge*）。☠ 停服下跑；需要 pymongo（别加 `python -I`，会丢用户 site-packages）。
- **x3_dlc_has_fix.py**（2026-10-21）— 某 DLC 号含不含某修复提交：扫 Jenkins `x3_<android|ios>_res_bundle` 最近 N 次构建取 DLC 号+gitCommitID，再 merge-base 判。`--fix <sha> [--bug <sha>] [--dlc 4627] [--platform ios]`。线上「已修好的 BUG 又被报」先跑它（X3NEW-3865 实证）。
- **x3_player_purchase_trace.py**（2026-11-24）— 玩家报「礼包买不了」一键取证：订单+pack_view.seen(按钮真渲染/state)+gold_shortage.*(金砖不足 cost/balance/btn)+可选 `--pack` 全服同日成交判个人vs全局。`<user_id> --date <日> [--from HH:MM --to HH:MM --pack <iap>]`；ETL 滞后 30~60min，报结论带截止时间。
- **x3_player_dlc_history.py**（2026-10-22）— 单个玩家 DLC 历史：按 user_id 反查所有 deviceId，列每次启动 res_version，标母包/回退。`<user_id> [--since 2026-10-05]`。玩家报「活动消失/界面变旧」先跑；判因看 needClearCache / rawAssembly Exception，见 reference_x3_datain_asset_query 末节。
- **x3_mr_content_in_branch.py**（2026-10-21）— 合进 A 分支的 MR，B 分支有没有：先判合并提交是不是 B 的祖先，不是再逐行比 MR 新增行在 B 同名文件里在不在（节日改动常两边各提一份 MR，提交号不同）。`--target master --check dev --since 2026-10-01 [--grep 万圣,皮肤]`。☠ partial 多半是 B 后来又改了同一行，要人看。
  - ☠(10-26 !4350实证) partial 别直接说「B后来又改过」：先看B上这些文件**最后修改时间**是否早于MR（早于=B缺东西不是B改过）；再查MR里各提交的来源分支有没有**目标B、仍opened未合**的MR（!4337就是这样）；tsv/Text 别看整文件diff，按相关行 `sort|md5sum` 比集合，行序不同≠内容不同。
- **x3_mr_replay_on_tip.py**（2026-10-21）— MR 被判「同表不同行」假冲突时，把它的净改动按行 ID 重放到目标分支最新 tip，用 plumbing 生成新提交（不开 worktree）。`--src <sha> --target dev [--push 新分支]`；撞到同一行 exit2、首列有重复 key 的表（i18n）有实质改动 exit3（打印差异，需人工处理）、非 tsv 两边都改 exit4。实证：!4109→!4152。
- **x3_dk_asset_union_merge.py**（2026-10-21）— 合并中 DisplayKey 注册表（Path_*/Display_*.asset）冲突的三方并集：以 theirs 为底追加 ours 新增 key；Path 的 objPath 若因对侧挪目录失效，按文件名在合并后 index 唯一命中就自动改路径（纪念卡 Resources→Res/UI/Spirits 实证），否则报死链不写。`python x3_dk_asset_union_merge.py <asset>... [--apply]`（cwd=合并中的 worktree）。

- **x3_dingtalk_report.py**（2026-10-20）— 把 md 报告用钉钉机器人单聊发给自己：`<report.md> [--title] [--users] [--prefix] [--dry-run]`，标题自动降级；默认 userId=林康 6469094858846336。
- **x3_local_mongo.py**（2026-10-20）— 本地服 Mongo 助手：读 GameServer `env.local.json` 拿连接串（不打印密码），`db(sid)` 返回 `gs_game_<sid>`；造合服副本 / 改玩家字段 / 核道具落库。☠ 库在共享开发机，只动自己服号；玩家约 5 分钟存盘、优雅停服不补存。
- **x3_chibi_sprite_from_video.py**（2026-10-20）— 绿幕角色视频 → 透明序列帧（Unity 单帧 `<动作>_00.png` 起 + 图集 + JSON 帧数/帧率/锚点 + 透明 GIF 预览 + `_frames_check` 棋盘底目检图）。`--window S E` 手动循环段；`--mode cycle` 自相关找步态周期；`--align x|none`；`--anchor-src X Y` 手动锚点（坐姿臀部 / 睡姿）；`--scale` 多动作统一像素比例。☠ 走路别默认 `--align x`：3/4 朝向迈步时脚底带质心大幅跳，逐帧对齐会让头左右抖 7px，`none`（固定锚）头只抖 3.7px；☠ 侧面长发会把「躯干质心」往后拖，锚点 x 用脚底带不用躯干带；☠ 各动作首帧是 gpt 分别出的，人物大小会差 10~20%，按头宽量一次再给 `--scale`。范例 `KB\产出-交互原型\X3_Q版家园小样_20261020\`。 ☠ 2026-10-21 补：#00B140 绿幕实际色相≈145°，默认 `--hue 120` 下 seedance 某一帧幕布偏色就整帧抠不掉（克里斯塔尔 idle 第 117 帧），**一律传 `--hue 145`**；☠ 首帧人物脚离画布底太近（gpt 常把人画满），seedance 迈步时脚会出画被切——出走路视频前先把首帧缩 0.8 倍、脚放在 88% 高度再喂。
- **x3_chibi_pack_assemble.py**（2026-10-21）— 把上面切出的多个动作统一到**同一画布尺寸**（站姿脚底 pivot 同点、坐姿按臀部 pivot），输出 Unity 直读的 `frames\<动作>\<动作>_NN.png` + `chibi.json`（QChibiAnimData 格式：id/displayHeightPx/headOffsetPx/clips[name,fps,loop,dir,pivotPx,next]）+ 每动作透明 GIF + 全动作并排对照 PNG/GIF（按各自 fps 真实速度）。`--clip name:prefix:fps:loop[:next]`。范例 `KB\产出-交互原型\X3_家园人物动作_克里斯塔尔_20261021\`。
- **x3_week_rows_crossbranch.py**（2026-10-22）— 某作者某段时间动过的 tsv 行在多分支逐行比（按首列 ID，同 ID 多行排序后整体比），抓漏同步/分叉：`--since 2026-10-19 [--author linkang] [--src origin/dev_festival,origin/dev] [--cmp origin/dev_festival,origin/dev,origin/qa] [--out x.json]`。☠ i18n 打包键行（`A|B` 合并写法）两边拆法不同会报成 MISSING，文案相同即无影响。
- **x3_commit_review_scan.py**（2026-10-22）— 计划任务 X3CommitReview 的本体：无头 claude 只读审查本人近期提交→`KB\_自动流水\周提交审查\`+钉钉。`[--since D] [--dry]`。

- `x3_repair_wave.py --since <日> [--spike "<日 时:分>" --hours 1]`：按小时看点「修复」的设备数，判断是不是修复潮（基线约安卓 5 台/小时、iOS 1~2 台/小时）；给 --spike 时对比前一天同一窗口找暴涨的 Exception（触发源）。10-23 黑金之海修复潮实证，单人用 x3_player_dlc_history.py。

- `banner_gold_text.py`（10-23）：给横幅/头图叠金色渐变大字（暗描边+投影），代替让 AI 烤字；`--line "文字:字号"` 多行，中文换 `--font msyhbd.ttc`，`--width` 另存缩放版。首用＝黑五 OAP 头图。

## prefab_yaml_sanity.py —— 手工/YAML 插节点后 prefab 结构自检（2026-10-26）
`python prefab_yaml_sanity.py <a.prefab> ...`；查「--- !u! 不在行首」「Image 的 m_UseSpriteMesh 后缺 PixelsPerUnitMultiplier」两类截断；exit 1=有问题。来历：远航赛 CaptainMark 插在半行中间，df 坏了 4 天才被 !4350 机审抓到。YAML 插节点后、提交前必跑。

## x3_itemrecycle_audit.py —— 列全表 ItemRecycle：道具名 → 补偿内容（2026-10-26）
- `python x3_itemrecycle_audit.py [分支=origin/dev_festival] [--grp-min 组号]`，读 git 分支不碰工作区。判据：钥匙/门票/抽奖券→钻×100 正常；勋章/兑换币配 2022＝多发。

- `x3_webactv_devgw.py --uid <uid> [--nid 3080] [--port 8770] [--activity <cfgId>]` — 网页版节日活动本地调试网关：H5 静态文件(缺的从 demo 站拉并缓存)+把 H5 请求转给本地 GameServer 调试口 `localhost:{24000+nid}/webactv/rpc`；浏览器开 http://localhost:8770/。前提=服务端有 WebActivityService（分支 feature/web-activity-h5-20261026）。案子入口 `KB\产出-交互原型\X3_节日活动H5兜底_20261026\_目录说明.md`

## x3_mr_effect_check.py —— MR 合进去以后怎么生效（2026-10-26）
`python x3_mr_effect_check.py --mr <iid>`（或 `--base --head --target`，`--no-jenkins`）。拆服务器（热更/部署，按 server/MakeLink.py 的 junction 判主程序 vs Hotfix）× 客户端（不用/DLC/整包，复用 `x3_dlc_eligibility_check.classify()`）；配置表按首行 c/s 列标记判只改服务端列=不用 DLC；另查 ActvOnline IsOn/TimeCycle、MESSAGE_VERSION 开关、Jenkins X3导配置 构建是否带上合并。skill=`x3-mr-effect-check`。同日把 `x3_dlc_eligibility_check.py` 的分类抽成 `classify(files, head)`，命令行输出不变（已逐字比对）。
- `x3_webactv_record.py --out <D:\KB_录屏过程稿\...>` — 网页版节日活动实点录屏：无头 Chrome 按 SCRIPT 剧本（cfgId+坐标+中文字幕条+红圈点击标记）点一遍，出 webm→mp4（ffmpeg 在 WinGet Gyan.FFmpeg 目录，不在 PATH 要手动加）。前提=本地服+x3_webactv_devgw.py 已起；网关支持 `/?activity=<cfgId>` 选页。☠剧本里弹窗（抽奖结果）要先点关再点下一步，否则后续点击被挡且录像看不出来，必须对服务端日志 `WebDispatch`/`WebBuyGift` 核每步。

## bili_video_digest.py —— B站参考视频截帧+台词转写（2026-10-26）
`python bili_video_digest.py <BV号或链接> <输出目录> [--every 4] [--model small]` → v.mp4 + sheet_XX.png（8x2 截帧拼图，Read 直接看）+ asr.txt（faster-whisper 带时间戳）。☠yt-dlp 抓 B 站报 412，本工具走 api.bilibili.com view+playurl(platform=html5) 直链；原片留底放 D:\KB_录屏过程稿。首用=节日集卡册参考视频 BV1KaMP6jEDd。
- `x3_row_sync_baseline_check.py`（2026-10-27）：搬行前同基线核对——源 base..head 改过的每行（col0 键）在目标 ref 上是否仍等于 base；逐表报「目标=基线/已同步/冲突」，exit1=有冲突（冲突行别用 row_sync，按业务键重做）。`--base <源base> --head <源tip> --dst origin/<目标>`。首用=万圣审查修复→dev !4432（9 表 91 行全=基线）。
- `x3_jenkins_export_direct.py <branch> [code_branch]`：直连 Jenkins 触发 X3导配置（config_source=new）并等结果。jolt_verify 报「任务不存在: excel」就是没触发，用这个兜底（2026-10-30 dev_festival !4775 合后实用）。
- `x3_aics_keyword_scan.py "<正则>" [起始北京时间] [out.json]`（2026-11-02）：按关键词扫 AICS 工单（玩家原话+AI总结），出 uid/服/DLC版本/状态/标签。查「某模块现在有哪些客诉」用它，不必等 bug 机器人。☠支付下单失败单会误命中要剔；消息接口偶发 10060 已带重试。远航赛正则见文件头。
- `x3_client_csc_check.py GameMainLogic --src-root C:/<worktree>/client`（2026-11-02 加参数）：编 worktree 源码（csproj/dll 仍取主仓），自动剔掉 worktree 分支没有的文件、补新文件。☠master 基线本身就有 ~183 个预编 dll 不同步旧错 ⇒ 判据=改前改后错误逐条 diff 相同 + 注入假错反证，别看 exit 码。
- `x3_aics_uid_tickets.py <uid> [起始日]`（2026-11-02）：按 uid 拉该玩家全部 AICS 工单+逐条消息时间。定「截图几点发的」看 PLAYER PIC 行，再对 `ods_pb_client_application_log`（GameBoot_Init/ClientBoot_OnLoginAck/OnGatewayDisconnect/AutoReconnect）判当时会话和资源号。

- `KB\产出-数据分析\X3_9-10月规划目标达成_20261102
_weekly_wallet.py [起始日] [周数]`(2026-11-02):各R级周付费(钱包)vs周节日付费,固定人群分母,复用 x3_halloween_daily 口径;新节日换 import 模块
- 同目录 `r_pay_points.py [chaoR|daR|zhongR|xiaoR] [起始日] [周数] [--fest]`(2026-11-02):某R级付费点(大类/细类/具体礼包/单价分布);`--fest` 只看节日内按日报模块;☠同名礼包跨模块时按名汇总的模块标签不准,以模块表为准
- 同目录 `cosmetic_price_curve.py [起] [止]`(2026-11-02):一次性外显价位→买家/R级渗透;`ship_skin_pay.py`:历史船皮/航迹拿到者在投放活动的实付;`chain_steps.py <起> <止> <礼包名...>`:连锁/阶梯礼包逐档转化(按R级),设计阶梯投放用
- 同目录 `festival_daily_modules.py <起> <止> [日报模块=x3_halloween_daily]`(2026-11-02):节日逐日收入/买家+当日前两模块+按周模块日均,找补付费窗口;周年传 x3_anniversary_daily;☠末日未满日会拉低周均,要剔
- `KB\产出-数据分析\X3_万圣节_累充超R转化_20261022\verify_ladder_allR.py [小时=280] [--common]`(2026-11-02):两节日开场后同长度窗口、全R级,$50→$1000 累计占比+逐级转化+$800上下堆积;判累充/台阶效果的标准口径
- `KB/产出-数据分析/X3_万圣_福箱对比周年两期_20261026/box_rank_eval.py`(2026-11-02):本服榜(每服前3)真实/反事实——竞争服数、得主花费、头部损失;同目录 `box_cross_rank_eval.py`:跨服榜各名次段开箱/花费/相邻差距/免费钥匙占比;都读 box3_raw.json,换期先跑 box3_query.py
- 同目录（福箱对比）`box_local_rank_detail.py`(2026-11-02):本服榜各服过线人数/各名次花费/数仓到账对账;`box_skin_payers_compare.py`:拿传说皮的人付费 周年池1 vs 万圣
- `KB/产出-数据分析/X3_万圣弹珠_前两日对比周年_20261102/adina_skin_payers.py <起UTC> <止UTC>`(2026-11-02):某皮肤道具获得者×渠道×R级×获得前/窗口付费;换皮改 asset_id 和礼包名 LIKE
- 同目录（福箱对比）`box_opens_vs_festival_spend.py`(2026-11-02):开箱≥2500次的人 福箱线花费 vs 节日总花费,核「开箱多花得少」是不是花在节日其他线
- ☠2026-11-02：`jolt_verify.py` 触发报「任务不存在: excel」= jolt.exe 的 excel 绑定已被删（list 只剩 android/ios 打包），`run X3导配置` 返回 HTTP 400 ⇒ 暂时只能本地 `ExportTable.py`（sparse worktree 只检出 gdconfig）验证 + 人工在 Jenkins 触发；df 合并不会自动入队（队列只见 dev/qa/master auto）
- X3 客户端离线编译检查 `x3_client_csc_check.py <程序集> --src-root <worktree>/client`（2026-11-02 福箱聚焦实用）：本机预编 dll 与分支不同步时基线就有几百条错 ⇒ 判据=「改动后错误与基线逐行一致、新增 0」，不是 exit=0；最终以 Unity Editor.log 为准
- **外显/模块付费面图·万圣版**（2026-11-02）`KB\产出-数据分析\X3_万圣_外显付费面_20261102\`：q20_hw.py 取数（user/user_mod/items/tiers）→ fig_外显付费面_万圣.py（外显版）+ 按模块版；换节日改 import 的日报模块+GROUPS 外显 ID。☠R 级用官方表会混消费力（见 W:data_analysis_must_check 11-02 条），分层口径待用户定。

- X3 vs P2 节日花费留存叠图（11-03）：`KB\产出-数据分析\X3vsP2_节日花费衰减_20261103\`（q_x3.py / q_p2.py / fig.py）。换节日：改 q_x3 的窗口与白名单、q_p2 的 FEST 起始日；分层＝节前 90 天付费。
- P2 节日玩法排期还原（11-03）：同目录 `q_p2_schedule.py`（礼包名去 schema 后缀 × 节日第几天收入，含超R）+ `fig_schedule.py`（同族合并热力图，MERGE 表加关键词即可扩）；`q_p2_chaoR_mod.py`＝某节日超R 按模块/礼包拆。换节日改 FEST。
- P2 vs X3 付费面分 R 级（11-03）：同目录 `q_p2_median.py`（各层中位数）+ `fig_paysurface.py`（8 档占比叠图，P2 三节虚实线 + X3 蓝线 + 中位竖线）。☠自查缩略图时 fill 看着像没贴线，要裁原图放大再判，别误改。
- 圣诞排期总览生成器（11-03 加：TAG 表给每行标方向①–④、顶部方向覆盖面板自动列项/空方向标红、TICKETS 新单子清单——用户 11-03「新单子不用建」，只列不建 Jira）：`KB\产出-数值设计\X3_12月圣诞节\圣诞排期总览\gen_christmas_schedule.py`（版式=万圣排期总览_20261014；改 SECTIONS 重跑；底部自动算每天深度坑数）。
- P2 付费面（11-03，同目录 X3vsP2_节日花费衰减_20261103）：单独版 `fig_p2_paysurface.py [节日]`；按模块版 `q_p2_mod_band.py [节日]` + `fig_p2_mod_paysurface.py [节日]`（模块按礼包名 KW 表归类，新节日有新玩法就往 KW 加关键词）。☠matplotlib 用微软雅黑画不出 ⚠️ 等 emoji（变成方框），图里文字别用 emoji。

## p2_gs_code.py —— P2 服务端仓 p2/gs 远程查码（2026-11-03）
- `search <词>` / `file <路径>` / `tree <目录>` / `log <路径>`；走 GitLab API，需 `GITLAB_TAP4FUN_TOKEN`。搜中文注释最准；Git Bash 里 curl 传中文会坏，所以用 urllib。首用案例=P2 联盟宴会拆解（`KB\产出-数据分析\P2_联盟宴会_代码流程与数据_20261103\`）

- **x3_mr_ai_review_watch.py**（2026-11-04）— 盯 linkang opened MR 上 pf-robot 的「AI 代码审查报告」（与钉钉 kadmin 推送同源；dws 拉不到群历史）。`--once --since <ISO>` 看存量，常驻`--interval 60`给 Monitor 当事件流；状态 ~/.x3-mr-ai-review-watch.json。☠AI 审查会误报（!4997 Price 看错列、!5024 把用户要的「阶段奖加纪念卡」当成重复发），返工前先核。

- **x3_overlay_incr.py**（2026-11-10，钓鱼 3749）— 小增量（候选=主仓 HEAD+若干 cherry-pick，几百文件内）临时叠加共享主仓、验完一键回基线：snapshot（status -z -uall 原始字节+逐文件原像+目录镜像）/apply（在途文件三方合并，有冲突整体不写）/record（补登生成件）/restore（先核叠加后有没有被人改过）/verify。已在隔离 repo 演练通过；包装脚本范例=`钓鱼优化开发_20261105\共享主仓叠加_材料_20261110pply_|restore_fishing_incr.ps1`。☠候选用 cherry-pick 拼时，tsv driver「col0 漂移修复」会撤掉整组重排 ⇒ 拼完必须本地 ExportTable，Reward 报 ID 不连续就按分支 tip 整组对齐（同目录 align_tsv 思路）。
- **x3_controlled_integration.py + x3_protocol_union_preflight.py**（2026-11-04，Codex 01a1a18e）— 共享主仓旧于 df11 时，录屏前把主仓在途+df11 协议/配置三方并集临时叠加、录完逐字节还原；写前会二次校验主仓快照，外部变化即停。步骤=`KB\方法论\tools\X3受控整合与还原_步骤说明.md`。⚠️仅 fixture 验证，真实双端编译/运行未验。

- **verify_x3_activity_task_partition.py**（2026-11-04）— 只读Git TSV和官方导表bytes，核AO→ContentID→Task集合/Reward/902参数及组间互斥；本案另含黑五P2/P3付款包到629～633的映射回归。`--repo --ref --expect <期望JSON> [--export-root <temp_dev>] --out <仓外JSON>`。基线6项失败→拆组54项通过；案子=`第3包_20261030/累充629拆组返工_20261104/`，!5037 WIP未合。
- **x3_config_review_worktree.py**（2026-11-04）— 隔离WT跑官方x3-config-review原清单和precheck，只适配`.git`文件导致的只读Git路径错误，以及生成prompt内仓路径；`--repo --ref --ao <逗号AO> --out <仓外目录>`。不改规则、不裁清单；仍需四片独立代理和verify_ledger，不能把机检或台账完整当业务放行。

- **x3_frozen_rsp_compile.py**（2026-11-04）— 从冻结Git树提取完整GameMainLogic源码，只读冻结已授权DLL/生成器输入至仓外D盘，再用Roslyn离线编译；源码不依赖旧csproj清单。`--repo --ref --template-rsp --out`，先`--prepare-only`；读主仓依赖需明确授权根。首次7398源exit0/errors0；分析器DLL必须保留原basename（哈希放父目录），不能禁生成器躲HudTypes缺成员。步骤=`KB/方法论/tools/X3冻结RSP离线编译_步骤说明.md`，实证=`第3包_20261030/df11整体合入dev_festival_20261104/offline_compile_receipt.json`。

- `x3_leader_mr_review_monitor.py`（11-04 leader 用）：监控本人账号开着的 MR，状态变化才出事件 READY（AI 无问题+可合）/ ISSUE（AI 报问题+概要）/ CONFLICT / WIP；给 Monitor 当事件流，`--exclude` 排除暂停的 MR。日常用 `x3_mr_ai_review_watch.py`（只在新 AI 报告出现时出事件，与钉钉推送同源）；要查冲突时才临时跑本脚本。见 F:leader_no_hands_on。
- **gui_sop.py**（GUI SOP 门禁 hook，2026-11-04 改版）：做界面的会话走 begin / check / complete 建验收记录。只派单、验收、写报告的会话执行 `role --session-id <ID> --role dispatcher --reason <谁确认的>`，就不会被界面类词语误拦。报告类 HTML 免检。改门禁本身要先通过 53 项回归和独立复核，才能更新 enabled.json 里的 SHA。详见 `KB\方法论\GUI开发与验收SOP.md`

- ☠2026-11-05 纪念卡满级卡点实测：`x3_client_csc_check.py` 基线若有**声明级**错误（如 4 条 CS0234 using 找不到命名空间），Roslyn 不再绑定方法体 ⇒ 注入的假错一条都不报＝「改前改后一致」是假绿。反证不报时改用 `x3_frozen_rsp_compile.py`（框架子树变了要按 FrameworkConfig→Framework→GameMainLogic 三层重编，模板 rsp 里下层 `.ref.dll` 用 python 精确替换，sed 处理反斜杠会静默不替换）；证据 `D:\X3McardMaxOffline_20261105\`。WT 里 `dotnet build GameServer.Hotfix` 要先照主仓建 8 个 junction（server/*/CSShared*、cspb/Protos、Libs/TfwProtobuf/Protobuf/protobuf-net、ServerCommon/Common、cspb/FrameworkProtos → WT 自己的 client 目录，PowerShell `New-Item -ItemType Junction`，别用 bash 拼 mklink），sparse 需含 client/Assets/TFWCore/Script、TFWConfig、client/Packages/com.tfw.protobuf@1.0.1、Tools/RoslynAnalyzer。

## x3_media_batch_poll.py —— 批量轮询 x3-media 已提交的 GRFal 任务（2026-11-10）
- 用法：`set PYTHONIOENCODING=utf-8` 后 `python KB\方法论\tools\x3_media_batch_poll.py id1,id2,...`；读 task json 的 `_grfal_task_id`，已落盘跳过、无 gid 报「未提交」（需用同 task_id 重派 worker），其余并发 poll。
- ☠不设 utf-8：poll 输出的 ✔ 在 GBK 控制台打印即崩，后续轮询全断。
- 适用：一次派十几个 media-worker（如五语说话片）后统一收片，别每个通知单独 poll。

## x3_qte_seam_check.py —— QTE 互动片段接缝机检（帧间差，2026-11-10）
- 用法：`python KB\方法论\tools\x3_qte_seam_check.py <模式> …`，四种模式：
  - `seam <前段.mp4> <后段.mp4>`：前段末帧 vs 后段首帧（说话片→接段、接段→等待、等待→动作）
  - `anchor <视频.mp4> <锚点.png> [first|last]`：视频首/末帧 vs 锚点图（接段是否真落到等待锚点）
  - `loop <等待循环.mp4>`：循环首尾帧能否无缝
  - `jumps <视频.mp4> [倍数=3]`：段内相邻帧差 > 中位数×倍数 且 > 6 即报突跳（抓硬切/跳帧）
- 判据：灰度缩 360px 宽的平均绝对差 MAD **<4 通过 / 4–8 肉眼复看 / >8 不通过**。星璃 b01/w01 实测 2.4–3.3。
- 为什么：硬切能掩盖接缝，肉眼看整片会漏（64 曾因此作废 5 段引手）。需 ffmpeg + Pillow + numpy。

## x3_heroclub_frame_edge_check.py / x3_heroclub_frame_edge_fill.py —— 俱乐部互动边框贴边体检与补边带（2026-11-10）
- 体检：`python KB\方法论\tools\x3_heroclub_frame_edge_check.py <png|目录>`，四边第0行/列 ≥99% 不透明才 PASS，另报实心边带宽。现役层视频与边框同尺寸叠放，不贴边＝视频从框外沿漏。11-10 全扫 11 张，只有艾琳娜104703/星璃104404 FAIL（已修 !5359/5360/5361）。
- 补边带：`python …\x3_heroclub_frame_edge_fill.py in.png out.png [--color R,G,B] [--rect l,t,r,b]`，自动找四边 ≥99% 压在边框上的内框矩形，矩形外垫实心深色底（默认取边框最暗10%像素中位色），原图不透明像素 0 改动、不拉伸不裁边。

## x3_grfal_fetch.py —— 按 GRFal 任务 id 轮询并下载（2026-11-10）
- `python KB\方法论\tools\x3_grfal_fetch.py <grfal_task_id> <输出路径> [轮数=40] [间隔=30]`；兼容 result 为完整 https URL 或 /api/output 相对路径，bearer 读 `~/.config/grfal-api/token_store.json`。exit 0 成功 / 2 GRFal 明确失败（打印 error 与 rescue.explanation，内容闸拦也在这）/ 3 超时。
- 为什么：poll_grfal.py 对 TTS 这类「result 是完整 URL」的任务会误判到超时；各会话反复手搓 bash 轮询。worker 交回 `pending_poll <id>` 后主 agent 直接用它（后台跑）。设 `PYTHONIOENCODING=utf-8`。

## x3_media_task.py / x3_qte_audio_mix.py —— 批量建媒体任务 / QTE 审片混音（2026-11-10）
- `x3_media_task.py <spec.json>`：按 spec 批量写 x3-media task json 到 `~\.claude\skills\x3-media\state\tasks\`（不是 .agents 那份），自动带 notes 规范；之后照常派 media-worker（同批 ≤4，错开派）。写路径一律放 spec 文件，避免 Bash 内联 python 吃反斜杠。
- `x3_qte_audio_mix.py <plan.json> <out.mp4>`：按段拼视频＋独立 BGM（循环、talk 段压低 duck_db、结尾淡出）＋环境底噪＋QTE sfx 打点（段起点＋delay），各轨先 loudnorm 归一；打印每段起止。逻辑与播放器一致（BGM 不烧进段视频）。范例 plan：`KB\产出-本地化与美术\X3\11月至尊层3QTE_20261110\星璃_104404\审片\plan_*.json`。
- ☠ GRFal 生成坑：minimax 音乐 duration 被忽略（90s 只出 16.6s）→ 循环 BGM 用 lyria 或 cassette；ElevenLabs 音效「飞吻唇音」被内容闸拦；音效偶尔近乎无声（峰值 -41dB），下载后先 volumedetect，弱的用「Clearly audible, close-miked foley」+prompt_influence 0.7 重出。

## x3_seg_colormatch.py —— 段视频/首帧对上一段末帧逐通道校色（2026-11-10）
- `python KB\方法论\tools\x3_seg_colormatch.py video <上一段末帧.png> <待校.mp4> <out.mp4>`（以待校第 0 帧算参数整段套用，保留音轨）；`image` 模式校单张首帧。逐 R/G/B 均值方差对齐，只调色不动内容，打印校前/校后 MAD。
- ☠ 规则：gpt EDIT 改过的首帧会顺带偏色（星璃 t02 偏冷偏暗，用户一眼看出「色调变了」）⇒ 生成前先 image 模式校色；表情差异校色消不掉（接缝仍 ~5.7），要补 kling 首尾帧「表情过渡接段」。

## x3_video_luma_jumps.sh（11-11 leader 7f）
- 路径：`KB\方法论\tools\x3_video_luma_jumps.sh`；用法 `bash x3_video_luma_jumps.sh <mp4> [阈值2.5]`。
- 用途：审片交用户前找亮度/色调突变点（切点偏色、拿生图 png 当定格导致的偏色）。10fps 取 YAVG，相邻帧差超阈值报 JUMP。
- 实测：阿米娜审片 14.3/18.1s（锚点图定格偏色）、星璃 28.2s（过渡段→t02 偏亮）。正常场景切换也会报，需人眼复核。

## x3_seg_luma_lock.py —— 段视频逐帧亮度锁定（2026-11-10）
- `python KB\方法论\tools\x3_seg_luma_lock.py <in.mp4> <out.mp4> <目标YAVG|ref:参考图.png> [--ramp-from Y0 --ramp-frames N]`：逐帧 RGB 乘增益把平均亮度锁到目标（通常 ref:上一段真实末帧/下一段首帧），流式处理、保留音轨。
- ☠ 实测：OmniHuman（video_avatar）说话片开头 ~8 帧自己渐亮 3–4（看起来像淡入）；kling 首尾帧接段缓慢变暗 ~2。切点 0.2s 跳 ~6，用户对「突然变色」很敏感。⇒ 拼片前对说话片/接段锁亮度；验收＝成片 signalstats YAVG 逐帧扫描，任意 0.2s 窗口变化 <2（星璃 v3 修后最大 1.04）。配 x3_seg_colormatch.py（通道色相）。

## x3_talk_pause_trim.py —— 说话片裁段尾（2026-11-10；☠台词内停顿别用它剪，会口型叠影→生成前压驱动音频）
- `python KB\方法论\tools\x3_talk_pause_trim.py <in.mp4> <out.mp4> [--max-pause 0.35] [--tail 0.25] [--xfade 3]`：silencedetect(-42dB) 找台词内长静音，在静音段内挑灰度 MAD 最小的帧对切掉多余部分并 xfade+acrossfade；段尾话说完只留 tail 秒。
- 坑：打印的切点 MAD 是「被切开两帧」的差，6–7 也常常肉眼无感（交叉淡化后单帧步长 ≤2.8，低于原片自然动作最大步长）——以成片逐帧步长+抽帧条复看为准。无声段（等待循环/动作尾）别用它截尾，改用 ffmpeg `select='not(between(n,a,b))'` 抽静止段中间帧，保住循环首尾和下一段接缝。

## x3_qte_review_hint.py —— 审片 QTE 提示叠加（2026-11-10）
- `python KB\方法论\tools\x3_qte_review_hint.py <in> <out> --kind swipe|hold|tap --text "滑动解开外袍" --p0 x,y [--p1 x,y --ctrl x,y]`：等待段叠操作示意，审片专用（游戏内提示由 QTE 播放器画）。审片规则：等待只播一遍+叠提示。
- ☠2026-11-10 ffmpeg `-shortest` 吞帧坑：`x3_seg_luma_lock.py`（rawvideo 管道+音轨）和 `x3_qte_audio_mix.py`（最后 mux `-c:v copy`）带 `-shortest` 时会丢掉末尾 4 帧左右——星璃 t01/t02 的「闭嘴」帧被吞，成片停在张嘴上，接段又照着张嘴首帧生成。两个工具已去掉 `-shortest`；验收时对比各段 nb_read_frames 之和 == 成片帧数。另：取末帧别用 `-sseof -0.05`（常常一帧都不出、静默不报错），用 `select=eq(n\,N-1)`。

## x3_qte_tone_match.py / x3_qte_bg_audit.py —— 成片影调回拉 / 逐段背景+抖动体检（2026-11-11）
- `python KB\方法论\tools\x3_qte_tone_match.py <in> <out> <基准图> [--strength 0.7 --mid-strength 0.5 --win 48]`：对整片逐帧 p5/p50/p95 平滑后拉回基准帧，修「越做越亮/发灰」，连续不跳。
- `python KB\方法论\tools\x3_qte_bg_audit.py <plan.json>`：逐段背景暗部/对比/饱和与 t01 的差 + 背景高频抖动残差。☠推镜段的抖动读数会虚高（缩放被当位移）；人物微抖用「二阶差/一阶差」比值看，修法＝慢段 tmix 1-2-1，别用 vidstab。
- `x3_qte_repeat_scan.py <mp4>`（重复段+0.25s 亮度窗口）、`x3_qte_mouth_sheet.py <mp4> <out.png> x y w h [t0 t1]`（嘴部 0.1s 拼图）：QTE 交片前三查的后两查（2026-11-11 从临时脚本固化）。

- `x3_client_csc_check.py` **11-10 加 `--add <新目录或.cs>`**（可多次）：新建目录里的 .cs 不在 csproj 已覆盖目录，autoadd 扫不到会静默漏编。☠11-10 网页活动宿主案再证：基线有声明级 CS0234 时，往 WebActivityHost/UIGiftPack 方法体注假错**一条都不报**⇒本工具在 dev 基线上不可用作结论，直接走 `x3_frozen_rsp_compile.py`（dev 模板 `D:\X3BGPolishDev_20261105\GameMainLogic\GameMainLogic.rsp`，依赖已快照，`--allow-reference-root D:\X3BGPolishDev_20261105`，不读主仓）。
- **x3_tsv_row_diff.py**（2026-11-11）— 两个 ref 间 tsv 逐行对比（按首列 ID 列 +/-/~ 和改动列名）：`cd C:\x3-project && python x3_tsv_row_diff.py <线上DLC sha> origin/dev_festival ActvOnline__ActvOnline Pack__Pack Item__Item`。☠判「内容上没上线」必须按内容比，df 的「dev 重做」提交 sha 不同但内容可能已在 master。
- **x3_sbs_white_residue_fix.py**（2026-11-11）— 无母片时直接修成片 SBS（左彩右 alpha）的白底残块/白边：自动去「近白低饱和+贴近透明区」连通块 + 外缘 1px choke + 边缘去白溢；被身体包住的白空隙用 `--roi x0,y0,x1,y1@f0-f1`（左半坐标，限帧）；`--preview N` 只出第 N 帧深浅底前后对比。☠全图自动规则不能扩大到「被围住的白」——会伤皮肤高光/浅金发丝，必须手框+限帧。验纱裙：比修前后裙区 alpha 均值。首例星璃 104405（KB `黑五英雄皮_设计稿_20261014\R10_私密\白边修复_20261111\`）。 用法：`python x3_sbs_white_residue_fix.py 原.mp4 修.mp4 --roi x0,y0,x1,y1[@f0-f1] ... [--crf 20] [--edge-band 3] [--no-edge-clean] [--preview N]`；框内=白底软抠像（☠别硬挖连通块，发丝成黑斑），框外默认全身轮廓边缘色外扩去点边。星璃现行参数 `--roi 185,290,300,440@0-75 --roi 185,290,300,440@195-240 --roi 155,335,370,450 --crf 20`。
- **x3_sbs_white_edge_scan.py**（2026-11-11）— SBS 全片全身白边热点扫描：每 N 帧深底合成、轮廓带内近白低饱和非暖色标红，出联系表 + 热点 csv（按 头/肩颈/躯干手臂/腿/裙摆 × 左右汇总）。用户只说「有白边」不给位置时先跑它；配 `x3_sbs_white_residue_fix.py`（v4 起默认带全身外轮廓去点边：边缘色外扩 3px + 轻抗锯齿，`--no-edge-clean` 关）。
- **x3_currency_per_dollar.py**（2026-11-11）— 道具在各礼包里每美元给多少个（中位/最低/最高+样例），给节日代币估价、横比两期礼包：`cd C:\x3-project && python -X utf8 x3_currency_per_dollar.py 3791001 1242 --ref origin/dev_festival`。☠Pack.Price 是 PackPrice 表 ID 不是美元（105=$4.99/115=$99.99），美元=PackPrice.Dollar/100。

## x3_onepiece_build.py —— 互动视频「一条成片」审片总装（2026-11-11）
- `python x3_onepiece_build.py <plan.json> <out.mp4>`：一条画面（可在 QTE 停点换接重出的后半段）+ QTE 停点往返循环与提示 + p11 字幕/玩家回应 + 人声(原声窗口或豆包克隆句)/BGM 压 0.71/底噪/音效 + -20 LUFS；`<out>.json` 记时间轴与响度原值→新值。plan 时间写「拼接后、循环前」的秒，循环造成的顺延工具自己算。
- 取代按段拼接的 `x3_qte_audio_mix.py`（拼接路线已被用户否决）。配方页 `KB\方法论\活动程序开发\互动视频_一条成片配方_Seedance严格首帧.md` §7 §8。
- `x3_qte_ui_overlay.py <clean.mp4> <clean.mp4.json> <out.mp4>`：把「浪漫·爱心」新 QTE 界面逐帧叠到 `ONEPIECE_NO_UI=1` 出的干净底片上，音频直接拷贝。参数 `--speaker/--labels/--sides below,left,right(照游戏json hintSide)/--hold-sec(长按填充)/--kiss-up/--kiss-dx(吻避脸)`；上滑按 p0→p1 方向画。☠吻默认位置常压脸，叠完抽帧看（艾琳娜上移110，星璃上移150左移50）。
- `x3_voice_split_phrases.py <in.wav> <out前缀> [阈值dB] [最短停顿秒]`：把一句配音按停顿切成短语 wav，配合 `x3_onepiece_build.py` 的 `voice.clips` 把豆包配音贴到原片说话窗。

- `window_context_monitor.py [--watch 300] [--yellow 220000 --red 350000]`(2026-11-12 leader 建)：各 Claude/Codex 窗口当前上下文占用+自动压缩次数，红黄绿灯判「该开新窗口」；Claude=transcript 最后一条 usage(input+cache_read+cache_creation)，Codex=rollout 最后 token_count/model_context_window；--watch 只报新进红灯的窗口，给 Monitor 用。☠压缩阈值实测不固定(464k/228k 都触发过)，所以压缩次数也算判据。

## x3_video_sharpness_curve.py / x3_video_crop_strip.py —— 互动视频交片自查（2026-11-12）
- `x3_video_sharpness_curve.py <video> <t0> <t1> [offset]`：逐帧 Laplacian 方差（720×1280 灰度）。查接缝「突然糊一下」；数值随景别变，只比切点两侧/同一画面。
- `x3_video_crop_strip.py <video> <t0> <t1> <step> <x> <y> <w> <h> <cols> <out.png> [offset]`：定区域逐帧裁切拼条图带时间标签。对嘴型、看男主露脸、看跳变。
- `x3_onepiece_build.py` 11-12 起成片写完自动删自己的 %TEMP%\onepiece_*（ONEPIECE_KEEP_TMP=1 保留）。

## x3_voyage_bg_grid_fit.py —— 大富翁(ActvVoyage)背景×棋盘格子贴合度量（2026-11-12）
- `measure <bg.png>...`：量椭圆内面外接框和边线外沿；`islands <png>...`：量岛屿件主体框；`overlay <bg> <island_dir> <prefix> <out>`：按 prefab 坐标叠 24 格，生成 1080×1920 叠图。
- 坐标换算：`bg_x=270+gx/2`，`bg_y=480-(60+gy)/2`。格子坐标来自 df 的 UIActvVoyage.prefab GridGroup，prefab 改了要更新 GRID 列表。
- ☠格子环（岛屿主体宽 517）比所有背景的椭圆（390–430）都宽，万圣也压出 16 格。新背景能不能看是看越界区够不够暗平：对标 nightrose 亮度≈30、纹理≈17、边线亮度≈113。新出背景图前先跑 measure。实例：`D:\KB_录屏过程稿\产出-数值设计\X3_11月黑五节日\大富翁地图穿帮_20261112\measure\对比表_万圣vs黑五.md`。

## x3_video_drift.py / x3_video_zoom_smooth.py —— 互动视频「人漂移」量+修（2026-11-12，艾琳娜 v7c）
- `x3_video_drift.py <video> <t0> <t1> [mask_xmax=500]`：用 SIFT 逐帧量人物区域相对前一帧的 scale/dx/dy。用来查「人往后漂/突然缩放」。如果连着出现 scale=1.0000 且 inl 很高，说明是重复帧（seedance 原片约每 4 帧重复 1 帧）。☠ 只量了锐度不等于对过位，交片前两样都要量。
- `x3_video_zoom_smooth.py <段A> <段B> <A输出> <B输出>`：首尾帧双锁的生成段，有时会被尾帧把拉远全挤到段尾。这个工具不重出，而是逐帧绕不动点数字放大（只放大不缩小，不露黑），把景别改成平缓变化；B 段前 1s 匀速放回 1.0。☠ B 段不能按测量值补偿，测量里混有人物自己的走动，按测量补会出约 8% 的回弹。
- `x3_voyage_bg_refit.py <bg> <island_dir> <prefix> <out_dir> <tag>`：在原背景上按格子真实占位重画暗盘面和细金线，出 A 椭圆出血 / B 超椭圆两版，附叠格子图和指标 json（盘面亮度/纹理/边线亮度/越界）。☠盘面要连旧椭圆一起盖住。

## x3_onepiece_gamepack.py —— 一条成片 → 6c QTE 播放器游戏包（2026-11-12，艾琳娜 v7d FINAL）
- `x3_onepiece_gamepack.py <plan.json> <built_qte.json> <out_dir> <hero_id> [layer=intimate] [lang=cn]`，产出两部分：
  - `Video/HeroClubVideo/<json.video>`：无声的游戏视频，不含定格、提示、字幕；
  - `Audio/HeroClubQte/<skin>/`：qte json，加上 bgm/amb/sfx/voice 的 ogg。
- ☠ json 里 line.t 取的是字幕时间，配音在 plan 里的 at 可能更早（音频开头有静音），所以台词 ogg 要裁掉开头 t−at，工具已自动处理（艾琳娜 L2 裁了 0.45s）。
- ☠ 构建工具（build）只出审片成片和 _qte.json，不出无声的游戏视频，游戏视频要用这个工具出。

## x3_voice_line_fit.py —— 单句配音贴 dur + 归一响度 → 游戏包 ogg（2026-11-12，艾琳娜四语）
- `x3_voice_line_fit.py <in.wav> <out.ogg> --max <dur> [--lufs -16] [--gap 0.18] [--maxtempo 1.3]`：先压句中长停顿，超 dur 再 atempo 变速（≤1.3 倍，超了报 WARN），线性增益到目标 LUFS，出 vorbis 48k/192k，打印原值→新值 JSON。
- ☠ 豆包 Seed-Audio 克隆外语（audio_scene + audio_urls=中文定稿参考音）常插 1–2s 戏剧停顿：德/俄 L1 能到 5s+，`speed=1.25` 加去掉句首「...」后好很多。每句出 2–3 条，用 `transcribe_audio` 反查词（德语曾念成 "Bin ich"），用 librosa pyin 中位音高对照中文（约 200–220Hz）。
- ☠ 游戏包人声 ogg 按 -16 LUFS（和中文 line 同口径，json 混音比例按这个配）；审片成片整体才是 -20。
- `x3_voice_median_f0.py <wav/ogg...>`：用 librosa pyin 算中位音高和 p10–p90，用来判断克隆的外语配音和中文是不是同一个声音、年龄感有没有跑偏。
- ☠ 用 onepiece_build 出审片时，C 盘满了会在最后 mux 阶段失败（No space）；`TMP/TEMP` 指到 D 盘。

- `x3_main_repo_wip_backup.py`（11-12 d8）：共享主仓切分支前全量备份工作区（status 原文 + SHA、改动和未跟踪文件的真实字节逐个 SHA256、删除清单、bin ProtoGen），生成 rollback.ps1（回退后 status SHA 必须一致）。用法 `backup|verify <repo> <out>`、`status-sha <repo>`。首用：主仓升级 dev（KB `X3_11月黑五节日\主仓升级dev_20261112\方案.md`，§5 是增量拉取命令）。

## x3_hardcoded_date_scan.py —— 节日配置「写死上线日期」排查（2026-11-12）
- 用法：`python x3_hardcoded_date_scan.py [ref=origin/dev_festival] [组号,逗号分隔] [行名关键字正则]`。先按 ActvOnline GroupId + 行名关键字圈出节日行，追它们引用的 TimeCycle，列出 TriggerType=1（绝对时间）或 DurationType=2（固定结束）的；再扫这些节日行里写着具体日期的单元格。
- ☠非 ActvOnline 的行只按行名关键字圈，`Skin.UnlockDate` 这种行名不带节日字样的会漏 ⇒ 另跑 `git grep -E "2026[-/]1[0-2][-/][0-9]{2}" <ref> -- gdconfig/tsv` 兜底。
- 判定口径：家具/门头的 ShowTime 代码只认 TimeCycle，属于结构性例外；套装/皮肤的 UnlockDate、预购的「开始 + N 小时」是合法用法；OapTopUp 的 StartTime/EndTime 只给退款守卫用，不控制开期。黑五实例见 KB `X3_11月黑五节日\第一周×今日合入_审查_20261112\写死上线日期排查.md`。

- `x3_sbs_matte_residue_check.py <mp4> [--every 30] [--mark out.png]`（11-13）：SBS 透明视频抠像残留体检——彩色半边近白且 alpha>200 的连通块 >150px 即白底没抠掉（黑五传说艾琳娜白斑）；有残留 exit 1。可直接喂 LFS 对象路径。

## x3_audio_detonal.py / x3_audio_spec_cmp.py —— AI 生成音轨分层去杂音 + 频谱对比（2026-11-16，星璃长吻）
- `python x3_audio_detonal.py in.wav out.wav [--lo-cut 900 --tonal-gain 0.08 --res-gain 0.35] [--low-gate 0.16] [--blob t0,t1 --blob-gain 0.4 --blob-p] [--click-tilt 7000]`：HPSS 拆谐波/瞬态/残差，只压低频谱波（哼鸣/配乐残留）和残差，`--low-gate` 在没有 1.5–6k 瞬态时把低频压掉，瞬态（唇音等目标声）不动。之后自己 loudnorm 到目标 LUFS。
- `python x3_audio_spec_cmp.py out.png a.wav b.wav …`：每条出 线性0–12k + 对数50–2k 两行，看横向条纹（有音高杂音）和宽带团块（气声）。
- 案例/判据：`KB\方法论\案例_AI音轨去杂音_星璃长吻_20261116.md`。☠去噪后响度会被抬，给人比时目标段要对齐到原版 ±0.5dB。

## x3_lipsync_patch.py —— 对嘴型输出按时间贴回原成片（2026-11-16，⚠️画质不够已被否，仅留作通用拼接工具）
- ✅11-16 晚加 `--full`（窗内整帧替换+3帧渐变）+ take 改流式读（整段读进内存会被系统杀）= Seedance 四语嘴型定稿在用；前置补帧用案子里的 `seedance_retime.py --ref`。
- `python x3_lipsync_patch.py base.mp4 out.mp4 --patch "段起点秒|对嘴型.mp4|x0,y0,x1,y1|on秒|off秒"`（| 分隔防盘符冒号）：按时间取帧（处理 25fps 重采样），只把框内「扣中位差后」变化区软遮罩贴回，on/off 窗外不动，帧数/帧率与原片一致。
- ☠video_avatar 嘴区糊，厚涂成片贴回=穿帮（用户 11-16 否）；见 reference_x3_hero_skin_video_production 末节。

## x3_qte_lipsync.py —— 互动视频中文→外语嘴型成片一条链（2026-11-16）
- `python x3_qte_lipsync.py cfg.json plan|submit [a,b]|fetch|select|voice|json|video|plans`；cfg 例在脚本末尾，实例=`多语嘴型_20261116\lipsync_cfg.json`。SOP=`KB\方法论\X3互动视频_多语嘴型SOP.md`。
- 选段按时间轴自动算（贴「必须说完」往前 4s、盖住中文开口、开口不早于上个停点）；体检自动挑条写 picks.json；video 步内部调 x3_seedance_retime + x3_lipsync_patch --full。☠单进程跑。

## x3_seedance_retime.py —— Seedance 视频编辑 89 帧补回 96 帧（2026-11-16）
- `python x3_seedance_retime.py in.mp4 out.mp4 --ref 原段96帧.mp4 --sharpen 0.5`：DP 内容对齐找 Seedance 真丢帧处，只在那插运动补偿中点帧（minterpolate 48fps 取奇数帧），流式不占内存。☠别用 setpts+fps（复制帧=每 0.55s 一顿）；不给 --ref 的均匀插会错位一帧再追上。

## x3_sbs_finalize.py 第 6 参 black（2026-11-16）
- 女仆俱乐部 `HeroClubVideo/RoleF*_idle_sbs.mp4` 左半是黑底直通色（不是皮肤展示的白底）⇒ 传 `black`；已处理色键底噪 alpha<12 清零（否则反预乘放大成青白色块）。

- **x3_table_bytes_splice.py**（2026-11-17，节日折扣券 !5700 实机）— 共享主仓/本地服 ProtoGen 里别人有在途改动时，按 ID 只把分支导出的几行拼进现有 `.bytes`（`table --base --patch --ids --out`），i18n 只追加 key（`i18n`，支持 `a|b` 合并键），`md5` 改清单对应行。表结构=field1 行数 + field2 {ID,行}（顺序是导表字典序，非按 ID）+ field3+ 二级索引原样保留；无改动时逐字节等于原文件（已验）。☠新增行进不了二级索引 ⇒ 只适合替换已有行或只按 ID 查的表（Item/PackAllowance/Pack），ActvTask/Reward 这类按索引查的别用它加新行。叠加/还原范例 `D:\x3coupon_overlay\overlay.py`（snapshot/apply/restore，客户端+服务端三 bin）。

- **x3_loopback_rec.py**（2026-11-17，多语嘴型实机）— 给 x3_game_rec 的无声录屏配上系统声音（WASAPI loopback，依赖 `pip install pyaudiowpatch`；本机 dshow 找不到音频设备）：`p=start(wav)`→`sync=sync_unity()`→rec.start…stop/build→`stop(p,wav)`→`mux(frames,video,wav,sync,out)`。没声音的时段按墙钟补静音（loopback 在静音时不出数据块），所以 wav 第 0 个样本对应开录墙钟。Unity 要先 `EditorUtility.audioMasterMute=false`，录完恢复原值。验声画同步用案子里的 `av_check.py`：录屏帧与成片逐帧匹配，再用配音 ogg 做互相关，实测偏差 +0.03~0.16s。
- **x3_i18n_bytes_append.py `--override`**（11-17）— 已有 key 原地替换 entry（只换那条，其余字节不动），用来改已有译文。☠ 不能对重复 key 再追加：客户端 LocalizationInnerDictMessage 用 Dictionary.Add 读 map，重复就抛异常、卡在启动 Tip。☠ 共享主仓的 AllTableDataMd5.txt 可能早就和 bytes 对不上（11-17 时 16 个语种里 15 个不符，游戏照常跑）：不符的不改清单。旧版边算边写，中途断言失败会留下半截；现已改为先全部算完再统一写。

- **disk_cleanup.py + disk_cleanup_rules.py**（2026-11-17，三盘清理统一入口）— `scan`（三档清单：可直接删/需确认/保留）/ `auto [--execute]`（默认 dry-run，只执行可直接删）/ `report [--dry-run] [--force]`（C<15G、D/E<20G 或 C 盘录屏≥1G 钉钉报警附前 10 大候选）。规则写在 `disk_cleanup_rules.py`（RULES 列表 + PROTECT + THRESHOLDS_GB），改规则不改代码。覆盖旧 jsonl 搬 D、`%TEMP%\claude\<hash>\<会话>`、D/E 过程目录、全盘 x3 worktree（忽略 .githooks）、录屏过程稿、C 盘录屏检测。删除走 safe_delete（先拆 junction 不跟随）。☠活跃会话保护只取 tool_use 输入，盘点类会话（>30 个候选单位）忽略。详见 memory KB\方法论\三盘空间自动清理.md。
- competitor_gallery_review.py：竞品外显图库 leader 审查（拆 demo index.html 的 resource-data → 每组接触表 + ledger.csv 待填 verdict + summary.md）；标准见 KB\竞品节日限定知识库\美术资产\外显预览_审查合格标准.md
- competitor_gallery_standard_page.py：生成竞品外显「分类→表现→案例」标准页（单文件 HTML，X3 基准+竞品案例，SECTIONS 里改案例）；☠两个工具都用 flat() 铺底再转 RGB
- x3_branch_has_mr_content.py：查某分支（audit 正式包 / master / dev）是否含指定 MR / 提交的**内容**（提交号对不上时逐文件比 blob，tsv 比新增 / 删除行）；用法 `python -X utf8 x3_branch_has_mr_content.py audit-2026-11-18 --mr 5856 --sha 62cc950`
- codex_reports_watch.py：盯 CodexDispatch\reports 里指定 Codex 窗口的新回报，只把「完成 / 阻塞 / 待leader / 交验」这类行打出来，给 leader 的 Monitor 用（30 分钟到期就重挂）
- `x3_gpt_review_queue.py list|diff <iid>|done <iid> 阻断|通过`（11-23）：GPT 代码审查专员窗口的取单工具，只列改到代码文件且没审过的 opened MR，diff 只导代码部分（走 GitLab API 不 checkout），一个 MR 只审一次（记 `~/.x3-gpt-review-done.json`）。派单见 `CodexDispatch\drafts\20261123_新Codex_GPT代码审查专员.md`。
- `weekly_workflow_topics.py <输出txt>`（11-23）：列最近 7 天 Claude 会话首/末条用户话，用于每周按模块给工作流分类。
- `x3_port_row_loss_check.py <repo> <base_rev> <tsv...>`（11-23）：把功能搬到另一条分支后（git apply --3way / 搬行）检查 base 的每个首列键是否还在，i18n 按 | 拆开比；输出每张表 lost/changed/added，末行 PASS/FAIL。适用于没有 MERGE_HEAD、x3_merge_lossaudit 用不了的场景。
- `x3_aics_reply_custom.py <ticketId> <html> [--send]`：给 AICS 工单发一条自定义客服回复。不带 --send 只打印最后 3 条消息，先确认有没有人已经回过。工单附图 URL 在 `ticket-message-all` 的 `files[].url`，用 curl 下载即可（11-24）。
- **x3_exchange_remaining.py** `<uid> <AO号> [--since]`：玩家在某兑换店各档已兑/剩余次数+货币收支/回收核账（会员补兑换客服单用，CS-307409 实测）。
- **build_color_compare.py**（`KB/产出-数值设计/X3_12月圣诞节/英雄换装_圣诞皮肤规划_20261125/区分度改稿_20261126/`）：传说→至尊彩图对比页生成器；内含绿幕半透明抠图（按绿溢量估 alpha + 反预乘减去绿幕色），薄纱、冰晶、发丝透绿都能还原。☠只适用于配色里没有绿色的角色。

## window_idle_dingtalk_watch.py —— 各功能窗口停了/等你反馈 → 钉钉私聊（2026-11-26）
- 用途：Claude/Codex/Gemini(agy) 窗口一轮做完空闲≥N分钟、进程退出、疑似卡住，或在等用户（权限框/AskUserQuestion/末尾提问/Codex写阻塞待确认）时钉钉通知；计划任务 ClaudeWindowIdleWatch 每 5 分钟跑 `--once`。
- 参数：`--once`(必带) `--dry-run`(只打印判定表) `--test`(附全量判定表发测试) `--idle-min/--stuck-min/--feedback-min/--bg-max-min` `--no-quiet` `--exclude`；持久改阈值写 `KB\_自动流水\window_idle_watch\config.json`。
- ☠判据：不用 mtime（NTFS 不刷新），一律读文件尾最后 timestamp；Codex 锁文件「读得开=死锁」；Codex 子代理线程(thread_source=subagent)不报；agy 的 send_plain busy 不可信只用来认窗口，后台任务只算 60 分钟内起的。
- 去重：state.json 按窗口记 turn（Claude=最后助手 uuid / Codex=turn_id / agy=step_index），新一轮才重报；安静时段的「停了」直接记已看过、早上不补报；发送失败不记已报，下轮重试。

## x3_heroclub_video_skin_collision_scan.py（2026-11-27 建）
- 只读扫俱乐部视频/遮罩「RoleF{英雄}_{皮肤ID}」撞号：HeroSkin 全历史（df gdconfig/ + 并入前 4528e1fc48e tsv/）× 资源首次入库日期。`python x3_heroclub_video_skin_collision_scan.py [origin/dev_festival]`。
- 输出需人工判读：觉醒皮前缀改名、新英雄首发皮「资源早于配置行」通常是同款；真撞号实例=101703（!6299 已合 df 611dc8b2b7b）。见 [[reference_x3_heroclub_interact_mask]] 末节。

- ☠(11-30) `x3_dlc_has_fix.py` 内部会对 C:/x3-project 跑 git fetch；主仓事故恢复期禁用，改为读 Jenkins 构建记录拿 DLC 对应 commit + 在 worktree 里 `git merge-base --is-ancestor` 判定。
- ☠(11-30) 签到/登录类活动格子只显示奖励包首行（UIHelper.Activity.cs:152 endowItems[0]），多奖励天要让首行 PreviewItem 填主打物+Name 写主打物（万圣 62906 先例；黑五 62910 漏了=表情不显示 AI-45898）。
- `x3_atlas_baseline_recon.py`（2026-12-01）：Unity 图集自动维护改写了主仓的脏 .spriteatlas，且原文没备份时，按基线 sha256 重建（四段 HEAD/当前组合枚举）。☠ 正解是开工前 cp 原文。
- `x3_memorial_card_icon_from_face.py`（2026-12-01）：用纪念卡 face1 生成 256 卡片小图标（minAreaRect 量倾角，按 IoU 选旋转方向，沿用参考图阴影），不要直接拉伸。
- `x3_unity_lease.py`（2026-12-02）：单机共享 Unity 看板+租约（status/claim/release，带锁、先读后写、写前备份，最后一行 RESULT JSON，退出码 0/1/2/3）；用法和派单规矩见同目录 `x3_unity_lease_README.md`，禁止手改登记 json。
