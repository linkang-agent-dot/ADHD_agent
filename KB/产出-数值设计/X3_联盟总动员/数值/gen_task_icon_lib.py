# -*- coding: utf-8 -*-
"""公会远航赛 任务板图标：每类任务一张专属图（10-20 用户：「不同类型的任务不可能用同一个图标，付费跟钻石消耗要区分，黑市别用美酒」）。
做法 = 往 UIActvGuildRegattaBoard.prefab 的隐藏图标库 IconLib 加子节点（克隆现有 speed 节点，只换名字 / sprite guid / fileID），
代码 TASK_ICONS 改成一类一节点：普通任务 "tt<TaskType>"，使用道具（TaskType 440）"it<道具ID>"。不注册 DK（sprite 直接引用，和原 20 张同法）。
用法：python gen_task_icon_lib.py <prefab 路径>   （幂等：先删本脚本加过的 tt*/it* 节点再重加）
图的选择 = task_icon_candidates.json 每类首选（CHOICE 可覆盖成备选序号）；道具用 Item.DK_Icon 本图。
"""
import io
import json
import os
import random
import re
import subprocess
import sys

REPO = r'C:\x3-project'
REF = os.environ.get('X3_ICON_REF', 'origin/dev_festival')  # 新图未推远端时指本地提交
HERE = os.path.dirname(os.path.abspath(__file__))
DESC_KEY = {  # 候选表任务描述 → 节点名
    '采集 N 分钟': 'tt143', '升级建筑 N 次': 'tt262', '升级英雄 N 次': 'tt270', '向英雄赠送礼物 N 次': 'tt275',
    '升级好感度 N 次': 'tt292', '通过售卖赚取 N 金币': 'tt311', '拜访 N 位玩家并点赞': 'tt331', '声望累计增长 N': 'tt332', '完成情报 N 次': 'tt410',
    '招募水手 N 名': 'tt420', '治疗水手 N 名': 'tt432', '升级建筑时使用加速': 'tt441', '研究科技时使用加速': 'tt442', '招募水手时使用加速': 'tt443',
    '治疗水手时使用加速': 'tt445', '消耗史诗英雄信物': 'tt444q3', '击败海兽': 'tt451', '捐献公会银币': 'tt466', '帮助公会成员': 'tt469',
    '黑市售卖': 'tt620', '黑市鉴定': 'tt621', '所有船只装备升级': 'tt646', '升级英雄装备': 'tt670', '约会抽卡': 'tt800',
    '购买 $4.99/$9.99 以上礼包（付费）': 'tt901', '使用海妖集结': 'tt4003',
    '使用钻石': 'it1002', '使用冒险阅历': 'it1008', '使用永生玫瑰': 'it1022', '使用驯养经验': 'it1142', '使用传奇技能书': 'it19003',
    '使用低温蜡烛': 'it4800001', '使用高级木板': 'it55100', '使用神秘金属': 'it55101', '使用英雄美酒': 'it7001', '使用异国美酒': 'it7002',
}
EXTRA = {'it140033': 'client/Assets/Res/UI/Spirits/ItemIcons/icon_global_traveldateticket.png',
         'tt444q4': 'client/Assets/Res/UI/Spirits/Role/HeroToken/Img_Hero_Token_gold.png'}  # 传奇英雄信物（万能传奇信物橙色图）；信物任务按品质分图：tt444q<品质>  # 同游票（Item.DK_Icon 本图，路径见下方校验）
CHOICE = {'声望累计增长 N': 1}  # {任务描述: 备选序号}（10-20 用户：声望用第二个）
OVERRIDE = {'击败海兽': 'client/Assets/Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_seabeast.png',
            # 10-20 美需 4 类改 GRFal 2D 重绘（原图：海妖集结只有海妖 / 售卖 84px / 招募水手单色剪影 / 声望 72px）
            '使用海妖集结': 'client/Assets/Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_sirenrally.png', '通过售卖赚取 N 金币': 'client/Assets/Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_sell.png',
            '招募水手 N 名': 'client/Assets/Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_sailor.png', '声望累计增长 N': 'client/Assets/Res/UI/Spirits/ActvGuildRegatta/img_regatta_ti_prestige.png'}  # 10-20 用户：原首选看不出海兽 → 用 1 级集结海兽巨口食鱼的 2D 版（Unity 渲染模型 → GRFal 重绘 → 去背景）


def show(path):
    return subprocess.run(['git', '-C', REPO, 'show', f'{REF}:{path}'], capture_output=True).stdout.decode('utf-8', 'replace')


