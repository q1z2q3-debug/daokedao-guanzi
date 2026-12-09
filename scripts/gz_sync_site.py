# -*- coding: utf-8 -*-
"""总站同步一格：ver / chars / extra 末条，三处正则精确替换，避并发写冲突。

用法：
    python3 scripts/gz_sync_site.py --ver v0.7.23 \
        --chars-num 126.9 --xiang 24 \
        --entry "襄公卷 GZ174 二十四年（三不朽）" --cid gz174
"""
import argparse
import os
import re
import subprocess
import sys

SITE = "/home/user/Doubao/chats/38450693190946306/runze-daokedao"
os.chdir(SITE)


def run(cmd, allow_fail=False):
    print("$ " + cmd)
    r = subprocess.run(cmd, shell=True, text=True)
    if r.returncode != 0 and not allow_fail:
        sys.exit("失败：%s" % cmd)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ver", required=True)
    ap.add_argument("--chars-num", required=True, help="如 126.9")
    ap.add_argument("--xiang", required=True, help="本年所属公之第几年，如 24")
    ap.add_argument("--entry", required=True, help="extra 末条标题")
    ap.add_argument("--cid", required=True)
    ap.add_argument("--tail", default="襄 31 + 昭 32 年，附九卷末小结", help="chars 括号内分卷说明")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()
    # 硬校验：chars-num 只收纯数字，防误传整串导致重复
    if not re.fullmatch(r"\d+\.\d", a.chars_num):
        sys.exit("--chars-num 只传纯数字，如 223.9（勿传整串括号说明）")

    # 并发安全：先清锁、同步远端、软重置
    run("rm -f .git/index.lock", allow_fail=True)
    run("git fetch -q origin main")
    run("git reset -q --soft origin/main")

    p = "build.py"
    s = open(p, encoding="utf-8").read()

    # 1 ver
    s, n1 = re.subn(r'ver="v?0\.7\.\d+"', 'ver="v%s"' % a.ver, s, count=1)
    assert n1 == 1, "ver 未替换"

    # 2 chars（连同括号内分卷说明一起换）
    pat = r'"\d+\.\d 万字（隐 11[^"]*）"'
    new = '"%s 万字（隐 11 + 桓 18 + 庄 32 + 闵 2 + 僖 33 + 文 18 + 宣 18 + 成 18 全卷 + %s）"' % (a.chars_num, a.tail)
    if "定" not in a.tail:
        mid = "襄 31 + 昭 32 + 定 15 全卷 + "
        new = new.replace("成 18 全卷 + ", "成 18 全卷 + " + mid, 1)
    s, n2 = re.subn(pat, new, s, count=1)
    assert n2 == 1, "chars 未替换"
    # 兜底：若替换后仍残留「） 万字（…）」重复尾，收紧为一处
    while re.search(r"（[^（）]*定 \d+ 年[^（）]*） 万字（隐 11[^（）]*）", s):
        s = re.sub(r"（([^（）]*定 \d+ 年[^（）]*）) 万字（隐 11[^（）]*）", r"（\1", s, count=1)

    # 3 extra 末条：在管子题串最后一条后追加，保留旧条
    pat3 = r'ch/gz\d+\.html"\)\]'
    ms = list(re.finditer(pat3, s))
    assert ms, "未找到 extra 末条"
    if ('ch/%s.html' % a.cid) in s:
        print("extra 已含 %s，跳过追加" % a.cid)
    else:
        m = ms[-1]
        br = m.end() - 1            # 指向 ]
        ins = ',\n               ("%s", "https://q1z2q3-debug.github.io/daokedao-guanzi/ch/%s.html")' % (a.entry, a.cid)
        s = s[:br] + ins + s[br:]

    open(p, "w", encoding="utf-8").write(s)
    print("替换：ver=%s chars=%s 万字 襄 %s 年 末条=%s" % (a.ver, a.chars_num, a.xiang, a.cid))

    run("python3 build.py")
    run("git add -A")
    run('git commit -q -m "%s 管子 GZ%s %s"' % (a.ver, a.cid[2:], a.entry.split("（")[0]), allow_fail=True)
    if not a.no_push:
        run("git push -q origin main")
    run("git log --oneline -1")


if __name__ == "__main__":
    main()
