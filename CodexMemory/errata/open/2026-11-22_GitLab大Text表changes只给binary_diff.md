# GitLab大Text表changes只给binary diff

- 日期：2026-11-22
- 现象：回读MR6021时按unified文本diff断言单格失败，API将65MB Text.tsv只返回Binary files differ
- 根因：未先识别大文件binary diff形态便解析加减行
- 处理：保留API单文件与exact head SHA证据，结合相同SHA本地Git逐格比较证明RU单格，不下载全表、不假称API给了文本diff
- 状态：已修正
