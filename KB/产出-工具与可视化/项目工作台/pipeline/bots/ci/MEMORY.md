# 打包修复 bot 记忆
- 2026-12-21 新建。首例：dev publish_android_dlc_m4 #193392「减包按需资源未由收集器分到 OnDemand：Fx_XmasHolyNight_Ship_Trail.prefab」= 合 master 的机器人提交 04299aa9f7f 把 tableResInfo.txt 23 行白名单删了（master 有、dev 没），恢复即可（!7933）。

- 2026-12-22 C054 #193881 M4 DLC 秒退且 trace 无明确错误时查 dlc-publish-m4-build-manifest.json 的 failed_stage 和 error_summary，infra_svn_auth 也可能是目录不可见，先核对同机成功路径。

- 2026-12-22 C055 #193930 DLC 白名单复发，!7942 标题所指 7f0c3957 仍含 23 项，实际 f3583663 相对父版删行。按 DK 集合核对父版和远端 tip，再查同 SHA 同 job，#193993 已成功。

2026-12-22 C060 C060-01 白名单守卫 #0 是监控占位，先查 master 新增时间及目标 git log -S，6374ca81 新增 Preview40 晚于 ceffd244，合入后复核 tri_guard。

2026-12-22 C060 C060-01 白名单返工需在源分支提交上用 X3_CLIENT_REPO 指向独立工作树跑 x3_dk_registry_check.py --ref 提交号，确认 Display、Path、GUID 与实体均就绪，不能只比白名单。

2026-12-22 C065 C065-01 DLC 白名单复发时 master 也可能缺同一项，按 dev 的 git log -S 和删行前父版核对，01fc5d6f 单父导表删 23 项，!7981 仅恢复这批。
