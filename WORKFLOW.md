# 工作流 · 一格一推

## 一　写一格

1. `book/GZ###-<卷名>·<篇名>.md`：十四节，`## ` 恰 14 行，`**` 必成对，不用弯引号，不用外文，末附两个标记 `{{story:gz###a|…}}`、`{{fig:gz###b-<slug>|…}}`。
2. 图一：`assets/story/gz###a.html`，`DATA["gz###a"]=dict(...)` 插入 `scripts/build_story_gz.py` 的 DATA 区（在 `if __name__ == "__main__":` 之前）。
3. 图二：`assets/fig/gz###b-<slug>.svg`，由 `scripts/gen_gz_fig.py` 的 `fig()` 生成（cid 不带 b）。

## 二　出图

```bash
python3 scripts/build_story_gz.py gz###a
python3 - <<'P'
import sys; sys.path.insert(0,'scripts')
from gen_gz_fig import fig
fig("gz###","<slug>","<题>","<导读>",[("<h>","<t>")]*3,"<列表题>",["<行>"]*4,["<h>","<t>","<s>"],"<注>","<断语>","<章号>")
P
```

## 三　发布一格

```bash
python3 scripts/gz_publish.py --cid gz### --ver 0.1.N --name "<篇名>" \
  --duan "<断语>" --slug <slug> --acts <幕数> --note "<要点一；要点二>"
```

内部依次：build_ascii → build_llm_bundle → cp FULL → build_book → build_site → gate → check_layout → git commit/push。

## 四　收卷与终卷

- 每卷末写 `book/卷末小结-卷N.md`，版本 +1，重建重建。
- 五卷齐后写 `book/卷末小结-卷五.md`（并全书终），出 APK（见 `runze-daokedao-apk` 技能），挂总站 `runze-daokedao/build.py` 的 `BOOKS` 与 `APK_BOOKS`。

## 五　红线

- raw 链接必含 `book/` 段；页眉书名不得残留他书字样。
- 卷末小结内链用 `ch/gz0xx.html`（站点 book.html 在根，不加 `../`）。
- 判否之稿不销毁：撤出正文，另存 `archive/` 并标存疑。
