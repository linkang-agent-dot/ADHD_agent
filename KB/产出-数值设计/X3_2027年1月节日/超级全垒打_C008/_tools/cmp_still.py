# 静帧并排对比工具（带 10% 网格，顶部独立 36px 标题栏不遮切原图顶栏）
import pathlib, sys
from PIL import Image, ImageDraw

CASE_DIR = pathlib.Path(r'C:\ADHD_agent\KB\产出-数值设计\X3_2027年1月节日\超级全垒打_C008')
REF_DIR = CASE_DIR / 'demo' / 'assets' / 'ref'
SHOTS_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else (CASE_DIR / 'shots_r2')
OUT_DIR = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else SHOTS_DIR

def make_grid_cmp(items, out_path, cell_w=540, cell_h=960, head_h=36):
    canvas = Image.new('RGB', (cell_w * len(items), head_h + cell_h), (16, 14, 20))
    draw = ImageDraw.Draw(canvas)
    for idx, (label, img_path, fit_mode) in enumerate(items):
        im = Image.open(img_path).convert('RGB')
        x0 = idx * cell_w
        # Dedicated top label bar (never overlaps game viewport)
        draw.rectangle([(x0, 0), (x0 + cell_w, head_h)], fill=(26, 21, 30))
        draw.text((x0 + 12, 10), label, fill=(255, 236, 170))
        if fit_mode == 'contain':
            im.thumbnail((cell_w, cell_h), Image.LANCZOS)
            ox = x0 + (cell_w - im.width) // 2
            oy = head_h + (cell_h - im.height) // 2
            canvas.paste(im, (ox, oy))
        else:
            im = im.resize((cell_w, cell_h), Image.LANCZOS)
            canvas.paste(im, (x0, head_h))
        # Draw 10% horizontal grid on the viewport area only
        for k in range(1, 10):
            y = head_h + int(k * cell_h / 10)
            draw.line([(x0, y), (x0 + cell_w, y)], fill=(0, 230, 230), width=1)
            draw.text((x0 + 4, y + 2), f'{k*10}%', fill=(0, 255, 255))
        draw.line([(x0 + cell_w // 2, head_h), (x0 + cell_w // 2, head_h + cell_h)], fill=(255, 80, 220), width=1)
        if idx > 0:
            draw.line([(x0, 0), (x0, head_h + cell_h)], fill=(255, 230, 60), width=3)
    canvas.save(out_path, quality=90)
    print('saved:', out_path)

make_grid_cmp([
    ('REF: X3 R18 Live Main', REF_DIR / 'ref_r18_main.jpg', 'resize'),
    ('NEW: C008 Idle First Buy', SHOTS_DIR / '01_idle_first_buy.png', 'resize'),
    ('NEW: C008 Pity Due (9 Hits)', SHOTS_DIR / '13_pity_due_state.png', 'resize'),
], OUT_DIR / 'cmp_01_ui_frame_grid.jpg')

make_grid_cmp([
    ('REF: P2 Minghao Flight (16:9)', REF_DIR / 'ref_p2_flight.jpg', 'contain'),
    ('NEW: Airship x5 (1,284,600m)', SHOTS_DIR / '05b_flight_airship_x5.png', 'resize'),
    ('NEW: Moon x10 (386,420,150m)', SHOTS_DIR / '05_flight_moon_impact.png', 'resize'),
], OUT_DIR / 'cmp_02_flight_feedback_grid.jpg')

make_grid_cmp([
    ('REF: X3 R18 Record (With Data)', REF_DIR / 'ref_r18_record_data.jpg', 'resize'),
    ('NEW: Record With Data', SHOTS_DIR / '08_record_with_data.png', 'resize'),
    ('NEW: Record Empty State', SHOTS_DIR / '02_record_empty.png', 'resize'),
], OUT_DIR / 'cmp_03_record_modal_grid.jpg')

make_grid_cmp([
    ('REF: X3 R18 Probability', REF_DIR / 'ref_r18_prob.jpg', 'resize'),
    ('NEW: Probability Modal', SHOTS_DIR / '09_prob_modal.png', 'resize'),
    ('NEW: Rule Modal', SHOTS_DIR / '09b_rule_modal.png', 'resize'),
], OUT_DIR / 'cmp_04_prob_rule_grid.jpg')
