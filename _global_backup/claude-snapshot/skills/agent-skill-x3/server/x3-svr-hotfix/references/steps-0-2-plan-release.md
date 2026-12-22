# Step 0-2：预检 / 改动确认 / 全服释放

> 所属 skill：`server/x3-svr-hotfix`，主文件见 `../SKILL.md`。
> 何时读本文件：跑 Step 0、Step 1（唯一确认卡点）、Step 2 释放时。
> 门禁唯一真相源是 `hotfix_cli.py state --env <env>` 的输出，本文只讲操作，不复述门禁判定细节。

## 标准流程(用户:"热更 master 分支配置到线上 xx 服")

### Step 0 环境自检 + 预检(只读)

```bash
cd <skill目录>/scripts
python hotfix_cli.py check-env --env gold                                   # 先跑,缺 env 就向用户要,补进 .env 再跑一次
python hotfix_cli.py state --env gold                                       # 上一轮流程残留?有没有没跑完的热更
python hotfix_cli.py apps --env gold --type PlayService --server <目标服>   # 服存在?Run?同主机影响面
python hotfix_cli.py build-info --limit 5                                   # 最近 master Release 构建 + commitId
python hotfix_cli.py build status --env gold                                # 构建自动触发开没开、有没有在途构建、别人(deploy)是否正冻结着
```

**check-env 非 `result: PASS` 时必须先处理,不得跳过**(见 `references/env-setup.md`;判读 grep `^result: PASS` / `^result: DEGRADED`,禁止只 grep `PASS`)。

其他检查点:

- 目标服必须 `Run`。**非 Run 的服收不到热更**,重启后跑镜像版本 —— 若存在 Down 的服要提醒用户单独跟进。
- 标准流程 Step 2 一次释放到**全部主机**,所以全部在线服下次 reload 都会拿到本次产物(生效仍由 reload 决定,不会自己生效)。`apps` 的主机分组主要用于:①认出审核服 ID(写进预期缺服名单)②用户明确要求**只定向热更某几个服、不做全服**时,核对同主机影响面并向用户明示。

### Step 1 改动范围确认(全流程唯一确认卡点，含发布登记与群通知)

