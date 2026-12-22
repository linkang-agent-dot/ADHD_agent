"""ADHD_agent 冷数据搬 D 盘：只搬「git 未跟踪 + 7 天没改 + 媒体类」文件，目录结构镜像，清单可回搬。
用法：python -I adhd_cold_move.py           预演
      python -I adhd_cold_move.py --go      执行（逐个 copy2 → 校验大小 → 删源）
      python -I adhd_cold_move.py --restore 按清单搬回 C 盘
先在脚本同目录生成未跟踪清单：
  git -C C:/ADHD_agent status --porcelain --ignored -uall | grep -E '^(\?\?|!!) ' | cut -c4- > adhd_untracked.txt
（2026-10-22 首跑：6124 个 / 12.66G 搬到 D:\\ADHD_agent_冷存，清单 _搬运清单.csv）"""
import os, sys, time, shutil, csv
S = os.path.dirname(os.path.abspath(__file__))
R = r'C:\ADHD_agent'
DST = r'D:\ADHD_agent_冷存'
MANIFEST = os.path.join(DST, '_搬运清单.csv')
EXT = {'.png', '.mp4', '.glb', '.gif', '.fbx', '.jpg', '.jpeg', '.webp', '.wav', '.mp3', '.mov', '.tga', '.psd', '.exr', '.webm', '.obj', '.zip'}
AGE = 7 * 86400

if '--restore' in sys.argv:
    n = 0
    for row in csv.reader(open(MANIFEST, encoding='utf-8')):
        rel = row[0]; src = os.path.join(DST, rel); dst = os.path.join(R, rel)
        if os.path.exists(src) and not os.path.exists(dst):
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.move(src, dst); n += 1
    print('restored', n); sys.exit()

now = time.time(); pick = []
for line in open(os.path.join(S, 'adhd_untracked.txt'), encoding='utf-8', errors='replace'):
    p = line.rstrip('\n').strip('"'); full = os.path.join(R, p)
    walk = [os.path.join(dp, f) for dp, _, fs in os.walk(full) for f in fs] if os.path.isdir(full) else [full]
    for fp in walk:
        if os.path.splitext(fp)[1].lower() not in EXT: continue
        try: st = os.stat(fp)
        except OSError: continue
        if now - st.st_mtime > AGE: pick.append((os.path.relpath(fp, R), st.st_size))
tot = sum(s for _, s in pick)
print('候选 %d 个文件 %.2f GB' % (len(pick), tot / 2**30))
free = shutil.disk_usage('D:\\').free
print('D 盘可用 %.1f GB' % (free / 2**30))
assert tot < free - 5 * 2**30, 'D 盘搬完剩不到 5G，停'
if '--go' not in sys.argv: sys.exit()
os.makedirs(DST, exist_ok=True)
done = 0; moved = 0
with open(MANIFEST, 'a', encoding='utf-8', newline='') as mf:
    w = csv.writer(mf)
    for rel, sz in pick:
        src = os.path.join(R, rel); dst = os.path.join(DST, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        if os.path.getsize(dst) != sz: print('大小不符，跳过', rel); continue
        os.remove(src); w.writerow([rel, sz]); done += 1; moved += sz
print('已搬 %d 个 %.2f GB → %s' % (done, moved / 2**30, DST))
