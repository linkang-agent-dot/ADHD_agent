原问题与处理：玩家2803199（2880服）主动要求撤销11-21的双倍礼包3740007。按用户最终决定，同批系统邮件退1999金砖+1张3740000券，GM全额回收22信物/10000钻/28000阅历；本MR仅给已自动使用的Item2022×100登记欠账，从之后同道具到账抵扣。不适用我方事故多发的余额封顶。

## 唯一配置变更
- 最新基线：master@a00da2e0198356870c0e6039a7437a515db92602；源分支fix/ai45301-vip-debt-master-20261123→master。
- gdconfig/tsv/DebtRecycle__DebtRecycle.tsv追加1行：ID 1407268 / PlayerID2803199 / ServerID2880 / AssetList=[{"ID":2022,"Val":100,"Arg1":0}] / VersionID 7。
- 不带Arg2（不是封顶），不包含其他三项，不能另发adddebt2022，避免双重记账。
- 本地行号和版本是准备时的候选；提交前刷新origin/master并重核撞号、新版本及玩家lastAppliedVersion，必须高于既有水印。现有本玩家配置行0。

## 执行前置与本地验证
当前只是MR描述草稿：邮件文案未获leader确认，邮件/GM尚未提交；按用户顺序先做邮件与三项GM并回读后，才提交本MR。届时将回填mailId、GM opId和三项实扣。
WT本地ExportTable.py本轮已exit0；InputPath为自己WT，protoc/localization/MD5三签名齐、无Exception/Traceback；稀疏WT未含客户端的素材检查跳过，本改动不新增素材引用。不触发jolt、不在主仓导表。只提交上述TSV，不提交导出bytes、版本文件或其他资源。

## 合并后谁做、怎么生效
- 合并：用户或具备master合并权限的同事操作，本agent不合。
- 线上热更：用户或其明确指派的有权限线上服务端同事负责，具体姓名由leader落实并写入回执；本agent不热更、不私下触发Jenkins/jolt。
- 步骤：MR合入→有权限同事走现役生产配置构建/发布流程，核构建源包含merge commit→服务端配置热更/reload。DebtRecycleMgr.OnReload对在线玩家ApplyConfig；离线玩家下次登录ApplyConfig。无需客户端DLC。保留此行，不能在离线玩家入账前删除。

## 生效判据（不能只按0流水判未生效）
1. querydebt：lastAppliedVersion≥本批VersionID，并见cfg2022对应欠账；当前库存0时预期新增债100。先有基线，区分旧债；严禁清全债。
2. 服务端日志DebtRecycle.ApplyConfig：playerId2803199/serverId2880、applied1/newVersion本批，AddDebts来源cfg:apply。
3. 若入账时有2022库存，ods_user_asset reason_id=cfg:apply:recycle、Item_2022、减少量证明即时回收；**若库存为0，只挂Data.debts，正常可能没有该扣除流水**，不能据此判没生效。此时以上两项是必需证据。
4. 后续获得Item2022，DebtRecycle.Deduct先抵欠账、剩余才自动使用；记录累计抵扣直到本单100个道具清完。不是倒扣VIP等级或10000VIP积分。

报告与文案：C:/ADHD_agent/KB/_自动流水/客服单/双倍券数量争议_2803199_20261123/README.md。完整操作按FINAL_V3台账，旧四项adddebt及封顶版均禁止执行。
