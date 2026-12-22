---
name: gui-implementation-sop
description: Apply the shared implementation and acceptance workflow when building or fixing GUI layouts, UI text, shared navigation or interface interactions in Unity, web or native apps. Use for actual interface changes; pure discussion and read-only reviews do not need an implementation evidence ledger.
---

Read `C:/ADHD_agent/KB/方法论/GUI开发与验收SOP.md` before GUI implementation. It is the single source for this workflow; use the current project's design system and existing components for visual values.

- Inspect layout ownership, parent chain, constraints and text/data bindings before writing layout values. Reuse validated cases first. Record real inspection output, not a filled checklist without observations.
- Batch related changes and automation calls. Verify all affected views and shared-component states in one review round; do not make the user find each error.
- Use `C:/ADHD_agent/KB/方法论/tools/gui_sop.py` to begin a task evidence ledger, check inspection before layout edits, and check fresh runtime evidence before completion. The hook supplies the session ID; if auto-detection missed the task, begin it manually.
- For interaction delivery, perform real actions and continuous recording where required. Keep compilation, runtime, recording and merge status separate. Continue authorized work after progress updates; report a concrete external blocker when work truly cannot advance.
- Evidence validation checks files, freshness, coverage and source fingerprints; it cannot replace visual judgment or prove a business assertion by itself.
