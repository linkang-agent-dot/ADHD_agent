"""异族大富翁新皮 俱乐部 9 支基础动作（2026-12-11）—— 照抄 11-30 A_俱乐部/pipeline.py「两款传说皮」做法。
102803 维奥莱特（Hero 1028，红白圣诞修女） / 103407 霍普金斯（Hero 1034，圣诞兔耳）。9 支全新做。
锚点：make_anchor_legend.py（2D 派生立绘裁切，不重绘）。
子命令：
  raw <skin> <action...> [--rev v1]   生成 x3-media task（seadance25 首尾帧都锁锚点 3:4/5s/720p），写 batch_plan.json
  rawall [--rev v1]                   一次建 2×9=18 个 raw task
  approve <task_id> [reject] [理由]   记录源片审核
  proc matte|sbs                      给通过的源片 / 去背片建后处理 task
  status / servers <stage>
x3-media 用 C:/Users/linkang/.claude/skills/x3-media（Gotcha 17a：task json 必须写进与 SKILL_ROOT 同一份 state/tasks）。
"""
import json, sys, datetime, secrets
from pathlib import Path

R = Path(__file__).parent
S = Path('C:/Users/linkang/.claude/skills/x3-media')
PLAN = R / 'batch_plan.json'
REVIEW = R / 'source_review_map.json'
HERO = {'102803': '1028', '103407': '1034'}
LEGEND = ('102803', '103407')
ALL_ACTS = ['idle', 'greet', 'reject', 'touch_head_high', 'touch_head_low', 'touch_hand_high', 'touch_hand_low', 'touch_body_high', 'touch_body_low']
# 造型以各自 2D 派生立绘（=锚点）为准；画面左侧=角色右手
DESC = {
    '102803': ('成年女性，红白圣诞修女造型，淡金色长发；白色头纱配深红内衬，额前深色额带上有一颗金色星；白色毛绒披肩；白色高领配金色十字项链；'
               '深红丝绒金纹束腰连体衣；左腰侧一簇冬青叶和两只金色铃铛；前开式深红长外裙配白色毛边，向两侧及身后垂到脚踝；白色长手套；'
               '白色过膝长袜，袜口有红色蝴蝶结与金星；白色高跟鞋；右手握着一根顶端为金色十字的细长黑色权杖竖立在身侧，左手叉腰'),
    '103407': ('成年女性，金色大波浪长发；白色兔耳头箍，左侧耳根有冬青叶与红色蝴蝶结；颈间红色领结与金色铃铛项圈；'
               '红色亮面束腰连体衣，胸口与上沿白色毛边、正中金色拉链；白色长手套，上臂套着红色袖口配白色毛边；红色亮面过膝长靴配白色毛边；'
               '右手握着一把银色细剑、剑身斜向下指向画面左下方，左手叉腰；双脚平站，两只靴底在同一高度踩平，不踮脚'),
    # 12-11 15:24 协调方换双脚平站立绘（旧版后脚踮起作废），rev 用 f1 起

}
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
    'greet': ('0~0.6秒原姿势静停；0.6~1.6秒看向观众露出灿烂笑容，上身优雅欠身约10度、头微微点下；1.6~3.0秒{free}抬到肩高向观众明显挥手两次，'
              '手腕左右摆动幅度清晰可见；3.0~4.3秒缓慢收回手、上身回正；4.3~5秒回到首帧站姿静停。'),
}
# touch_head 首版就用「只写本人反应」的文本（11-30 ACTIONS_V3）
ACTIONS_V3 = {
    'touch_head_low': '0~0.6秒原姿势静停；0.6~2.4秒角色本人头部明显向侧后方偏开约10度、双肩一缩，眉毛轻蹙露出略带戒备的礼貌表情，{free}抬到肩旁做出轻挡的手势；2.4~4秒手放下、头回正、表情恢复；4~5秒回到首帧姿势静停。画面里只有角色一个人。',
    'touch_head_high': '0~0.6秒原姿势静停；0.6~2.6秒角色本人头部主动向一侧歪约12度、迎向观众，眼睛保持睁开、笑意明显，露出甜美开心的笑容，双肩轻轻放松地耸动一下；2.6~4.2秒头缓慢回正；4.2~5秒回到首帧姿势静停。画面里只有角色一个人。',
}
FREE_S = {'102803': '叉在腰间的左手', '103407': '叉在腰间的左手'}
KEEP_S = {'102803': '右手握着的金十字权杖始终只有这一根、竖直完整、十字朝上，不变形、不脱手、不换手；叉腰的左手若离开腰部最后必须回到原位',
          '103407': '右手握着的银色细剑始终只有这一把、完整、剑身斜向下，不变形、不脱手、不换手；叉腰的左手若离开腰部最后必须回到原位'}
