# -*- coding: utf-8 -*-
"""黑五大富翁换美术（10-19 用户定推荐项）：新建黑五岛屿组 11 + 事件组 271-278（克隆万圣组 10 / 263-270，只换格子图 DK），
P1 主活动 / 拼图背景换 bg_elina，入口图标换 icon_Monopoly_blackfriday（主活动 + 入口组 173）。
改动只限本案自己建的行（102815 / 101841 / 2815 / 173），其余为追加。用法: python swap_bf_voyage_art.py [--dry]
"""
import io, sys, csv
csv.field_size_limit(10**9)
sys.stdout.reconfigure(encoding="utf-8")
T = r'C:/x3-wt-bf202611/gdconfig/tsv/'
DRY = '--dry' in sys.argv


class F:
    def __init__(s, name):
        s.name = name
        s.raw = io.open(T + name + '.tsv', encoding='utf-8', newline='').read()
        R = list(csv.reader(io.StringIO(s.raw, newline=''), delimiter='\t'))
        hi = next(i for i in range(12) if R[i] and R[i][0] in ('ID', 'Id'))
        s.cols = R[hi]; s.lines = s.raw.split('\n'); assert s.lines[-1] == ''
        s.ids = {}
        for k, l in enumerate(s.lines):
            c = l.split('\t', 1)[0]
            if c and c not in s.ids: s.ids[c] = k
        s.new = []; s.edits = 0
    def ci(s, col): return s.cols.index(col)
    def rows_where(s, col, val):
        j = s.ci(col)
        return [l.split('\t') for l in s.lines if len(l.split('\t')) > j and l.split('\t')[j] == str(val) and l.split('\t')[0].isdigit()]
    def add(s, cells):
        assert cells[0] not in s.ids and cells[0] not in [c[0] for c in s.new], (s.name, cells[0]); s.new.append(cells)
    def edit(s, id, col, val, old):
        k = s.ids[str(id)]; c = s.lines[k].split('\t'); j = s.ci(col)
        assert c[j] == old, (s.name, id, col, c[j], old)
        c[j] = val; s.lines[k] = '\t'.join(c); s.edits += 1
    def save(s):
        if not s.new and not s.edits: return
        print(f'{s.name}: +{len(s.new)} rows, {s.edits} edits')
        out = '\n'.join(s.lines)
        if s.new: out = out + '\n'.join('\t'.join(c) for c in s.new) + '\n'
        if not DRY: io.open(T + s.name + '.tsv', 'w', encoding='utf-8', newline='').write(out)


IS = F('ActvVoyage__ActvVoyageIsland'); EV = F('ActvVoyage__ActvVoyageEvent'); V = F('ActvVoyage__ActvVoyage')
AO = F('ActvOnline__ActvOnline'); GR = F('ActvOnline__ActvGroup')
EVG = {str(263 + i): str(271 + i) for i in range(8)}
for r in IS.rows_where('IslandGroup', '10'):
    c = list(r); c[0] = str(int(r[0]) + 100); c[IS.ci('IslandGroup')] = '11'      # 1001-1024 -> 1101-1124
    c[IS.ci('EventGroupID')] = EVG[r[IS.ci('EventGroupID')]]; IS.add(c)
for og, ng in EVG.items():
    for r in EV.rows_where('EventGroupID', og):
        c = list(r); c[0] = str(int(ng) * 1000 + int(r[0]) % 1000); c[EV.ci('EventGroupID')] = ng
        dk = c[EV.ci('DK_Img')]; assert 'voyage_halloween_island_' in dk, dk
        c[EV.ci('DK_Img')] = dk.replace('halloween', 'blackfriday')
        j = EV.ci('备注')
        if j < len(c): c[j] = c[j].replace('万圣', '黑五')
        EV.add(c)
V.edit('2815', 'IslandGroup', '11', old='10')
BG = 'DK_img_Activity_voyage_blackfriday_bg_elina'; ICON = 'DK_img_Activity_icon_Monopoly_blackfriday'
AO.edit('102815', 'ActvImg', BG, old='DK_img_Activity_voyage_halloween_bg_nightrose')
AO.edit('102815', 'ActvIcon', ICON, old='DK_img_Activity_icon_Monopoly_halloween')
AO.edit('101841', 'ActvImg', BG, old='DK_img_Activity_voyage_halloween_bg_nightrose')
GR.edit('173', 'MainEntranceIcon', ICON, old='DK_img_Activity_icon_Monopoly_halloween')
for f in (IS, EV, V, AO, GR): f.save()
