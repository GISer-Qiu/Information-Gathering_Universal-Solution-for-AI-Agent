## 一、在正式开始之前

- **声明**: *本文档的**大部分内容都由作者亲自撰写**, 请放心阅读, 由 AI 生成的部分会特别标注*; 引用的外部仓库由对应的开发者维护, 本人概不负责; **多数搜集得到的信息数据受版权保护, 建议不要公开和分发原文件**
- **一句话概括仓库本质**: 一个专为配置 子Agent 而设计, 由 AGENTS.md 文档组织和协调的 skill 和 MCP 工具合集, 用于信息搜集与分析 (非主要功能)
- **行文思路**: 每个标题组成的大纲即为作者编写本文档的思路
- **关于部署**: 不想理解原理, 希望直接部署的, 直接点击[[#如何部署到你的电脑上]]; 希望将本方案依据个人的需求, 选择性启用本方案的部分组件的, 阅读[[#二、设计理念及原因]]
- *本文档的部分组件只支持Windows系统, **尚未适配MacOS**(详见后文说明)*

## 二、设计理念及原因

### （一）本方案的特点

- 以<u>轻量级</u>和<u>渐进式加载</u>的思路来**平衡 token 消耗量 与 质量** (广度, 真实性)
- 在此基础之上实现最大的**通用性**
- 通过即插即用, 组件化(方案中的每个组件都可拆卸) 的手段保证方案的**灵活性**

### （二）关于本方案各组件的说明
#### 基础组件
| 组件 | 用处 | 来源 | 备注 |
|:---:|:---:|:---:|:---:|
| [AGENTS.md](Agent/AGENTS.md) | 锚定 `extension-for-ig-ia`skill 和各个组件在Agent搜集信息时的定位 | @GISer-Qiu | 可根据个人需求调整 markdown 内的搜索次数上限 |
| [`extensions-for-ig-ia`skill](Agent\extensions-for-ig-ia\SKILL.md) | 作为 Agent.md 的扩展, 协调调度搜集工作的各个流程 | @GISer-Qiu | - |
| Kimi 浏览器扩展 及 `kimi-webbridge`skill | 打开浏览器网页、点击按钮、填写表单和提取信息, 完成繁琐网页操作 | [Kimi 浏览器扩展 - 让 AI Agent 使用浏览器](https://www.kimi.com/products/kimi-browser-extension) | **官方当前只支持 Edge / Google Chrome**, Firefox 有社区移植版, 但功能有损失 |
| Scrapling 依赖 及 [`scrapling-official`skill](Skills_IG/scrapling-official/SKILL.md) | 长期或大规模爬取结构相对固定的或有 Cloudflare 防护的网站 | [D4Vinci 的 GitHub项目](https://github.com/D4Vinci/Scrapling) | 不安装会影响其他组件的工作 |
> 方案默认每个AI Agent都自带<u>作为保底工具</u>的 Computer Use, 若没有则需要自己另外加装

#### 其余精选组件
| 组件 | 用处 | 来源 | 特别说明 |
|:---:|:---:|:---:|:---:|
| [`yuanbao-search`skill](Skills_IG\yuanbao-search\SKILL.md) | 由腾讯提供的搜索服务, 每个月2000次免费额度 | @GISer-Qiu, [腾讯云 元宝搜索 控制台](https://console.cloud.tencent.com/wsapi/index?tab=standard) | *Skill 只适用于Windows*, 但 Mac 仍然可以申请 API Key; 超过90天未使用的 Key 会被自动禁用 |
| Tavily MCP | 提供信息搜索服务 (偏向国外的信息) | [API_Key 申请页](https://app.tavily.com/home), [Tavily MCP 文档](https://docs.tavily.com/documentation/mcp) | - |
| [`github-deep-research`skill](Skills_IG\github-deep-research\SKILL.md) | 对任意 GitHub 仓库做多轮深度调研 | [GitHub - deer-flow](https://github.com/bytedance/deer-flow/tree/1c3b816bbb79b18e32a6262dedc662066e947d46/skills/public/github-deep-research) |  |
| [`technology-search`skill](Skills_IG\technology-search\SKILL.md) | 多源新闻聚合器，按热度分(重合度、时效、关键词相关度)排序 | *缺失* | - |
| 股票系列 skill（[`stock-analyzer`skill](Skills_IG\stock-analyzer), [`stock-announcements`skill](Skills_IG\stock-announcements), [`stock-explorer`skill](Skills_IG\stock-explorer)） | 搜集股票的行情、财务估值、公司公告，并给出一份带风险提示的研判结论 | [analyzer](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-analyzer), [announcements](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-announcements), [explorer](https://github.com/netease-youdao/LobsterAI/tree/19f6204566da7ea11f3688d2dea0a6839f2bbbf3/SKILLs/stock-explorer) | - |
| [`12306`skill](Skills_IG\12306\SKILL.md) | 查询出发地至目的地的车次表，可按日期、车型、时段、行程时长、余票等条件筛选 | [@kirorab](https://clawhub.ai/kirorab/skills/12306) | **不能查票价** |
| [`flyai`skill](Skills_IG\flyai\SKILL.md) | 基于飞猪 MCP 的旅行搜索与预订工具，用自然语言查酒店、机票、景点门票、演出赛事 | [@yealexchen](https://clawhub.ai/yealexchen/skills/flyai) | - |
| Paddle MCP | 由百度提供的PDF和图片转markdown文档的服务, 免费用户每日解析页数上限20000页, 单次上限1000页 | [PaddleOCR 官网](https://aistudio.baidu.com/paddleocr), [令牌管理页](https://aistudio.baidu.com/account/accessToken), [PaddleOCR MCP 文档](https://ai.baidu.com/ai-doc/AISTUDIO/bmfl1tnm4) | 这是一个信息处理工具, 不是搜集工具 |

### （三）技术选型及原因

- 剖析模型的能力: 因为模型有视觉、能读文字, 所有我们将搜集得到的信息文字化, 为了让人和 AI 都能阅读与管理信息, 我们选用 markdown 作为最主要的存储信息的格式, 一种即适合人又适合大模型阅读的轻量标记语言
- 怎么知道模型找了什么信息: 在 AGENTS.md 中提醒模型, 交付产物前找到的信息数据都放在 `搜集工作文件夹/`, 有利于提高信息的可溯源性
- 这不只是一个搜集方案: 方案内包含诸多工具, 其中基础工具的功能极其强大, 将它们的排列组合, 还能进一步造出服务于不同领域的工具, 更加个性化

## 三、如何部署到你的电脑上
### （一）环境依赖与扩展
1. Python 3.10 及以上的稳定版环境
> 到哔哩哔哩或YouTube搜索"Python安装教程", 挑选一个视频跟着操作即可, 遇到无法理解的地方让你的 Agent 为你解释. 此处不赘述

2. Scrapling 依赖
参考[项目的安装说明](https://github.com/D4Vinci/Scrapling#installation), 在终端运行这个命令
```
pip install "scrapling[all]"
```
> 虽然全量安装了 scrapling, 但也只建议搭配 skill 使用, 而不刚需 MCP

3. Kimi 浏览器扩展
![官网主页](pictures/Kimi-WebBridge/home-page.png)
（1）如上图所示, 在你的浏览器 (Edge / Google Chrome) 打开 [扩展官网](https://www.kimi.com/products/kimi-browser-extension), 点击"安装浏览器扩展" - "安装"
![指令](pictures/Kimi-WebBridge/website.png)
（2）找到如上图所示的指令, 复制并发送给你的 Agent, 让它帮你部署

### （二）申请API Key (此部分由 AI 辅助编写)

- 本节需要申请三个服务的密钥, 全部免费
- 申请完成后自己妥善保存, 下文第（三）步部署时填入

> ⚠️ 密钥属于敏感信息, 请勿上传到公开网络或分享给他人

#### 元宝搜索
![元宝搜索 API KEY 申请页](pictures/yuanbao/Key_yuanbao.jpg)

1. 打开 [腾讯云 元宝搜索控制台](https://console.cloud.tencent.com/wsapi/index?tab=standard), 登录你的腾讯云账号
2. 顶部切换到 **服务API KEY方式** 标签页
3. 按页面提示依次完成三步:
   - **付费和开通权限** → 选择付费模式并开通元宝搜索服务 (每月有2000次免费额度)
   - **创建服务密钥 API KEY** → 点击 `创建 API KEY` 按钮, 生成以 `sk-` 开头的密钥
   - **接入服务** → 无需自行操作, 交给第3步的部署流程
4. 在下方 **API KEY列表** 中复制完整密钥并保存

#### Tavily
![Tavily API Key 申请页](pictures/Tavily/Key_Tavily.jpg)
1. 打开 [Tavily API Key 申请页](https://app.tavily.com/home), 注册并登录 (支持第三方账号直接登录)
2. 在 **Overview** 页面找到 **API Keys** 区域, 点击右侧 **`+ Create API key`** 按钮
3. 生成并保存密钥 (默认密钥名为 `default`)

> 100 RPM 由所有 Key 共享, 表示每分钟最多100次请求

#### PaddleOCR
![PaddleOCR 首页, 点击 MCP 按钮](pictures/Paddle/1.Paddle首页.jpg)
1. 打开 [PaddleOCR 官网](https://aistudio.baidu.com/paddleocr), 登录你的百度账号
2. 首页点击 **`MCP`** 按钮, 弹出 **MCP调用** 窗口
![MCP调用窗口与获取令牌入口](pictures/Paddle/2.申请.jpg)
3. 勾选 **`使用我的AI Studio 访问令牌`**, 点击提示文字中的 **`点击获取令牌`** 链接
![首次使用需完善个人信息](pictures/Paddle/3.完善信息.png)
4. 首次使用会弹出 **完善信息** 表单, 按实际情况填写 (姓名、昵称、手机号、身份等) 后提交
![AI Studio 访问令牌管理页](pictures/Paddle/4令牌管理页.png)
5. 页面跳转到 [AI Studio 访问令牌管理页](https://aistudio.baidu.com/account/accessToken), 点击操作列的眼睛图标查看令牌, 自行保存

### （三）最后一步
将以下提示词复制给你的AI Agent, 让它帮你完成配置:
```text
地址：https://github.com/GISer-Qiu/Information-Gathering_Universal-Solution-for-AI-Agent
请将此仓库克隆到本地，查看仓库下的 部署.md，按照文档内的要求帮我全量部署，你自己探测环境，只在需要填写密钥（yuanbao、Tavily、Paddle）的环节让我填入
```

## 四、后续优化的方向
### （一）持续优化
当前, token 的消耗量和质量仍有提升空间. 如何在降低 token 消耗量的同时保障质量, 是本方案重点持续思考的方向

### （二）关于视频解析
1. 当前流行的做法是"视频抽帧 + 模型解析音频"
- 前者可以配合视频下载器 (目前已有成熟解法), 在切割音频和视频后, 通过特定的 skill 实现. 难点在于如何识别同一个音频中不同人的发言
- 后者, 我们可以本地部署语音模型 (同样是为了降低 token 消耗量), 为 AI Agent 提供可调用的接口. 这并不需要多么高的算力, 甚至可以直接跑在CPU上
2. 最根本的解决办法是研发可同时识别文本, 图像, 音频, 视频的全模态模型

### （三）关于音频搜集 (本节由 AI 辅助生成)
音频内容的难点与视频相同: 声音无法被搜索引擎索引, 搜集后仍需转录成文字才能被 Agent 使用, 所以转录方案仍可与上一节共用, 本节只需要解决如何拿到音频文件本身这一个问题

获取路径按优先级排列:
1. 播客的 RSS 订阅源. 播客行业建立在开放协议之上, 绝大多数节目提供公开的音频直链, 用 feedparser (解析 RSS 的 Python 库) 读取订阅源, 再用 requests 直接下载, 全程不触发反爬, 最适合做成 skill
2. yt-dlp (开源命令行下载器). 支持上千个站点, `yt-dlp -x` 一条命令即可抽取音轨并保存为 mp3, 适合目标站点不固定的场合
3. 浏览器操作兜底. 国内部分平台不提供直链, 用 Kimi 扩展或 Scrapling 打开播放页, 从网络请求中提取音频地址; 电台直播等持续音频流可用 ffmpeg 直接录制

### （四）关于可规范化之处与确定性
由于大模型基于权重的最高概率而非确定的输出, AGENTS.md 和 `extensions-for-ig-ia`skill 也无法强制让 AI Agent 按照既定的规则生成产物, 只能尽量保证, 这是大模型的通病. 为此, 我们只能寄希望于通过自己编写程序来解决这个问题. 当然, 这是很久很久之后的事情了. 
