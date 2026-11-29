---
title: HTML转自媒体封面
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
  - #技能/内容生产
source: "C:/Users/%USERNAME%/.workbuddy/skills/HTML转自媒体封面/SKILL.md"
---

# HTML转自媒体封面（WorkBuddy 平台 Skill）

> 用途：HTML转长图封面
> 真源：`C:/Users/%USERNAME%/.workbuddy/skills/HTML转自媒体封面/SKILL.md`（改后须同步本文件）
> 触发：WorkBuddy 平台按 SKILL.md 的 description 自动命中；本文件是知识库资产镜像。

## 适用场景/原始描述
---
name: html-to-media-cover
description: HTML转长图并适配自媒体封面尺寸；当用户需要将HTML内容转换为图片、生成自媒体封面、适配小红书/公众号等平台时使用
---

# HTML转自媒体封面

> **边界（2026-11-22 补）**：本 skill 只做「HTML→图片 + 尺寸适配」的格式转换，**不定义任何账号的封面设计规范**。抖音封面竖 3:4=1080×1440、横 4:3=1440×1080、配色与钩子位置一律以 `海报设计` skill 为准；下方示例里的 1080×1920 只是自定义尺寸用法演示，**不是抖音封面规格**（9:16 会被抖音裁切）。

## 任务目标
- 本Skill用于：将HTML文件转换为高清长图，并适配不同自媒体平台的封面尺寸
- 能力包含：
  - HTML→图片渲染（支持高清矢量输出）
  - 多平台封面尺寸适配（小红书、公众号等）
  - 智能裁剪/填充/缩放策略
- 触发条件：用户需要"HTML转图片"、"生成自媒体封面"、"适配小红书/公众号封面"等

## 前置准备
- 依赖说明：
  ```
  playwright>=1.40.0
  pillow>=10.0.0
  ```
- 系统依赖：
  ```bash
  # 安装Playwright浏览器（首次使用）
  playwright install chromium
  ```

## 操作步骤

### 标准流程

#### 步骤1：准备HTML内容
- 根据需要创建HTML文件或使用模板
- 确保HTML包含完整的样式（CSS）
- 支持响应式设计，便于后续适配

#### 步骤2：转换为长图
调用 `scripts/html_to_image.py` 转换HTML为图片：
```bash
python scripts/html_to_image.py \
  --html-path ./input.html \
  --output-path ./output.png \
  --width 1080 \
  --scale 2.0
```

**关键参数**：
- `--html-path`：HTML文件路径（必需）
- `--output-path`：输出图片路径（必需）
- `--width`：图片宽度（默认1080，建议1080或更大）
- `--scale`：缩放比例（默认2.0，值越大越清晰）

#### 步骤3：适配平台封面尺寸
调用 `scripts/adapt_image.py` 适配目标平台：
```bash
python scripts/adapt_image.py \
  --input-path ./output.png \
  --platform xiaohongshu \
  --output-path ./xiaohongshu-cover.png \
  --mode crop
```

**关键参数**：
- `--input-path`：输入图片路径（必需）
- `--platform`：目标平台（必需）
- `--output-path`：输出图片路径（必需）
- `--mode`：适配模式（默认crop）

**适配模式说明**：
- `crop`：裁剪模式，保留中心区域
- `fit`：缩放模式，保持比例填充空白
- `pad`：填充模式，智能填充背景色

#### 步骤4：校验输出
- 检查输出图片尺寸是否符合目标平台规范
- 验证图片清晰度和内容完整性

### 可选分支

#### 场景A：一次性转换+适配
```bash
# 先转长图
python scripts/html_to_image.py --html-path ./input.html --output-path ./temp.png

# 再适配目标平台
python scripts/adapt_image.py --input-path ./temp.png --platform wechat --output-path ./wechat-cover.png
```

#### 场景B：批量适配多个平台
```bash
# 转换一次长图后，适配多个平台
python scripts/adapt_image.py --input-path ./output.png --platform xiaohongshu --output-path ./xiaohongshu.png
python scripts/adapt_image.py --input-path ./output.png --platform wechat --output-path ./wechat.png
python scripts/adapt_image.py --input-path ./output.png --platform douyin --output-path ./douyin.png
```

#### 场景C：自定义尺寸适配
如目标平台未在预定义列表中，可以直接指定尺寸：
```bash
python scripts/adapt_image.py \
  --input-path ./output.png \
  --custom-width 1080 \
  --custom-height 1920 \
  --output-path ./custom.png \
  --mode fit
```

## 资源索引
- 核心脚本：
  - [scripts/html_to_image.py](scripts/html_to_image.py)（HTML→图片转换，支持高清矢量输出）
  - [scripts/adapt_image.py](scripts/adapt_image.py)（图片尺寸适配，支持多平台和自定义尺寸）
- 平台规范：见 [references/platform-specs.md](references/platform-specs.md)（包含所有平台尺寸定义、适配规则、使用示例）
- HTML模板：见 [assets/templates/example.html](assets/templates/example.html)（标准HTML长图模板，可直接修改使用）

## 注意事项
- 仅在需要处理大量图片或复杂尺寸计算时使用脚本，单次转换可手动执行
- 首次使用前必须执行 `playwright install chromium` 安装浏览器
- 高清输出建议 `scale=2.0` 或更高，但会增大文件体积
- 裁剪模式（crop）适用于封面，填充模式（fit）适用于完整内容展示
- HTML中的相对路径资源需要转换为绝对路径或使用Base64编码

## 使用示例

### 示例1：小红书封面生成
```bash
# 步骤1：转换HTML为长图
python scripts/html_to_image.py \
  --html-path ./my-content.html \
  --output-path ./long-image.png \
  --width 1080 \
  --scale 2.0

# 步骤2：裁剪为小红书封面（1080x1440，3:4）
python scripts/adapt_image.py \
  --input-path ./long-image.png \
  --platform xiaohongshu \
  --output-path ./xiaohongshu-cover.png \
  --mode crop
```

### 示例2：公众号封面生成
```bash
# 生成公众号首图（900x383，2.35:1）
python scripts/html_to_image.py --html-path ./article.html --output-path ./full.png
python scripts/adapt_image.py --input-path ./full.png --platform wechat --output-path ./wechat-cover.png --mode crop
```

### 示例3：自定义尺寸适配
```bash
# 适配为1080x1920竖屏
python scripts/adapt_image.py \
  --input-path ./image.png \
  --custom-width 1080 \
  --custom-height 1920 \
  --output-path ./vertical.png \
  --mode fit
```
