# jolt_verify Jenkins service timeout

- 日期：2026-08-31
- 现象：jolt_verify could not log in because 172.20.110.33:8901 timed out; it then displayed an old successful lastBuild.
- 根因：Jenkins shortcut service was unreachable from the current network context.
- 处理：Do not treat lastBuild as current evidence; retain fresh local ExportTable evidence and report Jenkins as not triggered.
- 状态：已修正
