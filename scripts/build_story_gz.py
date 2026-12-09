# -*- coding: utf-8 -*-
"""故事图 v2 生成器：导读四格 + 分幕（场景/对白/后果/史源）+ 一线 + 余波 + 读法。
用法：python3 scripts/build_story_gz.py            # 生成 DATA 里全部
      python3 scripts/build_story_gz.py gz012a     # 只生成一张
"""
import os, sys, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS = """html,body{margin:0;padding:0;background:#F7F4EE;color:#3A322A;
 font-family:"Noto Serif SC","Songti SC","Source Han Serif SC",serif;-webkit-font-smoothing:antialiased}
.page{max-width:880px;margin:0 auto;padding:42px 40px 52px;box-sizing:border-box}
.head{border-bottom:1px solid #DCD5C8;padding-bottom:16px}
.kicker{font-size:11.5px;letter-spacing:.26em;color:#9A4B2A}
h1{font-size:27px;margin:10px 0 6px;letter-spacing:.06em;font-weight:600}
.sub{font-size:13px;color:#7C6D5C;letter-spacing:.04em;line-height:1.7}
.meta{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:#E4DCCD;border:1px solid #E4DCCD;margin:20px 0 26px}
.meta div{background:#FBF8F1;padding:11px 13px}
.meta b{display:block;font-size:10.5px;letter-spacing:.2em;color:#9A4B2A;font-weight:500;margin-bottom:5px}
.meta span{font-size:12.5px;color:#3A322A;line-height:1.6}
.act{position:relative;border:1px solid #E2D9C8;background:#FBF8F1;padding:20px 22px 18px;margin:0 0 18px}
.act:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:#C9BFAC}
.act-hd{display:flex;align-items:baseline;gap:12px;border-bottom:1px dashed #E2D9C8;padding-bottom:10px;margin-bottom:12px}
.no{font-size:11px;letter-spacing:.16em;color:#9A4B2A;border:1px solid #D9B39C;padding:2px 7px;white-space:nowrap}
.act-hd h2{font-size:15.5px;margin:0;letter-spacing:.04em;font-weight:600;flex:1}
.when{font-size:11.5px;color:#8A7E6D;letter-spacing:.04em;white-space:nowrap}
.scene p{font-size:15px;line-height:1.98;margin:0 0 9px;text-align:justify;text-justify:inter-ideograph}
.dlg{margin:12px 0 4px;padding:0 0 0 14px;border-left:2px solid #C9BFAC}
.dlg .who{display:block;font-size:11.5px;letter-spacing:.1em;color:#9A4B2A;margin-bottom:3px}
.dlg .say{font-size:14.5px;line-height:1.85;color:#41382F;display:block}
.act.has-dlg .dlg{border-left-color:#D9B39C}
.step{margin:12px 0 4px;border:1px solid #E4DCCD;background:#F7F2E8}
.step div{padding:9px 13px;border-bottom:1px solid #EDE6DA;font-size:13.5px;line-height:1.8;color:#4A4038}
.step div:last-child{border-bottom:none}
.step em{font-style:normal;color:#9A4B2A;margin-right:10px;letter-spacing:.08em}
.effect{margin:14px 0 0;padding:9px 13px;background:#F2ECE0;font-size:13px;line-height:1.8;color:#5A4C3D}
.effect b{color:#9A4B2A;font-weight:600;letter-spacing:.08em;margin-right:8px}
.src{margin:11px 0 0;font-size:12px;line-height:1.8;color:#8A7E6D}
.src b{color:#6B6155;font-weight:600;letter-spacing:.08em;margin-right:8px}
.tl{margin:30px 0 26px;padding:0 6px}
.tl-h{font-size:11.5px;letter-spacing:.2em;color:#9A4B2A;margin-bottom:14px}
.tl-track{position:relative;display:flex;justify-content:space-between;padding-top:14px}
.tl-track:before{content:"";position:absolute;left:4%;right:4%;top:5px;height:1px;background:#DCD5C8}
.tl-item{position:relative;flex:1;text-align:center;padding:0 4px}
.tl-item:before{content:"";position:absolute;top:-12px;left:50%;transform:translateX(-50%);width:7px;height:7px;border-radius:50%;background:#9A4B2A}
.tl-item em{display:block;font-style:normal;font-size:11px;color:#9A4B2A;letter-spacing:.06em;margin-bottom:4px}
.tl-item span{font-size:12px;line-height:1.65;color:#5A4C3D}
.after{border-top:1px solid #DCD5C8;border-bottom:1px solid #DCD5C8;padding:16px 0;margin:0 0 22px}
.after b{display:block;font-size:11.5px;letter-spacing:.2em;color:#9A4B2A;margin-bottom:8px;font-weight:600}
.after p{font-size:14.5px;line-height:1.95;margin:0;text-align:justify}
.howto{background:#FBF8F1;border:1px solid #E2D9C8;padding:16px 20px}
.howto b{display:block;font-size:11.5px;letter-spacing:.2em;color:#9A4B2A;margin-bottom:9px;font-weight:600}
.howto ol{margin:0;padding-left:18px}
.howto li{font-size:13.5px;line-height:1.9;color:#4A4038;margin-bottom:5px}
.foot{margin-top:24px;font-size:11.5px;color:#8A7E6D;letter-spacing:.06em;line-height:1.8}
@media (max-width:640px){.page{padding:26px 20px 36px}.meta{grid-template-columns:repeat(2,1fr)}h1{font-size:22px}.tl-track{flex-direction:column;gap:18px;padding-top:0}.tl-track:before{display:none}.tl-item:before{display:none}.tl-item{text-align:left}}"""

