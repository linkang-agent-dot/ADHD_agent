import datetime,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
def load(n):return json.loads((HERE/n).read_text(encoding='utf-8'))
s=load('static_inventory.json');p=load('reward_reference_proof.json');api=load('resource_api_proof.json');ig=load('igame_activity_readonly.json');dw=load('datain_readonly_results.json');fresh=load('datain_asset_freshness.json')
old=s['selected_tables']['ActvExchange__ActvExchange']['before'];new=s['selected_tables']['ActvExchange__ActvExchange']['after']
assert {r['ID'] for r in old if r['ContentID']=='8501'}=={'850101','850102','850103'}
assert not [r for r in new if r['ContentID']=='8501']
assert len([r for r in old if r['ContentID']=='8502'])==20 and len(new)==16
assert {r['ID'] for r in old}.isdisjoint({r['ID'] for r in new})
for t in ['dev','master']:
    assert p[t]['deleted_physical_row_count']==59 and p[t]['affected_reward_groups']==16
    assert p[t]['ref_hit_count']==58 and p[t]['unchanged_row_ref_hits']==51 and not p[t]['missing_group_references'] and not p[t]['completely_deleted_groups']
    assert [len(p[t]['examples'][g]) for g in ['82062182','82062183']]==[8,7]
    path='client/Assets/Scripts/UI/DigKeys/UIDigKeysShop.cs'
    assert subprocess.check_output(['git','-C',r'C:\x3-project','diff','--name-only',s['refs'][t+'_base'],s['refs'][t+'_head'],'--',path])==b''
