from pathlib import Path
from datetime import datetime
import json,shutil
BASE=Path(__file__).parent
def load(name):return json.loads((BASE/name).read_text(encoding='utf-8'))
sizes=load('inventory_sizes_20261112.json')
folders={k:v for r in sizes for k,v in r['folders'].items()}
wts=load('inventory_worktrees_20261112.json')['audits']
cands=load('inventory_candidates_20261112.json')
for r in cands:r['root']=Path(r['root']).as_posix()
def gib(n):return f'{n/2**30:.3f}'
def size(path):return folders[str(Path(path))]['bytes']
def dt(t):return datetime.fromtimestamp(t).strftime('%m-%d %H:%M') if t else '无'
deletes=[r for r in cands if not r.get('excluded_root') and not r['root'].startswith(('C:/Users/linkang/Documents/','C:/验收录屏'))]
moves=[r for r in cands if r['root'].startswith(('C:/Users/linkang/Documents/','C:/验收录屏'))]
wt_candidate=next(r for r in wts if 'fishing-amina' in r['worktree'])
wtbytes=size(wt_candidate['worktree'])
low=sum(r['bytes'] for r in deletes)+wtbytes
allbytes=low+sum(r['bytes'] for r in moves)
usage={d:shutil.disk_usage(d)._asdict() for d in ['C:/','D:/']}
lines=[
'# C 盘清理清单 · 2026-11-12',
'',
f'本清单供用户/leader 决定先清哪些：**低风险候选合计 {gib(low)} GiB；全部建议（另含录屏迁 D）合计 {gib(allbytes)} GiB。只列未删，未迁移，未执行 gc/prune，也未操作共享 Unity、本地服或归属文件。**',
'',
f'- 复核时间：{datetime.now().astimezone().isoformat(timespec="seconds")}；容量扫描约 12:06–12:10，候选补测稍后。C 可用 {gib(usage["C:/"]["free"])} GiB，D 可用 {gib(usage["D:/"]["free"])} GiB。并发窗口仍在写盘，以上会变。',
'- 单位为 GiB（2³⁰ 字节）。统计普通文件逻辑长度，不跟随 junction/reparse；权限不足处单列未知。硬链接、压缩、稀疏 VHDX 会使真实释放量小于逻辑大小，因此这些是候选量，不是已经回血。父子目录只取一层计入收益，未重复加总。',
'- 开发 worktree、构建、导表、Unity 工程均留 C；仅录屏/验收视频建议迁 D。下文“删/挪”均须用户确认并由 leader 另发执行指令；执行前重查占用、远端和忽略文件。',
'',
'## 先做哪五项（均未执行）',
'',
f'1. `C:\\x3p-wt-fishing-amina-20261110`：{gib(wtbytes)} GiB。!5350 已合入 df；HEAD 已被本轮远端 df 包含，真实 dirty=0、无中间态，最后写入 11-11 19:32。未在近 3 小时其他活会话尾部找到该路径。移除前保留忽略文件清单，执行窗口再确认无人复用。',
'2. 三处旧更新下载包：tuanjiehub-updater、unityhub-updater、obsidian-updater，合计 '+gib(sum(r['bytes'] for r in deletes if 'updater' in r['root']))+' GiB。最后写入分别为 05-17、10-17、04-09；采样未见对应更新进程。',
'3. `.cache\\codex-runtimes` 内四个 `codex-primary-runtime.previous-*`：'+gib(sum(r['bytes'] for r in deletes if '.previous-' in r['root']))+' GiB。当前 node PID7496 使用无 previous 后缀的现役版本，现役版本保留。',
'4. `%LOCALAPPDATA%\\npm-cache`：'+gib(next(r['bytes'] for r in deletes if r['root'].endswith('npm-cache')))+' GiB。下载缓存；采样未见 npm install/ci 进程，但日志仍在更新，执行时若有包管理任务先等结束。Roaming\\npm 是现役全局工具，保留。',
'5. `%APPDATA%\\Code\\CachedExtensionVSIXs`：'+gib(next(r['bytes'] for r in deletes if r['root'].endswith('CachedExtensionVSIXs')))+' GiB。旧扩展安装包，10-15 后无写入；现役已安装扩展不在此范围。',
'',
'## C 盘大头（从大到小，父子重叠只用于定位）',
'',
'| 路径 | 逻辑大小 GiB | 是什么 / 在用情况 | 建议 | 计入回血 GiB |',
'|---|---:|---|---|---:|',
]
rootnotes={
'C:\\x3-project':'主仓；共享 Unity PID16548 使用 client，其他窗口正在叠加补图。主仓工作内容、Library 和服务端均保留。',
'C:\\ADHD_agent':'现役 KB/工具/媒体/记忆仓；其中 KB57.268、.git44.572。不是缓存，保留；仅下文独立候选可处理。',
'C:\\Users':'用户目录，含 AppData65.586、Documents10.831、.claude9.060、.codex7.404。仅白名单缓存可处理。',
'C:\\Program Files':'已安装软件（含 Unity 编辑器），不手删。',
'C:\\Windows':'系统目录，访问拒绝部分未计入；不手删。',
'C:\\Program Files (x86)':'已安装软件，不手删。',
'C:\\ProgramData':'应用共享数据；访问拒绝部分未计入，保留。',
}
for r in sorted([r for r in sizes if r['root'] in rootnotes],key=lambda r:r['bytes'],reverse=True):
    lines.append(f'| `{r["root"]}` | {gib(r["bytes"])} | {rootnotes[r["root"]]} | 留 | 0 |')
