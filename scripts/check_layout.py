#!/usr/bin/env python3
"""章页排版检查：读 docs/ch/sz###.html，报页高与越栏元素。
用法：python3 scripts/check_layout.py gz024
"""
import sys, json
from playwright.sync_api import sync_playwright

n = sys.argv[1]
path = "file:///home/user/Doubao/chats/38457244671101186/daokedao-guanzi/docs/ch/%s.html" % n
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/local/bin/chromium",
                          args=["--no-sandbox", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 900, "height": 900}, device_scale_factor=2)
    pg.goto(path); pg.wait_for_timeout(600)
    h = pg.evaluate("document.documentElement.scrollHeight")
    bad = pg.evaluate("""() => {
      const w = document.querySelector('.wrap') || document.body;
      const R = w.getBoundingClientRect(); const out = [];
      document.querySelectorAll('.wrap *').forEach(el => {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && (r.right > R.right + 1.5 || r.left < R.left - 1.5)) {
          out.push([el.tagName, el.className, Math.round(r.left), Math.round(r.right)]);
        }
      });
      return out.slice(0, 12);
    }""")
    print(json.dumps({"bad": bad, "h": h}, ensure_ascii=False))
    b.close()
