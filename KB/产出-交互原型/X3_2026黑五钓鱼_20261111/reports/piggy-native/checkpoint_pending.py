from pathlib import Path
import json,hashlib,subprocess,sys
R=Path(__file__).parent;P=R.parents[1];old=json.loads((P/'reports/master-only/delivery-summary.json').read_text(encoding='utf-8'));sha=hashlib.sha256((P/'index.html').read_bytes()).hexdigest();assert sha==old['html_sha256'];nodes=json.loads((R/'prefab-nodes.json').read_text(encoding='utf-8'));use=next(n['line']for n in nodes if n['path'].endswith('/Content/Use'));f=R/'差异清单_待基准确认.md';s=f.read_text(encoding='utf-8').replace('prefab:1768、4350附近（准确路径看nodes）',f'prefab:1768、{use}');s+='\n已补查PackPrice原字段Id/Dollar：103=299美分（$2.99），111/116/115=1999/4999/9999美分；源码与配置冲突不是单纯文案差异。完整物理行及各档鱼饵/钻石/VIP奖励在price-rewards-source.json。\n\n[保留批准A猪的三状态静态稿](draft-states-contact.jpg)仅展示f6界面结构及未满/满/已买的节点显隐，未接当前网页；实际满罐粒子/砸罐动态、锁态按钮最终灰度、当前包实例仍实机未核。指定代码里已买重开会隐藏购买和锁态按钮，满罐描述仍保留；这是一处源代码表现，不冒称已经优化为清晰的“已领取”界面。\n';f.write_text(s,encoding='utf-8')
state=f'''# 存钱罐在途接管

当前状态：真源调查／并排和三状态静态稿有证据，尚未改当前网页，未报存钱罐实现完成。GUI任务reports/piggy-native/gui-evidence.json处于进行中。当前线上本地入口index.html仍master-only版本SHA `{sha}`。

阻塞的唯一业务决定：用户/leader需确认采用现役f6入口的单罐60/$2.99/4903076，还是三档配置60/120/180/$19.99/49.99/99.99/4903120~122并复用大富翁切档窗口。前者真实入口已核，后者配置和原生UIMonopolyPigBanck切档/共享进度机制已核但钓鱼入口未接；E盘piggy_mock.py是反射换皮稿，目标30_截图未落盘，不能冒称实机入口已验证。已发async选择题并两次向leader回报；未收到答案前不擅自选边或改奖励档位。

可直接复用：
- native-UiFishingPiggyBank.txt / native-UIFishPiggyBank.txt：冻结f6完整源；prefab-nodes.json含54个完整节点/组件/rect。
- native-sprites.json / guid-map.json：21张Sprite路径、尺寸、SHA，全部匹配冻结Git/LFS。没有改客户端。
- business-source.json / price-rewards-source.json：文本key、目标60、三档、售价、鱼饵/钻/VIP完整来源物理行。
- native-vs-web-before.jpg：左按prefab还原（非Unity截图），右网页实渲染；差异清单_待基准确认.md。
- draft-states-contact.jpg / draft-not-full.png / draft-full.png / draft-purchased.png：保留用户A猪，按单罐源结构渲染的静态草稿，未接主流程。render_native_reference.py和render_state_drafts.py可重跑。
- inspection.json：网页改前真实DOM；精确计划目标native.js/native.css/build_v2.py/index.html/new piggy.js/piggy_modules.py。inspect检查已通过；后两模块尚未创建。无当前任务runtime验收，不能complete或伪造旧视频证明。

下一步：基准确认后，按对应prefab原子整屏＋透明热区接网页，覆未满/可购买/已买及重开/连点/状态持久化，保留批准A猪和只展示大师；录新的干净连续流程，包含打开存钱罐，再真Claude复核与GUI finish/complete。此前白斜线修复和范围收窄已做，不回退。无当前任务新录像；旧master-only录像仅代表此前版本。
'''
(R/'在途接管.md').write_text(state,encoding='utf-8');f=P/'交接_01a1ca97_20261112.md';s=f.read_text(encoding='utf-8');banner='> **当前第一优先：存钱罐按实机还原在途。** [真源冲突、并排／三状态草稿与待确认决定](reports/piggy-native/在途接管.md)。真实入口单档与同提交三档配置冲突已上报，尚未改网页存钱罐，不能把此前A图标专项当本次界面已经对齐。\n\n';s=s.split('\n',1)[0]+'\n\n'+banner+s.split('\n',1)[1].lstrip();f.write_text(s,encoding='utf-8')
msg='存钱罐在途：源布局/资源和差异对照已可审，新增保留A猪的未满/满/已买静态稿 '+str(R/'draft-states-contact.jpg')+'；单/三档冲突需业务基准，选择题已发。f6真实入口单60/$2.99/4903076，同提交配置三档60/120/180、$19.99/49.99/99.99；查到原生三档UIMonopolyPigBanck但当前钓鱼未接，不能拿反射稿当现役实机。请leader确认目标或向用户要当前截图。确认前当前网页SHA仍'+sha+'未改，未接存钱罐新流程/录屏/验收，不报完成。全部已授权的真源调查、并排、差异与可复用静态准备已写 '+str(R/'在途接管.md')+'；收到基准即接网页与重录。'
p=subprocess.run([sys.executable,'-X','utf8','C:/ADHD_agent/CodexDispatch/dispatch.py','report','--session','01a1ca97-f558-7391-a3b5-ec94c04db9cf','--status','阻塞','--msg',msg],capture_output=True,text=True,encoding='utf-8');print(p.stdout,p.stderr);assert p.returncode==0
