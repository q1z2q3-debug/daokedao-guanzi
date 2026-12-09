# -*- coding: utf-8 -*-
"""一格一推：VERSION / CHANGELOG / 构建四件套 / 门禁 / 推送。

用法：
    python3 scripts/gz_publish.py \
        --cid gz174 --ver 0.7.23 \
        --name "襄公二十四年" --duan "三不朽" \
        --slug "san-bu-xiu" --acts 62 \
        --note "要点一；要点二；要点三"

只做「机械动作」：文章（母本）与两张图必须先人工写好。
"""
import argparse
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def run(cmd, allow_fail=False):
    print("$ " + cmd)
    r = subprocess.run(cmd, shell=True, text=True)
    if r.returncode != 0 and not allow_fail:
        sys.exit("失败：%s" % cmd)
    return r.returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cid", required=True)          # gz174
    ap.add_argument("--ver", required=True)          # 0.7.23
    ap.add_argument("--name", required=True)         # 襄公二十四年
    ap.add_argument("--duan", required=True)         # 断语
    ap.add_argument("--slug", required=True)         # 义理图 slug
    ap.add_argument("--acts", required=True)         # 故事图幕数
    ap.add_argument("--note", default="")            # CHANGELOG 要点，分号分隔
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()

    num = a.cid[2:]                                   # 174
    gz = "GZ" + num

    # 0 前置校验：母本、故事图、义理图三件必须已存在
    import glob
    mother = glob.glob("book/%s-*.md" % gz)
    assert mother, "母本缺失：book/%s-*.md" % gz
    assert os.path.exists("assets/story/%sa.html" % a.cid), "故事图缺失"
    fig_glob = glob.glob("assets/fig/%sb-%s.svg" % (a.cid, a.slug))
    assert fig_glob, "义理图缺失：assets/fig/%sb-%s.svg" % (a.cid, a.slug)
    secs = open(mother[0], encoding="utf-8").read().count("\n## ")
    assert secs == 14, "节数 %d ≠ 14" % secs
    print("前置：母本 %s（14 节）／故事图／义理图 均在" % mother[0])

    # 1 VERSION
    open("VERSION", "w", encoding="utf-8").write(a.ver + "\n")

    # 2 CHANGELOG（幂等：已有同版本条目则整段替换）
    p = "CHANGELOG.md"
    s = open(p, encoding="utf-8").read()
    head = "## v%s — %s（%s）" % (a.ver, a.name, gz.upper())
    if head in s:
        i = s.index(head)
        j = s.find("\n## ", i + 1)
        s = s[:i] + (s[j + 1:] if j > 0 else "")
    pts = [x for x in a.note.split("；") if x.strip()]
    block = [head, "",
             "- 新增 **%s %s**（断语「%s」／义理图 `%s`／故事图 %s 幕）。" %
             (gz.upper(), a.name, a.duan, a.slug, a.acts)]
    for x in pts:
        block.append("- " + x.strip())
    block.append("- 故事图 v2 版式：导读格＋分幕（含对白与史源）＋时间线＋余波＋读法。")
    block.append("")
    open(p, "w", encoding="utf-8").write("\n".join(block) + "\n" + s)

    # 3 构建四件套
    run("python3 scripts/build_ascii.py")
    run("python3 scripts/build_llm_bundle.py")
    run("cp book/FULL.md docs/llms-full.txt")
    run("python3 scripts/build_book.py")
    run("python3 scripts/build_site.py")

    # 4 门禁 + 版面
    run("python3 scripts/gate.py")
    run("python3 scripts/check_layout.py %s" % a.cid)

    # 5 提交与推送
    run("git add -A")
    run('git commit -q -m "v%s %s %s（%s）"' % (a.ver, gz.upper(), a.name, a.duan), allow_fail=True)
    if not a.no_push:
        run("git push -q origin main")
    run("git log --oneline -1")
    print("完成：v%s %s。请等进行 Pages 生效（约 140 秒）后复核五类链接。" % (a.ver, gz.upper()))


if __name__ == "__main__":
    main()
