# SciKnot-ccfa-skills —— 联动 CCFA-Skills 的可定制 LLM 科研知识库构建蓝本

> **Sci**ence + **Knot**(绳结)+ **ccfa**(CCFA-Skills 联动):
> [SciKnot](https://github.com/NianDouBao777/SciKnot) 让智能体把散落的科研知识打成"来源可溯、位置可归、生命周期可管"的结;
> **SciKnot-ccfa-skills 在此之上再架一层操作层**——把论文写作、评审、rebuttal、绘图、投稿检查、
> idea 评审、文献检索、实验设计这些**科研动作**,交给计算机专业的 CCFA-Skills 技能家族(18 个 ccf-* 技能),
> 并用法则把两层焊死:**知识层管"知识",操作层管"动作",谁都不越界。**

**SciKnot-ccfa-skills 是什么?** 计算机领域内，与具体研究内容无关的「知识库构建蓝本」:
填一张定制化清单(含 CCFA 联动开关),跑一条命令,你就拥有一座由智能体维护、会每周自我体检、
永不丢失知识、且**科研动作自动路由到专业技能**的个人科研知识库。

当前版本:v0.1.0;继承 SciKnot v0.1.1 的全部机制(按需记忆、文件关系四态、语义索引层等),
新增 CCFA-Skills v0.13.0 联动层(见 [CHANGELOG.md](CHANGELOG.md))。

## 目录

- [与 SciKnot 的区别:一句话 + 一张表](#与-sciknot-的区别一句话--一张表)
- [为什么需要 SciKnot-ccfa-skills](#为什么需要-sciknot-ccfa-skills)
- [构建逻辑:七层设计](#构建逻辑七层设计)
- [亮点设计](#亮点设计)
- [快速开始(两种路径)](#快速开始两种路径)
- [仓库结构与生成的库](#仓库结构与生成的库)
- [日常使用指南](#日常使用指南)
- [文档导航](#文档导航)
- [关于「为什么只适配了 CCFA-Skills」](#关于为什么只适配了-ccfa-skills)
- [上游致谢与许可证](#上游致谢与许可证)
- [作者的碎碎念](#作者的碎碎念)

## 与 SciKnot 的区别:一句话 + 一张表

> **一句话**:SciKnot 解决"知识怎么存得住、查得到、信得过";SciKnot-ccfa-skills 在它的基础上
> 再解决"计算机领域科研动作怎么做才专业、可审计"——通过联动 CCFA-Skills 技能家族,并用**强制实调、
> 三接口隔离、产物工作台、人工评审更新门禁**四条法则约束联动,保证两个体系长期稳定共存。

| 维度      | [SciKnot](https://github.com/NianDouBao777/SciKnot)                           | **SciKnot-ccfa-skills(本项目)**                                                                 |
|:------- |:-------------------------------------------------------------------------- |:-------------------------------------------------------------------------------------------- |
| 定位      | LLM 科研知识库构建蓝本                                                              | SciKnot 知识库 × CCFA-Skills 科研技能的**联动蓝本**                                                      |
| 架构      | 三层(L1 Raw / L2 Wiki / L3 Schema)+ 可选 L4 语义索引                               | 三层知识层 **+ 操作层**(本地 17 技能 + ccf-* 18 技能),双层分离                                                 |
| 技能      | 17 个本地技能(知识生命周期 + 科研场景)                                                    | **17 本地 + 18 个 ccf-***:写作/评审/rebuttal/绘图/投稿/idea/检索/实验/审计/编排                                 |
| 论文摄入    | 12 步框架,与用户讨论                                                               | **分级流水线**:相关性两段判定(ccf screening)+ 分级精读(ccf-paper-reviewer + tiers 分级 prompt)+ 静默编译入库 + 范文卡提炼 |
| 核心铁律    | 11 条                                                                       | **12 条**(新增铁律 12:ccf 场景必须实调,不得由本地技能代做)                                                       |
| 科研动作质量  | 依赖智能体通用能力临时代做                                                              | **强制路由到专业 ccf-* 技能**(M1–M17 场景表),产物带留痕、可审计                                                   |
| 知识/产物边界 | Wiki 与 Raw 两级隔离                                                            | 新增 **Working/ 产物工作台 + 每轮"产物入库清单"勾选**,ccf 永不直写库                                               |
| 冲突仲裁    | 规则路由                                                                       | 规则路由 **+ 仲裁链 P0–P5**(诚信与安全 > 用户指令 > 知识 > 流程 > 格式)                                            |
| 配置层     | 无                                                                          | 新增 **skill-config/**(ccfa 规则/tiers 分级 prompt/偏好)与 **examples/**(范文库)                         |
| 定制化清单   | 7 段 | 同左 **+ ccfa 段**(联动开关/版本/档位/偏好/范文策略/更新门禁)                                                     |
| 外部依赖    | 无                                                                          | CCFA-Skills v0.13.0(MIT)**bundle 分发 + 版本锁定 + 永不自动更新**;一键关闭回退纯 SciKnot 形态                     |

## 为什么需要 SciKnot-ccfa-skills

做科研的人大多经历过这些:

- 论文在硬盘里吃灰,读过的结论两周后就忘,写 Related Work 时重新翻 PDF;
- 前人工作调查不全,即使 Zotero 中已有相关论文却没注意,导致重复工作;
- 想法散落在对话记录、会议纪要、草稿纸里,选题时无据可依;
- 直接让 AI 帮忙记笔记,结果它幻觉、断链、越攒越乱,最后不敢信;
- **更针对性的痛点**：让通用AI写个 related work、画张架构图、审一篇稿、评一个 idea——
  质量忽高忽低,过程不可复现,出错了不知道错在哪一步。

SciKnot 已经解决了前四类(知识流进结构化知识库,AI 只按规则编译、按门禁校验)。
SciKnot-ccfa-skills 解决第五类:**科研动作不再交给通用能力临时代做,而是强制路由到
CCFA-Skills 的专业技能**——每个动作有固定的 preflight 链(去防御性 → 通用规则 → 本库定制规则 → 目标技能)、
有强制实调条款(铁律 12)、有产物入库清单留痕,质量稳定、过程可审计。
同时,ccfa 的产物(稿件、图、审稿意见、实验设计)与知识库严格隔离——**知识只进知识库,产物只进工作台**。

## 构建逻辑:七大设计

### ① 三层知识库架构与所有权(防污染的骨架)

![SciKnot-ccfa-skills 双层架构与数据流](assets/architecture.svg)

- **L1 原始层(Raw)**:论文只存「源卡」(元数据 + 存放地址),永不存全文;
- **L2 编译层(Wiki)**:智能体把原始材料编译成结构化知识页,人类只读、探索;
- **L3 Schema 层**:核心铁律 + 规则细则,人类与智能体共同演化——**所有权即防污染:人不动 L2,AI 不动 L1**;
- **L4 语义索引层(可选)**:embedding 向量索引加速检索,失败自动回退关键词检索,**确定性核心永远不变**。

### ② 操作层:联动 CCFA-Skills(本项目核心)

知识层之外再架一层操作层,各管一摊、互不越界:

- **本地 llm-wiki 17 技能** = 知识生命周期(摄入/查询/体检/维护/归档/论文流水线编排);
- **ccf-* 18 技能**(CCFA-Skills v0.13.0,MIT)= 科研动作(写作/评审/rebuttal/绘图/投稿/idea/检索/实验/审计/编排);
- **默认路由**:知识生命周期永远本地,ccf 定义的动作永远 ccf-*,论文阅读走分级流水线;
- **三接口**:ccf 只经 query 读库、observe 提案入库(L0/L1/L2)、examples 取范文 few-shot;
- **产物隔离**:一切 ccf 一次性产物落 `Working/`(gitignore),每轮以「产物入库清单」由你勾选去留;
- **更新门禁**:ccf-* 永不自动更新,升级是人工评审事件(diff 复核 → 官方安装器重装 → 重验流水线)。

### ③ 强制实调条款(铁律 12):科研动作不糊弄

"写 related work、审稿、评 idea、画图、投稿检查"等 17 类场景(M1–M17)**必须实际调用对应 ccf-* 技能**,
不得由本地技能、编排器或"我自己的通用能力"代做;不得以省 token、"大概已知"为由跳过;
每轮产物清单首列写明实际调用技能,没写即视为跳过;确因环境无法调用须显式标注、当轮告知、记 log 偏差。
判定口诀只有一句:**产物是"要交出去的判断或交付物"→ 必须实调 ccf;产物是"库内知识或库状态"→ 走本地。**

### ④ 论文分级阅读流水线:每篇论文按相关度读

- 三层相关性(高/中/低)1:1 映射 importance A/B/C 与批判读/精读/筛读;
- 两段判定:本地粗判(标题+摘要,读前三问)→ ccf-literature-searcher screening 详判(对照库内脉络);
- 分级精读:ccf-paper-reviewer scientific review + tiers 分级 prompt(paper-medium 精读 1–8 / paper-high 批判读 12 步);
- 静默编译入库(L0):源卡 + 摘要页 + 联动页自动完成,门禁照跑;读完必提炼范文卡进 examples/。

### ⑤ 规则分层路由 + 仲裁链:规则与冲突永远去对的地方

新规则按"危险或丢人"四步路由落位(铁律/Schema/技能/Wiki);两个技能家族冲突时按
**仲裁链 P0–P5** 裁决:学术诚信与安全铁律 > 用户指令 > 知识(源卡 > 用户口述 > ccf > 模型记忆)

> 流程 > 格式——任何指令(含你的指令)不得覆盖 P0。

### ⑥ 蓝本与实例分离:一张清单全定制(含 ccfa 段)

研究领域、用哪个智能体、用不用 Zotero、推不推个人 GitHub、装哪些 Obsidian 插件、
全部阈值参数、以及 **CCFA 联动开关/版本/档位/偏好/范文策略**——全部写进一张带注释的
customize.yaml,由生成器 bootstrap.py 渲染成**你自己的**知识库。渲染完成后,
生成器会用库自带的工具跑一遍完整维护门禁——**出生即健康**。想不要 ccfa 联动?
一行 `enabled: false` 回退纯 SciKnot 形态。

### ⑦ 治理机制全家桶(继承 SciKnot,与领域无关)

按需记忆存取(冷启动四件套 + 候选召回→只读候选)、文件关系四态审查(全新/重复/扩展/矛盾,
矛盾显式提示你裁决)、时效性分级(frontier/current/aging/classic)、三层遗忘阶梯(只遗忘不删除)、
10-source 覆盖度门槛、树形图谱拓扑、运行安全协议、每周体检中文报告、规模拐点预案、
git 维护门禁 + 隐私审计——全部默认参数来自一套真实运转的科研知识库的实践。

## 亮点设计

| 亮点                 | 一句话说明                                                       |
|:------------------ |:----------------------------------------------------------- |
| 🔗 CCFA-Skills 联动  | 18 个 ccf-* 科研技能 bundle 随附、版本锁定;科研动作自动路由、强制实调(铁律 12)         |
| 📑 论文分级流水线         | 相关性两段判定 + ccf 分级精读 + 静默编译入库 + 范文卡提炼,importance 自动映射         |
| 🚧 产物工作台           | ccf 产物一律落 Working/ + 每轮"产物入库清单"勾选入库,知识与产物严格隔离               |
| ⚖️ 仲裁链 P0–P5       | 诚信与安全铁律 > 用户指令 > 知识 > 流程 > 格式,冲突时取更严、留痕审计                   |
| 🛡️ 学术诚信十条(P0)     | 不伪造/不篡改/不美化、不虚构引用、人担最终责任;任何指令(含你的指令)不得覆盖                    |
| 📖 12 步论文精读框架      | 读前自动判断阅读深度(筛读/精读/批判),§5 方法着重展开,claim↔证据表逐条对照                |
| ⏳ 时效性分级 freshness  | frontier/current/aging/classic 四档;查询优先新证据,陈旧结论主动提示          |
| 🗄️ 三层遗忘阶梯         | 知识只遗忘、不删除:legacy 淡出 / 两级制归档 / superseded 标注,全部可逆可审计         |
| 🎯 10-source 覆盖度门槛 | 源卡不满 10 篇时,所有库内结论明确标注"仅作参考"——挡住 AI 幻觉结论当决策依据                |
| 🧠 按需记忆存取          | 冷启动只读规则+导航四件套,知识页候选召回→只读候选(≤5 页/轮)——token 花在刀刃上             |
| 🔀 文件关系四态审查        | 全新/重复/扩展/矛盾;矛盾显式提示你裁决,周检+季检双重审计                             |
| 🔎 语义索引层(可选 L4)    | embedding 加速检索与 token;失败自动回退,确定性核心(wiki_tool.py 纯标准库)不变     |
| 📅 每周体检报告          | 四段式:需要你确认 / 我在跟踪 / 本周新发现 / 已解决,你只读前三节                       |
| 🚦 git 维护门禁 + 隐私审计 | 提交前自动跑 5 项检查,失败即阻止提交;开源前扫描密钥与本机路径                           |
| 📈 规模拐点预案          | 10 源卡验覆盖、50 页分子目录、100 页接语义检索、200+ 页模块化——永不推倒重来              |
| 🧩 零依赖可扩展          | 全部脚本纯 Python 标准库;性能工具失效自动回退 rg/grep/read/write;ccfa 一键开关可回退 |

## 快速开始(两种路径)

### 路径 A:交给智能体(最省事)

把下面这段话发给你的智能体(任意支持工具调用与本地文件访问的编码代理,
DeepSeek Harness / Claude Code / Codex CLI 等均可),其余交给它:

> 请阅读 https://github.com/NianDouBao777/SciKnot-ccfa-skills 这个仓库的 README、customize.example.yaml
> 与 docs/CCFA.md,然后逐项与我确认定制化清单(研究领域、主用智能体、是否用 Zotero、git 远端策略、
> Obsidian 插件、全部阈值参数、以及 CCFA 联动段:是否启用、档位、范文策略等),
> 帮我写好 customize.yaml,运行 bootstrap 生成我的科研知识库,
> 最后告诉我如何把它设为工作区并开始使用。

智能体会按蓝本的注释逐项询问、代填、代跑,并在生成后自动跑完维护门禁——你只需要回答问题。

### 路径 B:自己动手(三步)

```bash
# 1. 复制定制化清单
copy customize.example.yaml customize.yaml      # Windows
# cp customize.example.yaml customize.yaml      # macOS / Linux

# 2. 打开 customize.yaml 逐项填写(研究领域、智能体、Zotero、GitHub 策略、
#    Obsidian 插件、全部阈值、ccfa 联动段……每一项都有注释说明)

# 3. 生成你的知识库(生成后自动跑完整维护门禁)
python scripts/bootstrap.py --config customize.yaml --out <目标目录> [--git-init]
```

无论哪条路径,最后两步都一样:

1. 把生成目录在 Obsidian 中打开、安装清单里的社区插件,并把该目录设为你的智能体的工作区;
2. 让规则在每个会话自动生效——三种方式任选其一:① 智能体原生支持自动读取项目根 AGENTS.md(如 Claude Code / Codex CLI / Cursor / DeepSeek Harness),无需任何设置;② 把「先读 AGENTS.md,再开始工作。」配置为该工作区的预设/会话模板;③ 通用兜底:每次会话开始说这一句。就完成了。

## 仓库结构与生成的库

本仓库(蓝本):

```
SciKnot-ccfa-skills/
├── customize.example.yaml     ← 定制化清单:填一张表,定义你的知识库(含 ccfa 段)
├── scripts/bootstrap.py       ← 生成器:蓝本 → 你的知识库(纯 Python 标准库)
├── assets/                    ← 项目图片与流程图
├── template/                  ← 蓝本模板(占位符 + 条件块)
│   ├── AGENTS.md              ← 主 Schema(12 条铁律 + §13 双层架构),智能体每会话必读
│   ├── Schema/                ← 规则细则(含 ccfa-integration.md / term-mapping-ccfa.md)
│   ├── _templates/            ← 15 个页面模板
│   ├── .agents/skills/        ← 17 个本地技能 + 18 个 ccf-*(CCFA-Skills bundle,版本锁定)
│   ├── skill-config/          ← ccfa 定制配置层(rules / tiers 分级 prompt / preferences)
│   ├── examples/              ← 风格范文库(自带 2 张示例范文卡)
│   ├── scripts/               ← 确定性工具(wiki_tool 9 子命令 + 辅助脚本)
│   ├── .githooks/             ← 提交门禁钩子
│   └── tutorial/              ← 搭建自检教程
└── docs/                      ← BLUEPRINT(构建原理)· CCFA(联动手册)· MAINTENANCE(维护指南)
```

生成的知识库(与蓝本同构):

```
<你的知识库>/
├── AGENTS.md · README.md      ← 规则入口 · 使用说明
├── Raw/                       ← 原始层:源卡(元数据+地址),永不存全文
│   ├── Sources/ · Files/ · Data/ · Bibtex/ · Staging/
├── Wiki/                      ← 编译层:14 类知识页,全部互链
│   ├── index.md · overview.md · hot.md · catalog.jsonl
│   ├── Topics/ · Concepts/ · Entities/ · Papers/ · Projects/
│   ├── Experiments/ · Datasets/ · Comparisons/ · Syntheses/
│   ├── Venues/ · Ideas/ · Questions/ · Logs/
├── Schema/                    ← 规则细则(同蓝本,随库演化)
├── _templates/ · .agents/skills/(17 本地 + 18 ccf-*) · scripts/ · tutorial/
├── skill-config/              ← ccfa 配置层(触发 ccf-* 时 preflight 必读)
├── examples/                  ← 范文库(ccf 写作类任务取风格 few-shot)
├── Working/                   ← ccf 产物工作台(一次性产物,gitignore)
├── .local/index/              ← 语义索引缓存(可选,可重建)
└── .obsidian/ · .githooks/ · .gitignore
```

## 日常使用指南

> 原则:你负责说人话、拍板和丢文件;智能体负责查库、编译、体检与归档;
> 科研动作自动路由到 ccf-* 技能,产物在 Working/ 等你勾选。

### 高频场景速查(说人话即可触发)

| 场景          | 你说                          | 知识库做什么                                                   |
|:----------- |:--------------------------- |:-------------------------------------------------------- |
| 读新论文        | 上传 PDF / 发 arXiv 号,说「读一下这篇」 | 分级流水线:ccf 两段判定 + 分级精读 + 静默入库 + 范文卡提炼                     |
| 写论文/润色/压缩   | 「帮我写引言」「润色这段」               | 实调 ccf-paper-writer(preflight:humanization→common→rules) |
| 审一篇稿        | 「帮我审这篇」                     | 实调 ccf-paper-reviewer,结构化 review 落 Working/              |
| 写 rebuttal  | 「写审稿回复」                     | 实调 ccf-rebuttal-writer(修订台账 + 重投计划)                      |
| 画图          | 「画张架构图/数据图」                 | 实调 ccf-visual-composer,产物落 Working/                      |
| 投稿前检查       | 「检查投稿格式」                    | 实调 ccf-submission-checker                                |
| 评 idea      | 「这个 idea 行不行」               | 实调 ccf-idea-reviewer(概念级评审)                              |
| 找 prior art | 「查下有没有人做过」                  | 实调 ccf-literature-searcher,先入库再引用                        |
| 问库内知识       | 「我们库里怎么看 X?」                | 候选召回 → 只读相关页,回答带 [[链接]]、置信度与时效提示                         |
| 找研究缺口       | 「有什么 gap 可做?」               | 汇总局限概念 + 综述缺口 + 被推翻结论                                    |
| 每周体检        | 「体检」                        | 四段式中文报告(含 ccf 强制实调与豁免审计),你只读前三节                          |
| 产物入库        | 收到「产物入库清单」后回复勾选             | 按你的勾选把 Working/ 产物摘录入库或删除                                |

### 你最常打交道的文件(有的放矢)

**智能体每会话自动读,你不用管**:`AGENTS.md`(规则)、`Wiki/overview.md`、`Wiki/hot.md`、`Wiki/index.md`(导航)。

你日常会碰的:

- `Raw/Staging/` —— 收件箱:把待处理的文件丢进来,说「处理一下」;
- `Wiki/index.md` —— 主目录(自动生成),找页先看它;
- `Wiki/Papers/`、`Ideas/`、`Experiments/` —— 你最高频浏览的三类产出页;
- `Working/` —— ccf 技能产物工作台(稿件/图/审稿意见),按「产物入库清单」勾选去留;
- `examples/cards/` —— 范文卡库(风格 few-shot 素材);
- `skill-config/ccfa/` —— 想调 ccfa 行为(规则/分级 prompt/偏好)时看这里;
- `Wiki/Logs/log.md` —— 一切操作的流水账(只追加,放心回查);
- `Schema/decisions.md` —— 想改规则/参数前,先查已敲定决策;
- `scripts/wiki_tool.py` —— 确定性工具(doctor/build/lint 等 9 子命令),随时可手动跑。

**尽量不手动编辑**:L2 的 Wiki 页面(让 AI 写、你只读)与 Raw/ 源卡(让 AI 建、你只放文件)
——这是「所有权即防污染」的核心,也是知识库不乱的关键。

## 文档导航

| 文档                                               | 内容                                                |
|:------------------------------------------------ |:------------------------------------------------- |
| [docs/BLUEPRINT.md](docs/BLUEPRINT.md)           | 构建原理:三层架构、双层联动、治理机制清单、参数化设计、与源知识库的映射              |
| [docs/CCFA.md](docs/CCFA.md)                     | CCFA 联动手册:18 技能清单、双层架构、强制实调 M1–M17、分级流水线、仲裁链、更新门禁 |
| [docs/MAINTENANCE.md](docs/MAINTENANCE.md)       | 长期维护:升级/回流流程、ccfa 更新门禁、版本策略、占位符与条件块契约             |
| [customize.example.yaml](customize.example.yaml) | 定制化清单(逐项注释,含 ccfa 段)                              |
| [CHANGELOG.md](CHANGELOG.md)                     | 版本变化记录                                            |
| [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) | 第三方组件声明(CCFA-Skills MIT 署名等)                      |

## 关于「为什么只适配了 CCFA-Skills」

> 不同领域的科研 skill 使用接口千差万别——触发词、preflight 链、产物契约、配置层各不相同,
> 一个蓝本不可能、也没必要一次适配所有 skill。作者目前只在自己的领域(计算机)挑选了
> CCFA-Skills 这一个科研 skill 家族做了适配;欢迎大家针对不同领域、不同的科研 skill,
> 参照 [docs/CCFA.md](docs/CCFA.md) 的集成模式(双层架构 / 三接口 / 产物工作台 / 更新门禁)
> 来做适配与贡献。

## 上游致谢与许可证

- [CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)(MIT,© 2026 Chaoyue Li):本蓝本联动的科研技能家族,18 个 ccf-* 技能以 bundle 方式随附(版本锁定 v0.13.0 lean,许可全文见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md));
- [SciKnot](https://github.com/NianDouBao777/SciKnot):本蓝本继承其知识库机制(三层架构、17 技能、治理机制、确定性门禁),两仓库独立演进、改进可双向回流;
- [Karpathy LLM Wiki Stack](https://github.com/ScrapingArt/Karpathy-LLM-Wiki-Stack)、[wanderloots LLM Wiki Core Setup](https://github.com/wanderloots-tutorials/vibe-coding/blob/main/wanderloots-llm-wiki-core-setup-v1.0.0.md);
- 提炼自一套已建成、已集成 CCFA-Skills、至今日常运转的真实科研知识库——本蓝本的全部机制与默认参数均来自它的实践;
- 作者暂未探索团队版本的科研知识库,欢迎大家探讨贡献。

## 作者的碎碎念

这个项目里生成的许多文本，其实更适合先交给 AI 去阅读、整理，再在此基础上创造。所以各位在使用知识库时，如果遇到难以理解的地方，不必否定自己，尽力就好，别让自己变得和 AI 一样僵硬。面对冰冷的技术革新，我希望我们都能尽可能地保留住生而为人的那点温暖。

但我们依然要成为一个优秀的提问者：无论是对这个世界，还是对我们自己，好的问题才会带来对的答案。然后，再去成为一个合格的解决者：无论是对项目课题，还是对我们的生命，好的解法才会带来对的结果。

## 许可证

[MIT](LICENSE) © SciKnot-ccfa-skills contributors
