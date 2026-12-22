from pathlib import Path
import json,datetime,secrets
root=Path('C:/Users/linkang/.agents/skills/x3-media');base=json.loads((root/'state/tasks/20261113-182857-8f01.json').read_text(encoding='utf-8'))
tid=datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
d={k:base[k] for k in ['schema_version','type','user_prompt','params','goal']};d.update(task_id=tid,status='pending',started_at=None,finished_at=None,result={'saved_to':[],'candidates':[],'history_lines_appended':0,'backend':None},error=None,retry_count=0,created_by='main-agent')
d['params']['prompt']=d['params']['prompt'].replace('warm amber-gold enamel with bright gold rim','clearly saturated ORANGE enamel center and orange-copper metal rim, dominant orange hue not yellow gold or brown').replace('richer symmetric gold filigree and tiny inset amber accents at the ends','highest-tier fine symmetrical orange-copper filigree with small amber-orange gem accents at both ends')+' The ORANGE center is essential to distinguish quality4 from purple quality3; golden rim is only a narrow highlight, not the dominant color. No broad external glow.'
d['params']['quality']='legendary_orange';d['params']['output_filename']='FishingAtlas_frame_quality_legendary_orange.png';d['params']['postprocess']='全量原图台账+真透明验证。明确允许使用skill现有本地后处理：按可见主体Alpha>16 bbox外扩8px去外围极淡留白，保留框内RGBA，完整等比fit/pad768x160，不裁主体/重绘/调色。目视橙色主体与细金边，两端完整、中心无字。实际映射quality4。无需因透明空白再次询问。不改Unity仓库。'
d['goal']='生成明确橙色的传说quality4窄横向信息框，与蓝/紫同系列；无烤字、外部透明、不再用纯金色冒充橙色。'
(root/'state/tasks'/(tid+'.json')).write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
case=Path(__file__).parent;p=case/'quality-label-final-mapping.json';m=json.loads(p.read_text(encoding='utf-8'));m['4_orange']=tid;p.write_text(json.dumps(m,indent=2),encoding='utf-8');print(tid)
