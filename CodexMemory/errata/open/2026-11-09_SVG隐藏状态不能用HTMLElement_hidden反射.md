# SVG隐藏状态不能用HTMLElement.hidden反射

- 日期：2026-11-09
- 现象：分层播放器JS状态和文本均正确，实际截图却没有对白和光圈。
- 根因：SVG g上给hidden属性赋false没有删除原有hidden HTML属性，CSS [hidden]仍强制display:none；原自动检查只看内联样式和JS状态漏检。
- 处理：改toggleAttribute真实增删hidden属性；自动检查增加SVG实际可见性，最终逐张目视桌面对白/QTE和手机截图，不以JS状态代替渲染。
- 状态：已修正

- 再犯 2026-11-17：网页动态验收脚本在390宽视口点击CSS隐藏的reset按钮导致30秒超时；此前动态播放与下载已通过。
