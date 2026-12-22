# -*- coding: utf-8 -*-
"""模拟实录合成兜底：用运行日志里的打点时间 + 逐关 _log.json 重建右侧面板，再跟原始录屏合成。
（10-20 首跑 100 关后 ffmpeg 合成退出码 -12，打点没来得及落盘；录屏和逐关日志都在，不必重跑。）
usage: python sim_recompose.py <运行日志 sim_full.log> <逐关 _log.json> <raw.mp4> <out.mp4>
"""
import io, json, re, subprocess, sys
sys.path.insert(0, r'C:/ADHD_agent/KB/产出-数值设计/X3_8-10月节日需求/关卡通行证_星际穿越套装投放_20261019')
import sim_winecup_playthrough as sim

run_log, level_log, raw, out = sys.argv[1:5]
times = {}
t_open = 0.0
for line in io.open(run_log, encoding='utf-8', errors='replace'):
    m = re.match(r'\[(\d+(?:\.\d+)?)s\] 第 (\d+) 关', line)
    if m:
        times[int(m.group(2))] = float(m.group(1))
    elif re.match(r'\[(\d+(?:\.\d+)?)s\] 开场', line):
        t_open = float(re.match(r'\[(\d+(?:\.\d+)?)s\]', line).group(1))
levels = json.load(io.open(level_log, encoding='utf-8'))
steps = [{'t': t_open, 'state': '开场', 'verdict': 'ok', 'issue': '',
          'note': '免费来源按券经济模型 v1 口径开场一次性发放：%d 券 + %d 放大镜（活动期挂机/补给站兑换累计）\n之后券不够按 成就礼包 → 酒窖通行证两档 → 朗姆酒券补给礼包 顺序真实购买（本地服直接到账、计入累充）' % (sim.FREE_T, sim.FREE_M)}]
for r in levels:
    L = r['level']
    lines = ['本关用券 %d 张（提交 %d 次%s）' % (r['used'], r['rounds'], '，放大镜揭 %d 杯' % r['mags'] if r['mags'] else ''),
             '累计用券 %d 张 · 累计花费 $%.2f' % (r['total_used'], r['spent']),
             '通关奖励：%s' % (sim.items_text(sim.LEVEL_RG.get(L, '')) or '—')]
    if r['buys']:
        lines.append('本关购买：' + '；'.join(r['buys']))
    if r['claims']:
        lines.append('领取：' + '；'.join(r['claims']))
    # 积分榜分 = 累计耗券（1 张 1 分）；通行证分 = 累计耗券 ×100（本次没做海兽/采集/情报等通用任务）
    lines.append('现持有：券 %d · 放大镜 %d · 积分榜 %d 分 · 通行证 Lv%d' % (r['tickets'], r['mag'], r['total_used'], min(20, r['total_used'] * 100 // 1500)))
    steps.append({'t': times[L], 'state': '第 %d 关（%d 杯）' % (L, r['cups']), 'note': '\n'.join(lines), 'verdict': 'ok', 'issue': ''})
steps.sort(key=lambda s: s['t'])
# 分段合成再拼：一次合 26 分钟 + 100 多张面板，ffmpeg 退出码 -12（内存不足），两次都死在中途
import os, tempfile
work = tempfile.mkdtemp(dir=r'D:/KB_录屏过程稿')
CH = 26
parts = []
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout.strip())
for k in range(0, len(steps), CH):
    seg = steps[k:k + CH]
    a = seg[0]['t'] if k else 0.0
    b = steps[k + CH]['t'] if k + CH < len(steps) else dur
    praw = os.path.join(work, 'raw%02d.mp4' % (k // CH))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % a, '-to', '%.3f' % b, '-i', raw, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', praw], check=True)
    local = [dict(x, t=round(x['t'] - a, 2)) for x in seg]
    local[0]['t'] = 0.0
    pout = os.path.join(work, 'part%02d.mp4' % (k // CH))
    sim.compose_one_step(praw, local, pout, title='猜酒杯 100 关模拟实录')
    parts.append(pout)
    os.remove(praw)
lst = os.path.join(work, 'parts.txt')
open(lst, 'w', encoding='utf-8').write(''.join("file '%s'\n" % p.replace(os.sep, '/') for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', out], check=True)
import json
json.dump(steps, io.open(os.path.splitext(out)[0] + '_steps.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('composed', out, len(parts), 'parts', flush=True)