DOC = """<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>图一 · 故事图 · %(title)s</title>
<style>
%(css)s
</style>
</head>
<body>
<div class="page">
  <div class="head">
    <div class="kicker">图一 · %(kind)s　GUANZI</div>
    <h1>%(title)s</h1>
    <div class="sub">%(sub)s</div>
  </div>
%(meta)s
%(acts)s
%(tl)s
<div class="after"><b>余波</b><p>%(after)s</p></div>
<div class="howto"><b>读法</b><ol>%(howto)s</ol></div>
  <div class="foot">%(foot)s</div>
</div>
</body>
</html>
"""


def story(cid, title, sub, meta, acts, tl, after, howto, foot, kind="故事图", tlhead="一线 · 本年前后"):
    m = "".join('<div><b>%s</b><span>%s</span></div>' % (k, v) for k, v in meta)
    a_html = []
    for i, a in enumerate(acts, 1):
        cls = "act has-dlg" if a.get("dlg") else "act"
        parts = ['<div class="%s">' % cls,
                 '  <div class="act-hd"><span class="no">%02d</span><h2>%s</h2><span class="when">%s</span></div>'
                 % (i, a["h"], a.get("when", ""))]
        parts.append('  <div class="scene">')
        for p in a.get("ps", []):
            parts.append("    <p>%s</p>" % p)
        if a.get("steps"):
            parts.append('    <div class="step">')
            for k, v in a["steps"]:
                parts.append('      <div><em>%s</em>%s</div>' % (k, v))
            parts.append('    </div>')
        for who, say in a.get("dlg", []):
            parts.append('    <div class="dlg"><span class="who">%s</span><span class="say">「%s」</span></div>' % (who, say))
        parts.append("  </div>")
        if a.get("effect"):
            parts.append('  <div class="effect"><b>后果</b>%s</div>' % a["effect"])
        if a.get("src"):
            parts.append('  <div class="src"><b>史源</b>%s</div>' % a["src"])
        parts.append("</div>")
        a_html.append("\n".join(parts))

    t = "".join('<div class="tl-item"><em>%s</em><span>%s</span></div>' % (k, v) for k, v in tl)
    tl_html = ('<div class="tl"><div class="tl-h">%s</div><div class="tl-track">%s</div></div>' % (tlhead, t)) if tl else ""
    h = "".join("<li>%s</li>" % x for x in howto)

    doc = DOC % dict(kind=kind, title=title, css=CSS, sub=sub, meta='<div class="meta">%s</div>' % m,
                     acts="\n".join(a_html), tl=tl_html, after=after, howto=h, foot=foot)
    open(os.path.join(ROOT, "assets/story/%s.html" % cid), "w", encoding="utf-8").write(doc)
    return len(doc)


DATA = {}


