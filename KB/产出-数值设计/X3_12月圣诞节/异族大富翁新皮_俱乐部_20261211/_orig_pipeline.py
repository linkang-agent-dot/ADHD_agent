"""圣诞双至尊 6 套 俱乐部基础动作补齐（38 支新做）—— 照抄 101703 海盗船长案的链路（多皮肤版）。

锚点：make_anchor.py（同套已有 idle 首帧，不重绘）。
子命令：
  raw <skin> <action...> [--rev v1]   生成 x3-media task（seadance25 首尾帧都锁锚点），写 batch_plan.json；prompt 原文留在 task json + 本文件
  rawall [--rev v1]                   一次建全部 38 个缺口的 raw task
  approve <task_id> [reject] [理由]   记录源片审核（matte 只处理 approved_for_processing）
  proc matte|sbs                      给通过的源片 / 去背片建后处理 task
  status                              打印各任务状态
  servers <stage>                     打印 task=server_id 供 poll_all.py
派发：每个 task 交给 media-worker agent（TASK_ID + SKILL_ROOT=C:\\Users\\linkang\\.agents\\skills\\x3-media）。
"""
import json, sys, datetime, secrets
from pathlib import Path

R = Path(__file__).parent
S = Path(r'C:\Users\linkang\.agents\skills\x3-media')
PLAN = R / 'batch_plan.json'
REVIEW = R / 'source_review_map.json'
HERO = {'101706': '1017', '104006': '1040', '101707': '1017', '101708': '1017', '101709': '1017', '104007': '1040', '104008': '1040', '104009': '1040'}

# 造型描述：以同套已有 idle 首帧（=锚点）为准，配色对齐换装主稿（赛米拉 03_101708/04_101709；爱莉希雅旧号 03_104007/04_104008 = 新号 104008/104009）
_SEM = '成年女骑士，粉色长卷发向身后右侧大幅飘散、额前细冠饰'
_ELY = '成年冰雪女神，银白色及地长发向身后右侧飘散、头后垂着长长的透明薄纱头纱'
DESC = {
    '101707': _SEM + '；银色鳞片肩甲与银色长护臂；深海军蓝胸衣配银色荆棘纹饰；深蓝外层、绯红内衬的多层荷叶边长裙，双腿高开衩；银色鳞甲过膝高跟长靴；左手叉腰，右手自然垂在身侧',
    '101708': _SEM + '；金色鳞片肩甲与金色护臂；深红丝绒胸衣配金色纹饰；深红丝绒长裙配米白色绒毛滚边、金色编织镶边和奶油色内衬，双腿高开衩；金色鳞甲过膝高跟长靴；一只手叉腰，另一只手自然垂在身侧',
    '101709': _SEM + '；黑色与金色鳞片肩甲和护臂；黑色胸衣配金色纹饰；黑色多层荷叶边长裙配紫色内衬与金色滚边，双腿高开衩；黑金鳞甲过膝高跟长靴；一只手叉腰，另一只手自然垂在身侧',
    '104007': _ELY + '；银色冰晶王冠；右手托举一颗冰蓝色发光的星纹晶球在肩旁，左手叉腰；金色镂空肩饰与金色纱质长袖；白金与深红胸衣；深红色高开衩内裙外罩冰蓝色水晶质感多层裙摆，裙摆有金色描边；金色细高跟鞋',
    '104008': _ELY + '（黑色透纱）；紫晶黑金王冠；右手托举一颗紫色发光的星纹晶球在肩旁，左手叉腰；黑金胸衣与黑色纱质长袖；黑色高开衩内裙外罩紫色星光水晶质感多层裙摆，金色描边；金色细高跟鞋',
    '104009': _ELY + '（金色透纱）；金色王冠；右手托举一颗金色发光的星纹晶球在肩旁，左手叉腰；白金与深翡翠绿胸衣；深翡翠绿高开衩内裙外罩金色透纱多层裙摆，金色描边；金色细高跟鞋',
}
# 动作里允许动的手 / 必须保持的道具
FREE = {'1017': '自然垂在身侧的右手', '1040': '叉在腰间的左手'}
KEEP = {'1017': '叉腰的手若离开腰部最后必须回到原位',
        '1040': '右手托举的晶球始终完整地托在掌上，不变形、不脱手、不换手'}
