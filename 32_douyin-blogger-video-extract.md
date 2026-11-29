---
title: douyin-blogger-video-extract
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
  - #技能/数据采集
source: "C:/Users/%USERNAME%/.workbuddy/skills/douyin-blogger-video-extract/SKILL.md"
---

# douyin-blogger-video-extract（WorkBuddy 平台 Skill）

> 用途：抖音博主视频提取入库
> 真源：`C:/Users/%USERNAME%/.workbuddy/skills/douyin-blogger-video-extract/SKILL.md`（改后须同步本文件）
> 触发：WorkBuddy 平台按 SKILL.md 的 description 自动命中；本文件是知识库资产镜像。

## 适用场景/原始描述
---
name: douyin-blogger-video-extract
description: 抖音知名博主全量视频原文提取入库。当用户要求「扒某博主的全部视频/所有作品」「提取抖音视频逐字稿/原文进知识库」「不管有无字幕都要视频文字」「批量下载某抖音博主视频并转写」时使用本 skill。覆盖双签名风控突破（a_bogus + x-secsdk-web-signature）、批量下载、whisper 无字幕转写、文字视频/图文/音乐类分型处理、Obsidian 入库全链路。实战验证：姜胡说 640 作品 / 231 视频 / 6GB / 16h 音频全程闭环。
agent_created: true
---

# 抖音博主全量视频原文提取

## Overview

把抖音博主的全部作品原文（不论有无字幕）提取并入库 Obsidian。核心能力：
突破抖音 Web 端双签名风控 → 枚举全量作品 → 批量下载视频 → whisper 本地转写 →
特殊类型（文字视频/图文/音乐）分型补全 → 按规范入库 raw/博主名/。

**实测基准**（姜胡说，231 个待处理 / 6GB / 16h 音频）：全程 5-6 小时，人工操作 < 30 分钟。

## 快速开始

完整 SOP 见 `references/workflow.md`（六步：准备 → 枚举 → 下载 → 转写 → 分型 → 入库），
先读它再动手。核心命令速查：

```bash
# 1. 枚举博主全部作品（需 sec_uid + cookies + url_template.json）
python scripts/dy_enum.py --sec-uid <sec_uid> --cookie ../douyin_cookies.txt \
    --template url_template.json --out all_awemes.json

# 2. 批量下载（540p，断点续跑，串行防风控）
python scripts/dy_download.py --sec-uid <sec_uid> --cookie ../douyin_cookies.txt \
    --ids need_ids.json --outdir audio

# 3. whisper 转写（与下载并行，自动接新文件；medium+int8 约 8 倍实时）
python scripts/whisper_batch.py --audio-dir audio --outdir transcripts --target <N>

# 4. 0 段作品分型（文字视频/图文/音乐/失效）
python scripts/dy_types.py --sec-uid <sec_uid> --cookie ../douyin_cookies.txt \
    --ids empty_ids.json --outdir images
```

## 脚本索引（scripts/）

| 脚本 | 职责 |
|---|---|
| `dy_sign.py` | **共享签名模块**（不要单独跑）：cookie 加载、a_bogus、页面 secsdk 加签、DySigner 会话类、detail/enum URL 构建、清晰度选择。所有 dy_*.py 依赖它 |
| `dy_enum.py` | 枚举博主全量作品 → all_awemes.json（翻页 max_cursor） |
| `dy_search_user.py` | 关键词搜用户 sec_uid（httpx 直发；可能撞验证码返回空） |
| `dy_search_browser.py` | 浏览器渲染搜索页找 sec_uid（拦截响应 + DOM 兜底） |
| `dy_download.py` | detail 接口逐个拉取 + 540p 下载（断点续跑、单失败隔离、无音频轨自动回退 download_addr） |
| `fix_noaudio.py` | 批量修补历史遗留的无音频轨文件（幂等，下载跑完后单独执行） |
| `whisper_batch.py` | 扫 audio/ 批量转写（断点续跑、自动等待补下载） |
| `dy_types.py` | 0 段作品查 aweme_type + 下载图文图片 → empty_types.json |
| `srt2txt.py` | 剪映导出 SRT/纯文本 → 管线格式（剪映手动路线备用） |
| `watchdog.py` | **长任务自愈守护**：自动探测带依赖的解释器拉起 download+whisper 双子进程；子进程死了自动重启（断点续跑）；单例锁防计划任务重复拉起。配合 Windows 计划任务做进程被杀后的自愈（见下） |

## 换博主时的改动点