def chosen():
    """{节点名: png 路径}（网页也用它出「已落地」图标表）"""
    cand = json.load(io.open(os.path.join(HERE, 'task_icon_candidates.json'), encoding='utf-8'))
    want = {key: OVERRIDE.get(d) or cand[d][CHOICE.get(d, 0)]['png'] for d, key in DESC_KEY.items()}
    want.update(EXTRA)
    return want


def main(prefab):
    want = chosen()
    guid = {}
    for key, png in want.items():
        meta = show(png + '.meta')
        g = re.search(r'^guid: (\w+)', meta, re.M)
        if not g or 'textureType: 8' not in meta or 'spriteMode: 1' not in meta:
            sys.exit(f'✗ {key} {png}：不是单张 Sprite（meta 缺 guid / textureType 8 / spriteMode 1）')
        guid[key] = g.group(1)
    y = io.open(prefab, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in y else '\n'
    parts = re.split(r'(?=^--- !u!)', y, flags=re.M)
    head, docs = parts[0], parts[1:]
    fid = lambda d: re.match(r'--- !u!\d+ &(-?\d+)', d).group(1)  # noqa: E731
    by = {fid(d): d for d in docs}
    name_of = {fid(d): re.search(r'm_Name: (.*)', d).group(1).strip() for d in docs if d.startswith('--- !u!1 ')}
    lib_go = next(f for f, n in name_of.items() if n == 'IconLib')
    lib_rt = next(fid(d) for d in docs if d.startswith('--- !u!224 ') and f'm_GameObject: {{fileID: {lib_go}}}' in d)
    tpl_go = next(f for f, n in name_of.items() if n == 'speed')
    # 删旧的 tt*/it*
    old_go = {f for f, n in name_of.items() if re.fullmatch(r'(tt|it)\d+(q\d+)?', n)}
    drop = set(old_go) | {fid(d) for d in docs if re.search(r'm_GameObject: \{fileID: (-?\d+)\}', d) and re.search(r'm_GameObject: \{fileID: (-?\d+)\}', d).group(1) in old_go}
    docs = [d for d in docs if fid(d) not in drop]
    by = {fid(d): d for d in docs}
    lib_doc = by[lib_rt]
    for f in drop:
        lib_doc = re.sub(rf'\s*- {{fileID: {f}}}', '', lib_doc)
    tpl = [d for d in docs if fid(d) == tpl_go or f'm_GameObject: {{fileID: {tpl_go}}}' in d]
    rnd = random.Random(20261020)  # 固定种子：重跑生成同一批 fileID
    used = set(by)
    new_docs, kids = [], []
    for key in sorted(want):
        ids = {}
        for d in tpl:
            n = str(rnd.randrange(10 ** 18, 9 * 10 ** 18))
            while n in used:
                n = str(rnd.randrange(10 ** 18, 9 * 10 ** 18))
            used.add(n)
            ids[fid(d)] = n
        for d in tpl:
            t = d
            for o, n in ids.items():
                t = t.replace(o, n)
            t = re.sub(r'm_Name: speed\b', f'm_Name: {key}', t)
            t = re.sub(r'(m_Sprite: \{fileID: )\d+(, guid: )\w+', rf'\g<1>21300000\g<2>{guid[key]}', t)
            new_docs.append(t)
        kids.append(ids[next(fid(d) for d in tpl if d.startswith('--- !u!224 '))])
    # 挂到 IconLib 的 m_Children 末尾
    m = re.search(r'(m_Children:\s*\n)((?:\s*- \{fileID: -?\d+\}\s*\n)*)', lib_doc)
    indent = re.search(r'\n(\s*)m_Children:', lib_doc).group(1)
    add = ''.join(f'{indent}- {{fileID: {k}}}{nl}' for k in kids)
    lib_doc = lib_doc[:m.end()] + add + lib_doc[m.end():]
    docs = [lib_doc if fid(d) == lib_rt else d for d in docs]
    tail_nl = docs[-1].endswith(('\n', '\r\n'))
    if not tail_nl:
        docs[-1] += nl
    out = head + ''.join(docs) + ''.join(d if d.endswith(('\n', '\r\n')) else d + nl for d in new_docs)
    io.open(prefab, 'w', encoding='utf-8', newline='').write(out)
    print(f'IconLib +{len(kids)} 节点（删旧 {len(old_go)}）')
    for k in sorted(want):
        print(k, os.path.basename(want[k]))


if __name__ == '__main__':
    main(sys.argv[1])
