#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""篇目总表：以底本目録为唯一口径，出
  1) book/卷表.md     —— 全篇表（含亡、阙、待写）
  2) book/chapters.json —— 章目（待写者 state=待写，供站点跳过）
  3) docs/mulu.html   —— 站内篇目总表（进度可查，未写者标「待写」）

口径：底本 KR3c0001（四部丛刊本，二十四卷）卷首目録，凡八十六篇。
底本明记「亡」「闕」者照记，不虚补、不隐去。

用法：python3 scripts/build_mulu.py [--write]
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK, DOCS = os.path.join(ROOT, "book"), os.path.join(ROOT, "docs")
SITE = "https://q1z2q3-debug.github.io/daokedao-guanzi"
VER = open(os.path.join(ROOT, "VERSION"), encoding="utf-8").read().strip()

# 底本目録八十六篇（照录底本，异体字一仍其旧）
NAMES = """牧民 形势 权修 立政 乘马 七法 版法 幼官 幼官图 五辅 宙合 枢言 八观 法禁
重令 法法 兵法 大匡 中匡 小匡 王言 霸形 霸言 问 谋失 戒 地图 参患 制分 君臣上
君臣下 小称 四称 正言 侈靡 心术上 心术下 白心 水地 四时 五行 势 正 九变 任法
明法 正世 治国 内业 封禅 小问 七臣七主 禁藏 入国 九守 桓公问 度地 地员 弟子职
言昭 修身 问霸 牧民解 形势解 立政九败解 版法解 明法解 臣乘马 乘马数 问乘马
事语 海王 国蓄 山国轨 山权数 山至数 地数 揆度 国准 轻重甲 轻重乙 轻重丙
轻重丁 轻重戊 轻重己 轻重庚""".split()
assert len(NAMES) == 86, len(NAMES)

# 底本卷界：第 N 篇所属卷
JEND = {1: 5, 2: 7, 3: 10, 4: 12, 5: 15, 6: 17, 7: 18, 8: 21, 9: 25, 10: 30, 11: 34,
        12: 35, 13: 38, 14: 41, 15: 48, 16: 51, 17: 53, 18: 57, 19: 63, 20: 64,
        21: 70, 22: 76, 23: 80, 24: 86}

def juan_of(n):
    for j, end in JEND.items():
        if n <= end:
            return j
    return 24

# 底本明记亡、阙之篇（依卷十九、卷二十四、卷十一原注）
WANG = {"王言", "谋失", "言昭", "修身", "问霸", "牧民解", "轻重庚"}
QUE = {"正言"}
# 底本仅存篇题、正文佚而不著「亡」字者（问乘马七十、轻重丙八十二）
CUN = {"问乘马", "轻重丙"}
# 元篇亡而后人补者：正文非管子本文，单列「补」
BU = {"封禅"}

# 待写篇的预定号（与前批编号表一致）
PLAN = {27: "GZ036", 28: "GZ037", 29: "GZ038", 31: "GZ039", 32: "GZ040", 33: "GZ041",
        35: "GZ042", 37: "GZ043", 40: "GZ044", 41: "GZ045", 42: "GZ046", 43: "GZ047",
        44: "GZ048", 64: "GZ059", 65: "GZ060", 66: "GZ061", 67: "GZ062",
        78: "GZ071", 79: "GZ072", 81: "GZ073", 82: "GZ074", 83: "GZ075",
        84: "GZ076", 85: "GZ077", 50: "GZ079", 70: "GZ080"}

TI = {"牧民": "论说", "形势": "论说", "权修": "论说", "立政": "制度", "乘马": "制度",
      "七法": "论说", "版法": "论说", "幼官": "制度", "幼官图": "制度", "五辅": "论说",
      "宙合": "论说", "枢言": "论说", "八观": "论说", "法禁": "论说", "重令": "论说",
      "法法": "论说", "兵法": "制度", "大匡": "故事", "中匡": "故事", "小匡": "故事",
      "霸形": "故事", "霸言": "论说", "问": "故事", "戒": "故事", "地图": "制度",
      "参患": "制度", "制分": "制度", "君臣上": "论说", "君臣下": "论说", "小称": "论说",
      "四称": "论说", "侈靡": "论说", "心术上": "论说", "心术下": "论说", "白心": "论说",
      "水地": "论说", "四时": "制度", "五行": "制度", "势": "论说", "正": "论说",
      "九变": "论说", "任法": "论说", "明法": "论说", "正世": "论说", "治国": "论说",
      "内业": "论说", "封禅": "故事", "小问": "故事", "七臣七主": "论说", "禁藏": "制度",
      "入国": "制度", "九守": "论说", "桓公问": "故事", "度地": "制度", "地员": "制度",
      "弟子职": "制度", "形势解": "解", "立政九败解": "解", "版法解": "解", "明法解": "解",
      "臣乘马": "轻重", "乘马数": "轻重", "问乘马": "轻重", "事语": "轻重",
      "海王": "轻重", "国蓄": "轻重", "山国轨": "轻重", "山权数": "轻重",
      "山至数": "轻重", "地数": "轻重", "揆度": "轻重", "国准": "轻重",
      "轻重甲": "轻重", "轻重乙": "轻重", "轻重丙": "轻重", "轻重丁": "轻重",
      "轻重戊": "轻重", "轻重己": "轻重", "轻重庚": "轻重"}


