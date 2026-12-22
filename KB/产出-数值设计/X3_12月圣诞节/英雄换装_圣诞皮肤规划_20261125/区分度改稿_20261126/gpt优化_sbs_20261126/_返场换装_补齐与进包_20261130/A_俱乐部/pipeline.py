"""圣诞返场换装 5 套 × 9 支俱乐部基础动作 —— 照抄上一轮 _补齐与进包_20261130/A_俱乐部/pipeline.py（再上游=101703 海盗船长案）。
锚点=原皮 idle 首帧图生图只改配色材质（anchor_tasks.py），选定后在 references/{code}_idle_anchor.png。
动作设计贴原皮现役 9 支的节奏（qa/orig_actions_*.jpg 逐支看过），换装与原皮观感一致。
子命令同上一轮：raw <code> <act...> [--rev v1] / rawall / approve / proc matte|sbs / status / servers / prompt <code> <act>
路径一律正斜杠。"""
import json, sys, datetime, secrets
from pathlib import Path

R = Path(__file__).parent
S = Path('C:/Users/linkang/.agents/skills/x3-media')
PLAN = R / 'batch_plan.json'
REVIEW = R / 'source_review_map.json'
HERO = {'LS': '1043', 'LN': '1045', 'YM': '1042', 'FA': '1030', 'FB': '1030'}
ORIG = {'LS': 'RoleF1043_104301', 'LN': 'RoleF1045_104502', 'YM': 'RoleF1042_104205', 'FA': 'RoleF1030_103001', 'FB': 'RoleF1030_103001'}
ACTS = ['idle', 'greet', 'reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high']

# 造型 = 原皮剪裁 + 换装配色材质（与 anchor_tasks.py 的 KEEP/COLOR 一致）
DESC = {
    'LS': '成年东方女子，黑发高盘发髻配发簪，3/4 背身回眸看向观众，一只手扶在后腰，双腿前后交叉站立；深松绿色丝绒修身高开衩无袖长旗袍，金线雪花刺绣，红宝石盘扣，手腕玉镯，红金细带高跟鞋',
    'LN': '成年女子，深色肌肤，银白盘发配发簪；深冰蓝丝绒宽袖和服，银金雪花与星纹刺绣，白色毛绒滚边，银金宽腰封，下摆拖地，冰蓝银金木屐；左手举长烟管，右手拢着宽大和服袖',
    'YM': '成年女子，黑色短发，恶魔角发饰与红玫瑰，黑色眼罩；深红丝绒露肩长礼服配香槟金滚边与内衬、白色毛绒滚边，高开衩，黑丝袜，深红丝绒金扣高筒长靴；右肩扛一支配金饰的长枪，左手提起裙摆',
    'FA': '成年女子，金色双马尾卷发；冰蓝丝绒兜帽斗篷配白色毛绒滚边和银色雪花刺绣，冰蓝银白比基尼上衣与短裤，腰间银色铃铛装饰，冰蓝与雪白相间条纹及膝长袜，冰蓝玛丽珍鞋；双手自然下垂',
    'FB': '成年女子，金色双马尾卷发；黑色丝绒兜帽斗篷配深红色毛绒滚边（兜帽边和斗篷下摆都是深红毛边），黑色比基尼上衣与短裤配金色滚边，腰间金色铃铛与冬青装饰，黑金相间条纹及膝长袜，黑色玛丽珍鞋配金扣；双手自然下垂',
}
KEEP = {'LS': '保持 3/4 背身回眸的站姿，双腿交叉不动', 'LN': '左手的长烟管始终完整不变形', 'YM': '右肩上的长枪始终扛在肩上完整不变形、不脱手',
        'FA': '斗篷始终披在身上', 'FB': '斗篷始终披在身上'}
INTACT = {'LS': '全身、发髻发簪、旗袍和高跟鞋', 'LN': '全身、发簪、烟管、和服下摆和木屐', 'YM': '全身、角饰、长枪、礼服下摆和长靴',
          'FA': '全身、兜帽斗篷、条纹长袜和鞋', 'FB': '全身、兜帽斗篷、条纹长袜和鞋'}

