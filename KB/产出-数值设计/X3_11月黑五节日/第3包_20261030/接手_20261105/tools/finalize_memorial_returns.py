"""Integrate completed independent ledgers and retain honest release/runtime gates."""
from pathlib import Path
from collections import Counter
import csv,datetime,hashlib,json,subprocess,zipfile
R=Path(__file__).resolve().parents[1];E=R/'数值配置_v1_1502';O=E/'纪念卡返场补充';D=E/'配置审查_纪念卡返场_最终';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
snap=load(E/'review_snapshot_cards_v2.json');ref=snap['review_commit'];local=load(O/'本轮离线验证.json');ind=load(O/'独立数值复查.json')
assert local['snapshot']==ind['snapshot']==ref
all_rows=[]
for n in range(1,5):
 rows=list(csv.DictReader((D/f'ledger_part{n}.csv').open(encoding='utf-8-sig',newline='')))
 assert all(x['结论'] in ['通过','不通过','不适用'] and x['证据'] for x in rows),n
 all_rows+=rows
assert len(all_rows)==433
counts=dict(Counter(x['结论'] for x in all_rows))
assert '✅' in (E/'verify_memorial_ledger.log').read_text(encoding='utf-8-sig')
base=load(O/'补充前说明/verification_numeric_v1.json');base.update(snapshot=ref,source_integrity=local['source_integrity'])
base['export']=local['local_export'];base['server_compile']=local['server_compile'];base['client_offline_compile']=local['client_offline_compile']
base['compiled_input_equivalence']={'compiled_source_ref':local['client_offline_compile']['compiled_source_ref'],'final_source_ref':ref,
 'client_cs_asmdef_differences':0,'server_changed_inputs':0,'note':'导入eb5份C#后重新编译；之后4张TSV文案修正不改C#/asmdef，实际编译树到最终对象的逐路径差异见新回执。'}
base['slot_unit_tests']=local['slot_tests'];base['config_review']={'ledger_complete':True,'verify':'✅','rows':433,'counts':counts,'all_checks_passed':False,
 'log':'verify_memorial_ledger.log','dir':D.name}
base['numeric'].update(readback='270/270',independent=f"{ind['passed']}/{ind['total']}",blockers=ind['blockers'],all_activity_ROI_verified=False,report='纪念卡返场补充/独立数值复查.json')
preflight=load(E/'共享3080待审批/覆盖清单_只读预演.json');conflicts=[x['path'] for x in preflight['files'] if 'conflict' in x['action']]
assert preflight['source_ref']==ref and not preflight['shared_mutations']
base['environment'].update(preflight_files=len(preflight['files']),preflight_text_conflicts=len(conflicts),approved=False,deployed=False,game_runtime_verified=False,continuous_recording=False)
base['exchange_revision'].update(rows=21,distinct_items=20,categories=9,finite_depth=152498,eligible_finite_depth_range=[120848,152498],returning_cards_depth_max=31650,
 returning_card_ids=[79,80,83,84,88],returning_item_ids=[180079,180080,180083,180084,180088],returning_card_copies_upper=207,core_plus_returns_depth_max=75250)
