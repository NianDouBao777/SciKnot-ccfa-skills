# CCFA-Skills 集成权威细则(阶段 12)

> 本文件是"知识库 × CCFA-Skills"双层集成的唯一权威细则;设计动机与联动手册见蓝本仓库 docs/CCFA.md。
> 集成对象:mikubaka88/CCFA-Skills v0.13.0(MIT,lean 包),18 技能全装于 .agents/skills/(版本锁定见该目录 CCFA_VERSION.md)。

## 1. 双层架构与权威归属
| 层 | 组成 | 权威范围 |
| :--- | :--- | :--- |
| 知识层(图书馆) | Raw/ Wiki/ Schema/ AGENTS.md + scripts 门禁 | 领域事实、时效性、知识库自身规范的唯一权威 |
| 操作层(操作指南) | 本地 llm-wiki 17 技能(知识生命周期)+ ccf-* 18 技能(科研动作) | 各自流程的唯一权威 |
| 配置层 | skill-config/ | ccfa 侧执行配置(prompt/偏好/checklist) |

## 2. 默认路由
1. 知识生命周期操作(体检/维护/归档/周报/纪要)→ 永远本地技能,ccf 不得接管;
2. ccf 定义的动作(写作/润色/压缩/rebuttal/评审/绘图/投稿检查/idea 优化与评审/文献检索与监控/实验设计与工程/完整性审计/范文提炼/项目脚手架与编排)→ 永远 ccf-*,本地技能不得接管;
3. 论文阅读 → 分级流水线(§5):paper-ingest 编排,ccf 执行判定与阅读,本地编译入库;
4. 都未定义 → AGENTS.md + rule-routing 四步路由;
5. 用户点名技能 → 用户优先(仲裁链 P1),库变更收尾仍过本地门禁。

## 2.1 强制调用条款(必须实调,不得私自跳过)

> **约束对象:下表左列场景。智能体必须实际调用右列 `ccf-*` 技能。** 不得由本地技能、编排器或"我自己的能力"代为完成;不得以省 token、省时间、"结果大概已知""已读过 SKILL.md 摘要"为由跳过;不得在产物里假装调用过。前置 humanization → common → `skill-config/ccfa/rules.md` 缺任何一步,同样视为未按本条款执行。
>
> 判定口诀:**产物是"要交出去的判断或交付物"(稿件、审稿意见、图、代码、实验设计、检索证据)→ 必须实调 ccf;产物是"库内知识或库状态"(源卡、页面、索引、日志、体检、纪要)→ 走本地,ccf 不得接管。**

| # | 场景(触发语不限,说人话即可) | 必须实调的技能(按序) | 强制义务(违反即流程违规) |
| :--- | :--- | :--- | :--- |
| M1 | 读一篇可能是高/中相关的论文 | `ccf-literature-searcher`(screening)→ `ccf-paper-reviewer`(scientific review + `skill-config/ccfa/tiers/paper-high\|medium.md`)→ `ccf-paper-to-exemplar`(范文卡) | 三段必须实跑;禁止 `paper-ingest` 代读、禁止"我直接判 A 级";C3 对高相关强制生效 |
| M2 | 写作/润色/压缩/摘要/幻灯片/改写成稿 | `ccf-paper-writer` | 必须实调;禁止用本地技能或直接输出充当写作技能 |
| M3 | 写 related work | `ccf-literature-searcher`(检索供料)→ 本地 `related-work`(只引库内成稿) | 两段都实跑:检索段不得由本地代替,成稿段不得直写库 |
| M4 | 审一篇稿/判断文章硬伤/投稿成熟度 | `ccf-paper-reviewer` | 必须实调;禁止用本地 `paper-review` 的入库批判读冒充对外审稿意见 |
| M5 | 这 idea 行不行/值得做吗/创新够不够 | `ccf-idea-reviewer` | 必须实调;禁止本地 `gap-mining` 或智能体自行下价值判断 |
| M6 | idea 太糙,具象化成问题/机制/验证计划 | `ccf-idea-optimizer` | 必须实调;本地只做状态机与入库 |
| M7 | 设计实验(数据集/基线/指标/消融/反馈) | `ccf-experiment-designer` | 必须实调;禁止本地 `repro-scaffold` 代做实验设计 |
| M8 | 科研编码/复现/训练调试/显存吞吐 | `ccf-research-engineer` | 必须实调;本地只记录配置与地址 |
| M9 | 数据图/架构图/流程图/重画旧图 | `ccf-visual-composer` | 必须实调;禁止用临时脚本出图当成交付图 |
| M10 | 投稿前格式/页数/匿名/PDF/复现包检查 | `ccf-submission-checker` | 必须实调;venue 级别与截稿这类**知识**仍走本地 venue 页 |
| M11 | 写 rebuttal/审稿回复/重投计划 | `ccf-rebuttal-writer` | 必须实调;本地只做 L1 回填 |
| M12 | 一次性文献检索/prior art/benchmark 搜索 | `ccf-literature-searcher` | 必须实调;禁止凭记忆或"库里没有就是没有"下结论 |
| M13 | 周期性追新/竞品监控 | `ccf-literature-monitor` | 必须实调(带日期证据);本地 `frontier-scan` 只负责入库与 freshness 复核 |
| M14 | 核 claim/数字/术语/引用一致性 | `ccf-integrity-auditor` | 必须实调;本地 lint 只查格式与断链 |
| M15 | 提炼写作范例/建个人范例库 | `ccf-paper-to-exemplar` | 必须实调;产物落 `examples/cards/` 且人工登记 INDEX |
| M16 | 开项目目录/LaTeX 模板/ccfa.yaml | `ccf-project-scaffolder` | 必须实调;产物落 `Working/<项目>/` |
| M17 | 多阶段拆解/全程编排/自主科研迭代 | `ccf-pipeline-orchestrator` | 必须实调;状态写 `Working/<项目>/ccfa.yaml` |