lines += ['', '## 主仓 .git、Unity 与其他高占用项', '',
'| 路径 | GiB | 谁在用 / 诊断依据 | 建议与理由 | 计入回血 |',
'|---|---:|---|---|---:|']
detail=[
('C:/x3-project/.git','各 X3 分支/worktree 共用；objects35.230、LFS26.916、旧 modules5.026、worktrees0.639。','留；不能把 67.870GiB 当垃圾。gc/LFS 独立维护另议。'),
('C:/x3-project/.git/objects','count-objects：松散11.87GiB、pack23.34GiB、523 packs、prune-packable2480。','留；重复对象尚未逐项计量，不承诺打包收益。当前低空闲且多窗口写 Git，不做 gc。'),
('C:/x3-project/.git/lfs','主仓及其他 worktree 的资源对象共用。','留；本轮未跑 LFS prune dry-run/远端验证，候选量未知，禁止手删。'),
('C:/x3-project/.git/modules','旧子模块对象库约5.026GiB。','留；仓库演进遗留不等于废弃，需验证所有引用/恢复需要后再议。'),
('C:/ADHD_agent/.git','count-objects：152322 个松散对象44.37GiB、pack0、prune-packable0；1个116KiB临时对象。','留；体积最大的一项后续优化机会，但压缩收益未核实，C2–3GiB不足以直接重打包；临时对象也不擅删。'),
('C:/x3-project/client/Library','18.030GiB；共享 Unity PID16548 当前打开 C:\\x3-project\\client。','留；删除会打断当前补图并触发重导入。'),
('C:/Users/linkang/AppData/Local/Unity/cache','Unity 下载包缓存，11-11 19:46 最近写入；Editor/Hub 在用。','留；待 Unity 归属释放后，可另列缓存清理，当前不算收益。'),
('C:/Users/linkang/AppData/Local/uv/cache','7.142GiB；多组 uv/uvx 进程提供 mcp-for-unity，另有 uv run main.py。','留；不为清盘停服务，不强制删除在用环境。'),
('C:/Users/linkang/AppData/Local/Claude-Data','9.085GiB，含 vm_bundles7.837GiB及当前2.1.321程序；非纯缓存。','留；VHDX不是普通临时文件，不按9GiB整体删。'),
('C:/Users/linkang/.claude','会话/项目记忆/技能，projects8.722GiB；今天仍写入。','留；会话记录不当缓存。'),
('C:/Users/linkang/.codex','会话2.764GiB、thread_history_1.sqlite2.193GiB及现役包/插件。','留；不删会话、数据库、当前运行时。'),
('C:/Users/linkang/.codex/cache','远程插件目录缓存0.120GiB，今天更新。','留；当前会话在用，收益小，暂不扩范围。'),
('C:/Users/linkang/AppData/Roaming/npm','全局 npm 包5.349GiB，Codex/OpenClaw 进程正在使用。','留；不是 npm 下载缓存。'),
('C:/Users/linkang/Documents/xwechat_files','微信7.103GiB，数据库今天活跃。','留；不手动迁移/删除消息库。'),
('C:/Users/linkang/Desktop','1.783GiB，多项声音审片视频今天仍在修改。','留；活动素材不按桌面垃圾处理，单独确认完成态再迁媒体。'),
]
for path,who,reason in detail:lines.append(f'| `{str(Path(path))}` | {gib(size(path))} | {who} | {reason} | 0 |')
lines += ['', '## 可删缓存白名单（只提案，执行前复查占用）', '',
'| 路径 | GiB | 最近内容写入 | 是什么 / 谁在用 | 建议 | 预计回血 GiB |','|---|---:|---|---|---|---:|']
for r in sorted(deletes,key=lambda r:r['bytes'],reverse=True):
    path=r['root'];desc='旧更新下载包；未见对应更新进程'
    if '.previous-' in path:desc='Codex 旧运行时回退副本；现役进程使用无后缀目录，保留现役'
    elif 'npm-cache' in path:desc='npm 下载/日志缓存；执行前等任何包安装结束，不删 Roaming/npm'
    elif 'pip' in path:desc='pip 下载/wheel 缓存；未见 pip install 进程，已安装 Python 包保留'
    elif 'VSIX' in path:desc='VS Code 旧扩展安装包；已安装扩展保留'
    lines.append(f'| `{path}` | {gib(r["bytes"])} | {dt(r["newest"])} | {desc} | 删（待确认） | {gib(r["bytes"])} |')
