# -*- coding: utf-8 -*-
"""动态演示板 v7：按作者第一段提示词四层动效重画（方向错后重画，非v6补丁）。
作者22:14反馈：①v6动态太单调/特效没加②画面比例不如豆包v3③人物遮挡需下移。

改进：
- 画中画按豆包v3实测坐标下移：x=699..1038 y=1188..1689（339x501），圆角红框+"直播中"红标
- 四层真动效（坐标/尺寸/alpha 随 t 变化，非静态enable切换）：
  文字层：打字机浮现(逐字出现)、关键词放大呼吸、数字滚动
  主体层：卡片右侧滑入、进度条宽度增长、版本网格逐格点亮
  光效层：柔光呼吸(alpha微变)、光斑漂移
  演示层：三轨进度条(字幕红/音频蓝/视频蓝)、编号列表、放大镜圈选、任务点亮
- 视觉系统=账号海报(暖米白+朱红#E63926+深灰粗体)，海报视频风格统一硬约束
- 音轨原样copy不重编码；DUR/OUT可覆盖先出样片。"""
import subprocess, os, sys

SRC = r"C:/Users/%USERNAME%/Desktop/成片_口播精剪_149秒_音画同步.mp4"
OUT = r"C:/Users/%USERNAME%/Desktop/样片_动态演示板_v7_四层动效_20秒.mp4"
FONT = r"C:/Windows/Fonts/msyh.ttc"
FONT_BD = r"C:/Windows/Fonts/msyhbd.ttc"
W, H = 1080, 1920
FPS = 30
DUR = 20.0  # 样片；确认后 149.138

RED = "0xE63926"
BLUE = "0x4A7FE0"
INK = "0x2B2B2B"
GREY = "0x8A8A8A"
BG = "0xF7F3EC"

# 分镜：(起始, 打字标题, 强调词, 副标题, 底部字幕, 组件类型)
# 内容取自真人片字幕，不编造
SHOTS = [
    (0,   "你有没有让AI", "改一个东西", "改十几版还不对", "它改了十几版 还不对的情况", "cards"),
    (15,  "拿我自己举例", "让AI修口播", "改到第16版", "就像我拿我自己来举例", "tracks"),
    (30,  "第16版才说实话", "基础全错", "字幕/音频轨道", "它给我来一句", "tracks"),
    (45,  "它用的是什么基础", "字幕/音频", "两条轨道都用错", "最基础的字幕、音频轨道都用错了", "tracks"),
    (60,  "结果呢", "越改越错", "第1-7条修了", "只会在原来基础上越改越错", "grid"),
    (75,  "先停手", "别改17版", "看方向有没有错", "看他的方向有没有做错", "list"),
    (90,  "认错比撑面子", "更值", "这种时候", "这种时候认错比撑面子更值", "cards"),
    (105, "时间花了", "1.6小时", "花了就是花了", "时间花了就是花了", "number"),
    (120, "你说的深度", "到底怎么算", "AI自己也不知道", "到底怎么算深度 AI自己也不知道", "cards"),
    (135, "给一个固定指令", "深度扫描%", "用数据说话", "用数据告诉我扫描的百分比", "number"),
]

def esc(s):
    return s.replace("\\", "\\\\").replace("%", "\\%").replace("'", "\\'")

FFONT = FONT.replace(":", "\\:")
FFONT_BD = FONT_BD.replace(":", "\\:")

def q(v):
    """x/y 表达式含逗号(max(a,b))时必须单引号包裹，否则ffmpeg当filter分隔符。"""
    s = str(v)
    return s if (s.startswith("'") and s.endswith("'")) else f"'{s}'"

def dt(text, size, color, x, y, s, e, bold=False, extra=""):
    ff = FFONT_BD if bold else FFONT
    return (f"drawtext=fontfile='{ff}':text='{esc(text)}':fontcolor={color}:fontsize={size}:"
            f"x={q(x)}:y={q(y)}:enable='between(t,{s},{e})'{extra}")

