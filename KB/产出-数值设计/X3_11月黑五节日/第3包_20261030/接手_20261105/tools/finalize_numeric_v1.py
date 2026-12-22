"""Archive the numeric-v1 handoff from fresh local evidence; never change WT/runtime."""
from pathlib import Path
from collections import Counter
import csv, datetime, hashlib, json, subprocess

R = Path(__file__).resolve().parents[1]
E = R / '数值配置_v1_1502'
W = Path('D:/X3Worktrees/bf-slot-df-b776-20261105')
REF = '0fa8458172139cae3740d0982a076b4056c27ac1'
BASE = '3632a379b6e160a12cc19377ee3330d533cc080b'

def read(n): return json.loads((E/n).read_text(encoding='utf-8-sig'))
def write(n,d): (E/n).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
def git(*args):
    return subprocess.check_output(['git','-C',str(W),*args]).decode('utf-8').strip()

snapshot = read('review_snapshot_v3.json')
changed = [p for p,h in snapshot['paths'].items()
           if not (W/p).exists() or hashlib.sha256((W/p).read_bytes()).hexdigest()!=h]
assert not changed, changed
assert git('rev-parse','HEAD')==snapshot['head_unchanged']
write('交付源文件新鲜核对.json', {'capturedAt':datetime.datetime.now().astimezone().isoformat(),
      'snapshot':REF,'head':git('rev-parse','HEAD'),'branch':git('branch','--show-current'),
      'checked':len(snapshot['paths']),'changed':changed,'source_or_runtime_writes':False})

checks = [
('ROI未投爆·同模块对齐',False,'block','cannot_verify：已核材料采购路线可复算；55000、154002仍可买且无可靠单价，外部供币与榜奖未纳入五预算比较，不能据此证明全商品全渠道价值上界。'),
('多档ROI线性一致',True,'block','五档币/钻/VIP同比放大，价格限购与合法顺序前缀一致。'),
('道具价值无瞎编',True,'block','独立核官方快照、现役钻店和嵌套权重；未知价未填0。'),
('玩法ROI模型用对',True,'block','整条已核路线含直给钻/VIP、主池、阶段、整数兑换与剩余回收；五预算复算误差小于2e-15。'),
('投放结构对齐往期',True,'warn','15档福箱结构保持，4302已替换11004×1/×2。'),
('撞空白玩法未自编',True,'warn','沿现役骨架和授权渠道，推荐项仍为试配。'),
('模块全覆盖·无漏配',True,'block','奖池/累计/每日/商店/礼包/榜/券/三渠道齐全；9输入SHA一致，读回264/264。'),
('价位档对得上',True,'block','逐日合法前缀下2500/4000耗币主链最低499.80/799.77美元。'),
('大奖/核心付费点兑现',True,'block','普通/私密固定阶段；至尊仅榜前20；框1000限1、互动10000限3。'),
('投放定位匹配设计意图',True,'warn','500/800梯度未改，券前置284.94及额外19.99已披露。')]
human = [
'是否接受以指定采购策略、不购买两项未知估值商品的材料比较作为本轮试测依据。',
'候选已核材料ROI低于福箱的幅度是否符合本期定位。',
'更换自选箱后的奖励吸引力、付费节奏及美酒券前置体验。',
'跨服分组、支付/退款、互动资格、结算及回收仍需运行验收。']
review = {'type':'numerical','independent_agent':'/root/slot_numeric_v1_independent_check',
          'snapshot':REF,'checks':[dict(rule=a,passed=b,level=c,detail=d) for a,b,c,d in checks],
          'passed':9,'total':10,'blockers':1,'human_review':human,
          'conclusion':'支持限定已核材料路线的试测候选；完整数值验收未通过。',
          'provenance':'独立代理最终回传的逐项结论存档；主会话未更改其通过状态或人工判断原文。'}
write('独立数值复查_最终.json',review)
(E/'独立数值复查_最终.md').write_text('# 独立数值复查：9/10，1项未核阻断\n\n'
    +'本页供用户区分“可复算的试配”与“已全面验收”。\n\n'
    +'\n'.join(f'- {a}：{"通过" if b else "未通过"}。{d}' for a,b,c,d in checks)
    +'\n\n人工判断（独立代理原文）：\n\n'+'\n'.join('- '+x for x in human)+'\n',encoding='utf-8')

ledgers=[]
for p in sorted((E/'配置审查_最终').glob('ledger_part*.csv')):
    with p.open(encoding='utf-8-sig',newline='') as f:ledgers.extend(csv.DictReader(f))
