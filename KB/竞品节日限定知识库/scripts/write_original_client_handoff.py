"""Refresh the reader-facing handoff from the current verified gallery, never pending captures."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
from core_appearance_scope import CORE_CATEGORIES
assert [r['id'] for r in CORE_CATEGORIES]==['city','march_fx','march_emote'],'Historical emote-scope writer retired; use write_abc_gallery_handoff.py'
ROOT=Path(__file__).resolve().parent.parent
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
CASE=ROOT/'美术资产/LA_真机展示/原客户端续取证'
ap=argparse.ArgumentParser();ap.add_argument('--close-gif-scope',action='store_true');ap.add_argument('--verification',type=Path,default=CACHE/'city_client_verification/online-verification.json');args=ap.parse_args()
scope_note='用户最新要求按原资源GIF版本收口，已停止实拍扩展；09:30总结未按时提交，现已补交，未补造缺失整点记录。' if args.close_gif_scope else '最新范围只有主城皮肤、行军特效、行军表情；每款优先补齐三类，独立缺口保留后按网页顺序继续。原客户端MP4或原资源动态还原+线上PASS均可；主城特效、铭牌、聊天、头像框与旧行军皮肤停止扩展，已有媒体留在归档入口。当前禁止Unity，不恢复AWM Editor。已按推荐执行，可调。'
proof_path=args.verification
proof=json.loads(proof_path.read_text(encoding='utf-8'))
target=CACHE/'demo/index.html'
assert proof['result']=='PASS' and proof['online'] and proof['copy_binding_checked']
assert proof['views'][0]['tested_targets'][str(target)]==hashlib.sha256(target.read_bytes()).hexdigest()
ids=sorted(k.rsplit('-',1)[-1] for k in proof['original_client_previews'])
still_ids=sorted(k.rsplit('-',1)[-1] for k in proof.get('original_client_stills',{}))
stills={i:json.loads((CASE/f'原客户端截图_{i}.json').read_text(encoding='utf-8')) for i in still_ids}
assert all(r['reviewed'] and r['accepted_as_screenshot'] and not r['accepted_as_video'] for r in stills.values())
still_note=f'另有{len(stills)}款头像框原客户端截图已接库，按最新轻量静图标准交付，不再要求补MP4或GIF；已有月卡、财富之光及伯爵视频保留。静图轻量批当前7/12可核、5款原设备占用未取，未称全收齐；整批静图线上验证见avatar_light_verification_20261119/online-verification.json。'
evidence={i:json.loads((CASE/f'原客户端实拍_{i}.json').read_text(encoding='utf-8')) for i in ids}
assert all(r['accepted'] and r['reviewed'] for r in evidence.values())
index=json.loads((ROOT/'美术资产/八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
lookup={r['key'].rsplit('-',1)[-1]:r for r in index if r['key'].startswith('last_asylum-skin-')}
cities=[i for i in ids if lookup[i]['kind']=='主城外观'];auras=[i for i in ids if lookup[i]['kind']=='主城特效'];plates=[i for i in ids if lookup[i]['kind']=='铭牌']
unique=len({evidence[i].get('source_chain',{}).get('world_path',i) for i in cities})
leases=json.loads(Path(r'C:\ADHD_agent\KB\方法论\活动程序开发\X3云Unity接入_20261117\awm_device_lease.json').read_text(encoding='utf-8-sig'))['devices']
s21=leases['R5CR30YEZ2F']
s21_note=f"S21当前登记由{s21['current_owner']}使用，至{s21['expected_return']}；不等同原LA续测" if s21['state']=='in_use' else 'S21本窗口登记已释放，后台另以AWM为准'
fold=leases['RFCW70RHYGA']
fold_note=f"Fold当前登记由{fold['current_owner']}使用，至{fold['expected_return']}" if fold['state']=='in_use' else 'Fold本窗口登记已释放，后台另以AWM为准'
sequence_note='P&S初始行军原序列还原仍以独立凭据和线上检查为准。'
sequence_path=ROOT/'美术资产/P&S_初始行军原序列还原_20261119.json'
if sequence_path.is_file():
    sequence=json.loads(sequence_path.read_text(encoding='utf-8'))
    if sequence.get('status')=='published_online_verified':
        sequence_web=json.loads((CACHE/'core_scope_verification_20261119/online-verification.json').read_text(encoding='utf-8'))
        assert sequence_web['result']=='PASS' and sequence_web['online'] and sequence_web['archive_gif_and_video_retained']
        assert sequence_web['views'][0]['tested_targets'][str(target)]==hashlib.sha256(target.read_bytes()).hexdigest()
        sequence_note='P&S初始默认双步兵原序列GIF保留归档：8帧/0.8秒、原间距/轴心/阴影；本批线上验证归档播放与复制army。不是新三类中的行军特效或行军表情，P&S没有实拍MP4。'
emote_proof_path=CACHE/'la_spine_emote_verification_20261119/online-verification.json'
emote_proof=json.loads(emote_proof_path.read_text(encoding='utf-8'))
assert emote_proof['result']=='PASS' and emote_proof['online'] and emote_proof['html_sha256']==hashlib.sha256(target.read_bytes()).hexdigest()
emote_note=f"LA新增11款具名行军表情原Spine GIF，合计{emote_proof['frames']}帧；逐款核MapSkinInfo→MapEmoji→world prefab→原骨骼/图集/纹理，复制实际world资源名。本地与线上播放/完整周期下载/复制均PASS。六项无名基础表情另列，未计具名11款；2D还原不含世界宿主及Unity专用模板/描边Shader，非客户端实拍。"
extension_note='Last Z旧包观察15分钟仍Loading；Dark War旧包正常取消更新后600秒仍为更新提示，均未到外显。两轮安装均核原先不存在、Success、版本/双安装时间/时区后，只卸本窗口新包；清理exit0、pm path为空、其它应用不变，S21 12:31与Fold12:36已释放。凭据见真机验证/20261119_LastZ_动态外显续取证与20261119_DarkWar_动态外显续取证/README.md。'
d=leases['5a6cd7d3'];active=d['state']=='in_use'
now=datetime.now().astimezone();stamp=now.strftime('%m月%d日%H:%M')
other_kinds=list(dict.fromkeys(lookup[i]['kind'] for i in ids if lookup[i]['kind'] not in ['主城外观','主城特效','铭牌']))
extras=''.join('、'+kind+str(sum(lookup[i]['kind']==kind for i in ids))+'款' for kind in other_kinds)
count=f"主城{len(cities)}条配置（{unique}种外观）、特效{len(auras)}款、铭牌{len(plates)}款{extras}，共{len(ids)}段"
device=f"OnePlus本窗口登记使用中，期限至{d['expected_return']}；此登记不是全局调度锁" if active else 'OnePlus本窗口登记已释放；后台是否空闲另以AWM为准，安装身份见最新已验片段凭据'
disk=' / '.join(f'{drive}余{shutil.disk_usage(drive+chr(92)).free/2**30:.2f}GiB' for drive in ['C:','D:'])
rows=['# LA 已验原客户端实拍清单','',f'更新时间：{now.isoformat()}。仅收当前线上 PASS 的条目；{count}。原四目标4/4，616帧原资源GIF另计。','', '| ID | 名称 | 类型 | 秒数 | 实拍凭据 |','|---|---|---|---:|---|']
rows += [f"| {i} | {lookup[i]['name']} | {lookup[i]['kind']} | {evidence[i]['duration_seconds']:.3f} | [原屏、原片、SHA与来源](原客户端实拍_{i}.json) |" for i in ids]
rows += ['', '## 另列：原客户端截图', '', still_note, '', '| ID | 名称 | 凭据 |', '|---|---|---|']
rows += [f'| {i} | {lookup[i]["name"]} | [截图、job与配置来源](原客户端截图_{i}.json) |' for i in still_ids]
rows += ['', '1018/1019为限时/永久两个入口，共用复兴城堡资源；1001配置isAnimated=false，资源动态仍未确定。铭牌以实拍凭据motion_observed区分是否观察到动画。', '', f'线上验证：`{proof_path}`；{device}；{s21_note}；旧LA包03:35核当时不存在，现态未重核，本轮未卸载；{disk}。', '', '每段约20秒正常未拥有预览，不证明已拥有、激活、整套组合或从相位零开始的完整原周期。独立播放器缺口另见总接管入口。']
(CASE/'已验实拍清单_20261119.md').write_text('\n'.join(rows)+'\n',encoding='utf-8')
body=f'''- **原资源GIF版本已交：黑鸦堡垒、诡奇小屋、幻想之城、惊魂号四款，共616帧完整周期，原资源标签保留。** [公司登录图库](https://demo.tap4fun.com/gamelab-skin-library_c201/)；[交付范围与夜班收口](LA_真机展示/原客户端续取证/原资源GIF版_夜班收口_20261119.md)。
- **本批核心三类：LA主城13条配置/12种外观已验，行军表情具名11/11已验，行军特效独立配置未取到；8款×3类矩阵中整款三类全齐0/8，不以图标或静态模型补数。** 网页主筛选为三类，其他已有内容从归档进入。[三类进度矩阵](核心三类_进度矩阵_20261119.json)。
- {emote_note} [原链、方法与接管](LA_行军表情_原资源还原_方法与接管_20261119.md)。现有原资源GIF总16款/1020帧（LA主城4/616＋表情11/396＋P&S归档1/8），原客户端MP4仍36段。
- {sequence_note} [P&S来源、决策与复用方法](P&S_初始行军原序列还原_方法与接管_20261119.md)。
- 另有原客户端参考{count}，均已上线并通过播放/下载/来源切换/复制绑定验证，不计作原资源GIF。[逐款凭据](LA_真机展示/原客户端续取证/已验实拍清单_20261119.md)；[方法与复用链](LA_真机展示/原客户端续取证/原客户端实拍_方法与结果_20261119.md)。
- {still_note}
- 核心封面按G2/G4/C构图调整：{len(proof.get('references_without_screenshot_covers',[]))}条截图/待审参考移入文字列表，详情原屏与MP4保留；包括静态绑定姿态的远古之树、P&S三张拖尾道具图标。当前线上验证凭据记录`references_without_screenshot_covers`，不把网页PASS当作全部美术合格。
- LA已只读核12个world根：11个有粒子/Animator/Timeline正证据，1个未确定；组件+路径+SHA在`美术资产/LA_主城动态组件证据_20261119.json`，网页详情可查。P&S初始行军已补原序列时序与默认编队，其他65款仍缺具体原帧；另核30款主城帧数声明，其中28款mulFrame进入动态分支，当前索引完整原序列/对应图集均0，不把静图当成动态还原。取源范围与缺口：`美术资产/无Unity还原_取源与缺口_20261119.json`与`P&S_主城序列帧候选核查_20261119.json`。
- 原LA108访客免费到教堂3/诊所17/药园2，主线停“修建药材仓库”。正常路径为资料→姓名羽毛→头像框→对应外显类别→锁定缩略图；聊天气泡只取内置示例，未发送聊天。本窗口未购买、未激活、未重装/清数据；最近已验实拍附包信息中的双安装时间戳均为2026-11-18 09:06:04，后续再借仍需重核，不把历史身份当作实时状态。
- 1018/1019为共用资源的限时/永久两条配置，不算两种不同模型；1001配置isAnimated=false，但资源动态仍未确定，未补造主体动作。每段先独立看全部有效接触表样本，再另一次接库；约2秒抽帧，不从5×2格子数推断恰好10帧或精确时间。2004及5007仅接受r2，首条退回/重连遮挡录像未发布。
- 地图表情可正常进入，但选中锁定“疑问”只改标题/选框，上方仍为原六槽轮盘，未取得目标独立预览；没有录成实拍、没有激活或发送。[疑问入口缺口](LA_真机展示/原客户端续取证/地图表情_未取得实际预览_20261119.json)。其它表情与入口未因此一概判阻塞。
- {device}；{s21_note}；{fold_note}。S21旧缓存job173528的LA目标包于03:35只读核当时不存在，本轮未卸载，历史执行者/时间未知。后续核实时lease与本任务归属，再取新屏；不沿历史坐标盲点。
- 头像框轻量批见`LA_真机展示/原客户端续取证/头像框轻量批_20261119.md`；5款缺图不再等待或补录像。{extension_note}
- {disk}；<5GiB停大图/Unity batch，<1GiB停取屏。896重复目录未删、旧01a1e464定时任务未改。无新APK下载/构建，无项目仓、网络、付费或账号变更。
- DW两行军仍缺Unity2021.3.58f1，不恢复AWM Editor。LA混合PS/Timeline的独立主城FX仍缺完整组合环境；纯Spine表情已通过官方4.2兼容runtime还原，不能据此宣称混合FX修好。SS缺完整安装输入，WOS现有1.33.9/304强制更新。{scope_note}
- AWM按用户最新规则看整体占用率动态增减；午休与晚间优先，深夜空闲可充分并行，不固定一台上限，不抢占他人在途任务。本案仅真机边界仍有效。
- 冷启动接管看[网页展示与原资源还原：模块决策、复用清单及缺口](网页展示与原资源还原_决策接管_20261119.md)。本轮模型复制值核查数量：{len(proof.get('static_model_copy_bindings',{}))}条，结果与精确模型键在当前线上凭据`static_model_copy_bindings`。
'''
p=ROOT/'美术资产/原资源动态还原_接管.md';s=p.read_text(encoding='utf-8');s,n=re.subn(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',f'## 当前执行状态（{stamp}）\n\n'+body,s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
pns_method='P&S_初始行军原序列还原_方法与接管_20261119.md'
linked_files=['核心三类_进度矩阵_20261119.json','LA_行军表情_原资源还原_方法与接管_20261119.md']
for linked in linked_files:body=body.replace(']('+linked+')','](../../'+linked+')')
p=CASE/'handoff.md';s=p.read_text(encoding='utf-8');local=body.replace('LA_真机展示/原客户端续取证/','').replace('](网页展示与原资源还原_决策接管_20261119.md)','](../../网页展示与原资源还原_决策接管_20261119.md)').replace(']('+pns_method+')','](../../'+pns_method+')');s,n=re.subn(r'## 当前执行状态[^\n]*\n.*?(?=\n## )',f'## 当前执行状态：{now.strftime("%Y-%m-%d %H:%M")}\n\n'+local,s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
for linked in linked_files:body=body.replace('](../../'+linked+')','](美术资产/'+linked+')')
readme_note=f'**动态外显最新（{stamp}）：** 核心=主城皮肤/行军特效/行军表情；LA具名表情11款原Spine GIF新增上线PASS，原资源GIF累计16款/1020帧，原客户端36段保留。LA行军特效未取到独立配置，8款×3类不补数。[三类矩阵](美术资产/核心三类_进度矩阵_20261119.json)；[唯一接管入口](美术资产/原资源动态还原_接管.md)。'
p=ROOT/'README.md';s=p.read_text(encoding='utf-8');s,n=re.subn(r'\*\*动态外显最新[^\n]*',readme_note,s,count=1);assert n==1;p.write_text(s,encoding='utf-8')
p=ROOT/'进度.md';s=p.read_text(encoding='utf-8');s,n=re.subn(r'## 2026-11-19 外显夜班主线[^\n]*\n.*?(?=\n## )',f'## 2026-11-19 外显夜班主线（{now.strftime("%H:%M")}）\n\n'+body.replace('](LA_真机展示/','](美术资产/LA_真机展示/').replace('](网页展示与原资源还原_决策接管_20261119.md)','](美术资产/网页展示与原资源还原_决策接管_20261119.md)').replace(']('+pns_method+')','](美术资产/'+pns_method+')'),s,count=1,flags=re.S);assert n==1;p.write_text(s,encoding='utf-8')
print(json.dumps({'verified_count':len(ids),'cities':len(cities),'unique_city_appearances':unique,'auras':len(auras),'nameplates':len(plates),'handoff_updated':True},ensure_ascii=False))