INTACT = {'1017': '全身、长发、冠饰、肩甲、护臂、长裙和长靴',
          '1040': '全身、王冠、头纱、长发、晶球、长裙和高跟鞋'}

# 动作描述参考 101703 ACTIONS，按派单要求加大幅度：reject=礼貌拒绝；touch low=好感低（戒备/礼貌躲开），high=好感高（亲近/开心）
ACTIONS = {
    'reject': '0~0.6秒原姿势静停；0.6~1.8秒带着礼貌的歉意微笑，把{free}抬到胸前、掌心朝外轻轻左右摆动两次表示“不用了”，同时头明显向一侧摇动约10度；'
              '1.8~3.2秒上身微微后仰约5度、眉头轻蹙、保持礼貌微笑看着观众；3.2~4.4秒手缓慢放回原位，头和上身回正；4.4~5秒回到首帧姿势静停。',
    'touch_head_low': '0~0.6秒原姿势静停；0.6~2.4秒像头顶被陌生人碰到，头明显向侧后方躲开约10度、双肩一缩，眉毛轻蹙露出略带戒备的礼貌表情，'
                      '{free}抬到肩旁做出轻挡的手势；2.4~4秒手放下、头回正、表情恢复；4~5秒回到首帧姿势静停。',
    'touch_head_high': '0~0.6秒原姿势静停；0.6~2.6秒像被温柔地摸头，头主动向一侧歪约12度迎向观众，眼睛保持睁开、笑意明显，露出甜美开心的笑容，'
                       '双肩轻轻放松地耸动一下；2.6~4.2秒头缓慢回正；4.2~5秒回到首帧姿势静停。',
    'touch_hand_low': '0~0.6秒原姿势静停；0.6~2.4秒{free}像被碰到一样明显向后缩回约15厘米、手指收拢，身体微微侧转约8度，看向观众露出惊讶又矜持的表情；'
                      '2.4~4秒手慢慢回到原位、身体回正；4~5秒回到首帧姿势静停。',
    'touch_hand_high': '0~0.6秒原姿势静停；0.6~2.6秒{free}向观众方向明显伸出约20厘米、掌心朝上像要牵手，同时温柔微笑并点头一次；'
                       '2.6~4.2秒手缓慢收回原位；4.2~5秒回到首帧姿势静停。',
    'touch_body_low': '0~0.6秒原姿势静停；0.6~2.4秒像腰侧被碰到，上身明显向后侧闪躲约10度、双肩收紧，{free}护到胸前，轻蹙眉露出害羞的拒绝表情；'
                      '2.4~4秒放松、手放回原位、上身回正；4~5秒回到首帧姿势静停。',
    'touch_body_high': '0~0.6秒原姿势静停；0.6~2.6秒双肩愉快地耸起再放下，上身向观众方向轻轻前倾约8度、头微倾，露出害羞又开心的笑容，{free}轻掩在胸前；'
                       '2.6~4.2秒手放回原位、上身回正；4.2~5秒回到首帧姿势静停。',
}
# 缺口：两个默认至尊各 5 支，4 套换装各 7 支（idle/greet + 默认至尊的 head_high/body_high 已有，复制旧号）
# ---- 11-30 追加：两款传说皮（101706 霜银·赛米拉 / 104006 冬日公主·爱莉希雅，新号）9 支全做 ----
LEGEND = ('101706', '104006')
DESC.update({
    '101706': '成年女骑士，粉色长卷发编成侧辫、额前细冠饰；银色鳞片单肩甲与银色护臂；深海军蓝紧身胸衣配银色星形胸饰；深蓝短裙配绯红侧腰飘带；大腿上有细链纹饰；海军蓝银甲过膝高跟长靴；右手握一把剑尖朝下的冰晶长剑垂在身侧，左手叉腰',
    '104006': '成年冬日公主，银白色长直发、头顶小巧银冠与细辫；白色毛绒披肩与泡泡袖；深红色胸衣绣金色雪花；白色长手套；米白缎面大摆舞会长裙，正中深红前片绣金色雪花、裙摆金色雪花纹；金色细高跟鞋；右手轻放在胸前毛绒领口处，左手在身侧提起一点裙摆',
})
FREE_S = {'101706': '叉腰的左手', '104006': '放在胸前的右手'}
KEEP_S = {'101706': '右手握着的冰晶长剑始终完整、剑尖朝下，不变形、不脱手、不换手',
          '104006': '左手提着的裙摆可以随动作轻摆，但最后回到首帧位置'}