lines += ['', '## TEMP / 回收站 / 老仓 / 下载目录', '',
'| 路径 | 大小 / 状态 | 判断与建议 | 计入回血 |','|---|---|---|---:|',
'| `%TEMP%` = `C:\\Users\\linkang\\AppData\\Local\\Temp` | 8.378GiB（1处访问失败） | 留近期数据；其中 claude3.830GiB，大会话384c8d7b约1.015、f2a6ebc0约0.856、dbc7bf31约0.801GiB，均11-11仍写入；onepiece/qtemix等多为今天测试产物。不能整目录清。 | 0 |',
'| TEMP 顶层子目录/文件，完整后代均闲置>48h | 小于0.001GiB | 仅零碎空文件/微小数据；未检查会话归属，暂不计量；不要为几KiB动活会话。 | 0 |',
'| `C:\\$Recycle.Bin` | 当前用户C盘0字节/0项 | SHQueryRecycleBinW(C:\\)返回0；他人受保护回收站ACL不可读，不能把未知计为可清。 | 0 |',
'| `C:\\x3\\gdconfig` | 路径不存在 | 老仓已无实体；未用它做配置真源或执行旧脚本。 | 0 |',
'| `C:\\Users\\linkang\\gdconfig` | 0.256GiB，独立master仓 | HEAD4949b23509ac，末提交08-04为P2 fo配置；仅登记自身。它不是X3旧配置仓，归属/备份未核，留。 | 0 |',
'| `C:\\gdcfg-*`、`C:\\X3\\gdcfg-*`、`C:\\Users\\linkang\\gdcfg-*` | 本轮目录枚举未发现 | 旧worktree无此处可回收实体；`C:\\x3-project\\gdconfig`1.066GiB是现役主仓子目录，保留。 | 0 |',
'| `C:\\Users\\linkang\\.config\\superpowers\\worktrees\\x3-project` | 空目录0GiB | 无隐藏大worktree；不执行清空/注销。 | 0 |',
'| `C:\\Users\\linkang\\Downloads` | junction → `E:\\C盘搬迁\\home\\Downloads` | 已在E；目标约4.003GiB不占C实体，不计C收益，不删除目标。 | 0 |',
'', '## C 盘 X3 worktree 逐项（全部14个登记目录）', '',
'说明：本轮 git ls-remote --heads origin 成功，拿新鲜远端 dev/df SHA 做 ancestor 判定；远端 feature 已删时，HEAD 被远端主线包含也是已推送证据。MR 为本轮 GitLab API GET。dirty 不含 .githooks/git-hooks 常驻噪音；仍保留全部原始路径证据。无中间态不是自动允许删除，仍查本地独有提交/今天使用情况。',
'', '| 路径 | GiB | 分支 / MR / 远端 | 未提交 / 最近写入 / 在用情况 | 建议与理由 | 回血GiB |','|---|---:|---|---|---|---:|']
reasons={
'bf-coupon':'留：6个未跟踪的导表协议/生成C#，!5417合并不代表这些未提交文件可删。',
'bf-pack-video-dev':'留：!5467在途，今天10:41使用，活会话a8a4ef90提及。',
'bf-pack-video-2026':'留：虽!5465已合并，今天10:31及活会话a8a4ef90仍使用。',
'bf-week3-mech':'留：!4876在途、834项真实dirty（含LFS/包资源），不能当假脏批量处理。',
'daily-recharge':'留：5个配置/翻译真改动，且每日充值仍在验收。',
'fishing-amina':'删（待确认）：!5350已合并df、HEAD远端df可达，干净、无中间态；未见今天活会话引用。',
'fishing-opt':'留：!5327在途、10项未跟踪构建日志/结果。',
'fishing-scene':'留：4个仅本地提交，不能因干净而删。',
'heroclub':'留：leader点名在途目录，即使!5450已合并仍保留。',
'incB':'留：59个仅本地提交的演练分支，先确认唯一内容。',
'regatta-buymax':'留：1个仅本地提交，未被新鲜远端dev/df/master/qa包含。',
'regatta-tier':'留：24项真实未提交改动；旧HEAD在主线不代表新改动已备份。',
'regatta-ui':'留：3个客户端C#未提交改动。',
'webactv':'留：562项dirty、13个本地独有提交，未有MR结案证据。',
}
for r in sorted(wts,key=lambda r:size(r['worktree']),reverse=True):
    path=r['worktree'];m=r['mrs'];mrtext=', '.join(f'!{a["iid"]} {a["state"]}→{a["target_branch"]}' for a in m) if isinstance(m,list) else 'MR查询失败'
    mrtext=mrtext or '未查到该源分支MR'
    pushed='远端同SHA' if r['pushed_exact'] else ('HEAD包含于远端'+','.join(r['contained_remote_base']) if r['contained_remote_base'] else '仅本地提交'+str(r['only_local_count']))
    why=next(v for k,v in reasons.items() if k in Path(path).name)
    v=folders[str(Path(path))]
    lines.append(f'| `{path}` | {gib(v["bytes"])} | `{r["branch_name"]}`；{mrtext}；{pushed} | dirty={len(r["status_real"])}；中间态={len(r["midstate"])}；内容{dt(v["newest"])} / HEAD日志{dt(r["head_reflog_mtime"])}；业务归属linkang，具体窗口未可靠映射 | {why} | {gib(wtbytes) if "fishing-amina" in path else "0"} |')
