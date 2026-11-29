---
title: 截图OCR处理
type: skill
created: 2026-09-30
used_count: 1
tags:
  - 技能/OCR
  - 技能/知识管理
  - 技能/数据采集
---

# 截图 OCR 处理

把手机截图批量 OCR 成文字 → 去隐私 → 去乱码 → **人工逐条过目** → 只把确定有价值的写进知识库。

> 本技能是 [[05_手机与平台收藏导入知识库]] 的下游环节（截图从手机拉下来之后）。
> 首次实战：2026-09-30，550 张截图 → 最终入库 9 条。

---

## 一、结论先行（下次直接照做）

1. **不要 pip 装 OCR 引擎**，直接用 Windows 内置 OCR，零下载、70 秒跑完 550 张。
2. **自动闸门只能拦两类东西**：隐私、乱码。**拦不住"识别错误"，也拦不住"没价值"**。
3. **最后一步必须人工逐条过目**，实测 92 条自动合格里只有 9 条真的值得入库。
4. **OCR 原文不改写**（一改写就是编造），只在正文顶部标注误差风险，frontmatter 记 `ocr_degraded: true`。
5. **OCR 稿一律不进 `mine/published/`**，最高只到 `mine/drafts/` 或 `raw/`。

---

## 二、适用场景

- 手机里攒了几百张截图，想知道哪些有内容、哪些该删
- 截图里有学习笔记、课程截图、长文，想转成可检索的文字
- 定期清理相册前，先做一轮"值不值得留"的筛查

## 三、前置条件

- Windows 10/11，中文 OCR 包已装（检查 `C:\Windows\OCR\zh-cn` 目录存在）
- PowerShell 5.1（系统自带，**不要用 PowerShell 7**，WinRT 互操作写法不同）
- 截图已拉到电脑本地目录（MTP 拉法见 [[05_手机与平台收藏导入知识库]]）
- **先跑小样本**（`-Limit 20`）确认引擎可用，再跑全量

---

## 四、步骤

### 1. 选引擎：直接用 Windows 内置 OCR

**为什么不用 pip 装**（本机实测踩过的坑，浪费了 40+ 分钟）：

| 方案 | 结果 |
|---|---|
| `pip install rapidocr-onnxruntime` | onnxruntime 约 200MB，卡 **28 分钟**未完成 |
| 换清华源 | 无此包 |
| 换阿里云 / 腾讯源 | **17 分钟**无任何输出 |
| `pip install winsdk` | 7MB 源码包，需现场编译，**14 分钟**无果 |
| `pip install winrt` | **无 Python 3.13 版本**（`from versions: none`） |

根因：环境有代理 `http_proxy=http://127.0.0.1:53157`，pip 走代理极慢。

> ⚠️ **测网速别测 `https://pypi.org/simple/`**——那是几十 MB 的总索引页，必然超时，会误判成"断网"。
> 要测 `https://pypi.org/simple/<某个包名>/` 这种小页面（实测 0.6~1.0s，网络其实很快）。

**正确做法**：Windows 自带 `Windows.Media.Ocr`，中文包在 `C:\Windows\OCR\zh-cn`，**零下载**。

### 2. 跑 OCR（PowerShell 5.1）

脚本：`C:\Knowledge-Inbox\ocr_winrt.ps1`

```powershell
powershell -ExecutionPolicy Bypass -File C:\Knowledge-Inbox\ocr_winrt.ps1 ^
  -Src "C:\Knowledge-Inbox\incoming\备忘录\截图" ^
  -Out "C:\Knowledge-Inbox\work\winocr_all.txt"
```

先小样本验引擎：

```powershell
powershell -ExecutionPolicy Bypass -File ocr_winrt.ps1 -Src "<目录>" -Out "work\winocr_test.txt" -Limit 20
```

输出格式（TSV，每行一张图）：

```
ENGINE=zh-CN
TOTAL=550
###FILE	<文件名>	<字数>	<识别文本，换行替换为 / >
PROGRESS=25
DONE=550
```

**完成标准**：`Out` 文件里有 `ENGINE=zh-CN` 且 `DONE=` 等于图片总数。
**耗时参考**：550 张约 **70 秒**。

**可复用脚本全文**（`ocr_winrt.ps1`）：

