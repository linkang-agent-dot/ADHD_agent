# v3：以现役实机截图为底做 EDIT（外框/结构保留，只换内容），每版两张底图各出一个候选
import json, datetime, secrets, os, time, sys
TASKS_DIR = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'x3-media', 'state', 'tasks')
KB = os.path.join('C:' + os.sep, 'ADHD_agent', 'KB', '产出-本地化与美术', 'X3', '节日黑金皮肤礼包_20261031')
O = os.path.join(KB, '界面效果图_v3')
X = os.path.join('C:' + os.sep, 'Users', 'linkang', 'Pictures', 'X3验收')
SCENE = os.path.join(KB, '手办场景_关键帧_v1', 'Honey_figurine_blackgold_scene.png')
COMMON = ("Do NOT add any element that is not described. Keep ALL Chinese text exactly as written, legible, no other text. "
  "NO painterly look, crisp mobile-game UI, same rendering quality as the screenshot. Remove the FPS counter and any GM/debug labels. ")
POP = ("This is an EDIT of the FIRST attached image (a real in-game popup of this game), NOT a new design. "
  "Reproduce its popup EXACTLY: the cream parchment scroll frame with gold corner ornaments, the brown title plate at the top, the round close button at the top-right, "
  "the beige reward strip, the long purchase button at the bottom, the dimmed game screen behind the popup, the same proportions and layout. "
  "CHANGE ONLY THE CONTENT: "
  "(1) the big character picture area at the top is replaced by the SECOND attached image (a blonde cheerleader figurine in a black-and-gold outfit on a wooden base in a ship cabin) - it is a video frame, keep it faithful and framed exactly where the old picture was; "
  "(2) the title plate reads 黑金至尊特惠礼包; under the picture the name line reads 黑金染色皮肤·拉拉队长·哈妮; "
  "(3) the red percentage stamp is replaced by a small gold label reading 染色 with black text (not a discount sticker); "
  "(4) a small gold header 额外加赠 above the reward strip, and the strip shows exactly THREE item slots labelled 黑金鉴赏证, 藏品宝箱×N, 养成资源×N; "
  "(5) the purchase button reads $49.99, with a small time capsule 6D 23:59:59 near the title; "
  "(6) REMOVE any remaining-purchase-count line. "
  "Only small black-and-gold accents inside the content area (thin gold trim on the picture frame and slots); do NOT recolour the parchment frame, title plate or button into black. ")
TAB = ("This is an EDIT of the FIRST attached image (a real in-game festival activity page of this game), NOT a new design. "
  "Reproduce its page frame EXACTLY: the top resource bar, the top-left title with the clock time capsule and one description line, the gold-bordered content card style, the bottom return button and the bottom tab bar style, the same proportions. "
  "CHANGE ONLY THE CONTENT: "
  "(1) the page title reads 黑金至尊特惠礼包, the time capsule reads 6D 23:59:59, the description line reads 限时7天，购买即得黑金染色皮肤，额外加赠黑金鉴赏证！; "
  "(2) the main content area becomes ONE large tall framed card showing the SECOND attached image (a blonde cheerleader figurine in black-and-gold outfit on a wooden base in a ship cabin) - a video frame, keep it faithful, it must take most of the page and must NOT be covered; "
  "(3) a small gold label 染色 at the card's top-left corner and a small pill button 预览皮肤 near the card's bottom-right; "
  "(4) along the LEFT inner edge of the card, a SLIM VERTICAL strip with header 额外加赠 and THREE small stacked item slots labelled 黑金鉴赏证 / 宝箱×N / 养成×N - small, not covering the figurine; "
  "(5) under the card one long gold purchase button reading $49.99; NO remaining-purchase-count text; "
  "(6) the bottom tab bar shows tabs 集卡册 / 鉴赏家手册 / 黑金礼包 / 每日礼包, with 黑金礼包 selected; "
  "(7) re-theme the page backdrop to a dark black-and-gold luxury hall (Black Friday), keeping the game's warm cartoon rendering; the card frame keeps the screenshot's gold frame style. ")
JOBS = [
 ('弹窗版_W4底', os.path.join(X, 'X3-9月周年庆', '周年录屏', 'WEEK4-皮肤礼包.png'), POP),
 ('弹窗版_W2底', os.path.join(X, 'X3-9月周年庆', '周年录屏', 'WEEK2-皮肤礼包.png'), POP),
 ('页签版_万圣预购底', os.path.join(X, 'X3-10月万圣节', '预购礼包.png'), TAB),
 ('页签版_周年拜访底', os.path.join(X, 'X3-9月周年庆', '周年录屏', '新周年门头拜访礼包.png'), TAB),
]
ids = []
for name, base, body in JOBS:
    tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
    t = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "ui_reskin",
      "user_prompt": f"黑金皮肤礼包 v3 {name}：以现役 X3 界面截图为底做 EDIT，外框/结构保留，只换内容；去掉剩余购买次数",
      "goal": "做出来要像 X3 现役礼包界面的同一套东西（外框、标题牌、按钮、页签栏都照现役），只是内容换成黑金哈妮礼包",
      "params": {"model": "gpt", "aspect_ratio": "9:16", "reference_images": [base, SCENE], "output_dir": O,
        "output_filename": f"{name}_v3", "postprocess": "none", "prompt": body + COMMON,
        "notes": "实底整张界面图：禁跑 remove_background / verify_transparency。只提交一次，提交后立刻把完整 grfal task_id 写进 params._grfal_task_id；未完成就回 TASK_DONE <id> pending_poll <grfal_task_id>。临时文件放 scratchpad 下以 task_id 命名的子目录。"},
      "started_at": None, "finished_at": None, "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
      "error": None, "retry_count": 0, "created_by": "main-agent"}
    json.dump(t, open(os.path.join(TASKS_DIR, tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ids.append(tid); time.sleep(1.2)
print(' '.join(ids))