DATA["gz001a"] = dict(
    title="牧民五段",
    sub="GZ001　卷一 经言　论说体｜经文见《管子·牧民第一》，五段递进：国颂、四维、四顺、十一经、六亲五法",
    kind="论式图",
    meta=[("时", "战国·稷下（托名管仲）"), ("地", "齐"), ("体", "五段格言"), ("眼", "仓廪→四维→民心→十一经→君德")],
    acts=[
        dict(h="国颂：先立粮仓", when="第一段", ps=[
            "开篇不谈仁义，先谈两件事：务四时，守仓廪。四时是农时，仓廪是粮储——一个国家的底，先是一个仓库。",
            "接着是一串因果：国多财则远者来，地辟举则民留处，仓廪实则知礼节，衣食足则知荣辱，上服度则六亲固，四维张则君令行。",
        ], steps=[("务在四时", "顺天时以生财"), ("守在仓廪", "聚地利以足食")],
           effect="六句一路递进，到「四维张则君令行」收——政令能不能行，最终不在令，在维。",
           src="《管子·牧民》第一段「国颂」"),
        dict(h="四维：礼义廉耻", when="第二段", ps=[
            "「国有四维，一维绝则倾，二维绝则危，三维绝则覆，四维绝则灭。」四级递进，最后一级是不可逆的：灭不可复错。",
            "然后给四维下操作定义：礼不逾节，义不自进，廉不蔽恶，耻不从枉。四句皆是「不」，不是「要」——四维是四条界限。",
        ], dlg=[("经文", "何谓四维？一曰礼，二曰义，三曰廉，四曰耻。")],
           effect="断维四级是全书最重的一张风险表：倾可正，危可安，覆可起，灭不可复错。",
           src="《管子·牧民》第二段「四维」"),
        dict(h="四顺：从民四欲", when="第三段", ps=[
            "由「维」转「心」。民恶忧劳，我佚乐之；恶贫贱，我富贵之；恶危坠，我存安之；恶灭绝，我生育之。",
            "每一「予」都对应一「取」：能佚乐之，则民为之忧劳。这不是慈善，是兑换。",
        ], dlg=[("经文", "故知予之为取者，政之宝也。")],
           effect="「刑罚不足以畏其意，杀戮不足以服其心」二句，是全篇对唯法论的反驳。",
           src="《管子·牧民》第三段「四顺」"),
        dict(h="十一经：十一条行政律", when="第四段", ps=[
            "由「心」转「政」。十一事排成两列：前七是「怎么做」，后四是「不许做什么」。",
            "错国于不倾之地（授有德）、积于不涸之仓（务五谷）、藏于不竭之府（养桑麻育六畜）、下令于流水之原（令顺民心）、使民于不争之官（各为其所长）、明必死之路（严刑罚）、开必得之门（信庆赏）。",
            "后四：不为不可成（量民力）、不求不可得（不强所恶）、不处不可久（不偷一时）、不行不可复（不欺其民）。",
        ], steps=[("前七", "立事：地基、粮、财、令、职、刑、赏"), ("后四", "立界：量力、不强、不偷、不欺")],
           effect="十一条全是可执行的条目，不是格言——这是《管子》最像官署文书的地方。",
           src="《管子·牧民》第四段「十一经」"),
        dict(h="六亲五法：收到君身", when="第五段", ps=[
            "末段说界：以家为家，以乡为乡，以国为国，以天下为天下；不要把治家的私情越界使用。",
            "再说缰绳：御民之辔，在上之所贵；道民之门，在上之所先；召民之路，在上之所好恶。君求之则臣得之，君嗜之则臣食之。",
        ], dlg=[("经文", "如地如天，何私何亲？如月如日，唯君之节。")],
           effect="全篇落点不在民，在君：一切「顺民心」的最后一道关卡，是君主自己有没有私。",
           src="《管子·牧民》第五段「六亲五法」"),
    ],
    tl=[("一", "国颂：仓廪与四维"), ("二", "四维：四级断维"), ("三", "四顺：予之为取"), ("四", "十一经：行政条目"), ("五", "六亲五法：君德")],
    tlhead="一线 · 五段递进",
    after="五段读毕，可见《管子》的骨架：它先承认人是要吃饭的，再承认人是要体面的，然后把这两件事编成一套可以交给官吏去办的条目，最后回头问君主：你自己守不守这套条目？全书七十六篇，此后都在补这五段。",
    howto=["先读第一段的因果链：哪一句是因，哪一句是果？把「仓廪实」与「四维张」摆在天平两端，看谁压谁。",
           "再读四维的四句定义：全是「不」字句。想想为什么用否定式——界限比美德更可执行。",
           "第三段要算账：每一次「予」，换回了什么「取」？若换不回，问题出在予，还是出在信？",
           "第四段十一条，抄下来做一张表：前七条是「做什么」，后四条是「不做什么」。一个组织若只有前七条，会怎样？",
           "第五段问自己：我所在的地方，上之所贵是什么？下面的人正在照着它做什么？"],
    foot="本书按：此篇为全书总纲，五段即五层：物→德→心→政→君。　润泽说 道可道之管子 · GZ001",
)

