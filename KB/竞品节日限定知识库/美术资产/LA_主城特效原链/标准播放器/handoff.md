# 标准原FX备用分支交接

## 最新接管（2026-11-19 03:40）

- 原客户端四主城及六特效全部实拍、接库、线上复验通过，当前可看目标已交；[方法与结果](../../LA_真机展示/原客户端续取证/原客户端实拍_方法与结果_20261119.md)。原访客正常入口绕开独立播放器缺运行依赖的问题，未构造游戏调用。
- 本目录标准模板仍是备用源码，未因此编译/运行；下面sourceReady/packageReady及SubEmitter/Wwise/Spine缺口继续有效，不写成已修复。若后续目标变成独立资源播放，再从本目录真源推进。


- **结论**：3根独立原Android源码模板、完整请求与依赖ready报告已交；**只计源码未编译，当前不运行**。
- **实际改动**：仅 `scripts/android_original_preview/aura_standard_v1/` 和本目录。标准2004/05读实际Director.duration；纯PS2007是明确8秒观察区间。原TRS/材质/PS、Gamma/WorldCamera、逐帧用槽门禁保留；独立FX不搭城堡，scope=false。
- **验证**：最小静态检查PASS；完整9包JSON及精确3根；v5原环境/镜头和用槽条件一致；Builder保留D-only/3GiB/NDK finally恢复。无Editor/手机/编译/新下载；既有冻结源未写。
- **未决**：2004四个原enabled SubEmitter ownership未核→sourceReady=false；2005/07结构sourceReady=true。全闭包2个Wwise文件未持有→三款packageReady=false。来源和文件完整名、原PS ID见原依赖ready状态.json。运行周期、Shader支持、画面完整均未验证。
- **主对话下一步**：继续原客户端与四城市主线。未取得缺包/2004SubEmitter证据前不排运行；未来先准备真正Timeline源和原包证据、容量恢复后再审/构建，纯PS8秒继续标观察区间。
