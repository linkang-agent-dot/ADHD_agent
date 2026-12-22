# ORB knnMatch 未处理单邻居结果

- 日期：2026-09-11
- 现象：批量图标相似度检索时直接解包 m,n，遇到仅一个候选时报 ValueError
- 根因：误以为 knnMatch(k=2) 每项始终返回两个邻居
- 处理：过滤 len(pair)==2 后再做 ratio test
- 状态：已修正