# 动作：照原皮现役 9 支的内容与节奏写（touch_head 只写本人反应，不提「被碰/被摸」）
_T = '0~0.6秒原姿势静停；'
_E = '回到首帧姿势静停。'
ACT = {
    'LS': {
        'greet': _T + '0.6~1.6秒回眸露出微笑，前侧那只手从身侧抬到肩高，向观众轻轻挥手两次；1.6~3.6秒保持微笑；3.6~4.4秒手缓慢放回原位；4.4~5秒' + _E,
        'reject': _T + '0.6~2.6秒回眸的头部缓慢左右轻摇一次，轻蹙眉、礼貌拒绝；2.6~4.2秒回正；4.2~5秒' + _E,
        'touch_head_low': _T + '0.6~2.4秒角色本人抬手到脑后轻理发髻、头微微偏开，表情略带戒备；2.4~4秒手放回原位；4~5秒' + _E,
        'touch_head_high': _T + '0.6~2.6秒角色本人抬手扶在脑后发髻处，头向一侧轻歪，回眸露出温柔笑意；2.6~4.2秒手放回原位；4.2~5秒' + _E,
        'touch_hand_low': _T + '0.6~2.4秒前侧那只手轻轻抬起一点又收回，回眸露出略惊讶的表情；2.4~4秒恢复；4~5秒' + _E,
        'touch_hand_high': _T + '0.6~2.6秒前侧那只手向观众方向轻轻伸出、手腕柔和转动，回眸微笑；2.6~4.2秒收回原位；4.2~5秒' + _E,
        'touch_body_low': _T + '0.6~2.4秒肩膀轻轻一缩、上身微微转开，回眸轻蹙眉；2.4~4秒放松回原姿势；4~5秒' + _E,
        'touch_body_high': _T + '0.6~2.6秒上身优雅地向观众方向转过来约30度、双手轻扶腰身，露出妩媚笑容；2.6~4.2秒再缓慢转回 3/4 背身回眸姿势；4.2~5秒' + _E,
    },
    'LN': {
        'greet': _T + '0.6~2.0秒双手拢在身前、上身优雅地向前深鞠一躬约25度；2.0~3.4秒缓慢直起身，露出慵懒微笑；3.4~4.4秒手回到原位（左手举烟管，右手拢袖）；4.4~5秒' + _E,
        'reject': _T + '0.6~2.6秒头部缓慢左右轻摇一次，眯眼淡笑表示不必了，烟管仍在左手；2.6~4.2秒回正；4.2~5秒' + _E,
        'touch_head_low': _T + '0.6~2.4秒角色本人把右手连同宽袖抬到脸侧轻轻遮挡，头微微偏开；2.4~4秒袖子放下回原位；4~5秒' + _E,
        'touch_head_high': _T + '0.6~2.6秒角色本人用右手宽袖半掩住嘴角，头向一侧轻歪，眼含笑意；2.6~4.2秒袖子放下回原位；4.2~5秒' + _E,
        'touch_hand_low': _T + '0.6~2.4秒拢着袖子的右手微微向后缩一下，眉梢轻挑；2.4~4秒恢复；4~5秒' + _E,
        'touch_hand_high': _T + '0.6~2.6秒右手从宽袖中向观众方向轻轻伸出、掌心朝上，慵懒微笑；2.6~4.2秒手收回袖中原位；4.2~5秒' + _E,
        'touch_body_low': _T + '0.6~2.4秒双肩微微一缩、腰身轻扭避开，眼神略带嗔意；2.4~4秒放松回原姿势；4~5秒' + _E,
        'touch_body_high': _T + '0.6~2.6秒腰身向一侧慵懒地轻扭摆动一次，和服下摆随之轻荡，露出满意的笑容；2.6~4.2秒回正；4.2~5秒' + _E,
    },
    'YM': {
        'greet': _T + '0.6~1.6秒露出自信微笑，提裙的左手松开抬到肩高；1.6~3.0秒向观众明显挥手两次；3.0~4.4秒左手放回提裙原位；4.4~5秒' + _E,
        'reject': _T + '0.6~2.6秒左手抬到胸前、掌心朝外左右轻摆两次表示拒绝，头微微一侧；2.6~4.2秒手放回提裙原位；4.2~5秒' + _E,
        'touch_head_low': _T + '0.6~2.4秒角色本人头部向后仰开约10度，左手抬到头侧轻挡，嘴角抿紧略带不悦；2.4~4秒手放回提裙原位、头回正；4~5秒' + _E,
        'touch_head_high': _T + '0.6~2.6秒角色本人左手抬到头侧轻抚发梢，头向一侧轻歪，露出满意的笑容；2.6~4.2秒手放回提裙原位；4.2~5秒' + _E,
        'touch_hand_low': _T + '0.6~2.4秒左手收到大腿侧按住裙摆、身体微微侧开；2.4~4秒手回到提裙原位；4~5秒' + _E,
        'touch_hand_high': _T + '0.6~2.6秒左手向观众方向明显伸出、掌心朝上，露出笑容；2.6~4.2秒手收回提裙原位；4.2~5秒' + _E,
        'touch_body_low': _T + '0.6~2.4秒双肩一耸、头扭向一侧，表情不耐；2.4~4秒放松回原姿势；4~5秒' + _E,
        'touch_body_high': _T + '0.6~2.6秒肩上的长枪轻轻一颠、上身随之轻摆，露出得意的笑容；2.6~4.2秒回正；4.2~5秒' + _E,
    },
}
_F = {
    'greet': _T + '0.6~2.0秒双臂向两侧轻轻张开、上身俏皮地向前深鞠一躬约30度；2.0~3.4秒直起身露出灿烂笑容；3.4~4.4秒双手回到身侧；4.4~5秒' + _E,
    'reject': _T + '0.6~2.6秒右手抬到肩高、掌心朝外左右摆动两次表示拒绝，微微摇头；2.6~4.2秒手放回身侧；4.2~5秒' + _E,
    'touch_head_low': _T + '0.6~2.4秒角色本人头部向一侧轻轻偏开、缩了缩脖子，表情略带害羞；2.4~4秒回正；4~5秒' + _E,
    'touch_head_high': _T + '0.6~2.6秒角色本人头部向一侧歪约12度，眯眼甜甜地笑（眼睛保持睁开）；2.6~4.2秒回正；4.2~5秒' + _E,
    'touch_hand_low': _T + '0.6~2.4秒一只手收到胸前轻握，身体微微侧开，露出惊讶表情；2.4~4秒手放回身侧；4~5秒' + _E,
    'touch_hand_high': _T + '0.6~2.6秒一只手向观众方向明显伸出、掌心朝上，开心微笑；2.6~4.2秒手收回身侧；4.2~5秒' + _E,
    'touch_body_low': _T + '0.6~2.4秒双肩缩起、用斗篷微微裹住身体，表情害羞；2.4~4秒放开斗篷回原姿势；4~5秒' + _E,
    'touch_body_high': _T + '0.6~2.6秒腰身俏皮地左右扭摆一次，斗篷随之飘动，开心大笑（不闭眼）；2.6~4.2秒回正；4.2~5秒' + _E,
}
ACT['FA'] = dict(_F); ACT['FB'] = dict(_F)
EXTRA = {'FA': '画面四周和下方边缘全程不能伸进任何手、手指或其他物体，画面里只有角色一个人。'}  # FA touch_head_high v2 画面下沿伸进一只外人手指
# v2 覆盖：FA/FB v1 的 touch_head_high「眯眼笑」→ 闭眼约 1.6~2 秒；touch_body_low「用斗篷裹住」→ 斗篷整件包住身体、轮廓大变
ACT_V2 = {
    'touch_head_high': _T + '0.6~2.6秒角色本人头部向一侧歪约12度，双眼睁大看着观众，露出甜甜的笑容（全程睁眼，不眯眼、不闭眼）；2.6~4.2秒回正；4.2~5秒' + _E,
    'touch_body_low': _T + '0.6~2.4秒双肩缩起、双手交叉护在胸前，身体微微侧开，表情害羞；斗篷始终披在身后，不裹住身体、不遮住衣服；2.4~4秒双手放回身侧；4~5秒' + _E,
}