DATA["gz002a"] = dict(
    title="形势八段",
    sub="GZ002　卷一 经言　论说体｜经文见《管子·形势第二》，另存《形势解》一篇逐句解之",
    kind="论式图",
    meta=[("时", "战国·稷下"), ("地", "齐"), ("体", "八段·多韵语"), ("眼", "势生于位·位乱则势败·道一用异")],
    acts=[
        dict(h="势生于位", when="一～三段", ps=[
            "山高不崩则人来献羊，渊深不涸则人来沉玉——不是山求祭，是山够高，祭自来。",
            "蛟龙得水而神立，虎豹得幽而威载，风雨无向而怨怒不及：一切势，皆生于位与物之相配。",
        ], steps=[("山高", "祈羊至"), ("渊深", "沉玉极"), ("得水得幽", "神立威载")],
           effect="「天不变其常，地不易其则」二句，把「势」提到天地之则的高度。",
           src="《管子·形势》第一至三段"),
        dict(h="位乱则势败", when="四～六段", ps=[
            "由物及人：君不君则臣不臣，父不父则子不子，上失其位则下逾其节。",
            "这不是伦理训条，是错位力学：位者，责也；处其位而不行其责，下位者无所依凭，只好自择其道。",
        ], dlg=[("经文", "且怀且威，则君道备矣。")],
           effect="「衣冠不正则宾者不肃」——把仪节也算进政令的底座。",
           src="《管子·形势》第四至六段"),
        dict(h="道一用异", when="第七段", ps=[
            "五等递进：好为家者一家之人，好为乡者一乡之人，好为国者一国之人，好为天下者天下之人，好定万物者天下之配。",
            "同一道，用者心量不同，所成之器亦不同。此句是全篇枢纽。",
        ], dlg=[("经文", "道之所言者一也，而用之者异。")],
           effect="「持满者与天，安危者与人」——道之用，一半顺天，一半合人。",
           src="《管子·形势》第七段"),
        dict(h="顺天者功", when="第八段", ps=[
            "顺天者天助之，逆天者天违之；天之所助虽小必大，天之所违虽成必败。",
            "末以三句自戒：毋与不可，毋强不能，毋告不知——三者皆「劳而无功」。",
        ], steps=[("顺天", "天助之，虽小必大"), ("逆天", "天违之，虽成必败")],
           effect="殿军一句：「言而不可复者，君不言也；行而不可再者，君不行也。」——君道以可重复为界。",
           src="《管子·形势》第八段"),
    ],
    tl=[("一", "势生于位"), ("二", "位乱势败"), ("三", "道一用异"), ("四", "言不可复")],
    tlhead="一线 · 由物及人",
    after="《形势》八段，走的是一条「由物及人、由位及言」的路：先说万物之势不可强求，再说人位之势不可错乱，最后落到君主的一句话、一个动作能不能重复。读它不必求玄，只须记住三句：势不可造，位不可僭，言不可复。",
    howto=["第一段全是比喻，把每个比喻还原成一句治理话：山=德，渊=法，蛟龙=才，虎豹=威，风雨=无偏。",
           "第二段问：我所处的「位」，其「责」是什么？我有没有在位上而不行其责？",
           "第三段问：我做这件事，是为家、为乡、为国、还是为天下？心量错配，事必失当。",
           "末段自检：今天说的哪句话，不能原样再说一遍？为什么不能？"],
    foot="本书按：此篇为《管子》的形上篇，黄老之骨而治道之用。　润泽说 道可道之管子 · GZ002",
)

