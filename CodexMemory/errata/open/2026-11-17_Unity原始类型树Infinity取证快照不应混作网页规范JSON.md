# Unity原始类型树Infinity取证快照不应混作网页规范JSON

- 日期：2026-11-17
- 现象：对原始AnimationClip类型树快照严格JSON重载时遇到原生曲线Infinity切线；本轮8份规范交付JSON已通过
- 根因：验证器把保留原始Unity取证语义的Python-readable快照也按网页出口JSON处理
- 处理：原始快照只读保留字节及SHA，Python读取后仅提取ID核对；网页交付仍allow_nan=False并严格reload，禁止将原始Infinity快照送入浏览器
- 状态：已修正

- 再犯 2026-11-20：10022新挂原管理器审计含length Infinity，Python默认json.dumps产出浏览器JSON.parse拒绝的元数据，本地验收拦下，未发布。