INTACT_S = {'101706': '全身、长发、冠饰、肩甲、冰晶长剑、短裙飘带和长靴', '104006': '全身、银冠、长发、毛绒披肩、长裙和高跟鞋'}
ACTIONS['greet'] = ('0~0.6秒原姿势静停；0.6~1.6秒看向观众露出灿烂笑容，上身优雅欠身约10度、头微微点下；1.6~3.0秒{free}抬到肩高向观众明显挥手两次，'
                    '手腕左右摆动幅度清晰可见；3.0~4.3秒缓慢收回手、上身回正；4.3~5秒回到首帧站姿静停。')


def fk(sid):
    h = HERO[sid]
    return FREE_S.get(sid, FREE.get(h)), KEEP_S.get(sid, KEEP.get(h)), INTACT_S.get(sid, INTACT.get(h))


def idle_prompt(sid):
    # 照抄 101703 IDLE_PROMPT 配方（101705 v3）：脸部完全静止，只动发梢衣摆
    _, keep, intact = fk(sid)
    return (f'5秒固定机位的单人插画动态肖像。画面中的成年角色与首帧完全一致：{DESC[sid]}。'
            '把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。'
            '脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。仅最末端的几缕头发、发辫末梢和裙摆边缘缓慢轻摆一次后回稳，'
            f'身体、肩膀、双臂、双手、双脚和服装其余部分原地静止；{keep}。镜头固定，人物全身比例、站位和脚底位置固定。'
            f'{intact}始终完整在画内。保留首帧插画画风、面容、服装、材质、全部道具和光照。均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。开头和结尾保持完全同一姿势。'
            'Only hair tips and skirt edges move; the face, open eyes, closed lips, body, hands and props stay perfectly still like the original illustration. '
            'No blink, no eyelid movement, no speech, no camera motion.')


NEED = {s: (['reject', 'touch_head_low', 'touch_body_low', 'touch_hand_low', 'touch_hand_high'] if s in ('101707', '104007')
            else ['reject', 'touch_head_low', 'touch_head_high', 'touch_hand_low', 'touch_hand_high', 'touch_body_low', 'touch_body_high'])
        for s in HERO if s not in LEGEND}
NEED.update({s: ['idle', 'greet'] + list(NEED['101708']) for s in LEGEND})


# 104009 touch_head_low v2 加了「不出现外人手」仍画出外人手 → v3 动作文本里彻底不提「被碰/被摸」，只描述角色本人的反应
ACTIONS_V3 = {'touch_head_low': '0~0.6秒原姿势静停；0.6~2.4秒角色本人头部明显向侧后方偏开约10度、双肩一缩，眉毛轻蹙露出略带戒备的礼貌表情，{free}抬到肩旁做出轻挡的手势；2.4~4秒手放下、头回正、表情恢复；4~5秒回到首帧姿势静停。画面里只有角色一个人。'}
# 传说皮 v1 起两支 touch_head 都用「只写本人反应」的文本（前一批 4/12 支 touch_head 画进外人手）
ACTIONS_V3['touch_head_high'] = '0~0.6秒原姿势静停；0.6~2.6秒角色本人头部主动向一侧歪约12度、迎向观众，眼睛保持睁开、笑意明显，露出甜美开心的笑容，双肩轻轻放松地耸动一下；2.6~4.2秒头缓慢回正；4.2~5秒回到首帧姿势静停。画面里只有角色一个人。'
EXTRA = {'104009': '金色透纱头纱和外裙全程只轻微飘动，最后一秒完全回到首帧的形状和位置，不能留在飘起的状态。',
         '101707': '全身高度和脚底位置全程不升不降，不踮脚、不跳、不下蹲。',
         '104006': '全身高度和双脚脚尖位置全程不升不降，不踮脚、不下蹲、不挪脚。'}  # 104006 touch_hand_high v1 脚尖下移 6px


