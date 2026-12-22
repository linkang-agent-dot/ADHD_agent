# Inspect native prefab component type before reusing a sibling image

- 日期：2026-12-09
- 现象：P06 reused the FullBg node and selected TFWImage although its prefab uses UnityEngine.UI.Image
- 根因：Top-level BG has TFWImage, but FullBg is separately serialized under the standard Unity UI Image GUID
- 处理：Check the serialized GUID against exact .meta and select the shared Image type for the new P06 binding. Recompile only after leaving PlayMode
- 状态：已修正
