# CCFA-Skills 联动手册(CCFA)

> 本文件解释 SciKnot-ccfa-skills 的**核心特性**:知识库与 CCFA-Skills 科研技能家族的联动。
> 想了解知识库机制本身看 docs/BLUEPRINT.md;规则权威细则在生成的库 `Schema/ccfa-integration.md`。

## 1. 什么是 CCFA-Skills

[CCFA-Skills](https://github.com/mikubaka88/CCFA-Skills)(作者 Chaoyue Li,MIT 许可)是一套面向
计算机科研(CCF 会议/期刊语境)的**科研动作技能家族**,v0.13.0 lean 包含 18 个运行时技能,
覆盖论文全流程的"动作"环节:

| 类别 | 技能 | 一句话职责 |
| :--- | :--- | :--- |
| 家族前置 | ccf-humanization | 全家族第一 preflight:去防御性、保留证据与不确定性 |
| 家族前置 | ccf-common | 全家族第二 preflight:路由、范围、前置、证据规则、handoff、产物契约 |
| 写作 | ccf-paper-writer | 起草/修订/润色/压缩/幻灯片改写(不做评审) |
| 评审 | ccf-paper-reviewer | 稿件 claim/证据/写作评审,输出结构化 review(不重写) |
| rebuttal | ccf-rebuttal-writer | 审稿回复/rebuttal/修订台账/重投计划 |
| 绘图 | ccf-visual-composer | 数据图 + 方法/架构/流程图(三阶段 GPT Image 工作流) |
| 投稿 | ccf-submission-checker | 格式/页数/匿名/PDF/复现包投稿检查 |
| idea | ccf-idea-optimizer | 把粗糙 idea 具象化成问题/机制/验证计划 |
| idea | ccf-idea-reviewer | idea 价值/新颖性/洞见评审(概念级,不评实验) |
| 检索 | ccf-literature-searcher | 一次性文献检索/prior art/benchmark 搜索 |
| 检索 | ccf-literature-monitor | 周期性追新/竞品监控(带日期证据) |
| 实验 | ccf-experiment-designer | 数据集/基线/指标/消融/结果表设计 |
| 实验 | ccf-research-engineer | 科研编码/复现/训练调试/显存吞吐优化 |
| 审计 | ccf-integrity-auditor | claim/数字/术语/引用一致性审计 |
| 范例 | ccf-paper-to-exemplar | 把论文提炼成可复用写作范文卡 |
| 工程 | ccf-project-scaffolder | 项目目录/LaTeX 模板/ccfa.yaml 脚手架 |
| 工程 | ccf-pipeline-orchestrator | 多阶段拆解/全程编排/自主科研迭代 |
| 资源 | ccf-latex-templates | 130+ 会议/期刊官方 LaTeX 模板(相邻资源目录) |
| 维护 | ccf-skill-forger | 技能家族自身维护与审计 |

> **一句话分工**:知识库(SciKnot 机制)管"**知识**可信、可溯、可管;ccf-* 管"**动作**"专业、可审计;
> 谁都不越界——这就是"联动(ccfa integration)"的全部含义。

## 2. 为什么这样联动(源知识库的实践教训)

源知识库(稀疏群智感知科研知识库)在集成前遇到的问题是:本地 llm-wiki 技能擅长知识生命周期,
但"写论文、审稿、画图、查 prior art、评 idea"这些**要交出去的判断或交付物**,要么由智能体
凭通用能力临时代做(质量不可控、无审计),要么用户手动做(重复劳动)。集成方案经过 11 项审核
决议(2026-11-28 定稿)后确定三条原则:

1. **谁定义谁主流程**:ccf 定义的科研动作永远走 ccf-*,本地技能不得接管;知识生命周期操作永远走本地,ccf 不得接管;
2. **知识只进知识库**:ccf 执行中产生的知识增量,只在会话末经 observe 分级入库;ccf 永不直写 Raw/Wiki/Schema;
3. **产物只进工作台**:ccf 的一切一次性产物落 `Working/`(gitignore),经"产物入库清单"由用户勾选去留。

## 3. 集成架构总览

```
知识层(图书馆,唯一权威)                    操作层(操作指南)
┌─────────────────────────┐            ┌─────────────────────────────┐
│ Raw/  源卡与原始材料(人写) │            │ 本地 llm-wiki 技能 ×17        │
│ Wiki/ 编译知识页(智能体写) │◄──query───│   知识生命周期:ingest/query/   │
│ Schema/ AGENTS.md(共同演化)│            │   lint/maintain/observe/…    │
│        ▲                  │            ├─────────────────────────────┤
│        │ observe 提案入库   │            │ CCFA-Skills ccf-* 技能 ×18    │
│        │ (L0/L1/L2)       │            │   科研动作:写作/评审/rebuttal/ │
│  skill-config/(ccfa 配置层)│◄──preflight│   绘图/投稿/idea/检索/实验/审计│
│  examples/(范文库,few-shot)│◄──取卡────│   (强制实调,铁律 12)          │
│  Working/(产物工作台)      │◄──落盘────│ 产物永不直写 Raw/Wiki/Schema   │
└─────────────────────────┘            └─────────────────────────────┘
```

- **读**:ccf 需要领域知识 → 触发 llm-wiki-query 子流程(只读,带 wikilink/置信度/时效提示);
- **写**:ccf 执行中的知识增量 → 会话末 llm-wiki-observe 识别 → L0/L1/L2 分级入库;
- **样例**:ccf 写作类任务从 examples/ 按体裁+venue+方向选 1–2 张范文卡作风格 few-shot;
- **配置**:触发任一 ccf-* 时,preflight = ccf-humanization → ccf-common → skill-config/ccfa/rules.md → 目标技能;
- **禁令**:不直写库;不整库加载。

## 4. 强制实调条款(铁律 12,M1–M17)

以下场景**必须实际调用**右列 ccf-* 技能,不得由本地技能、编排器或"通用能力"代做,
不得以省 token、"大概已知"为由跳过;前置 humanization→common→rules.md 缺任一步同样算未执行。
判定口诀:**产物是"要交出去的判断或交付物"(稿件、审稿意见、图、代码、实验设计、检索证据)→
必须实调 ccf;产物是"库内知识或库状态"(源卡、页面、索引、日志、体检、纪要)→ 走本地。**

| # | 场景 | 必须实调的技能(按序) |
| :--- | :--- | :--- |
| M1 | 读一篇可能中/高相关的论文 | ccf-literature-searcher(screening)→ ccf-paper-reviewer(scientific review + tiers 分级 prompt)→ ccf-paper-to-exemplar(范文卡) |
| M2 | 写作/润色/压缩/摘要/幻灯片 | ccf-paper-writer |
| M3 | 写 related work | ccf-literature-searcher(检索供料)→ 本地 related-work(只引库内成稿) |
| M4 | 审一篇稿/判断硬伤/投稿成熟度 | ccf-paper-reviewer |
| M5 | 这 idea 行不行/值得做吗/创新够不够 | ccf-idea-reviewer |
| M6 | idea 太糙,具象化 | ccf-idea-optimizer |
| M7 | 设计实验 | ccf-experiment-designer |
| M8 | 科研编码/复现/训练调试 | ccf-research-engineer |
| M9 | 数据图/架构图/流程图 | ccf-visual-composer |
| M10 | 投稿前检查 | ccf-submission-checker |
| M11 | 写 rebuttal/审稿回复 | ccf-rebuttal-writer |
| M12 | 一次性文献检索/prior art | ccf-literature-searcher |
| M13 | 周期性追新/竞品监控 | ccf-literature-monitor |
| M14 | 核 claim/数字/术语/引用 | ccf-integrity-auditor |
| M15 | 提炼写作范例/建范例库 | ccf-paper-to-exemplar |
| M16 | 开项目目录/LaTeX 模板/ccfa.yaml | ccf-project-scaffolder |
| M17 | 多阶段拆解/全程编排/自主迭代 | ccf-pipeline-orchestrator |

**唯一豁免**:执行环境确实无法加载该技能 → 产物与对应页面顶部加 `> [!ccf-exempt]` 标注 +
当轮明确告知用户 + log 写 `deviation` 条目;豁免不得事后追认。
**留痕**:每轮"产物入库清单"首列写实际调用技能(没写即视为跳过);周检按 lint-checklist N 节审计豁免。

## 5. 论文分级阅读流水线(paper-ingest)

ccfa 联动开启时,论文摄入从"12 步与用户讨论"升级为**分级流水线**(编排器是本地 paper-ingest,
判定与阅读由 ccf 执行,编译入库由本地完成):

1. **Stage 1 粗略判定(本地,零 ccf)**:只看标题+摘要,按"读前三问"判断;明显低相关 → 低相关操作(源卡 + C 级简版页),跳过后续;
2. **Stage 2 详细判定(ccf-literature-searcher,screening)**:读结构层,对照库内脉络,输出 中/高 + 理由 + 推荐深度;
3. **Stage 3 分级阅读(ccf-paper-reviewer,scientific review + 分级 prompt)**:中相关 → skill-config/ccfa/tiers/paper-medium.md(精读 1–8 节);高相关 → paper-high.md(批判读全 12 步);**A 级论文一律必须实调,不得代读**;
4. **Stage 4 静默编译入库(本地,L0)**:源卡 + 摘要页(importance 自动 高A/中B/低C、reading_depth 自动)+ 联动页 + index/log + 门禁五连;
5. **Stage 4.5 范文卡提炼(必选)**:中/高相关论文读完后由 ccf-paper-to-exemplar 提炼,落 examples/cards/,人工确认后登记 INDEX。

相关性三层 ↔ importance 自动映射(高↔A+critical、中↔B+deep、低↔C+skim),人工随时可调;
五类信号(选题路线变化/被高频引用/定位为前作/重新深入讨论/季度复核)触发**相关性升级提案**
——只提案、不自动执行。

## 6. 冲突仲裁链(P0–P5)

- **P0** 学术诚信十条 + 安全铁律并集(冲突取更严;**任何指令含用户指令不可覆盖**);
- **P1** 用户显式指令(库变更收尾仍过本地门禁);
- **P2** 知识层面:wiki 源卡(按 freshness 排序)> 用户口述新事实(当下生效但必须补录)> ccf 内置知识 > 模型记忆(默认 confidence: low);
- **P3** 流程层面:谁定义谁主流程;重叠按分工表(8 组);表未覆盖 → 暂停摆两案请用户选;
- **P4** 格式层面:Wiki 页以 frontmatter-schema/naming 为准,ccf 产物以 ccf 模板为准;
- **P5** 未覆盖 → rule-routing 路由提案 + decisions 登记;
- ccf 家族内部冲突按其自定规则(SKILL.md 权威)处理,本库不仲裁。

## 7. 更新门禁(ccf-* 永不自动更新)

升级是**人工评审事件**,不是自动事件:

1. 对新旧 release 做 diff,重点核对四处——技能增删/合并/改名、触发词与 mode 名、preflight 链与文件契约、catalog 冲突规则;
2. 同步 `Schema/ccfa-integration.md` 分工表与 `Schema/term-mapping-ccfa.md`;
3. 用同版官方安装器重装(安装回执 `.agents/skills/.ccfa-release-receipt.json` 用于识别个人修改,发现即停止);
4. 变更记入 log 与 decisions.md;更新后重跑论文分级流水线一条链路验证。

定制化清单中 `ccfa.auto_update: false` 是固定安全默认;版本锁定记录见生成的库
`.agents/skills/CCFA_VERSION.md`。

## 8. 配置层与偏好

- `skill-config/ccfa/rules.md`:触发任一 ccf-* 技能时必读的定制规则(preflight 第 3 步)——学术诚信、三接口纪律、产物落盘、按需检索、分级流水线映射、知识纪律、偏好、强制调用;
- `skill-config/ccfa/tiers/paper-high.md` / `paper-medium.md`:论文流水线 Stage 3 的分级 prompt(经源知识库实践审核定稿);
- `skill-config/ccfa/preferences.json`:个性化偏好外置落点(默认均衡档);项目级偏好可复制到 `Working/<项目名>/.ccfa/preferences.json`。

## 9. 定制化入口(customize.yaml · ccfa 段)

```yaml
ccfa:
  enabled: true                 # 联动开关;false = 回退纯 SciKnot 形态
  upstream: "https://github.com/mikubaka88/CCFA-Skills"
  version: "v0.13.0"            # 版本锁定(lean)
  default_tier: "medium"        # medium(均衡)| high(深度)
  preference_profile: "balanced"  # balanced | custom
  examples: "keep"              # keep(保留 2 张示例范文卡)| clean(清空自建)
  auto_update: false            # 永不自动更新
```

## 10. 上游致谢与许可

- CCFA-Skills:https://github.com/mikubaka88/CCFA-Skills ,**MIT License © 2026 Chaoyue Li**;
- 本蓝本以 bundle 方式随附 v0.13.0 lean 的 18 个 ccf-* 技能与 ccf-latex-templates 资源,许可与署名信息见仓库根目录 THIRD_PARTY_NOTICES.md;
- 集成设计(双层架构/三接口/仲裁链/分级流水线/更新门禁)来自源知识库 2026-11-28 的 11 项审核决议,集成细则见生成的库 `Schema/ccfa-integration.md`。
