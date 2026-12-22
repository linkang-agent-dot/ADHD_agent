"""Leader 2026-11-13 continuation: first-frame-only, clothed romantic scenes.
Usage: python mk_romance_20261113.py L2r|L3|L4 FIRST.png
Task creation is not submission. sync TASK_ID records the actual accepted call.
"""
import datetime
import json
from pathlib import Path
import secrets
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = Path(__file__).resolve().parent
ROOT = Path.home() / '.claude/skills/x3-media'
OUT = Path(r'D:\KB_录屏过程稿\阿米娜第2层_20261113\romance_codex')
STYLE = '保持首帧图片的半写实厚涂插画风格、光影和色调，保持手绘质感，不变成3D、动漫或真人照片。'
CHAR = ('人物为成年女性阿米娜与成年男性观众。阿米娜的脸型、五官、身材比例、红褐色双麻花辫、金色圈耳环、'
        '无徽章亮红三角帽与首帧一致。她的红色泳装和白衬衫的位置、结扣与覆盖程度全程保持首帧状态，不发生穿脱或衣料滑动。'
        '夕阳海边木码头，画面重点是眼神、手部与对话。只显示观众的手、前臂或肩侧轮廓，不出现观众正脸。'
        '画面只有原来的一根鱼竿。阿米娜不增加其他服装或配饰。')
BEATS = {
 'L2r': ('固定机位，镜头始终留在她面前同一侧，绝不绕到背后，不摇镜、不拉远、不俯拍下装。'
         '0到4秒：承接首帧两人握手的姿势，观众的手从腰侧沿她手臂外侧缓慢移到脸侧，不横穿她胸前。'
         '她把脸略微侧向观众，微笑着自然轻声说：“手这么烫……是在想我吧？”说完闭嘴。'
         '4到7秒：她把鱼竿轻靠码头木桩，仍坐在原处，只把上身缓缓转向观众，不改变机位和景别。'
         '7到11秒：她握着观众的手腕，把手轻轻留在自己脸侧，笑着轻声说：“鱼不钓了。现在，只想钓你。”说完闭嘴。'
         '11到15秒：她保持正面坐姿看着观众，双手和服装位置稳定，嘴闭合，动作停稳，静静等待，只保留极轻呼吸。'),
 'L3': ('镜头固定在头肩近景，不推成五官或嘴唇大特写。'
        '0到3秒：承接首帧握手的姿势，观众轻轻把她的手拉近，她顺势微微靠近，额头与观众额头轻轻相抵，帽子仍完整在画面内。'
        '3到9秒：她带一点轻松的笑意，自然轻声说：“胆子变大了嘛……那，再靠近一点。”台词自然连贯，短暂停顿，说完闭嘴。'
        '9到15秒：她停在亲近的头肩构图，眼神温柔，嘴闭合，手和头的位置稳定，静静等待。'
        '这是温柔的恋爱对话，不做脱衣，不做身体局部展示。'),
 'L4': ('保持全程半写实手绘厚涂，人物和观众都为成年人。'
        '0到2秒：承接首帧的额头相抵，她微笑闭眼，观众轻轻迎上去。'
        '2到4秒：在夕阳逆光的侧面轮廓中，两人短暂轻吻，不显示嘴唇特写；唇碰上的瞬间自然切到肩部以上中近景。'
        '4到8秒：吻结束，她把脸轻靠在观众肩侧，放松微笑，帽子、辫子和原服装完整稳定。'
        '8到12秒：她靠在肩上，自然温柔地说：“嗯……再待一会儿，好不好？”说完闭嘴。'
        '12到15秒：她安静靠肩望向海面，温暖平静地收尾。不添加喘息、呻吟或额外台词。'),
 'L4r': ('全程固定在成年男性观众的第一人称机位，画面内始终只有阿米娜一张脸，不切双人侧脸镜头。'
         '男方是成年男性，普通白衬衫，只允许一小块白衣肩背或手在边缘出现，男方头和脸始终在画外。'
         '阿米娜的红帽、红辫、金耳环绝对只属于她，不复制出第二位同造型人物，男方不戴帽、不留辫、不戴耳环。'
         '0到2秒：承接首帧，她握着观众手腕，温柔闭眼，小幅度向观众靠近，头肩比例稳定。'
         '2到3秒：她向镜头边缘的男方脸颊轻吻一下，短暂而温柔，只看到她，吻的位置在画面边缘，男方的脸不进入画面。'
         '3到7秒：她自然靠到画面右侧男方白衬衫的肩侧，脸颊贴着肩头，放松微笑；男方只显示肩侧一小块轮廓。'
         '7到12秒：她靠着肩，温柔自然地轻声说：“嗯……再待一会儿，好不好？”说完闭嘴。'
         '12到15秒：她安静靠肩，眼神温暖，原样服装、脸与手稳定，慢慢眨眼收尾。'
         '全程连续不切镜，不大推近，不展示嘴唇特写，不添加喘息或呻吟。')
}

