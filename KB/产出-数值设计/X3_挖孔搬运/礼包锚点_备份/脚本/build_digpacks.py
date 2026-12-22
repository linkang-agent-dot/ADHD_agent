"""挖孔礼包全新建（不改老行）：7 档链式直售 + 6 档成就（staged IsOn=0）+ ChainPack 859 + AchievePack 121 + 108501.ChainPackID→859。
数值全抄 P2（KB 11_挖孔礼包数值），道具只搬能量铲（相对守恒），P2 的联盟礼物用 X3 GuildGift 对位，账号经验/涂饰/自选宝箱无对应不搬。"""
import subprocess, csv, sys

REPO = 'C:/X3/gdconfig-digpack'
T = ['python', '-X', 'utf8', 'C:/Users/linkang/.claude/skills/x3-config-export/scripts/tsv_edit.py', '--repo', REPO]
DRY = '--dry-run' in sys.argv


def run(args):
    cmd = T + args + (['--dry-run'] if DRY else [])
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    tail = (r.stdout + r.stderr).strip().splitlines()
    print(('OK ' if r.returncode == 0 else 'FAIL ') + ' '.join(args[:4]) + ' -> ' + (tail[-1][:160] if tail else ''))
    if r.returncode != 0:
        print('\n'.join(tail[-6:])); sys.exit(1)


SHOVEL_DK = 'DK_img_Activity_digkey_icon_shovel'
# ---- 直售 7 档（P2 21358011-017 / iap 2011500012-18）----
DIRECT = [  # (packId, rewardGroup, priceDisp, priceId, shovel, buyCount, guildGift, priority)
    (208501, 85311, '0.99', 101, 8, 3, 201, 999),
    (208502, 85312, '2.99', 103, 20, 2, 201, 998),
    (208503, 85313, '4.99', 105, 30, 1, 202, 997),
    (208504, 85314, '9.99', 107, 50, 1, 203, 996),
    (208505, 85315, '19.99', 111, 100, 1, 204, 995),
    (208506, 85316, '49.99', 116, 250, 10, 205, 994),  # 49.99~99.99 档联盟礼物都是 205（表里无 206）
    (208507, 85317, '99.99', 115, 600, 15, 205, 993),
]
# ---- 成就 6 档（P2 21358000-005 / iap 2011500001-06）----
ACHV = [  # (packId, rewardGroup, priceDisp, priceId, shovel, unlockStage, priority)
    (208511, 85321, '1.99', 102, 20, 5, 899),
    (208512, 85322, '4.99', 105, 50, 7, 898),
    (208513, 85323, '9.99', 107, 80, 10, 897),
    (208514, 85324, '19.99', 111, 150, 15, 896),
    (208515, 85325, '49.99', 116, 350, 20, 895),
    (208516, 85326, '99.99', 115, 700, 25, 894),
]

# 1) Reward 组：模板 41003742（85306 能量铲×30），行 ID 从 41003743 递增
rid = 41003743
for pid, grp, disp, price, n, buy, gg, pri in DIRECT:
    run(['clonerow', '--file', 'tsv/Reward__Reward.tsv', '--from', '41003742', '--new-id', str(rid), '--after', str(rid - 1),
         '--set', f'1={grp}', '--set', f'5={n}', '--set', f'11=挖孔能量铲直售${disp} 链包内容（P2 核心破译器x{n}）'])
    rid += 1
for pid, grp, disp, price, n, stage, pri in ACHV:
    run(['clonerow', '--file', 'tsv/Reward__Reward.tsv', '--from', '41003742', '--new-id', str(rid), '--after', str(rid - 1),
         '--set', f'1={grp}', '--set', f'5={n}', '--set', f'11=挖孔成就礼包 通关≥{stage} ${disp} 内容（P2 x{n}；P2 涂饰/自选宝箱未搬）'])
    rid += 1

# 2) 链式直售包：模板 207104（航海之路 type11 $4.99），继承 Other/Content/MallContentBg
prev = '207131'  # 挂在 463 列表末尾附近，避免插到别的活动段中间
for pid, grp, disp, price, n, buy, gg, pri in DIRECT:
    run(['clonerow', '--file', 'tsv/Pack__Pack.tsv', '--from', '207104', '--new-id', str(pid), '--after', prev,
         '--set', f'2=挖孔异星探索-能量铲直售{disp}', '--set', f'6={disp}', '--set', f'7={price}', '--set', f'13={grp}',
         '--set', f'20={buy}', '--set', f'27={SHOVEL_DK}', '--set', f'35=能量铲补给礼包', '--set', '38=', '--set', f'39={pri}', '--set', f'40={gg}'])
    prev = str(pid)

# 3) 成就包：模板 2801012（大富翁 type26）
prev = '2801022'
for pid, grp, disp, price, n, stage, pri in ACHV:
    run(['clonerow', '--file', 'tsv/Pack__Pack.tsv', '--from', '2801012', '--new-id', str(pid), '--after', prev,
         '--set', f'2=挖孔异星探索-成就礼包 通关≥{stage}关 {disp}', '--set', f'6={disp}', '--set', f'7={price}', '--set', f'13={grp}',
         '--set', '20=1', '--set', f'27={SHOVEL_DK}', '--set', '35=异星探索成就礼包', '--set', '38=', '--set', f'39={pri}'])
    prev = str(pid)

# 4) ChainPack 859（模板 463 航海之路），108501 指过去
run(['clonerow', '--file', 'tsv/Pack__ChainPack.tsv', '--from', '463', '--new-id', '859', '--after', '858',
     '--set', '1=异星补给', '--set', '4=' + '|'.join(str(p[0]) for p in DIRECT), '--set', '9=挖孔-能量铲直售7档，抄 P2 21358011-017 数值'])

# 5) AchievePack 121（模板 112，staged IsOn=0；UnlockType 4=DIG_KEYS_STAGE 客户端常量待补，别急着开）
run(['clonerow', '--file', 'tsv/Pack__AchievePack.tsv', '--from', '112', '--new-id', '121', '--after', '120',
     '--set', '1=挖孔异星探索-成就礼包(P2六档)', '--set', '2=0', '--set', '4=' + '|'.join(str(p[0]) for p in ACHV),
     '--set', '6=' + '|'.join(['4'] * len(ACHV)), '--set', '7=' + '|'.join(str(p[5]) for p in ACHV),
     '--set', '11=挖孔成就礼包 抄 P2 21358000-005：通关5/7/10/15/20/25 解锁；UnlockType 4=DIG_KEYS_STAGE（客户端 ActivityConst 常量未补，先 IsOn=0；Icon 仍借大富翁待美需）'])

# 6) ActvOnline 108501.ChainPackID 463 → 859（挖孔自己的行）
rows = list(csv.reader(open(REPO + '/tsv/ActvOnline__ActvOnline.tsv', encoding='utf-8-sig', errors='ignore'), delimiter='\t'))
hi = next(i for i, r in enumerate(rows[:12]) if 'ActvName' in r)
col = rows[hi].index('ChainPackID')
run(['set', '--file', 'tsv/ActvOnline__ActvOnline.tsv', '--id', '108501', '--col', str(col), '--old', '463', '--new', '859'])
print('ALL DONE' + (' (dry-run)' if DRY else ''))
