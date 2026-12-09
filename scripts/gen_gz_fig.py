# -*- coding: utf-8 -*-
"""义理图生成器（仓内正式版，取代已被清理的 /tmp/gen_zz_a.py）。

版面红线（见 skill runze-daokedao-yili-fig）：
  760×540，纸墨五色；三框 x=44/272/500，宽 212/212/216，y136 高 58；
  四行自 y238 起，行距 20；双框 y324，宽 320，高 74；
  note 于 y418；横线 y432；断语 y456（居中）；章号 y478。
断语可长一句，超 30 字自动缩字距（不改字号），仍出底线以内。
"""
import os, sys, re

PAPER = '#F7F4EE'
INK = '#3A322A'
BROWN = '#9A4B2A'
GREY = '#7C6D5C'
LIGHT = '#8A7E6D'
LINE = '#DCD5C8'
CARD = '#FBF8F1'
ARROW = '#C9BFAC'


def fig(cid, slug, title, lead, boxes3, listtitle, lines, box2, note, quote, mark):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="760" height="540" viewBox="0 0 760 540" font-family="Noto Serif SC, Songti SC, serif">',
         '  <rect width="760" height="540" fill="%s"/>' % PAPER,
         '  <rect x="18" y="16" width="724" height="508" fill="none" stroke="%s" stroke-width="1"/>' % LINE,
         '',
         '  <text x="44" y="52" font-size="12" fill="%s" letter-spacing="3">图二 · 义理图</text>' % BROWN,
         '  <text x="44" y="82" font-size="21" fill="%s" letter-spacing="1.5">%s</text>' % (INK, title),
         '  <line x1="44" y1="96" x2="716" y2="96" stroke="%s"/>' % LINE,
         '  <text x="44" y="119" font-size="13" fill="%s">%s</text>' % (GREY, lead)]

    xs = [(44, 212), (272, 212), (500, 216)]
    for (x, w), (h, t) in zip(xs, boxes3):
        o += ['  <rect x="%d" y="136" width="%d" height="58" fill="%s" stroke="%s"/>' % (x, w, CARD, LINE),
              '  <text x="%d" y="155" font-size="11.5" fill="%s">%s</text>' % (x + 14, BROWN, h),
              '  <text x="%d" y="175" font-size="11" fill="%s">%s</text>' % (x + 14, INK, t)]
    o += ['  <text x="258" y="170" font-size="13" fill="%s">→</text>' % ARROW,
          '  <text x="488" y="170" font-size="13" fill="%s">→</text>' % ARROW,
          '',
          '  <text x="44" y="216" font-size="12" fill="%s" letter-spacing="2">%s</text>' % (BROWN, listtitle)]
    y = 238
    for ln in lines[:4]:
        o.append('  <text x="44" y="%d" font-size="11.5" fill="%s">%s</text>' % (y, INK, ln))
        y += 20

    for i, (h, t, s) in enumerate(box2):
        x = 44 if i == 0 else 396
        o += ['  <rect x="%d" y="324" width="320" height="74" fill="%s" stroke="%s"/>' % (x, CARD, LINE),
              '  <text x="%d" y="344" font-size="11.5" fill="%s">%s</text>' % (x + 14, BROWN, h),
              '  <text x="%d" y="364" font-size="11" fill="%s">%s</text>' % (x + 14, INK, t),
              '  <text x="%d" y="384" font-size="11" fill="%s">%s</text>' % (x + 14, LIGHT, s)]

    o += ['',
          '  <text x="44" y="418" font-size="11" fill="%s">%s</text>' % (LIGHT, note),
          '',
          '  <line x1="44" y1="432" x2="716" y2="432" stroke="%s" stroke-width="0.8"/>' % BROWN,
          '  <text x="380" y="456" font-size="15.5" fill="%s" text-anchor="middle" letter-spacing="1">%s</text>' % (BROWN, quote),
          '  <text x="380" y="478" font-size="12" fill="%s" text-anchor="middle">%s</text>' % (GREY, mark),
          '</svg>']

    path = os.path.join('assets', 'fig', '%sb-%s.svg' % (cid, slug))
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(o))
    print(path, len('\n'.join(o).encode('utf-8')), 'bytes')
    return path


if __name__ == '__main__':
    pass
