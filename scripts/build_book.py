#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建《润泽说 道可道之管子》卷首页与站首页。

源：book/*.md（前言、序、体例、篇目表）；篇文件 book/CJ###-*.md（有则并入目录）
产出：docs/book.html（封面·扉页·前言·序·体例·篇目表）、docs/index.html（目录入口）
用法：python3 scripts/build_book.py
"""
from datetime import date
import glob
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import daokedao_book as kit  # noqa: E402

SITE = "https://q1z2q3-debug.github.io/daokedao-guanzi"
REPO = "https://github.com/q1z2q3-debug/daokedao-guanzi"
VER = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()
def _build_date():
    try:
        return subprocess.check_output(['git', 'log', '-1', '--format=%cd', '--date=short'],
                                       text=True).strip() or date.today().isoformat()
    except Exception:
        return date.today().isoformat()


DATE = _build_date()


def _apk_info():
    cands = sorted(glob.glob(os.path.join(ROOT, "dist", "daokedao-guanzi-*.apk")),
                   key=lambda p: [int(x) for x in os.path.basename(p).split("-v")[1].split(".apk")[0].split(".")])
    if not cands:
        return "daokedao-guanzi.apk", "—", "—"
    p = cands[-1]
    mb = os.path.getsize(p) / 1048576.0
    import hashlib
    sha = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    return os.path.basename(p), ("%.1f MB" % mb), sha[:8]


APK_NAME, APK_SIZE, APK_SHA = _apk_info()
CSS = open(os.path.join(ROOT, "scripts/_style.css"), encoding="utf-8").read()
CSS += "\n.wrap table.t{width:100%;table-layout:fixed}\n.wrap table.t td,.wrap table.t th{word-break:break-word}\n"
book = os.path.join(ROOT, "book")
docs = os.path.join(ROOT, "docs")


def md2html(path):
    return subprocess.run(["pandoc", "-f", "markdown", "-t", "html5", "--no-highlight", path],
                          capture_output=True, text=True, check=True).stdout


COVER = kit.cover(
    title="管子",
    sub="二十四卷 · 八十六篇读本",
    tag="二 十 四 卷 · 八 十 六 篇",
    seal="仲",
    gatha_first=("仓廪实", "而知礼节"),
    gatha_second=("四维不张", "国乃灭亡"),
    meta=["底本　黎翔凤《管子校注》（参校郭沫若《管子集校》）",
          "参校　颜昌峣《管子校释》、戴望《管子校正》，并《史记》《国语》《韩非子》互见之文",
          "体例　二十四卷 · 一篇一课 · 六层十节 · 双图双版", "v" + VER + " · 二〇二六"],
)

FRONTIS = kit.frontis(
    title="润泽说 道可道之管子",
    sub="二十四卷 · 八十六篇读本",
    lines=[
        ("底本", "《管子》，依黎翔凤《管子校注》，底本互校四部丛刊本（汉籍 KR3c0001，含房玄龄注），异文入校勘"),
        ("参校", "郭沫若《管子集校》、颜昌峣《管子校释》、戴望《管子校正》；《史记·管晏列传》《国语·齐语》《韩非子》《吕氏春秋》互见之文（异文不改原文）"),
        ("体例", "二十四卷、一篇一课、一篇一号（GZ 编号）；每课六层十节：解题、原文、注、疏、分寸、今日读法、与今日何干、校勘、存疑、断语；图一「事象图」（按体分论式／策式／故事三体，只取史传实有之事）、图二「义理图」（手写 SVG，一句断语压底）"),
        ("篇次", "底本卷首目録八十六篇：卷首目録明记「亡」者七（王言、谋失、言昭、修身、问霸、牧民解、轻重庚）、「阙」者一（正言）、《封禅》元篇亡而以《史记·封禅书》补者一；可读七十六篇（另有存目二篇：问乘马、轻重丙，底本仅存篇题），课页七十八张，逐篇列于篇目表"),
        ("图", "图一待图位（本轮不生图，页内留 story 占位与 .ph 待图说明）；图二义理图由 scripts/gen_gz_fig.py 程序出图，纸墨五色，一图一义"),
        ("版本", "v%s · 二〇二六" % VER),
    ],
)

SECTIONS = [("前言", "前言-读管子之前.md"), ("序", "序-为什么读管子.md"),
            ("体例", "体例.md"), ("篇目表", "卷表.md"),
            ("卷末小结 · 卷一 经言", "卷末小结-卷一.md"),
            ("卷末小结 · 卷二 外言", "卷末小结-卷二.md"),
            ("卷末小结 · 卷三 内言", "卷末小结-卷三.md"),
            ("卷末小结 · 卷四 短语·区言", "卷末小结-卷四.md"),
            ("卷末小结 · 卷五 明法·内业·轻重（并全书终）", "卷末小结-卷五.md")]

body = []
for name, fn in SECTIONS:
    p = os.path.join(book, fn)
    if os.path.exists(p):
        body.append('<section class="ch" id="%s">%s</section>' % (name, md2html(p)))

TPL = open(os.path.join(ROOT, "scripts/_shell_book.html"), encoding="utf-8").read()
SHELL = (TPL.replace("__COVER__", COVER).replace("__FRONTIS__", FRONTIS)
            .replace("__BODY__", "\n".join(body))
            .replace("__VER__", VER).replace("__DATE__", DATE)
            .replace("__APK__", APK_NAME).replace("__APKSZ__", APK_SIZE))
os.makedirs(docs, exist_ok=True)
open(os.path.join(docs, "book.html"), "w", encoding="utf-8").write(SHELL)

d = json.load(open(os.path.join(book, "chapters.json"), encoding="utf-8"))
done = sum(1 for c in d["chapters"] if glob.glob(os.path.join(book, c["id"] + "-*.md")))
total = len(d["chapters"])

groups = []
for c in d["chapters"]:
    if not glob.glob(os.path.join(book, c["id"] + "-*.md")):
        continue
    if not groups or groups[-1][0] != c["公"]:
        groups.append((c["公"], []))
    groups[-1][1].append(c)
grp_html = "".join(
    '<h3>%s</h3><ul class="list">%s</ul>' % (
        g, "".join('<li><a href="%s">%s　%s</a></li>'
                   % (c["page"], c["id"], c["章题"]) for c in cs))
    for g, cs in groups) or '<ul class="list"><li class="todo">正文尚未开笔。</li></ul>'

INDEX = """<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>润泽说 道可道之管子</title>
<style>%s</style>
</head>
<body>
<div class="bar"><div></div><div><span class="bname">润 泽 说 · 道 可 道 之 管 子</span></div></div>
<div class="wrap">
<h1 class="ch">润泽说 道可道之管子</h1>
<p>《管子》底本卷首目録八十六篇，明记「亡」者七、「阙」者一，《封禅》元篇亡而后人以《史记·封禅书》补之；可读七十六篇，另存目二篇（问乘马、轻重丙，底本仅存篇题），课页七十八张。底本为四部丛刊本（汉籍 KR3c0001，含房玄龄注），分二十四卷：经言、外言、内言、短语、区言、杂篇、管子解、轻重八组，文体各异——经言立纲，外言陈目，内言记事，短语说理，区言明法，杂篇杂治，管子解逐句释经，轻重言通商准平之术。此本一篇一课、一篇一号，每课六层十节（解题、原文、注、疏、分寸、今日读法、与今日何干、校勘、存疑、断语），图一待图位、图二出义理图；底本明记亡阙者不虚补，篇目表内逐篇标「已成／待写／补／亡／阙」。</p>
<p><a href="mulu.html">▸ 篇目总表（应有篇数 · 已成 · 待写 · 亡阙，进度可查）</a>　<a href="book.html">▸ 进入卷首（封面 · 扉页 · 前言 · 序 · 体例 · 篇目表）</a></p>
<p class="t">已成 %d 章 / 共 %d 章　·　v%s</p>
<!-- apk-dl:start -->
<div class="apk-dl"><p><a class="apk-btn" href="dl/__APK__">下载安卓安装包（APK）↓　__APKSZ__</a></p>
<p class="note">零权限、断网可读，含全书全文与双图；校验值见 <a href="dl/SHA256SUMS.txt">SHA256SUMS</a>（SHA-256 __APKSHA__…）。</p></div>
<!-- apk-dl:end -->
<h2>已成章目</h2>
%s
<div class="foot"><div>润泽说 道可道之管子　v%s　（%s）</div>
<div><a href="mulu.html">篇目表</a><a href="book.html">卷首</a><a href="%s">GitHub</a></div></div>
</div>
</body>
</html>
""" % (CSS, done, total, VER, grp_html, VER, DATE, REPO)

INDEX = (INDEX.replace("__APK__", APK_NAME).replace("__APKSZ__", APK_SIZE)
         .replace("__APKSHA__", APK_SHA))
open(os.path.join(docs, "index.html"), "w", encoding="utf-8").write(INDEX)
open(os.path.join(docs, "robots.txt"), "w", encoding="utf-8").write(
    "User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n" % SITE)
print("book.html / index.html 已出，已成 %d/%d 章" % (done, total))
