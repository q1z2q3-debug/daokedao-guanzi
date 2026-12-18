#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单篇字节预估：与 build_site.py 同用 pandoc，去标签去空白计 UTF-8 字节（不含图内联，故偏保守）。

用法：python3 scripts/check_page.py book/GZ025-*.md [more...]
判据：≥6000 B 为读本课页闸门（建议 ≥6200 B）。
"""
import re
import subprocess
import sys

def conv(md_path):
    return subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--no-highlight", md_path],
                          capture_output=True, text=True, check=True).stdout

def main():
    for p in sys.argv[1:]:
        h = conv(p)
        x = re.sub(r"<[^>]+>", "", h)
        n = len(re.sub(r"\s+", "", x).encode())
        print(f"{p}\t{n}\t{'OK' if n >= 6000 else 'SHORT'}")

if __name__ == "__main__":
    sys.exit(main())
