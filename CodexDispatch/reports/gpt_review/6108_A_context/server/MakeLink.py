import os
import sys

"""
说明：link_config是软连接对应的配置字典，默认是路径是在server目录
其中value对应的是被指向的路径，key是软连接路径，
比如MapServer/Map:../client/Assets/Scripts/Map,这里面的key是MapServer/Map，代表要在MapServer目录创建名为map的软连接，指向../client/Assets/Scripts/Map这个路径
"""
link_config = {
    # 公共库代码
    "ServerCommon/Common": "../client/Assets/TFWCore/Script/Common",
    "ServerCommon/cspb/FrameworkProtos": "../client/Assets/TFWConfig/FrameworkProtos",
    "Libs/TfwProtobuf/Protobuf/protobuf-net": "../client/Packages/com.tfw.protobuf@1.0.1/Protobuf/protobuf-net",
    # Play公共逻辑代码
    "GameServer/cspb/Protos":"../client/Assets/Scripts/Protos",
    "GameServer/CSSharedCommon":"../client/Assets/Scripts/CSShared/Common",
    "GameServer/CSSharedGame":"../client/Assets/Scripts/CSShared/Game",
    "GameServer.Hotfix/CSSharedCommonHotfix":"../client/Assets/Scripts/CSSharedHotfix/Common",
    "GameServer.Hotfix/CSSharedGameHotfix":"../client/Assets/Scripts/CSSharedHotfix/Game",

    # Map公共逻辑代码
    "MapServer/cspb/Protos":"../client/Assets/Scripts/Protos",
    "MapServer/CSSharedCommon":"../client/Assets/Scripts/CSShared/Common",
    "MapServer/CSSharedMap":"../client/Assets/Scripts/CSShared/Map",
    "MapServer.Hotfix/CSSharedCommonHotfix":"../client/Assets/Scripts/CSSharedHotfix/Common",
    "MapServer.Hotfix/CSSharedMapHotfix":"../client/Assets/Scripts/CSSharedHotfix/Map",

    # Center公共逻辑代码
    "CenterServer/cspb/Protos":"../client/Assets/Scripts/Protos",
    "CenterServer/CSSharedCommon":"../client/Assets/Scripts/CSShared/Common",
    "CenterServer/CSSharedCenter":"../client/Assets/Scripts/CSShared/Center",
    "CenterServer.Hotfix/CSSharedCommonHotfix":"../client/Assets/Scripts/CSSharedHotfix/Common",
    "CenterServer.Hotfix/CSSharedCenterHotfix":"../client/Assets/Scripts/CSSharedHotfix/Center",

    # 公共资源
    "Resource/Assets/Res/MapCommon":"../client/Assets/Res/MapCommon",
    "Resource/Assets/Res/Config/ProtoGen":"../client/Assets/Res/Config/ProtoGen",
}

def MakeLink():
    """逐条建链，返回失败清单 [(key, 原因)]。单条失败不影响其余条目。"""
    server_dir = os.path.dirname(os.path.abspath(__file__))
    failures = []
    for k, v in link_config.items():
        link = os.path.normpath(os.path.join(server_dir, k))
        target = os.path.normpath(os.path.join(server_dir, v))
        try:
            if not os.path.exists(target):
                failures.append((k, f"指向的 client 路径不存在：{target}（镜像构建时请检查 .dockerignore 的 !client/... 白名单）"))
                continue

            if os.path.islink(link):
                if os.path.normcase(os.path.realpath(link)) == os.path.normcase(os.path.realpath(target)):
                    continue
                os.remove(link)
            elif os.path.isdir(link):
                # 不自动删：可能是 MakeCopy 的复制副本，也可能有开发者自己的文件
                failures.append((
                    k,
                    f"server 侧已是真实目录，未自动删除。"
                    f"`git ls-files server/{k}` 有输出 = 被误入库，git rm -r --cached server/{k} 并提交后删掉该目录；"
                    f"无输出 = 多半是 MakeCopy 的复制副本，python MakeCopy.py del 后重跑，或继续用 make copy_link",
                ))
                continue
            elif os.path.exists(link):
                os.remove(link)

            dir_path = os.path.dirname(link)
            if not os.path.exists(dir_path):
                os.makedirs(dir_path)
            os.symlink(target, link)
        except OSError as e:
            reason = str(e)
            if getattr(e, "winerror", None) == 1314:
                reason += "（无建链权限：用管理员终端、开启 Windows 开发者模式，或改用 make-links.bat 自动提权）"
            failures.append((k, reason))
    return failures


if __name__ == "__main__":
    failures = MakeLink()
    if failures:
        print(f"@@@建链失败 {len(failures)} 条（共 {len(link_config)} 条）：")
        for k, reason in failures:
            print(f"  {k}: {reason}")
        sys.exit(1)
