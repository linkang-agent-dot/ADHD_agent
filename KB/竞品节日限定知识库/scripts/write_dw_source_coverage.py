"""Index frozen original-action candidates separately from online acceptance."""
import hashlib,json
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
load=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
entry=load(ART/'DW_两根原生蒙皮与童话候选_20261119.json')
next_entry=load(ART/'DW_多rig_source_r2_第二批入口_20261119.json')
paths=[ART/'DW_行军原动作_批1_20261119.json',ART/'DW_行军原动作_批2_20261119.json',Path(entry['two_native_roots_manifest']),Path(entry['fairytale_body_only_manifest']),Path(next_entry['frozen_manifest'])]
catalog=[r for r in load(ART/'八款游戏皮肤索引.json')['records'] if r['game']=='Dark War' and r['kind']=='行军外观']
aliases={}
for r in catalog:aliases.setdefault(r['resource_keys'].get('model_world') or r['resource_keys'].get('model'),[]).append({'key':r['key'],'name':r['name'],'is_default':r.get('is_default',False)})
records=[]
publication=ART/'行军动作还原/混合附件器_apply_26根_20261119_线上交付.json'
new_online={r['model'] for r in load(publication)['records'] if r.get('project')=='dark_war_survival' or any(k.startswith('dark_war_survival-') for k in r['keys'])} if publication.is_file() and load(publication).get('published') else set()
for path in paths:
    data=load(path)
    for row in data['records']:
        gif=Path(row['gif']);sha=hashlib.sha256(gif.read_bytes()).hexdigest();assert sha==row['gif_sha256']
        model=row['model'];assert model in aliases
        records.append({'model':model,'records':aliases[model],'gif':str(gif),'gif_sha256':sha,'frames':row.get('gif_frames',row.get('frames')),'source_manifest':str(path),'online':bool(data.get('published')) or model in new_online,'attached_pending_online':model not in new_online and data.get('status')=='attached_pending_web_verification','default_reference':model=='WorldTroop','limits':'完整本体/原动作候选；原Shader与随附FX缺口按原manifest分栏，未宣称全部完整效果已验。'})
assert len(records)==len({r['model'] for r in records})==33
assert {r['model'] for r in records}==aliases.keys() and len(catalog)==35
out=ART/'DW_35配置原动作GIF_覆盖与余项_20261119.json'
data={'at':datetime.now().astimezone().isoformat(),'source_configurations':35,'world_roots':33,'source_action_candidate_roots':33,'online_roots':sum(r['online'] for r in records),'attached_pending_roots':sum(r['attached_pending_online'] for r in records),'unattached_roots':sum(not r['online'] and not r['attached_pending_online'] for r in records),'frames':sum(r['frames'] for r in records),'records':records,'limits':'全量原动作候选覆盖不是全量完整效果完成声明；默认根只作参考，源表同根别名保留。'}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# DW35配置：原动作GIF覆盖与余项','',f"{data['at']}。35条原表配置对应33个world根，33根均已有冻结原动作GIF候选，共{data['frames']}帧。",'',f"当前上线{data['online_roots']}根，本地接库待线上{data['attached_pending_roots']}根，尚未接库{data['unattached_roots']}根。这是原动作候选覆盖，不是全部完整效果验收。",'',f'[逐根GIF、源清单、SHA与别名]({out.name})。','', '## 剩余8根接库入口','',f"- 两根原生蒙皮与童话：`{ART/'DW_两根原生蒙皮与童话候选_20261119.json'}`。GPU默认8显示帧只作参考；PurpleBoss160帧原run；童话60帧复用、4原FX网格和10PS待补。",f"- 其余5多rig：`{next_entry['frozen_manifest']}`。KongLong/VIP/EasterRocket/HaiLi/ShuiMao，30/30/80/18/60原帧；粒子与额外Animator依源对象另列。",'', '当前先收口已接库10款的整批网页验证；再将剩余8与后续LZ独立候选组成≥10款批次，或按用户进一步指令收尾。不能用默认根、不同朝向或同根别名凑新皮肤数。', '', 'worker均已退出Blender。停止真机，保持单网页写者；D≥5GiB、空闲内存≥3GiB才开下一渲染批。']
if data['online_roots']==33:
    md=[line.replace('## 剩余8根接库入口','## 原源入口与效果余项') for line in md]
    md=['33个world根已全部接库并通过批量网页验证。默认GPU共享根只作参考，原表两别名保留；其余皮肤的本体动作与随附效果完整性须分别看当前矩阵及逐根回执。已验主体不返工，缺原PS、额外FX或宿主语义的项保留明确缺口。' if line.startswith('当前先收口已接库10款') else line for line in md]
out.with_suffix('.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps({k:v for k,v in data.items() if k!='records'},ensure_ascii=False))
