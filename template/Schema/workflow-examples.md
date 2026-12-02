# 工作流示例(正向示范)

> 以下示例为领域无关的示范:论文、概念均为虚构名称(如 bibkey `zhang2024example`、概念“方法甲/方法乙”),
> 仅示范流程;请按你的研究领域理解。

## 例 1:论文摄入(核心闭环)
用户:"摄入这篇论文"(上传 PDF,或给出 arXiv 编号 / 文献管理器条目)

智能体:
1. 阅读 PDF(仅本次会话,不落盘),按 12 步框架与用户讨论 3–5 个要点;
2. 建源卡 `Raw/Sources/Papers/zhang2024example.md`(元数据 + FileLocation + 作者原文摘要);
3. 建摘要页 `Wiki/Papers/{真实论文标题}.md`:reading_depth=skim,填 1–4 节 + §5 方法详解 A–D 基础展开,与用户确认 importance=B;
4. 更新概念页“方法甲”“方法乙”(sources 增源卡)、主题页“某主题簇”的成员表;
5. 运行 `wiki_tool.py build` 重新生成 `Wiki/index.md`(对应簇节自动更新),并向 `Wiki/Logs/log.md` 追加 ingest 条目;
6. 运行维护门禁,git 提交。

## 例 2:查询与归档
用户:"方法甲和方法乙各适合什么场景?"

智能体:读 index → search-catalog → 读“方法甲”“方法乙”概念页与 2 篇论文摘要页
→ 更新这两页的 last_used → 用 [[wikilink]] 回答 → 提议归档
`Wiki/Comparisons/方法甲与方法乙对比.md` → 在两个概念页回链 see also → 记 log。

## 例 3:周 lint 与文献降级
@LINT_SCHEDULE@,用户:"Lint the wiki"

智能体:按 lint-checklist.md 执行,输出 Wiki Health Report。其中一条:
- “zhang2024example 页 last_used 距今 45 天 → 建议降级为 inactive”;
用户确认后,智能体:摘要页移入 `Wiki/Papers/archive/`(activity=inactive)
→ inactive-index.md 增一行概述 → 更新 index/log。

## 例 4:增量讨论记录
两天后,用户:"上次那篇论文的某假设对我们的场景不成立吧?"

智能体:讨论后在该摘要页底部“## 增量讨论记录”追加:
```
### [YYYY-MM-DD] 某假设适用性
- 其假设在异构、非随机缺失的真实场景下不成立,迁移前需改假设。
- 若讨论深入:另建概念页“某假设的失效场景”,并在本文摘要页回链。
```
> 规则:每条 1–3 句,只追加不修改历史;讨论深入时升格为 Concept/Comparison 页并回链。

## 例 5:超大文件原则
用户:"我下载了某数据集(2GB),放在 /data/某数据集/"

智能体:不拷贝文件。在 `Raw/Data/registry.md` 增加一行:
| 名称 | 任务 | 规模 | 格式 | 存放地址 | 一句话概述 | 更新日期 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 某数据集 | 领域任务 | 2GB | parquet | /data/某数据集/ | 用途概述 | YYYY-MM-DD |

## 例 6:文献管理器并用
@if:zotero - 新论文先入 Zotero(自动获得 Better BibTeX Citation Key 与 PDF 本地存储);
- 摄入时告诉智能体 Zotero 条目,智能体以 Citation Key 作为 bibkey 建源卡,FileLocation 记本地路径或 zotero:// 链接;
- 定期从 Zotero 导出 bib 到 `Raw/Bibtex/`,用 bibtex_tool.py 校验。@endif:zotero
@if:!zotero - 新论文 PDF 存本地目录;摄入时告诉智能体标题与 PDF 路径,bibkey 由人类指定或按“第一作者姓氏+年份+关键词”生成;
- FileLocation 记本地路径,PDF 不入 vault。@endif:!zotero

## 例 7:自主归档(observe,始终开启)
用户:"方法甲和方法乙在真实场景里到底该先试哪个?"

智能体:先 query(查库回答,标注两篇 freshness)→ 回答后 observe 自检:
- L2 提案:"建议归档:新建对比页 [[方法甲与方法乙对比]],要建吗?"
用户:"建。"
智能体:按 comparison-note 模板建页(comparison_type=method,related 回链两个概念页),
两个概念页加 see also 回链,更新 index/log。

若用户只是随口说"哦那看来方法甲更合适",智能体执行 L1:
把该结论追加到两篇论文摘要页的"增量讨论记录"(各 1 条,带日期),回复末尾一行:
"已归档:增量讨论记录 → [[zhang2024example]](1 条)、[[wang2024method]](1 条)。"

## 例 8:时效性(freshness)
摄入 2019 年的某综述:date_published=2019-03-10,age≈7.7 年 → freshness=classic。

两个月后用户问:"方法甲还是主流吗?"
智能体 query 发现:该概念页来源只有这篇 classic → 回答时主动提示:
"库中该结论主要基于 2019 年的综述(classic),建议检索近 @FRONTIER_M@ 个月新进展;需要我搜 arXiv 吗?"

季度 lint:
- FRESHNESS REVIEW 列出:该源卡标 classic 与年龄相符,无需复核;
- 主题簇"某簇"近 @FRONTIER_M@ 个月无 frontier 来源 → 建议检索;
- 用户确认后 maintain 执行:更新概念页"最新进展与前沿"节,补 frontier 来源。

## 例 9:阅读深度判定
@if:depth-auto - 用户只上传 PDF、未提要求 → 智能体按“读前三问”自行判定:
  三问皆否 → 筛读:填 1–4 节 + §5 方法详解 A–D 基础展开,importance 初判 C,第 1 节“本次阅读决策”记录依据;
  任一为是 → 精读:补 5–8 节(§5 全展开含 E);需复现/改进/正面比较 → 批判读:补 9–12 节。@endif:depth-auto
@if:!depth-auto - 用户未指定阅读深度 → 默认筛读(填 1–4 节),并在摘要页提示可要求精读/批判读。@endif:!depth-auto
@if:method-focus - 无论何种深度,§5 方法详解都必须展开到“能向他人讲清机制”的程度,不得三句话带过(见 decisions.md C2)。@endif:method-focus
- 用户上传时说“精读这篇,重点看实验设计” → 以用户要求为准,直接精读并重点展开第 7 节(claim↔证据);
- 判定与执行结果都记入摘要页第 1 节,不另立文件。
