# 命名与文件约定

## 1. 文件名
- **论文摘要页**:文件名 = **真实论文标题**(英文论文用英文标题;中文论文用中文标题);bibkey 写入 frontmatter 的 `bibkey` 字段,用于与源卡/两级制对齐。
- **论文源卡**:仍为 `{bibkey}.md`(小写)——源卡是机器对齐的锚点,不面向人读。
- **人物实体页**:用**英文名**作文件名,中文名放 aliases;机构/公司等其他实体可用中文文件名。
- **概念/主题/项目等页面**:中文文件名(如 `概念示例.md`);英文名与缩写放入 frontmatter 的 aliases。
- **comparison/synthesis 页**:中文短名,如 `方法甲与方法乙对比.md`。
- **会议纪要/周报**:日期开头,如 `2026-11-25 组会纪要.md`、`2026-W48 周报.md`。
- 源卡与摘要页同名(同为 bibkey),但分属 Raw/ 与 Wiki/,不冲突。

## 2. 日期格式
- 一律 `YYYY-MM-DD`;日志条目前缀 `## [YYYY-MM-DD] {ingest|query|lint} | 标题`。

## 3. BibTeX key 规范
@if:zotero - 以 Zotero Better BibTeX 自动生成的 key 为准;
- 未入 Zotero 的来源,由人类指定或智能体按 `第一作者姓氏YYYY关键词` 生成(小写,无空格);@endif:zotero
@if:!zotero - 由人类指定或智能体按 `第一作者姓氏YYYY关键词` 生成(小写,无空格);@endif:!zotero
- `Raw/Bibtex/` 内文件按主题分文件存放;用 bibtex_tool.py 做去重与校验。

## 4. 目录归属
- 文献源卡只放 `Raw/Sources/{Papers,Surveys,Books}/`;
- Wiki 页面按类型归属固定文件夹,不得混放;每个文件夹有自动生成的 index.md。

## 5. 禁止项
- 文件名禁止:首尾空白,以及 `/ \ : * ? " < > |` 等特殊字符;
- vault 内部引用禁止标准 markdown 链接,一律 `[[wikilink]]`;
- 禁止出现同名页面(标题重复时,用别名消歧并写进 aliases)。

## 6. 别名(aliases)
- 每个概念/实体页在 aliases 收录英文名、缩写、常见译名,保证检索命中;
- 论文页 aliases 收录论文中文译名与常用简称。