INTACT_S = {'102803': '全身、头纱、白色披肩、金十字权杖、红色长外裙、过膝长袜和高跟鞋',
            '103407': '全身、兔耳头箍、长发、银色细剑和过膝长靴'}
# 道具/服装锁（x3-media Gotcha 15h；派单：不许加新物件、服装不许脱不许变短）
LOCK = ('服装与首帧完全一致：不脱下、不掀起、不拉扯、不变短、不变透明，不增加任何首帧里没有的物件、饰品或道具。'
        'Do NOT add any new object, prop or accessory not already in the first frame; the outfit stays exactly the same. ')
EXTRA = {'102803': '全身高度和双脚位置全程不升不降，不踮脚、不下蹲、不挪脚；红色长外裙只轻微摆动，最后一秒回到首帧的形状和位置。',
         '103407': '全身高度和双脚位置全程不升不降，双脚始终平站、两只靴底保持在同一水平线上，不踮脚、不抬脚跟、不下蹲、不挪脚、不迈步。'}
NEED = {s: list(ALL_ACTS) for s in LEGEND}


def fk(sid):
    return FREE_S[sid], KEEP_S[sid], INTACT_S[sid]


def idle_prompt(sid):
    # 照抄 101703 IDLE_PROMPT 配方（101705 v3）：脸部完全静止，只动发梢衣摆；加道具/服装锁
    _, keep, intact = fk(sid)
    return (f'5秒固定机位的单人插画动态肖像。画面中的成年角色与首帧完全一致：{DESC[sid]}。'
            '把人物的脸部当作一张完全静止的照片：整张脸、两只睁开的眼睛、闭合的嘴唇、眉毛、视线、表情从第一帧到最后一帧完全保持不变。'
            '脸部不要进行任何动画；不眨眼、不闭眼、不动嘴、不说话、不点头。仅最末端的几缕头发和长裙/毛边边缘缓慢轻摆一次后回稳，'
            f'身体、肩膀、双臂、双手、双脚和服装其余部分原地静止；{keep}。{LOCK}镜头固定，人物全身比例、站位和脚底位置固定。'
            f'{intact}始终完整在画内。保留首帧插画画风、面容、服装、材质、全部道具和光照。均匀纯灰#555555背景，无地面、阴影、场景、粒子、文字或水印。开头和结尾保持完全同一姿势。'
            'Only hair tips and skirt edges move; the face, open eyes, closed lips, body, hands and props stay perfectly still like the original illustration. '
            'No blink, no eyelid movement, no speech, no camera motion.')


# 内容闸被拦后的中性改写（只换动作词，不往性感方向改）：去掉欠身/前倾/后仰/手护胸前等，改成上身直立 + 头部/肩部/手在肩旁的小动作。用 --rev n1 触发
_GREET_N = ('0~0.6秒原姿势静停；0.6~1.6秒看向观众露出灿烂笑容，头微微点一下；1.6~3.0秒{free}抬到肩高向观众挥手两次，手腕左右摆动清晰可见；'
            '3.0~4.3秒缓慢收回手；4.3~5秒回到首帧站姿静停。上身始终保持直立。')
_REJECT_N = ('0~0.6秒原姿势静停；0.6~1.8秒带着礼貌的歉意微笑，把{free}抬到肩旁、掌心朝外轻轻左右摆两次表示“不用了”，同时头轻轻向一侧摇动约10度；'
             '1.8~3.2秒微微歪头、眉头轻蹙、保持礼貌微笑看着观众；3.2~4.4秒手缓慢放回原位、头回正；4.4~5秒回到首帧姿势静停。上身始终保持直立。')