1. `git -C <x3仓库> fetch origin master`
2. 取 `build-info` 最近一次 success 且 srcTarget=master 的 commitId(记为 `C_new`,即将热更的内容)。
   **⚠ `C_prev`(线上当前生效版本)禁止用"上一次构建"近似**(2026-09-18 翻车实证:距上次热更 7 天、中间几十次构建,用上一次构建当 C_prev 会把 7 天改动误判成"本次热更范围",报出假的结构变更阻断)。`state` 里上一轮 plan 的 head 同样**不许直接当 C_prev**(维护重启会换镜像但不打热更日志,state 看不见)。
   **主来源:`c-prev` 子命令(只读,先跑它)**:
   ```bash
   python hotfix_cli.py c-prev --env gold   # 输出 C_prev=<sha> + 依据;exit 2 = 有 CHECK 项,逐条处理后再登记 plan
   ```
   CHECK「无法由 plan 历史解释」的 md5 若是人工试服 / 额外验证,用 `note-reload` 登记后重跑(troubleshooting #53;工具做的单服 reload 已自动登记)。**审核服**(gold 默认 9998 / Map 审核服 9999,`.env` 的 `X3_AUDIT_SERVERS_<ENV>` 覆盖)GM 拒收 reload、不参与热更;它随发版部署但部署时刻常与主组不同,版本天然与主组不一致,`c-prev` 直接忽略它:不报版本不一致 CHECK、不进 `MAIN_BASE_OLDEST`、不落 `cprev_exclude`,只输出一行 `[note] 审核服 … 不参与热更,已忽略`(`canary` 自己另外排除审核服,不会选它试水)。偏离服名单(部署版本不一致的服 + 已登记 reload 的偏离服)`c-prev` 会**全量落 state**(输出里另有一行 `cprev_exclude=N 个偏离服已落 state`,人读的 CHECK 行只列前几个):Step 4 的 `canary` 默认读它自动排除,**不必手工照抄 CHECK 行传 `--exclude`**(仍可用 `--exclude` 追加)。
   推导链:kadmin 应用信息的 `LastDeployTime` → 该时刻前**最后完成**的 success master 构建(tag master 每次 success 覆盖,部署拉到的就是它)→ 叠加部署之后的 Play 全服热更(state 的 `_plan_history` + 当前 plan/allserver)→ 用 Loki 扫部署后至今的 `Reload Start`(只扫部署之后,不再无上限回扫)。plan 历史解释不了的 md5,Play 下先用 igame GM 记录补上他人 / 其他机器做的全服(经 Loki 核实生效);最后一次全服之前的未知 md5,只要该服之后又跑过最后一轮全服的 md5,就算已被覆盖、不再拦结论(2026-11-03 gold:GM 7014 之后零 reload,但更早 4 轮他人全服认不出,整体判 UNKNOWN、没做反查);最近一次全服未登记时自动 C 源反查 C_prev(附 CHECK,配置基线由试水 verify 兜底;纯配置差异的构建 md5 相同,反查取全服前最后完成的那个,可能比实际释放的晚,释放时刻可用 `oops-recent` 核);仍解释不了的才判 `UNKNOWN`,依据会写明未做 C 源反查。主组部署早于回看窗口时自动翻倍 `--limit` 重拉(上限 400)。各服部署在不同构建之后也会报 CHECK(版本不一致)。
   - **2026-09-24 翻车实证(为何不再靠人记忆)**:用户答"昨晚部署",执行者补成"最后一个成功构建"393916 `c1e26f78`(13:58 UTC 才开始构建);实际 118 个服部署于 10:50–11:29 UTC,当时已完成的最后一个 success 是 393824 `6a818c17`。差出的 1 张表(UnionResearchCfg)直到试水 verify 才暴露。`c-prev` 对当天数据回放给出 `6a818c1716ae`。
   - **C 源(md5→commit)的盲区**:它只对齐 **Hotfix 代码**的 script_md5。纯配置差异的两个构建 md5 完全相同,C 源交叉通过也分不出是哪个构建 —— 不能拿它确认配置基线。
   `c-prev` 报 `UNKNOWN` 或不可用(kadmin 不通)时,退回下面的人工三源交叉:
   - **A. Loki 当日探针**:查北京时间今天 `** Reload Start` 的 `scriptMd5`(注意时区:`from` 必须从昨日 16:00Z 起,否则漏掉北京时间凌晨段;单次查询限 1d1h,超限必须分段;后台任务**必须等跑完再读输出,禁止读中间结果下结论**;统计口径遵守 troubleshooting #40:单段≤6h,服务端把 `--limit` 钳到 1000,百服规模单次全量必静默截断):
      ```bash
      # 北京时间今天分段扫(单段≤6h;FROM=北京今日0点,NOW=现在;Git Bash;日期禁手写):
      # FROM 用 epoch 纯算术锚定(零时区依赖——Git Bash 的 date 解析无视 TZ 环境变量,
      # TZ="Asia/Shanghai" 前缀与 'yesterday 16:00' 在跨 16:00Z 边界时都会差 8h/24h,已实测):
      # 分段文件写独立临时目录(勿在 cwd 直接 rm -f seg_*.jsonl,会误删用户同名文件):
        NOW_S=$(date -u +%s)
        FROM_S=$(( ( (NOW_S + 28800) / 86400 ) * 86400 - 28800 ))  # +28800=+8h 北京时
        STEP=21600  # 6h
        SEGDIR=$(mktemp -d)  # 防旧分段污染本次 C_prev(重走 Step 1 是常态);跑完可 rm -rf "$SEGDIR"
        S=$FROM_S; I=0
        while [ "$S" -lt "$NOW_S" ]; do
          N=$((S + STEP)); [ "$N" -gt "$NOW_S" ] && N=$NOW_S || true
          F=$(date -u -d "@$S" +%Y-%m-%dT%H:%M:%SZ); T=$(date -u -d "@$N" +%Y-%m-%dT%H:%M:%SZ)
          logcli query '{env="prod",module="PlayService"} |= "** Reload Start"' --addr=http://47.254.84.111:3100 --org-id=1090-x3-9a0d24f0 --from="$F" --to="$T" --limit=1000 --output=jsonl > "$SEGDIR/seg_$I.jsonl"
          echo "段 $F ~ $T: $(wc -l < "$SEGDIR/seg_$I.jsonl") 行"
          I=$((I+1)); S=$N
        done
        # 跨段去重汇总 scriptMd5(逐段肉眼对 md5 会漏,见 troubleshooting #40):
        # 零命中 exit 1 属正常(今天没热更过),加 || true 防 agent 误判为命令失败;字符类含 A-F 防服务端大写
        grep -ho 'scriptMd5=[0-9a-fA-F]\{32\}' "$SEGDIR"/seg_*.jsonl | sort -u || true
      # 示例:FROM=2026-09-18T16:00:00Z(北京今日0点=UTC昨日16点);某段行数 == 本次 --limit 即视为截断,把该段再对半拆(见 troubleshooting #40)
     ```
     有命中 → 线上今天热更过,记下该 md5;零命中 → 只证明"今天没热更过",**不能证明版本没变**(维护重启不打这条日志),继续看 B。
   - **B. 维护确认**:`c-prev` 已给出部署对应的构建时,只作交叉核对;`c-prev` 不可用时**必问**"线上今天是否停服维护/重启过?维护后跑的哪个 commit/哪次构建?"。用户只答时间(如"昨晚")**不许自行补成某个构建** —— 拿时间去对 `build-info` 的 `finished` 列:部署时刻前最后完成的 success 才是候选。⚠ `build-info` 时间是 **UTC**,用户说的是北京时间,先减 8 小时再对。
   - **C. md5→commit 对齐**:拿 A 的 md5 去 `task-log --history-id <构建id> --grep "md5-info"` 反查是哪个构建的 `GameServer.Hotfix script_md5`(路径 A 可用时);对不上或路径 A 不可用 → `C_prev` 记为 `UNKNOWN`,diff 只做参考,**不许凭它报"结构变更阻断"**,改走"用户给单号/功能名→只核该改动是否在 Hotfix+纯改值范围内"的小口径路径,大范围阻断结论必须等 `C_prev` 落实后再下。
3. 核对 `C_new` 是否已包含用户要上线的提交(`C_prev=UNKNOWN` 时本条改走 b):a) `C_prev` 已知:`git -C <x3仓库> log --oneline C_prev..C_new -- client/Assets/Res/Config/ProtoGen server/GameServer.Hotfix server/MapServer.Hotfix server/CenterServer.Hotfix client/Assets/Scripts/CSSharedHotfix`;b) `C_prev=UNKNOWN`:不依赖 C_prev,直接验 `git -C <x3仓库> merge-base --is-ancestor <用户要上线的commit> C_new`(是祖先即已包含),diff 明细只做参考、不下阻断结论。
4. 变更明细(配置表级,`C_prev=UNKNOWN` 时本条只做参考,不下"结构变更阻断"结论):`git -C <x3仓库> diff --stat C_prev..C_new -- client/Assets/Res/Config/ProtoGen`(bytes 是 LFS 指针,diff 只能看出哪些表变了,**列级变更看不出**)。一致性检查:有 bytes 变更时 `AllTableDataMd5.txt` 必须同时变更(它是服务端 ReloadTable 的差异对比索引),bytes 变了而它没变 = 导表异常,停下来查(`C_prev=UNKNOWN` 时仅记录、不据此阻断)。⚠ 配置变更只看 `ProtoGen` 这一个目录:`gdconfig/Tools/table_exporter/**/temp_master/` 下的 bytes 是导表中间产物,不进镜像、不算配置变更(09-24 曾被误读)。
5. **主工程检查**(`C_prev=UNKNOWN` 时同上,只做参考不下结论):`git -C <x3仓库> diff --stat C_prev..C_new -- server/GameServer server/MapServer server/CenterServer server/ServerCommon server/Libs client/Assets/Scripts/CSShared` —— 有 diff → 按铁律 3 处理:向用户说明这些改动**不随热更生效**(需发版);用户目标仅为配置/Hotfix 生效时继续,期望主工程生效时停止。`VersionControl.cs` 的版本号 bump 是导表 merge 固定伴随,属预期噪声。
   **5a. 主程序集签名检查(反方向,命中即停,不适用"说明后继续")**:第 5 条防"主工程改了但不随热更生效";本条防 Hotfix 代码引用了**线上主程序集里没有的成员** —— 主工程新增/改签名的 public 成员不随热更上线,线上跑的仍是旧 `GameServer.dll`,Hotfix 执行到该方法时 JIT 抛 `MissingMethodException`/`MissingFieldException`。reload 载入程序集时不会报,所以 verify 照样 PASS,要等玩家走到那条代码路径才炸。
   - **基线用 `c-prev` 输出的 `MAIN_BASE`(部署 commit),不是 `C_prev`**:主程序集只随部署更换。`C_prev` 若是上一轮热更的 head,那么部署之后、上一轮热更已经带上的主工程改动并不在线上主程序集里,`C_prev..C_new` 会漏掉它们。`C_prev=UNKNOWN` 时 `MAIN_BASE` 照样给出,本条**不受** UNKNOWN 豁免。
   - **各服部署版本不一致时**(`c-prev` 有「跑的不是 …」CHECK),若少数服跑的主程序集比主组更老,`c-prev` 会多输出 `MAIN_BASE_OLDEST=<commit>`:要覆盖全部服,就用它代替 `MAIN_BASE` 作基线;否则热更前把这些服排除。审核服已被排除,不会触发它(见第 2 条)。值为 `UNKNOWN` 表示老部署早于回看窗口,需加大 `--limit` 重跑。
   - diff 主程序集的全部来源(`server/MakeLink.py` 链进 Game/Map/Center 主工程与 ServerCommon 的路径都算;`server/Libs/TfwProtobuf/Protobuf/protobuf-net` 是 symlink,diff `server/Libs` 看不到它的目标,所以单列 `client/Packages/com.tfw.protobuf@1.0.1`,该包 2026-09 仍有改动):
     ```bash
     git -C <x3仓库> diff MAIN_BASE..C_new -- server/GameServer server/MapServer server/CenterServer server/ServerCommon server/Libs \
         client/Assets/Scripts/CSShared client/Assets/Scripts/Protos \
         client/Assets/TFWCore/Script/Common client/Assets/TFWConfig/FrameworkProtos \
         client/Packages/com.tfw.protobuf@1.0.1
     ```
   - 从 `+` 行逐个找出**新增或签名变更**的 public 成员(属性/字段/方法/类型;改参数或返回类型 = 旧签名消失,同样算),每个都在 Hotfix 侧 grep 引用:
     ```bash
     git -C <x3仓库> grep -nw '<成员名>' C_new -- 'server/*.Hotfix/*' client/Assets/Scripts/CSSharedHotfix
     ```
     ⚠ pathspec 必须写成 `'server/*.Hotfix/*'`:带通配符的 pathspec 按完整路径匹配,`'server/*.Hotfix'` 不会展开成目录,结果恒为零命中(已实测)。主程序集没有 `InternalsVisibleTo`,Hotfix 只能看到 public,internal/private 不用查。
   - **豁免**:①`const` 字段与枚举值(编译期内联进 Hotfix dll,运行时不解析;`static readonly` 和新增的枚举**类型**不豁免)②`**/Client/**`、`*.Client.cs`(`server/common.targets` 的 `<Compile Remove>` 剔除,不进服务端程序集)。
   - **高发来源:kv 表(如 `ConstCfg`)新增 key**。导表会改 `.proto` 并在 `CSShared/Common/Cfg/CfgProtos/*.cs` 生成新属性,但从表的角度看"没有增删列",第 8 条问题②很容易被答"没有"。
   - **命中 → 停止**,告知用户:要么等发版,要么请作者改成不依赖新成员的写法。实例(gold 2026-10-09,X3NEW-3693 `2e2dba77c16`):`ConstCfg` 新增 key 生成了 `MechaHealPotionPatchVerAndroid/IOS`,`server/GameServer.Hotfix/PlayerMeta/BasicMeta.ClientVersion.cs` 直接读取;部署 commit `311e3799cdac` 的 `ConstCfg.cs` 中零命中。当时靠人工审查拦下,作者改为在 Hotfix 内写常量(`35453bd0b3a`)。按本条命令回放:`311e3799cdac..2e2dba77c16` 的 diff 列出这两个新增属性(其余新增都是 `const`,豁免),grep 命中 `BasicMeta.ClientVersion.cs:189`;对 `35453bd0b3a` 再 grep 零命中。
