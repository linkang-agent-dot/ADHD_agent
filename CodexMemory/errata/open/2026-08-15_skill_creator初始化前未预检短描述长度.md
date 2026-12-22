# skill-creator初始化前未预检短描述长度

- 日期：2026-08-15
- 任务：创建视频关键帧路由Skill
- 现象：init_skill.py已创建目录和SKILL.md后，因short_description仅22字符而退出，留下半初始化目录。
- 根因：调用前只凭目测，没有按openai_yaml要求机械校验short_description必须25到64字符。
- 处理：保留已生成的SKILL.md，不做破坏性清理；补齐内容后用generate_openai_yaml.py生成agents/openai.yaml。今后init前先统计三个interface字段长度。
- 状态：已修正

- 再犯 2026-08-17：init_skill.py 已创建技能目录和 SKILL.md 后，因 short_description 只有24字符而退出，目录处于部分初始化状态。