def pages():
    """已有页：编号 → (页题卷, 篇)"""
    out = {}
    for p in sorted(glob.glob(os.path.join(BOOK, "GZ*.md"))):
        b = os.path.basename(p)[:-3]
        cid, rest = b.split("-", 1)
        juan, name = rest.split("·", 1)
        out[cid] = (juan, name)
    return out


def main():
    have = pages()
    by_name = {}
    for cid, (juan, name) in have.items():
        by_name.setdefault(name, []).append(cid)
    # 小匡重出：旧号 GZ012 为正，GZ033 另存
    rows, misses = [], []
    for i, name in enumerate(NAMES, 1):
        j = juan_of(i)
        key = "七主七臣" if name == "七臣七主" else name
        cid = ""
        if key in by_name:
            cid = sorted(by_name[key])[0]
        elif i in PLAN:
            cid = PLAN[i]
        if name in WANG:
            state = "亡"
        elif name in QUE:
            state = "阙"
        elif name in CUN:
            state = "存目"
        elif name in BU:
            state = "补" if cid and cid in have else "待写"
        elif cid and cid in have:
            state = "已成"
        else:
            state = "待写"
            misses.append((i, name))
        rows.append(dict(no=i, juan=j, name=name, cid=cid, ti=TI.get(name, "论说"), state=state))

    n_all = len(rows)
    n_wang = sum(1 for r in rows if r['state'] == '亡')
    n_que = sum(1 for r in rows if r['state'] == '阙')
    n_done = sum(1 for r in rows if r['state'] == '已成')
    n_bu = sum(1 for r in rows if r['state'] == '补')
    n_cun = sum(1 for r in rows if r['state'] == '存目')
    n_todo = sum(1 for r in rows if r['state'] == '待写')
    print("底本 %d 篇：可读 %d（已成 %d＋补 %d）、存目 %d、亡 %d、阙 %d、待写 %d"
          % (n_all, n_done + n_bu, n_done, n_bu, n_cun, n_wang, n_que, n_todo))

    if "--write" not in sys.argv:
        for r in rows:
            if r['state'] == '待写':
                print("  待写", r['no'], r['name'], r['cid'])
        return 0

    # 1 卷表.md
    L = ["# 篇目表", "",
         "口径：底本汉籍 KR3c0001《管子》卷首目録，二十四卷八十六篇（四部丛刊本，含房玄龄注）。",
         "底本明记「亡」者记亡、「闕」者记阙，不虚补；《封禅》元篇亡而以司马迁《封禅书》补者记「补」。",
         "",
         "| 编号 | 底本卷 | 篇 | 篇第 | 体 | 状态 | 备注 |",
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        note = ""
        if r['name'] == "小匡" and r['cid'] == "GZ012":
            note = "旧页页题作「卷三·小匡」；GZ033 同篇重出，另存 book/_dup/"
        elif r['name'] == "七臣七主" and r['cid'] == "GZ022":
            note = "旧页页题作「卷五·七主七臣」"
        elif r['state'] == "亡":
            note = "底本原注明记「亡」"
        elif r['state'] == "阙":
            note = "底本原注「短語八（闕）」，无正文"
        elif r['state'] == "补":
            note = "底本：「元篇亡，今以司馬遷封禪書所載管子言補之」"
        elif r['state'] == "存目":
            note = "底本仅存篇题，正文佚；页内记阙，不补经文"
        L.append("| %s | 卷%s | %s | 第%s | %s | %s | %s |" %
                 (r['cid'] or "—", CN[r['juan']], r['name'], cn_num(r['no']), r['ti'], r['state'], note))
    L += ["", "合计：底本 %d 篇＝可读 %d（已成 %d＋补 %d）＋存目 %d＋亡 %d＋阙 %d＋待写 %d。"
          % (n_all, n_done + n_bu, n_done, n_bu, n_cun, n_wang, n_que, n_todo), ""]
    open(os.path.join(BOOK, "卷表.md"), "w", encoding="utf-8").write("\n".join(L))

    # 2 chapters.json（已有着保留原字段，只补全与状态）
    old = json.load(open(os.path.join(BOOK, "chapters.json"), encoding="utf-8"))
    oldmap = {c['id']: c for c in old['chapters']}
    chs = []
    for r in rows:
        if not r['cid']:
            continue
        c = oldmap.get(r['cid'], {})
        c.update({
            "id": r['cid'], "公": "卷" + CN[r['juan']], "公序": r['juan'],
            "篇": r['name'], "篇序": r['no'], "章": 1,
            "章题": "卷%s·%s" % (CN[r['juan']], r['name']),
            "page": "ch/%s.html" % r['cid'].lower(),
            "体": r['ti'], "state": r['state'] if r['state'] in ("已成", "补") else r['state'],
        })
        chs.append(c)
    json.dump({"book": "管子", "count": len(chs), "chapters": chs},
              open(os.path.join(BOOK, "chapters.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

    # 3 docs/mulu.html
    css = open(os.path.join(ROOT, "scripts/_style.css"), encoding="utf-8").read()
    tr = []
    for r in rows:
        mark = {"已成": "", "补": ' class="bu"', "待写": ' class="todo"',
                "存目": ' class="cun"', "亡": ' class="wang"', "阙": ' class="wang"'}.get(r['state'], "")
        link = ('<a href="ch/%s.html">%s</a>' % (r['cid'].lower(), r['name'])
                if r['state'] in ("已成", "补", "存目") else r['name'])
        tr.append('<tr%s><td>%s</td><td>卷%s</td><td>%s</td><td>%d</td><td>%s</td><td>%s</td></tr>'
                  % (mark, r['cid'] or "—", CN[r['juan']], link, r['no'], r['ti'], r['state']))
    html = ('<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>篇目总表｜润泽说 道可道之管子</title><style>%s</style></head><body>'
            '<div class="wrap"><h1 class="ch">篇目总表</h1>'
            '<p>口径：底本 KR3c0001《管子》卷首目録，二十四卷八十六篇。'
            '底本明记「亡」「闕」者照记；《封禅》元篇亡而以《史记·封禅书》补者记「补」。</p>'
            '<p class="meta">底本 %d 篇　·　可读 %d（已成 %d＋补 %d）　·　存目 %d　·　亡 %d　·　阙 %d　·　待写 %d　·　v%s</p>'
            '<table><tr><th>编号</th><th>卷</th><th>篇</th><th>篇第</th><th>体</th><th>状态</th></tr>%s</table>'
            '<p><a href="index.html">← 目录</a>　<a href="book.html">卷首</a></p>'
            '</div><style>.todo td{color:#8a8378}.bu td{color:#994433}.wang td{color:#a8a29a}'
            'table{border-collapse:collapse;width:100%%;font-size:14px}'
            'td,th{padding:6px 10px 6px 0;border-bottom:1px solid #E7E0D4;text-align:left}</style>'
            '</body></html>' % (css, n_all, n_done + n_bu, n_done, n_bu, n_cun, n_wang, n_que, n_todo, VER, "".join(tr)))
    os.makedirs(DOCS, exist_ok=True)
    open(os.path.join(DOCS, "mulu.html"), "w", encoding="utf-8").write(html)
    print("已写 book/卷表.md、book/chapters.json、docs/mulu.html")
    return 0


def cn_num(n):
    d = "〇一二三四五六七八九"
    if n <= 10:
        return "十" if n == 10 else d[n]
    if n < 20:
        return "十" + d[n % 10]
    if n % 10 == 0:
        return d[n // 10] + "十"
    return d[n // 10] + "十" + d[n % 10]


CN = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九", 10: "十",
      11: "十一", 12: "十二", 13: "十三", 14: "十四", 15: "十五", 16: "十六", 17: "十七",
      18: "十八", 19: "十九", 20: "二十", 21: "二十一", 22: "二十二", 23: "二十三", 24: "二十四"}

if __name__ == "__main__":
    sys.exit(main())
