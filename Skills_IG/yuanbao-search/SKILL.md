---
name: "yuanbao-search"
description: "腾讯元宝搜索（Tencent Yuanbao Search，WSA）中文互联网实时搜索。用于中文网页、新闻、政策、财经、学术、微信公众号、知乎、公司或人物最新动态、舆情、事实核查；需要实时行情、天气、权威垂直信源，或内置 web_search 不可用、结果不足时，优先使用。调用官方 SearchPro，返回标题、URL、发布时间、站点、摘要和相关性得分。"
version: '1.0'
source: https://github.com/GISer-Qiu/Information-Gathering_Universal-Solution-for-AI-Agent/tree/9b5668b91e269154e684b674a74fb0a9ae540cba/Skills_IG/yuanbao-search
---

# 元宝搜索（Yuanbao Search）

## 这个技能做什么

调用腾讯元宝搜索官方 MCP 端点 `SearchPro`，返回中文互联网和腾讯生态的结构化搜索结果。结果包含标题、URL、发布时间、站点、摘要、正文片段、相关性得分，旗舰版还包含权威度得分和附件子链

## 何时使用

- 用户要求搜索中文网页、新闻、政策、财经、学术、微信公众号、知乎、公司或人物最新动态
- 需要实时信息，例如天气、股价、金价、汇率、赛事、突发事件
- 需要做事实核查、舆情追踪、多源交叉验证，而内置 `web_search` 不可用或结果不足
- 需要腾讯生态的权威垂直信源，例如腾讯新闻、腾讯医典、腾讯地图、腾讯视频等
- 用户明确提到“元宝搜索”“腾讯元宝”“WSA”“腾讯云搜索”“联网搜索 API”

## 何时不用

- 只读本地文件、代码或数据库。
- 需要登录后才能访问的页面，先用浏览器或用户登录态。
- 需要抓取整页正文，本技能只返回搜索摘要和 `content` 片段，全文用 `web_fetch` 或 Scrapling。
- 需要图片、视频、音频素材，用对应的媒体工具。

## 快速开始

以下命令中的 `<SKILL_DIR>` 指本技能目录。在 Windows PowerShell 中运行，路径要加引号。

### 1. 配置密钥（只需一次）

在 Windows PowerShell 中优先运行：

```powershell
& "<SKILL_DIR>\scripts\setup_key.ps1"
```

脚本使用 PowerShell 的隐藏输入，避免 Python `getpass` 在 PowerShell 里用 Ctrl+V 粘贴时只写入控制字符的问题。密钥保存到 `%USERPROFILE%\.yuanbao-search\api_key`，并设置为仅当前用户可读。也可以改用环境变量 `YUANBAO_WSA_API_KEY`，环境变量优先级更高

如果 `setup_key.ps1` 无法运行，再用 Python 备用命令：

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" auth
```

在 PowerShell 提示输入时，用鼠标右键粘贴，不要按 Ctrl+V。不要把密钥粘贴到聊天、日志、SKILL.md 或任何会被提交的文件里

### 2. 执行搜索

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "广州 低空经济 政策" --cnt 10 --full --freshness m3
```

输出为精简 Markdown；需要完整 JSON 时加 `--json`；需要写入文件时加 `--out`。日常搜索默认带 `--full`（附带正文片段）；深度搜索时改用 `--cnt 20 --full`

### 3. 检查端点

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" probe
```

这个命令不需要密钥，返回端点、协议版本和工具清单。用于排查网络或端点问题。

## 参数
| CLI 参数 | API 字段 | 取值 | 说明 |
|-|-|-|-|
| `query` | `Query` | 字符串 | 必填，UTF-8 不超过 1500 字节，约 500 个中英文字符 |
| `--mode` | `Mode` | 0、1、2 | 0 公开网页，1 权威垂直信源，2 混合 |
| `--site` | `Site` | 域名或 `exclude:a.com\|b.com` | 指定站点，或排除最多 5 个站点；只对自然结果生效 |
| `--cnt` | `Cnt` | 10、20、30、40、50 | 返回条数。日常默认 10，深度搜索用 20 |
| `--industry` | `Industry` | gov、news、acad、finance | 政府、新闻、学术、财经 |
| `--freshness` | `Freshness` | dN、mN、yN、日期、日期区间 | 最近 N 天/月/年，或 `YYYY-MM-DD`，或 `YYYY-MM-DD,YYYY-MM-DD` |
| `--json` |/|/| 输出完整 JSON |
| `--out` |/| 文件路径 | 写入文件，不打印到标准输出 |
| `--full` |/|/| Markdown 中附带 `content` 正文片段。日常与深度搜索都要带上 |
| `--max-passage` |/| 整数 | 摘要截断长度，默认 300，0 表示不截断 |

## 常用配方

### 新闻和政策追踪

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "低空经济 政策" --industry news --freshness d7 --cnt 20 --json --out ".\低空经济-新闻.json"
```

### 政府政策原文

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "低空经济 试点 通知" --industry gov --freshness m3 --site gov.cn --cnt 20 --full
```

### 财经和公司动态

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "腾讯 2026 第三季度 财报" --industry finance --freshness m3 --cnt 20 --json
```

