---
title: workbuddy-solopreneur
type: skill
source_platform: workbuddy
status: ai-draft
ai_generated: true
created: 2026-11-22
updated: 2026-11-22
used_count: 0
tags:
  - 类型/笔记
  - 状态/进行中
  - #技能/商业分析
source: "C:/Users/%USERNAME%/.workbuddy/skills/workbuddy-solopreneur/SKILL.md"
---

# workbuddy-solopreneur（WorkBuddy 平台 Skill）

> 用途：一人公司方法论
> 真源：`C:/Users/%USERNAME%/.workbuddy/skills/workbuddy-solopreneur/SKILL.md`（改后须同步本文件）
> 触发：WorkBuddy 平台按 SKILL.md 的 description 自动命中；本文件是知识库资产镜像。

## 适用场景/原始描述
---
name: workbuddy-solopreneur
description: |
  用于把 AI 从给答案的聊天框改造成给成果的工作台：设计一人公司的分工结构、
  写派任务规格、内容复用与一稿多投、知识库入库与检索、最小可行产品验证、
  自动化判停与人工复核、飞轮闭环、先手动跑通再自动化、口径先于看板、
  本地纯文本数据主权。
  关键触发词（中英双写）：一人公司 / solopreneur、派任务 / delegate a task、
  闭环 / closed loop、一稿多投 / content repurposing、知识库 / knowledge base、
  人工复核 / human review、先卖后做 / validate before building、
  指标口径 / metric definition、数据主权 / data sovereignty。
  何时不用：询问某款 AI 工具的安装步骤、插件配置、官网地址、当前价格、
  版本功能清单或具体平台审核流程；寻求收益承诺与金句口号；需要联网查最新资料。
metadata:
  cangjie.generated-by: cangjie-tools v2.5.0
  cangjie.variant: single
  cangjie.bundle-id: bundle.workbuddy-solopreneur
  cangjie.capability-count: 10
  cangjie.entrypoint-count: 1
---
# WorkBuddy 一人公司项目搭建 + AI+Obsidian 第二大脑 — 全书能力入口

## 触发与不触发

**适用**：与本书能力域相关的咨询与任务（见下方路由表的意图列）。
**不适用**：
- 具体工具的安装、插件配置、按钮位置、官网地址与当前价格版本快照。
- 平台审核、备案、主体认证等由外部平台裁定的流程。
- 收益承诺、营收预测与「学完就能赚钱」式营销话术。

## 核心原则（常驻速览，概览类问题读到这里即可回答）

1. 判断一条活该不该交出去，问这是执行还是取舍，而不是 AI 会不会做。
2. 以跑通为唯一进度单位，一个能跑通的闭环价值远大于五个半成品。
3. 产出的确定度上限等于输入的确定度，结果不对先补规格不要先换模型。
4. 可事后检查且错了能改才自动化，涉及钱、账号、不可挽回必须人工。
5. 知识以软件无关的本地纯文本落地，选工具看能否无损读、能否带走。

## 能力路由（先读本表，按意图加载 1 张能力卡）

| 用户意图 | 先读 | 补读/备注 |
|---|---|---|
| 这批 AI 生成的选题或文案我该采用哪一条；设计自动化链路时哪些步骤必须留给人拍板；模型变强后要不要减少人工把关；自己反复发指令改一两个字反而更慢 | references/capabilities/human-decision-ai-execution.md | references/capabilities/automation-gate-human-check.md、references/capabilities/manual-first-then-automate.md |
| 同时有五个想自动化的重复劳动先做哪个；让日报自动变成周报月报而不用各写各的；铺了几条流水线却一条都没端到端跑通；验收一套系统是否离开我也能跑 | references/capabilities/flywheel-closed-loop.md | references/capabilities/manual-first-then-automate.md、references/capabilities/knowledge-store-use-return.md |
| 一份素材要分发到多个平台；一篇长文想衍生出多种形态又不想重写；每月报告只有数据变化能不能别重写；批量生成的各平台版本太像需要差异化 | references/capabilities/content-reuse-matrix.md | references/capabilities/flywheel-closed-loop.md、references/capabilities/knowledge-store-use-return.md |
| 几百篇散落笔记算不算知识库；资料存了每次都找不到；让 AI 找出文档之间的联系并建链接；给 AI 开资料权限时可见范围怎么定 | references/capabilities/knowledge-store-use-return.md | references/capabilities/local-markdown-data-sovereignty.md、references/capabilities/flywheel-closed-loop.md |
| 还没收到订单要不要先囤货；产品还没做能不能先挂出去看有没有人付钱；测试预算有限该集中一个还是分散测多个；在四种形态里选一个先做 | references/capabilities/mvp-test-before-build.md | references/capabilities/automation-gate-human-check.md、references/capabilities/flywheel-closed-loop.md |
| 这个流程能不能全自动不用管；改价或提交要不要我点确认；缺数据时系统会不会自己编一个数；用固定词表一键替换违禁词是否可行 | references/capabilities/automation-gate-human-check.md | references/capabilities/task-brief-four-elements.md、references/capabilities/human-decision-ai-execution.md |
| 怎么写需求它才懂而不是反复返工；手动跑对但挂成定时就失败；结果里出现了我没提供过的文件名或数字；要把一次成功做法固化成模板 | references/capabilities/task-brief-four-elements.md | references/capabilities/automation-gate-human-check.md、references/capabilities/manual-first-then-automate.md |
| 能不能直接用别人封装好的技能跳过自己跑一遍；刚学会一个流程想立刻挂定时或封装；写技能描述时说不出哪一步最容易错；定时开关已经开了但从没手动验收过 | references/capabilities/manual-first-then-automate.md | references/capabilities/flywheel-closed-loop.md、references/capabilities/automation-gate-human-check.md |
| 准备做经营看板但利润用哪个公式还没定；同一指标在日报周报看板里对不上；讨论焦点变成这数怎么算的；多平台对比利润率担心算法不一致 | references/capabilities/metric-caliber-before-dashboard.md | references/capabilities/automation-gate-human-check.md、references/capabilities/flywheel-closed-loop.md |
| 换 AI 笔记工具担心历史数据被锁死；Word 或 PDF 丢给 AI 老是读错层级；决定知识库存 md 还是 doc；被炫酷插件吸引准备花时间配置 | references/capabilities/local-markdown-data-sovereignty.md | references/capabilities/knowledge-store-use-return.md、references/capabilities/content-reuse-matrix.md |

**非能力类查询**：
- 书名/作者/章节/整书概览 → references/overview.md
- 术语解释 → references/glossary.md
- 决策规则速查（不需要原文依据时） → references/cheatsheet.md
- 完整意图与关键词索引（本表未覆盖的意图先查这里） → references/capability-index.md

## 加载规则

- 每次任务先读本文件，再按路由表加载 **1** 张能力卡；任务明确跨域时最多加载 2 张。
- 概览/书名类问题不加载能力卡，用「核心原则」与 overview.md 回答。
- 路由表与 capability-index.md 都无法命中的意图，明确告知超出本书范围，不要硬套。

## 边界与判停

- 用户要的是某产品这一版怎么点、怎么装时，停止蒸馏并说明属工具版本绑定。
- 待自动化动作涉及资金、账号身份或不可挽回的对外动作时，停止并交人工确认。
- 缺数据或出现疑似编造数字时，停止续跑并把异常报给人。
