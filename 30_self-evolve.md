---
title: self-evolve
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
  - #技能/元纪律
source: "C:/Users/%USERNAME%/.workbuddy/skills/self-evolve/SKILL.md"
---

# self-evolve（WorkBuddy 平台 Skill）

> 用途：自我进化四动作
> 真源：`C:/Users/%USERNAME%/.workbuddy/skills/self-evolve/SKILL.md`（改后须同步本文件）
> 触发：WorkBuddy 平台按 SKILL.md 的 description 自动命中；本文件是知识库资产镜像。

## 适用场景/原始描述
---
name: self-evolve
description: |-
  把「出错 / 被纠正 / 知识缺口 / 更优做法」当场记成条目，够格时晋升为规则或 Skill——自建零依赖版，不需要 GitHub、不需要第三方 hook。
  触发场景：命令或操作报错、模块找不到、权限被拒；用户说「不对」「你搞错了」「应该是」；用户要一个我做不到的能力；外部 API / 工具失败；发现自己知识过时或记错了；发现同一类活有更省事的做法；用户说「记住这个教训」「复盘一下」「别再犯」；收工前回顾本轮该沉淀什么。
  只做三件事：①捕获（learn.py add）②晋升（promote 到 MEMORY / CLAUDE.md / 闸门）③够格才建 Skill（先过 沉淀判定.sh）。不写 markdown 表格、不挂第三方脚本、只依赖 python 标准库。
---

# self-evolve

**核心：捕获不靠自觉，靠"每次出错必留痕"；晋升不靠感觉，靠硬门槛；建 Skill 不由我定，由 `沉淀判定.sh` 定。**

## 一、三处分工（写错地方 = 整条作废）

| 载体 | 只装什么 | 判据 |
|---|---|---|
`~/.workbuddy/memory/learnings/learnings.jsonl` | 学习条目（本技能） | 用 `learn.py add` 写，不手改 |
`~/.workbuddy/memory/learnings/错误速记.md` | 命令报错原始行（hook 自动写） | 归并后删行，不留垃圾 |
`~/.workbuddy/memory/踩坑本.md` | **错误 / 误判**（错了一次，怕再犯） | 走 `pit_write.sh`，进闸门拦截方式 |
`~/.workbuddy/memory/learnings/流程候选.md` | **可复用的做法**（做对了，值得复用） | 走 `沉淀判定.sh --add` |
`~/.workbuddy/memory/沉淀计数.tsv` | 族 × 次数 × 证据 | 只计数，不存内容 |

**同一个东西只准落一处。** 报错 → 坑本；做对了的流程 → 流程候选；"我认知错了" → 本技能。

## 二、捕获：什么才值得记（4 条，全不满足就不记）

| 分类 `--cat` | 记什么 |
|---|---|
`correction` | 我判断错了、被用户纠正过 |
`insight` | 发现了机制/因果，能解释"为什么" |
`gap` | 我不知道、查了才知道（含版本/API/平台规则变化） |
`practice` | 该这么干的具体做法 |

**不记（占 80%，记了就是垃圾）**：一次性的环境噪声、已经写进规则的老坑、用户偏好（该进 MEMORY）、能一句话搜到的事实。

```bash
P="C:/Users/%USERNAME%/AppData/Local/Programs/Python/Python312/python.exe"
"$P" ~/.workbuddy/skills/self-evolve/scripts/learn.py add --cat insight --text "现象+根因+以后怎么做" --ev "D:/产物路径"
```

## 三、晋升：3 个去处，各有硬条件

| `--to` | 去哪 | 硬条件 |
|---|---|---|
`memory` | MEMORY.md / 用户级 | 跨项目通用、每条都影响判断、判错就出事 |
`claude` | CLAUDE.md 某节 | 与知识库路由/格式有关 |
`gate` | 收工闸门.sh 或坑本「拦截方式」 | **能写成机器判据**（不依赖记性） |

```bash
"$P" .../learn.py promote L0003 --to gate --note "收工闸门第 13 项加一条 pending>8 WARN"
```
`--note` 必填且要写到"哪个文件哪一节"，否则"晋升"等于没发生——这是本技能唯一的防自欺设计。

## 四、建 Skill：本技能不负责，交给判定器

```bash
bash ~/.workbuddy/memory/沉淀判定.sh --judge <族> --io 1 --steps 4 --trig 3 --env 1 --once 0 --cmd 0 --overlap none
```
- `PASS` → 才允许写 `~/.workbuddy/skills/<名>/SKILL.md`
- `REJECT` → 不写，`--mark <族> 已否决` 记账，不许重复提议

**族名只有 8 个**：视频产线 / 表格处理 / 知识库路由 / 技能维护 / 文档产出 / 自媒体内容 / 求职 / 环境调试。

## 五、日常三条命令

| 场景 | 命令 |
|---|---|
收工前 | `learn.py list --status pending` → 逐条 promote / dismiss，不留 pending 过夜 |
看趋势 | `learn.py stats`（晋升率长期 0 = 只在记不消化） |
闸门自查 | `learn.py check`（>8 条 exit 3） |

## 六、与旧版 self-improvement 的差异（为什么换掉）

| 旧版 | 本版 |
|---|---|
三份 markdown 模板（LRN/ERR/FEAT） | 一个 JSONL，3 类字段 |
3 个 bash 脚本 + OpenClaw hook（ts/js） | 1 个 python 脚本，零 hook 依赖 |
靠 `git clone` 安装、查 GitHub | 无外部依赖 |
`extract-skill.sh` 直接生成 Skill | 必须先过 `沉淀判定.sh`，防 Skill 泛滥 |
hook 提醒每轮注入 ~100 token | 0 token（出错由 `error_watch.sh` 静默落盘） |