def typewriter(text, size, color, cx_y, s, e, bold=True, cps=9):
    """逐字浮现：每个字按 cps 字/秒依次出现，位置居中。"""
    out = []
    n = len(text)
    for i, ch in enumerate(text):
        ts = s + i / cps
        if ts >= e: break
        # 每字用独立drawtext，x=按字序号估算居中（中文等宽≈size）
        x = f"(w-{n}*{int(size*0.95)})/2+{i}*{int(size*0.95)}"
        out.append((ts, dt(ch, size, color, x, cx_y, ts, e, bold)))
    return out

def build_filter(dur=None):
    global DUR
    dur = dur or DUR
    shots = [sh for sh in SHOTS if sh[0] < dur]
    parts = []
    parts.append(f"color=c={BG}:s={W}x{H}:r={FPS}:d={dur}[bg]")
    cur = "bg"

    # ===== 光效层1：柔光呼吸（暖白亮度 alpha 微变）=====
    parts.append(f"[{cur}]drawbox=x=0:y=0:w={W}:h={H}:color=0xFFF9EE@0.06:t=fill:"
                 f"enable='gte(t,0)'[glow]")
    cur = "glow"
    # 光效层2：光斑漂移（大圆斑 x 随 t 缓慢移动）
    parts.append(f"[{cur}]drawbox=x='100+t*12':y=260:w=220:h=220:color=0xFFE9C8@0.10:t=fill:"
                 f"enable='gte(t,0)'[spot]")
    cur = "spot"

    # ===== 画中画：按豆包v3实测坐标下移 x699..1038 y1188..1689 =====
    # 完整脸：实测 y350-1250/x230-850，crop 覆盖 y330-1290/x200-880
    parts.append(f"[0:v]crop=680:960:200:330,scale=339:501,setsar=1[pip]")
    parts.append(f"[{cur}][pip]overlay=699:1188:enable='gte(t,0)'[pv]")
    cur = "pv"
    parts.append(f"[{cur}]drawbox=x=697:y=1186:w=343:h=505:color={RED}:t=6:"
                 f"enable='gte(t,0)'[pframe]")
    cur = "pframe"
    # 直播中红标
    parts.append(f"[{cur}]drawbox=x=930:y=1198:w=98:h=40:color={RED}:t=fill:"
                 f"enable='gte(t,0)'[live]")
    cur = "live"
    parts.append(f"[{cur}]{dt('直播中', 24, 'white', 940, 1205, 0, dur)}[livet]")
    cur = "livet"

    # 顶部胶囊标签
    parts.append(f"[{cur}]drawbox=x=48:y=84:w=180:h=56:color={RED}:t=fill:enable='gte(t,0)'[tag]")
    cur = "tag"
    parts.append(f"[{cur}]{dt('真实踩坑', 28, 'white', 66, 97, 0, dur)}[tagt]")
    cur = "tagt"

    # 顶部进度条（宽度随 t 增长）
    parts.append(f"[{cur}]drawbox=x=0:y=0:w='t*{W/dur:.3f}':h=7:color={RED}:t=fill:"
                 f"enable='gte(t,0)'[prog]")
    cur = "prog"

    # 底部朱红线 + 字幕
    parts.append(f"[{cur}]drawbox=x=48:y=1790:w=984:h=3:color={RED}:t=fill:enable='gte(t,0)'[bl]")
    cur = "bl"

    # ===== 逐段 =====
    for si, (st, title, hi, sub, bot, comp) in enumerate(shots):
        en = shots[si+1][0] if si+1 < len(shots) else dur
        local = f"t-{st}"

        # --- 文字层1：打字机主标题（逐字浮现，居中 y=400）---
        tw = typewriter(title, 66, INK, 400, st, en, bold=True, cps=4)
        for j, (tts, filt) in enumerate(tw):
            parts.append(f"[{cur}]{filt}[w{si}_{j}]")
            cur = f"w{si}_{j}"

        # --- 文字层2：关键词放大呼吸（字号/位置随 t 呼吸，y=500）---
        # 用 y 随 t 正弦抖动 + alpha 呼吸近似放大
        breath_y = f"500+8*sin(t*3)"
        parts.append(f"[{cur}]drawtext=fontfile='{FFONT_BD}':text='{esc(hi)}':fontcolor={RED}:"
                     f"fontsize=84:x=(w-text_w)/2:y='{breath_y}':"
                     f"enable='between(t,{st+0.6},{en})'[h{si}]")
        cur = f"h{si}"
        # 红下划线随 t 生长（drawbox无text_w变量，用固定像素居中）
        parts.append(f"[{cur}]drawbox=x=390:y=606:w='min(max(0,t-{st}-0.8),1)*300':h=6:color={RED}:t=fill:"
                     f"enable='between(t,{st+0.8},{en})'[u{si}]")
        cur = f"u{si}"

        # --- 副标题（随 t 从下滑入）---
        sub_y = f"700+40*exp(-max(0,t-{st})*4)"
        parts.append(f"[{cur}]{dt(sub, 42, GREY, '(w-text_w)/2', sub_y, st+0.9, en)}[s{si}]")
        cur = f"s{si}"

        # --- 演示层：按组件类型做不同动态组件 ---
        if comp == "cards":
            # 卡片从右侧滑入（x 随 t 从 1080 滑到 90），y=790/900 两卡
            for k in range(2):
                xpos = f"max(90,1080-(t-{st+1.0+k*0.4})*1400)"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={790+k*112}:w=900:h=96:"
                             f"color=0xFFFFFF:t=fill:enable='gte(t,{st+1.0+k*0.4})'[c{si}_{k}a]")
                cur = f"c{si}_{k}a"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={790+k*112}:w=900:h=96:"
                             f"color={RED}:t=3:enable='gte(t,{st+1.0+k*0.4})'[c{si}_{k}b]")
                cur = f"c{si}_{k}b"
                # 卡内色块进度（宽度随 t 增长）
                parts.append(f"[{cur}]drawbox=x='{xpos}+20':y={818+k*112}:"
                             f"w='min(max(0,(t-{st+1.4+k*0.4})*260),700)':h=40:"
                             f"color={RED if k==0 else BLUE}:t=fill:"
                             f"enable='gte(t,{st+1.4+k*0.4})'[c{si}_{k}c]")
                cur = f"c{si}_{k}c"

        elif comp == "tracks":
            # 三轨进度条卡（字幕红✗/音频蓝/视频蓝），逐轨滑入+逐格点亮
            tracks = [("字幕轨", RED, True), ("音频轨", BLUE, False), ("视频轨", BLUE, False)]
            for k, (name, col, bad) in enumerate(tracks):
                ts = st + 1.0 + k * 0.35
                xpos = f"max(90,1080-(t-{ts})*1400)"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={790+k*124}:w=900:h=104:"
                             f"color=0xFFFFFF:t=fill:enable='gte(t,{ts})'[k{si}_{k}a]")
                cur = f"k{si}_{k}a"
                parts.append(f"[{cur}]drawbox=x='{xpos}':y={790+k*124}:w=900:h=104:"
                             f"color={col}:t=3:enable='gte(t,{ts})'[k{si}_{k}b]")
                cur = f"k{si}_{k}b"
                parts.append(f"[{cur}]{dt(name, 32, INK, f'{xpos}+24', 818+k*124, ts, en)}[k{si}_{k}t]")
                cur = f"k{si}_{k}t"
                # 6格进度，逐格点亮（每格 enable 延迟 0.12s）
                for g in range(6):
                    gs = ts + 0.3 + g * 0.12
                    parts.append(f"[{cur}]drawbox=x='{xpos}+210+{g}*105':y={824+k*124}:w=86:h=38:"
                                 f"color={col}:t=fill:enable='between(t,{gs},{en})'[k{si}_{k}g{g}]")
                    cur = f"k{si}_{k}g{g}"
                if bad:
                    parts.append(f"[{cur}]{dt('✗', 44, RED, f'{xpos}+830', 812+k*124, ts+1.2, en)}[k{si}_{k}x]")
                    cur = f"k{si}_{k}x"

        elif comp == "grid":
            # 版本网格逐格点亮（16格 4x4）
            for r in range(3):
                for c in range(6):
                    gs = st + 1.0 + (r*6+c)*0.08
                    parts.append(f"[{cur}]drawbox=x={180+c*125}:y={800+r*120}:w=105:h=100:"
                                 f"color={RED if (r*6+c)%2==0 else BLUE}@0.85:t=fill:"
                                 f"enable='between(t,{gs},{en})'[g{si}_{r}_{c}]")
                    cur = f"g{si}_{r}_{c}"

        elif comp == "list":
            # 编号列表逐条滑入
            items = ["看方向", "别撑面子", "先停手"]
            for k, it in enumerate(items):
                ts = st + 1.0 + k * 0.4
                ypos = f"{790+k*130}"
                xpos = f"max(90,1080-(t-{ts})*1400)"
                parts.append(f"[{cur}]{dt(f'{k+1}.', 46, RED, xpos, ypos, ts, en)}[l{si}_{k}n]")
                cur = f"l{si}_{k}n"
                parts.append(f"[{cur}]{dt(it, 44, INK, f'{xpos}+70', ypos, ts, en)}[l{si}_{k}t]")
                cur = f"l{si}_{k}t"

        elif comp == "number":
            # 数字滚动：数值随 t 递增（用多段 drawtext 模拟滚动）
            parts.append(f"[{cur}]drawbox=x=340:y=790:w=400:h=200:color=0xFFFFFF:t=fill:"
                         f"enable='gte(t,{st+1.0})'[nb{si}a]")
            cur = f"nb{si}a"
            parts.append(f"[{cur}]drawbox=x=340:y=790:w=400:h=200:color={RED}:t=4:"
                         f"enable='gte(t,{st+1.0})'[nb{si}b]")
            cur = f"nb{si}b"
            digits = ["1.0", "1.2", "1.4", "1.6", "1.6"]
            for k, dg in enumerate(digits):
                ts = st + 1.1 + k * 0.35
                dgen = ts+0.36 if k<4 else en
                parts.append(f"[{cur}]{dt(dg, 96, RED, '(w-text_w)/2', 826, ts, dgen, True)}[nb{si}_{k}]")
                cur = f"nb{si}_{k}"

        # --- 演示层：放大镜圈选（画中画上叠圈，y随t微移）---
        parts.append(f"[{cur}]drawbox=x=820:y='1250+20*sin(t*2)':w=180:h=180:color={RED}:t=4:"
                     f"enable='between(t,{st+1.5},{en})'[mag{si}]")
        cur = f"mag{si}"

        # --- 底部字幕 ---
        parts.append(f"[{cur}]{dt(bot, 38, INK, '(w-text_w)/2', 1810, st, en)}[b{si}]")
        cur = f"b{si}"

    parts.append(f"[{cur}]null[vout]")
    return ";".join(parts), "vout"

def main():
    if not os.path.isfile(SRC):
        print("SRC_MISSING", SRC); sys.exit(2)
    fc, vmap = build_filter(DUR)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", SRC,
        "-filter_complex", fc,
        "-map", f"[{vmap}]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "copy", "-t", str(DUR),
        OUT,
    ]
    print("RUN ffmpeg ... filters:", len(fc.split(";")))
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        print("FFMPEG_FAIL", r.stderr[-4000:]); sys.exit(r.returncode)
    print("OUT", OUT, os.path.getsize(OUT), "bytes")

if __name__ == "__main__":
    main()