6. 若 origin/master 领先于 C_new 且领先部分含配置/Hotfix 改动:需要一次新的镜像构建。**构建由 master 新提交自动触发,通常不必手动发起** —— 先 `build-info` 看有没有已在 `executing` 的、其 commit 正是你要的那个;确实没有再手动触发(kadmin dev-inner `Dockerfile-构建服务器镜像-Release`,srcTarget=master,可用 test-env-prepare-x3 的 kadmin_api 执行)。等 success 后重新走本步骤。
   **时延预期(准点热更排期必看)**:gdconfig push → 导表机器人把 bytes 提交进 x3-project master 约 **3 分钟** → 自动触发的镜像构建约 **8 分钟**。即"配置 push"到"可以开始释放"约需 **15 分钟**;若要求全服在某个整点生效,按 Step 2-6 再留 20 分钟(全主机释放一次 + 试水 reload + 10 分钟观察期 + 全服 reload),**排期时从整点往前倒推至少 40 分钟**。
7. **服务类型作用域(铁律 6)**:默认只热更 PlayService。`C_prev` 已知时跑一次下面的 diff,看有没有改动会进 Center/Map 的 Hotfix 程序集(`C_prev=UNKNOWN` 时本条跳过,作用域只按用户明示决定):
   ```bash
   git -C <x3仓库> diff --name-only C_prev..C_new -- server/CenterServer.Hotfix server/MapServer.Hotfix \
       client/Assets/Scripts/CSSharedHotfix/Common client/Assets/Scripts/CSSharedHotfix/Map client/Assets/Scripts/CSSharedHotfix/Center
   ```
   ⚠ 路径不能只写 `server/{Center,Map}Server.Hotfix`:`server/MakeLink.py` 用 symlink(不进 git)把 `CSSharedHotfix/Common` 链进 Game/Map/Center **全部三个** Hotfix 工程,`CSSharedHotfix/Map`、`CSSharedHotfix/Center` 分别链进 Map/Center,只 diff `server/` 下看不到这些改动。只有 `CSSharedHotfix/Game` 不影响 Map/Center。实证(gold 2026-10-09,构建 395404 对 395247):唯一改动是 `CSSharedHotfix/Common/Utils/MechaUtils.cs`,Map/Center 的 script_md5 都变了,而旧路径 diff 零命中,导致误报"Map/Center 无改动"。
   交叉核对(更直接):两次 `task-log --history-id <C_prev 构建 / C_new 构建> --grep "md5-info"`,比较 Map/Center 的 script_md5,变了就是有改动。
   - **各服务版本对照(实证)**:`c-prev --type PlayService` 末尾会附「各服务版本对照」(Center/Map/Kvk 的部署构建 + 部署后登记的 reload),某服务与 Play 的 C_prev 不一致时打 `[note]`(**不是 CHECK,不改 exit code**:默认只更 Play,每轮都会落后)。Step 1 汇报里把这几行原样带上,并在本条 diff 命中 Center/Map 时点名:"Center 还停在 <版本>,Play 已到 <版本>,以下改动在 Center 未生效"(2026-10-23 gold:别人先对 Play 全服热更而没动 Center,Center 里 `CActvOnline.I(109401)` 为 null 的根因)。UNKNOWN 表示部署后有本机没登记的 reload,按 `note-reload` / `task-log md5-info` 反查。
   - **零命中**(绝大多数情况)→ 汇报里带一句"本次按默认只热更 game 服(PlayService),未动 Map / Center"即可,**不要问用户**。
   - **先剔除只影响 md5 的命中**:用 `git diff -U0` 看改动行是否全部落在 `#if _CLIENTLOGIC_ ... #endif` 内。服务端各 csproj/targets/props 都没有定义这个宏,块内代码在服务端编译时被剔除,只是 md5 walk 把它算了进去(script_md5 会变,服务端行为不变)。全部在宏内的文件,提醒里注明「仅客户端逻辑,不影响 Map/Center 功能」即可,不要把它当作需要一并热更的理由。⚠ 只有 `#if _CLIENTLOGIC_` 到下一个 `#else`/`#elif`/`#endif` 之间的行可剔除;落在 `#else`/`#elif` 分支或 `#if !_CLIENTLOGIC_` 块内的改动是**服务端实际编译的代码**,不能剔除(CSSharedHotfix 下 169 个文件有 `#if !_CLIENTLOGIC_`,177 个文件的 `_CLIENTLOGIC_` 块带 `#else`/`#elif`,很常见)。判断时看包住改动行的最近一个条件指令,不要只看文件开头。实证:同一次 395404 里 `CSSharedHotfix/Map/UnitComp/Troop/TroopUnitHelper.cs`(c0d372abba5,+26 行)全部位于第 33-447 行的 `#if _CLIENTLOGIC_` 内。
   - **有命中** → 依然按只更 Play 继续,但提醒必须点名具体文件:"以下改动会进 Center/Map 的 Hotfix 程序集(含 `CSSharedHotfix/Common` 的共享改动),只热更 game 服不会在 Center/Map 生效;需要一并更请明说"。**不阻塞流程**,用户不表态就按只更 Play 走完。