### 学术文献

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "urban resilience climate change" --industry acad --freshness y3 --cnt 20 --full
```

学术模式以英文信源为主，中文文献建议再用知网、万方或 Google Scholar 补充

### 微信公众号和知乎

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "广州 城市更新 案例" --site mp.weixin.qq.com --cnt 20 --full
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "GIS 就业 前景" --site zhihu.com --cnt 20 --full
```

### 实时垂直信息

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "广州天气" --mode 1 --freshness d1 --cnt 10 --full
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "贵州茅台 股价" --mode 1 --cnt 10 --full
```

### 混合结果

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "2026 中国 新能源汽车 出口" --mode 2 --cnt 20 --json
```

### 排除低质站点

```powershell
python -X utf8 "<SKILL_DIR>\scripts\yuanbao_cli.py" search "AI 芯片 进展" --site "exclude:sohu.com|163.com" --cnt 20 --full
```

## 输出结构

CLI 会把 MCP 返回的两层 JSON 解析成下面的结构。`Pages` 原本是字符串数组，CLI 已经逐条解析。

```json
{
  "query": "广州 低空经济 政策",
  "version": "standard",
  "msg": "",
  "request_id": "xxxx",
  "count": 10,
  "results": [
    {
      "title": "标题",
      "url": "https://example.com/a",
      "date": "2026/10/23 10:00:00",
      "passage": "标准摘要",
      "content": "动态摘要，极速版不返回",
      "site": "站点名称",
      "score": 0.88,
      "authority_level": 4,
      "favicon": "https://example.com/favicon.ico"
    }
  ]
}
```

字段说明：
1. `score` 是相关性得分，范围 0 到 1，越接近 1 越相关，不代表内容真实
2. `authority_level` 是权威度得分，范围 0 到 5，仅旗舰版返回
3. `content` 是动态摘要，极速版不返回
4. `pics` 是图片列表，极速版不返回
5. `deeplinks` 是附件子链，仅旗舰版且标准 API 支持；MCP 端点当前不返回该字段

## 结果处理规则

1. 先看 `date` 和 `site`，判断信息时效和来源类型。没有日期的结果标注“日期未知”
2. 把 `score` 当作相关性排序依据，不要当作真实性依据
3. 同一主题至少用两个独立来源交叉印证。只有一个来源时，标注“单一信息源，未经交叉印证”
4. 无论是否是转载、二编、聚合站点的结果，都必须打开链接原文阅读全文，用 `web_fetch` 或 Scrapling 抓取
5. 不要把搜索摘要当全文。`passage` 与 `content` 都是搜索引擎生成的片段，可能被改写；Markdown 输出默认还在 300 字处截断（`--max-passage 0` 可关闭，`--json` 无截断）
6. 向用户汇报搜索结果时，在回答的对应位置附上可点击的来源链接（Markdown 链接），让每个结论、每组数据都能就地溯源；不得在结尾统一罗列
7. 结果保存到 IG-IA 的 `原始信息材料/YYYY.MM.DD - 主题/`，原始 JSON 和整理后的 Markdown 分开存放
8. 图片和图表按 IG-IA 的命名规则保存，不要直接把搜索结果里的图片 URL 当本地文件

## 成本控制

1. 日常默认 `--cnt 10`；深度搜索用 `--cnt 20 --full`（官方按调用次数计费，条数加大不增加成本）
2. 一个任务默认不超过 10 次搜索调用。超过时先向用户说明预计费用，得到确认再继续
3. 同一查询不要重复调用。把结果保存到文件，后续从文件读取
4. 深度研究可以分批，每批 5 到 10 条查询，批间留出间隔
5. 官方按量计费：极速版 14 元/千次，标准版 20 元/千次，旗舰版 26 元/千次。单次约 1.4 到 2.6 分钱
6. 控制台活动专区可能有免费额度，具体以控制台为准

## 错误处理

| 错误码 | 含义 | 处理 |
| `UnauthorizedOperation` | 密钥无效，或不是元宝搜索的 WSA API KEY | 重新运行 `auth`，确认密钥来自元宝搜索控制台 |
| `ResourceNotFound` | 服务未开通 | 到元宝搜索控制台开通服务，几分钟后重试 |
| `ResourceUnavailable` | 账号欠费或资源不可用 | 检查腾讯云费用中心，补缴后重试 |
| `RequestLimitExceeded` | 触发限频 | 降低并发，等待后重试 |
| `InvalidParameter` | 参数不合法 | 检查 `Cnt`、`Mode`、`Industry`、`Freshness` |
| `NetworkError` | 网络错误或超时 | CLI 会自动重试 2 次；仍失败时报告用户 |

## 版本差异

1. 极速版不支持 `Mode`、`Cnt`、`Industry`，也不返回 `content` 和 `pics`。
2. 标准版支持 `Mode`、`Cnt`、`Industry`，不返回 `authority_level`。
3. 旗舰版返回 `authority_level`，标准 API 还支持 `Deeplinks`。
4. 如果返回的 `Version` 是 `lite`，而调用时带了不支持的参数，改用只传 `Query` 重试。

## 安全

1. 不要在聊天、日志、命令行历史、SKILL.md 或 Git 仓库中出现密钥。
2. `auth` 命令使用隐藏输入，密钥写入用户目录并限制访问。
3. 如果密钥泄露，立即到元宝搜索控制台删除并重新创建。
4. 不要把搜索结果中的个人信息、未公开数据或付费内容二次分发。

## 参考

需要端点、请求示例、响应示例、计费细节时，读取 `references/api.md`
