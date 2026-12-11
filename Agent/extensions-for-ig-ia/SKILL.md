---
name: extensions-for-ig-ia
description: 信息搜集与分析的流程与知识库，提供搜集、处理、分析、交付四个阶段的完整做法，以及搜索语法、信息源评价、工具配置等参考。阅读 AGENTS.md 后判定为 T2 或 T3 时必须加载；用户提出深度调研、多源核对、行业报告、竞品对比、文献综述等需求时也应加载，即使对方没有说"调研"二字
metadata:
  author: 欧阳玄枵
  version: "2.5.0"
  source: https://github.com/GISer-Qiu/Information-Gathering_Universal-Solution-for-AI-Agent/tree/9b5668b91e269154e684b674a74fb0a9ae540cba/Agent/extensions-for-ig-ia
---
# IG & IA 信息搜集工作流

### 与 AGENTS.md 的关系
1. `AGENTS.md`规定判档、红线、汇报格式与主要工具矩阵，本 skill 不重复
2. 本 skill 规定判档之后怎么做，两者冲突时以`AGENTS.md`为准

### 档位说明
1. T1 档直接在对话内回答，不使用本 skill；T2档 与 T3档 使用本 skill
2. T2 可灵活裁剪流程但不可省略"（一）搜集"和"（四）处理"阶段；T3 重点阅读"（三）分析"阶段（各阶段说明的存放位置见下文）
3. 判档不确定时从低档起步，升档时告知用户

### 路由表
按顺序执行，每个阶段只读取对应文件，读完再动手

| 阶段 | 读取 skill 的位置 | 输入 | 产出 / 存放位置 |
| --- | --- | --- | --- |
| （一）搜集 | `references/1_search.md` | `用户需求` 即提示词  | `原始信息材料/YYYY.MM.DD - 主题/` |
| （二）处理 | `references/2_dispose.md` | 上一阶段的产出 | `原始信息材料/YYYY.MM.DD - 主题/`内 去噪版HTML或结构化Markdown（含 YAML 元数据） |
| （三）分析 | `references/3_analysis.md` | 上一阶段的产出 | 分析过程与结论 |
| （四）交付 | `references/4_submit.md`   | （依据前三阶段有价值的产出） | `IG IA 交付文件夹/YYYY.MM.DD - 主题.md` |

### 按需查阅
以下为非必读文件，依据实际任务情况灵活读取

| 遇到的情况 | 读取 skill 的位置 |
|---|---|
| 查阅搜索语法、构造搜索式，高效使用搜索引擎搜索信息 | `references/search_engine_grammar_summary.md` |
| 选择信息源和平台，包含国内常见的信息源 | `references/sources.md` |
| `AGENTS.md` 未提及的补充工具 | `references/tools.md` |
| 判断任务需要调用哪个专用 skill（机票和车票、股票、论文、旅游信息等） | `references/tools.md` |
| 读取模板、沉淀经验到记忆文件夹 | `assets/structured_memory_template.md` |

### 硬性要求
1. `原始信息材料/`内的每条markdown文档都必须附YAML元数据
2. 所有结论可溯源，交付文档正文信息使用 markdown 语法标记信息来源、文末附上对应的来源脚注
3. 搜集信息时不要吝啬使用搜索工具，不要超过`AGENTS.md`划定的搜索次数上限即可

### 本 skill 的文件结构
```
extensions-for-ig-ia/
├── SKILL.md
├── references/
│   ├── 1_search.md    ← 阶段一：搜集（步骤 1~3）
│   ├── 2_dispose.md   ← 阶段二：处理（步骤 4~8）
│   ├── 3_analysis.md  ← 阶段三：分析（步骤 9）
│   ├── 4_submit.md    ← 阶段四：交付标准
│   ├── sources.md                        ← 信息源纵向分析
│   ├── search_engine_grammar_summary.md  ← 搜索引擎语法汇总
│   ├── tools.md                          ← 其他可用工具与 skill
│   └── tools/
│       ├── HTML去噪清单.md
│       └── <工具名>/   ← 规划位置，存放后续可能增加的工具的使用方法.md
└── assets/
    └── structured_memory_template.md     ← 记忆沉淀模板
```

### 自行更新
每次的自我维护和更新都必须绝对严谨，向用户提出建议后由用户决定是否更新。以下是相关的说明：
1. 新增工具知识（配置方法、使用细节等）写入`references/tools/<工具名>.md`，并在`tools.md`登记
2. 新增、重命名或删除 references 文件后，同步更新上方路由表与文件结构图，与实际不一致会导致 Agent 读空路径
3. references 单文件尽量不超过 300 行，超过时在开头加目录
4. 本 skill 可以引用 AGENTS.md，与 AGENTS.md 的引用保持单向；AGENTS.md 只按名字引用本 skill，细节不回填
