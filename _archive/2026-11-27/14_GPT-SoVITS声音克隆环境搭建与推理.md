---
title: GPT-SoVITS声音克隆环境搭建与推理
type: skill
created: 2026-10-18
used_count: 1
tags:
  - 技能/TTS
  - 技能/环境搭建
  - 工具/Python
---

# GPT-SoVITS声音克隆环境搭建与推理

## 适用场景

- 需要克隆某个真人/角色的声音，用指定音色朗读任意文本
- 需要本地部署 TTS 推理服务（如为视频配音、做 AI 实时解说语音后端）
- 零样本（zero-shot）场景：不需要训练，5~10 秒参考音频即可

## 前置条件

- Windows 10/11（本流程针对 Windows CPU 环境验证）
- Python 3.10 ~ 3.12（**必须**，3.13+ 不行）
- ffmpeg 可执行文件已加入 PATH
- 磁盘空间：模型 ~1.7GB + venv ~5GB
- GPT-SoVITS 源码仓库（git clone 或已下载的副本）

## 步骤

### 1. 下载预训练模型（完成标准：4 个模型 + G2PW + lid.176.bin 就位）

从 ModelScope 下载（HuggingFace 被墙）：
- `s1bert25hz-2kh-longer-epoch=68e-step=50232.ckpt` → `GPT_SoVITS/pretrained_models/`
- `s2bert25hz-2kh-longer-epoch=68e-step=50232.ckpt` → 同上
- `s2G2333k.pth` → 同上
- `s2D2333k.pth` → 同上
- G2PW 多音字模型 → `GPT_SoVITS/pretrained_models/g2pw-chinese/`
- `lid.176.bin`（语言检测）→ `GPT_SoVITS/pretrained_models/`

详见 `mine/ai/GPT-SoVITS/references/setup.md`。

### 2. 建虚拟环境装依赖（完成标准：venv 激活后 `import torch` 不报错）

```powershell
C:\Path\To\Python312\python.exe -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

推荐按 `references/setup.md` 的已验证版本清单分批安装，避免版本冲突。

### 3. 应用代码补丁（完成标准：三个补丁全部生效）

运行补丁脚本 `mine/ai/GPT-SoVITS/scripts/patch_gptsovits.py`，或手动：

- **补丁一**：`jieba_fast` → `jieba`（3 个文件的 import 替换）
- **补丁二**：`torchaudio.load()` → `soundfile.read()` + 维度转换（api.py 两处）
- **补丁三**：`pip install ffmpeg-python wordsegment g2p_en`

### 4. 准备参考音频（完成标准：一条干净的 wav，32kHz 单声道，5~10 秒）

```bash
ffmpeg -ss 5 -t 10 -i input.wav -ar 32000 -ac 1 reference.wav
```

同时准备这段音频对应的文字（`prompt_text`），中文，10 字以内。

### 5. 启动 API 服务（完成标准：端口 9880 LISTENING）

```powershell
.\venv\Scripts\Activate.ps1
cd GPT-SoVITS
$env:is_half = "False"
$env:language = "zh_CN"
python api.py -d cpu -p 9880
```

看到 `Application startup complete` 即成功。模型加载约 30~60 秒，占 ~3GB 内存。

### 6. 发送推理请求（完成标准：返回 wav 文件可播放）

```powershell
python scripts/tts_clone.py `
  --api http://127.0.0.1:9880 `
  --ref samples/guanzeyuan/reference.wav `
  --prompt-text "管泽元解说" `
  --text "欢迎来到英雄联盟全球总决赛的现场" `
  --out output.wav
```

## 已知坑

1. **Python 版本不能太新**：3.13/3.14 的 numpy<2、torch、C 扩展无 wheel
2. **jieba_fast 编译失败**：Windows 无 MSVC 时换 jieba
3. **torchaudio 2.8+ 默认走 torchcodec**：Windows 上缺 FFmpeg full-shared DLL，必须用 soundfile 绕过
4. **ffmpeg-python / wordsegment 不装会延迟报错**：API 正常启动，推理时才炸
5. **POST `/tts` 返回 404**：正确端点是 POST `/`
6. **Windows JSON 路径转义**：`refer_wav_path` 用正斜杠 `C:/Users/...`
7. **CPU 推理慢不是卡死**：20 字中文约 10~60 秒，客户端 timeout 给 300~600 秒
8. **is_half 必须 False**：CPU 模式不支持半精度
9. **参考音频质量决定一切**：差的参考音频 = 差的效果，优先选干净、情绪匹配的片段

## 相关脚本/文件

- `mine/ai/GPT-SoVITS/SKILL.md` — 完整技能文档
- `mine/ai/GPT-SoVITS/references/setup.md` — 精确依赖版本清单
- `mine/ai/GPT-SoVITS/references/troubleshooting.md` — 补丁详解与报错排查
- `mine/ai/GPT-SoVITS/references/voice-tuning.md` — 参考音频选择与参数调优
- `mine/ai/GPT-SoVITS/scripts/patch_gptsovits.py` — 一键补丁脚本
- `mine/ai/GPT-SoVITS/scripts/tts_clone.py` — 命令行推理客户端
- `mine/ai/GPT-SoVITS/scripts/check_env.py` — 环境与模型完整性检查

## 本次执行备注

- **2026-10-18 首次执行**：在 Windows 10 + Python 3.12 + CPU 模式完成完整搭建
  - 已克隆并成功推理两个声音：管泽元（LPL 解说）× 2 条 + Rita（电竞解说）× 2 条
  - 修复了 torchaudio/torchcodec、jieba_fast、ffmpeg-python、wordsegment 共 4 类环境问题
  - 已将流程打包为 Coze Skill（voice-clone-gptsovits，skill_id: 7697908691458064410）并发布
  - 推理耗时约 53 秒/条（CPU），输出 32kHz 单声道 WAV