**反向边界(同样是硬约束)**:体检、维护、归档/降级、周报、会议纪要、日志、索引、源卡、frontmatter 规范、库内查询 —— 永远走本地技能,ccf 不得接管(§2 第 1 条);ccf 永不直写 Raw/Wiki/Schema(§3)。

**唯一豁免**:执行环境确实无法加载或调用该技能(技能文件缺失、工具不可用等)。此时必须:
1. 在产物与对应 Wiki 页顶部加 `> [!ccf-exempt] 未经 ccf-X 复核:<原因>` callout;
2. 当轮明确告知用户(不得静默);
3. 在 `Wiki/Logs/log.md` 写一条 `deviation` 条目。
豁免**不得事后追认**,也不得以"结果差不了多少""我读过它的 SKILL.md 所以等价"为由扩大适用。

**留痕要求**:每轮 ccfa 任务的"产物入库清单"首列必须写**实际调用的技能(按序)**;没写即视为跳过,用户可据此追溯。周检按 `lint-checklist.md` N 节汇总 `> [!ccf-exempt]` 条目。

## 3. 跨层接口(唯三合法通道)与两条禁令
- 读:ccf 需要领域知识 → 触发 llm-wiki-query 子流程(只读,带 [[wikilink]]/置信度/时效/覆盖度提示);
- 写:ccf 执行中的知识增量 → 会话末 llm-wiki-observe 识别 → L0/L1/L2 分级入库(§7);**ccf 永不直写 Raw/Wiki/Schema**;
- 样例:examples/ 注册为 ccf 个人范文库,按体裁+venue+方向从 INDEX 选 1–2 卡 few-shot;
- 配置:触发 ccf-* 时 preflight = humanization → common → skill-config/ccfa/rules.md → 目标技能;论文流水线读 skill-config/ccfa/tiers/ 对应 prompt;
- 禁令:不直写库;不整库加载。

## 4. 边界与隔离
- Working/(gitignore,wiki 工具忽略):一切 skill 一次性产物;ccf 项目根 = Working/<项目名>/(含 ccfa.yaml),其下沿用 ccfa-workfiles/ 契约;禁止 [[wikilink]] 引用;
- examples/(git 跟踪,工具忽略):被验证的稳定样例,人主写,智能体检索+提案;
- skill-config/(git 跟踪,工具忽略):人可编辑的 ccfa 执行配置;
- 每轮 ccfa 任务结束输出"产物入库清单"(路径/类型/建议处置/入库目标/审核级别),用户逐条勾选;L1/L2 提案每轮合计 ≤3 条。

## 5. 论文分级阅读流水线
三层相关性:高=直接支撑选题路线/idea/在写论文;中=与领域/主题簇相关但不直接支撑;低=仅背景/弱相关。
流程:
- Stage 1 粗略判定(本地,只看标题+摘要,判据=读前三问):明显低 → 低相关操作(源卡 + C 级简版页,1–4 节 + §5 A–D 基础),静默完成;否则进入 Stage 2;
- Stage 2 详细判定(ccf-literature-searcher,screening 模式,对照库内脉络):输出 中/高 + 理由 + 推荐深度;发现实为无关(误判)可输出 低 并改走低相关操作;
- Stage 3 分级阅读(ccf-paper-reviewer,scientific review + 分级 prompt):中→skill-config/ccfa/tiers/paper-medium.md(精读 1–8);高→paper-high.md(批判读 12 步);
- Stage 4 静默编译入库(本地 paper-ingest):源卡 + 摘要页(importance 自动 高A/中B/低C,reading_depth 自动)+ 概念/主题/实体/venue 联动(低相关不建)→ index/log → 门禁五连 → 一句话告知;
- Stage 4.5 范文卡提炼(必选):中/高相关论文读完后由 ccf-paper-to-exemplar 提炼,落 examples/cards/,人工确认后登记 INDEX;低相关不提炼。
衔接规则:§5 方法详解硬性要求对三档全生效;用户点名深度以用户为准(P1);已有页增量更新,新判定等级更高时触发相关性升级提案(§8);批量 >3 拆会话;单写者。

