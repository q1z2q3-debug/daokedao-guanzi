#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""断语查重：同库之内，断语不得复用同句式，不得近似重复。

查法：
  1. 精确重复（去标点空白后全同）；
  2. 近似重复（字符二元组 Jaccard ≥ 0.55）；
  3. 同头（首四字相同）或同尾（末四字相同）且同长——即「同一句话换个词」的套路腔。

用法：python3 scripts/check_duan.py [--all]
退出码：0 干净；1 有问题。
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAT = re.compile(r'^#+[^\n]*断语[^\n]*$', re.M)


def duan(path):
    t = open(path, encoding='utf-8').read()
    m = list(PAT.finditer(t))
    if not m:
        return ''
    s = t[m[-1].end():]
    s = re.split(r'\n#{1,6}\s', s)[0]
    s = re.sub(r'\{\{.*?\}\}', '', s)
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'^.*待图位.*$', '', s, flags=re.M)
    return s.strip()


def norm(s):
    return re.sub(r'[\s，。、；：！？“”‘’（）《》〈〉·—…]', '', s)


def grams(s):
    return {s[i:i + 2] for i in range(len(s) - 1)}


def main():
    rows = []
    for p in sorted(glob.glob(os.path.join(ROOT, 'book', '*.md'))):
        b = os.path.basename(p)
        if b in ('FULL.md',) or b.startswith('_'):
            continue
        d = duan(p)
        if d:
            rows.append((b[:6], b, d, norm(d)))
    bad = []
    seen = {}
    for cid, b, d, n in rows:
        if n in seen:
            bad.append('重复：%s 与 %s 断语完全相同' % (cid, seen[n]))
        else:
            seen[n] = cid
    for i in range(len(rows)):
        for j in range(i + 1, len(rows)):
            a, b = rows[i], rows[j]
            ga, gb = grams(a[3]), grams(b[3])
            if not ga or not gb:
                continue
            jac = len(ga & gb) / len(ga | gb)
            if jac >= 0.55:
                bad.append('近似：%s 与 %s（Jaccard %.2f）' % (a[0], b[0], jac))
            elif a[3][:4] == b[3][:4] and abs(len(a[3]) - len(b[3])) <= 4:
                bad.append('同头：%s 与 %s（首四字皆「%s」）' % (a[0], b[0], a[3][:4]))
            elif a[3][-4:] == b[3][-4:] and abs(len(a[3]) - len(b[3])) <= 3:
                bad.append('同尾：%s 与 %s（末四字皆「%s」）' % (a[0], b[0], a[3][-4:]))
    print('断语 %d 条，问题 %d 条' % (len(rows), len(bad)))
    for x in bad:
        print('  ' + x)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
