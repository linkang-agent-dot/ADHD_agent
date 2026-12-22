"""Archive the four-field local commit and independent review, without repo writes."""
from pathlib import Path
import collections,csv,datetime,hashlib,io,json,re,subprocess,sys

R=Path(__file__).resolve().parents[1];O=R/'UI配置列_2105';V=O/'配置审查'
W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
C=json.loads((O/'追加提交回执.json').read_text(encoding='utf-8'))
HEAD=C['commit'];PARENT=C['parent'];TREE=C['tree']
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
assert git('branch','--show-current').decode().strip()==C['branch']
assert git('rev-parse','HEAD').decode().strip()==HEAD
assert git('rev-parse','HEAD^').decode().strip()==PARENT
assert git('rev-parse','HEAD^{tree}').decode().strip()==TREE
assert not git('status','--porcelain')
assert set(git('diff-tree','--no-commit-id','--name-only','-r',HEAD).decode().splitlines())==set(C['files'])
for path,h in C['source_sha256'].items():
 assert sha(git('show',HEAD+':'+path))==h==sha((W/path).read_bytes())

# Read all findings verbatim, then validate their static premises on the exact tree.
rows=[];part_counts={}
for f in sorted(V.glob('ledger_part*.csv')):
 part=list(csv.DictReader(f.open(encoding='utf-8-sig',newline='')))
 part_counts[f.stem]=dict(collections.Counter(x['结论'] for x in part));rows+=part
