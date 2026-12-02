---
name: llm-wiki-ingest
description: 把新的原始来源(论文/文章/转写/仓库等)编译进 Wiki 的完整摄入工作流(科研优化版)。
when_to_use: 用户带来新来源并希望进入知识库时;触发词见下。
---

# 摄入技能 llm-wiki-ingest

## 触发识别(泛化,用户不必说“ingest”)
出现以下任一信号即进入本技能:
- 用户上传/给出新文件或链接,并伴有“读一下 / 看一下 / 分析 / 整理 / 总结 / 摄入 / 归档 / 存进知识库 / 帮我消化 / 入库吧”等意图;
- 用户把文件放进 `Raw/Sources/` 或 `Raw/Staging/` 后说“处理 / 开始 / 继续”;
- 用户说“把这篇记下来”“这篇值得精读”。

边界(不是 ingest):
- 只是闲聊中提及某篇**已入库**论文 → 走 observe(追加增量讨论记录),不重建页面;
- 问“这篇讲了什么”但既没给文件也没说入库 → 先 query 查库,库中无再询问是否摄入。

## 工作流
0. **操作前安全预检**:查看 `Wiki/Logs/log.md` 末尾条目;若上一条是 ingest 而对应源卡/页面缺失或不完整 → 先报告并建议恢复/回滚,再开始新工作(见 `Schema/safety-protocols.md`);
1. 定位来源:确认文件/链接;网页来源先做去噪(阶段 8 前手动剥离导航/广告,保留正文);
2. 按来源类型建源卡(模板 `_templates/source-note.md`),必填:`Title / Authors / date_published / ContentType / Bibkey(若有)/ FileLocation / Abstract(原文)/ freshness / Processed`;
   - 大文件原则:>@SIZE_MB@MB 不入库,只记地址;论文永不存全文;
3. 与用户按 12 步框架讨论(论文)或 3–5 个要点(其他来源),确认重要性 A/B/C 与 freshness 判级;
4. 在 Wiki/ 建/更页面(一次 ingest @INGEST_MIN@–@INGEST_MAX@ 页):摘要页 + 概念页 + 主题页 + 实体页,交叉引用 ≥2 页;
5. 更新 `Wiki/index.md`(对应簇节)与 `Wiki/Logs/log.md`(格式 `## [YYYY-MM-DD] ingest | 标题`);
6. 运行维护门禁(阶段 4 前执行等价人工检查);
7. git 提交(若有):`ingest: {标题}`。

## 科研优化
- **四态关系判定**:入库前按 `Schema/file-relation.md` 判定全新/重复/扩展/矛盾;矛盾 → 双方 `> [!contradiction]` + `conflicts_with` 互指 + **显式提示用户裁决**;判定结果写 log 并记 `entry_relation`;
- **时效性必填**:源卡 `freshness` 必填(frontier/current/aging/classic,判级见 `Schema/frontmatter-schema.md`),`date_published` 尽量精确到日;
- **claim↔证据表必填**:论文摘要页第 7 节必须建 claim↔证据映射,不能只写“作者做了什么”;
- **与我研究的关联**:摘要页第 1 节“我读它的目的”与第 12 节“与我研究的结合点”必须填,否则提醒用户;
- **增量优先**:库中已有该论文摘要页时,本次=更新页面 + 追加“增量讨论记录”,不重建;
- **批量安全**:一次 >3 个来源先估算 token,超模型输出上限 @TOKEN_PCT@ 时拆成顺序会话;遵守单写者规则。