_BODY_HIGH_N = ('0~0.6秒原姿势静停；0.6~2.6秒双肩愉快地轻轻耸起再放下，头微微歪向一侧，露出开心的笑容，{free}抬到肩旁轻轻摆一下手表示开心；'
                '2.6~4.2秒手放回原位、头回正；4.2~5秒回到首帧姿势静停。上身始终保持直立。')
_BODY_LOW_N = ('0~0.6秒原姿势静停；0.6~2.4秒双肩微微一缩、头轻轻向一侧偏开，轻蹙眉露出礼貌的拒绝表情，{free}抬到肩旁做出轻挡的手势；'
               '2.4~4秒手放回原位、头回正；4~5秒回到首帧姿势静停。上身始终保持直立。画面里只有角色一个人。')
NEUTRAL = {('102803', 'greet'): _GREET_N, ('103407', 'greet'): _GREET_N,  # f1 版 103407 greet 直接用中性版
           ('102803', 'reject'): _REJECT_N,
           ('102803', 'touch_body_high'): _BODY_HIGH_N, ('102803', 'touch_body_low'): _BODY_LOW_N,}  # 103407 touch_body_low：f2 用 _BODY_LOW_N 中性版被内容审核拦（subject output）→ f3 回到 f1 已过审的原文案重抽一次（f1 仅因多一只外人手被拒）


# ===== 12-11 补做 3 支（协调方第 3/4 条）：「不碰身体、纯情绪反应」，零服装词、零被触碰部位词；rev=e1..e6，每支最多 6 种动作轮换 =====
_E_PROP = {'102803': '右手的金十字权杖始终只有这一根、竖直、十字朝上，一直留在原来的右手里',
           '103407': '右手的银色细剑始终只有这一把、完整不变形，一直留在原来的右手里'}
