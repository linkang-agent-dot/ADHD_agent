# -*- coding: utf-8 -*-
"""x3_constcfg_add_field.py -- 给生成的 ConstCfg.cs 补一个新字段（照现有同型字段的四处样板）

背景：gdconfig 的 `ConstConfig__ConstCfg.tsv` 加一行后，服务端/客户端引用
`CConstCfg.Instance.<新字段>` 会 **编不过**（CS1061）——那个属性是导表生成的。
官方生成器 `TableProtoGen.exe --only_gen` 需要 env.json 那整套环境，直接跑会抛异常；
新 ActvType 手册明确允许「照现有生成物样式手写补齐」（Unity/TableProtoGen 下次重跑会覆盖，形状一致即无害）。

生成文件 `client/Assets/Scripts/CSShared/Common/Cfg/CfgProtos/ConstCfg.cs` 里每个
repeated 字段有 **四处**，本脚本按「参照字段」逐处克隆：
  ① 属性声明 `public IReadOnlyList<int> X { get; }`
  ② ctor(reader) 里的 `using var __tmpX = ListPool<int>.Get(out var tmpX);`
  ③ switch 的 `case <tag>:` 整块（tag = (proto field 号 << 3) | 2）
  ④ 末尾 `X = tmpX.ToArray();`

用法：
  python x3_constcfg_add_field.py --file <ConstCfg.cs> --ref-field MealCarrotFragCompose \
      --ref-tag 5546 --new-field ActivityBoundGiftPackTypes --new-tag 5554 --desc "中文注释"
  # 新 tag 自己算：proto 里看新字段的 field 号 N -> tag = (N<<3)|2
  # 实战案例：field 693(tag 5546) 当参照，补 field 694 -> tag 5554

补完必须 `dotnet build` GameServer.Hotfix / CenterServer.Hotfix / MapServer.Hotfix 三工程 0 error。
☠ 只补这里不够：`CConstCfg` 编在 **core GameServer.dll**（CSSharedCommon 链到 GameServer），
   本地服验证要连 core dll 一起换，详见 memory reference_x3_local_server_truth。
"""
import argparse
import io
import os
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', required=True)
    ap.add_argument('--ref-field', required=True, help='参照字段名（同类型、已存在）')
    ap.add_argument('--ref-tag', required=True, type=int)
    ap.add_argument('--new-field', required=True)
    ap.add_argument('--new-tag', required=True, type=int)
    ap.add_argument('--desc', default='')
    a = ap.parse_args()

    OLD, NEW = a.ref_field, a.new_field
    txt = io.open(a.file, encoding='utf-8', newline='').read()
    if NEW in txt:
        print('[SKIP] 已存在:', NEW)
        return 0

    lines = txt.split('\n')
    out = []
    done = {'prop': 0, 'pool': 0, 'case': 0, 'assign': 0}
    i = 0
    while i < len(lines):
        l = lines[i]
        out.append(l)

        if l.strip() == 'public IReadOnlyList<int> %s { get; }' % OLD:
            out += ['',
                    '        /// <summary>',
                    '        /// %s' % a.desc,
                    '        /// </summary>',
                    '        public IReadOnlyList<int> %s { get; }' % NEW]
            done['prop'] += 1

        elif l.strip() == 'using var __tmp%s = ListPool<int>.Get(out var tmp%s);' % (OLD, OLD):
            out += ['',
                    '            using var __tmp%s = ListPool<int>.Get(out var tmp%s);' % (NEW, NEW)]
            done['pool'] += 1

        elif l.strip() == 'case %d:' % a.ref_tag:
            blk = []
            j = i
            while True:
                blk.append(lines[j])
                if lines[j].strip() == 'break;':
                    break
                j += 1
            out += lines[i + 1:j + 1]
            out += [x.replace('case %d:' % a.ref_tag, 'case %d:' % a.new_tag)
                     .replace('tmp%s' % OLD, 'tmp%s' % NEW) for x in blk]
            done['case'] += 1
            i = j + 1
            continue

        elif l.strip() == '%s = tmp%s.ToArray();' % (OLD, OLD):
            out += ['',
                    '            %s = tmp%s.ToArray();' % (NEW, NEW)]
            done['assign'] += 1

        i += 1

    if not all(v == 1 for v in done.values()):
        print('[FAIL] 四处没都命中（参照字段名/tag 对不上？）:', done)
        return 1

    tmp = a.file + '.tmp'
    io.open(tmp, 'w', encoding='utf-8', newline='').write('\n'.join(out))
    os.replace(tmp, a.file)
    print('[OK] %s 四处已补: %s' % (NEW, done))
    return 0


if __name__ == '__main__':
    sys.exit(main())
