# 行军动作子任务接管

结论：两款已交可播放的原动作诊断 GIF；当前不满足“游戏内完整展示”验收，不得以此标全量完成。

实际改动：仅修改获分配的 `sample_original_march_clips.py`、`render_original_march_walk.py`、`measure_march_visible_bounds.py`；新增 `march_motion_scene_audit.py`、`march_motion_time_audit.py`、`march_motion_build_gifs.py`、`march_motion_verify_json_ids.py`。产物仅本目录及 D盘 `dark_war_survival/march_motion`。未动图库 / 主索引 / 发布文件，未运行 Unity Editor、未占真机。

验证：战鹰18帧600ms，警车12帧400ms，512×512；GIF 每10ms解码像素时间轴与源量化帧一致；原源30fps，Blender动作范围0..18 / 0..12；原贴图存在，全部帧顶点有限且真实变化；全帧接触表已目视，未见车轮/部件脱离、主体无裁切。警车端点差0.000798。源、GIF、版本与 CAB / PathID 见[动作资源与验证](动作资源与验证.json)。

关键根因与修复：①glTF导入器辅助Icosphere污染bounds，现只计原蒙皮网格；②导入前必须设30fps，frame0才是源0秒；③保留骨骼枢轴应用局部姿态增量，禁止传播带平移的逐骨校正；④GIF合并相同保持帧应验证时间轴。

网页精度修正：64位 clip/root PathID 已改十进制字符串，8份规范输出严格 JSON reload + JS 安全数值检查通过；与源 Python int64 逐字一致，并复核原 prefab / clip bundle 与 GIF SHA，见[校验记录](JSON精度与一致性校验.json)。原始 Unity 类型树中的 Infinity 切线不改写、不进网页；原始快照 SHA 保留在校验记录。

未决：战鹰原源旋翼首尾约85°/166°/166°相位差，原LoopTime为true，未伪造补帧。两款原游戏实际选片链路、镜头与摆放、专用Shader、粒子/车辙/烟雾/灯光未核，不是已还原游戏效果。

主对话下一步：可把两份GIF作为独立动作诊断参考，勿混进“完整游戏展示已验”；优先让真机/源码链补运行时选片和相机参数，再接配套效果并走主网页验收。AWM Editor 禁令继续执行。
