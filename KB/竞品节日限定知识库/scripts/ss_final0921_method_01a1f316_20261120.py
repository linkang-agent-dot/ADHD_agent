"""Modular final-policy handover; preserve prior technical method details as historical reference."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent;A=R/'美术资产/交付暂存/A主城_20261119/SS_01a1f316';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=A/'方法与接管_当前.md';history=A/'方法与接管_历史_0906.md';assert not history.exists();history.write_bytes(p.read_bytes())
p.write_text('''# SS主城接管：09:21最终口径

接管者先判断ID是否已完成，再判断原生记录归谁；不要按产出窗口或旧批号重做已经批准的内容。

## 决策与当前范围

- **已完成30**：首10、LZ bulk00110、主城0912精确10，leader确认全部已交夜班。唯一可接库版本为[已批汇总](leader已批_汇总/manifest.json)绑定的原媒体；30个ID禁止再编码、报审或重计。各源冻结文件不改，本窗同ID不同媒体只留历史，不继承ready。
- **只列未批**：LZ153＝26已有自验待leader＋127未通过；主城91、协作40，另已批30，共314。旧193/173/163是包含已批的历史，不能相加。按原映射records插入顺序，LZ未批前段133＋原37已录例外扣已批后余20；其余后段不扩新ID。后续各20让渡继续保留。
- **bulk004未批6**：29201052/29201178/29201189/29201190/29201472/29201475，本窗确有原生记录，已共享顶部认领本窗收尾。5款现成自验媒体留索引，不重复租机/编码；1052完整原PNG ZIP存在但主体极小未合格。批准的bulk004四根已关闭。所有证据见[最终策略](最终口径_0921.json)。
- 归属/批准更新不增A/B/C，旧9个归属撤回事件也不当新产出恢复；原记录保历史。本轮未新录、未安装、未改网页或主城窗私有文件。

## 唯一执行入口

先读[共享分工顶部](分工_SS_20261120.md)、`最终口径_0921.json`、`本窗当前_范围与进度.json`、[127逐款卡点指针](当前剩余.json)；有疑问先在共享顶部写一行认领，不再等leader。`待审索引_最终0921_26款/manifest.json`只列26个未批既有版本，不包含已完成ID。

新录提交、编码stage、publish均先用`ss_scope_guard`读最新已批闭集及未批归属；批准ID直接拒绝。新参数另建不可变输入，不能改已绑定快照。原job通过还须原帧/时钟/材质及实际GIF自验；批准另出精确版本，不回写旧报审。

## 原源与渲染方法

原SS索引G/R5155精确world＋全PPtr对象闭包；只取对应DLC，整bundle字节不改，不下/装游戏APK。Gamma/GLES3、原15排序层、原Shader pass和原Sprite平面45/45正交中性预览，不宣称原客户端机位/全环境。所有重源/帧/媒体E盘，D≥5GiB。

V4/V7/V8及原字段、Sorting、Particle/Simple恢复、FSM完整状态/退出边、精确原空PS槽按实际活粒子0放行的具体规则见[历史技术方法](方法与接管_历史_0906.md)。它是技术参考，旧数量和归属无效；不能泛放未知脚本、null主材质、零时钟或尚未恢复的原运行分支。封面原速≤6秒/≤3MiB，完整区间留详情，实际解码接触表必须看。主体极小/洋红/原inactive仍拒收，不补画/强启用。

## 仍未通过与下一步

127＝120Night语义/场景未闭合＋2原根各15秒180帧RGB相同、未见独立动态＋5技术/视觉阻塞。29201164/29201165只完成原Shader/原生观察，不宣称完整客户端永久静态，也不造动态GIF。Night已恢复的私有type0高细节分支不是完整世界昼夜；任何未知资源请求失败，不猜Show/Hide。

本窗V9两根29200668/29200712已编译Succeeded/0错/exit0并冻结，范围只这两根、原prefab激活不改、未恢复请求拒绝；[冻结输入及阻塞](运行阻塞_VN2_1247/README.md)。新作业仍须fresh devices＋worker≥3GiB，队列超15分钟只取消自己的；只租空闲兼容设备、用完卸自有工具并留归还回执，不清别人workspace。原BL5等大PNG批不能因job passed就假称artifact已取回。网页只夜班01a1ef08写。
''',encoding='utf-8')
snapshot_path=Path(read(A/'当前剩余.json')['manifest']);snapshot=read(snapshot_path);snapshot['own_leader_approved_count']=0;snapshot['own_approved_count_scope']='Active153 are unapproved; global30 completed separate.';snapshot_path.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2),encoding='utf-8');pointer=read(A/'当前剩余.json');pointer['sha256']=hashlib.sha256(snapshot_path.read_bytes()).hexdigest();(A/'当前剩余.json').write_text(json.dumps(pointer,ensure_ascii=False,indent=2),encoding='utf-8')
p=Path('C:/ADHD_agent/CodexMemory/RECIPES.md');lines=p.read_text(encoding='utf-8-sig').splitlines();found=[]
for i,line in enumerate(lines):
 if line.startswith('- **SS原世界主城GIF'):
  found.append(i);end=line.find('**',5);assert end>0;lines[i]='- **SS原世界主城GIF最终30已批完成**'+line[end+2:]+' 最终09:21：首10＋LZ001＋主城0912共30已批并已交夜班，按ID关闭不再编码/报审/重计；批准仅绑定各原媒体版本，本窗其他版本不继承ready。未批有原生谁收尾，先共享顶部认领，不按批次或数字ID猜原序。最新入口=SS_01a1f316/方法与接管_当前.md、最终口径_0921.json。'
assert len(found)==1;p.write_text('\n'.join(lines)+'\n',encoding='utf-8')
print(json.dumps({'method':str(A/'方法与接管_当前.md'),'prior_method_preserved':str(history),'approved_closed_count':30,'remaining_pointer_SHA_updated':True},ensure_ascii=False))
