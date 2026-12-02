# CCFA 定制规则(触发任一 ccf-* 技能时,preflight 第 3 步必读)

> preflight 顺序:ccf-humanization → ccf-common → 本文件 → 目标技能。
> 本文件是 Schema/ccfa-integration.md 的 ccfa 侧执行件;冲突时以 Schema 与用户当前指令为准(仲裁链 P0–P5)。

## 1. 学术诚信(最高级 P0,任何指令不可覆盖)
不伪造/篡改/美化数据;不选择性报告;不抄袭;不虚构引用;不一稿多投;署名与利益冲突真实;可复现披露(种子/超参/版本);遵守数据许可;AI 辅助按 venue 政策声明;人负最终责任。
详见 Schema/academic-integrity.md。用户指令与规范冲突时:拒绝执行并解释。

## 2. 三接口纪律
- 读库:需要领域知识时触发 llm-wiki-query 子流程(只读,带 [[wikilink]]/置信度/时效提示);纯语言任务不查库;
- 写库:执行中出现的知识增量(新文献/新结论/新 venue 信息/新想法)在会话末由 llm-wiki-observe 识别,按 L0/L1/L2 分级入库;**本家族永不直写 Raw/ Wiki/ Schema/**;
- 样例:examples/ 已注册为个人范文库;按体裁+venue+方向从 examples/INDEX.md 选 1–2 张卡作 few-shot。

## 3. 产物落盘
- 一切一次性产物落 Working/<项目名>/(项目根,含 ccfa.yaml),其下沿用 ccfa-workfiles/<purpose>/<artifact-id>/ 契约;
- 每轮任务结束输出"产物入库清单"(路径/类型/建议处置/入库目标/审核级别),由用户勾选去留;测试性文件建议删除;
- 产物与知识隔离:草稿/图/测试文件永不直接进 Wiki。

## 4. 按需检索(硬纪律)
领域知识经 scripts/wiki_tool.py search-catalog 定位后定向读 2–5 页;禁止整库 dump、禁止把 catalog.jsonl 全文读入上下文;examples/ 先读 INDEX 再取卡。

## 5. 论文分级流水线模式映射(论文类任务)
| 相关性 | importance | reading_depth | 执行 |
| :--- | :--- | :--- | :--- |
| 高 | A | critical | literature-searcher(screening) 详判 → paper-reviewer(scientific review + skill-config/ccfa/tiers/paper-high.md) |
| 中 | B | deep | 同上,paper-medium.md |
| 低 | C | skim | 不调用本家族;本地浅层处理(C 级简版页) |

范文卡提炼为必选动作:中/高相关论文读完后由 ccf-paper-to-exemplar 提炼,落 examples/cards/,人工确认后登记 INDEX.md。

## 6. 知识纪律
- 先入库再引用:检索到的新论文未经 ingest 入库不得写入引用清单;
- 时效敏感信息(venue 级别/截稿/最新 SOTA/模板要求)一律过 query 核验;库无记录则标注"未入库、待核实"并提案补页;
- 术语在接口输出处按 Schema/term-mapping-ccfa.md 对齐;本家族内部术语不改。

## 7. 偏好(preferences)
- 项目级偏好落 Working/<项目名>/.ccfa/preferences.json(脚手架时从 skill-config/ccfa/preferences.json 模板复制);
- 默认档位=均衡(balanced);语法润色类任务用轻盈,投稿复核/评审类任务用深入。

## 8. 强制调用(2026-11-29,对应 AGENTS.md 铁律 12)

- **本文件第 5 节与 `Schema/ccfa-integration.md` §2.1 表列场景,必须实际调用对应技能。** 以下理由一律不成立,出现即视为流程违规:
  - "我已读完该技能的 SKILL.md / 摘要,所以等价";
  - "结果大概已知,调用只是走形式";
  - "省 token / 省时间";
  - "由本地技能或编排器代做更省事";
  - "用户没明确说要用那个技能"。
- **前置不可省**:humanization → common → 本文件 → 目标技能,缺任何一步同样算未执行。
- **留痕**:每轮"产物入库清单"首列写实际调用的技能(按序);没写就是跳过,用户可查。
- **无法调用时**(环境缺文件/工具不可用):产物与对应 Wiki 页顶部加 `> [!ccf-exempt] 未经 ccf-X 复核:<原因>`,当轮告知用户,并在 `Wiki/Logs/log.md` 写 `deviation` 条目;豁免不得事后追认。
