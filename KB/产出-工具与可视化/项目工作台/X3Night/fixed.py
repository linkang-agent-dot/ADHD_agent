from pathlib import Path
import json,sys,re,time,datetime as dt,hashlib,html
B=Path(__file__).resolve().parent
sys.path.insert(0,str(Path.home()/'.agents/skills/x3-config-review/scripts'))
import build_review as rules
NAMES={'code':'代码审查','config':'配置审查','numeric':'数值审查'}
CODE=[
'出包检查。读取同一提交的 BundleMarkConfig、MarkedFolder、Context、MainPromotionGate 和保留清单。改 DOWNLOAD 前反查预制体、场景、材质等直接及间接依赖，核对来源为 Main、目标为按需和历史基线。报告证据链和行号，存续主包或构建条件未核实必须注明，不得靠扩白放行。',
'视频收集。按实际目录核对 SeparateOnDemandVideoFolders 精确匹配，区分特殊收集、逐段或整目录。路径迁移核对磁盘、meta、DK、Catalog、Tools、旧硬编码。单列段数、合计及最大体积；目录已拆也要单独查静态直引。参考大富翁 341a51d910f 与 DF 目录差异。',
'播放生命周期。接入前对照仓库已有异步加载、文件路径与 URL 播放实现。解除预制体引用时查 decoder.clip 判空、HasClip、数组索引与 Editor 回退；老包 IL2CPP 裁剪过的 VideoClip.length/width/height 不得新增直调。覆盖弱网首播、连点、跳过、关闭、切后台、下载失败回退及资源释放；确认下载和回调能否取消，跳过不被旧等待阻断。',
'增量与版本。按首末真实差异查代合、撤回、同字段多改、旧分支遗漏、配置与代码是否同包。区分 DF、master、dev 与仅当前分支有意保留的差异。',
'服务端复核开关、活动时间、资格、付费和扣发原子性，检查并发重试幂等、重复领取、背包已满、断线重连、跨日和结束补发。',
'对象生命周期与回调。检查异步返回后页面销毁、空引用、索引边界、监听解绑、对象复用、重复点击和遮罩残留。核对奖励弹窗与动画顺序。',
'历史换皮与入口。查旧活动ID、旧资源、仅有首页入口无功能、复用预制体引用、红点与解锁、资源优先修复，禁按单一皮肤ID临时硬编码。',
'交付与回归。检查实际合入、导表产物、客户端热更/DLC依赖、编译或测试证据。脚本点偏、账号环境、活动未开及无证据不得记通过或产品BUG。']
EXTRA=[
'万圣勋章事故。兑换币按可兑换物折钻与消耗量反算；钥匙按锚点售价单独核价。核对回收补偿、库存、人数和总敞口，超过单价报警，至少一千万钻单列；禁止把克隆值当独立基准。',
'圣夜截击及同类限时玩法。分免费、通行证、直购与特权计算每日和全期次数、伤害、保底、尾刀与参与分配。无付费与极端付费两端推演，避免重复计算齐射或叠加收益。',
'奖池、排行、重复获得与转化。查权重合计、期望成本、保底重置、重复折算、跨榜重复发放和日榜周榜差异；对照实际规则文案与服务端。']
def catalog():
 config=rules.ex_gate(rules.rd(rules.SOURCES['gate-config']))+rules.ex_gate(rules.rd(rules.SOURCES['gate-festival']))
 numeric=rules.ex_gate(rules.rd(r'C:\ADHD_agent\.claude\quality-gate\numerical-checklist.md'))
 assert len(config)>=22 and len(numeric)>=10
 extra=[l.strip() for l in rules.rd(r'C:\ADHD_agent\.claude\quality-gate\numerical-checklist.md').splitlines() if l.startswith('| 兑换池深')]
 lists={'code':CODE,'config':config,'numeric':numeric+EXTRA+extra}
 return {role:{role[:1].upper().replace('C','K' if role=='config' else 'C')+('%02d'%i):v for i,v in enumerate(lines,1)} for role,lines in lists.items()}
def render(c):
 return '# X3 固定三审清单\n\n按同一份 DF 快照分轮核对。每条必须有判定、依据、实际值或所查路径。不适用写理由，缺证据写未核，不允许空白放行。配置日常闸门沿用 config / festival-review 的原文；活动专项仍须按 x3-config-review 原台账走完 verify_ledger.py。数值闸门沿用 numerical-checklist 及追加事故。\n\n'+'\n\n'.join('## '+NAMES[r]+'\n\n'+'\n\n'.join('- [ ] **'+k+'** '+v for k,v in entries.items()) for r,entries in c.items())+'\n'
def prep(d,info):
 from night import write,reason
 c=catalog();write(d/'checklist.json',c);write(d/'固定三审清单.md',render(c))
 for src,p in rules.SOURCES.items():
  if src in ('must-check','precheck-list','bug-lib','bug-index'):
   write(d/'history-rules'/(src+'.md'),rules.rd(p))
 cache=Path(rules.PRECHECK)/'scripts/_bug_cache.json'
 age=round((time.time()-cache.stat().st_mtime)/86400,2) if cache.exists() else 999
 write(d/'history-rules/index.json',{'age_days':age,'expired':age>7})
 from df_scan import scan
 try:
  stat=scan(info['sha'],d/'assets-check');summarize(stat,d/'assets-check')
  compare_static(d)
 except Exception as e:
  write(d/'assets-check/error.json',{'error':reason(e)})
