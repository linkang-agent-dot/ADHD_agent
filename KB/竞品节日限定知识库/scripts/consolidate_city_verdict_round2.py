"""Freeze the second source audit, preserving the immutable first media delivery."""
import hashlib,json
from collections import Counter
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产';BASE=ART/'主城皮肤_批次_20261119'
STAGE=ART/'交付暂存/A主城_20261119'
old=BASE/'主城判定总账.json';data=json.loads(old.read_text(encoding='utf-8'))
rows=data['records'];bykey={r['key']:r for r in rows}
index=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
identities={r['key']:r for r in index}
source_paths=[BASE/g/'batch.json' for g in ['LastWar','TopForce','WOS','SS']]
sources=[]
for p in source_paths:
    raw=p.read_bytes();d=json.loads(raw);sources.append({'path':str(p),'sha256':hashlib.sha256(raw).hexdigest()})
    for r in d['records']:
        t=bykey[r['key']];t.update(has_dynamic=r['has_dynamic'],gap=r['gap'],source_audit_round2=r,
                                  evidence_manifest=str(p),source_lookup_complete=True)
        if 'dynamic_evidence' in r:t['dynamic_evidence']=r['dynamic_evidence']
        t['dynamic_audit']={'status':'原根组件正证据' if r['has_dynamic']=='是' else '原源链路未闭合，具体原因见gap',
                            'manifest':str(p),'prefab_scanned':bool(r.get('root_audits'))}
for r in rows:
    origin=identities[r['key']]
    r['record_origin']='包内配置' if origin.get('skin_id') else '公开参考未绑ID'
    if not r.get('gap') and r['has_dynamic']=='未确定':
        r['gap']='原根或材质/Shader/运行时脚本依赖尚未完整闭合；保持未确定。'
counts=Counter(r['has_dynamic'] for r in rows)
assert len(rows)==927 and counts=={'是':88,'否':62,'未确定':777},counts
origin_counts=Counter(r['record_origin'] for r in rows);assert origin_counts=={'包内配置':890,'公开参考未绑ID':37}
stats=[]
for game in dict.fromkeys(r['game'] for r in rows):
    group=[r for r in rows if r['game']==game];c=Counter(r['has_dynamic'] for r in group)
    stats.append({'game':game,'records':len(group),'config_records':sum(r['record_origin']=='包内配置' for r in group),
                  'public_unbound':sum(r['record_origin']=='公开参考未绑ID' for r in group),
                  'dynamic':c['是'],'static':c['否'],'unresolved':c['未确定']})
data.update(at=datetime.now().astimezone().isoformat(),round=2,counts=dict(counts),stats=stats,
            source_identity_counts=dict(origin_counts),round2_sources=sources,
            source_lookup_scope='927条目身份/现有原源引用已分账；不等于927原prefab全部到手或判完。',
            status='动态88、静态62、未确定777；原根缺失/空壳/公开未绑ID均明确留缺口')
data['delivery'].update(new_completed_verdicts=138,new_positive_dynamic_verdicts=76)
out=BASE/'主城判定总账_第2轮.json'
out.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
target=STAGE/out.name;target.write_bytes(out.read_bytes())
summary_sha=hashlib.sha256(target.read_bytes()).hexdigest()
per=STAGE/'判定JSON_第2轮';per.mkdir(exist_ok=True)
for r in rows:
    proof={'key':r['key'],'game':r['game'],'id':identities[r['key']].get('skin_id'),'name':r['name'],
           'record_origin':r['record_origin'],'has_dynamic':r['has_dynamic'],'gap':r.get('gap'),
           'source_audit':r.get('source_audit_round2') or r.get('batch_evidence') or r.get('dynamic_audit'),
           'dynamic_evidence':r.get('dynamic_evidence'),
           'media_delivery':str(STAGE/'逐款JSON'/(r['key']+'.json')) if (STAGE/'逐款JSON'/(r['key']+'.json')).is_file() else None,
           'verdict_summary_sha256':summary_sha}
    (per/(r['key']+'.json')).write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
assert len(list(per.glob('*.json')))==927
md=['# A主城：第2轮逐条判定与缺口','',
    '先看结果：927条主城索引中，动态88、静态62、未确定777；静图61款和真机GIF12条已在同目录第一批交付。',
    '', '**分母纠正：927是条目，含890条包内配置＋37条WOS公开参考未绑ID；不能统称927配置。第一批旧文档的“927配置”为历史误称，以此分账为准。**','',
    '|游戏|包内配置|公开未绑ID|动态|静态|未确定|','|---|---:|---:|---:|---:|---:|']
md += [f"|{s['game']}|{s['config_records']}|{s['public_unbound']}|{s['dynamic']}|{s['static']}|{s['unresolved']}|" for s in stats]
md += ['', '## 本轮新证据','',
    '- Top Force4款原Model根有Animator/粒子等正证据：远古之树1003、战争之王1004、浮空要塞1005、惊吓鬼屋1006。它们的世界ModelWorldHigh数值映射仍未闭合，不能说世界表现已验。默认/女性专属/圣诞汪汪队3款仍未确定。',
    '- Last War尊享装扮16002原world有Animator；348条实际优先model_world_advanced不在原容器索引。旧model_world多为chenbaopifu_loading，禁止拿加载占位的动画给真实皮肤批判是。制作中/预启礼盒也单列，暂不作为真实主城完成。',
    '- WOS65条包内配置逐条关联skin_resources，世界逻辑资源名查新版assets_1.34.19；37条公开参考明确记录未绑配置ID。抽查scene_world_building_castle_dress_1原URL只有60字节UnityFS空壳、版本头2020.3.30f1，不能替新版原件；记录索引预期大小、原URL、实际SHA，未以文件名anim推动态。',
    '- SS314款的Model_3d/PreviewModel字段均为空；Id/Image等精确原资源名查现有83192容器仍未闭合世界根。只证明缺显示映射，不证明静态。',
    '', '## 交付与接管','',
    '最新总账为 `主城判定总账_第2轮.json`，927份逐条JSON在 `判定JSON_第2轮/`；媒体73份原逐款JSON保持在 `逐款JSON/`。本轮新增5条动态正判，累计本窗口新增138条明确判定（静62/动76），加既有LA12动为总88动。',
    '', '第一批 `manifest.json` 及73媒体字节保持不变；leader按原批接61静图、按最新真机授权审12条GIF，夜班唯一写网页。本轮没有新媒体、新拍摄、新APK、Blender或Unity启动。',
    '', '仍需处理：777未确定并未冒称已判完；优先取得LW真实DLC世界根、WOS有效解密原根、SS原加载映射，以及3个游戏默认等级显示、DW总统官邸脚本/材质和LA1001Shader。可得原源之后沿本案脚本复核，不回退占位。','']
(STAGE/'第2轮判定与缺口.md').write_text('\n'.join(md),encoding='utf-8')
(BASE/'第2轮判定与缺口.md').write_text('\n'.join(md),encoding='utf-8')
proof={'at':data['at'],'records':927,'per_item_json':927,'source_identity_counts':dict(origin_counts),
       'counts':dict(counts),'source_audits_read':len(sources),'output_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
       'new_dynamic_verdicts':5,'new_media':0,'published':False}
(STAGE/'validation_第2轮.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'delivery':str(target),'proof':proof},ensure_ascii=False))