base['status']='纪念卡返场已并入本地v1，离线验证与433条审查台账完成；完整数值价值仍cannot_verify，运行/连续录屏未完成，环境待leader批准。'
(E/'verification_numeric_v1.json').write_text(json.dumps(base,ensure_ascii=False,indent=2),encoding='utf-8')
md=f"本轮对 `{ref}` 重新独立复核，**{ind['passed']}/{ind['total']}，{ind['blockers']}项cannot_verify阻断**，未沿用上一版结论。\n\n"
md+='|复查项|结果|证据/边界|\n|---|---|---|\n'
for x in ind['checks']:md+=f"|{x['dimension']}·{x['rule']}|{x['status']}|{x['detail']}|\n"
md+='\n'+ind['conclusion']+'\n\n人工判断：\n\n'+'\n'.join('- '+x for x in ind['human_review'])+'\n\n完整原始结构化结果：纪念卡返场补充/独立数值复查.json。\n'
(O/'独立数值复查摘要.md').write_text(md,encoding='utf-8')
summary=f"{counts.get('通过',0)}通过 / {counts.get('不通过',0)}不通过或未核 / {counts.get('不适用',0)}不适用；verify✅只证明台账完整。"
current=f'''# 星璃老虎机数值v1：返场纪念卡当前入口

用户关心：用这版能换什么、价格是否清楚、是否已经能进服测试。

- [当前单文件HTML](数值配置_v1说明.html) / [MD](数值配置_v1说明.md)：21档、20种商品、9类；五卡逐行、原福箱15档和无限加速兜底均在同页。
- 卡79/80/83/84/88对应物品180079/80/83/84/88。价格150/150/150/300/300枚星璃纪念勋章3791002，限99/99/5/1/3；从零满级需399/399/82/22/62张，旧等级曲线未改。
- 新增最多207卡、31,650勋章有限消耗，有限店最多152,498；已满五卡者新增容量0。核心材料43,600、已核材料68,848与卡需求分开，不能把总标价当实际需求。
- 普通皮5304403固定2500耗币、私密5304405固定4000，七天主链最低499.80/799.77美元；至尊5304411只榜，前20与2500资格属推荐。正式11-30～12-06。
- 本地源审查对象`{ref}`，实际分支HEAD仍b776a1d4；未正式分支提交、推送、合并，!4876维持WIP。179项源SHA匹配。
- 新官方导表attempt8 exit0，导出21商品和5卡行、22key×16语共352值已从真实bytes反查；两端重新编译0错，服务端129警告/客户端75警告；44/44单测，270/270唯一数值读回。
- 配置433条：{summary} 独立数值重验9/10，七商品单价与完整全渠道/榜奖价值仍cannot_verify，不能叫完整数值验收通过。
- **未部署、未实机、未连续录屏**：[共享3080待审批清单](共享3080待审批/待审批操作清单.md)。只读预演161文件，4处协议/版本冲突；任何覆盖、编译共享源码、刷新Unity或重启都须先获leader窗口批准。

接手先看[返场完整说明](纪念卡返场补充/返场纪念卡说明.md)、[本轮离线证据](纪念卡返场补充/本轮离线验证.json)、[独立数值复查](纪念卡返场补充/独立数值复查.json)、[配置台账](配置审查_纪念卡返场_最终/meta.json)、[模块决策](决策记录_按模块.md)及[换皮清单](换皮清单.md)。

满级拦截来自eb未合365dc451的5C#：按实际等级判满、客户端置灰、服务端扣币前拒绝。首次NEW、囤够未用卡、近满批量不截断边界已披露；五张直接商品，不是实体自选箱或新页签。来源提示和自动Label键已补16语。

历史归档：0fa/15档、8c/16档、attempt1～7及旧独审均只作追溯；历史README原文在纪念卡返场补充/补充前说明。最新验证只以verification_numeric_v1.json、本轮离线验证和最终审查a468为准，不重跑旧apply脚本覆盖当前值。
'''
for p,name in [(R/'README.md','上级README.md'),(E/'README.md','配置README.md')]:
 backup=O/'补充前说明'/name
 if not backup.exists():backup.write_bytes(p.read_bytes())
(E/'README.md').write_text(current,encoding='utf-8')
(R/'README.md').write_text('''# 3791星璃老虎机／3740多倍券：唯一接手入口

用户关心：当前试配是什么、用户能否测试、还卡在哪里。

当前入口：[数值配置v1 HTML](数值配置_v1_1502/数值配置_v1说明.html) / [接管说明](数值配置_v1_1502/README.md)。返场已扩至21档、20种商品、9类；7/8月五卡逐行兑换，已满级禁止购买有双端静态实现。五卡价格150/300勋章、限99/99/5/1/3为暂按推荐；不改旧卡399/399/82/22/62张等级曲线。

本地最终源审查a468cd57b09db3f58e2d42cd0350d6798ca99da0，导表attempt8 exit0、双端重新编译0错、44/44单测、270/270读回；433条审查台账完整verify✅，不表示全通过。独立数值重验9/10，完整活动价值仍有1项cannot_verify。

**未给出可玩环境**：共享3080/3081与Unity窗口尚待leader批准，未写主仓、未部署或录屏；!4876维持WIP，未正式分支提交/推送/合并。来源、完整意见和暂按推荐清单在v1说明，不能拿离线编译冒充可玩验收。

接管只读[模块决策](数值配置_v1_1502/决策记录_按模块.md)、[换皮清单](数值配置_v1_1502/换皮清单.md)、[返场原始证据](数值配置_v1_1502/纪念卡返场补充/返场数值与来源.json)与[环境申请](数值配置_v1_1502/共享3080待审批/待审批操作清单.md)。旧讨论稿仅供追溯，15:01及更早方案不能覆盖本地v1。前版入口原文保存在数值配置_v1_1502/纪念卡返场补充/补充前说明/上级README.md。
''',encoding='utf-8')
delta=subprocess.check_output(['git','-C',str(W),'diff','--name-only','8c379769551a7536b232f6a1a1c4d2bfcf2e6c08',ref]).decode().splitlines()
assert len(delta)==9,delta
zip_path=O/'返场补充_9文件差量备份_非共享安装器.zip'
with zipfile.ZipFile(zip_path,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in delta:z.write(W/p,p)
 z.writestr('MANIFEST.json',json.dumps({'from':'8c379769551a7536b232f6a1a1c4d2bfcf2e6c08','to':ref,'warning':'For review/reconstruction only. Never overlay shared repository wholesale.','paths':{p:snap['paths'][p] for p in delta}},ensure_ascii=False,indent=2))
(O/'整合回执.json').write_text(json.dumps({'snapshot':ref,'config_rows':433,'counts':counts,'independent_passed':ind['passed'],'independent_total':ind['total'],'blockers':ind['blockers'],'delta_paths':delta,'zip_sha256':hashlib.sha256(zip_path.read_bytes()).hexdigest(),'shared_mutations':[]},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'snapshot':ref,'rows':433,'counts':counts,'independent':'9/10','full_activity_value_verified':False,'deployed':False,'delta_files':len(delta)},ensure_ascii=False))