# 11-30 FA v1 / FB b1 的 touch_hand_high 伸手时向前迈了一步（脚底下移 9~11px，稳定化纠不回）→ 重做版加脚部锁定
HAND_FIX = {('FA', 'v2'), ('FB', 'b2'), ('LS', 'v2')}  # LS v1 伸手时双鞋整体上抬 6px
HAND_FIX_TXT = '伸手时只有手臂和肩膀动，身体不前倾，两只脚的鞋底始终贴在原来的位置，绝对不向前迈步、不抬脚、不踮脚。'


def idle_prompt(code, rev='v1'):
    return (f'5秒固定机位的单人插画动态肖像。画面中的成年角色与首帧完全一致：{DESC[code]}。'
            '把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。'
            f'{"LN v1 idle 眼皮下垂闭眼约2秒被退回：双眼全程大大睁开，金色瞳孔每一帧都清楚可见，眼皮不下垂、不眯眼。" if rev != "v1" else ""}'
            '脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。仅最末端的几缕头发和衣摆边缘缓慢轻摆一次后回稳，'
            f'身体、肩膀、双臂、双手、双脚和服装其余部分原地静止；{KEEP[code]}。镜头固定，人物全身比例、站位和脚底位置固定。'
            f'{INTACT[code]}始终完整在画内。保留首帧插画画风、面容、服装、材质、全部道具和光照。均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。开头和结尾保持完全同一姿势。'
            'Only hair tips and hem edges move; the face, open eyes, closed lips, body, hands and props stay perfectly still like the original illustration. '
            'No blink, no eyelid movement, no speech, no camera motion.')