DATA["gz003a"] = dict(
    title="权修四组",
    sub="GZ003　卷一 经言　论说体｜经文见《管子·权修第三》，十三段分四组：号与用、度与止、分配与树植、法之四用",
    kind="论式图",
    meta=[("时", "战国·稷下"), ("地", "齐"), ("体", "十三段·排比"), ("眼", "万乘之号·千乘之用·度与止")],
    acts=[
        dict(h="号与用", when="一～四段", ps=[
            "万乘之国，兵不可无主，野不可无吏，官不可无长，朝不可无政——四句先立四根柱子。",
            "然后揭病：「地博而国贫者，野不辟也；民众而兵弱者，民无取也。」于是有万乘之号而无千乘之用。",
        ], steps=[("野不辟", "末产不禁"), ("民无取", "赏罚不信")],
           effect="名号与实用脱节，则「求权之无轻，不可得也」——权之轻重，即国力之实。",
           src="《管子·权修》第一至四段"),
        dict(h="度与止", when="五～七段", ps=[
            "「地之生财有时，民之用力有倦，而人君之欲无穷。」三句把收支矛盾摆上桌。",
            "以有限养无穷，而度量不生其间，则「上下相疾」——臣杀君、子杀父，皆由此起。",
        ], dlg=[("经文", "取于民有度，用之有止，国虽小必安；取于民无度，用之不止，国虽大必危。")],
           effect="全篇心脏：此二句是《管子》对一切富国论的刹车片。",
           src="《管子·权修》第五至七段"),
        dict(h="分配与树植", when="八～十二段", ps=[
            "「以其所积者食之」：积多食多，积少食少，无积不食。四种错配，四种后果：离上、不力、多诈、侥幸。",
            "四对竞争：野与市争民、家与府争货、金与粟争贵、乡与朝争治。治之至，是四者各安其位。",
            "六层之本：天下→国→乡→家→人→身，末一句「身者，治之本也」。",
        ], steps=[("按功给食", "察能授官，班禄赐予"), ("藏富于民", "府不积货，市不成肆"), ("四小", "小礼·小义·小廉·小耻")],
           effect="「一年之计莫如树谷，十年之计莫如树木，终身之计莫如树人」——三种期限，三层国力。",
           src="《管子·权修》第八至十二段"),
        dict(h="法之四用", when="十三段", ps=[
            "法有四用，各有一器：立朝廷用爵服，用民力用禄赏，用民能用授官，用民死命用刑罚。",
            "四器各有一败：爵服加于不义、禄赏加于无功、授官不审、刑罚不审。",
        ], dlg=[("经文", "爵服贱、禄赏轻、民闲其治、贼臣首难，此谓败国之教也。")],
           effect="四败之门，一开即难合；此段是全篇的收束，也是对君主的最后警告。",
           src="《管子·权修》第十三段"),
    ],
    tl=[("一", "号与用"), ("二", "度与止"), ("三", "分配与树人"), ("四", "法之四用")],
    tlhead="一线 · 由号入教",
    after="《权修》十三段，从「万乘之号」一路讲到「败国之教」：一头是虚名，一头是实祸。中间三组，一组讲钱从哪来、一组讲钱怎么分、一组讲人怎么用。读它最该记住的是「度」与「止」两个字——一切财政，都在这两个字上立或倒。",
    howto=["先算一道账：你所在的组织，收入有上限吗？支出有上限吗？若两者皆无，其余一切议论都是空的。",
           "再读「积多食多」四句：把四种错配抄下来，对照身边有没有「无积而徒食」的人。",
           "第三组六层之本，自下读起：身→人→家→乡→国→天下。想想「身不治」会怎样传导到最上层。",
           "末段四用四败，可当一张制度自检表：爵服、禄赏、授官、刑罚，哪一项已经「加于不义/无功/不审」？"],
    foot="本书按：此篇为《管子》的财政伦理总纲，「度」与「止」二字，后世言理财者罕能出其右。　润泽说 道可道之管子 · GZ003",
)