8. **向用户展示**:变更表清单 + 提交记录 + 变更人 + 上一步的作用域提醒,并问三件事:①改动与预期一致吗 ②gdconfig 侧确认过无增删列/改类型吗(**kv 表如 `ConstCfg` 新增 key 也要报**:它会改 `.proto` 并生成新属性,等同新增列;Hotfix 是否读取已由 5a 机械检查,这里由人确认来源)③Hotfix 代码改动(如有)在支持矩阵内吗(新增 Meta/改 TData/改 MetaName/新 Msg 均不支持)。**并写明授权范围**:"确认后将自动执行:冻结 master 镜像构建(仅 gold;期间全组推送不自动出镜像,热更完成后恢复并补构建)→ 全主机释放 → 试水服 reload → 10 分钟观察 → 全服 reload → 验证收尾 → Google Sheets 登记 → 钉钉群结果通知,中途不再询问(异常即停)"。**用户确认后才继续 —— 这是全流程唯一一次停下等回复**,这次确认同时授权上述线上操作,确认后一路跑到全服完成(铁律 1)。**若 diff 含 `Server.bytes` / `ActvOnline.bytes` 且对应合服批次**(合服约 2~4 周一批,配置先进 master 再随热更上线是常态),按 `references/troubleshooting.md` #55 判读后再问 —— 默认不拦,但要按那条点名 Center 风险。

   同一次确认里附上 [release-trace.md](release-trace.md) 的表格预填内容与服务器通知模板，确认本次操作人、实际环境/服务/服范围与更新摘要；告知验证结束后会据实更新表格并发正式发布群。后续动态结果以验证证据补齐，不预写“成功”，也不为登记/通知另设中途确认。

