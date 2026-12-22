# Continuous CaptureConnection rejects precreated frame path

- 日期：2026-12-09
- 现象：Prior R14 grab refused an empty frames directory created during evidence setup.
- 根因：capture_ready rejects any preexisting frame directory, including empty, to prevent mixed takes.
- 处理：Use a fresh missing frames-fix1 path and retain the empty staging directory; no Play restart was necessary.
- 状态：已修正
