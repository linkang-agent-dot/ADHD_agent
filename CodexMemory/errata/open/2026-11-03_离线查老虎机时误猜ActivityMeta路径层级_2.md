# 离线查老虎机时误猜ActivityMeta路径层级

- 日期：2026-11-03
- 现象：本轮另误猜FunctionConst.cs和Actv/UIItemTemplate.cs，均不存在；后者实际枚举已输出Warehouse路径仍用了猜测路径。
- 根因：路径枚举后没有直接复用输出，再次按类名拼目录。
- 处理：立即改用枚举得到的FunctionUnlockMeta.Gm.cs、Warehouse/UIItemTemplate.cs；最终所有实际运行和还原文件均取自精确manifest并核SHA，无应用源改动。
- 状态：已修正