9. **用户确认后,先冻结镜像构建**(gold 且 `--image-tag master` 必做;dev/beta 不强制,理由见 SKILL.md 铁律 8;实现与记录和 `x3-svr-deploy` 共用,kadmin 侧依据见 `../../x3-svr-deploy/references/build-freeze.md`):

   ```bash
   python hotfix_cli.py build freeze --env gold --apply
   # 等 master 导表(X3导配置)结束 → 关自动触发 → 等在途构建 → 确认 tag master 当前指向的成功构建
   # 导表最长等 40 分钟,在途构建最长 30 分钟:前台 timeout 上限 600000(10 分钟)只覆盖短等待,status 显示有导表或在途构建时必须后台跑
   # exit 3 = 还在等、超时了(导表超时开关没动;在途构建超时开关保持关闭),重跑同一条命令接着等
   ```

   - **先等导表**:导表把配置产物推回 master,开关先关的话这次推送会被拦,镜像缺配置(依据见 `build-freeze.md`「关开关前等 master 导表」)。要不要等,在跑 `--apply` 之前问用户:`build status` 列出导表就先问。问完用 `--export-wait yes|no` 显式传(不读 stdin;不传时后台默认等);用户不要这次导表的配置时用 `--export-wait no`。排队项现在带分支(jolt 2026-10-30 起):别的分支排队不影响本轮;没有 `branch` 的(手工触发 / 旧版 jolt)最多等 5 分钟即放行并告警。jolt 不通 → exit 4,原样转告用户,不要直连 Jenkins。
   - **这里的 exit 3 与 oops-recap 的 `[PENDING]` exit 3 无关**:这里表示冻结在等导表或在途构建,重跑 freeze;oops-recap 的 3 表示 playbook 还在跑,重跑 oops-recap。

   - **为什么**:master 是覆盖式 tag。Step 1 讨论到 release 之间只要有一次构建成功,release 就会拉到用户没确认过的内容;以前只能靠 release 的 tag 核对事后拦下、重跑 plan。冻结后 release 提交前会核对 master 仍是冻结时确认的构建,不满足 exit 4。
   - **确认的构建就是下一步 plan 的 `--head`**。它不是 Step 1 给用户看的 C_new(讨论期间又出了构建)时,工具打印 `≠ plan 登记的 head`(plan 已登记时)或 release 的 tag 核对拦下 → 把多出的提交向用户补确认(铁律 1「范围变更再确认」),再重跑 plan。
   - **最后一个 master 构建失败不中断**(和部署不同):认 tag 实际指向的最近一个成功构建,并列出其后失败的构建 —— 它们的提交不在本次镜像里;用户要的改动若在其中,先修好构建再来。近 30 条里没有任何成功构建才中断并恢复开关。
   - **关不掉开关**(token 缺失 / 过期、权限不足):工具打印「⚠⚠ 需要操作人手工关闭构建自动触发」,**原样转告用户**,用户拨完后重跑同一条命令。token 续期用 `refresh-kadmin-token`;`freeze` 要求 token 剩余不少于 12 小时。
   - **恢复**:`verify-all` PASS 时自动恢复(定向热更为 `observe-gate` PASS),并补触发冻结期间被拦的推送。`verify-all` CHECK_REQUIRED、observe ABORT、放弃本轮时保持关闭并提示,处理完执行 `build thaw --env gold --apply`。回滚需要出新镜像,也要先 thaw。
   - 冻结期间全组的 master / master_bugfix 推送都不会自动出镜像。如果 deploy 也在冻结,两边共用一份记录(持有者 `deploy:<env>` / `hotfix:<env>`),最后一个收尾的才打开开关。

