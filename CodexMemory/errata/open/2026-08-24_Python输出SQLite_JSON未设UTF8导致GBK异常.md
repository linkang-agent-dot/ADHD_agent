# Python输出SQLite JSON未设UTF8导致GBK异常

- 日期：2026-08-24
- 现象：stdin Python读取Codex SQLite后输出含不可编码字符，UnicodeEncodeError。
- 根因：未执行sys.stdout.reconfigure(encoding='utf-8', errors='replace')，违反Windows Python输出编码规则。
- 处理：后续所有可能输出中文/异常字符的Python入口先设UTF-8。
- 状态：已修正

- 再犯 2026-10-29：读取 X3 俄语 i18n 字段时，python -c 直接 print 报 UnicodeEncodeError。

- 再犯 2026-11-03：补验收源映射读取中文inspection.json时默认GBK失败。

- 再犯 2026-11-09：fr L03音轨核验silencedetect捕获日志时gbk解码异常，未生成音轨报告，原片及规范副本均不受影响。

- 再犯 2026-11-17：读取日语YouTube候选标题时控制台GBK编码报UnicodeEncodeError。

- 再犯 2026-11-19：子进程GRFal响应保存成功但外层print触发UnicodeEncodeError

- 再犯 2026-11-20：同一秒启动的SS协作ffmpeg去重与两旧根补做都写ffmpeg_hardlinks_20261120_174515.json，后者回执被前者覆盖；真实文件操作成功，stdout仍保留0.212GiB结果。

- 再犯 2026-11-22：compact只读查询exit0但Python按UTF8解析找不到stored bytes语句，验证在任何新属性修改前停下

- 再犯 2026-11-24：runpy在StringIO重定向下执行脚本出现AttributeError

- 再犯 2026-11-25：CSharp回放实际64鱼行，Python按行分类只识别63，首行带UTF8 BOM
