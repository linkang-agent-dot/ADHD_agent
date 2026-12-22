"""远航赛弹窗录屏用：把测试配置（远航赛 7 表 + i18n/cn）临时喂进本地 4 份 ProtoGen，录完 restore 逐字节还原。
用法：python regatta_local_feed.py feed | restore | check
另：主仓 4 个 .cs 也在这里备份/拷入/还原。"""
import hashlib, json, os, shutil, sys

ST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stage_test")
BK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup_main")
X = r"C:\x3-project"
TARGETS = [X + r"\client\Assets\Res\Config\ProtoGen",
           X + r"\server\GameServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen",
           X + r"\server\MapServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen",
           X + r"\server\CenterServer\bin\Debug\net8.0\Assets\Res\Config\ProtoGen"]
FILES = ["ActvGuildRegatta.bytes", "ActvGuildRegattaActive.bytes", "ActvGuildRegattaLeague.bytes", "ActvGuildRegattaNode.bytes",
         "ActvGuildRegattaPass.bytes", "ActvGuildRegattaShip.bytes", "ActvGuildRegattaTask.bytes", "i18n\\cn.bytes", "AllTableDataMd5.txt"]
CS = ["client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegatta.cs",
      "client/Assets/Scripts/UI/ActvGuildRegatta/UIActvGuildRegattaBoard.cs",
      "client/Assets/Scripts/CSSharedHotfix/Common/Utils/GuildRegattaUtils.cs"]
WT = r"C:\x3p-wt-regatta-ui"


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def feed():
    assert not os.path.exists(BK), "backup exists; restore first"
    os.makedirs(BK)
    log = {}
    for ti, t in enumerate(TARGETS):
        for f in FILES:
            src = os.path.join(t, f)
            dst = os.path.join(BK, "t%d" % ti, f)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            log["t%d/%s" % (ti, f)] = md5(src)
        man = os.path.join(t, "AllTableDataMd5.txt")
        lines = open(man, encoding="utf-8").read().split("\n")
        for f in FILES[:-1]:
            shutil.copyfile(os.path.join(ST, f), os.path.join(t, f))
            new = md5(os.path.join(t, f))
            hit = [i for i, l in enumerate(lines) if l.split(" : ")[0] == f]
            assert len(hit) == 1, (t, f)
            lines[hit[0]] = "%s : %s" % (f, new)
        open(man, "w", encoding="utf-8", newline="").write("\n".join(lines))
    for c in CS:
        src = os.path.join(X, c)
        dst = os.path.join(BK, "cs", c)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        log["cs/" + c] = md5(src)
        shutil.copyfile(os.path.join(WT, c), src)
    json.dump(log, open(os.path.join(BK, "orig_md5.json"), "w"), indent=1)
    print("fed; backup", BK)


def restore():
    log = json.load(open(os.path.join(BK, "orig_md5.json")))
    for ti, t in enumerate(TARGETS):
        for f in FILES:
            shutil.copy2(os.path.join(BK, "t%d" % ti, f), os.path.join(t, f))
            assert md5(os.path.join(t, f)) == log["t%d/%s" % (ti, f)]
    for c in CS:
        shutil.copy2(os.path.join(BK, "cs", c), os.path.join(X, c))
        assert md5(os.path.join(X, c)) == log["cs/" + c]
    shutil.move(BK, BK + "_restored")
    print("restored byte-identical")


def check():
    for ti, t in enumerate(TARGETS):
        print(t, [md5(os.path.join(t, f)) == md5(os.path.join(ST, f)) for f in FILES[:-1]])
    for c in CS:
        print(c, md5(os.path.join(X, c)) == md5(os.path.join(WT, c)))


{"feed": feed, "restore": restore, "check": check}[sys.argv[1]]()
