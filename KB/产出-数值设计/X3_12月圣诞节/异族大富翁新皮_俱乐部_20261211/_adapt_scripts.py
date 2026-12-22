"""一次性：把 11-30 的轮询/审核脚本复制件改成本批路径（.claude 版 x3-media、本批两款皮）。"""
from pathlib import Path
R = Path(__file__).parent
BS = chr(92)
S_OLD = "Path(r'C:" + BS + "Users" + BS + "linkang" + BS + ".agents" + BS + "skills" + BS + "x3-media')"
T_OLD = "Path(r'C:" + BS + "Users" + BS + "linkang" + BS + ".agents" + BS + "skills" + BS + "x3-media" + BS + "state" + BS + "tasks')"
S_NEW = "Path('C:/Users/linkang/.claude/skills/x3-media')"
T_NEW = "Path('C:/Users/linkang/.claude/skills/x3-media/state/tasks')"
for f in ['poll_dyn.py', 'poll_fill.py', 'review_raw.py', 'review_face.py', 'fix_task_paths.py']:
    s = (R / ('_orig_' + f)).read_text(encoding='utf-8')
    s = s.replace(T_OLD, T_NEW).replace(S_OLD, S_NEW)
    assert '.agents' not in s, f
    if f == 'poll_fill.py':
        s = s.replace("saved.append(str(dst)); cands.append({'url': u, 'local_path': str(dst)})",
                      "saved.append(dst.as_posix()); cands.append({'url': u, 'local_path': dst.as_posix()})")
        assert 'as_posix' in s
    if f == 'review_face.py':
        s = s.replace("FACE_S = {'101706': (400, 110, 620, 330), '104006': (430, 110, 650, 330)}",
                      "FACE_S = {'102803': (430, 120, 650, 340), '103407': (450, 130, 670, 350)}")
        s = s.replace("HERO = {'101706': '1017', '104006': '1040', '101707': '1017', '101708': '1017', '101709': '1017', '104007': '1040', '104008': '1040', '104009': '1040'}",
                      "HERO = {'102803': '1028', '103407': '1034'}")
        assert '102803' in s
    (R / f).write_text(s, encoding='utf-8')
print('ok')
