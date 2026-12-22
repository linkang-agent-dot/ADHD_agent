"""媒体完全内嵌的皮肤与QTE可玩审稿；只用完整原图，不裁切重绘。"""
from pathlib import Path
import json,base64,mimetypes,datetime
O=Path(__file__).resolve().parents[1]
S=O/'素材'
def uri(p):return 'data:'+str(mimetypes.guess_type(p.name)[0] or 'application/octet-stream')+';base64,'+base64.b64encode(p.read_bytes()).decode('ascii')
scene=S/'夕潮同钓_QTE互动_首帧候选1.png'
hero=S/'阿米娜钓鱼大师_透明立绘候选.png'
if not hero.exists():hero=S/'阿米娜钓鱼大师_英雄皮肤_制作候选.png'
idle=S/'夕潮同钓_idle_候选.mp4'
success=S/'夕潮同钓_success_稳镜候选.mp4'
media={'idle':idle.exists(),'success':success.exists(),'hero_status':'alpha_candidate_minor_green_fringe' if '透明' in hero.name else 'review_candidate_alpha_pending','scene_status':'review_candidate','success_status':'review_candidate' if success.exists() else 'pending_safe_reaction'}
text=(O/'工具/demo.template.html').read_text('utf-8')
replace={'__SCENE_IMAGE__':uri(scene),'__HERO_IMAGE__':uri(hero),'__IDLE_VIDEO__':uri(idle) if idle.exists() else '', '__SUCCESS_VIDEO__':uri(success) if success.exists() else '',
 '__MEDIA_JSON__':json.dumps(media,ensure_ascii=False),'__QTE_SCRIPT__':(O/'工具/qte.js').read_text('utf-8'),
 '__MEDIA_STATUS__':'待机视频已到稿。'+('成功反馈视频为制作候选。' if success.exists() else '成功稳镜反馈视频制作中，当前用静态图承接。'),
 '__BUILD_NOTE__':'浏览器可玩审稿 · 皮肤、演出与QTE节奏待周末确认 · 非游戏实机/未写配置'}
for k,v in replace.items():text=text.replace(k,v)
text=text.replace(' src=""','')
assert '__QTE_' not in text and '__HERO_' not in text
out=O/'周末审稿_皮肤与QTE_单文件.html';out.write_text(text,encoding='utf-8')
(O/'构建信息.json').write_text(json.dumps({'built_at':datetime.datetime.now().isoformat(),'media':media,'source_files':[str(scene),str(hero),str(idle),str(success)],'html_bytes':out.stat().st_size},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'path':str(out),'bytes':out.stat().st_size,'media':media},ensure_ascii=False))
