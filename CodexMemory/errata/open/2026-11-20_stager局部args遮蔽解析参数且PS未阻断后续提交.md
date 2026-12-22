# stager局部args遮蔽解析参数且PS未阻断后续提交

- 日期：2026-11-20
- 现象：SS编码stager for args,path覆盖argparse Namespace，断言AttributeError；同条PS命令在Python失败后仍提交了未完备输入job233838
- 根因：CLI参数对象与子进程argv局部变量同名；依赖动作未显式检查LASTEXITCODE
- 处理：已取消本人的未执行编码job，保留失败输入；循环argv改独立名称，新revision完整生成后单独工具调用提交，后续依赖命令分步运行或显式非0退出
- 状态：已修正

- 再犯 2026-11-20：MR脚本argparse加载inspect时误执行同目录取证脚本，导致AttributeError并重写取证基线