def prompt_of(sid, act, rev="v1"):
    if act == 'idle': return idle_prompt(sid)
    free, keep, intact = fk(sid)
    return (f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC[sid]}。'
            f'{ACTIONS_V3.get(act, ACTIONS[act]) if (rev == "v3" or sid in LEGEND) else ACTIONS[act]}'.format(free=free) + f'{keep}。动作幅度要清楚可见，但双脚完全不动。'
            # v2 起加：101708 touch_head_low v1 因「被陌生人碰到」画面上方伸进一只外人的手 → 退回
            f'{"触碰来自画面外的玩家，画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。" if (rev != "v1" or sid in LEGEND) else ""}'
            # 终验后重出加：104009 金纱接缝 SSIM<0.94；101707 touch_head_low v2 全身上移 12px
            f'{EXTRA.get(sid, "") if rev != "v1" else ""}'
            '全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。'
            f'{intact}始终完整在画内。只做上面描述的一次动作，不增加任何人、手、道具，不变装不变色，'
            '不更改脸、发型、王冠饰品、服装配色、金属纹样或道具形状。保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
            '首尾同一姿势，与首帧完全一致，起始和结束各停留约0.6秒，便于无缝循环。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop.')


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


def raw(sid, actions, rev):
    plan = load(PLAN, {'jobs': [], 'generation_tasks': [], 'processing_tasks': []})
    ref = (R / 'references' / f'{sid}_idle_anchor.png').as_posix()
    out_recs = []
    for act in actions:
        tid = now_id(); out = R / 'batch' / sid / act / rev; out.mkdir(parents=True, exist_ok=True)
        prompt = prompt_of(sid, act, rev); motion = '只动发梢、发辫末梢和裙摆边缘，眼嘴表情完全固定' if act == 'idle' else ACTIONS[act].format(free=fk(sid)[0])
        params = {'model': 'seadance25', 'prompt': prompt, 'tool': 'generate_video',
                  'tool_params': {'model': 'seadance25', 'prompt': prompt, 'reference_images': [ref, ref], 'ref_types': '首帧图像,尾帧图像',
                                  'aspect_ratio': '3:4', 'duration': 5, 'resolution': '720p', 'skip_prompt_enhance': True},
                  'reference_images': [ref, ref], 'output_dir': out.as_posix(), 'output_filename': f'{sid}_{act}_raw.mp4', 'postprocess': 'none',
                  'operation': 'one_atomic_generate_video',
                  'notes': ('一个原子generate_video任务。只拥有本task和output_dir，你不是独占工作区，不动其他文件。用全局call_grfal.py按task参数提交，'
                            '服务端ID立即回填到params._grfal_task_id；提交后即返回，不要等待/轮询（主agent用poll_all.py统一轮询下载），轮询同ID不得重复生成。'
                            '不抠像/不导SBS/不碰客户端。'),
                  'shot_route': {'route': 'SS', 'shot_id': f'{sid}_{act}', 'fixed_invariants': ['同套已有idle的造型配色', '人物大小和脚底固定', '手持物不变', '固定镜头', '起止同姿势'],
                                 'subject_motion': motion, 'camera_motion': 'zero', 'main_drift_risk': '服饰/王冠/晶球变形、跳装变色、脚底位移、长闭眼',
                                 'reference_files': [ref], 'acceptance_frames': ['0s', '2.5s', '4.9s']}}
        new_task(tid, f'圣诞至尊{sid}俱乐部基础动作{act}', f'生成{sid}的{act}动作；同造型、固定取景和脚底、明显反应后归位', params)
        rec = {'skin': sid, 'action': act, 'revision': rev, 'task_id': tid, 'output_dir': out.as_posix()}
        plan['generation_tasks'].append(rec); out_recs.append(rec)
    save(PLAN, plan); return out_recs


def approve(tid, verdict, reason=''):
    rv = load(REVIEW, {}); rv[tid] = {'verdict': verdict, 'reason': reason, 'at': datetime.datetime.now().isoformat(timespec='seconds')}
    save(REVIEW, rv); print(tid, verdict)