10. **冻结后登记 `plan`(必做,否则后面全是瞎跑)**:

   ```bash
   python hotfix_cli.py plan --env gold --base <C_prev> --head <C_new> \
       --repo <x3仓库> --note "<本次热更目的>"
   ```

   它做两件事,都是后面步骤的地基:
   - **门禁基准**:`release` 必须在 plan 之后提交,否则会被判定为"上一轮的旧释放"而拒绝 —— 这条专治"配置还没同步进 master/镜像就开跑"。
   - **生效校验基准**:把本次 diff 出来的配置表清单存下来,`verify` 会拿它跟试水服日志里的 `ReloadAllLoadedCfgByFilenames` 逐张比对。**只看 "N tables reloaded" 的数字是查不出"改动没生效"的**(N 是该服已载入版本与新产物的差异数:大于 plan = C_prev 偏晚,试水 verify 按 `EXTRA` 拦下;为 0 = 产物没到位而你以为正常)。
     - 纯 Hotfix 热更(无配置改动)传 `--tables ""`,此时生效校验改看 `LoadHotfixAssembly: load success`(显式登记/不传 `--base` 时须再加 `--hotfix-changed`,见下 UNKNOWN 分支)。
      - **每跑一次 plan = 开启新一轮**,改动范围变了会清掉上一轮的 release/试水/观察记录,避免旧记录把门禁蒙混过去。
      - **范围偏差补登记(不清进度)**:试水 verify 报 `EXTRA`(实际载入了 plan 未登记的表 = C_prev 偏晚)时,**停下向用户说明多出的表及来源 commit**,这是铁律 1 的「范围变更再确认」。用户确认上线 → `plan --env gold --amend-tables <表,逗号分隔> --amend-reason "<用户确认内容>"`,只并入表清单、保留 release/试水/观察进度(`state` 显示补登记记录),再按提示用原 `--reload-epoch` 重跑试水 verify;用户不同意 → 停止热更。全服之后不接受补登记。
      - 降级模式 Step 0 用户选缺席继续时,plan 追加 `--degraded-ack <缺席key,逗号分隔>`(例 `--degraded-ack X3_OOPS_COOKIE,wss`;大小写不限,`X3_` 前缀可省),`state` 可见,最终汇报复述。**改动范围不变时仅补 ack 不会清空本轮进度**(走到全服门禁才发现缺 ack 也可直接补,无需重做释放起全流程)。
    - **C_prev=UNKNOWN 时改用显式登记(不传 `--base`,否则 `git diff UNKNOWN..head` 直接崩)**:
      ```bash
      python hotfix_cli.py plan --env gold --head <C_new> \
          --tables "<配置表清单,逗号分隔,相对 ProtoGen 的路径>" --note "<本次热更目的>"
      # 纯 Hotfix(无配置变更)必须再加 --hotfix-changed,否则 verify 恒为 UNKNOWN 且全服门禁会拦:
      # python hotfix_cli.py plan --env gold --head <C_new> --tables "" --hotfix-changed --note "<目的>"
      ```
      清单来源:用户单号/功能名对应的改动,或目标 commits 逐个 `git show --stat` 汇总(merge commit 不用 `^!` 口径)。**用户既给不出单号又给不出 commit → 停在 Step 1,不得登记、不得 release**(小口径无米下锅)。`AllTableDataMd5` 一致性同样逐 commit 核,不对大 range 下结论。

