# v4：额外加赠格子去掉文字，只留图标；EDIT 式，其余不动
import json, datetime, secrets, os, time
TASKS_DIR = os.path.join(os.path.expanduser('~'), '.claude', 'skills', 'x3-media', 'state', 'tasks')
KB = os.path.join('C:' + os.sep, 'ADHD_agent', 'KB', '产出-本地化与美术', 'X3', '节日黑金皮肤礼包_20261031')
O = os.path.join(KB, '界面效果图_v4')
JOBS = [
 ('页签版_v4', os.path.join(KB, '界面效果图_v2', '页签版_效果图_AIreskin_v2b_去购买次数.png'),
  'the slim vertical 额外加赠 strip on the left: keep the header 额外加赠 and the three item icons in their frames, but DELETE every text label under or beside the three item icons'),
 ('弹窗版_v4', os.path.join(KB, '界面效果图_v3', '弹窗版_W4底_v3.png'),
  'the 额外加赠 reward strip: keep the header 额外加赠 and the three item icons in their frames, but DELETE every text label under or beside the three item icons'),
]
ids = []
for name, src, change in JOBS:
    prompt = ("This is an EDIT of the attached image, NOT a new illustration. Reproduce the attached image EXACTLY - every frame, panel, button, title, the figurine scene, "
      "all colours, positions, sizes and the rendering quality, and all other Chinese text exactly as it is. "
      f"CHANGE EXACTLY ONE THING - in {change}; the item frames stay the same size and position, only the text is gone (fill with the frame background). "
      "Do NOT add any new object or text.")
    tid = datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-' + secrets.token_hex(2)
    t = {"schema_version": 1, "task_id": tid, "status": "pending", "type": "general",
      "user_prompt": f"黑金皮肤礼包 {name}：额外加赠只列图标、不写商品文字，其余不动",
      "goal": "和底图逐处一致，只是额外加赠的三个道具格下面没有文字",
      "params": {"model": "gpt", "aspect_ratio": "9:16", "reference_images": [src], "output_dir": O,
        "output_filename": name, "postprocess": "none", "prompt": prompt,
        "notes": "EDIT 式图生图，实底：禁跑 remove_background / verify_transparency。只提交一次，提交后立刻把完整 grfal task_id 写进 params._grfal_task_id；未完成就回 TASK_DONE <id> pending_poll <grfal_task_id>。临时文件放 scratchpad 下以 task_id 命名的子目录。"},
      "started_at": None, "finished_at": None, "result": {"saved_to": [], "candidates": [], "history_lines_appended": 0, "backend": None},
      "error": None, "retry_count": 0, "created_by": "main-agent"}
    json.dump(t, open(os.path.join(TASKS_DIR, tid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ids.append(tid); time.sleep(1.2)
print(' '.join(ids))
