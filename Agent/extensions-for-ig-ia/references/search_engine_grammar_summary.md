# 搜索引擎语法汇总

#### 语法说明
1. 限定关键词（英文双引号 `""`）：强制完整匹配关键词，排除拆分或同义词干扰。
2. 限定标题（`intitle:`/`allintitle:`）：`intitle:`要求标题包含指定关键词；`allintitle:`要求标题同时包含多个 关键词
3. 限定正文（`intext:`）：要求文章正文包含指定关键词，常与其他语法组合。
4. 限定网址（`inurl:`）与限定站点（`site:`）：`inurl:`要求 URL 含特定字符；`site:`限定来自指定域名
5. 限定图片尺寸（`imagesize:宽x高`）：精确获取指定分辨率图片
    例如，`Elon Musk imagesize:2560x1440`
6. 限定文件格式（`filetype:`）：文档搜索案例 `大语言模型 filetype:pdf`、`母婴行业2023 filetype:pdf`；图片搜索案例 `关键词 filetype:png`（支持 JPG/GIF/BMP/SVG/WebP/RAW 等格式）

#### 三大搜索引擎对以上索引语法的适配程度

| 语法            | 谷歌              | 必应             | 百度       | 要点与注意                                                                    |
| ------------- | --------------- | -------------- | -------- | ------------------------------------------------------------------------ |
| `""` 引号       | 支持              | 支持             | 支持       | 统一用半角英文引号。Google 偶尔对引号结果做近似展示，出现"缺少 XX"提示需复核                             |
| `intitle:`    | 支持，可串联          | 支持，可串联         | 支持，匹配较宽松 | 只约束紧跟其后的那一段内容，不是整条查询。限标题多个词写作 `intitle:词1 intitle:词2`                    |
| `allintitle:` | 支持              | 不支持            | 不支持      | 仅 Google 有该语法                                                            |
| `intext:`     | 支持              | 不支持            | 不支持      | 仅 Google 有 `intext:`                                                     |
| `inurl:`      | 支持              | 支持             | **未知**   | 含义是 URL 含该字样，不保证结果来自对应站点                                                 |
| `site:`       | 支持域名、子域名、顶级域    | 支持，另支持不超过两级的目录 | 支持       | 多站点不能用斜杠并列。写法为 `(site:a.com OR site:b.com)`，谷歌必应支持 OR 配对，百度不支持括号，建议分开查   |
| `imagesize:`  | 仅图片搜索支持         | 不支持            | 不支持      | 必应、百度改用界面筛选                                                              |
| `filetype:`   | 文档类格式稳定，图片类部分可用 | 支持，格式更多        | 仅文档类     | 只按扩展名筛文件，`filetype:png` 不保证透明。找透明图用 `关键词+透明+png`，配合 pngimg、cleanpng 等图库站 |
补充几处格式支持面的细节：
- 谷歌文档类稳定支持 pdf、doc、ppt、xls、rtf、txt，docx、pptx、xlsx 等也常可用；图片类 jpg、png、gif 可用，svg、webp 等不稳定
- 必应支持索引的格式更多
- 百度仅文档类，支持 doc、xls、ppt、pdf、rtf、txt，不支持图片格式筛选

*索引语法可能会改变，需注意信息的时效性，遇到错误时及时纠正*
> 必应搜索引擎的语法解析参考官网 [Advanced search keywords | Microsoft Support](https://support.microsoft.com/en-us/bing/advanced-search-keywords) 或 GitHub 项目 [Bing-Search-Operators-Cheatsheet: A comprehensive, fact-checked reference of all Bing search operators, their syntax, reliability status, and OSINT use cases](https://github.com/Provereno-Media/Bing-Search-Operators-Cheatsheet) (截止至2026年9月，该项目仍在由 Provereno-Media 维护)
