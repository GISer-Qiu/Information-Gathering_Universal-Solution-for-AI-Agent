
description: 利用成熟的概念与技术 (如skill), 为 AI Agent 下的 子 Agent(部分厂家也称作"专家")配置 提供一个一站式, 可持久化使用的信息搜集配置方案. 适用于市面上大多数 AI Agent; 适合使用不原生支持联网搜索的大模型, 需要经常搜集各个领域的不同类型(纯文本, PDF等) 的信息的人群
version: "1.0"

### 一、在正式开始之前

- **声明**：*本文档的**大部分内容都由作者亲自撰写**, 请放心阅读, 由 AI 生成的部分会特别标注*；引用的外部仓库由对应的开发者维护, 本人概不负责
- **一句话概括仓库本质**：一个专为配置 子Agent 而设计, 由 Agents.md 文档组织和协调的 skill 和 MCP 工具合集
- 由每个标题组成的大纲即为本markdown文档的行文思路
- 不想理解原理, 希望直接部署的, 直接点击[[#如何部署到你的电脑上]]; 希望将本方案依据个人的需求, 选择性启用本方案的部分组件的, 阅读[[#设计理念及原因]]
- *本文档的部分组件只支持Windows系统, **尚未适配MacOS**(详见后文说明)*

### 二、设计理念及原因

#### 本方案的特点

- 以<u>轻量级</u>和<u>渐进式加载</u>的思路来**平衡 token 消耗量 与 质量** (广度, 真实性)
- 在此基础之上实现最大的**通用性**
- 通过即插即用, 组件化(方案中的每个组件都可拆卸) 的手段保证方案的**灵活性**

#### 关于本方案各组件的说明
##### 基础组件
| 组件 | 用处 | 来源 | 备注 |
|:---:|:---:|:---:|:---:|
| [Agent.md]() | 锚定 `extension-for-ig-ia`skill 和各个组件在Agent搜集信息时的定位 | @GISer-Qiu | 可根据个人需求调整 markdown 内的搜索次数上限 |
| `extensions-for-ig-ia`skill | 作为 Agent.md 的扩展, 协调调度搜集工作的各个流程 | @GISer-Qiu | - |
| Kimi 浏览器扩展 及 `kimi-webbridge`skill | 打开浏览器网页、点击按钮、填写表单和提取信息, 完成繁琐网页操作 | [Kimi 浏览器扩展 - 让 AI Agent 使用浏览器](https://www.kimi.com/products/kimi-browser-extension) | - |
| Scrapling 依赖 及 [`scrapling-official`skill]() | 长期或大规模爬取结构相对固定的或有 Cloudflare 防护的网站 | [D4Vinci 的 GitHub项目](https://github.com/D4Vinci/Scrapling) | 不安装会影响其他组件的工作 |
> 方案默认每个AI Agent都自带<u>作为保底工具</u>的 Computer Use, 若没有则需要自己另外加装

##### 其余精选组件
| 组件 | 用处 | 来源 | 特别说明 |
|:---:|:---:|:---:|:---:|
| [`yuanbao-search`skill]() | 由腾讯提供的搜索服务, 每个月2000次免费额度 | @GISer-Qiu, [腾讯云 元宝搜索 控制台](https://console.cloud.tencent.com/wsapi/index?tab=standard) | *Skill 只适用于Windows*, 但 Mac 仍然可以申请 API Key; 超过90天未使用的 Key 会被自动禁用 |
| Tavily MCP | [API_Key 申请页](https://app.tavily.com/home), [Tavily MCP 文档](https://docs.tavily.com/documentation/mcp) |  | - |
| [`github-deep-research`skill]() | 对任意 GitHub 仓库做多轮深度调研 | [GitHub - deer-flow](https://github.com/bytedance/deer-flow/tree/1c3b816bbb79b18e32a6262dedc662066e947d46/skills/public/github-deep-research) |  |
| [`technology-search`skill]() | 多源新闻聚合器，按热度分(重合度、时效、关键词相关度)排序 | *缺失* | - |
| 股票系列 skill（[`stock-analyzer`skill](Skills_IG\stock-analyzer), [`stock-announcements`skill](Skills_IG\stock-announcements), [`stock-explorer`skill](Skills_IG\stock-explorer)） | 搜集股票的行情、财务估值、公司公告，并给出一份带风险提示的研判结论 | [analyzer](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-analyzer), [announcements](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-announcements), [explorer](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-explorer) | - |
| `12306`skill | 查询出发地至目的地的车次表，可按日期、车型、时段、行程时长、余票等条件筛选 | [@kirorab](https://clawhub.ai/kirorab/skills/12306) | **不能查票价** |
| `flyai`skill | 基于飞猪 MCP 的旅行搜索与预订工具，用自然语言查酒店、机票、景点门票、演出赛事 | [@yealexchen](https://clawhub.ai/yealexchen/skills/flyai) | - |
| Paddle MCP | 由百度提供的PDF和图片转markdown文档的服务, 免费用户每日解析页数上限20000页, 单次上限1000页 | [PaddleOCR 官网](https://aistudio.baidu.com/paddleocr), [令牌管理页](https://aistudio.baidu.com/account/accessToken), [PaddleOCR MCP 文档](https://ai.baidu.com/ai-doc/AISTUDIO/bmfl1tnm4) | 这是一个信息处理工具, 不是搜集工具 |

#### 技术选型及原因

- 模型有视觉、能读文字 → 文字化 & 保留可读性与易管理性 → markdown 文档, 一种即适合人又适合大模型阅读的轻量标记语言
- 创建 `搜集工作文件夹/` → 提高可溯源度
- 基础工具排列组合 → 形成不同领域的专用工具

### 三、如何部署到你的电脑上
#### 1. 环境依赖
- Python 3.10 及以上的稳定版环境
- Scrapling 依赖
- 浏览器扩展
#### 2. 申请API Key
元宝搜索
Tavily
PaddleOCR

#### 3. 最后一步
将以下提示词复制给你的AI Agent, 让它帮你完成配置:
```text
地址：https://github.com/GISer-Qiu/Information-Gathering_Universal-Solution-for-AI-Agent
请将此仓库克隆到本地，查看仓库下的 部署.md，按照文档内的要求帮我全量部署，你自己探测环境，只在需要填写密钥（yuanbao、Tavily、Paddle）的环节让我填入
```

### 四、后续优化方向
#### 持续优化
token 消耗量 和 质量 (广度, 真实性)

#### 关于视频解析


#### 关于音频搜集


#### 可规范化之处与确定性


|  |  |  |  |
[]()