def prompt_of(code, act, rev='v1'):
    if act == 'idle': return idle_prompt(code, rev)
    return (f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC[code]}。'
            f'{ACT_V2[act] if (rev != "v1" and code in ("FA", "FB") and act in ACT_V2) else ACT[code][act]}{KEEP[code]}。动作幅度要清楚可见，但双脚完全不动。'
            '触碰来自画面外的玩家，画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。'
            f'{EXTRA.get(code, "") if rev != "v1" else ""}'
            f'{HAND_FIX_TXT if (act == "touch_hand_high" and (code, rev) in HAND_FIX) else ""}'
            '全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。'
            f'{INTACT[code]}始终完整在画内。只做上面描述的一次动作，不增加任何人、手、道具，不变装不变色，'
            '不更改脸、发型、饰品、服装配色、刺绣纹样或道具形状。保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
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
                            '服务端ID立即回填到params._grfal_task_id；提交后即返回，不要等待/轮询（主agent统一轮询下载）。回填json的路径一律正斜杠。不抠像/不导SBS/不碰客户端。'),
                  'shot_route': {'route': 'SS', 'shot_id': f'{code}_{act}', 'fixed_invariants': ['原皮姿势与剪裁', '换装配色材质', '人物大小和脚底固定', '固定镜头', '起止同姿势'],
                                 'subject_motion': motion, 'camera_motion': 'zero', 'main_drift_risk': '变回原皮配色/跳装、外人手、脚底位移、长闭眼',
                                 'reference_files': [ref], 'acceptance_frames': ['0s', '2.5s', '4.9s']}}
        new_task(tid, f'返场换装{code}俱乐部基础动作{act}', f'生成{code}的{act}动作；原皮姿势剪裁+换装配色，固定取景和脚底', params)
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