```powershell
param(
    [string]$Src = "C:\Knowledge-Inbox\incoming\备忘录\截图",
    [string]$Out = "C:\Knowledge-Inbox\work\winocr.txt",
    [int]$Limit = 0
)

Add-Type -AssemblyName System.Runtime.WindowsRuntime | Out-Null
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType = WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Media.Ocr, ContentType = WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime]

# PowerShell 5.1 无法解析 WinRT 扩展方法 .AsTask()，必须用泛型反射调用
$script:AsTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object { $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and
                   $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1" })[0]

function Await($asyncOp, $resultType) {
    $m = $script:AsTaskGeneric.MakeGenericMethod($resultType)
    $task = $m.Invoke($null, @($asyncOp))
    $task.Wait(-1) | Out-Null
    return $task.Result
}

$engine = $null
foreach ($code in @("zh-CN", "zh-Hans-CN", "en-US")) {
    try {
        $lang = New-Object Windows.Globalization.Language $code
        if ([Windows.Media.Ocr.OcrEngine]::IsLanguageSupported($lang)) {
            $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage($lang)
            if ($engine) { "ENGINE=$code" | Out-File -FilePath $Out -Encoding utf8; break }
        }
    } catch {}
}
if (-not $engine) {
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
    "ENGINE=userprofile" | Out-File -FilePath $Out -Encoding utf8 -Append
}
if (-not $engine) { "ERROR=无可用OCR引擎" | Out-File -FilePath $Out -Encoding utf8 -Append; exit 1 }

# 注意：-Include 不带 -Recurse 时不生效（PowerShell 经典坑），必须用 Where-Object 过滤
$files = Get-ChildItem -Path $Src -File -ErrorAction SilentlyContinue |
         Where-Object { $_.Extension -match '^\.(jpg|jpeg|png|bmp)$' }
if ($Limit -gt 0) { $files = $files | Select-Object -First $Limit }
"TOTAL=$($files.Count)" | Out-File -FilePath $Out -Encoding utf8 -Append

$i = 0
foreach ($f in $files) {
    $i++
    try {
        $file = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
        $stream = Await ($file.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $result = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])
        $text = ($result.Text -replace "`r?`n", " / ")
        "###FILE`t$($f.Name)`t$($text.Length)`t$text" | Out-File -FilePath $Out -Encoding utf8 -Append
        $stream.Dispose()
    } catch {
        "###FILE`t$($f.Name)`tERR`t$($_.Exception.Message)" | Out-File -FilePath $Out -Encoding utf8 -Append
    }
    if ($i % 25 -eq 0) { "PROGRESS=$i" | Out-File -FilePath $Out -Encoding utf8 -Append }
}
"DONE=$i" | Out-File -FilePath $Out -Encoding utf8 -Append
```

### 3. 分析 + 自动筛选

```bash
python C:\Knowledge-Inbox\analyze_ocr.py
```

产出：
- `work/02_OCR分析.md` —— 给人看的报告（总览、隐私清单、按 App 分布、长文样例）
- `work/_ocr_clean.json` —— 给入库脚本消费的干净条目

**四道闸门**：

| 闸门 | 规则 | 实测剔除 |
|---|---|---|
| 空图 | `字数 == 0` | 285 |
| 纯数字/时间 | 正则 `^[\d\s：:．.%·/\\-]+$` | 8 |
| 隐私 / 聊天 | 见第五节 | 7 |
| 来源黑名单 | 微信/QQ/小说/游戏/购物 App 整类不入库 | 30 |
| 乱码 | `quality < 0.99` | 128 |

**完成标准**：拿到 `_ocr_clean.json`，且报告里的隐私清单已看过一遍。

### 4. 人工审阅（不可跳过）

自动筛完 92 条 → 人工只看中 **9 条**。

判据（自己过目时用）：
1. 这段话我以后会回来看吗？
2. 里面的错字是不是已经多到影响理解？（Windows OCR 错字用的往往是**普通汉字**，质量分拦不住，见第六节）
3. 是我写的还是别人写的？（定 `mine/` 还是 `raw/`，不确定就按 `raw/`）
4. 有没有"为什么收藏"这层信息？没有就补一句摘要，否则几个月后看不懂

**完成标准**：把要入库的条目列成清单给用户确认，**用户点头才写入**。

### 5. 写入 + 质检

```bash
python C:\Knowledge-Inbox\import_selected.py   # 只导入人工确认的条目
python C:\Knowledge-Inbox\qc.py                # 入库前质检，防污染
```

`qc.py` 检查：隐私强弱特征 + 手机号/身份证/卡号/邮箱正则 + 他人称谓 + frontmatter 必填 + wiki 断链。
**退出码非 0 就是有污染风险，不许入库。**

**完成标准**：`qc.py` 全绿（实测 16 个文件全过、0 断链）。

---

## 五、隐私判定规则（分强弱，否则会误杀）

**强特征 —— 命中任一即判隐私**：

```
个人活期账户、账户明细、户名、身份证号、银行卡、社保卡、
病历、劳动合同、借条、收据、存折、汇款、菜鸟驿站
```

**弱特征 —— 需 ≥2 个共现才判隐私**：

```
账号、卡号、余额、流水、体检、工资、密码、验证码、
发票、转账、活期、交易日期、社保、身份证、合同
```

> 为什么要分强弱：**「体检」「账号」「流水」在中文里太常见**。
> 实测一周只出现「每周体检」四个字的 Obsidian 提示词截图被误判成隐私，直接误杀高价值内容。
> 改成"弱特征需 ≥2 个共现"后，有效内容从 240 回升到 250。

**聊天记录特征 —— ≥2 个共现即拦**（含他人信息）：

```
会话内容、群聊、聊天记录、消息、对方正在输入、@所有人
```

**结构化正则**：手机号 `1[3-9]\d{9}`、身份证 `\d{17}[\dXx]`、银行卡 `\d{16,19}`、邮箱。

**实测被拦下的**：银行流水（含户名牟东平、账号 621459…）、建行账户明细 6215***9657、
微信面试聊天（含他人姓名）、菜鸟驿站（含手机号）、电费户号、QQ 聊天、身份证号截图。

---

## 六、已知坑

### 坑1：质量评分拦不住"识别错误"

评分逻辑（统计部首区/生僻字/乱码符号占比）：

```python
BAD_RANGES = [(0x2E80,0x2EFF),   # CJK 部首补充
              (0x2F00,0x2FDF),   # 康熙部首
              (0x31C0,0x31EF),   # CJK 笔画
              (0x3400,0x4DBF),   # CJK 扩展 A
              (0x20000,0x2A6DF)] # CJK 扩展 B