11. **释放前预登记服务器热更行**：以 `env + 本轮 plan.ts` 生成固定批次号，将已确认的提交、范围、操作人、更新摘要写入 `X3_服务器热更`，状态为“待执行”，保存实际落行号。使用 `record-release.py --file <记录.json> --apply`；同批次后续补结果更新这一行，不新增重复行。详见 [release-trace.md](release-trace.md)。

### Step 2 全服释放(不设确认卡点,Step 1 确认后直接执行)

**释放一次到位,`--servers all`,不分试水/全服两次**。释放只是把产物摆到主机,不触发任何生效;灰度由后面的 reload 作用域控制(铁律 5)。

```bash
python hotfix_cli.py release --env gold --type PlayService --servers all --image-tag master          # dry-run:agent 自查 涉及主机 N/M
python hotfix_cli.py release --env gold --type PlayService --servers all --image-tag master --apply  # 自查无误直接提交,不等用户回复
```

⚠ **`--apply` 现在会内联轮询到 success 才返回**(最长 15 分钟),这是**流程阻塞点,不是可选步骤**:产物没落到主机之前,后面的 probe-md5 / 试水 reload 全都只会读到旧产物。命令返回 `✅ 释放 success` 才算这一步做完;返回 exit 2 说明释放失败,**严禁继续 reload**。

- 只有明确要并行做别的事时才用 `--no-wait`,那样就必须自己跑 `release-status --env gold --history-id <id>` 补上阻塞。
- **tag 核对(`--image-tag master` 时自动做)**:master 是可变 tag,释放拉到的是那一刻最后完成的 success 构建。提交前若它 ≠ plan 的 head → 拒绝(确认新构建是否纳入本轮后重跑 plan;确认服务端产物等价才 `--force --force-reason`);有 master 构建仍在进行会 warn,释放完成后再核一次,期间 tag 被覆盖 → 记 `tag_drift`、exit 2,门禁拦住后续 reload。(09-24 热更中途出现 394065,靠 md5 相同才没出事。)
- **构建门禁(gold 且 `--image-tag master` 时自动做;dev/beta 只在主动冻结过时做)**:提交前核对 Step 1 第 9 条的冻结仍然成立 —— 自动触发仍关着、没有在途构建、tag master 仍是冻结时确认的构建。不满足:`--apply` exit 4(可 `--force --force-reason`),dry-run 只告警。Center 单独释放时同样要过这道门禁,所以 Center / Map 要在 verify-all 之前做完(之后会自动解冻)。
- 门禁会记住这次释放的结果:`--servers` 是不是 all、涉及主机 N/M 相不相等、成功时刻。后面全服 reload 时逐条核。