DATA["gz004a"] = dict(
    title="立政九段",
    sub="GZ004　卷一 经言　制度体｜经文见《管子·立政第四》，篇末「七期」为全书最完整的行政效验清单",
    kind="策式图",
    meta=[("时", "战国·齐"), ("地", "齐都及五乡"), ("体", "九段·三清单"), ("眼", "三本·四固·五事·布宪")],
    acts=[
        dict(h="先否三事", when="第一段", ps=[
            "开篇先否掉三种省事的治国法：杀戮刑罚不足用，城郭险阻不足守，轻税薄赋不足恃。",
            "否掉之后，才说正面的：治国有三本，安国有四固，富国有五事。",
        ], dlg=[("经文", "杀戮刑罚，不足用也；城郭险阻，不足守也；轻税租薄赋敛，不足恃也。")],
           effect="三句反常识的否定，为全篇立起「治国是麻烦事」的基调。",
           src="《管子·立政》第一段"),
        dict(h="三本：位禄官", when="第二段", ps=[
            "德不当其位、功不当其禄、能不当其官——三者为治乱之原。",
            "于是有三条「不可」：德义未明于朝者不可加尊位，功力未见于国者不可授重禄，临事不信于民者不可使任大官。",
        ], steps=[("德厚位卑", "谓之过（委屈）"), ("德薄位尊", "谓之失（错用）")],
           effect="「宁过于君子，毋失于小人」：同一处失误，落在君子是怨，落在小人是祸。",
           src="《管子·立政》第二段"),
        dict(h="四固：四种不可授", when="第三段", ps=[
            "大德不至仁，不可授国柄；见贤不能让，不可与尊位；罚避亲贵，不可使主兵；不务本事而轻赋敛，不可与都邑。",
            "四者对应四危：卿相不得众、大臣不和同、兵主不足畏、民不怀其产。",
        ], dlg=[("经文", "此四务者，安危之本也。")],
           effect="授权之慎，重于授权之广：一处错授，四柱皆倾。",
           src="《管子·立政》第三段"),
        dict(h="五事：五种国贫", when="第四段", ps=[
            "山泽不救火、沟渎不通、桑麻五谷不宜、六畜果蔬不备、工事竞刻镂——五者为国之贫。",
            "反过来即是五富：救火、通水、宜地、备物、无刻镂。",
        ], steps=[("虞师", "山泽草木"), ("司空", "沟渎水藏"), ("田", "五谷桑麻"), ("乡师", "六畜家室"), ("工师", "百工无刻镂")],
           effect="五事即五官：产业行政的分工，在此已具雏形。",
           src="《管子·立政》第四段"),
        dict(h="编制与布宪", when="第五至七段", ps=[
            "五乡—五州—十里—十游—什伍，层层有长；闾有司按时开闭，察出入、衣服、群徒。",
            "正月朔日布宪：太史颁宪，五乡之师、五属大夫受宪，层层致令，直到游宗。",
        ], dlg=[("经文", "宪未布，令未致，不敢就舍；就舍，谓之留令，罪死不赦。")],
           effect="行政延误在此第一次成为死罪：命令的价值，等于它抵达最末一层的时间。",
           src="《管子·立政》第五至七段"),
        dict(h="服制与九说", when="第八段", ps=[
            "度爵制服、量禄用财：饮食衣服宫室六畜舟车皆有等，生前死后皆有度。",
            "九说若胜，九职俱废：寝兵则险阻不守，兼爱则士卒不战，全生则廉耻不立……",
        ], steps=[("九说", "寝兵·兼爱·全生·私议自贵·群徒比周"), ("其应", "金玉货财·观乐玩好·请谒任举·谄谀饰过")],
           effect="议论与职能一一对应：一种议论成为主流，就有一项行政能力废掉。",
           src="《管子·立政》第八段"),
        dict(h="七期：什么叫政成", when="第九段", ps=[
            "教之所期：召之即来，使之即往，百姓舍己以上为心。",
            "训之所期、俗之所期、诚信之所期、天道之所期、事之所期——最后落到「政之所期」：令则行，禁则止，如百体之从心。",
        ], dlg=[("经文", "令则行，禁则止，宪之所及、俗之所被，如百体之从心，政之所期也。")],
           effect="七期是七把尺子：衡量一个政权的成色，不必看它说了什么，看它到了第几期。",
           src="《管子·立政》第九段"),
    ],
    tl=[("一", "否三事"), ("二", "三本"), ("三", "四固"), ("四", "五事"), ("五", "编制布宪"), ("六", "服制九说"), ("七", "七期")],
    tlhead="一线 · 由否入立",
    after="《立政》九段，是一条从「否定」到「建立」的路：先否三种省事法，再立三张清单，然后把清单编成层级、写成宪令、定为服制，末以七期验其成。读它最该记住一句：治国是麻烦事——怕麻烦的人，只好用刑罚、用关塞、用薄赋，而那三样都不足恃。",
    howto=["先记三句否定：刑罚、险阻、薄赋，皆不足恃。想想为什么「明显有效」的办法反而不足恃。",
           "三本一表：德/功/能 对 位/禄/官。给自己或身边的人各打一个「当」或「不当」。",
           "布宪一节当流程读：颁—受—传—致令—就舍。哪一步最容易断？断了叫什么罪？",
           "七期当尺子用：你所在的组织，到了「俗之所期」还是只到「政之所期」？"],
    foot="本书按：此篇为《管子》行政法典之骨，三本四固五事之外，「留令死罪」一条最见其严。　润泽说 道可道之管子 · GZ004",
)

