---
title: Obsidian 知识库搭建与自生长维护
type: skill
created: 2026-09-30
updated: 2026-10-01
used_count: 2
tags:
  - 技能/知识管理
  - 技能/Obsidian
---

# Obsidian 知识库搭建与自生长维护

从零搭建 Obsidian 库，或把已有库改造为「自生长知识库」（raw → wiki 编译 → 问答）。

## 适用场景
- 第一次搭 Obsidian 知识库
- 把旧的分类体系（按文件夹分）改造成 Karpathy 式 raw/mine/wiki 体系
- 给库写 CLAUDE.md 让 AI agent 知道规矩

## 前置条件
- 知道 Obsidian 仓库路径（可从 `%APPDATA%\obsidian\obsidian.json` 读取）
- 明确隐私红线
- 已有素材盘点清单（见 skill 01）

## 步骤

1. **定位仓库**
   - 读 `%APPDATA%\obsidian\obsidian.json` 拿 vault 路径
   - 完成标准：路径可读写

2. **建目录结构**（以 `CLAUDE.md` §1 为准）
   - 自生长版（**唯一推荐**）：`raw / mine/{drafts,published,ai} / wiki / output{q,a} / skills / _meta`
     —— `raw/` 按主题分子目录并在主题内放 `_索引.md`；`wiki/` 每主题一个 `_主题页.md`
   - ⛔ **经典版已废弃**（`00-inbox / 01-projects / 02-learning / 03-resources / 04-archive`）：
     旧库迁出后会只剩**空子目录**，会被体检计入文件数、也会误导后续 AI 重新建这套目录，**发现即删**
   - 完成标准：目录建齐，命名一致，且库里不存在废弃目录残留

3. **归档入库**
   - 复制方式（原文件不动）
   - 命名 `类别_日期_主题.扩展名`
   - 非 md 文件额外生成同名知识卡片（md），卡片里链接附件
   - 完成标准：每个文件可溯源

4. **建知识卡片 / wiki 条目**
   - 标准格式：frontmatter + 摘要 + 正文 + 相关 + 来源
   - AI 生成的必须标 `ai_generated: true`
   - 完成标准：每条有来源

5. **建立关联网络**
   - 按主题建 `_主题页.md`（MOC），画主线脉络图
   - 同一主题条目互相链接
   - 建 `wiki/index.md` 总索引（主题/项目/时间线/人物 四维）
   - 完成标准：无孤儿页

6. **写 CLAUDE.md**
   - 分类规则、wiki 格式、链接规则、问答模式、每日/每周任务
   - 完成标准：agent 读完知道怎么干活

7. **校验**
   - 双链校验（含附件）
   - 孤儿页检查
   - 完成标准：断链为 0（附件链接不算断链，但要确认附件存在）

## 已知坑

- **手动装社区插件**：三件套 `main.js` / `manifest.json` / `styles.css`，**目录名必须等于 manifest 里的 `id`**，还要手动追加到 `.obsidian/community-plugins.json`，装完必须重启 Obsidian
- **Copilot V4 架构变了**：它本身不含模型，必须接入 opencode / Claude Code / Codex 之一才能工作（旧版是填 API key 直接聊天）
- **Obsidian 会把 ``[[目录名]]`` 自动创建成空笔记** → 引用目录时用路径文本或反引号，不要用双链
- **卡片 md 与附件同名**（只有扩展名不同）会让校验脚本误报断链，实际 Obsidian 能正常解析 ``[[xxx.pdf]]``
- **大文件第一次下载可能超时**：GitHub release 的 main.js 常有几 MB，`curl` 要加 `--retry` 和足够的 `-m` 超时
- **插件最低版本**：看 manifest 的 `minAppVersion`；Obsidian 版本可从 `%APPDATA%\obsidian\obsidian.log` 里 "Latest version is x.x.x" 读到

## 相关文件
- `CLAUDE.md`（库的运行规则）
- `archive_to_obsidian.py`、`check_links.py`、`fix_links.py`

## 已知坑（2026-11-27 坑本体系改造补充）

- **坑本停在 case 记录层 = 记了也白记**：116 条坑原有 detail 1/115、transfer 3/115、reflection 6/115。坑#376 在 11-26 就写了「音画不同步属 FAIL、禁流时长冒充内容正确」，11-27 原样重犯。
- **五字段 schema（坑#431/#432）**：detail（微观写死到命令/参数）+ tags（域标签数组）+ transfer（跨场景迁移+统一判据）+ archetype（law 定律/case 个案）+ reflection（为什么栽）。判据=能回答「换到别的场景我怎么用」，答不出只是记录不是定律。
- **定律建好没接进每轮 = 没建（坑#433）**：laws_library.json 建好 11 条却只在检索末尾一句 hint。交付前必答「它在每轮工作哪一秒被读到」，接=写进 UserPromptSubmit 钩子 + 台账。
- **外部文档入库逐字真源（坑#441）**：含 `## 三、原文全录` 的文档，只取段内 `>` 逐字行为真源；AI 评分/旁注/整理金句不进真源，防 AI 润色冒充本人原话。
- **批量切分关键词造碎片（坑#402）**：禁按字数切中文生成关键词；只手写口语别名或按标点边界取完整短语。批量改前备份 + 3 条小样本验证 + 多说法召回测试。
