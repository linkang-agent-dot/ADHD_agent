"""换装 2D 图生图：原皮现役件(图1) 严锁姿势剪裁，只改配色材质；效果图(图2)只当配色材质参考。
用法: python gen_images.py submit [CODE_KIND ...]   -> 写 _work/tasks/<code>_<kind>.json
      python gen_images.py poll                       -> 单进程顺序轮询，完成的下载到 _work/raw/
"""
import os, sys, json, subprocess, time, glob, urllib.request, ssl

BS = chr(92)
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace(BS, '/')
WORK = B + '/_work'
SRC = os.path.dirname(os.path.dirname(B)) + '/_FINAL_圣诞双至尊资源整理/03_返场换装与活动'
G = 'C:/Users/linkang/.claude/skills/grfal-api/scripts/call_grfal.py'
os.makedirs(WORK + '/tasks', exist_ok=True); os.makedirs(WORK + '/raw', exist_ok=True)

EFFECT = {
    'LS': SRC + '/01_普通染色_高覆盖老皮/01_凌霜_104301_圣夜松翠_GPT.png',
    'LN': SRC + '/01_普通染色_高覆盖老皮/02_露娜_104502_霜夜星穹_GPT.png',
    'YM': SRC + '/01_普通染色_高覆盖老皮/03_夜玫瑰_104205_圣夜绯绒_GPT.png',
    'FA': SRC + '/02_老圣诞返场_弗莱彻103001/01_弗莱彻_103001_换装A_霜夜雪莓_冰蓝_GPT绿幕.png',
    'FB': SRC + '/02_老圣诞返场_弗莱彻103001/02_弗莱彻_103001_换装B_曜夜甜心_黑金_GPT绿幕.png',
}

RECOLOR = {
    'LS': ("the dark-red satin qipao becomes deep pine-green velvet (main color about #124836, soft velvet sheen); "
           "all the existing gold floral embroidery, piping and collar trim stay in the same places but become warm polished gold (#D4AF5E); "
           "shoes become dark red-gold to match; hair, hairpin, jade bracelet, skin and face unchanged."),
    'LN': ("the white kimono with red-gold flowers becomes midnight ice-blue velvet (main color about #2C4570) "
           "with the flower print replaced in place by small silver-gold snowflake embroidery (#D9C08A); "
           "the red obi sash becomes silver-gold brocade; the inner white collar layers stay white; "
           "the pipe, hair, hair sticks, skin and face unchanged."),
    'YM': ("the royal-blue velvet gown becomes deep crimson velvet (main color about #6E0A14); "
           "the silver-white satin lining becomes champagne-gold satin (#E3C08A); "
           "silver jewelry and buckles become champagne gold; the blue boots become crimson leather; "
           "the black stockings, eye mask, horns, rose, rifle, hair, skin and face unchanged."),
    'FA': ("every RED fabric (hood, cape, bikini top and bottom, shoes) becomes icy frost-blue velvet (main color about #2A78B8); "
           "the white fur trims stay snow white (#F4F7FB); the red-and-white striped stockings become icy-blue-and-white stripes; "
           "the holly leaves stay green but the berries become frosty white-blue; the gold bells stay gold; "
           "hair, skin, face and any held item unchanged except red parts turn icy blue."),
    'FB': ("every RED fabric (hood, cape, bikini top and bottom, shoes) becomes glossy jet-black velvet (main color about #17100F) "
           "with thin gold edge piping; the white fur trims become deep crimson-red plush fur (#A50E18); "
           "the red-and-white striped stockings become black-and-gold stripes; the holly leaves become dark gold leaves with red berries; "
           "the gold bells stay gold; hair, skin, face unchanged."),
}

KIND = {
    'F': ('_F_in.png', 'full-body standing character illustration', '2:3'),
    'C': ('_C_in.png', 'half-body hero card illustration (cropped by the canvas edges exactly like Image 1)', '3:4'),
    'H': ('_H_in.png', 'round head-portrait avatar (same crop and same oval silhouette as Image 1)', '1:1'),
}

def prompt(code, kind):
    what = KIND[kind][1]
    return (
        "STYLE LOCK: exactly the same 2D semi-realistic game illustration style as Image 1, same painting, outlines and shading; "
        "NOT photorealistic, NOT 3D. EDIT IMAGE 1 ONLY - it is a " + what + ". "
        "Keep the character pixel-aligned with Image 1: identical face, expression, hairstyle, hair color, skin tone, body pose, "
        "limb and finger positions, silhouette outline, framing, scale and position in frame. "
        "Keep every costume piece and its cut exactly as in Image 1: do NOT add, remove, lengthen or reshape any garment, "
        "do NOT add fur, capes, weapons or props, do NOT change any hand gesture. "
        "ONLY change the costume colors and fabric materials: " + RECOLOR[code] + " "
        "Image 2 is ONLY a color and material reference (Christmas palette); ignore its pose, props, weapon, background and cut. "
        "Background: keep the same flat plain neutral gray #808080 as Image 1, no shadow, no gradient, no scenery, no text."
    )

def submit(code, kind):
    tj = f'{WORK}/tasks/{code}_{kind}.json'
    if os.path.exists(tj):
        print('skip', tj); return
    params = {'prompt': prompt(code, kind), 'model': 'gpt', 'num_images': 2, 'aspect_ratio': KIND[kind][2]}
    cmd = ['python', G, '--tool', 'generate_image', '--submit-only', '--params', json.dumps(params, ensure_ascii=False),
           '--file', 'reference_images=' + f'{WORK}/inputs/{code}{KIND[kind][0]}',
           '--file', 'reference_images=' + EFFECT[code]]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = r.stdout.strip()
    try:
        d = json.loads(out[out.find('{'):])
    except Exception:
        d = {'raw': out, 'err': r.stderr[-800:]}
    d['params'] = params; d['code'] = code; d['kind'] = kind
    json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(code, kind, d.get('task_id'), d.get('error'))

def poll():
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    while True:
        pending = 0
        for tj in sorted(glob.glob(WORK + '/tasks/*_[FCH].json')):
            d = json.load(open(tj, encoding='utf-8'))
            if d.get('done') or not d.get('task_id'):
                continue
            r = subprocess.run(['python', G, '--check-task', d['task_id']], capture_output=True, text=True, encoding='utf-8', errors='replace')
            o = r.stdout.strip()
            try:
                s = json.loads(o[o.find('{'):])
            except Exception:
                pending += 1; continue
            res = s.get('result')
            if s.get('success') and res:
                urls = res if isinstance(res, list) else [res]
                files = []
                for i, u in enumerate(urls):
                    fn = f"{WORK}/raw/{d['code']}_{d['kind']}_v{i + 1}.png"
                    with urllib.request.urlopen(u, context=ctx, timeout=120) as resp:
                        open(fn, 'wb').write(resp.read())
                    files.append(fn)
                d['done'] = True; d['result'] = urls; d['files'] = files
                print('DONE', d['code'], d['kind'], len(files))
            elif s.get('status') == 'failed' or s.get('success') is False and s.get('status') not in ('running', 'pending'):
                d['done'] = True; d['failed'] = s; print('FAIL', d['code'], d['kind'], str(s)[:300])
            else:
                pending += 1
            json.dump(d, open(tj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if pending == 0:
            break
        time.sleep(20)

if __name__ == '__main__':
    if sys.argv[1] == 'submit':
        todo = sys.argv[2:] or [f'{c}_{k}' for c in RECOLOR for k in 'FCH']
        for t in todo:
            c, k = t.split('_'); submit(c, k)
    else:
        poll()