_E_BACK = '回到首帧姿势静停'
EMO = {
 ('102803', 'reject'): [
  '0~0.6秒首帧姿势静停；0.6~1.6秒带着调皮的笑轻轻摇头；1.6~3.2秒空着的左手抬到脸旁，竖起一根食指左右摆动两次表示“不可以”；3.2~4.4秒左手缓慢放回首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.0秒微笑着轻轻摇头两次；2.0~3.4秒俏皮地歪头一笑并眨一下眼；3.4~4.4秒头慢慢回正；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.0秒带着歉意的微笑轻轻点头致意，像礼貌地婉拒；2.0~3.4秒抬头看向观众，轻轻摇一下头；3.4~4.4秒表情放松回到微笑；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.0秒空着的左手抬到嘴边掩嘴偷笑；2.0~3.4秒左手放下，同时笑着轻轻摇头；3.4~4.4秒左手回到首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.0秒眉头轻轻一挑，露出“这可不行哦”的调皮表情；2.0~3.4秒轻轻摇头并眨一下眼；3.4~4.4秒表情回到首帧的微笑；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.4秒轻轻摇头，抿嘴微笑；2.4~3.6秒眨一下眼；3.6~4.4秒头回正；4.4~5秒' + _E_BACK + '。'],
 ('102803', 'touch_body_low'): [
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣，眼睛睁大；1.2~2.6秒空着的左手抬到嘴边掩嘴轻笑，脸稍微转开一点；2.6~3.6秒脸转回来看向观众，眨一下眼；3.6~4.4秒左手放回首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.8秒俏皮地歪头一笑；2.8~3.6秒眨一下眼；3.6~4.4秒头慢慢回正；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.8秒带着羞涩的微笑轻轻点头致意；2.8~4.4秒抬头看向观众并眨一下眼；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.8秒空着的左手抬起遮住半边脸害羞地笑；2.8~3.8秒左手放下、看向观众；3.8~4.4秒左手回到首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.6秒露出惊讶的表情、眼睛睁大；1.6~3.2秒惊讶慢慢变成开心的笑；3.2~4.4秒眨一下眼，表情回到首帧的微笑；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.4秒抿嘴轻笑，轻轻摇头；2.4~3.6秒眨一下眼；3.6~4.4秒头回正；4.4~5秒' + _E_BACK + '。'],
 ('103407', 'touch_body_low'): [
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.6秒双臂在身前交叉，把头扭向一侧，嘟嘴假装生气；2.6~3.6秒头转回来，笑着眨一下眼；3.6~4.4秒放下双臂，左手回到首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.6秒嘟嘴把头扭向一侧假装生气；2.6~3.6秒头转回来，俏皮地歪头一笑并眨一下眼；3.6~4.4秒头回正；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.8秒带着自信的微笑轻轻点头致意；2.8~4.4秒抬头看向观众并眨一下眼；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.2秒微微一愣；1.2~2.8秒空着的左手抬起遮住半边脸害羞地笑；2.8~3.8秒左手放下、看向观众；3.8~4.4秒左手回到首帧的位置；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~1.6秒露出惊讶的表情、眼睛睁大；1.6~3.2秒惊讶慢慢变成开心的笑；3.2~4.4秒眨一下眼，表情回到首帧的微笑；4.4~5秒' + _E_BACK + '。',
  '0~0.6秒首帧姿势静停；0.6~2.4秒抿嘴轻笑，轻轻摇头；2.4~3.6秒眨一下眼；3.6~4.4秒头回正；4.4~5秒' + _E_BACK + '。'],
}


def emo_prompt(sid, act, rev):
    act_txt = EMO[(sid, act)][int(rev[1:]) - 1]
    return ('5秒单一成年游戏角色的情绪反应短动作。完全忠于首帧的角色形象、配色与画风，不做任何改动。'
            + act_txt + _E_PROP[sid] + '。'
            '双脚完全不动，不迈步、不挪脚、不踮脚，站立高度全程不变。画面里只有她一个人，不出现任何其他人的手或手臂。不新增任何道具或物件。'
            '全程睁眼看镜头（眨眼除外），不说话。镜头完全固定，人物大小与位置全程固定，人物与道具始终完整在画内。'
            '保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
            '首尾与首帧完全一致，起始和结束各停留约0.6秒，便于无缝循环。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra person, extra hand or extra prop.')


def prompt_of(sid, act, rev="v1"):
    if act == 'idle': return idle_prompt(sid)
    if rev[0] == 'e': return emo_prompt(sid, act, rev)
    free, keep, intact = fk(sid)
    act_txt = NEUTRAL.get((sid, act)) if rev[0] in 'nf' and (sid, act) in NEUTRAL else ACTIONS_V3.get(act, ACTIONS[act])
    return (f'5秒单一成年游戏角色俱乐部互动短动作。完全忠于首帧已确认的角色外貌与造型：{DESC[sid]}。'
            + act_txt.format(free=free) + f'{keep}。动作幅度要清楚可见，但双脚完全不动。'
            '触碰来自画面外的玩家，画面中绝对不出现任何其他人的手、手臂或身体，只有角色本人。'
            + LOCK
            + (EXTRA.get(sid, '') if rev != 'v1' else '') +
            '全程睁眼看镜头，不允许长闭眼，不说话。镜头完全固定，人物身体大小、中心位置与脚底地面位置全程固定，双脚不能动，不能走步或换重心。'
            f'{intact}始终完整在画内。只做上面描述的一次动作，不增加任何人、手、道具，不变装不变色，'
            '不更改脸、发型、头饰、服装配色、金属纹样或道具形状。保持原立绘的插画风格、光照与色调。背景均匀纯灰#555555，无地面、阴影、粒子、场景、文字、字幕、UI、水印。'
            '首尾同一姿势，与首帧完全一致，起始和结束各停留约0.6秒，便于无缝循环。ABSOLUTELY NO text or letters. No camera motion, zoom, crop, walking, extra limb or extra prop.')


def now_id(sid, act, rev, stage='raw'):
    # 本批前缀 20261211-club-
    return f'20261211-club-{sid}-{act}-{rev}-{stage}-' + secrets.token_hex(2)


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
    src_ref = R / 'references' / f'{sid}_idle_anchor.png'
    out_recs = []
    for act in actions:
        tid = now_id(sid, act, rev, 'raw'); out = R / 'batch' / sid / act / rev; out.mkdir(parents=True, exist_ok=True)
        # 12-11：中文路径参考图上传会失败 → 拷到 state/tasks/<task_id>/（ASCII）再引用
        import shutil; td = S / 'state/tasks' / tid; td.mkdir(parents=True, exist_ok=True); shutil.copy2(src_ref, td / src_ref.name); ref = (td / src_ref.name).as_posix()
        prompt = prompt_of(sid, act, rev); motion = '只动发梢和裙摆边缘，眼嘴表情完全固定' if act == 'idle' else (NEUTRAL.get((sid, act)) if rev[0] in 'nf' and (sid, act) in NEUTRAL else ACTIONS_V3.get(act, ACTIONS[act])).format(free=fk(sid)[0])
        params = {'model': 'seadance25', 'prompt': prompt, 'tool': 'generate_video',
                  'tool_params': {'model': 'seadance25', 'prompt': prompt, 'reference_images': [ref, ref], 'ref_types': '首帧图像,尾帧图像',
                                  'aspect_ratio': '3:4', 'duration': 5, 'resolution': '720p', 'skip_prompt_enhance': True},
                  'reference_images': [ref, ref], 'output_dir': out.as_posix(), 'output_filename': f'{sid}_{act}_raw.mp4', 'postprocess': 'none',
                  'operation': 'one_atomic_generate_video',
                  'notes': ('一个原子generate_video任务。只拥有本task和output_dir，你不是独占工作区，不动其他文件。用全局call_grfal.py按task参数提交，'
                            '服务端ID立即回填到params._grfal_task_id；提交后即返回，不要等待/轮询（主agent用poll_all.py统一轮询下载），轮询同ID不得重复生成。'
                            '不抠像/不导SBS/不碰客户端。提交前逐字核对 prompt 与本 task 一致（Gotcha 15ah 串单）。'
                            '若被内容审核拦截：不要用 rescue.suggested、不要自行改写 prompt 重提，直接把 task 标 failed 并把拦截原话原样写入 error。'),
                  'shot_route': {'route': 'SS', 'shot_id': f'{sid}_{act}', 'fixed_invariants': ['与2D立绘锚点一致的造型配色', '人物大小和脚底固定', '手持物不变', '固定镜头', '起止同姿势'],
                                 'subject_motion': motion, 'camera_motion': 'zero', 'main_drift_risk': '凭空加道具、权杖/细剑变形或变多、服装变短、跳装变色、脚底位移、长闭眼、外人手',
                                 'reference_files': [ref], 'acceptance_frames': ['0s', '2.5s', '4.9s']}}
        new_task(tid, f'新皮{sid}俱乐部基础动作{act}', f'生成{sid}的{act}动作；同造型、固定取景和脚底、明显反应后归位', params)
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
        tid = now_id(sid, act, parent['revision'], stage); out = Path(parent['output_dir'])
        tool = 'video_remove_background' if stage == 'matte' else 'export_sbs_video'
        pars = {'video_path': url} if stage == 'matte' else {'input_videos': [url], 'quality': 18}
        name = f'{sid}_{act}_alpha.webm' if stage == 'matte' else f'{sid}_{act}_native_sbs.mp4'
        params = {'model': 'processing-only', 'prompt': f'{sid} {act} {tool} only', 'tool': tool, 'grfal_tool': tool, 'operation': tool,
                  'tool_params': pars, 'source_video_url': url, 'source_video_local_path': res['saved_to'][0], 'output_dir': out.as_posix(),
                  'output_filename': name, 'postprocess': 'none',
                  'notes': ('一个原子后处理任务。用全局call_grfal.py；按live schema核参数（export_sbs_video=input_videos数组+quality）。只处理一次本tool，'
                            '不新生视频、不做另一后处理、不写客户端。立即回填server_task_id到params._grfal_task_id后即返回，不要等待/轮询（主agent统一轮询）。'
                            '你不是独占工作区，仅拥有本task json和output_dir。'),
                  'validation_requirements': (['人物服饰、头饰、手持道具完整，灰底去干净，首中尾Alpha确有0/255', '仅去背景并保存真实alpha视频，不导出SBS']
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
    elif a[0] == 'prompt': print(prompt_of(a[1], a[2], rev))
    elif a[0] == 'approve': approve(a[1], 'rejected' if len(a) > 2 and a[2] == 'reject' else 'approved_for_processing', ' '.join(a[3:] if len(a) > 2 and a[2] == 'reject' else a[2:]))
    elif a[0] == 'proc': proc(a[1])
    elif a[0] == 'status': status()
    elif a[0] == 'servers': servers(a[1])