counts=Counter(x['结论'] for x in ledgers)
assert len(ledgers)==431, len(ledgers)
cmd=['python','-X','utf8',r'C:\Users\linkang\.claude\skills\x3-config-review\scripts\verify_ledger.py',str(E/'配置审查_最终')]
run=subprocess.run(cmd,capture_output=True)
out=run.stdout.decode('utf-8',errors='replace')+run.stderr.decode('utf-8',errors='replace')
(E/'verify_final_ledger.log').write_text(out,encoding='utf-8')
assert run.returncode==0 and '✅' in out

client=read('client_offline/final_3632/offline_compile_receipt.json')
assert client['exit_code']==0 and client['errors']==0
assert read('compiled_vs_final_actual_CSharp_sources.json')['CSharp_and_asmdef_differences']==[]
assert read('server_sources_unchanged_after_export4.json')['changed']==[]
assert read('server_base_advance_build_inputs.json')['build_inputs_changed']==[]
export=(E/'export_attempt4.log').read_text(encoding='utf-8-sig')
assert all(x in export for x in ['protoc 编译成功','generate localization bytes success.','TASK_EXPORT_FINISHED'])
server=(E/'server_compile.log').read_text(encoding='utf-8-sig')
tests=(E/'slot_tests.log').read_text(encoding='utf-8-sig')
assert '0 个错误' in server and '44' in tests and '失败:     0' in tests
verification={
 'snapshot':REF,'base':BASE,'actualBranchHead':git('rev-parse','HEAD'),
 'formal_branch_commit':False,'pushed':False,'merged':False,'MR4876':'维持WIP，未操作',
 'source_integrity':{'checked':len(snapshot['paths']),'changed':changed},
 'export':{'exit_code':0,'log':'export_attempt4.log','output':'D:/X3Export/slot-df-20261105/numeric_v1_1502_attempt4/official_export','warning':'会所素材检查因未设X3_CLIENT_ROOT被跳过，不能当作已验'},
 'server_compile':{'exit_code':0,'errors':0,'warnings':2,'log':'server_compile.log'},
 'client_offline_compile':{'exit_code':0,'errors':0,'warnings':75,'sources':7452,'generator_load_errors':0,'receipt':'client_offline/final_3632/offline_compile_receipt.json','Unity_connected':False},
 'compiled_input_equivalence':{'client_cs_asmdef_differences':0,'server_changed_inputs':0,'note':'C#与asmdef编译输入一致；整个资源/协议/元数据子树并非字节相同。'},
 'slot_unit_tests':{'passed':44,'total':44,'failed':0,'log':'slot_tests.log'},
 'config_review':{'ledger_complete':True,'verify':'✅','rows':431,'counts':dict(counts),'log':'verify_final_ledger.log','all_checks_passed':False},
 'numeric':{'readback':'264/264','self_check':'50/50','independent':'9/10','blockers':1,'all_activity_ROI_verified':False,'report':'独立数值复查_最终.json'},
 'DK':{'eight_keys_and_pngs':True,'official_gate_exit_code':0,'blocking':0,'existing_warnings':2,'Unity_loaded':False},
 'environment':{'approved':False,'deployed':False,'game_runtime_verified':False,'continuous_recording':False,'recommended':'共享3080/3081；先leader排窗、三方集成并重生成协议和运行配置','preflight_files':155,'preflight_text_conflicts':4},
 'status':'配置及离线检查已做；完整数值验收未通过，真实环境等待leader批准。'}
write('verification_numeric_v1.json',verification)

