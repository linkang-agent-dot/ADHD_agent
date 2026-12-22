"""101703 海盗船长·赛米拉 俱乐部 9 基础动作 + 遮罩 —— 照抄 俱乐部互动_两款补齐_20261119 的链路（单皮肤版）。

子命令：
  anchor                     立绘 -> 1080x1440 灰底首帧锚点（不重绘）
  raw <action...> [--rev v1] 生成 x3-media task（seadance25 首尾帧都锁锚点），写 batch_plan.json
  approve <task_id> [reject] 记录源片审核（matte 只处理 approved_for_processing）
  proc matte|sbs             给通过的源片 / 去背片建后处理 task
  status                     打印各任务状态
派发：每个 task 交给 media-worker agent（TASK_ID + SKILL_ROOT=C:\\Users\\linkang\\.agents\\skills\\x3-media）。
"""
import json, sys, datetime, secrets
from pathlib import Path
from PIL import Image

R = Path(__file__).parent
S = Path(r'C:\Users\linkang\.agents\skills\x3-media')
SID, HERO = '101703', '1017'
PLAN = R / 'batch_plan.json'
REVIEW = R / 'source_review_map.json'
DESC = ('粉色长卷发侧披、深蓝海军三角帽配米色羽毛和金边、海军深蓝金扣长外套配金色流苏肩章、'
        '白色褶边领巾与胸前金色怀表、米金色斜挎绶带、米金色多层荷叶边长裙右腿高开衩、白色长手套、深蓝金饰高跟鞋，'
        '右手举起一只香槟杯，左手向外伸出掌心朝上')
PROPS = '右手香槟杯举在原位、左手伸出的掌心姿势'
ACTIONS = {
    'idle': None,  # 用 idle v3 配方（脸部完全静止，只动发梢衣摆）
    # greet v1（点头微笑）被 leader 11-27 抽检退回：幅度太小三帧看不出区别；v2 要明显挥手+欠身
    'greet': '0~0.6秒原姿势静停；0.6~1.6秒看向观众露出灿烂笑容，右手把香槟杯明显向前上方举起致意约15厘米，同时上身优雅欠身约10度、头微微点下；1.6~3.0秒伸出的左手抬到肩高向观众明显挥手两次，手腕左右摆动幅度清晰可见；3.0~4.3秒缓慢收回左手和香槟杯、上身回正；4.3~5秒回到首帧站姿静停。动作幅度要清楚可见，但双脚不动。',
    'reject': '0~0.8秒静停；0.8~2.6秒轻微蹙眉，头在原地缓慢左右轻摇一次表示拒绝，幅度不超过5度；2.6~4秒回正恢复原表情；4~5秒完全回到首帧。',
    'touch_head_low': '0~0.8秒静停；0.8~2.5秒头轻轻往旁边偏开一点点，眉毛轻蹙，表现礼貌但不熟悉的轻微抗拒，帽子随头一起动不脱落；2.5~4秒回正；4~5秒回首帧。',
    'touch_head_high': '0~0.8秒静停；0.8~2.5秒头轻轻向侧面倾斜约3度，目光看观众，露出温柔微笑，帽子随头一起动不脱落；2.5~4秒回正；4~5秒回首帧。',
    'touch_hand_low': f'0~0.8秒静停；0.8~2.5秒看向观众，伸出的左手指尖很轻地收拢一下、眉毛轻挑，表现略有惊讶，{PROPS}不变形；2.5~4秒恢复；4~5秒回首帧。',
    'touch_hand_high': f'0~0.8秒静停；0.8~2.5秒伸出的左手手腕轻轻转动约3度回应观众，微笑并小幅点头，香槟杯完整不晃洒；2.5~4秒回位；4~5秒回首帧。',
    'touch_body_low': '0~0.8秒静停；0.8~2.5秒双肩轻微收紧一次，轻微蹙眉，看向观众表现惊讶但保持全身站姿稳定；2.5~4秒放松恢复；4~5秒回首帧。',
    'touch_body_high': '0~0.8秒静停；0.8~2.5秒肩膀轻轻抬起再放松，头轻倾约2度，露出羞涩友好的微笑，目光始终看向观众；2.5~4秒恢复；4~5秒回首帧。',
}
IDLE_PROMPT = (f'5秒固定机位的单人插画动态肖像。画面中的成年海盗船长与首帧完全一致：{DESC}。'
               '把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。'
               '脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。仅最末端的几缕头发、帽上羽毛和裙摆荷叶边缓慢轻摆一次后回稳，'
               '身体、肩膀、双臂、双手、香槟杯、双脚和服装其余部分原地静止。镜头固定，人物全身比例、站位和脚底位置固定。'
               '保留首帧插画画风、面容、服装、材质、全部道具和光照。均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。开头和结尾保持完全同一姿势。'
               'Only hair tips, hat feather and skirt ruffles move; the face, open eyes, closed lips, body, hands and champagne glass stay perfectly still '
               'like the original illustration. No blink, no eyelid movement, no speech, no camera motion.')


