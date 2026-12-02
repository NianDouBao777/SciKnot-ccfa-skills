# 新文件关系审查(四态判定)

> 位置:任何新文件/新内容入库前的必经判定;与学术诚信规范(academic-integrity.md)同属"入库质量"防线。
> 核心:新内容 vs 库内已有内容,判定为**全新 / 重复 / 扩展 / 矛盾**四态之一;矛盾态必须显式提示用户裁决。

## 1. 触发场景
- ingest/paper-ingest 摄入新来源(含 Raw/Staging 落盘的文件);
- observe 提案新建页面(L2)前;
- 任何"外部内容拟进入 Raw/Wiki"的操作(外部技能产物入库同样适用)。

## 2. 判定流程
1. **召回候选**:以标题/别名/主题簇/bibkey 经 search-catalog 或 embedding 索引召回库内相近页面与源卡(≤@TOP_K@ 条);
2. **比对**:与候选逐页比对内容(结论/方法/数据/时间),得出四态之一:

| 判定 | 判据 | 处置 |
| :--- | :--- | :--- |
| 全新(new) | 库内无同源、同主题内容 | 正常建页入库,页面记 `entry_relation: new` |
| 重复(duplicate) | 同源卡/同页已存在且无新增信息 | 不重复建页;同源不同形的文件合并保留一份,另一份不入 Wiki/(或标注后归档);log 记 duplicate 条目 |
| 扩展(extension) | 库内已有页,新内容是增量 | 增量更新:补节/追加增量讨论记录/加 sources/刷新 freshness 与 updated;不重建页面;记 `entry_relation: extension` |
| 矛盾(conflict) | 新内容与库内结论/数据冲突 | 见第 3 节(P0 重点处理) |

3. 判定结果写入 log(`ingest | 标题 | relation=new/duplicate/extension/conflict`),页面 frontmatter 记 `entry_relation`(可选字段)。

## 3. 矛盾(conflict)的 P0 处理
- 双方页面加 `> [!contradiction]` callout(写明:矛盾点、双方依据、发现日期);
- 双方 frontmatter 加 `conflicts_with` 互指(新页指向旧页,旧页必须回指);
- **必须显式提示用户裁决**(对话明示"发现矛盾:新 X vs 旧 Y,请裁决"),**不静默覆盖、不自动采信任何一方**;
- 裁决结果只有三种,且都须人工确认:
  - 采信新 → 旧页 `status: superseded` + `confidence: low`(硬遗忘流程);
  - 保留旧 → 新内容标注争议后按用户决定不入库或入 contrast 记录;
  - 悬置 → 双方保持 contradiction 标注,列入每周 lint"需确认"跟踪;
- 未裁决前**不得删除、不得降级任何一方**;裁决与依据记 log(conflict 条目);
- 矛盾被用户裁决后,解除标注时同样记 log。

## 4. 与 lint 的关系
- 每周 lint:O 节执行关系审计(判定记录完整性、互指完整性、未裁决矛盾提醒、重复检测);
- 季度时效复核(maintain):对 importance=A/B 页做全量关系复查(被新来源推翻未标注、矛盾悬置、重复累积),输出季度矛盾清单。
