# -*- coding: utf-8 -*-
"""产物守门：模板符/占位键静默放过是本项目已发作两次的同类 bug，构建末尾一律卡死。

查：
  1. book/ascii/*.md、book/FULL.md、book/index.json、docs/llms*.txt 不得含 {{ 或 __KEY__；
  2. docs/**/*.html、*.svg 剥掉 <pre><code>、<script>、<style> 后不得含上述；
  3. 合卷结构：255 个 ^## CJ、3570 个 ^###，且每个 full_start 落在 ^## GZxxx 上；
  4. APK 资产（若已生成）同规则。
退出码 0 通过，1 见问题清单。
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BAD = re.compile(r'({{|\}\}|__[A-Z][A-Z0-9_]*__)')
fails = []

def scan(path, text, strip_code=False):
    if strip_code:
        text = re.sub(r'<pre[\s\S]*?</pre>', '', text)
        text = re.sub(r'<script[\s\S]*?</script>', '', text)
        text = re.sub(r'<style[\s\S]*?</style>', '', text)
    for m in BAD.finditer(text):
        line = text[:m.start()].count('\n') + 1
        fails.append('%s:%d  %s' % (path, line, text[max(0, m.start() - 30):m.start() + 30].replace('\n', ' ')))

for p in sorted(glob.glob('book/ascii/*.md')) + ['book/FULL.md', 'book/index.json'] \
        + glob.glob('docs/llms*.txt'):
    if os.path.exists(p):
        scan(p, open(p, encoding='utf-8').read())

for p in glob.glob('docs/**/*.html', recursive=True) + glob.glob('docs/**/*.svg', recursive=True):
    scan(p, open(p, encoding='utf-8').read(), strip_code=True)

for p in glob.glob('dist/apk-*/app/src/main/assets/**/*.html', recursive=True):
    scan(p, open(p, encoding='utf-8').read(), strip_code=True)

# 结构不变量（以 chapters.json 为准，不写死数）
N = 64
if os.path.exists('book/chapters.json'):
    _meta = json.load(open('book/chapters.json', encoding='utf-8'))
    N = sum(1 for c in _meta['chapters'] if os.path.exists('book/ascii/%s.md' % c['id']))
full = open('book/FULL.md', encoding='utf-8').read() if os.path.exists('book/FULL.md') else ''
n_cj = len(re.findall(r'^## GZ\d{3}', full, re.M))
n_sec = len(re.findall(r'^### ', full, re.M))
if full:
    if n_cj != N:
        fails.append('FULL.md 章标题 %d ≠ %d' % (n_cj, N))
    if n_sec != N * 14:
        fails.append('FULL.md 节标题 %d ≠ %d' % (n_sec, N * 14))
if os.path.exists('book/index.json'):
    d = json.load(open('book/index.json', encoding='utf-8'))
    if d.get('count') != N:
        fails.append('index.json count %s ≠ %d' % (d.get('count'), N))
    if os.path.exists('book/FULL.md'):
        raw = open('book/FULL.md', 'rb').read()
        for c in d['chapters']:
            seg = raw[c['full_start']:c['full_start'] + 10].decode('utf-8', 'ignore')
            if not seg.startswith('## ' + c['id']):
                fails.append('index 偏移错位：%s 处为 %r' % (c['id'], seg))
                break
            secs = c.get('sections_index') or []
            if len(secs) != 14:
                fails.append('节数 %s = %d ≠ 14' % (c['id'], len(secs)))
                break
            if not raw[secs[0]['start']:secs[0]['start'] + 4].startswith(b'### '):
                fails.append('节偏移错位：%s 首节为 %r' % (c['id'], raw[secs[0]['start']:secs[0]['start'] + 8]))
                break
            if secs[-1]['end'] > c['full_end']:
                fails.append('节越章界：%s' % c['id'])
                break
    if len(d['chapters']) != N:
        fails.append('index.json 条目 %d ≠ %d' % (len(d['chapters']), N))


# 故事图空壳检查：本仓曾因 body 未拼接，GZ005–GZ018 故事页只剩页眉页脚（1884 字节、零分幕）
for p in sorted(glob.glob('docs/fig/gz*.html')):
    t = open(p, encoding='utf-8').read()
    n_act = t.count('<div class="act')
    if n_act < 4:
        fails.append('故事图空壳：%s 仅 %d 幕、%d 字节' % (p, n_act, len(t.encode('utf-8'))))
    if len(t.encode('utf-8')) < 4500:
        fails.append('故事图过薄：%s %d 字节' % (p, len(t.encode('utf-8'))))
    for tag in ('class="effect"', 'class="src"', 'class="tl"', 'class="after"', 'class="howto"'):
        if tag not in t:
            fails.append('故事图缺块：%s 无 %s' % (p, tag))

# 软提示（不阻断）：经文暂阙的格，构建末尾列清单，供统一回填
warns = []
for p in sorted(glob.glob('book/GZ*.md')):
    t = open(p, encoding='utf-8').read()
    if '经文此本未收' in t or ('本年经文' in t and '暂阙' in t):
        warns.append(os.path.basename(p).split('-')[0])

print('守门：%d 项问题' % len(fails))
if warns:
    print('提示：%d 格经文未收待回填 —— %s' % (len(warns), '、'.join(warns)))
for f in fails[:20]:
    print(' -', f)
raise SystemExit(1 if fails else 0)
