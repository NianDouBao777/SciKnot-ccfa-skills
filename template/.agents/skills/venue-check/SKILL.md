---
name: venue-check
description: 论文摄入时自动检查 venue:Wiki 无记录则搜索"级别 + 大致截稿节奏"并创建 venue 页。
when_to_use: paper-ingest 建源卡后自动触发;也可显式调用("检查/补充 X 会议的级别与截稿")。
---

# venue 自动检查技能 venue-check

## 触发识别
- paper-ingest 第 2 步(确认元数据)后自动执行:对源卡的 Venue 字段;
- 用户说"XX 会议/期刊什么级别""补充 venue 信息"时显式触发。

## 工作流
1. **查库**:Wiki/Venues/ 是否已有该 venue 页(按 frontmatter 的 full_name/short_name 匹配);
2. 已有 → 结束;若该页 tier/cadence 为空,顺手搜索补充;
3. 没有 → 搜索(web_search:venue 名 + "级别/分区" + "截稿时间"):
   - 创建 `Wiki/Venues/{全称}.md`,**只填两项**:tier(级别)+ cadence(大致截稿节奏);
   - cadence 确凿查到 → 写入;查不到 → 留空(@LINT_SCHEDULE@ lint 会提示用户);
4. 论文摘要页 §1 加 venue 链接 [[venue 页]];
5. build / log / 门禁 / 提交(随所属 ingest 一起完成)。

## 规则
- 自动创建的 venue 页只填级别与截稿节奏两项,不写投稿经验等主观内容(留给人工);
- **不编造**:查不到的字段留空,不得臆造级别或截稿时间;
- 期刊类 venue:cadence 写"滚动审稿,无固定截稿"(这是确切信息,不算缺失)。
