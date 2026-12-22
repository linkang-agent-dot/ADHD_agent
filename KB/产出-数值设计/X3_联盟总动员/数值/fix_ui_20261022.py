# -*- coding: utf-8 -*-
"""公会远航赛 10-22 实机反馈 UI 修复（幂等，对任一仓根执行）：
1. 6 个界面 TitleBar 往下偏 3px 顶上露缝 → y -55 改 -52（高 104 ⇒ 顶边贴齐）
2. 主界面航道：积分胶囊不再跟船走，固定在名次徽章右侧（用户：积分放名次旁边）
3. 船队页：船长人数行居中；等级标签 / 船长人数行长语言单行缩字（德语超框）
用法：python fix_ui_20261022.py <仓根，如 C:/x3-project>
"""
import io
import os
import re
import sys

ROOT = sys.argv[1]
PF = os.path.join(ROOT, 'client/Assets/Res/UI/Prefab/ActvGuildRegatta')
CS = os.path.join(ROOT, 'client/Assets/Scripts/UI/ActvGuildRegatta')


def rw(path, fn):
    s = io.open(path, encoding='utf-8', newline='').read()
    t = fn(s)
    if t != s:
        io.open(path, 'w', encoding='utf-8', newline='').write(t)
    print(('改 ' if t != s else '无变化 ') + os.path.basename(path))


def docs(s):
    return {m.group(2): m for m in re.finditer(r'--- !u!(\d+) &(\d+)[^\n]*\n(.*?)(?=\n--- !u!|\Z)', s, re.S)}


def rect_of(s, go_name):
    """返回名为 go_name 的 GameObject 的 RectTransform 文档 (start, end)"""
    d = docs(s)
    for fid, m in d.items():
        if m.group(1) == '1' and re.search(r'\n  m_Name: %s\n' % re.escape(go_name), m.group(0)):
            for c in re.findall(r'component: \{fileID: (\d+)\}', m.group(0)):
                if d[c].group(1) == '224':
                    return d[c].start(), d[c].end()
    return None


def edit_rect(s, go_name, sub):
    r = rect_of(s, go_name)
    assert r, go_name
    a, b = r
    return s[:a] + sub(s[a:b]) + s[b:]


def title(s):
    return edit_rect(s, 'TitleBar', lambda t: t.replace('m_AnchoredPosition: {x: 0, y: -55}', 'm_AnchoredPosition: {x: 0, y: -52}'))


for f in ['UIActvGuildRegatta', 'UIActvGuildRegattaBoard', 'UIActvGuildRegattaFleet', 'UIActvGuildRegattaMerit',
          'UIActvGuildRegattaRank', 'UIActvGuildRegattaReward']:
    rw(os.path.join(PF, f + '.prefab'), title)


def score_pos(s):
    def sub(t):
        t = re.sub(r'm_AnchorMin: \{x: [\d.]+, y: 0.5\}', 'm_AnchorMin: {x: 0.5, y: 0.5}', t)
        t = re.sub(r'm_AnchorMax: \{x: [\d.]+, y: 0.5\}', 'm_AnchorMax: {x: 0.5, y: 0.5}', t)
        return re.sub(r'm_AnchoredPosition: \{[^}]*\}', 'm_AnchoredPosition: {x: -303, y: 100}', t)  # 名次徽章 (-433,100) 宽 64 右侧 +8
    return edit_rect(s, 'Img_Score', sub)


rw(os.path.join(PF, 'UIActvGuildRegatta.prefab'), score_pos)


def captains_center(s):
    r = rect_of(s, 'Txt_Captains')
    d = docs(s)
    # Txt_Captains 的 Text 组件：同 GameObject 上含 m_Alignment 的 MonoBehaviour
    for fid, m in d.items():
        if m.group(1) == '1' and re.search(r'\n  m_Name: Txt_Captains\n', m.group(0)):
            for c in re.findall(r'component: \{fileID: (\d+)\}', m.group(0)):
                if 'm_Alignment:' in d[c].group(0):
                    a, b = d[c].start(), d[c].end()
                    return s[:a] + s[a:b].replace('m_Alignment: 3', 'm_Alignment: 4') + s[b:]
    raise SystemExit('Txt_Captains text not found')


rw(os.path.join(PF, 'UIActvGuildRegattaFleet.prefab'), captains_center)


CR = chr(13) + chr(10)
LF = chr(10)


def main_cs(s):
    crlf = CR in s
    s = s.replace(CR, LF)
    s = s.replace('                SetX(go, "Img_Score", shipX + SCORE_OFFSET_X);\n', '')
    s = re.sub(r'        private const float SCORE_OFFSET_X = 0f;[^\n]*\n',
               '        // 积分胶囊固定在名次徽章右侧（prefab 定位，10-22 用户：积分放名次旁边；原先跟船走挂船下）\n', s)
    return s.replace(LF, CR) if crlf else s


rw(os.path.join(CS, 'UIActvGuildRegatta.cs'), main_cs)


def fleet_cs(s):
    crlf = CR in s
    s = s.replace(CR, LF)
    a = ('                : LocalizationMgr.Format("TXT_GuildRegatta_CaptainsNext", captains, next.CaptainNum - captains, next.Stage);\n')
    if 'FitTextSingleLine(mTFWTextCaptains' not in s:
        s = s.replace(a, a + '            UIHelper.FitTextSingleLine(mTFWTextCaptains, 23, 16);   // 10-22 德语超长：单行缩字\n')
    b = ('                LocalizationMgr.Get($"TXT_GuildRegatta_ShipStage{show}"));\n')
    if 'FitTextSingleLine(mTFWTextShipLv' not in s:
        s = s.replace(b, b + '            UIHelper.FitTextSingleLine(mTFWTextShipLv, 23, 14);   // 10-22 德语「Lv.3 · Rumpf-Ausbau」超框：单行缩字\n')
    return s.replace(LF, CR) if crlf else s


rw(os.path.join(CS, 'UIActvGuildRegattaFleet.cs'), fleet_cs)
