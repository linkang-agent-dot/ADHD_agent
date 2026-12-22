# 把 Git LFS 指针内容误判成远端 i18n bytes 缺 Key

- 日期：2026-08-14
- 现象：git show origin/dev_festival:en.bytes 只输出 132 字节 LFS pointer，rg 无匹配后误判远端不含 Text_Customer_Sell_Btn。
- 根因：没有先检查 cat-file size/指针格式，也没有用 LFS OID 对照本地 smudge 后的真实对象。
- 处理：二进制/LFS 文件远端内容核对先读 pointer OID+size，再在 .git/lfs object 或与相同 SHA256 的工作区文件上检索；132 字节 pointer 不能用于内容判断。
- 状态：已修正

- 再犯 2026-08-17：隔离x3-project执行git checkout-index -a -f超过300秒，并报告9个本应为LFS pointer的文件不是pointer

- 再犯 2026-08-18：git worktree add origin/dev_digkeys 在120秒被shell_command超时终止

- 再犯 2026-08-24：核对PNG的LFS指针时直接Get-Content工作区文件，工作区已被smudge为真实PNG，产生大量二进制输出。

- 再犯 2026-08-24：远端 dev_festival 有 8 月 21 日互动视频和背景提交，但凌霜 RoleF1043_104303_idle_sbs.mp4 仍是 8 月 20 日旧对象；此前向用户泛称新视频已上传。

- 再犯 2026-10-30：隔离分支PNG替换前断言工作区文件等于git show HEAD失败，未发生覆盖。

- 再犯 2026-11-17：视频SHA等于HEAD LFS oid，git diff为空但status仍标5个M，开工断言被挡

- 再犯 2026-12-02：Meteor兼容检查找不到VersionControl，稀疏工作树ProtoGen部分为LFS指针