dry-run 那次仍要跑,但它是**给 agent 自己核对**用的(N 是否等于 M、`--type` 是否为 PlayService、`HotUpdateTag` 是否为 master),核对通过直接接 `--apply`;把 dry-run 输出附在进度报告里即可,不要停下等回复。**只有自查发现不一致(N≠M、参数不对)才停下来问**。

- **--servers 语义**(释放按主机共享目录 `/data/x3/reload/Resource`,同主机所有服共用):
  - `--servers all`:覆盖**全部 PlayService 主机**(gold 34 台)—— **标准流程一律用这个**。
  - `--servers <服ID列表>`:只覆盖这些服所在**主机**(约 3 个服共用一台)。**仅用于用户明确要求"只热更某几个服、不做全服"的定向场景**;标准全服流程下用它 = 隐患#24。
- release 会打印 `涉及主机(N/M)`,`--servers all` 时 N 应等于 M;不等说明有主机被漏掉(如某些服非 Run),要查清再往下。
- 服务类型**默认且只有 PlayService**(铁律 6)。用户明确要求更 Map/KVK 时**仍用 `--type PlayService --servers all` 释放**,Map/KVK 产物随它一起放上主机;`--type MapService`/`KvkMapService` 是空跑(隐患#46)。Center 见 `multi-service.md`。
- 释放 ≠ 生效:只是把产物放到主机,生效完全由 reload 决定;灰度防线在 Step 4-5(试水 reload + 10 分钟观察期),不在这一步。
- ⚠ **释放后到全服 reload 前的窗口,风险面是全部主机**(一次性全服释放的代价,已接受):此窗口内任何服若发生**容器重启**或**他人 reload**,会直接带入新版本、不经试水灰度。所以 Step 2→Step 6 要连贯跑完,别中途长时间挂起;若观察期发现问题需回滚,注意期间重启过的服也已是新版本。
- **释放内容核验(免钉钉,推荐用 oops 路径)**:

  ```bash
  # 1. 找到本次的 oops workflow(x3 项目最近 20 条里筛出 hot-update)
  python hotfix_cli.py oops-recent --scan 20 --limit 5
  # 2. 核对本次执行参数(env/image_tag/ids 数量/per_nodeid_dir),抓 playbook_id
  python hotfix_cli.py oops-cmd --wf-id <上一步输出的 wf_id>
  # 3. 逐主机 PLAY RECAP:任一主机 failed>0 或 unreachable>0 → 直接 problem + exit 2
  python hotfix_cli.py oops-recap --env gold --playbook-id <上一步输出的 playbook_id>
  ```

  这三步不需要 Loki,不用等热更 reload,**释放完就能确认每台主机是否收到新产物**。需 `X3_OOPS_COOKIE`(见环境配置段)。oops-recap 判定:
  - **未见 PLAY RECAP = playbook 还在跑**:kadmin 报 success 时 oops workflow 可能仍是 processing(09-24 实测),工具默认轮询至多 `--wait 300` 秒,仍无 RECAP → `[PENDING]` exit 3,**不是 OK**。
  - 关键 TASK "从镜像解压文件到 reload 目录" 的 changed 主机数必须 = 本次释放涉及的主机数(取 state 里 release 的 host_n;`--servers all` 时即 gold 全部 34 台);RECAP 总主机数会多出取 docker 凭据的控制节点(实测 36),只有**少于**目标才报。
  - playbook 必须属于**本次** release:工具按 playbook_id 在最近 20 个 oops workflow 里找回创建时刻,早于本次 release 或找不到 → problem(拿上一轮旧 playbook 跑也会全绿,不校验门禁可被蒙混)。
  - 通过后在 state 的 release 记录落 `recap_ok_ts`,**全服门禁要求它**(铁律 7 从文档约定变为工具门禁);Step 0 已确认 oops cookie 缺席并 `--degraded-ack X3_OOPS_COOKIE` 时豁免。
- **备用路径**(oops cookie 不可用时):`task-log --history-id <上面的 kadmin id> --grep "ServerIDs|HotUpdateTag|oops-curl|执行命令成功"`。需 `X3_KADMIN_WEB_TOKEN`。**注意**:kadmin task-log 只看 kadmin **转发**的成败(转发到 oops 的 HTTP 200);真实执行结果在 oops,必须走 oops-recap 才能拿到逐主机 PLAY RECAP。
- **script_md5 不在 oops**:md5 是主机侧 notify.sh 生成并直接发钉钉的,ansible playbook 没 register 输出,所以 oops 里没 md5 —— md5 获取仍走 Step 3 决策树。
