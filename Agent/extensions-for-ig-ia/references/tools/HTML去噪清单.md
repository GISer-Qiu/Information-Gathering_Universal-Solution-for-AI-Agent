# 网页去噪清单

本文档只管在把完整的 HTML网页交给 AI 解析之前应该删掉哪些元素

## 一、必删（对可见内容零损失）

- `<script>`、`<style>`、`<link>`、`<noscript>`
- HTML 注释
- `<svg>`、`<canvas>`、`<audio>`、`<video>`
- 内联事件属性（`on*`）、内联 `style` 属性
- 隐藏元素（多为弹窗模板、骨架屏；正文型隐藏的例外见下表）

## 二、删前先提取（防误删）

按「什么情况下注意什么」对照执行

| 对象 | 注意 | 处理方式 |
| --- | --- | --- |
| `<img>` | 懒加载站：`src` 为空、占位图或以 `//` 开头 | 把 `data-actualsrc` / `data-src` 填回 `src`，`//` 开头补 `https:` |
| `<iframe>` | 内嵌视频、地图等第三方内容 | 先把 `src` 留作链接，再删元素 |
| `<meta>` | 标题、摘要、作者、发布时间等元信息可能只在这里 | 只留 `description`、`og:title`、`og:image` 等，其余删 |
| `<script>` | 正文或元信息可能以 JSON 藏在 script 里（常见：`js-initialData`、`__NEXT_DATA__`、`__NUXT_DATA__`、`__INITIAL_STATE__`）；发布时间等字段可能由 JS 从 script 数据填充到页面节点 | 删前确认正文与元信息已从 DOM 拿到；拿不到就从 script 的 JSON 里提取后再删 |
| 隐藏元素 | 正文可能初始隐藏、由 JS 展开（典型如微信公众号 `js_content`）；弹窗模板、骨架屏同样是隐藏的 | 隐藏块内含正文文本则只摘样式、保留内容；纯模板直接删 |
| `data-*` 属性 | 图片懒加载地址（先按上行归位）、埋点标记 | 归位后全删 |
| 评论区、推荐流 | 看任务是否需要 | 按需去留 |

## 三、必留

h1-h6、p、img(src+alt)、a(href)、ul/ol/li、table、blockquote、pre/code，以及 article、main 等语义容器。class 与 id 保留，供后续定位。

## 四、骨架参考代码
```python
from lxml import html as lhtml

def denoise(html_str: str) -> str:
    doc = lhtml.fromstring(html_str)

    # 防误删：懒加载图片地址归位
    for img in doc.xpath("//img"):
        src = img.get("data-actualsrc") or img.get("data-src") or ""
        if src.startswith("//"):
            src = "https:" + src
        if src:
            img.set("src", src)

    # 必删标签与注释（iframe 若有内嵌资源，先提取 src 再删）
    for tag in ("script", "style", "noscript", "svg", "link", "meta",
                "canvas", "audio", "video", "iframe"):
        for el in doc.xpath("//" + tag):
            if el.getparent() is not None:
                el.getparent().remove(el)
    for c in doc.xpath("//comment()"):
        if c.getparent() is not None:
            c.getparent().remove(c)

    # 删隐藏元素。注意：正文可能初始隐藏由 JS 展开（如微信公众号 js_content），
    # 调用前先把正文的 visibility:hidden 样式摘掉，本循环才不会误删
    for el in list(doc.iter()):
        st = (el.get("style") or "").replace(" ", "").lower()
        if "display:none" in st or "visibility:hidden" in st:
            if el.getparent() is not None:
                el.getparent().remove(el)

    # 删噪声属性
    for el in doc.iter():
        for a in list(el.attrib):
            if a.startswith("on") or a == "style" or a.startswith("data-"):
                del el.attrib[a]

    return lhtml.tostring(doc, encoding="unicode")
```

## 效果参照

- 知乎专栏：313,891 → 62,737 字符（瘦身 80%）
- 微信公众号：3,955,252 → 13,946 字符（瘦身 99.6%，script 占 97.3%）
