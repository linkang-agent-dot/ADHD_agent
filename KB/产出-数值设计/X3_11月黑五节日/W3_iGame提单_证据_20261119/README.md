# W3提单准备 · 接管入口

交付入口为上级 `交接_W3_iGame提单清单_20261119.md` 及同名HTML。当前leader=linkang-25。本轮仅只读查询与10张dry-run，未提交iGame、未删东西、未改配置仓。不要沿用W2的真提交授权。

原8项补漏独立航海P4通行证102276，形成9张主清单；现役排期另有运营控制的抢购101051，列为第10张预演、待运营确认。只老虎机103791为ac1/rk1，82服一组；其余ac0/rk0。全部AO PreviewTime空，payload预告期0；抢购每天的售卖场次不等于预告期。

新源核验：master b566f8ddc2c5、df fcccf1a78728 均已含103017日包25币/大奖125币、105609奖励8/1币。dev和audit-2026-11-18仍旧内容；正式服必须在W3开前加载后续新配置，不能只报audit已发布。dry-run只传AO编号，不能锁定运行时配置版本。

机器证据：source_snapshot.json为远端SHA/82服/查询时间；orders_all.json保存1000单全量；configuration_verification.json追AO→组件→Pack→Reward；plan_validations.json及逐AO日志为10次正式skill dry-run结果，reports逐单留痕；render_validation.json为最终和隔离HTML渲染验收。最终截图已目视核对。

复跑脚本见交付清单第6节。所有脚本无POST提交入口；prepare_w3.py调用官方工具时始终传--dry-run。真提交前必须取得新授权并重新查重/筛服。本轮确认的配置来源不等于线上已部署或资源已发包。