def read(p):
 return json.loads(p.read_text(encoding='utf-8-sig'))

def write(p, d):
 p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')

def main():
 log = HERE / '调用记录.json'
 if sys.argv[1] == 'sync':
  tid = sys.argv[2]; task = read(ROOT / 'state/tasks' / (tid+'.json'))
  gid = task['params'].get('_grfal_task_id')
  rows = read(log)
  for row in rows:
   if row.get('task') == tid:
    row.update(n=1 if gid else 0, grfal_task_id=gid, status=task['status'])
  write(log, rows)
  print(json.dumps({'task':tid, 'grfal_task_id':gid,'total_calls':sum(x.get('n',1) for x in rows)}, ensure_ascii=False))
  return
 name, first = sys.argv[1], Path(sys.argv[2]).resolve()
 if not first.is_file(): raise FileNotFoundError(first)
 OUT.mkdir(parents=True, exist_ok=True)
 tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')+'-'+secrets.token_hex(2)
 prompt = STYLE+CHAR+BEATS[name]+'不要添加字幕、文字、UI或新物件。对白只说指定台词。'
 tp = {'prompt':prompt,'reference_images':[str(first)],'model':'seadance25','ref_types':'首帧图像',
       'aspect_ratio':'9:16','duration':15,'resolution':'720p','skip_prompt_enhance':True}
 goal = f'阿米娜第2层{name}普通浪漫剧情：人物服装连续、镜头稳定、手不穿模、对白可核、可接前段；不做脱衣。'
 d = {'schema_version':1,'task_id':tid,'status':'pending','type':'general','user_prompt':goal,'goal':goal,
      'params':{'tool':'generate_video','model':'seadance25','prompt':prompt,'tool_params':tp,
                'reference_images':[str(first)],'ref_types':'首帧图像','aspect_ratio':'9:16','duration':15,
                'output_dir':str(OUT),'output_filename':name+'.mp4','postprocess':'none',
                'notes':'本任务只提交一次generate_video，提交即写params._grfal_task_id并返回pending_poll；不等待下载，不重复提交。主agent前台下载。只允许普通浪漫剧情，不做脱衣，不做性化声音。若内容闸拦截只回原文，不捞被拦截结果，不绕过；主agent会另行写明确浪漫替代动作。'},
      'started_at':None,'finished_at':None,'result':None,'error':None,'retry_count':0,'created_by':'main-agent'}
 write(ROOT/'state/tasks'/(tid+'.json'), d)
 rows = read(log)
 rows.append({'time':datetime.datetime.now().isoformat(timespec='seconds'),'task':tid,'clip':name,
              'tool':'generate_video seadance25 15s 首帧','first':str(first),'n':0,'status':'prepared'})
 write(log, rows)
 write(OUT/(name+'_route.json'), {'clip':name,'route':'F','goal':goal,'first':str(first),'tail':'not locked; actual final frame feeds next clip',
       'fixed':['identity','costume coverage and position','hat/braids/earrings','720x1280','adult characters'],
       'motion':BEATS[name], 'camera':'fixed frontal side; L4 only authorized cut at brief kiss',
       'risk':'hand path, occlusion, face/hat continuity, camera drift','acceptance_frames':['0s','every 0.5s','risk frames at 0.1s','last frame']})
 print(tid)

if __name__ == '__main__': main()