DATA["gz005a"] = dict(
    title="乘马五准",
    sub="GZ005　卷一 经言　制度体｜「乘马」谓计地出赋之法；经文见《管子·乘马第五》",
    kind="策式图",
    meta=[("时", "战国·齐"), ("地", "齐之都鄙"), ("体", "十一节·五准"), ("眼", "地·朝·市·金·乘")],
    acts=[
        dict(h="择都：因天材就地利", when="第一节", ps=[
            "建都非大山之下即广川之上；高不近旱而水足，下不近水而沟防省。",
            "故城郭不必中规矩，道路不必中准绳——形式让位于地形。",
        ], dlg=[("经文", "因天材，就地利。")],
           effect="「不必中规矩」四字，是全篇最务实的一句：制度服务于地势，不是地势服务于制度。",
           src="《管子·乘马》第一节"),
        dict(h="地者，政之本", when="第三至四节", ps=[
            "五准之首：地者政之本，朝者义之理，市者货之准，黄金者用之量，千乘之国者器之制。",
            "地不平均和调，则政不可正；政不正，则事不可理；事不理，则货不多。",
        ], steps=[("正地", "长短大小尽正"), ("官理", "事治"), ("货多", "所求于天下者寡")],
           effect="政治的第一问题不是道德，是丈量：不知地，则一切赋役无据。",
           src="《管子·乘马》第三至四节"),
        dict(h="朝、市、金三准", when="第五至七节", ps=[
            "朝者义之理：爵位正而民不怨；一国之人不可皆贵，皆贵则事不成。",
            "市者货之准：百货贱则百利不得，百利不得则百事治；市可知治乱、知多寡，而不能为多寡。",
            "黄金者用之量：俭则伤事，侈则伤货；不知量、不知节，皆不可。",
        ], dlg=[("经文", "事者生于虑，成于务，失于傲。")],
           effect="三准连读，可见管子之「市」是仪表，不是引擎；「俭则伤事」是最反直觉的一判。",
           src="《管子·乘马》第五至七节"),
        dict(h="地均：百而当一", when="第八节", ps=[
            "无木之山、涸泽、无草木地、荆棘杂处：百亩折一亩。",
            "薮与蔓山：九而當一；汎山：十而当一；流水、林、泽：五而当一。命之曰地均，以实数。",
        ], steps=[("最劣", "百而当一"), ("劣", "十而当一"), ("中", "九而当一"), ("较优", "五而当一")],
           effect="这是中国最早的土地分级折算制：均，不在亩数，在质地。",
           src="《管子·乘马》第八节"),
        dict(h="四制：官·邑·事·器", when="第九节", ps=[
            "官制：方六里为暴，五暴为部，五部为聚，五聚为乡，四乡为方。",
            "邑制：五家为伍，十家为连，五连为暴，五暴为乡，四乡为都。",
            "事制与器制：四聚为离……方六里为一乘之地；一乘四马，甲二十八、蔽二十，白徒三十人奉车两。",
        ], steps=[("官制", "暴—部—聚—乡—方"), ("邑制", "伍—连—暴—乡—都"), ("器制", "方六里一乘，七十八人")],
           effect="四制层层相扣，是先秦最完整的一次「区划与军赋合一」设计。",
           src="《管子·乘马》第九节"),
        dict(h="善分民与时间", when="第十至十一节", ps=[
            "「圣人之所以为圣人者，善分民也」：分到地、分到职、分到伍、分到乘；有事则用，无事则归之于民。",
            "末以时间收：时不可藏而舍；今日不为，明日忘货；昔之日已往而不来矣。",
        ], dlg=[("经文", "今日不为，明日忘货。昔之日已往而不来矣。")],
           effect="一切算法，最后落在一个「为」字上：制度再好，今日不做，明日连账都对不上。",
           src="《管子·乘马》第十至十一节"),
    ],
    tl=[("一", "择都"), ("二", "五准"), ("三", "地均"), ("四", "四制"), ("五", "善分民")],
    tlhead="一线 · 由地及赋",
    after="《乘马》十一节，从「都城选在哪里」起，一路推到「一乘兵车几人」。中间不空一格：择都—五准—地均—四制—分民。这是先秦最像工程手册的一篇政论，也是最容易被人跳过的一篇——因为它是算术。",
    howto=["先读择都三句：高与低各有什么病？为什么「不必中规矩」反而是对的？",
           "五准当五把尺子记：地正政、朝正爵、市知治乱、金知侈俭、乘知轻重。",
           "地均当一张折算表用：百、十、九、五，四种折算率，对应四种地质。想想今日的「占补平衡」是不是同一逻辑。",
           "末句「今日不为，明日忘货」抄下来贴在案头。一切制度，皆由「今日做了」而成。"],
    foot="本书按：此篇最难读，亦最实用；「俭则伤事，侈则伤货」八字，后世言财政者罕能外。　润泽说 道可道之管子 · GZ005",
)

