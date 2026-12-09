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
    sub="管子二十六篇 · 五卷读本",
    tag="五 卷 · 二 十 四 篇",
    seal="鞅",
    gatha_first=("不法古", "不修今"),
    gatha_second=("国之所以兴者", "农战也"),
    meta=["底本　蒋礼鸿《管子锥指》", "参校　严万里校本、高亨《管子注译》、陈启天《管子校释》",
          "体例　五卷二十四格 · 一篇为格 · 每格十四节 · 双图双版", "v" + VER + " · 二〇二六"],
)

FRONTIS = kit.frontis(
    title="润泽说 道可道之管子",
    sub="管子二十六篇 · 五卷读本",
    lines=[
        ("底本", "《管子》，依蒋礼鸿《管子锥指》，参校严万里校本、高亨《管子注译》"),
        ("参校", "《史记·管子列传》《韩非子》《吕氏春秋》《战国策》互见之文（异文入校勘，不改原文）"),
        ("体例", "五卷二十四格、一篇为一格（GZ编号即今本篇第，第十六刑约、第二十一御盗两篇亡佚，不列格）；每格十四节：章旨、原文、校勘与句读、字义、今译、篇旨与结构、义理四论与反证、管学之辨、名物与制度、时代之问、跨典、真伪与晚出、双卡、少年读"),
        ("篇次", "GZ001–GZ026，五卷：卷一 更法垦令（更法、垦令、农战、去强）；卷二 说民算地开塞（说民、算地、开塞）；卷三 壹言错法（壹言、错法、战法、立本）；卷四 兵守靳令修权（兵守、靳令、修权）；卷五 徕民以下（徕民、赏刑、画策、境内、弱民、外内、君臣、禁使、慎法、定分）"),
        ("图", "图一按体分三种：论说篇用「论式图」、农战与徕民等策论用「策式图」、更法与画策等述事用「故事图」（单文件 HTML，只取史传实有之事）；图二「义理图」手写 SVG（一句断语压底）；一图一体，不混用"),
        ("版本", "v%s · 二〇二六" % VER),
    ],
)

SECTIONS = [("前言", "前言-读管子之前.md"), ("序", "序-为什么读管子.md"),
            ("体例", "体例.md"), ("篇目表", "卷表.md"),
            ("卷末小结 · 卷一 更法垦令", "卷末小结-卷一.md"),
            ("卷末小结 · 卷二 说民算地开塞", "卷末小结-卷二.md"),
            ("卷末小结 · 卷三 壹言错法", "卷末小结-卷三.md"),
            ("卷末小结 · 卷四 兵守靳令修权", "卷末小结-卷四.md"),
            ("卷末小结 · 卷五 徕民以下（并全书终）", "卷末小结-卷五.md")]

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
<p>《管子》今本七十六篇，托名管仲而实为齐国稷下学派的「书匣」：经言、外言、内言、短语、区言、杂篇、轻重七组，文体各异。此本采「八组选格」体例，合五卷二十四格——经言取纲（牧民至七法）、外言取目（五辅至重令）、内言取事（大匡至戒）、短语区言取理（君臣上至任法）、轻重取术（明法至轻重甲）；每格十四节，义理四论各设反证，「真伪与晚出」一节逐篇交代，卷各有小结，末附终卷说明收十九题。</p>
<p><a href="book.html">▸ 进入卷首（封面 · 扉页 · 前言 · 序 · 体例 · 篇目表）</a></p>
<p class="t">已成 %d 章 / 共 %d 章　·　v%s</p>
<!-- apk-dl:start -->
<div class="apk-dl"><p><a class="apk-btn" href="dl/__APK__">下载安卓安装包（APK）↓　__APKSZ__</a></p>
<p class="note">零权限、断网可读，含全书全文与双图；校验值见 <a href="dl/SHA256SUMS.txt">SHA256SUMS</a>（SHA-256 __APKSHA__…）。</p></div>
<!-- apk-dl:end -->
<h2>已成章目</h2>
%s
<div class="foot"><div>润泽说 道可道之管子　v%s　（%s）</div>
<div><a href="book.html">卷首</a><a href="%s">GitHub</a></div></div>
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
