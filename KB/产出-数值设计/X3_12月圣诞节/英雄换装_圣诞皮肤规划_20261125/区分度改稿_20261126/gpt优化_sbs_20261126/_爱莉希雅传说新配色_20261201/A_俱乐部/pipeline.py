"""爱莉希雅传说皮 104006 新配色「冰蓝银」（临时代号 ELB）× 9 支俱乐部基础动作。脚本抄自 ../../_爱莉希雅传说新配色_20261201/A_俱乐部/pipeline.py，
动作文本=_补齐与进包_20261130 里 104006 原皮那一套（free=放在胸前的右手；两支 touch_head 只写本人反应），让换装动作与原皮现役 9 支一致。
（ACTIONS + ACTIONS_V3 两支 touch_head 只写本人反应 + greet），让换装动作与原皮现役 9 支一致。
锚点 = references/ELB_idle_anchor.png（定稿主画 候选1_冰蓝银 抠出后对齐原皮 idle 首帧外框，prep_refs.py）。
本案从 v1 起就带：不出现外人手 / 画面四周不许伸进手 / 伸手脚锁 / 画风锁（不漂写实）。task json 写 .claude 那份 x3-media（与 SKILL_ROOT 一致）。
子命令：raw ELB <act...> [--rev v1] / rawall / approve / proc matte|sbs / status / prompt ELB <act>。路径一律正斜杠。"""
import json, sys, datetime, secrets
from pathlib import Path

R = Path(__file__).parent
S = Path('C:/Users/linkang/.claude/skills/x3-media')
PLAN = R / 'batch_plan.json'
REVIEW = R / 'source_review_map.json'
HERO = {'ELB': '1040'}
ORIG = {'ELB': 'RoleF1040_104006'}
ACTS = ['idle', 'greet', 'reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high']

DESC = {'ELB': '成年冬日公主，银白色长直发、头顶镶蓝宝石的小巧银冠与细辫；白色毛绒披肩与冰蓝色泡泡袖；深宝蓝丝绒胸衣绣银色雪花；白色长手套；'
               '冰蓝色缎面大摆舞会长裙，正中深宝蓝丝绒前片绣银色雪花、裙摆银色雪花纹；冰蓝银色细高跟鞋；右手轻放在胸前毛绒领口处，左手在身侧提起一点裙摆'}