BAD_CHARS = set("℃℉卄孬吼叼厶凵攵夂犭罒彐纟覀灬冫冖宀廴彳忄扌氵讠钅疒虍丶丿亻阝艹辶饣牜旡")
```

**反例**：`帑荣格…丁。丿T干口〗` 得分 **0.984**——OCR 错字用的是**普通汉字**（帑/叁/掣/黾），
不在部首区，评分完全看不出来。

→ **结论：质量分只能拦"乱码"，拦不住"认错字"。人工审阅不可替代。**

### 坑2：`-Include` 不带 `-Recurse` 时不生效

```powershell
Get-ChildItem -Path $Src -Include *.jpg    # ❌ 返回 0
Get-ChildItem -Path $Src -File | Where-Object { $_.Extension -match '^\.(jpg|jpeg|png)$' }  # ✅
```

### 坑3：PowerShell 5.1 调不了 `.AsTask()`

报错 `[System.__ComObject] does not contain a method named 'GetAwaiter'`。
WinRT 异步方法在 PS 里是 `__ComObject`，扩展方法解析不了。

→ 用 `System.WindowsRuntimeSystemExtensions` 的**泛型反射**，且每处都要显式传返回类型：

```powershell
$script:AsTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() |
    Where-Object { $_.Name -eq "AsTask" -and $_.GetParameters().Count -eq 1 -and
                   $_.GetParameters()[0].ParameterType.Name -eq "IAsyncOperation``1" })[0]
function Await($asyncOp, $resultType) {
    $m = $script:AsTaskGeneric.MakeGenericMethod($resultType)
    $task = $m.Invoke($null, @($asyncOp))
    $task.Wait(-1) | Out-Null
    return $task.Result
}
```

注意 `IAsyncOperation``1` 里的反引号是 PowerShell 的转义字符，要写成两个。

### 坑4：Windows OCR 中文是逐字空格分隔的

`个 人 活 期 账 户 明 细` → 后处理合并：

```python
t = re.sub(r"(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])", "", t)
```

### 坑5：截图文件名里的 Android 包名 = 来源 App

`Screenshot_2026-09-05-17-39-35-413_com.tencent.mm.jpg` 最后一段是包名。
建一张包名→应用名映射表，就能按来源整类过滤（微信/QQ/小说/购物整类不入库，性价比最高）。

### 坑6：他人称谓误报

「AI 产品经理」「运营主管」被当成人名报警。→ 加**职能词前缀**排除表：

```python
JOB_PREFIX = {"产品","运营","项目","销售","技术","市场","财务","人事","行政",
              "客服","部门","区域","品牌","渠道","研发","测试","设计","内容",
              "供应链","客户","门店","仓库"}
