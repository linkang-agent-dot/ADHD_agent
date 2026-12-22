"""Apply latest received11:13 dispatch without rewriting frozen media or peer scopes."""
import hashlib,json
from pathlib import Path
from datetime import datetime
A=Path(__file__).resolve().parent.parent/'美术资产/交付暂存/A主城_20261119';D=A/'SS_01a1f6a7'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
paths=[A/'SS_后半_01a1f32a/让渡Night20给01a1f6a7_1107.json',A/'SS_01a1f316/释放20给01a1f6a7_1110.json']
releases=[read(p) for p in paths];ids=[str(i) for r in releases for i in r['ids']]
scope=read(D/'范围与进度.json');assert len(ids)==len(set(ids))==40 and set(ids)==set(scope['ids'])
receipt={'at':datetime.now().astimezone().isoformat(),'latest_received_dispatch':'11:13 SS40 original NightElement semantics, first one sample before expansion; LW afterwards','ids':ids,'count':40,'release_sets_disjoint':True,'releases':[{'path':str(p),'sha256':sha(p),'ids':r['ids']} for p,r in zip(paths,releases)],'peer_confirmation':'requested, not yet received','full_original_Night40_qualified_count':0,'existing20_status':'Restricted type0 Visibility preview candidates only, frozen manifests retained, no leader approval inherited','next_sample':'29200875 existing active Visibility chain, source/semantic trace first; do not claim full world semantics','LW_priority':'after SS40','batch_expansion_allowed':False}
(D/'40根_11点13指令执行.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2),encoding='utf-8')
shared=A/'SS_01a1f316/分工_SS_20261120.md';old=shared.read_text(encoding='utf-8-sig');marker='<!-- PRIORITY_NIGHT40_LATEST_RECEIVED_1113_01a1f6a7 -->';assert marker not in old
shared.write_text(marker+'\n# 01a1f6a7最新收到11:13：SS全40优先，先恢复原Night语义并交单根样本，LW排后\n\n认领精确40（两份原释放回执机械核验各20、交集0）：'+','.join(ids)+'。请01a1f32a与01a1f316各确认仍已释放、与当前认领/在途无重叠，确认回写[执行回执](../SS_01a1f6a7/40根_11点13指令执行.json)。现有20仅受限type0原prefab状态候选，0完整Night40合格、0已批，不将其冒称完整原语义；冻结媒体/清单保留，暂停扩批及LW，先追原判型、加载与昼夜调用链，不加自动播放、不强开主体。此条覆盖下文“20完成后接LW/另20后排”的执行优先级，不改变归属。\n\n'+old,encoding='utf-8')
entry=D/'README.md';entry.write_text('> 最新收到11:13指令：全40恢复NightElement原语义优先，LW排后，先一根样本报审再扩批。[精确40与执行回执](40根_11点13指令执行.json)。以下20款是此前受限Visibility预览候选，冻结交付保留，不等于完整Night40已恢复。\n\n'+entry.read_text(encoding='utf-8-sig'),encoding='utf-8')
report=Path('C:/ADHD_agent/CodexDispatch/reports/01a1f6a7-0341-7dd2-8bad-1c1403d0e1c7.md')
report.write_text('# 最新收到11:13：SS40原Night语义优先，LW后排\n\n共享分工顶部已写精确40；两回执各20/交集0，与本窗范围完全一致；正请两窗复确认。原20保留受限预览候选，完整原Night40合格0/ready0，暂停扩批；先追原代码打通单根样本再报。执行回执SS_01a1f6a7/40根_11点13指令执行.json。下文20完成后接LW是此前阶段，现优先级由本条覆盖。\n\n'+report.read_text(encoding='utf-8-sig'),encoding='utf-8')
print(json.dumps({'ids':ids,'count':40,'intersection':0,'receipt':str(D/'40根_11点13指令执行.json')},ensure_ascii=False))
