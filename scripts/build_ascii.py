# -*- coding: utf-8 -*-
"""由中文母本生成 book/ascii/ 纯 ASCII 名单篇：图占位替换为 raw 直链，模型可直接读。

用法：python3 scripts/build_ascii.py
自检：grep -c '{{' book/ascii/*.md | grep -v ':0'   # 应无输出
"""
import glob, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
RAW = 'https://raw.githubusercontent.com/q1z2q3-debug/daokedao-guanzi/main/'

n_story = n_fig = 0
for src in sorted(glob.glob('book/GZ[0-9][0-9][0-9]-*.md')):
    cid = re.search(r'(GZ\d{3})', os.path.basename(src)).group(1)
    body = open(src, encoding='utf-8').read()

    def story(m):
        global n_story
        n_story += 1
        key, cap = m.group(1), m.group(2)
        return ('**图一 · 故事图**：%s　[单独打开（raw HTML）](%sdocs/fig/%s.html)'
                % (cap, RAW, key))

    def fig(m):
        global n_fig
        n_fig += 1
        key, cap = m.group(1), m.group(2)
        hits = sorted(glob.glob(os.path.join('assets/fig', key + '-*.svg')))
        if not hits:
            return '**图二 · 义理图**：%s' % cap
        slug = os.path.basename(hits[0])
        return ('**图二 · 义理图**：%s　[原图 SVG（raw）](%sassets/fig/%s)'
                % (cap, RAW, slug))

    body = re.sub(r'\{\{story:(gz[\w-]+)\|([^}]*)\}\}', story, body)
    body = re.sub(r'\{\{fig:(gz[\w-]+)\|([^}]*)\}\}', fig, body)

    dst = os.path.join('book/ascii', cid + '.md')
    open(dst, 'w', encoding='utf-8').write(body)

left = [p for p in glob.glob('book/ascii/*.md') if '{{' in open(p, encoding='utf-8').read()]
print('已出 %d 章；替换 story %d、fig %d；残留占位 %d 篇'
      % (len(glob.glob('book/ascii/*.md')), n_story, n_fig, len(left)))