FREE = '放在胸前的右手'
KEEP = {'ELB': '左手提着的裙摆可以随动作轻摆，但最后回到首帧位置；裙摆下沿始终停在小腿中部以上，两只高跟鞋和脚踝全程露在裙摆下方清楚可见，裙摆不能垂下或甩下来盖住鞋'}
INTACT = {'ELB': '全身、银冠、长发、毛绒披肩、长手套、大摆长裙和高跟鞋'}
_A = {
    'greet': '0~0.6秒原姿势静停；0.6~1.6秒看向观众露出灿烂笑容，上身优雅欠身约10度、头微微点下；1.6~3.0秒{free}抬到肩高向观众明显挥手两次，'
             '手腕左右摆动幅度清晰可见；3.0~4.3秒缓慢收回手、上身回正；4.3~5秒回到首帧站姿静停。',
    'reject': '0~0.6秒原姿势静停；0.6~1.8秒带着礼貌的歉意微笑，把{free}抬到胸前、掌心朝外轻轻左右摆动两次表示“不用了”，同时头明显向一侧摇动约10度；'
              '1.8~3.2秒上身微微后仰约5度、眉头轻蹙、保持礼貌微笑看着观众；3.2~4.4秒手缓慢放回原位，头和上身回正；4.4~5秒回到首帧姿势静停。',
    'touch_head_low': '0~0.6秒原姿势静停；0.6~2.4秒角色本人头部明显向侧后方偏开约10度、双肩一缩，眉毛轻蹙露出略带戒备的礼貌表情，{free}抬到肩旁做出轻挡的手势；2.4~4秒手放下、头回正、表情恢复；4~5秒回到首帧姿势静停。画面里只有角色一个人。',
    'touch_head_high': '0~0.6秒原姿势静停；0.6~2.6秒角色本人头部主动向一侧歪约12度、迎向观众，眼睛保持睁开、笑意明显，露出甜美开心的笑容，双肩轻轻放松地耸动一下；2.6~4.2秒头缓慢回正；4.2~5秒回到首帧姿势静停。画面里只有角色一个人。',
    'touch_hand_low': '0~0.6秒原姿势静停；0.6~2.4秒{free}明显向后缩回约15厘米、手指收拢，身体微微侧转约8度，看向观众露出惊讶又矜持的表情；'
                      '2.4~4秒手慢慢回到原位、身体回正；4~5秒回到首帧姿势静停。',
    'touch_hand_high': '0~0.6秒原姿势静停；0.6~2.6秒{free}向观众方向明显伸出约20厘米、掌心朝上像要牵手，同时温柔微笑并点头一次；'
                       '2.6~4.2秒手缓慢收回原位；4.2~5秒回到首帧姿势静停。',
    'touch_body_low': '0~0.6秒原姿势静停；0.6~2.4秒角色本人上身明显向后侧闪躲约10度、双肩收紧，{free}护到胸前，轻蹙眉露出害羞的拒绝表情；'
                      '2.4~4秒放松、手放回原位、上身回正；4~5秒回到首帧姿势静停。',
    'touch_body_high': '0~0.6秒原姿势静停；0.6~2.6秒双肩愉快地耸起再放下，上身向观众方向轻轻前倾约8度、头微倾，露出害羞又开心的笑容，{free}轻掩在胸前；'
                       '2.6~4.2秒手放回原位、上身回正；4.2~5秒回到首帧姿势静停。',
}
ACT = {'ELB': {k: v.format(free=FREE) for k, v in _A.items()}}
ACT_V2 = {}
# 从 v1 起就带（前两轮的坑）：四周不许伸进手；全身高度/脚底不升不降
EXTRA_ALL = '画面四周和上下边缘全程不能伸进任何手、手指或其他物体，画面里只有角色一个人。全身高度和脚底位置全程不升不降，不踮脚、不跳、不下蹲、不挪脚。'
HAND_FIX_TXT = '伸手时只有手臂和肩膀动，身体不前倾，两只脚的鞋底始终贴在原来的位置，绝对不向前迈步、不抬脚、不踮脚。'
# 画风锁：seedance 贴近镜头/大动作容易漂写实
STYLE = ('画风锁定：全程保持首帧的二次元厚涂游戏插画画风、线条和上色方式，脸、皮肤、头发和金属都不能变成写实照片、真人或3D渲染质感。'
         'STYLE LOCK: keep exactly the 2D anime semi-painted game illustration style of the first frame in every frame; NOT photorealistic, NOT a real person, NOT 3D render. '
         '服装配色全程不变：冰蓝色缎面长裙 + 深宝蓝丝绒胸衣和裙中片 + 银色雪花刺绣与银色金属 + 蓝宝石 + 白毛披肩和白手套；全身没有任何金色，不能变回象牙白、酒红或金色。')
_OPEN = '双眼全程睁开看着观众，瞳孔每一帧都清楚可见；微笑时也不眯眼、不闭眼、不笑成月牙眼，只允许极短的一次自然眨眼。'
_NOFX = '银冠、宝石和首饰上全程不能出现星形闪光、光芒、镜头光斑或任何发光特效。No sparkles, star glints or lens flares anywhere.'
EXTRA_REV = {('greet', 'v2'): _OPEN + _NOFX,  # v1 银冠上凭空冒出星形闪光 + 欠身和收手时闭眼笑
             ('touch_head_high', 'v2'): _OPEN,  # v1 歪头时闭眼笑约 2.5 秒
             ('touch_body_high', 'v2'): _OPEN}  # v1 前倾时闭眼笑约 2 秒



def idle_prompt(code, rev='v1'):
    return (f'5秒固定机位的单人插画动态肖像。画面中的成年角色与首帧完全一致：{DESC[code]}。'
            '把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。'
            '脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。仅最末端的几缕头发、发梢和裙摆边缘缓慢轻摆一次后回稳，'
            f'身体、肩膀、双臂、双手、双脚和服装其余部分原地静止；{KEEP[code]}。镜头固定，人物全身比例、站位和脚底位置固定。'
            f'{INTACT[code]}始终完整在画内。{STYLE}{EXTRA_REV.get(("idle", rev), "")}'
            '保留首帧插画画风、面容、服装、材质、全部道具和光照。均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。开头和结尾保持完全同一姿势。'
            'Only hair tips and skirt edges move; the face, open eyes, closed lips, body, hands and props stay perfectly still like the original illustration. '
            'No blink, no eyelid movement, no speech, no camera motion.')


