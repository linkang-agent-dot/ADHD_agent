# PowerShell stdin Python Chinese path encoding

- 日期：2026-11-09
- 现象：Python stdin Chinese literal created a garbled ledger directory; fallback memory path also stale
- 根因：Windows pipeline encoding and unverified Codex memory mirror path
- 处理：Copy candidates to unicode-escaped canonical ledger path; read shared Claude source when Codex mirror missing
- 状态：已修正
