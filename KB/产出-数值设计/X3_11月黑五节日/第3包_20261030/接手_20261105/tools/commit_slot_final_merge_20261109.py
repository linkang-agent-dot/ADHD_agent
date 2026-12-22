from pathlib import Path
import json,subprocess,os,datetime
R=Path(__file__).resolve().parents[1];O=R/'MR5230解冲突_20261109';W=Path('D:/X3Worktrees/bf-slot-df-b776-20261105');env=dict(os.environ,GIT_OPTIONAL_LOCKS='0')
def git(*a):return subprocess.check_output(['git','-C',str(W),*a],env=env)
m=json.loads((O/'最终候选.json').read_text(encoding='utf-8'));backend=json.loads((O/'最终后端与导表回执.json').read_text(encoding='utf-8'))['checks'];client=json.loads((O/'最终客户端编译回执.json').read_text(encoding='utf-8'));classification=json.loads((O/'最终审计_授权撤表与Text软警告归因.json').read_text(encoding='utf-8'));audits=json.loads((O/'最终预审_提交后审计.json').read_text(encoding='utf-8'))
assert git('branch','--show-current').strip()==b'feature/bf-slot-v1-df-20261105';assert git('write-tree').decode().strip()==m['tree'];assert not git('diff','--name-only').strip()
assert backend['export']['exit']==0 and backend['static']['exit']==0 and all(r['exit']==0 for r in backend['build'])
assert all(r['exit']==0 for r in client['phases']) and client['tree']==m['tree'];assert classification['unexplained_table_or_row_losses']==0 and classification['effective_translation_mismatches']==0 and classification['coupon_code_protocol_test_symbols']==0
assert all(r['exit']==0 for r in audits['checks'] if r['check']!='L2值级');l2=(O/'最终预审_L2值级.log').read_text(encoding='utf-8');assert '  2 处' in l2 and 'Text__Text.tsv' in l2 and 'col0:' in l2
message=O/'最终合流_commit_message.txt';message.write_text('''Merge dev_festival c45d33f0dd7 into feature/bf-slot-v1-df-20261105

X3NEW-3791 对齐最新节日基线，完整移出3740多倍券功能。

冲突清单及融合：
- client/Assets/Editor/Config/DisplayKey/Display_Item.asset
- client/Assets/Res/Config/DisplayKey/Path_Activity.asset
- client/Assets/Res/Config/DisplayKey/Path_Item.asset
- client/Assets/Res/Config/DisplayKey/Path_Video.asset
  按三方key并集保双方新增，0同key互斥、0死链。
- server/GameServer.Hotfix/PlayerMeta/PayMeta.Refund.cs
  保目标3715无实际扣除不发邮件的新规则，逐块撤coupon；最终与目标该文件完全一致。
- client/Assets/Scripts/CSShared/Common/Version/VersionControl.cs
  以目标2668为起点官方ProtogenCli统一生成2669，MD5 C177D7248A251C48802BF3B51D34B683。

用户明确要求撤除独立多倍券：删除GiftCouponGate/准备/取消/支付/退款/收据，客户端选券与SDK钩子，5个消息及字段16（reserved），专属测试/配置类/布局/schema/规则表。
保留普通折扣券、钓鱼和两类团购事务、家具兑换行3791004；老虎机数值不变。停用券道具/图标/文案仅作历史数据，不再有可执行功能。

审计：44表双向审计零非预期丢失；原始L1仅报明确撤除ActvGiftCoupon规则3791。
L2仅2处Text打包key拆组，105587 key×16语三方有效值比较0差异；目标未改行真变0，L3零串列，Pack家族零撞号，两父i18n key零丢。
Text宽行软警告由拆组继承，未出现有效译文丢失；静态硬拦0。
官方完整ExportTable exit0；Center/Game/Map编译0错；Framework/LoopScroll/GameMainLogic/Builder离线编译0错；撤券后老虎机28项单测通过（原44中16项券测试随功能移除）。

界面额外修复：主标题旧孤儿渐变GUID迁现役UIGradient，保持原金色端点，v5构造器清理旧组件；该资源新运行渲染复核另记，不冒用旧9项录屏的源哈希。
WIP MR5230，仅推源分支，不合dev_festival、不部署。
''',encoding='utf-8')
log=O/'最终合流_commit.log';assert not log.exists()
with log.open('wb') as f:p=subprocess.run(['git','-C',str(W),'commit','-F',str(message)],env=env,stdout=f,stderr=subprocess.STDOUT)
assert p.returncode==0,'Read '+str(log)
sha=git('rev-parse','HEAD').decode().strip();parents=git('show','-s','--format=%P',sha).decode().split();assert parents==m['parents'];assert git('rev-parse','HEAD^{tree}').decode().strip()==m['tree']
(O/'最终实际提交.json').write_text(json.dumps({'at':datetime.datetime.now().astimezone().isoformat(),'commit':sha,'parents':parents,'tree':m['tree'],'log':str(log)},ensure_ascii=False,indent=2),encoding='utf-8');print('ACTUAL_FINAL_MERGE_COMMIT',sha,flush=True)
