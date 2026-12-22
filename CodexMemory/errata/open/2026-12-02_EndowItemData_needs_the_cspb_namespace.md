# EndowItemData needs the cspb namespace

- 日期：2026-12-02
- 现象：Full candidate CSC reported CS0246 when the reward data type was declared explicitly.
- 根因：EndowHelper lives in GameCommon.Endow, but generated EndowItemData lives in cspb.
- 处理：Import cspb in the new explicit consumers and rerun full differential CSC before publishing.
- 状态：已修正
