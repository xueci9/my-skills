---
title: windows-ai-env-debug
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
  - #技能/环境搭建
source: "C:/Users/%USERNAME%/.workbuddy/skills/windows-ai-env-debug/SKILL.md"
---

# windows-ai-env-debug（WorkBuddy 平台 Skill）

> 用途：Windows AI 环境排障
> 真源：`C:/Users/%USERNAME%/.workbuddy/skills/windows-ai-env-debug/SKILL.md`（改后须同步本文件）
> 触发：WorkBuddy 平台按 SKILL.md 的 description 自动命中；本文件是知识库资产镜像。

## 适用场景/原始描述
---
name: windows-ai-env-debug
description: Windows 本机部署和调试 AI 项目的排障手册。当在 Windows 上安装或运行 PyTorch / CUDA / ONNX Runtime / TTS / 数字人 / ComfyUI / 训练与推理脚本，遇到装不上、import 就静默退出、GPU 用不上、训练崩在中途、localhost 服务连不上、看不到日志、跑得极慢时使用。也用于"这套东西昨天还能跑今天不行了"的回归排查。
---

# Windows 本地 AI 工程排障

## 第一原则：先分清是环境层还是代码层

90% 的"跑不起来"是环境问题，不是代码问题。判断只需要一条：

**有没有 Python traceback？**

- **有 traceback** → 代码层 / 依赖缺失，直接看栈顶
- **没有 traceback，进程静默退出或只剩一行 exit code** → 原生库层崩溃（CUDA / cuDNN / onnxruntime / DLL），Python 抓不住，调 `except` 没用
- **日志文件是空的** → 死在 `import` 阶段，根本没进业务逻辑

先做这一步，能省掉一小时瞎改代码。

## 排查顺序（从便宜到贵，不许跳）

1. **最小复现**：只 import 那一个库，`python -c "import torch; print(torch.__version__, torch.cuda.is_available())"`。崩在这里，问题就在这个库
2. **看日志是不是空的**：空的 = import 阶段死，不是逻辑错
3. **降级到 CPU 跑一遍**：能跑通 = 环境/驱动问题，功能本身没问题。把"能不能用"和"快不快"分开治
4. **核对版本矩阵**：torch 的 CUDA 版本 / onnxruntime 版本 / cuDNN 版本 / 驱动版本，四者必须对得上（对照 `references/pitfalls.md` 的矩阵表）
5. **一次只改一个变量**：同时换源 + 降版本 + 改代码，等于没排查
6. **查代理**：Windows 上 localhost 请求会莫名其妙走代理，见坑 #5

## 高频坑速查

| 现象 | 大概率原因 | 去哪看 |
|---|---|---|
| `pip install torch` 装完 `cuda.is_available()` 是 False | 清华/阿里源里的 torch 是 CPU 版；多个 `--index-url` 互相覆盖，最后一个生效 | 坑 #1 |
| 进程 10 秒左右静默退出，无 traceback，无输出 | onnxruntime-gpu 或 CUDA 运行时 DLL 版本不匹配，C++ 层直接杀进程 | 坑 #2 |
| 后台起的服务几秒后消失，日志空 | Bash 后台进程在命令返回时被进程树清理 | 坑 #3 |
| `curl localhost` 返回 502 / 400，但服务其实活着 | Windows 透明代理拦截了 127.0.0.1 | 坑 #4 |
| 训练到 epoch 1 结束就崩，但 ckpt 已生成 | 保存时 `shutil.move` 的目标目录不存在 | 坑 #5 |
| ckpt 加载报 `WindowsPath` / `weights_only` 相关错 | torch 2.6 起 Lightning resume 默认 `weights_only=True` | 坑 #6 |
| 推理报"参数为空 / speaker 列表为空"，但参数明明传了 | 上游真实异常被 `try/except` 吞了 | 坑 #7 |
| 训练格式 ≠ 推理格式，直接换文件加载失败 | s1 是 Lightning ckpt，s2 是 `{model, iteration, optimizer}`，api 要 `{weight, config}` | 坑 #8 |
| 模型从 HuggingFace 下不动 | 直连被墙，用 gh-proxy 前缀 | 坑 #9 |
| 读 CPU 温度总是失败 | Windows 需要管理员权限 | 坑 #10 |

完整现象→原因→解法→验证命令，见 `references/pitfalls.md`。

## 硬规则

1. **不要为了"统一"而强行对齐版本。** torch 用 CUDA、ONNX 用 CPU/DirectML 是合法组合，硬统一只会把能跑的东西搞崩（教训来自 onnxruntime-gpu 1.31 要求 CUDA 13，而 torch 是 cu124，强行对齐赔了半天）
2. **装大包前先测下载速度。** 2.5GB 的 torch 用 592KB/s 拉，就是 70 分钟。先在浏览器测一下源的速度，再决定换不换源
3. **本地服务验证一律加 `--noproxy '*'`**，Python 用 `ProxyHandler({})` 或 `trust_env=False`
4. **常驻服务不用 Bash 后台起**，用 PowerShell `Start-Process`，或者前台 `exec` + 长超时
5. **每解决一个坑，立刻写进 `references/pitfalls.md`**，带日期。写"现象 → 原因 → 解法 → 验证命令"四段，不写故事

## 环境体检（接手一个新项目先跑）

```bash
python -c "import sys; print(sys.version)"
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.version.cuda, 'avail', torch.cuda.is_available())"
python -c "import onnxruntime as ort; print('ort', ort.__version__, ort.get_available_providers())" 2>&1 | tail -3
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
pip list 2>/dev/null | grep -iE "torch|onnx|cuda|numpy|scipy|librosa"
```

把输出存进项目目录的 `env_snapshot.txt`。下次"昨天还能跑今天不行了"，先 diff 这个文件。

## 提速的路子（顺序别反）

先把功能跑通（CPU 也行），再按这个顺序提速：

1. 口型/生成模型主推理 → 上 torch CUDA（收益最大，5.5s/帧 → 0.38s/帧）
2. 后处理（修复/超分/融合）→ 这些往往还留在 CPU，是下一个瓶颈
3. ONNX 侧 → DirectML（Windows 原生，不用装 CUDA）
4. 最后才是换硬件

## 参考

- 完整坑表：`references/pitfalls.md`
- 真实案例来源：`D:/WorkBuddy工作区/2026-10-18-23-06-56/今日总结_2026-10-18.md`、`D:/WorkBuddy工作区/2026-10-19-23-16-44/今日总结_2026-10-19.md`
