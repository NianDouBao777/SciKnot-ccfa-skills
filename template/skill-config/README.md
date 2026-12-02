# skill-config —— 外部技能家族定制配置层

> 本目录只被智能体在执行第三方技能(当前:CCFA-Skills)时读取,不进 Wiki 图谱;git 跟踪。
> Schema/ 是规则的权威出处;本目录存放"供技能执行时读取的个性化执行件"(prompt、偏好、checklist 副本)。

## 目录
- ccfa/rules.md —— 触发任一 ccf-* 技能时必读的定制规则(preflight 第 3 步)
- ccfa/tiers/paper-medium.md / paper-high.md —— 论文分级流水线 Stage 3 的分级 prompt(决议 8:DSH 起草初稿,待人类审核)
- ccfa/preferences.json —— 日月配置台个人偏好外置落点(决议 6:启用,必选)

## 加载纪律
- 触发 ccf-* 时:humanization → common → ccfa/rules.md → 目标技能;
- tiers/ 只在论文流水线 Stage 3 读取对应一份;禁止整目录读入。