def now_id():
    return datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)


def load(p, default):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default


def save(p, obj):
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding='utf-8')


def new_task(tid, user_prompt, goal, params):
    t = {'schema_version': 1, 'task_id': tid, 'status': 'pending', 'type': 'general', 'user_prompt': user_prompt, 'goal': goal,
         'params': params, 'started_at': None, 'finished_at': None,
         'result': {'saved_to': [], 'candidates': [], 'history_lines_appended': 0, 'backend': None},
         'error': None, 'retry_count': 0, 'created_by': 'main-agent'}
    save(S / 'state/tasks' / f'{tid}.json', t)


def anchor():
    F = R / 'references'
    im = Image.open(F / f'{SID}_fullbody.png').convert('RGBA')
    bbox = im.getbbox(); cut = im.crop(bbox)
    scale = min(960 / cut.width, 1260 / cut.height)
    cut = cut.resize((round(cut.width * scale), round(cut.height * scale)), Image.Resampling.LANCZOS)
    xy = ((1080 - cut.width) // 2, 110)
    rgba = Image.new('RGBA', (1080, 1440), (0, 0, 0, 0)); rgba.alpha_composite(cut, xy)
    rgba.save(F / f'{SID}_idle_anchor_rgba.png')
    bg = Image.new('RGBA', rgba.size, '#555555'); bg.alpha_composite(rgba); bg.convert('RGB').save(F / f'{SID}_idle_anchor.png')
    save(R / 'anchor_manifest.json', [{'id': SID, 'source_bbox': bbox, 'transform': {'scale': scale, 'xy': xy}, 'no_redraw': True}])
    print('anchor', bbox, scale, xy)


def raw(actions, rev):
    plan = load(PLAN, {'jobs': [], 'generation_tasks': [], 'processing_tasks': []})
    ref = str(R / 'references' / f'{SID}_idle_anchor.png')
    out_recs = []
    for act in actions:
        tid = now_id(); out = R / 'batch' / SID / act / rev; out.mkdir(parents=True, exist_ok=True)
        if act == 'idle':
            prompt = IDLE_PROMPT; motion = '只动发梢、帽羽和裙摆，眼嘴表情完全固定'
        else:
            prompt = (f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC}。{ACTIONS[act]} '
                      '全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。'
                      '全身、帽子、羽毛、双手、香槟杯和鞋始终完整在画内。只做上面描述的一次小动作，不增加任何人、手、道具，不变装不变色，'
                      '不更改脸、发型、帽子、服装、金属纹样或道具形状。保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
                      '首尾同一姿势，起始和结束各停留约0.6秒。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop.')
            motion = ACTIONS[act]
        params = {'model': 'seadance25', 'prompt': prompt, 'tool': 'generate_video',
                  'tool_params': {'model': 'seadance25', 'prompt': prompt, 'reference_images': [ref, ref], 'ref_types': '首帧图像,尾帧图像',
                                  'aspect_ratio': '3:4', 'duration': 5, 'resolution': '720p', 'skip_prompt_enhance': True},
                  'reference_images': [ref, ref], 'output_dir': str(out), 'output_filename': f'{SID}_{act}_raw.mp4', 'postprocess': 'none',
                  'operation': 'one_atomic_generate_video',
                  'notes': ('一个原子generate_video任务。只拥有本task和output_dir，你不是独占工作区，不动其他文件。用全局call_grfal.py按task参数提交，'
                            '服务端ID立即回填；轮询同ID不得重复生成。下载原始结果+台账+task回填，验首中尾3帧（必须是海军蓝外套+三角帽的海盗船长，不是婚纱或原皮），'
                            '记录有无长闭眼/道具变形/脚底位移，不把success当视觉定稿；不抠像/不导SBS/不碰客户端。'),
                  'shot_route': {'route': 'SS', 'shot_id': f'{SID}_{act}', 'fixed_invariants': ['自己的正式造型', '人物大小和脚底固定', '手持物不变', '固定镜头', '起止同姿势'],
                                 'subject_motion': motion, 'camera_motion': 'zero', 'main_drift_risk': '服饰/帽子/香槟杯变形、脚底位移、长闭眼',
                                 'reference_files': [ref], 'acceptance_frames': ['0s', '2.5s', '4.9s']}}
        new_task(tid, f'101703海盗船长俱乐部基础动作{act}', f'生成{SID}自己的{act}动作；同造型、固定取景和脚底、轻微反应后归位', params)
        rec = {'skin': SID, 'action': act, 'revision': rev, 'task_id': tid, 'output_dir': str(out)}
        plan['generation_tasks'].append(rec); out_recs.append(rec)
    save(PLAN, plan); print(json.dumps(out_recs, ensure_ascii=False))