for q in ['order_rod_packs','asset_rod_items','asset_rod_pack_sources','fishing_activity']:assert dw['queries'][q]['result']['row_count']==0
dig=[r for r in ig['hits'] if str(r.get('activityConfigId')) in ['108501','108502']]
fishing=[r for r in ig['hits'] if str(r.get('activityConfigId')) in ['10072106','10072107','10072108','10072109','10072110','10072111','10072120','10072121']]
assert not fishing and len(dig)==2 and ig['rows_seen']==960 and ig['complete_page_enumeration']
def day(ms):return datetime.datetime.fromtimestamp(ms/1000,datetime.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
parts=['# !5483 / !5490 兼容审查自查（只读）','',
'结论：**暂不建议直接合。** 发现8501整组删除会让已有挖孔补给站空货架，建议恢复3条旧行；8502换号与旧竿权益的条件性风险确实存在，尚不能用“线上从未开过/没有存量”排除。Reward删组断引用和指定ResourceMgr缺签名两项误报可排除。',
'',f"审查固定当前tip：master !5483 `{s['refs']['master_head']}`；dev !5490 `{s['refs']['dev_head']}`。原机器人评论针对ed7b93940828，当前上述风险相关TSV/Catch逻辑仍在；两合集结论一致。本轮未修改分支、未push、未部署、未占Unity；评论不等于合并审批。",
'','| 项 | 判定 | 查证与影响 | 建议（未实施） |','|---|---|---|---|',
'| 1a：ContentID8501旧3行删除 | **必须补兼容/恢复配置** | 850101/850102/850103全删，新增16条均属8502。8501是挖孔108501/108502的无人机补给站货架：UIDigKeysShop.OnShown读AO.ContentID，RefreshView读CActvExchange.ContentIndexIds。该UI两目标基线均已存在且本MR未改；删后索引无8501，列表清空。不是仅钓鱼未首发问题；iGame有108501历史提单。 | 恢复850101/102/103原ID及原值，保留原限购记账。若要永久下线整个挖孔补给站，需另获明确业务决定，不能由钓鱼改版顺带删除。 |',
'| 1b：ContentID8502整组换号 | **存在条件性风险；存量未核清时按必须补兼容处理** | 原20条850104–123替换为16条850124–140（缺127）。服务端exchangeNums以subItemId记账，CheckCanActivityExchange按新ID取次数；新ID无旧值会从0计数。老配置请求已删ID返回ErrCodeActivityExchangeCfgNotFound。不能把原23条全算成同一钓鱼商店。 | 有旧实例时保留旧ID/旧货架至该期结束，或定义可审的旧→新商品映射并一次性迁移限购/seenItems（只映射同权益商品，不机械按序拼）；新一期用新活动实例配新货架。若证明无存量，可按首发改版接受，但客户端/服务端配置要配套。 |',
'| 2：21219118/21219120删除，其他竿改值 | **存在条件性风险；当前不签可接受** | Level3/5（Item9201074/9201076）删去；默认竿保留，剩余付费竿为21219117/119/123。持有道具本身不会自动触发GetFishingRod读该Item；不把“必然NRE”当事实。真实缺口是旧购买权益不再参与解析，旧状态rodCfgId反查/混版表现未实机。 | 有存量就保留旧竿可解析并迁移已购权益、装备状态/待领取状态，按原价位与权益定映射或补偿；未核清前不直接删权益。若无存量，数值改版属可接受设计，但须配套DLC。 |',
'| 3：Reward删除59行、疑似整组丢失 | **误报：删组断引用已排除** | 删的是59个物理行ID，涉及16个RewardID组，整组删除0。全TSV精确数字边界grep并按字段复核，外引58处，其中51处所在行本次未变；所有引用组仍有最终奖励。82062182/183分别8/7条，仍被RankRewardSlotCfg1009509/1009510引用，有定义，不会因组缺失而发空。 | 无需为“整组消失”加兜底。奖励内容/数量修改属于既定源方案，旧预览与新实发仍要求配套更新；本结论不是重做经济价值审查。 |',
'| 4：Catch旧礼包权益/次数上限 | **风险真实；有存量或允许旧DLC进入时必须补兼容** | 旧GetFishingRod读4903071–75及packPurchaseCounts；现只读activityId下ChainCfgID=960的链式进度（4903086/87/88），没有旧5包桥接。仅买旧包、未买新链的玩家会回默认竿。CatchLimit现在min(rod.MaxCatchCount,ManualCatchCap)，最高竿上限50→10，旧请求20/50会被ErrCodeFishingGameRodLimit拒绝；这属于参数/权益不兼容，不能仅靠2671协议号排除。 | 对旧有效活动/旧购买加幂等迁移或旧版解析兜底；新规则只给新一期，存量期继续旧规则。首发无存量时可接受上限新设计，但须实际DLC/资源版本闸：不让旧钓鱼逻辑向新服发旧参数，仅消息版本相等不保证DLC已更新。 |',
'| 5：ResourceMgr非热更程序集缺成员 | **误报：指定a1e基线的缺符号推测已排除** | Framework.Resource程序集在a1e0d5501d2已有LoadSpriteAsync(object,string,CancellationToken)、DefaultSprite getter、BindAsset(object,string)、Exists(string,bool=false)。Image/GameObject可转object；Exists调用由C#补false，实际签名含bool。当前同名API签名一致，没有选中新添更窄重载的依据。 | 这4成员不需新增AOT接口；实际旧安装包升级DLC与QTE真包未跑，不能将静态签名存在等同全部旧包运行通过。 |',
'','## 线上查证范围与缺口','',
'| 对象 | 已查证 | 仍未核 |','|---|---|---|',
'| 钓鱼3749（主AO10072106，Group178）及8502兑换（AO10072108） | prod iGame game1090/region201连续4页300/300/300/60，共960可见记录，无上述钓鱼AO及配套子活动提单；ODS activity_type=501无命中。10072101–05的7条“与她同游”不是钓鱼，不能误计。 | goldus3各服当前内存/数据库实例，以及GM直开、已删除/不可见历史记录未核。不能据此声称从未开过。 |',
'| 8501挖孔补给站（108501/108502，Content8501） | 108501两条历史提单见下表；15048有94服、15068有12服deploy=success回执，证明有历史部署成功记录；新旧代码链证明货架仍被读。此次可见列表未见108502提单。 | 各服实时实例未核；历史部署成功/status不能等同当前服务端内存。两条已过endTime也不能证明旧存档已清或之后不会复用。 |',
'| 4903071–75购买 | ODS user_order按iap_id五包全表过滤无记录；user_asset按buy_gift+五包reason_sub_id过滤也无记录。订单可见总表覆盖2024-06-07~2026-11-12，共1020772条，包ID口径与GiftMeta传packId一致。 | 当前各服Gift/packPurchaseCounts存档未核；漏报/离线迁移/GM无日志不能排除。 |',
'| 9201074/9201076持有 | ODS user_asset两Item流水过滤无记录；最近资产分区有11-11/11-12，非整个数仓停更。 | 实时Mongo背包/rodCfgId未核。资产全表覆盖期聚合被100GB扫描限制拒绝，未重跑无界查询，不能把日志空当当前持有0。 |',
'', 'goldus3 TGS路由本轮实查仅Name/auth2/gateway2/pay2/mailserver/message/collector，无游戏活动实例或Mongo背包查询能力。测试skill的Mongo脚本是beta专用，未拿beta数据冒充prod，未对线上执行GM或任何写操作。',
'','| iGame单 | cfg | 状态原值 | 配置时间窗 | 服数 |','|---|---|---|---|---|']
for r in dig:parts.append(f"| {r['id']} | {r['activityConfigId']} | {r['status']} | {day(r['startTime'])} ～ {day(r['endTime'])} | {sum(len(g) for g in r.get('servers',[]))} |")
parts+=['','## ResourceMgr基线逐签名证据','',f"基线完整SHA：`{api['baseline']}`；均在com.tfw.resources@0.3.32 Runtime/，程序集Framework.Resource。包有其他历史变动，本次只排除这4个符号缺失，不宣称整包字节相同。"]
for sig in api['signatures']:
    if 'declaration' in sig:parts.append(f"- [{Path(sig['path']).name}:{sig['line']}](https://git.tap4fun.com/x3/x3-project/-/blob/{api['baseline']}/{sig['path']}#L{sig['line']})：`{sig['declaration']}`")
parts+=['','## 给合并人的建议','',
'本轮建议先保留MR待决定：至少恢复8501挖孔3行的方案需用户确认后执行；8502和旧竿不能在实时存量未核的情况下签“无兼容影响”。如果发布owner补齐各服实例/存量零证据，并确认强制同版DLC先于活动开放，可将钓鱼部分按首发重做接受；否则补权益/限购迁移与混版处理后再合。两目标分支相同处理。',
'','迁移三门禁仍通过，它们证明按源搬运正确，不证明已合源业务对线上存量兼容。前次“无冲突/技术门禁通过”不作为本轮兼容可合结论。协议2671双端发布、QTE音频进包和艾琳娜边框遗留继续保留。',
'','原始证据：static_inventory.json、reward_reference_proof.json、master/dev_reward_refs_before/after.txt、resource_api_proof.json、config_upstream.json、igame_activity_readonly.json、igame_deployment_response_summary.json、datain_readonly_results.json、datain_asset_freshness.json、MR5483_notes.json。错误空模式输出保存在D:/X3Export/compat-review-20261112-invalid-empty-pattern，已标为INVALID，不参与结论；无项目改动。','']
out=HERE/'兼容自查结论.md';out.write_text('\n'.join(parts),encoding='utf-8');print(out,'bytes',out.stat().st_size)