DATA["gz006a"] = dict(
    title="七法七喻",
    sub="GZ006　卷一 经言　论说体｜经文见《管子·七法第六》，七法为则、象、法、化、决塞、心术、计数",
    kind="论式图",
    meta=[("时", "战国·稷下"), ("地", "齐"), ("体", "七节·七法"), ("眼", "器·数·理·分")],
    acts=[
        dict(h="四级阶梯", when="第一至二节", ps=[
            "治民有器，为兵有数，胜敌国有理，正天下有分——四级递进，缺一级则上一级不立。",
            "开篇先否四种「判断失效」：言是而不能立、言非而不能废、有功而不能赏、有罪而不能诛。",
        ], dlg=[("经文", "形势器械具四者备，治矣。")],
           effect="判断是第一步，器械是第二步：只有判断而无器械，仍不算治。",
           src="《管子·七法》第一至二节"),
        dict(h="七法定义", when="第三节", ps=[
            "则：根天地之气、寒暑之和、水土之性，皆有均而未尝变。",
            "象：义、名、时、似、类、比、状。法：尺寸、绳墨、规矩、衡石、斗斛、角量。",
            "化：渐、顺、靡、久、服、习。决塞：予夺、险易、利害、难易、开闭、杀生。",
            "心术：实、诚、厚、施、度、恕。计数：刚柔、轻重、大小、实虚、远近、多少。",
        ], steps=[("则象法", "知常·辨形·立准"), ("化决塞", "渐变·开关"), ("心术计数", "诚意·筹算")],
           effect="七者非七件并列之事，而是七种工具：三样定标，两样变速，两样定量。",
           src="《管子·七法》第三节"),
        dict(h="七喻：不明则如…", when="第四节", ps=[
            "不明于则而欲出号令，犹立朝夕于铉均之上；不明于象而欲论材审用，犹绝长续短。",
            "不明于化而欲变俗易教，犹朝揉轮而夕欲乘车；不明于计数而欲举大事，犹无舟楫而欲经水险。",
        ], dlg=[("经文", "不明于化，而欲变俗易教，犹朝揉轮而夕欲乘车。")],
           effect="七喻之中，「朝揉轮而夕欲乘车」最狠：化是最慢的一法，也是最不可省的一法。",
           src="《管子·七法》第四节"),
        dict(h="四伤：内溃之链", when="第五至六节", ps=[
            "百匿伤上威，奸吏伤官法，奸民伤俗教，贼盗伤国众。",
            "于是有链：威伤则重在下→令不行；法伤则货上流→官徒毁；众伤则民不安居→地不辟→六畜不育→国贫→兵弱→战不胜→国不安。",
        ], steps=[("常令不审", "百匿胜"), ("官爵不审", "奸吏胜"), ("符籍不审", "奸民胜"), ("刑法不审", "盗贼胜")],
           effect="四伤之链是一条完整的因果：从一条不审的常令，推到国之不安。",
           src="《管子·七法》第五至六节"),
        dict(h="四句优先级与八无敌", when="第七节", ps=[
            "令贵于宝，社稷戚于亲，法爱于人，威重于爵禄——四句是价值排序表。",
            "为兵之数八：聚财、论工、制器、选士、政教、服习、遍知天下、明于机数。兵未出境，而无敌者八。",
        ], dlg=[("经文", "不礼不胜天下，不义不胜人。")],
           effect="八者层层「盖天下」，一环不足则全链断——胜负在出境之前已定大半。",
           src="《管子·七法》第七节"),
    ],
    tl=[("一", "四级阶梯"), ("二", "七法定义"), ("三", "七喻"), ("四", "四伤"), ("五", "八无敌")],
    tlhead="一线 · 由判入备",
    after="《七法》七节，先立四级阶梯（器、数、理、分），再给七件工具，再讲七种「不明则败」，末以四伤与八无敌收。它读起来像一部工程手册，其实是一部「失败学」：七喻皆是败相，四伤皆是败链。懂得怎么败，才知道怎么成。",
    howto=["七法不必全记，只记三组：则象法（定标）、化决塞（变速）、心术计数（定量）。",
           "七喻当镜子照：哪一句最像你所在组织的现状？「朝揉轮而夕欲乘车」是不是最常见的一种？",
           "四伤之链从「常令不审」起，走到「国不安」止。数一数中间有几环？断在哪一环最容易？",
           "八无敌自问：财、工、器、士、教、习、知天下、机数——我这一边，哪一环最薄？"],
    foot="本书按：此篇为《管子》方法论总纲，「令贵于宝」四句是其价值观之骨。　润泽说 道可道之管子 · GZ006",
)

if __name__ == "__main__":
    only = sys.argv[1:] or list(DATA)
    for k in only:
        n = story(k, **DATA[k])
        print("%s  %d bytes" % (k, n))
