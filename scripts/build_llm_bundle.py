# -*- coding: utf-8 -*-
"""机器可读入口（v2）：以清洗后的 book/ascii/ 为源，出
  book/FULL.md   篇 ## / 节 ### 的干净合卷（前置坐标说明，记字节偏移）
  book/index.json 逐篇索引（双套 URL：raw + Pages；含篇序、章内序、section_count、图尺寸、full_start/end）
  docs/llms.txt  给模型的路由元说明 + 逐篇直链
不读中文母本，避免把 {{story}}/{{fig}} 占位带进产物。
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
RAW = 'https://raw.githubusercontent.com/q1z2q3-debug/daokedao-guanzi/main/'
SITE = 'https://q1z2q3-debug.github.io/daokedao-guanzi/'
meta = json.load(open('book/chapters.json', encoding='utf-8'))
ver = open('VERSION', encoding='utf-8').read().strip()

PIAN_NO = {'卷一': 1, '卷二': 2, '卷三': 3, '卷四': 4, '卷五': 5, '卷六': 6}
SECTIONS = ['章旨', '原文', '校勘与句读', '字义', '今译', '篇旨与结构', '义理四论与反证',
            '墨学之辨', '名物与制度', '时代之问', '跨典', '真伪与晚出', '双卡', '少年读']

def fig_slug(cid):
    hits = sorted(glob.glob(os.path.join('assets/fig', cid.lower() + 'b-*.svg')))
    return os.path.basename(hits[0]) if hits else ''

chs = [c for c in meta['chapters'] if os.path.exists('book/ascii/%s.md' % c['id'])]
TOTAL = len(meta['chapters'])
by_duke = {}
for c in chs:
    by_duke.setdefault(c['公'], []).append(c)

fm = ['# 润泽说 道可道之管子', '',
      '> **机器可读合卷**。v%s；六卷、五十三篇；本卷已收 %d 格。' % (ver, len(chs)),
      '> 结构：章为 `## GZxxx　篇名`，节为 `### 一　章旨` 至 `### 十四　少年读`；每章固定十四节、顺序不变。',
      '> 节序：' + '／'.join('%d %s' % (i + 1, s) for i, s in enumerate(SECTIONS)) + '。',
      '> 每章另有末行断语「本篇题目：**…。**」与两处图注（raw 直链）。',
      '> 引用格式：润泽《润泽说 道可道之管子》GZxxx（卷·篇），v%s。' % ver,
      '> 许可：正文 CC BY-NC-SA 4.0；经文公有领域。作者：润泽（Runze）。',
      '> 索引：book/index.json（含 raw 与 Pages 双套 URL、篇序、节区间、字节偏移）。', '',
      '| 卷 | 篇数 | 篇号 | 卷序 |', '| --- | --- | --- | --- |']
for duke, cs in by_duke.items():
    fm.append('| %s | %d | GZ%s–GZ%s | %d |' % (
        duke, len(cs), cs[0]['id'][2:], cs[-1]['id'][2:], PIAN_NO[duke]))
fm += ['', '---', '']

buf = '\n'.join(fm)          # 末尾已带换行
offset = len(buf.encode())
index = []
for c in chs:
    p = 'book/ascii/%s.md' % c['id']
    body = open(p, encoding='utf-8').read()
    body = re.sub(r'^# .*?\n', '', body, count=1)
    body = re.sub(r'^## ', '### ', body, flags=re.M)
    body = body.strip()
    chunk = '## %s　%s\n\n' % (c['id'], c['章题']) + body + '\n\n'
    start = offset
    buf += chunk
    offset += len(chunk.encode())
    heads = list(re.finditer(r'^### (.+)$', chunk, re.M))
    secs = []
    for i, m in enumerate(heads):
        h_start = start + len(chunk[:m.start()].encode())
        h_end = start + len(chunk[:(heads[i + 1].start() if i + 1 < len(heads) else len(chunk))].encode())
        label = m.group(1).strip()
        no, _, ttl = label.partition('　')
        secs.append({'no': no, 'title': (ttl or label), 'start': h_start, 'end': h_end})
    dm = re.search(r'本篇题目：\*\*(.*?)\*\*', body)
    slug = c['id'].lower()
    fslug = fig_slug(c['id'])
    index.append({
        'id': c['id'], 'slug': slug, 'pian': c['公'], 'pian_no': PIAN_NO[c['公']],
        'zhang_no': c['章'], 'title': c['章题'], 'section_count': 14,
        '题目': dm.group(1) if dm else '',
        'md': RAW + 'book/ascii/%s.md' % c['id'],
        'md_raw': RAW + 'book/ascii/%s.md' % c['id'],
        'page': SITE + c['page'],
        'page_raw_html': RAW + 'docs/' + c['page'],
        'story': SITE + 'fig/%sa.html' % slug,
        'story_raw_html': RAW + 'docs/fig/%sa.html' % slug,
        'fig': (SITE + 'assets/fig/' + fslug) if fslug else '',
        'fig_raw_svg': (RAW + 'assets/fig/' + fslug) if fslug else '',
        'fig_width': 760, 'fig_height': 540, 'story_min_height': 1560,
        'full_start': start, 'full_end': offset,
        'sections_index': secs,
    })

open('book/FULL.md', 'w', encoding='utf-8').write(buf)
json.dump({'book': '润泽说 道可道之管子', 'version': ver, 'count': len(index), 'total': TOTAL,
           'license': 'CC BY-NC-SA 4.0', 'author': '润泽（Runze）',
           'full': RAW + 'book/FULL.md', 'full_bytes': os.path.getsize('book/FULL.md'),
           'section_total': sum(len(c['sections_index']) for c in index),
           'sections': SECTIONS, 'pian': {k: len(v) for k, v in by_duke.items()},
           'chapters': index},
          open('book/index.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def _fsize():
    import os
    p = 'book/FULL.md'
    return ('%.1f' % (os.path.getsize(p) / 1048576.0)) if os.path.exists(p) else '—'

lines = ['# 润泽说 道可道之管子', '',
         '> 《管子》四体分卷通释读本：六卷、五十三篇、五十三格；每格固定十四节，'
         '原文依孙诒让《管子间诂》，参校毕沅、王念孙、俞樾；异文入「校勘与句读」，真伪入「真伪与晚出」。', '',
         '## 怎么取（先读这四条再动手）', '',
         '1. 通读：读 `FULL.md`（约 %s MB；' % _fsize() + '章 `##`、节 `###`，可按 index 的字节偏移定点切）。',
         '2. 取单节：`index.json` 的 `chapters[i].sections_index[j]` 给 `start/end`（UTF-8 字节），'
         '对 `FULL.md` 切一刀即得「某篇第九节」，不必吞整篇。', '',
         '3. 定点核查／引用：读 `index.json`，按 id 取 `md_raw`（纯 ASCII 名，图以链接给出）；'
         '回链分两种：机读取文本走 raw（`md_raw`/`page_raw_html`/`fig_raw_svg`，纯文本、跨环境稳）；'
         '人要看图必须走 Pages（`story`/`fig`）——raw 的 html/svg 以 text/plain 返回，打开是源码不是画面。',
         '4. 不要假设 Pages 可达：部分抓取环境会拦 `github.io`；raw 一侧始终可用。', '',
         '## 已知限制', '',
         '- 单篇 md 内两处图以 Markdown 链接给出（raw），SVG 本体在 `fig_raw_svg`。',
         '- `fig`（SVG）为 760×540；图一页内联高度按 1560 px 预留（`story_min_height`）。',
         '- 断语在每篇末「本篇题目」一行；引用时请连断语一并引。',
         '- 图一（故事图／论式图）是 HTML：给读者看必须用 `story`（Pages）；把 `story_raw_html` 贴进渲染器只会得到源码。', '',
         '## 授权与签名', '',
         '- APK 长期沿用 debug 证书（SHA-256 `25bfd298…`），不做正式 release 证书；'
         '代价是保留 `.debug.keystore` 即可覆盖升级，keystore 丢失则同包名无法直升。', '',
         '## 入口', '',
         '- 合卷：%sbook/FULL.md' % RAW,
         '- 索引：%sbook/index.json' % RAW,
         '- 逐篇源文：%sbook/ascii/GZ001.md … GZ053.md' % RAW,
         '- 站点卷首：%sbook.html' % SITE,
         '- 版本：v%s；许可：正文 CC BY-NC-SA 4.0，经文公有领域。' % ver, '',
         '## 逐篇（源文）', '']
cur = None
for it in index:
    if it['pian'] != cur:
        cur = it['pian']
        lines += ['', '### %s（%d 章）' % (cur, len(by_duke[cur])), '']
    lines.append('- %s %s— %s' % (it['id'], it['title'], it['md_raw']))
open('docs/llms.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

print('FULL.md %.1f MB；篇 %d；index %.0f KB；llms %.0f KB'
      % (os.path.getsize('book/FULL.md') / 1048576, len(index),
         os.path.getsize('book/index.json') / 1024, os.path.getsize('docs/llms.txt') / 1024))
