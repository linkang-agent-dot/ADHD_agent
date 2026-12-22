#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
html_strip_text.py —— 把 HTML 产物剥成纯文本，用于「读」大 HTML。

为什么需要它：
  KB 里的交付物 HTML 按铁律都把图片内嵌成 base64（单文件可转发），体积动辄
  500KB~5MB，Read 工具直接读会超限（>256KB 报错），而真正要看的文字往往只有
  几百行。本脚本剥掉 base64 / script / style / 标签，只留文字骨架。

  与同目录 html_inline_assets.py / html_bundle_site.py 是反向操作：
  那两个是「散资源 → 单文件」，这个是「单文件 → 可读文本」。

用法：
  python html_strip_text.py <input.html>                  # 打印到 stdout
  python html_strip_text.py <input.html> -o out.txt       # 写文件（推荐）

🪤 编码坑（2026-08-07 实测踩过，脚本已内置规避）：
  Windows 下 print 到 stdout 或 shell 重定向走的是 GBK，中文会变 mojibake，
  之后 Read 工具按 UTF-8 读就是一片乱码。所以：
    - 写文件一律显式 encoding='utf-8'（-o 走这条，最稳）
    - stdout 也强制包一层 UTF-8 wrapper
  要给 Read 工具消费，优先用 -o 而不是 shell 重定向。
"""
import argparse
import html as html_mod
import io
import re
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')


def strip_html(src: str, keep_blank: bool = False) -> str:
    """HTML → 文字骨架。base64 内嵌资源折叠成 [IMG] 等占位符。"""
    s = src
    # 内嵌 data URI（图片/视频/字体）→ 占位符，这是体积的大头
    s = re.sub(r'data:image/[^"\')\s]+', '[IMG]', s)
    s = re.sub(r'data:video/[^"\')\s]+', '[VIDEO]', s)
    s = re.sub(r'data:(?:font|application)/[^"\')\s]+', '[FONT]', s)
    # 脚本与样式整段丢弃
    s = re.sub(r'<script.*?</script>', '', s, flags=re.S | re.I)
    s = re.sub(r'<style.*?</style>', '', s, flags=re.S | re.I)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    # 标签 → 换行（保住原有的行结构，便于人读）
    s = re.sub(r'<[^>]+>', '\n', s)
    s = html_mod.unescape(s)
    lines = (l.strip() for l in s.split('\n'))
    if keep_blank:
        return '\n'.join(lines)
    return '\n'.join(l for l in lines if l)


def read_source(path: str) -> str:
    """UTF-8 优先，失败回退 GBK（老产物可能是 GBK）。"""
    raw = open(path, 'rb').read()
    for enc in ('utf-8', 'gbk'):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode('utf-8', 'replace')


def main():
    ap = argparse.ArgumentParser(description='把 HTML 剥成纯文本（内嵌 base64 折叠为占位符）')
    ap.add_argument('input', help='输入 .html/.htm 路径')
    ap.add_argument('-o', '--output', help='输出 .txt 路径（UTF-8）；不给则打印到 stdout')
    ap.add_argument('--keep-blank', action='store_true', help='保留空行')
    args = ap.parse_args()

    text = strip_html(read_source(args.input), keep_blank=args.keep_blank)

    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(text)
        print(f'OK -> {args.output}  ({len(text.splitlines())} 行, {len(text)} 字)')
    else:
        print(text)


if __name__ == '__main__':
    main()