def approve(tid, verdict):
    rv = load(REVIEW, {}); rv[tid] = {'verdict': verdict, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    save(REVIEW, rv); print(tid, verdict)


def proc(stage):
    plan = load(PLAN, None); rv = load(REVIEW, {}); new = []
    parents = plan['generation_tasks'] if stage == 'matte' else [x for x in plan['processing_tasks'] if x['stage'] == 'matte']
    for parent in parents:
        if stage == 'matte' and rv.get(parent['task_id'], {}).get('verdict') != 'approved_for_processing':
            continue
        act = parent['action']
        if any(x['action'] == act and x['stage'] == stage and x['revision'] == parent['revision'] for x in plan['processing_tasks']):
            continue
        t = load(S / 'state/tasks' / (parent['task_id'] + '.json'), None)
        if t['status'] != 'success':
            continue
        res = t['result']; c = res.get('candidates') or []
        url = next((x['url'] for x in c if x.get('url') and str(x.get('local_path', '')).lower().endswith(('.mp4', '.webm', '.mov'))), None) or res.get('source_url') or res.get('url')
        assert url, parent
        tid = now_id(); out = Path(parent['output_dir'])
        tool = 'video_remove_background' if stage == 'matte' else 'export_sbs_video'
        pars = {'video_path': url} if stage == 'matte' else {'input_videos': [url], 'quality': 18}
        name = f'{SID}_{act}_alpha.webm' if stage == 'matte' else f'{SID}_{act}_native_sbs.mp4'
        params = {'model': 'processing-only', 'prompt': f'{SID} {act} {tool} only', 'tool': tool, 'grfal_tool': tool, 'operation': tool,
                  'tool_params': pars, 'source_video_url': url, 'source_video_local_path': res['saved_to'][0], 'output_dir': str(out),
                  'output_filename': name, 'postprocess': 'none',
                  'notes': ('一个原子后处理任务。用全局call_grfal.py；按live schema核参数（export_sbs_video=input_videos数组+quality）。只处理一次本tool，'
                            '不新生视频、不做另一后处理、不写客户端。立即回填server_task_id，轮询同ID，保留候选和URL。首中尾验帧、全解码即可。'
                            '你不是独占工作区，仅拥有本task json和output_dir。'),
                  'validation_requirements': (['人物服饰、帽子羽毛、香槟杯完整，灰底去干净，首中尾Alpha确有0/255', '仅去背景并保存真实alpha视频，不导出SBS']
                                              if stage == 'matte' else ['左右并排左RGB右alpha，原生输出保留，不做反预乘或人物裁切', '仅导SBS不改仓'])}
        new_task(tid, f'{SID}基础动作{act}后处理', f'{tool}处理{SID}的{act}源片', params)
        rec = {'skin': SID, 'action': act, 'revision': parent['revision'], 'stage': stage, 'task_id': tid, 'parent_task_id': parent['task_id'], 'output_dir': str(out)}
        plan['processing_tasks'].append(rec); new.append(rec)
    save(PLAN, plan); print(json.dumps(new, ensure_ascii=False))


def status():
    plan = load(PLAN, {'generation_tasks': [], 'processing_tasks': []}); rv = load(REVIEW, {})
    for x in plan['generation_tasks'] + plan['processing_tasks']:
        t = load(S / 'state/tasks' / (x['task_id'] + '.json'), {})
        print(x.get('stage', 'raw'), x['action'], x['revision'], x['task_id'], t.get('status'), rv.get(x['task_id'], {}).get('verdict', ''),
              (t.get('result') or {}).get('saved_to', [''])[:1], (t.get('error') or '') and str(t['error'])[:120])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'anchor': anchor()
    elif a[0] == 'raw':
        rev = 'v1'
        if '--rev' in a: i = a.index('--rev'); rev = a[i + 1]; a = a[:i] + a[i + 2:]
        raw(a[1:], rev)
    elif a[0] == 'approve': approve(a[1], 'rejected' if len(a) > 2 and a[2] == 'reject' else 'approved_for_processing')
    elif a[0] == 'proc': proc(a[1])
    elif a[0] == 'status': status()
