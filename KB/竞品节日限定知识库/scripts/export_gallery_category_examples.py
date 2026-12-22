"""Hand over already verified examples, without duplicating media or inventing missing cases."""
import hashlib,json
from datetime import datetime
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent.parent;ART=ROOT/'美术资产'
CACHE=Path(r'D:\gamelab_cache\skin_catalog_8games_20261117')
batch=json.loads((ART/'DW_行军原动作_批1_20261119.json').read_text(encoding='utf-8'))
assert batch['published'] is True
proof_path=CACHE/'dw_march_batch1_verification_20261119/online-verification.json'
proof=json.loads(proof_path.read_text(encoding='utf-8'));assert proof['result']=='PASS' and proof['online']
cases={c['key']:c for c in proof['cases']}
rows=[]
for name in ['抵抗军战车','雷霆咆哮','蜂巢-Ⅱ']:
    entry=next(r for r in batch['records'] if name in r['names'])
    assert entry['complete_visible_appearance'] and entry['reviewed_all_frames']
    p=Path(entry['gif']);sha=hashlib.sha256(p.read_bytes()).hexdigest()
    assert sha==entry['gif_sha256']
    key=entry['keys'][0];assert cases[key]['visible_motion_changed'] and cases[key]['download_sha256']==sha
    with Image.open(p) as im:assert im.n_frames==entry['frames']
    rows.append({'case':'B2','key':key,'game':'Dark War','name':name,'gif':str(p),'sha256':sha,'frames':entry['frames'],'model':entry['model'],'source_clip_id':entry['source_clip_id'],'root_id':entry['root_id'],'source_manifest':entry['source_manifest'],'online_proof':str(proof_path),'contact_sheet':str(ART/'审查接触表/20261119/DW_首批15根_首中帧_20261119.png'),'limits':'原模型/贴图/原run本体动作；未声称原Unity Shader或完整客户端场景一致。'})
records=json.loads((ART/'八款游戏皮肤索引.json').read_text(encoding='utf-8'))['records']
r=next(r for r in records if r['key']=='puzzles_and_survival-skin-march-1')
abc_path=CACHE/'dw_batch1_abc_verification_20261119/online-verification.json'
abc=json.loads(abc_path.read_text(encoding='utf-8'));assert abc['result']=='PASS' and abc['online']
p=Path(r['preview_image']['path']);sha=hashlib.sha256(p.read_bytes()).hexdigest()
with Image.open(p) as im:
    assert im.n_frames==8;durations=[]
    for n in range(im.n_frames):im.seek(n);durations.append(im.info['duration'])
assert durations==[100]*8
rows.append({'case':'B3','key':r['key'],'game':'P&S','name':'初始行军：默认双步兵编队','gif':str(p),'sha256':sha,'frames':8,'duration_seconds':0.8,'binding':r['preview_image']['binding'],'source_manifest':r['native_sequence_proof'],'online_proof':str(abc_path),'contact_sheet':str(p.parent/'contact_8frames.png'),'limits':'仅原默认双步兵一种编队；不同方向/裁切/帧不冒充新增三款。'})
out=ART/'分类样例_B2_B3_C1_交接_20261119.json'
data={'updated_at':datetime.now().astimezone().isoformat(),'scope':'复用已交付资源的案例页候选；本轮无新增GIF，无案例页/网页改动。','examples':rows,'coverage':{'B2':{'requested':3,'ready':3},'B3':{'requested':3,'ready':1,'missing':2},'C1':{'requested':3,'ready':0,'missing':3}},'gaps':['B3缺另外2款独立原world sprite实体与播放链。','C1缺默认行军单位移动中挂原特效的3款合格GIF；独立图标/贴图与主城光环不充数。','D盘低于5GiB，停止新渲染/大图/取源下载；896重复缓存未获删除授权。'],'withdrawn_background_findings':['Last War 冰雪庆典','Dark War 心语舞者'],'background_rule':'透明图先合成纯色背景再审原尺寸边缘；上述两款为已撤回误判，保留原图。','acceptance':'玩家视角完整周期可辨认完整主体与原表现；占比/首帧/居中仅参考。','website':'https://demo.tap4fun.com/gamelab-skin-library_c201/','next':'leader可按key在已上线图库搜索审样，按需补进自己维护的案例页；B3/C1待空间恢复及取源后补齐。'}
out.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
md=['# B2 / B3 / C1：案例页样例交接','',data['scope'],'','| 分类 | 现有可交/要求 | 外观 |','|---|---:|---|','| B2 原行军移动 | 3/3 | 抵抗军战车、雷霆咆哮、蜂巢Ⅱ |','| B3 2D大地图原序列 | 1/3 | P&S初始双步兵，8帧/0.8秒 |','| C1 默认单位移动挂特效 | 0/3 | 未取到合格样例 |','',f'[逐款GIF路径、源clip/原表绑定、SHA、线上证明和现有接触表]({out.name})。本轮样例复用已上线资源，不计新增GIF。','', '背景以透明合成纯色后审原尺寸边缘；冰雪庆典、心语舞者两项误判已撤回，保留原图。首帧空/偏侧不直接判不合格，完整周期的主体和原表现为准。','', '缺口：'+ '；'.join(data['gaps']),'', data['next']]
out.with_suffix('.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(json.dumps({'output':str(out),'ready':data['coverage'],'validated_existing_gifs':len(rows),'new_gifs':0},ensure_ascii=False))
