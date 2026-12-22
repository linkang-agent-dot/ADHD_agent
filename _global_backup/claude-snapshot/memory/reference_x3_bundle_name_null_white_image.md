---
name: reference_x3_bundle_name_null_white_image
description: X3 真机图片空白/日志 "bundleName is Null <path>" 的两类根因、真机判法与修法（Editor 永远看不出来）
metadata:
  type: reference
---
**现象**：真机（非 Editor）图片白/空，日志 `Error: bundleName is Null <assetPath>`（`com.tfw.resources/Runtime/ResourceMgr.cs` LoadSprite）。Editor 走 LocalAsset 直读文件，永远复现不了。

**真机判法**：DebugUtils feval（见 [[reference_x3_beta_server_logs_logcli]] 同类直连法）调 `TFW.ResourceManagement.BundleManager.GetBundleName("<path>")`，null = 该图不在任何已知 bundle。批量对一个目录跑，再按「引用方式 × 目录标记 × 新增日期」分组找规律。

**A 类：代码写死路径加载、无 prefab/DK 引用 ⇒ 打包收集器收不到**
- 扫描：`KB\方法论\tools\x3_uncollected_image_scan.py --ref origin/qa`（注意 png 以外的 jpg 也要扫，挖孔就漏过一张 jpg）。
- 修：登记进 `client/Assets/GameMainLogicEditor/Build/AssetBundleCollect/Tools/Tools.cs` 的 `PathLoadedAssetFiles`（单文件）/`PathLoadedAssetFolders`（整目录），TypeKey 随便起；Editor 反射调 `Tools.CollectPathLoadedAssets` 可验证收到。正规替代=注册 DK(exportCode:1) 改走 DisplayKeyConfig 常量（动自动生成文件，易冲突）。需重新出包/资源热更才生效。

**C 类：图在包里，但放在 DOWNLOAD（按需下载）标记目录（如 `Spirits/ActivityImg_Download/`）且是新加的**
- 机制：DOWNLOAD 源 `installBundles:0, autoLoad:0`，运行时它的 asset→bundle 映射**只来自启动时从服务器拉的远端清单**（Boot.Res.cs PullManifest UpdateOnDemand），包内 ondemand 清单客户端不读。远端清单版本落后于包 ⇒ 新图全 null，老图正常。
- 判据：同目录「老图 OK、某日期后新增的纯 DK 图全 null、被 prefab 引用的 INSTALL 图 OK」；真机看 `BundleSourceMgr.Remote/Local` 里 ondemand 源 version。
- 修：不是改代码/重出包，而是让该环境远端 ondemand 清单版本 ≥ 包版本（跑对应分支 `x3_android_res_bundle` 或发版同学指版本）——影响同环境所有客户端，必须用户拍板。一登录就要显示的图（HUD/入口图标）别放 DOWNLOAD 目录。
- 2026-09-23 实例：海妖新图 15 张 + 挖孔 HUD 入口图标，见 [[project_x3_digkeys_porting]]。