def proc(stage):
    plan = load(PLAN, None); rv = load(REVIEW, {}); new = []
    parents = plan['generation_tasks'] if stage == 'matte' else [x for x in plan['processing_tasks'] if x['stage'] == 'matte']
    for parent in parents:
        if stage == 'matte' and rv.get(parent['task_id'], {}).get('verdict') != 'approved_for_processing':
            continue
        sid, act = parent['skin'], parent['action']
        if any(x['skin'] == sid and x['action'] == act and x['stage'] == stage and x['revision'] == parent['revision'] for x in plan['processing_tasks']):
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
        name = f'{sid}_{act}_alpha.webm' if stage == 'matte' else f'{sid}_{act}_native_sbs.mp4'
        params = {'model': 'processing-only', 'prompt': f'{sid} {act} {tool} only', 'tool': tool, 'grfal_tool': tool, 'operation': tool,
                  'tool_params': pars, 'source_video_url': url, 'source_video_local_path': res['saved_to'][0], 'output_dir': out.as_posix(),
                  'output_filename': name, 'postprocess': 'none',
                  'notes': ('一个原子后处理任务。用全局call_grfal.py；按live schema核参数（export_sbs_video=input_videos数组+quality）。只处理一次本tool，'
                            '不新生视频、不做另一后处理、不写客户端。立即回填server_task_id到params._grfal_task_id后即返回，不要等待/轮询（主agent统一轮询）。'
                            '你不是独占工作区，仅拥有本task json和output_dir。'),
                  'validation_requirements': (['人物服饰、王冠、晶球完整，灰底去干净，首中尾Alpha确有0/255', '仅去背景并保存真实alpha视频，不导出SBS']
                                              if stage == 'matte' else ['左右并排左RGB右alpha，原生输出保留，不做反预乘或人物裁切', '仅导SBS不改仓'])}
        new_task(tid, f'{sid}基础动作{act}后处理', f'{tool}处理{sid}的{act}源片', params)
        rec = {'skin': sid, 'action': act, 'revision': parent['revision'], 'stage': stage, 'task_id': tid, 'parent_task_id': parent['task_id'], 'output_dir': out.as_posix()}
        plan['processing_tasks'].append(rec); new.append(rec)
    save(PLAN, plan); print(json.dumps([x['task_id'] for x in new]))


def status():
    plan = load(PLAN, {'generation_tasks': [], 'processing_tasks': []}); rv = load(REVIEW, {})
    for x in plan['generation_tasks'] + plan['processing_tasks']:
        t = load(S / 'state/tasks' / (x['task_id'] + '.json'), {})
        print(x.get('stage', 'raw'), x['skin'], x['action'], x['revision'], x['task_id'], t.get('status'), (t.get('params') or {}).get('_grfal_task_id'),
              rv.get(x['task_id'], {}).get('verdict', ''), (t.get('error') or '') and str(t['error'])[:120])


def servers(stage):
    plan = load(PLAN, None); xs = plan['generation_tasks'] if stage == 'raw' else [x for x in plan['processing_tasks'] if x['stage'] == stage]
    out = []
    for x in xs:
        t = load(S / 'state/tasks' / (x['task_id'] + '.json'), {})
        sid = (t.get('params') or {}).get('_grfal_task_id') or (t.get('result') or {}).get('server_task_id')
        if sid and t.get('status') != 'success':
            out.append(f"{x['task_id']}={sid}")
    print(' '.join(out))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = sys.argv[1:]
    rev = 'v1'
    if '--rev' in a: i = a.index('--rev'); rev = a[i + 1]; a = a[:i] + a[i + 2:]
    if a[0] == 'raw': print(json.dumps(raw(a[1], a[2:], rev), ensure_ascii=False))
    elif a[0] == 'rawall':
        recs = [r for s in NEED for r in raw(s, NEED[s], rev)]; print(' '.join(r['task_id'] for r in recs)); print(len(recs))
    elif a[0] == 'prompt': print(prompt_of(a[1], a[2]))
    elif a[0] == 'approve': approve(a[1], 'rejected' if len(a) > 2 and a[2] == 'reject' else 'approved_for_processing', ' '.join(a[3:] if len(a) > 2 and a[2] == 'reject' else a[2:]))
    elif a[0] == 'proc': proc(a[1])
    elif a[0] == 'status': status()
    elif a[0] == 'servers': servers(a[1])
