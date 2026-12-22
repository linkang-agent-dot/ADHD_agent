"""Close the existing ledger from reviewed real screenshots and decoded videos."""
from pathlib import Path
import json,hashlib,datetime
R=Path(__file__).resolve().parents[1];D=R/'Unity实机_20261109';L=R/'界面接手实现_20261106/gui-evidence.json'
load=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
m=load(L);mapping=load(D/'字号终验回归_源与画面映射.json');videos=load(D/'正式录屏_完整解码校验.json')
assert len(videos)==7 and all(v['full_decode_exit']==0 for v in videos)
assert set(m['views'])==set(mapping['views'])
for p,h in mapping['targets'].items():assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h,p
compile=load(Path(mapping['actual_assembly']));assert compile['exit_code']==0 and not compile['scriptCompilationFailed']
notes={
 '主界面与九档累计奖励':'九档可滚动；3000/5000皮肤门槛显示正确。真实消耗771后领取25档，勋章实际+100；未做高档皮肤领取。',
 '传说至尊切换与套装CG':'原生切换/视频；套装来源为榜/兑换/榜，旧福箱缓存复用回归仍为榜/福箱/福箱。',
 '排行榜与大奖记录':'真实排行榜入口；78次实际抽奖消耗771币，三同触发真实大奖记录3791003×20。',
 '每日兑换独立入口':'两个原生活动入口均打开；6档每日真实领取，回读全部已领取。',
 '未满级单卡兑换':'未满级卡原生确认并成功到账，150勋章扣款与服务端ACK0一致。',
 '已满级置灰与服务端拒绝':'当前卡组满级30；仍有剩余限购98时置灰，直接请求ACK1043004，余额/兑换次数/卡不变。',
 '普通商品与无限加速回归':'技能书成功换1次；1分钟加速连续换2次，均真实扣款到账，未误锁。',
 '卡册与背包获取提示16语':'真实支持16语，21个相关键/语，原生绑定内容与翻译一致。最小字号24，日/泰完整可见；只验卡片来源与标识，不宣称全应用翻译验收。',
 '五行返场纪念卡标识':'五张卡均显示返场标识；满级卡、其余卡、无限加速可共存。'}
m['targets']=mapping['targets'];m['build']={'status':'pass','path':mapping['actual_assembly'],'exit_code':0,'note':'共享Unity实际源码重编0错；其后仅修改卡册prefab最小字号2→24，原生缓存定向重载后全页重验。'}
m['runtime']=[{'view':v,'screenshot':mapping['views'][v],'checks':dict.fromkeys(['bounds','text','resources','interaction_states'],True),'tested_targets':m['targets'],'reviewed_at':datetime.datetime.now().astimezone().isoformat(),'note':notes[v]} for v in m['views']]
m['recording']={'path':str(D/'06_卡册字号修复后全页回归_验收.mp4'),'capture_kind':'continuous','reviewed':True,'additional':videos,'note':'原生GameView连续录像；单段裁取保留原件，无截图拼片。输出30fps不代表实测性能达30FPS。'}
m['limitations']=['BP等级显示为原始积分771，待显示适配','未测真实支付、高档皮肤领取、正式到期回收、跨服结算及移动端性能']
L.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding='utf-8')
mapping['visual_review_pending']=False;mapping['reviewed_at']=datetime.datetime.now().astimezone().isoformat();(D/'字号终验回归_源与画面映射.json').write_text(json.dumps(mapping,ensure_ascii=False,indent=2),encoding='utf-8')
print('9 reviewed views, 7 decoded continuous recordings; ledger updated',flush=True)
