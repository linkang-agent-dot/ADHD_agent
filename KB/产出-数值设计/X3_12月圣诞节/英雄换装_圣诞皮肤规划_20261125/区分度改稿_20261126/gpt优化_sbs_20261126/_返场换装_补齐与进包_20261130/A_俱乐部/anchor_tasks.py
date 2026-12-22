"""返场换装 5 套锚点：x3-media task 生成（每个原子任务交一个 media-worker，主 agent 用 poll_dyn 单进程轮询）。
  rmbg                效果图去背（LS/LN/YM 带场景背景；FA/FB 已本地 chroma_key）
  recolor [codes] [--rev r1]   图生图：底图=原皮 idle 首帧锚点，参考=去背效果图（只取配色/材质）；prompt 全文留在本文件
  pick <code> <path>  选定锚点 → references/{code}_idle_anchor.png（1080x1440 灰底）
路径一律正斜杠。"""
import json, sys, datetime, secrets
from pathlib import Path
from PIL import Image
R = Path(__file__).parent; REF = R / 'references'; S = Path('C:/Users/linkang/.agents/skills/x3-media')
PLAN = R / 'anchor_plan.json'
SRC = Path('C:/ADHD_agent/KB/产出-数值设计/X3_12月圣诞节/英雄换装_圣诞皮肤规划_20261125/区分度改稿_20261126/gpt优化_sbs_20261126/_FINAL_圣诞双至尊资源整理/03_返场换装与活动')
EFF = {'LS': '01_普通染色_高覆盖老皮/01_凌霜_104301_圣夜松翠_GPT.png', 'LN': '01_普通染色_高覆盖老皮/02_露娜_104502_霜夜星穹_GPT.png',
       'YM': '01_普通染色_高覆盖老皮/03_夜玫瑰_104205_圣夜绯绒_GPT.png'}

# 每套：原皮剪裁（必须保留的部件）+ 换装配色材质（取自效果图与规格表主副色）
KEEP = {
    'LS': '黑发高盘发髻配发簪、3/4 背身回眸看向观众、一只手扶在后腰、双腿前后交叉站立；修身高开衩无袖长旗袍、手腕玉镯、细带高跟鞋',
    'LN': '银白盘发配发簪、深色肌肤；左手举长烟管、右手拢着宽大和服袖；宽袖和服加宽腰封、下摆拖地、木屐；姿势与原图一致',
    'YM': '黑色短发、恶魔角发饰与红玫瑰、黑色眼罩；右肩扛长枪、左手提起裙摆；露肩长礼服、高开衩、黑丝袜、高筒系扣长靴；姿势与原图一致',
    'FA': '金色双马尾卷发、兜帽斗篷（毛绒滚边）、比基尼式上衣与短裤、腰间铃铛装饰、长条纹及膝长袜、玛丽珍鞋；双手自然下垂、站姿与原图一致',
    'FB': '金色双马尾卷发、兜帽斗篷（毛绒滚边）、比基尼式上衣与短裤、腰间铃铛装饰、长条纹及膝长袜、玛丽珍鞋；双手自然下垂、站姿与原图一致',
}
COLOR = {
    'LS': '旗袍改为深松绿色丝绒，金线雪花刺绣沿开衩和下摆蔓延，红宝石盘扣；高跟鞋改为红金；玉镯保留',
    'LN': '和服改为深冰蓝丝绒，银金雪花与星纹刺绣，领口与袖口白色毛绒滚边，腰封银金；木屐改为冰蓝银金',
    'YM': '礼服改为深红丝绒，香槟金滚边与内衬，裙摆和领口白色毛绒滚边；长靴改为深红丝绒配金扣；枪身配金饰',
    'FA': '斗篷改为冰蓝丝绒配白色毛绒滚边和银色雪花刺绣，比基尼与短裤改为冰蓝配银白；条纹长袜改为冰蓝与雪白相间条纹，鞋改为冰蓝；铃铛改为银色',
    'FB': '斗篷改为黑色丝绒配金色刺绣、深红缎面内衬，比基尼与短裤改为黑金；条纹长袜改为黑与深红相间条纹配金边，鞋改为黑金；铃铛改为金色',
}


def recolor_prompt(code):
    return ('STYLE LOCK: exactly the same 2D game illustration style as the FIRST reference image, same rendering, outlines and shading; NOT photorealistic, NOT 3D. '
            'EDIT THE FIRST REFERENCE IMAGE ONLY: keep the character pixel-aligned with the FIRST image — identical face, expression, hairstyle, hair color, skin tone, '
            'body pose, limb positions, silhouette, framing, scale, position in frame and props. Keep every costume piece and its cut exactly as in the FIRST image; '
            'do NOT add, remove or reshape any garment, accessory or prop. '
            f'必须保留的原皮剪裁与姿势：{KEEP[code]}。'
            f'只把服装的配色和面料材质换成：{COLOR[code]}。'
            'The SECOND reference image is ONLY a color and fabric-material reference: copy its palette, velvet/embroidery/fur-trim look and pattern motifs, '
            'but do NOT copy its pose, its props, its body or its garment shapes. '
            'Background: plain uniform flat #555555 grey, exactly like the first image; no floor, no shadow, no scene, no particles. '
            'Absolutely NO text, NO letters, NO watermark.')


