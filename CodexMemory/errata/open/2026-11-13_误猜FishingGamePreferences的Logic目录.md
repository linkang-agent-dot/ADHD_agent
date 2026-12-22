# 误猜FishingGamePreferences的Logic目录

- 日期：2026-11-13
- 现象：在未验证Logic/Activity目录搜索类，目录不存在
- 根因：由namespace Logic推物理目录，未先按文件名缩圈
- 处理：只在已验证Scripts根用rg --files定位Fishing文件，后续不猜namespace物理路径
- 状态：已修正

- 再犯 2026-11-13：rg TFWCore/Script/Localization不存在