1. `--sec-uid`：博主主页 URL 末尾（`douyin.com/user/MS4wLjABAAAA...`）；
   拿不到时用 `dy_search_user.py`/`dy_search_browser.py` 搜（可能撞验证码），
   或让用户提供主页/视频分享链接
2. `douyin_cookies.txt`：登录态失效后从浏览器重新导出（Netscape 格式）。
   **Cookie-Editor 导出的 `#HttpOnly_` 行已兼容**（2026-10-18 修复）；
   导出后先跑 `load_cookie_header()` 确认 sessionid 在列表里
3. `url_template.json`：直接复用旧模板即可——`build_enum_url` 会用
   `--sec-uid` 自动覆盖模板里的 sec_user_id（2026-10-18 修复）；
   仅当接口升级报错才需重新抓包
4. `whisper_batch.py --target`：本批 need_ids 数量
5. 入库目录：`raw/博主名/`，frontmatter 的 author/video_id 相应替换

## 关键决策（踩过坑才知道的）

1. **双签名缺一不可**：URL 的 `a_bogus`（f2 算法）+ header 的
   `x-secsdk-web-signature`（页面 secsdk 生成）。机制详解 → `references/double-sign.md`
2. **必须串行**：并发下载/枚举会触发风控全量 403。中了停 10-30 分钟冷却
3. **whisper 0 段 ≠ 失败**：先查 PyAV 解码确认文件完好，再用 dy_types 查类型。
   文字视频（desc 即原文）/ 图文（读图提取）/ 音乐类 / 失效，四种处理 →
   `references/pitfalls.md` B1
4. **剪映不能全自动**：智能字幕必须客户端手动触发且有免费额度限制；仅作手动抽检备用
5. **入库后必须对账**：need_ids vs 库内文件集合，差集为 0 或正当理由（失效作品）。
   空占位文件会导致更新静默失败（pitfalls C2）
6. **环境三锁**：PyAV 必须 14.0.1；HF 下载用镜像 + 禁 xet；Windows NVIDIA DLL 要同时
   add_dll_directory + 改 PATH（whisper_batch.py 开头已内置）

## 长任务自愈（Windows 计划任务 + watchdog）

全量抓取+转写常跑数小时，环境（daemon 世代切换/会话断连）会周期性 kill 长时后台进程树，
两个子进程会**无 traceback 同时死掉**。靠 watchdog 自动重启 + 计划任务兜底自愈：

```bash
# 1. watchdog 守护（参数化为当前博主）
python scripts/watchdog.py --sec-uid <uid> --cookie douyin_cookies.txt \
    --ids need_ids.json --audio-dir audio --outdir transcripts \
    --target <N> --model <whisper-medium 绝对路径> --sleep 1.0

# 2. 注册 Windows 计划任务：每 10 分钟拉起 watchdog 做自愈
#    （watchdog 自带单例锁，旧实例活着时新实例自动退出，不会双份抢活）
export MSYS2_ARG_CONV_EXCL="*"   # Git Bash 必须，否则 /tn 被转义成路径
schtasks /create /tn "XL_Watchdog" \
  /tr "\"<绝对路径 python.exe>\" -u <绝对路径>/scripts/watchdog.py --sec-uid ... " \
  /sc minute /mo 10 /f
# 立即触发：schtasks /run /tn "XL_Watchdog"
```

**两个必踩的修复**（已写进 watchdog.py，不要回退）：
- **不信任 sys.executable**：daemon 可能用不带 httpx/faster_whisper 的解释器拉起
  watchdog，导致子进程瞬间 `ModuleNotFoundError`。watchdog 改为自动探测能
  `import httpx, faster_whisper` 的解释器来拉子进程。
- **单例锁**：计划任务每 10 分钟触发一次，若旧 watchdog 还活着不加锁会再拉一套
  download+whisper，双份抢活可能 OOM。用 pid 锁文件保证全局单实例。

## 质量基准（medium + int8 @ RTX 3050 4GB）

- 速度：约 8 倍实时（274s 音频 35s 转完）
- 质量：普通话口播语义连贯、断句合理；**无标点**（medium 中文特性）；偶有错别字/数字误差，
  高价值内容建议人工抽查
- 长视频无压力：57 分钟访谈 455s 转完

## Resources

- `references/double-sign.md` — 双签名机制、风控规律、url_template 说明
- `references/pitfalls.md` — 全链路踩坑库（签名/下载/转写/入库四阶段，现象→原因→解法）
- `references/workflow.md` — 六步完整 SOP + 各阶段耗时参考