def prompt_of(code, act, rev='v1'):
    if act == 'idle': return idle_prompt(code, rev)
    return (f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC[code]}。'
            f'{ACT[code][act]}{KEEP[code]}。动作幅度要清楚可见，但双脚完全不动。'
            '触碰来自画面外的玩家，画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。'
            f'{EXTRA_ALL}{HAND_FIX_TXT if act == "touch_hand_high" else ""}{EXTRA_REV.get((act, rev), "")}'
            '全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。'
            f'{INTACT[code]}始终完整在画内。只做上面描述的一次动作，不增加任何人、手、道具，不变装不变色，'
            f'不更改脸、发型、银冠、服装配色、金属纹样或道具形状。{STYLE}保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
            '首尾同一姿势，与首帧完全一致，起始和结束各停留约0.6秒，便于无缝循环。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop.')


def now_id(): return datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
def load(p, d): return json.loads(p.read_text(encoding='utf-8')) if p.exists() else d
def save(p, o): p.write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding='utf-8')


def new_task(tid, up, goal, params):
    save(S / 'state/tasks' / f'{tid}.json', {'schema_version': 1, 'task_id': tid, 'status': 'pending', 'type': 'general', 'user_prompt': up, 'goal': goal,
         'params': params, 'started_at': None, 'finished_at': None, 'result': {'saved_to': [], 'candidates': [], 'history_lines_appended': 0, 'backend': None},
         'error': None, 'retry_count': 0, 'created_by': 'main-agent'})


def raw(code, actions, rev):
    plan = load(PLAN, {'generation_tasks': [], 'processing_tasks': []}); ref = (R / 'references' / f'{code}_idle_anchor.png').as_posix(); assert Path(ref).exists(), ref
    out_recs = []
    for act in actions:
        tid = now_id(); out = R / 'batch' / code / act / rev; out.mkdir(parents=True, exist_ok=True); prompt = prompt_of(code, act, rev)
        motion = '只动发梢和衣摆边缘，眼嘴表情完全固定' if act == 'idle' else ACT[code][act]
        params = {'model': 'seadance25', 'prompt': prompt, 'tool': 'generate_video',
                  'tool_params': {'model': 'seadance25', 'prompt': prompt, 'reference_images': [ref, ref], 'ref_types': '首帧图像,尾帧图像',
                                  'aspect_ratio': '3:4', 'duration': 5, 'resolution': '720p', 'skip_prompt_enhance': True},
                  'reference_images': [ref, ref], 'output_dir': out.as_posix(), 'output_filename': f'{code}_{act}_raw.mp4', 'postprocess': 'none',
                  'operation': 'one_atomic_generate_video',
                  'notes': ('一个原子generate_video任务。只拥有本task和output_dir，你不是独占工作区，不动其他文件。用全局call_grfal.py按task参数提交，'
                            '服务端ID立即回填到params._grfal_task_id；提交后即返回，不要等待/轮询（主agent统一轮询下载），绝不重复提交。回填json的路径一律正斜杠。不抠像/不导SBS/不碰客户端。'
                            '所有临时文件放 scratchpad 下以本 task_id 命名的子目录、禁用固定文件名（防并发 worker 互相覆盖）；提交前打印 prompt 前 120 字与 output_filename 核对是同一个动作。'),
                  'shot_route': {'route': 'SS', 'shot_id': f'{code}_{act}', 'fixed_invariants': ['原皮姿势与剪裁', '换装配色材质', '人物大小和脚底固定', '固定镜头', '起止同姿势'],
                                 'subject_motion': motion, 'camera_motion': 'zero', 'main_drift_risk': '变回原皮配色/跳装、外人手、脚底位移、长闭眼',
                                 'reference_files': [ref], 'acceptance_frames': ['0s', '2.5s', '4.9s']}}
        new_task(tid, f'爱莉希雅传说新配色{code}俱乐部基础动作{act}', f'生成{code}的{act}动作；原皮姿势剪裁+换装配色，固定取景和脚底', params)
        rec = {'skin': code, 'action': act, 'revision': rev, 'task_id': tid, 'output_dir': out.as_posix()}; plan['generation_tasks'].append(rec); out_recs.append(rec)
    save(PLAN, plan); return out_recs