```

### 坑7：`[[]]` 字面示例被当断链

文档里写 `` `[[链接]]` `` 这种说明文字会被断链检查抓到。
→ 检查前先剔除代码块和反引号内容：

```python
t = re.sub(r"```.*?```", "", t, flags=re.S)
t = re.sub(r"`[^`]*\[\[[^`]*`", "", t)
```

### 坑8：OCR 稿不许升级到 `mine/published/`

实测两条提示词**确认为本人撰写**（双铁证：库内目录结构与截图一字不差 + `CLAUDE.md` 第 225 行确有 `## 9. 每日任务`），
但 OCR 有错字 → **仍停在 `mine/drafts/`**，frontmatter 标 `ocr_degraded: true`。

需要定稿内容时，**从无错字的源头重新编译**（那次是直接用 `CLAUDE.md` 第 9、10 节编译出
`wiki/AI提示词工程/知识库自动化运营方式.md`），而不是把 OCR 稿改改用。

---

## 七、入库 frontmatter 模板

```yaml
---
title: 条目标题
type: note
status: draft
ai_generated: false
source: Screenshot_2026-xx-xx_xxx.jpg
source_kind: 他人内容 / 本人撰写
ocr_quality: 0.994
ocr_chars: 487
ocr_degraded: true
confirmed: 2026-09-30
confirm_evidence: 判定依据（写清楚，不写就是没依据）
created: 2026-09-30
---
```

正文顶部加一行警告（原文不改写，只标注）：

```markdown
> ⚠️ 本文由截图 OCR 识别生成，存在识别误差，引用前请核对原图。
```

---

## 八、相关脚本/文件

| 文件 | 作用 |
|---|---|
| `C:\Knowledge-Inbox\ocr_winrt.ps1` | Windows 内置 OCR（零下载，550 张约 70 秒） |
| `C:\Knowledge-Inbox\analyze_ocr.py` | 结果分析 + 隐私隔离 + 质量闸门 → `work/02_OCR分析.md`、`work/_ocr_clean.json` |
| `C:\Knowledge-Inbox\import_selected.py` | 只导入人工确认的条目 |
| `C:\Knowledge-Inbox\qc.py` | 入库前质检，防污染（隐私/他人信息/frontmatter/断链） |
| `C:\Knowledge-Inbox\ocr.py` | Python 侧备用方案（rapidocr 优先、回退系统 OCR），实际未采用 |
| `C:\Knowledge-Inbox\mtp.py` | 手机 MTP 拉取截图（上游） |

Python 环境：`C:\Users\%USERNAME%\.workbuddy\binaries\python\envs\default\Scripts\python.exe`

## 九、实战数据（2026-09-30，550 张截图）

```
550  截图总数
 ├─ 285  完全无文字        ← 闸门1
 ├─   8  纯时间/数字       ← 闸门2
 ├─   7  隐私/聊天         ← 闸门3（银行流水、身份证、微信面试聊天、驿站手机号、电费户号）
 ├─  30  来源黑名单        ← 闸门4（微信/QQ/小说/游戏/购物）
 ├─ 128  乱码/错字         ← 闸门5（quality < 0.99）
 └─  92  自动判定"干净"
      └─  9  人工审阅后实际入库   ← ★ 八成以上依然被人工淘汰
```

质量阈值分布（干净率 = 1 − 部首/生僻字/乱码占比）：

```
≥0.90 : 236    ≥0.95 : 207    ≥0.97 : 171
≥0.98 : 141    ≥0.99 : 102    ≥1.00 :  75
```

> 阈值最终取 **0.99**。但注意：入库的 9 条里有质量 0.993 的——
> **阈值只是粗筛，不是判决**，判决权在人工。

## 十、相关

- 上游：[[05_手机与平台收藏导入知识库]]（手机怎么连、截图怎么拉下来）
- 规则：不编造 / 必须溯源 / 先问后动 —— 见 `CLAUDE.md`
- 入库后下游：`wiki/` 编译（`CLAUDE.md` 第 3~5 节）
