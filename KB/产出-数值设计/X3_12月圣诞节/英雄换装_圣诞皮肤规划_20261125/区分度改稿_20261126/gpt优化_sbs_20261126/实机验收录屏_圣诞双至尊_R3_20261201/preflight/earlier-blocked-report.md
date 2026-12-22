# 圣诞双至尊 R3 实机复验

**实机未开跑。** Draft MR !6440 的候选是 6880cde04774e62e28b1819916078b147f845660。共享 Unity 锁仍登记在 linkang-92，状态为圣诞第 1 包 ItemIcons 分页。按 R2b 的 58 文件历史清单只读复核，55 个 SHA256 相同，P8、P9、P10 三个图集与历史原像不同。因此没有接管或覆盖，也没有改写锁。

## 本轮已核实

- 六个 R3 变更文件都按提交内容核对。HeroSkinRankCard.bytes 为提交中的 785 字节原件，SHA256 是 4847cf77def983a63519c395c5c4d719365965605af03965d0064d2f447be651。
- 离线解码四行均按 float32 精确匹配。101707/08/09 为 (1.08, -34.4, 125)，104006 为 (1.119, 16.1, 32.5)。这不是 Play 中 CHeroSkinRankCard.I(...) 的读回。
- Unity 21891 与三个本地服的监听端口可见。未在他人占用期间查询 Play、MVID 或三服运行期 seen。

详见 [机器结果](r3_verify_results.json)、[候选工件](preflight/candidate-inventory.json) 与 [锁和基线](preflight/lock-and-baseline.json)。

## 未执行及恢复条件

清单 1–8 均未执行。没有生成游戏截图、Rect、按钮断言或 restoration-receipt.json。本轮未写共享工程、未重新编译、未改 MR 或远端分支。

等图集工作完成并把锁交回 leader 后，先重核 dfd304f9-fab6-43f6-bcf4-051dd7fa90fd 与 58 个在途文件。赛米拉先拍 101707 未拥有，再构造仅有 101708 的专项态，最后补齐套装拍已解锁态。