fails=[x for x in ledgers if x['结论']=='不通过']
history=[x for x in fails if x.get('条目ID','') in ['bug-index-008','bug-index-032','bug-index-036','bug-index-040']]
write('配置审查_最终/未通过条目索引.json',{'raw_failed_rows':len(fails),'historical_fix_unlocated':4,'rows':fails})
approval='''# 共享3080测试窗：待leader批准的具体动作

受众关心：用户怎样最快测到这版、占哪些共享文件与服务、怎样保留其他窗口工作。**本清单尚未执行，只有只读预演。**

推荐本地3080/3081与现有Unity：不等beta镜像，且不打断510退款测试。共享主仓已合入dev_festival，但还带df11及其他在途功能，不能整包覆盖。

来源审查快照 `0fa8458172139cae3740d0982a076b4056c27ac1`，基线 `3632a379b6e160a12cc19377ee3330d533cc080b`。只读时主仓 `local/bf-df11-merge-20261027@01f37379e9e256ea1e4baa1d6255284238cca7d7`。155项文件差异含RuleTips的纯格式差异（不重放），正式需处理154项；逐路径及原SHA见《覆盖清单_只读预演.json》。

只读预演：32项目标未变、115项新文件、2项文本可三方合、1项TSV单元格可重放、1项已相同、4项文本冲突。四项冲突是VersionControl.cs、两份生成gift.cs、gift.proto；必须合并源proto再由正式工具生成，禁止手合生成代码或整侧选边。

请求批准的范围：

1. leader指定共享主仓/Unity/3080与3081的owner及独占窗口，按154项路径登记归属；执行前新采分支/HEAD、未提交差异、逐文件SHA与逐字节备份。任何新变化先重新三方预演，不覆盖其他窗口内容，不切共享分支。
2. TSV按业务行/单元格重放，源码按三方合并。17张数值业务表另有Text、LocalLanguage、GroupSchedule配套；RuleTips无语义变化不重放。正式功能WT不混入共享df11在途内容。
3. 运行配置必须取“共享环境整合后的实际TSV＋schema”，在私有WT/临时D盘导出目录跑官方ExportTable；本轮attempt4只证明孤立源配置可导出，**不得把其全量bytes覆盖共享服**。按实际客户端/Game/Map路径和软链核对后同步；资源清单按并集保留其他owner条目，禁止整目录覆盖/删除。合并后的协议/消息版本使用正式生成器重新生成并编译。
4. 获准后才编译共享源码、刷新Unity、重启3080 Game/3081 Map，使用owner指定的隔离测试号。Center65先做兼容性确认；涉及Center配置、进程重启或服钟时另批，不自动操作。beta510/511及共享Center73不动。
5. 不改服务器时间。先读实际服钟/活动实例；测试窗口按服务器重置边界覆盖恰好7个每日奖励周期，不把“当前时刻＋168小时”误当七个日历日。正式档期仍11-30～12-06。只提宿主103791，Schedule10891/10892带开103792/103793，不重复单提子活动。
6. 首轮核真入口、1/5/10倍率、2499/2500及3999/4000、15档兑换、顺序包/券；跨日、付款取消退款、榜与回收另跑完整用例。真实支付逐单由leader批准。3081是Map，不是第二个Game服；双服跨服榜须另排两个真实Game SID及分组。
7. 连续GameView录像并反查请求/到账；测毕按owner交接决定保留或用本窗备份逐字节还原，不删除其他产物。

当前边界：完整数值独审9/10，未通过1项为全商品/全渠道ROI cannot_verify；两未知商品不伪造价格。配置台账完整✅不等于所有条目通过。!4876仍WIP，无正式分支提交、无推送、无合并。
'''
(E/'共享3080待审批/待审批操作清单.md').write_text(approval,encoding='utf-8')