lines += [
'', '`C:\\x3p-wt-heroclub-qte-20261111`：本轮登记及磁盘均未发现，仍按 leader 指令列“留”，不认为它是可删残留，也不替其他窗口重建/注销。',
'', '唯一 worktree 删除候选的边界：只移除 `C:\\x3p-wt-fishing-amina-20261110`，不删分支和主仓对象。3866个ignored文件已列清单：主要是gdconfig/temp_dev生成数据、导表工具build/cache、pycache和2个日志；执行前需确认日志无唯一验收结果并保存必要恢复资料。这是待复核删除建议，不是已删完成。',
'', '## 可挪 D 的录屏（保留内容，迁移后才释放 C）', '',
'| 路径 | GiB | 最近写入 / 归属 | 建议 | C预计回血GiB |','|---|---:|---|---|---:|']
for r in moves:
    lines.append(f'| `{r["root"]}` | {gib(r["bytes"])} | {dt(r["newest"])}；历史验收/模拟器录屏；当前进程未证明文件无打开，执行前复核 | 挪D（待确认）；目的地放D:\\KB_录屏过程稿\\归档迁入C盘_20261112\\，复制后SHA核对并更新使用链接，再处理源文件；不是开发目录 | {gib(r["bytes"])} |')
lines += [
'', 'D 本轮可用约'+gib(usage['D:/']['free'])+'GiB，足够上述'+gib(sum(r['bytes'] for r in moves))+'GiB媒体。桌面今天在用的审片包、KB57GiB产物库和开发目录不整体挪D；不借迁移绕过保留规则。',
'', '## 两档汇总与执行边界', '',
f'- 低风险候选：缓存 {gib(sum(r["bytes"] for r in deletes))} + 已合并且已推送、干净闲置WT {gib(wtbytes)} + 可计TEMP/回收站0 = **{gib(low)}GiB**。WT删除仍先复查ignored日志和无人复用；若不能确认，暂排除WT后只计缓存。',
f'- 全部建议：上述 {gib(low)} + 历史录屏迁D {gib(sum(r["bytes"] for r in moves))} = **{gib(allbytes)}GiB**。未把Git压缩/LFS/uv/主仓Library的未知收益塞进总数。',
f'- 以本次快照估算，只做低风险后C约 {gib(usage["C:/"]["free"]+low)}GiB，全做后约 {gib(usage["C:/"]["free"]+allbytes)}GiB；并发写盘和物理分配会影响实际值。**安全候选不足以达到20GiB空闲。**',
'- 用户/leader需要拍板的是：是否批准上列具体删除范围；是否把两处历史录屏迁D。主仓/ADHD_agent Git压缩、LFS回收、uv以及Unity缓存若要做，应另发维护单，先核收益与资源释放窗口。本单不等待维护方案也不执行它。',
'', '## 证据与接管入口', '',
'同目录机器证据：inventory_sizes_20261112.json（全盘根目录+大子目录；reparse/访问错误）；inventory_candidates_20261112.json（逐项可删/迁移容量）；inventory_worktrees_20261112.json（本轮远端、MR、dirty、中间态）；inventory_active_mentions_20261112.json（近3小时活会话尾部路径命中，未命中不等于绝对无人占用）；inventory_processes_20261112.json（进程命令）；inventory_temp_20261112.json；inventory_recycle_20261112.json；inventory_am wt_ignored_20261112.json（唯一WT候选ignored全清单）。',
'', '本轮补扫Downloads误读到E盘的记录保留于inventory_extra_20261112.json，不作为C盘容量或收益依据；候选复测已正确标excluded_root。',
'', '复用真源：KB\\方法论\\X3_C盘清理决策.md，以及reference_x3_worktree_cleanup / reference_disk_migration_20260713 / feedback_disk_c_dev_d_recordings。延续既有经验：先量.git与TEMP；真实dirty/本地独有/今天在用都保留；开发留C；媒体归D；逻辑体积、候选量、实际删除量和空闲净变化分栏。',
]
target=BASE/'C盘清理清单_20261112.md'
target.write_text('\n'.join(lines)+'\n',encoding='utf-8')
summary={'generated_at':datetime.now().astimezone().isoformat(),'low_risk_bytes':low,'all_recommended_bytes':allbytes,'cache_bytes':sum(r['bytes'] for r in deletes),'worktree_bytes':wtbytes,'move_bytes':sum(r['bytes'] for r in moves),'usage':usage,'report':str(target),'performed_deletions':0}
(BASE/'inventory_summary_20261112.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False))
