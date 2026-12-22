# LastWar原CDN包抹版本需显式UnityPy版本回退

- 日期：2026-11-19
- 现象：UnityPy报UnityVersionFallbackError
- 根因：原包UnityFS版本0.0.0，未沿用旧接管文档2019.4.41f1解析设置
- 处理：保留原字节，显式设置UnityPy.config.FALLBACK_UNITY_VERSION为原播放器2019.4.41f1后解析
- 状态：已修正