def approve(tid, verdict, reason=''):
    rv = load(REVIEW, {}); rv[tid] = {'verdict': verdict, 'reason': reason, 'at': datetime.datetime.now().isoformat(timespec='seconds')}; save(REVIEW, rv); print(tid, verdict)


def proc(stage):
    plan = load(PLAN, None); rv = load(REVIEW, {}); new = []
    parents = plan['generation_tasks'] if stage == 'matte' else [x for x in plan['processing_tasks'] if x['stage'] == 'matte']
    for parent in parents:
        if stage == 'matte' and rv.get(parent['task_id'], {}).get('verdict') != 'approved_for_processing': continue
        code, act = parent['skin'], parent['action']
        if any(x['skin'] == code and x['action'] == act and x['stage'] == stage and x['revision'] == parent['revision'] for x in plan['processing_tasks']): continue
        t = load(S / 'state/tasks' / (parent['task_id'] + '.json'), None)
        if t['status'] != 'success': continue
        res = t['result']; c = res.get('candidates') or []
        url = next((x['url'] for x in c if x.get('url') and str(x.get('local_path', '')).lower().endswith(('.mp4', '.webm', '.mov'))), None) or res.get('source_url') or res.get('url')
        assert url, parent
        tid = now_id(); out = Path(parent['output_dir'])
        tool = 'video_remove_background' if stage == 'matte' else 'export_sbs_video'
        pars = {'video_path': url} if stage == 'matte' else {'input_videos': [url], 'quality': 18}
        name = f'{code}_{act}_alpha.webm' if stage == 'matte' else f'{code}_{act}_native_sbs.mp4'
        params = {'model': 'processing-only', 'prompt': f'{code} {act} {tool} only', 'tool': tool, 'grfal_tool': tool, 'operation': tool,
                  'tool_params': pars, 'source_video_url': url, 'source_video_local_path': Path(res['saved_to'][0]).as_posix(), 'output_dir': out.as_posix(),
                  'output_filename': name, 'postprocess': 'none',
                  'notes': ('一个原子后处理任务。用全局call_grfal.py；按live schema核参数（export_sbs_video=input_videos数组+quality）。只处理一次本tool，'
                            '不新生视频、不做另一后处理、不写客户端。立即回填server_task_id到params._grfal_task_id后即返回，不要等待/轮询（主agent统一轮询）。'
                            '你不是独占工作区，仅拥有本task json和output_dir。回填json的路径一律正斜杠。')}
        new_task(tid, f'{code}基础动作{act}后处理', f'{tool}处理{code}的{act}源片', params)
        rec = {'skin': code, 'action': act, 'revision': parent['revision'], 'stage': stage, 'task_id': tid, 'parent_task_id': parent['task_id'], 'output_dir': out.as_posix()}
        plan['processing_tasks'].append(rec); new.append(rec)
    save(PLAN, plan); print(json.dumps([x['task_id'] for x in new]))


def status():
    plan = load(PLAN, {'generation_tasks': [], 'processing_tasks': []}); rv = load(REVIEW, {})
    for x in plan['generation_tasks'] + plan['processing_tasks']:
        t = load(S / 'state/tasks' / (x['task_id'] + '.json'), {})
        print(x.get('stage', 'raw'), x['skin'], x['action'], x['revision'], x['task_id'], t.get('status'), (t.get('params') or {}).get('_grfal_task_id'),
              rv.get(x['task_id'], {}).get('verdict', ''))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace'); a = sys.argv[1:]; rev = 'v1'
    if '--rev' in a: i = a.index('--rev'); rev = a[i + 1]; a = a[:i] + a[i + 2:]
    if a[0] == 'raw': print(json.dumps([r['task_id'] for r in raw(a[1], a[2:], rev)]))
    elif a[0] == 'rawall':
        ids = [r['task_id'] for c in (a[1:] or list(HERO)) for r in raw(c, ACTS, rev)]; print(' '.join(ids)); print(len(ids))
    elif a[0] == 'prompt': print(prompt_of(a[1], a[2], rev))
    elif a[0] == 'approve': approve(a[1], 'rejected' if len(a) > 2 and a[2] == 'reject' else 'approved_for_processing', ' '.join(a[3:] if len(a) > 2 and a[2] == 'reject' else a[2:]))
    elif a[0] == 'proc': proc(a[1])
    elif a[0] == 'status': status()