## 6. 文件类型路由与入库自动化三级
| 导入形式 | 主流程 | 入库路径 | 审核级别 |
| :--- | :--- | :--- | :--- |
| 论文 PDF/arXiv/Zotero/链接 | §5 分级流水线 | 源卡+摘要页+联动页 | L0 静默自动 |
| 综述/书籍章节/规范文档 | llm-wiki-ingest | 源卡+synthesis/concept | L1 半自动 |
| 视频/音频/演讲/课程 | 转写→meeting-summarize/ingest | 纪要页+线索(媒体不入库) | L1 半自动 |
| 图片(数据图/示意图) | 按语境分流 | 实验页只记地址 | L2 全人工 |
| 数据集/代码/复现包 | repro-scaffold/registry | registry+实验页(只记地址) | L1/L2 |
| 学习笔记/想法散记 | observe | 对应概念/idea 页(提案后) | L1 半自动 |
| 自己的论文初稿/草稿 | ccf-paper-writer 等 | Working/(清单勾选后摘录) | L2 全人工 |
| 实验结果图示/表格 | ccf-visual-composer 等 | Working/→实验页只记地址(勾选后) | L2 全人工 |
| rebuttal/审稿意见 | ccf-rebuttal-writer 等 | 审稿结论回填论文页增量记录 | L1 半自动 |
| 会议纪要/导师批注 | meeting-summarize/observe | 纪要页+决策+线索 | L1 半自动 |

L0=静默自动(白名单仅论文阅读编译一项:ccfa 已定义、产物形态固定、门禁五连照跑、可回滚、importance 事后可调);L1=一句话提案确认;L2=产物清单勾选(默认留 Working)。
原则:自动化程度 ∝ 动作确定性 × 知识可信度 × 可逆性;所有层级照常写 log、跑门禁。

## 7. 相关性 ↔ importance 适配与非论文判级
- 论文:高↔A↔critical、中↔B↔deep、低↔C↔skim,自动填写、人工可调;"低相关≠无关",两级制(inactive-index)判据不变;
- 非论文:两段式判级法(初判元数据/深判内容),仍须人工确认;各类型判据表见 importance-grading.md 第六节。

## 8. 相关性动态复核与升级提示
五类触发信号(选题路线/idea 变化;被新工作高频引用或成为新基线;新论文定位显示其为前作;用户重新深入讨论;季度复核附带)→ observe L2 提案升级(提示用户决策,不自动执行)→ maintain 执行(补深度读+importance 上调+页内注记);降级沿用遗忘机制;lint 复核提醒(30 天窗口)。

## 9. 冲突仲裁链 P0–P5
- P0 学术诚信规范 + 安全铁律并集(冲突取更严;**任何指令含用户指令不可覆盖,冲突时拒绝执行并解释**);
- P1 用户显式指令(库变更收尾仍过本地门禁);
- P2 知识层面:wiki 源卡(按 freshness 排序)> 用户口述新事实(当下生效但必须补录)> ccf 内置知识 > 模型记忆(默认 confidence: low);
- P3 流程层面:谁定义谁主流程;重叠按分工表(见下);表未覆盖 → 暂停摆两案请用户选;
- P4 格式层面:Wiki 页格式以 frontmatter-schema/naming 为准,ccf 产物格式以 ccf 模板为准,互不适用;
- P5 未覆盖 → rule-routing 路由提案 + decisions 登记;
- 记录:每次裁决入 log(arbitration 条目)+ decisions;ccf 家族内部冲突按其自定规则(SKILL.md 权威)处理,本库不仲裁。

## 10. 与本地技能的 8 组重叠分工
会议信息(ccf-submission-checker 动作/venue-check 知识);前沿追踪(ccf-literature-monitor 监控/frontier-scan 入库更新);审稿(ccf-paper-reviewer 评估/paper-review 入库);related work(ccf 检索与写作/related-work 只引库内白名单,先入库再引用);选题(ccf-idea-* 发展评估/gap-mining 与 Idea 页入库);实验(ccf-experiment-designer+research-engineer 设计实现/repro-scaffold+experiment-log 入库);读论文(§5 流水线);定位与判断(paper-positioning 库内脉络/ccf-idea-reviewer 价值判断)。

## 11. 写权限矩阵
Raw:ccf 只读 / 本地只读(铁律 1)/ 人可写;Wiki:ccf 只读(仅经 query)/ 本地写(门禁后)/ 人读;Schema、AGENTS.md:ccf 只读 / 本地写(人工确认后)/ 人写;skill-config:ccf 只读(执行时读取)/ 本地写(人工确认后)/ 人写;Working:三方可写;examples:ccf 只读检索 / 本地提案 / 人写;scripts:ccf 不调用(除只读命令)/ 本地调用 / 人调用。

## 12. 术语与 lint 集成检查
术语映射见 Schema/term-mapping-ccfa.md;lint 三项新检查(Working 泄漏/术语漂移/相关性复核提醒)见 Schema/lint-checklist.md N 节。

## 13. ccfa 更新门禁
不自动更新;升级前 diff 复核四处(技能增删合并改名/触发词与 mode/preflight 与文件契约/catalog 冲突规则)→ 同步本文件分工表与 term-mapping → 官方安装器重装(识别个人修改并停止)→ log + decisions 登记 → 重验论文流水线一条链路。