def summarize(v,path):
 from night import write
 rows=sorted((x for x in v['videos'] if x[4]=='多段可能合包'),key=lambda r:-r[2])
 md=['# DF 资源静态预检','',v['sha'],'',f"已解析 {v['marks']} 条标记、{v['yaml'].get('.prefab',0)} 个预制体。{v['baseline']} 条历史基线，白名单外静态路径候选 {v['candidates']} 条。{v['binary']} 个非文本资源另列。",'','范围为 Assets/Res 与 Resources 中可读的 Unity 序列化文件，按目录继承、按需清单和引用图估算。未跑 Unity 收集器，无法确认实际入包、存续主包豁免、动态加载和运行中取消下载。候选不可直接当作出包失败。','','## 预制体直引视频','','|来源到目标|数量|','|---|---:|']
 from collections import Counter
 md += [f'|{s}|{n}|' for s,n in Counter(x[2].split(' -> ')[0]+' → '+x[0].rsplit('/',1)[0] for x in v['staticVideos']).items()]
 md+=['','## 按需多段，未命中逐段或特殊目录规则','','|目录|段数|总 MiB|最大单段 MiB|','|---|---:|---:|---:|']+['|'+ '|'.join(map(str,x[:4]))+'|' for x in rows]
 md+=['','独立核对跳过、冷启动、失败重试与预制体解除引用。优先按目录实际播放场景评估首播等待。单位为 Git LFS 声明的原视频大小或 Git 文件大小，非实测网络传输量。','未匹配登记 '+str(v['unmatched'])]
 write(path/'结论.md','\n'.join(md))
def validate(d,role,v):
 from night import get,require
 required=get(d/'checklist.json').get(role,{})
 require(required,'未载入固定清单')
 checks=v.get('checks',[])
 require(isinstance(checks,list) and len(checks)==len(required) and {x['item'] for x in checks}==set(required),'固定清单漏项、重复或编号错误')
 for x in checks:
  require(x.get('verdict') in ('通过','不通过','未核','不适用') and all(isinstance(x.get(k),str) and len(x[k].strip())>=3 for k in ('actual','basis')),'缺逐项证据或判定')
 if any(x['verdict']=='未核' for x in checks):require(v['status']=='partial','未核须标部分完成')
 if any(x['verdict']=='不通过' for x in checks):require(v['status'] in ['partial','issues'],'有问题不能报通过')
 if role=='code':
  s=get(d/'assets-check/scan.json')
  require(s.get('sha')==v['sha'],'资源扫描缺失或错版')
  if s['staticVideos'] or s['unmatched'] or any(x[4]=='多段可能合包' for x in s['videos']):
   require(checks and any(x['item'] in ('C01','C02') and x['verdict'] in ('不通过','未核') for x in checks),'视频疑点未核销，禁止绿灯')
 if role=='config' and get(d/'history-rules/index.json').get('expired'):require(v['status']=='partial','历史单索引过期')
def prompt(role):
 return '执行'+NAMES[role]+'。只审 checklist.json 中 '+role+' 的全部条目。读取 snapshot.json、changes.json、review-diffs.json、history.json、history-rules 真实历史清单、DF 下的配置，按改动类型匹配既往事故和受影响活动。'+{
 'code':'必读 assets-check/结论.md 和明细 CSV；引用链候选未排除、按需多视频未证实分包时 C01 或 C02 必须未核或不通过，列命中的目录、行号。缺构建依据不能确认拦包。',
 'config':'逐条引用原文检查，补查 must-check、precheck-list、bug-lib、bug-index 命中项。历史索引过期或缺必要证据写 partial。此为日常筛查，不替代完整配置专项台账。',
 'numeric':'独立算 ROI、道具锚点、回收敞口与限购，不读其他执行端的结论。'
 }[role]+' 只返回 JSON，除公共字段外 checks 为数组，每条用 item=原编号、verdict=通过/不通过/未核/不适用、basis=具体文件行号、表ID或基准、actual=实值、推导或排除原因。每项都要有依据和实值。任一未核整轮 partial，否则任一不通过整轮 issues。禁止猜测，不读其他审查员本轮结论。'
if __name__=='__main__':(B/'固定三审清单.md').write_text(render(catalog()),encoding='utf8')


def normalize(d,role,v):
 # Only downgrade. Missing entries or malformed IDs still fail validation.
 from night import get
 if v.get('status') not in ('issues','pass'):return
 gaps=get(d/'review-diffs.json').get('gaps',[])
 idx=get(d/'config-index.json')
 if gaps or (role!='code' and idx and (idx.get('omitted') or any(a!='ok' for a in idx['files'].values()))) or (role=='config' and get(d/'history-rules/index.json').get('expired')):
  v['status']='partial';v['summary']='部分证据缺失，需复核。'+v.get('summary','')

def compare_static(d):
 from night import get,write,txt
 data=get(d/'assets-check/scan.json')
 def items(v):
  return set([x[2] for x in v.get('staticVideos',[])]+['合包 '+x[0] for x in v.get('videos',[]) if x[4]=='多段可能合包'])
 prev=next((f for f in sorted(d.parent.glob('20??-??-??/assets-check/scan.json'),reverse=True) if f.parents[1].name<d.name and get(f).get('sha')),None)
 now=items(data);old=items(get(prev)) if prev else set()
 changes={'baseline':str(prev or '首轮，无可比基线'),'新增' if prev else '首轮':sorted(now-old),'仍命中':sorted(now&old),'不再命中_待实包复验':sorted(old-now)}
 write(d/'assets-check/前次对照.json',changes)
 p=d/'assets-check/结论.md'
 write(p,txt(p).split('## 与上轮对照')[0]+'\\n## 与上轮对照\\n\\n'+('；'.join(k+' '+str(len(v)) for k,v in changes.items() if k!='baseline'))+'。分包按目录、直引按路径计数，用真实包复核后再销项。\\n')