def now_id(): return datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
def load(p, d): return json.loads(p.read_text(encoding='utf-8')) if p.exists() else d
def save(p, o): p.write_text(json.dumps(o, ensure_ascii=False, indent=2), encoding='utf-8')


def new_task(tid, up, goal, params):
    save(S / 'state/tasks' / f'{tid}.json', {'schema_version': 1, 'task_id': tid, 'status': 'pending', 'type': 'general', 'user_prompt': up, 'goal': goal,
         'params': params, 'started_at': None, 'finished_at': None, 'result': {'saved_to': [], 'candidates': [], 'history_lines_appended': 0, 'backend': None},
         'error': None, 'retry_count': 0, 'created_by': 'main-agent'})


def rmbg():
    plan = load(PLAN, {'tasks': []}); out = []
    for code, rel in EFF.items():
        tid = now_id(); src = (SRC / rel).as_posix(); od = (R / 'batch_anchor' / code / 'rmbg').as_posix(); Path(od).mkdir(parents=True, exist_ok=True)
        params = {'tool': 'remove_background', 'operation': 'remove_background', 'api_params': {'image_paths': [src]}, 'image_paths': [src],
                  'prompt': '只去除场景背景，保留人物全部服装、发饰和道具；仅取 Alpha，禁止重画。', 'output_dir': od, 'output_filename': f'{code}_effect_cutout.png',
                  'postprocess': 'none',
                  'execution_notes': '只一次原子 remove_background，用 live schema 和 --file image_paths=源，禁止 generate_image 或重画。你不是唯一工作者，仅本 task/output_dir 归你。'
                                     '提交后回填服务端 ID 到 params._grfal_task_id 即返回，不要等待/轮询（主 agent 统一轮询）。回填 json 的路径一律正斜杠。'}
        new_task(tid, f'返场换装{code}效果图去背', '效果图去场景背景，作配色参考', params)
        rec = {'code': code, 'stage': 'rmbg', 'rev': 'r1', 'task_id': tid, 'output_dir': od}; plan['tasks'].append(rec); out.append(tid)
    save(PLAN, plan); print(' '.join(out))


def recolor(codes, rev):
    plan = load(PLAN, {'tasks': []}); out = []
    for code in codes:
        tid = now_id(); base = (REF / f'{code}_orig_idle_anchor.png').as_posix(); ref2 = (REF / f'{code}_effect_ref.png').as_posix()
        od = (R / 'batch_anchor' / code / rev).as_posix(); Path(od).mkdir(parents=True, exist_ok=True); prompt = recolor_prompt(code)
        params = {'model': 'gpt', 'prompt': prompt, 'tool': 'generate_image',
                  'tool_params': {'model': 'gpt', 'prompt': prompt, 'reference_images': [base, ref2], 'num_images': 2, 'aspect_ratio': 'portrait_4_3', 'background': 'opaque'},
                  'reference_images': [base, ref2], 'output_dir': od, 'output_filename': f'{code}_anchor_{rev}.png', 'postprocess': 'none',
                  'operation': 'one_atomic_generate_image',
                  'notes': ('一个原子 generate_image（图生图）任务。用全局 call_grfal.py，--file reference_images= 按顺序传两张（第一张=被编辑底图，第二张=配色参考）。'
                            '提交后回填服务端 ID 到 params._grfal_task_id 即返回，不要等待/轮询（主 agent 统一轮询下载两张候选）。你不是唯一工作者，仅本 task/output_dir 归你。'
                            '回填 json 的路径一律正斜杠。')}
        new_task(tid, f'返场换装{code}俱乐部锚点图生图', '原皮 idle 首帧只改配色材质', params)
        rec = {'code': code, 'stage': 'recolor', 'rev': rev, 'task_id': tid, 'output_dir': od}; plan['tasks'].append(rec); out.append(tid)
    save(PLAN, plan); print(' '.join(out))


def pick(code, path):
    im = Image.open(path).convert('RGB').resize((1080, 1440), Image.Resampling.LANCZOS); im.save(REF / f'{code}_idle_anchor.png')
    plan = load(PLAN, {'tasks': []}); plan.setdefault('picked', {})[code] = Path(path).as_posix(); save(PLAN, plan); print(code, 'picked')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace'); a = sys.argv[1:]; rev = 'r1'
    if '--rev' in a: i = a.index('--rev'); rev = a[i + 1]; a = a[:i] + a[i + 2:]
    if a[0] == 'rmbg': rmbg()
    elif a[0] == 'recolor': recolor(a[1:] or list(KEEP), rev)
    elif a[0] == 'pick': pick(a[1], a[2])
    elif a[0] == 'prompt': print(recolor_prompt(a[1]))