decision='''# 数值配置v1：按模块决策记录

受众关心：接管时哪些是用户定值、哪些只是当前试配，以及为什么没有继续沿旧稿。

|模块|当前决定与理由|被替代的方案/边界|
|---|---|---|
|外显|用户定普通约500美元、私密约800美元、至尊仅榜；落实2500/4000耗币固定阶段|旧2000/3000私密门槛废弃；2500榜资格不保证名次|
|兑换|按当前福箱1357完整15行，价格/数量/限购/排序1:1；框换5304412，互动1230限3|旧80核框/800核互动、全店价格缩放废弃；排序保留源折扣优先，已有证据复核例外|
|主池|216权重不变，主材料改技能书19003、小时加速11004、信物52003；每币材料EV220.171钻|4302自选箱最高保护液当前15000钻，旧估价造成13～14倍材料ROI；改11004后已核路线约7.43～9.09倍，低于对应福箱|
|双币|新3791001入场、新3791002兑换，箱3791003、券3791004|不复用旧月亮/弹珠存量；P2月亮券的2116商品比例仍缺只读来源|
|倍率/宝箱|1/5/10为一次结果乘倍率，非独立多抽；3791003批量开箱走EndowHelper的逐箱DoEndowReward循环|不可把倍率方差除以次数；单抽箱均7/方差13.5可用于独立逐箱模型|
|礼包/券|标准顺序连锁、每日刷新；美酒券只多10个7002|美酒档在末尾，前置284.94＋19.99＝304.93美元/天；500耗币领券不等于19.99随时可买|
|外部供币|拜访随机1/2及6/7；预购75；抢购同币量补钻，名义ROI约4.25|严格按原钥匙面值增币会压低500/800外显锚，故选择同量补钻；均属暂按推荐|
|榜|跨服组积分榜前20至尊、2500资格，所有名次信物261/组|前20仍为建议；组内达500美元者少时可能比800美元私密更易取得，需用户讨论|
|回收|币/未开箱各1钻；勋章每枚1分钟加速，照福箱；券失效|不按钥匙价返勋章钻；未开箱1钻明显折价属推荐，待关期实测|
|测试|优先共享3080窗口；需要完整源码/协议/资源/整合后的运行配置|不替DLL缓存、不仅换TSV、不覆盖共享全量bytes；beta受占用且Center73共享|

估值边界：55000与154002真实商品仍无可靠单价，不能填0；已核路线不买这两项。未知全体价值只能写100NU＋NF。独审9/10，完整活动价值验收仍未通过。

源码证据：`StorageMeta.Item.cs:216`→`EndowHelper.cs:63`批量开箱按num循环独立抽组；未改该既有逻辑。路径均位于本WT，运行仍待测。
'''
(E/'决策记录_按模块.md').write_text(decision,encoding='utf-8')
(E/'换皮清单.md').write_text('''# 换皮接管：保留骨架与替换点

|保留骨架|下次必须整体替换/重算|验证|
|---|---|---|
|216联合结果、13输出组、1/5/10共同结果倍率|六图案实际Item、RewardID、权重/价值、倍率方差|消费币→服务端结果→三页UI→每日/累计/榜同数|
|九阶段、六每日目标|门槛、实物、ID与16语；固定皮肤取得现金按每日合法前缀DP|边界少1/刚好/重复领；切日与晚入场|
|福箱15档兑换结构|主题框/币ID；其他材料变更必须重算ROI、数量与总敞口|逐行价格数量限购；折扣排序例外有来源|
|顺序七档礼包＋券规则|SKU/Price/BuyCount/白名单/BonusItemIDs/回调收据|支付/退款/取消/重试；不能仅GM模拟充值|
|宿主带两个子活动|AO/Type/Content/Schedule/Rank/Obtain/Recycling/活动图|只提宿主；三端协议版本同批；双服组另验|
|Unity prefab/Display/Path/实体资源闭环|新图keys与values必须成对追加、GUID/meta/tableResInfo一致|官方门禁＋真入口连续录屏；静态门禁不替代实载|

文件来源用审查快照及包内manifest接管；所有历史讨论与日志保留。禁止cherry-pick TSV、xlsx回写TSV或对共享主仓整包覆盖。\n''',encoding='utf-8')
(E/'README.md').write_text('''# 星璃老虎机：数值配置v1测试候选

用户关心：这一版是什么、是否能测、还有哪些体验或数值未证实。

- **当前交付**：[单文件HTML](数值配置_v1说明.html) / [MD](数值配置_v1说明.md)，福箱15档逐行对照、实物ID、测试路径、GM示例及暂按推荐清单均在内。
- **本地配置已改**：普通5304403固定2500币、私密5304405固定4000币，主链七天最低499.80/799.77美元；至尊5304411仅跨服榜前20。正式11-30～12-06。
- **技术证据**：[verification_numeric_v1.json](verification_numeric_v1.json)：导表exit0、服务端0错、客户端7452源0错、单测44/44；配置431条台账完整✅（142通过/56不通过/233不适用）。
- **数值边界**：[独立复查](独立数值复查_最终.md)9/10，1项全商品全渠道价值上界未核；[单位×数量×总敞口](总敞口_单价数量与多人公式.md)及完整五预算已核材料路线可复算，不伪称全活动ROI已通过。
- **不能直接进服**：[环境申请](共享3080待审批/待审批操作清单.md)尚待leader批准。共享主仓只读预演155差异、4处协议/版本冲突，未写主仓/未改服务/未GM/未实机录屏。
- **源版本**：审查对象0fa8458172139cae3740d0982a076b4056c27ac1，基线3632a379；真实分支HEAD仍b776a1d4，无正式提交/推送/合并，!4876仍WIP。对象快照不是已推分支。
- **接管理由**：[决策记录](决策记录_按模块.md) / [换皮清单](换皮清单.md)。关键体验：美酒要284.94美元前置；私密皮不等于至尊互动资格；前20至尊名额待讨论。

下一步：leader排共享窗口并确认四处协议冲突的正式生成路线→按审批清单集成→真实入口/到账/跨日/跨服与回收连续录屏→再给用户可测环境。不得拿离线编译替代这一步。

历史说明：目录内before、attempt1～3、初稿截图及520/df10审查只供追溯；当前导表attempt4、审查0fa、说明页最终SHA以生成/浏览器回执为准。上级03讨论稿各时间版是历史设计依据，不能覆盖本版配置。
''',encoding='utf-8')

print(json.dumps({'sources_checked':len(snapshot['paths']),'config_counts':dict(counts),'numeric':'9/10','env_approved':False},ensure_ascii=False))