assert len(rows)==438 and len({x['条目ID'] for x in rows})==438
verify_script=Path('C:/Users/linkang/.claude/skills/x3-config-review/scripts/verify_ledger.py')
p=subprocess.run([sys.executable,'-X','utf8',str(verify_script),str(V)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
verify=p.stdout.decode('utf-8-sig');(V/'verify_ledger_最终.log').write_text(verify,encoding='utf-8')
assert p.returncode==0 and '✅ 台账完整' in verify

paths=git('ls-tree','-r','--name-only',HEAD,'--','gdconfig/tsv').decode().splitlines()
tables={}
def table(name):
 if name not in tables:
  found=[p for p in paths if p.endswith('__'+name+'.tsv')];assert len(found)==1,(name,found)
  path=found[0];raw=git('show',HEAD+':'+path)
  rr=list(csv.reader(io.StringIO(raw.decode('utf-8-sig')),delimiter='\t'))
  tables[name]={'path':path,'sha256':sha(raw),'unchanged_from_parent':raw==git('show',PARENT+':'+path),'data':{r[0]:dict(zip(rr[5],r)) for r in rr[6:] if r and r[0]}}
 return tables[name]['data']
selected={}
selections={
 'ActvOnline':['103791','103792','103793','101048','102278','105609','106911','101051'],
 'Item':['3791001','3791002','3791003','3791004','5304403','5304405','5304411','5304412','1230','180079','180080','180083','180084','180088'],
 'HeroSkin':['104403','104404','104405'], 'Hero':['1044'],
 'ItemObtain':['965207','965208'], 'ActvGroupSchedule':['10891','10892'],
 'ActvExchange':[str(x) for x in range(3791001,3791022)],
 'ActvTask':[str(x) for x in range(37910101,37910110)],
 'MemorialCard':['79','80','83','84','88'],
 'RankCfg':['103791'], 'RankRewardSlotCfg':[str(x) for x in range(37910101,37910109)],
 'Pack':[str(x) for x in range(3791100,3791107)]+['19406']+[str(x) for x in range(800060,800065)],
 'ChainPack':['3791','876'], 'ActvVisitPack':['5610'],
}
for name,ids in selections.items():
 t=table(name);assert set(ids)<=set(t),(name,set(ids)-set(t))
 selected[name]={i:t[i] for i in ids}
for name in ['Reward','ActvSlotMachine','ActvSlotMachineReward']:
 t=table(name)
 if name=='Reward':selected[name]={i:r for i,r in t.items() if r.get('RewardID','').startswith('379') or r.get('RewardID') in ['2100','82062012']}
 elif name=='ActvSlotMachine':selected[name]={'103791':t['103791']}
 else:selected[name]=t

item=table('Item');obtain=table('ItemObtain');exchange=table('ActvExchange');skin=table('HeroSkin')
assert item['3791002']['ObtainID']=='965208' and obtain['965208']['Value']=='103793'
assert obtain['965207']['Value']=='103791'
assert all(exchange[str(i)]['NeedItem']=='3791002' for i in range(3791001,3791022))
assert exchange['3791003']['NeedItemNum']=='10000' and exchange['3791003']['Sort']=='997'
assert exchange['3791001']['NeedItemNum']=='100' and exchange['3791001']['Sort']=='999'
assert skin['104405']['IsHide']=='0' and json.loads(skin['104405']['ShowReq'])=={'Op':'ge','Typ':'player_level','Val':10}
cfg=table('ActvSlotMachine')['103791'];result=table('ActvSlotMachineReward')
assert cfg['SupremeSkinID']=='104404' and cfg['DK_LegendVideo']=='' and cfg['DK_SupremeVideo']=='DK_video_celeste_skin04_entrance_sbs'
assert sorted(i for i,r in result.items() if r['SReward']=='1')==['21880001','21880044','21880087','21880173']

sources={}
source_specs={
 'client/Assets/Scripts/UI/SlotMachine/UISlotMachine.cs':[(210,265),(390,415)],
 'client/Assets/Scripts/UI/SlotMachine/UISlotMachineShop.cs':[(20,65)],
 'client/Assets/Scripts/UI/SlotMachine/UISlotMachineDaily.cs':[(155,205)],
 'client/Assets/Scripts/Entity/Player/Hero/HeroMeta.Skin.cs':[(50,106)],
 'client/Assets/Scripts/CSSharedHotfix/Game/Utils/HeroUtils.Skin.cs':[(12,39)],
 'client/Assets/Scripts/CSSharedHotfix/Game/Activity/ActivityTriggerConditions/ActivitySlotMachineDailyCondition.cs':[(1,70)],
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.Exchange.cs':[(60,90),(155,185)],
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.SlotMachine.cs':[(130,155),(215,245)],
 'server/GameServer.Hotfix/PlayerMeta/Activity/ActivityMeta.SlotMachine.Daily.cs':[(65,110)],
 'client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs':[(225,242)],
 'gdconfig/Tools/table_exporter/def/actvonline_def.py':[(78,92)],
 'client/Assets/TFWConfig/Protobuf/activity.proto':[(562,578)],
}
for path,ranges in source_specs.items():
 b=git('show',HEAD+':'+path);ls=b.decode('utf-8-sig').splitlines()
 sources[path]={'sha256':sha(b),'unchanged_from_parent':b==git('show',PARENT+':'+path),'lines':{str(i):ls[i-1] for a,z in ranges for i in range(a,min(z,len(ls))+1)}}
target=git('rev-parse','origin/dev_festival').decode().strip()
target_sources={}
for path in ['client/Assets/Scripts/CSShared/Common/Const/ActivityConst.cs','gdconfig/Tools/table_exporter/def/actvonline_def.py','client/Assets/TFWConfig/Protobuf/activity.proto']:
 b=git('show',target+':'+path);ls=b.decode('utf-8-sig').splitlines()
 target_sources[path]={'sha256':sha(b),'matching_lines':{str(i):l for i,l in enumerate(ls,1) if any(s in l for s in ['505','SERVER_RECHARGE_BARGAIN','serverRechargeBargainData','slotMachineData'])}}
assert b'serverRechargeBargainData = 81' in git('show',target+':client/Assets/TFWConfig/Protobuf/activity.proto')

# Official auxiliary generated files are unchanged: do not force-add sparse files.
T=W/'gdconfig/Tools/table_exporter'
text_ex='client/Assets/Scripts/CSShared/Common/Cfg/CfgProtoTextEx.cs'
res='client/Assets/Editor/Config/tableResInfo.txt'
aux={}
for generated,tracked in [(T/'CfgProtoTextEx.cs',text_ex),(T/'tableResInfo.txt',res)]:
 b=generated.read_bytes();assert b==git('show',HEAD+':'+tracked)
 aux[tracked]={'sha256':sha(b),'generated_equal_committed':True,'tracked_file_present_on_disk':(W/tracked).exists()}

checks=json.loads((O/'生成类应用与二进制反查.json').read_text(encoding='utf-8'))
client=json.loads((O/'client_compile_receipt.json').read_text(encoding='utf-8'))
assert checks['export_exit']==checks['GenCSharp_exit']==0
assert client['result']['tree']==TREE and client['result']['exit_code']==0 and not client['result']['errors']
assert all(s in (O/'export_codegen_attempt1.log').read_text(encoding='utf-8-sig') for s in ['protoc 编译成功','generate localization bytes success.','MD5 values generated and written to file.'])
server=(O/'server_compile.log').read_text(encoding='utf-8-sig');tests=(O/'slot_tests.log').read_text(encoding='utf-8-sig')
assert re.search(r'\b0\s+个错误',server) and re.search(r'通过:\s+44',tests) and re.search(r'失败:\s+0',tests)
counts=dict(collections.Counter(r['结论'] for r in rows));assert counts=={'不通过':99,'不适用':214,'通过':125}
true_ids={'must-check-100','bug-lib-009','must-check-072','PC-014','bug-lib-019'}
failed=[r for r in rows if r['结论']=='不通过'];unknown=[r for r in failed if r['条目ID'] not in true_ids]
history=[r for r in rows if r['来源']=='bug-index' and r['结论']=='不通过']
missing_fix=[r['条目ID'] for r in history if 'commit' in r['证据'] or '修复提交' in r['证据']]
assert len(unknown)==94 and len(history)==25 and len(missing_fix)==8
evidence={'commit':HEAD,'parent':PARENT,'tree':TREE,'target_ref':target,'tables':{n:{k:v for k,v in d.items() if k!='data'} for n,d in tables.items()},'selected_records':selected,'source_slices':sources,'target_collision_evidence':target_sources,'unchanged_auxiliary_generated_files':aux,'findings_verbatim':failed,'review_note':'对静态前提逐项复核；运行/支付/线上服表/全量价值证据缺口如实保留，未把缺证等同已复现BUG。'}
(O/'主会话复核证据.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),encoding='utf-8')

report=f'''# v5界面配置列：独立审查与交付结论

leader与ed关心：新字段能否读取、拿哪个提交接续、原基座还有哪些上线阻断。

本单四列增量已在本地提交`{HEAD}`，父提交`{PARENT}`，tree=`{TREE}`。只改两张TSV与两个官方生成类；旧单元格、数值、奖励、协议和资源均未改。导表与隔离GenCSharp均exit0；本轮服务端/客户端编译0错，44单测通过，真实bytes反查通过。**未推送、未合并、未部署**。远端!5230尚不包含本提交。

标准审查范围3个AO（103791/103792/103793），438条、4片。最终：125通过／99不通过或未核／214不适用；`verify_ledger.py`结果 **✅ 台账完整**。这表示清单审完，不表示整个活动验收通过。

## 确认的原基座问题（去重4类，关联5条台账）

|问题|复核依据|关联条目|接续归属|
|---|---|---|---|
|活动类型/协议字段撞号|本地505=SlotMachineDaily、tag81=slotMachineData；目标`{target}`同号归SERVER_RECHARGE_BARGAIN/serverRechargeBargainData。属于已报告14处整合冲突的一部分。|must-check-100|leader安排基座整合；不得把两个协议同号拼接|
|获取勋章跳到消耗入口|Item3791002.ObtainID965208→AO103793兑换店；21项均消费勋章。主玩法入口实际为965207→103791。|bug-lib-009|配置owner另单修；本单不扩大改动|
|子活动查询未读绑定关系|Schedule10891/10892有宿主绑定；Shop.cs34～49与Daily.cs184～198按ContentID遍历，只有唯一性守卫。静态不符绑定规则；并存实例实际影响尚需测试。|must-check-072|ed/leader协调业务代码，不在配置列提交里顺手改|
|兑换排序不符清单|互动道具1230售价10000勋章、Sort997，低于售价100/1000的Sort999/998；这是排序规则不符，业务若按品类置顶需记录豁免。|PC-014、bug-lib-019|配置owner与leader确认分组/排序|

上述表、源码及旧值均与父基座逐字节一致，未由四列增量引入。固定提交`git show`证据存[主会话复核证据.json](主会话复核证据.json)。

## 未核或需业务确认（94条台账，含重复检查）

- **界面接续**：旧UISlotMachine仍硬编码104404并取HeroSkin.DKVideo，没有读本单新展示列（PC-012）；这正是ed后续改造范围。普通视频按派单留空，不能报为漏配。
- **私密皮显示**：104405.IsHide=0、ShowReq仅玩家等级≥10；HeroMeta.Skin.cs71按该条件评估，另有AB屏蔽判定。没有本期活动窗条件，需加入开节放行方案并实机确认；本单不擅改。
- **数值/余额**：完整逐档价值曲线、总敞口、目标服人数/卡需求、回收宝箱分类、双倍券失效、榜门槛仍缺完整证明。已有单币期望返还与现金模型见[数值说明](../数值配置_v1_1502/数值配置_v1说明.md)及[福箱对比专项](../福箱期望返还_2042/)。本次审查没有把旧清单通用$0.25或700%/8×当本期用户目标；约$0.20仅是整包现金÷币数，不能代替期望返还主口径。
- **排期/提单/窗口**：11-30～12-06是既定计划；实际iGame窗口与servers[]尚未验，主103791单提、子103792/103793随宿主开。外部预购19406描述14天但Chain876末参数408h，以及同组Priority并列需结合真实绝对窗口确认；不能仅有IsOn=1就称部署完成。
- **资源/本地化**：静态DK链已核；LFS像素、AB实际加载、视频运动、正式Text多语言bytes、在线QA/期望key差分、排产清单未全核。CfgProtoTextEx及tableResInfo本轮生成均与提交逐字节相同，不能误称需补交改动。
- **实机/支付/结算**：跨期限购、榜2499/2500边界及多榜/跨服、iOS实付到账、皮肤属性与互动、卡展台与长屏、结束补发后回收均待QA/ed。44单测和离线编译不替代这些运行证据。

全99条原文和逐条证据在[审查台账](配置审查/)，不把重复条目当99个独立BUG。机检扩到Group168共28AO，PACK-01所指106150/1/2不在本单3AO范围，不能报为本次新增故障。

## 历史单修复提交证据

历史索引157条中，9通过、123不适用、25未完成本期复验。25条里有8条明确还缺修复commit或继承证据：{', '.join(missing_fix)}；另`precheck-list-001`未完成全量继承对账。没有取得证据不等于原BUG已再次复现，交研发/QA补证。

## ed读取契约与完成边界

`SupremeSkinID=104404`；`DKLegendVideo=""`；`DKSupremeVideo=DK_video_celeste_skin04_entrance_sbs`。`SReward=true`仅21880001、21880044、21880087、21880173，其余212条false。TSV资源列名带下划线，生成C#属性去下划线；真实bytes保留DK_前缀。

本单配置列/生成物提交已交付；原基座整合与上表遗留问题不因此放行。ed可在同机共享Git对象库从本地SHA接续；需要跨机器获取时须另行推送，不能把本次“本地提交”报成“已推送”。UI实现与连续录屏由ed完成；未动共享Unity、3080或beta。
'''
(O/'独立审查与交付结论.md').write_text(report,encoding='utf-8')
receipt={**C,'final_checked_at':datetime.datetime.now().astimezone().isoformat(),'config_review_status':'438条完整，verify✅；存在原基座问题和运行证据缺口，整体未放行','review_counts':counts,'review_parts':part_counts,'confirmed_inherited_issue_groups':4,'confirmed_inherited_issue_rows':sorted(true_ids),'unverified_or_pending_rows':len(unknown),'historical_unverified_rows':len(history),'historical_missing_fix_commit_rows':missing_fix,'review_verify_exit':p.returncode,'review_verify_log':str(V/'verify_ledger_最终.log'),'generated_auxiliary_unchanged':aux,'scope_completed':True,'whole_activity_release_approved':False}
(O/'最终交付核对回执.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
readme=O/'README.md';current=readme.read_text(encoding='utf-8')
marker='<!-- final-ui-columns-review -->'
assert marker not in current,'Final status already written; read before updating'
block=f'''\n{marker}
本地交付提交：`{HEAD}`，**未推送**。本轮导表/隔离生成exit0、双端编译0错、44单测通过；438条独审125通过／99未核或不通过／214不适用，verify✅台账完整。原基座4类确认问题、94条待核/接续及8条历史修复提交缺口详见[独立审查与交付结论](独立审查与交付结论.md)，整体活动未放行。[最终交付核对回执](最终交付核对回执.json)已落盘。\n'''
idx=current.index('\n')+1;readme.write_text(current[:idx]+block+current[idx:],encoding='utf-8')
print(json.dumps({'commit':HEAD,'counts':counts,'verify':'✅ 台账完整','new_files':['独立审查与交付结论.md','主会话复核证据.json','最终交付核对回执.json'],'push_executed':False},ensure_ascii=False))
